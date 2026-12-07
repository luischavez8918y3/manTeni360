"""Roles (Django Groups) y permisos (RF-G03, RF-G04)."""
from django.contrib.auth.models import Group, Permission

PROYECTO = ['contactos', 'gestion', 'seguimiento', 'notificaciones', 'auditoria', 'usuarios']


def P(app, model, acts='acdv'):
    m = {'a': 'add', 'c': 'change', 'd': 'delete', 'v': 'view'}
    return [f'{app}.{m[a]}_{model}' for a in acts]


def todo(app, models_, acts='acdv'):
    out = []
    for mo in models_:
        out += P(app, mo, acts)
    return out


VER_CATALOGO = P('contactos', 'ambiente', 'v') + P('contactos', 'equipo', 'v')
OPERA = (todo('seguimiento', ['intervencion', 'repuesto', 'costo', 'evidencia']))

ROLES = {
    'Administrador': 'TODO',
    'Responsable de mantenimiento': (
        todo('contactos', ['ambiente', 'equipo', 'tecnico']) + todo('gestion', ['planmantenimiento', 'ticket', 'ordentrabajo'])
        + OPERA + P('seguimiento', 'satisfaccion', 'v') + P('notificaciones', 'notificacion', 'v')
        + ['gestion.evaluar_ticket', 'gestion.reabrir_ticket', 'gestion.ver_reportes', 'gestion.asignar_tecnico',
           'gestion.validar_orden', 'gestion.cerrar_orden', 'auditoria.view_auditlog']),
    'Técnico': (
        VER_CATALOGO + P('contactos', 'tecnico', 'v') + P('gestion', 'ticket', 'v') + P('gestion', 'planmantenimiento', 'v')
        + P('gestion', 'ordentrabajo', 'cv') + OPERA),
    'Solicitante': (VER_CATALOGO + P('gestion', 'ticket', 'av') + P('gestion', 'ordentrabajo', 'v')
                    + P('seguimiento', 'satisfaccion', 'v') + ['gestion.validar_orden']),
    'Responsable de laboratorio': (VER_CATALOGO + P('gestion', 'ticket', 'av') + P('gestion', 'ordentrabajo', 'v')
                                   + P('seguimiento', 'satisfaccion', 'v') + ['gestion.validar_orden']),
    'Dirección': (todo('contactos', ['ambiente', 'equipo', 'tecnico'], 'v') + todo('gestion', ['planmantenimiento', 'ticket', 'ordentrabajo'], 'v')
                  + todo('seguimiento', ['intervencion', 'repuesto', 'costo', 'satisfaccion'], 'v')
                  + ['gestion.ver_reportes', 'auditoria.view_auditlog']),
}


def crear_roles():
    for nombre, perms in ROLES.items():
        grupo, _ = Group.objects.get_or_create(name=nombre)
        if perms == 'TODO':
            qs = Permission.objects.filter(content_type__app_label__in=PROYECTO) | Permission.objects.filter(
                content_type__app_label='auth', content_type__model__in=['user', 'group'])
        else:
            from django.db.models import Q
            cond = Q()
            for p in perms:
                app, code = p.split('.')
                cond |= Q(content_type__app_label=app, codename=code)
            qs = Permission.objects.filter(cond)
        grupo.permissions.set(qs)
