from django.apps import AppConfig, apps as django_apps
from django.db.models.signals import post_migrate


def _crear_roles(sender, **kw):
    from .roles import crear_roles
    crear_roles()


class UsuariosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.usuarios'

    def ready(self):
        post_migrate.connect(
            _crear_roles,
            sender=django_apps.get_app_config('api'),
            dispatch_uid='crear_roles'
        )
