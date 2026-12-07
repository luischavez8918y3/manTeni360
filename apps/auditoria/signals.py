import json

from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.db.models.signals import post_delete, post_save, pre_save

from apps.core.middleware import client_ip, get_current_ip, get_current_user

from .models import AuditLog

AUDITADAS = {'contactos', 'gestion', 'seguimiento', 'usuarios'}
REDACTAR = {'password', 'last_login'}


def _auditable(sender):
    m = sender._meta
    return m.app_label in AUDITADAS or sender is get_user_model()


def _snapshot(obj):
    return {f.attname: getattr(obj, f.attname) for f in obj._meta.concrete_fields if f.name not in REDACTAR}


def _log(accion, instance=None, detalle='', user=None, ip=None):
    user = user or get_current_user()
    AuditLog.objects.create(
        usuario=user if user and user.pk else None,
        usuario_nombre=(user.get_username() if user else ''),
        accion=accion,
        modelo=instance._meta.label_lower if instance is not None else '',
        objeto_id=str(instance.pk) if instance is not None else '',
        objeto_repr=str(instance)[:200] if instance is not None else '',
        detalle=detalle, ip=ip or get_current_ip())


def on_pre_save(sender, instance, **kw):
    if not _auditable(sender) or kw.get('raw'):
        return
    instance._audit_old = None
    if instance.pk:
        old = sender.objects.filter(pk=instance.pk).first()
        if old:
            instance._audit_old = _snapshot(old)


def on_post_save(sender, instance, created, **kw):
    if not _auditable(sender) or kw.get('raw'):
        return
    if created:
        _log('CREAR', instance, 'Registro creado')
        return
    old, new = getattr(instance, '_audit_old', None), _snapshot(instance)
    if old is None:
        return
    cambios = {k: [old[k], new[k]] for k in new if k in old and old[k] != new[k]}
    if cambios:
        _log('MODIFICAR', instance, json.dumps(cambios, default=str, ensure_ascii=False))


def on_post_delete(sender, instance, **kw):
    if _auditable(sender):
        _log('ELIMINAR', instance, 'Registro eliminado')


pre_save.connect(on_pre_save, dispatch_uid='audit_pre_save')
post_save.connect(on_post_save, dispatch_uid='audit_post_save')
post_delete.connect(on_post_delete, dispatch_uid='audit_post_delete')


@user_logged_in.connect
def _login(sender, request, user, **kw):
    _log('LOGIN', user=user, ip=client_ip(request), detalle='Inicio de sesión')


@user_logged_out.connect
def _logout(sender, request, user, **kw):
    if user:
        _log('LOGOUT', user=user, ip=client_ip(request), detalle='Cierre de sesión')


@user_login_failed.connect
def _failed(sender, credentials, request=None, **kw):
    AuditLog.objects.create(accion='LOGIN_FALLIDO', usuario_nombre=str(credentials.get('username', ''))[:150],
                            detalle='Credenciales inválidas', ip=client_ip(request) if request else None)
