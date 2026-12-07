from django.db.models import Q


def ticket_scope(user, qs):
    if user.has_perm('gestion.evaluar_ticket') or user.has_perm('gestion.ver_reportes'):
        return qs
    return qs.filter(Q(solicitante=user) | Q(ordenes__tecnico__usuario=user)).distinct()


def orden_scope(user, qs):
    if user.has_perm('gestion.asignar_tecnico') or user.has_perm('gestion.ver_reportes'):
        return qs
    return qs.filter(Q(tecnico__usuario=user) | Q(ticket__solicitante=user)).distinct()


def es_tecnico_de(user, orden):
    return bool(orden.tecnico_id and orden.tecnico.usuario_id == user.id)
