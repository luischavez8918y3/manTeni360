"""Fuentes de datos de reportes (PDF/Excel). Cada una devuelve (titulo, encabezados, filas)."""
from apps.contactos.models import Equipo
from apps.gestion.models import OrdenTrabajo, PlanMantenimiento, Ticket
from apps.gestion.scopes import orden_scope, ticket_scope
from apps.seguimiento.models import Costo


def _f(d):
    return d.strftime('%d/%m/%Y') if d else ''


def _rango(qs, campo, p):
    if p.get('desde'):
        qs = qs.filter(**{f'{campo}__date__gte' if 'fecha_registro' in campo or 'cierre' in campo else f'{campo}__gte': p['desde']})
    if p.get('hasta'):
        qs = qs.filter(**{f'{campo}__date__lte' if 'fecha_registro' in campo or 'cierre' in campo else f'{campo}__lte': p['hasta']})
    return qs


def tickets(user, p):
    qs = ticket_scope(user, Ticket.objects.select_related('equipo', 'ambiente', 'solicitante'))
    qs = _rango(qs, 'fecha_registro', p)
    if p.get('estado'):
        qs = qs.filter(estado=p['estado'])
    rows = [[t.codigo, t.asunto, str(t.equipo or t.ambiente), t.get_tipo_falla_display(), t.get_prioridad_display(),
             t.get_estado_display(), t.solicitante.get_username(), _f(t.fecha_registro), _f(t.fecha_cierre)] for t in qs]
    return ('Reporte de tickets', ['Código', 'Asunto', 'Equipo / ambiente', 'Falla', 'Prioridad', 'Estado', 'Solicitante',
                                   'Registro', 'Cierre'], rows)


def ordenes(user, p):
    qs = orden_scope(user, OrdenTrabajo.objects.select_related('equipo', 'ambiente', 'tecnico'))
    qs = _rango(qs, 'fecha_programada', p)
    if p.get('estado'):
        qs = qs.filter(estado=p['estado'])
    rows = [[o.codigo, o.get_tipo_display(), str(o.equipo or o.ambiente), o.tecnico.nombre_completo if o.tecnico else '',
             _f(o.fecha_programada), o.get_estado_display(), o.get_resultado_display() if o.resultado else '',
             float(o.costo_total)] for o in qs.prefetch_related('costos', 'repuestos')]
    return ('Reporte de órdenes de trabajo', ['Código', 'Tipo', 'Equipo / ambiente', 'Técnico', 'Programada', 'Estado',
                                              'Resultado', 'Costo S/'], rows)


def equipos(user, p):
    qs = Equipo.objects.select_related('ambiente')
    if p.get('estado'):
        qs = qs.filter(estado=p['estado'])
    rows = [[e.codigo_interno or '', e.codigo_patrimonial, e.descripcion, e.get_categoria_display(), e.marca,
             e.modelo, str(e.ambiente), e.ubicacion_completa, e.get_estado_display()] for e in qs]
    return ('Inventario de equipos en mantenimiento',
            ['Código interno', 'Código patrimonial', 'Descripción', 'Categoría', 'Marca', 'Modelo',
             'Ambiente', 'Ubicación', 'Estado'], rows)


def planes(user, p):
    qs = PlanMantenimiento.objects.select_related('equipo', 'ambiente', 'tecnico')
    qs = _rango(qs, 'proxima_fecha', p)
    planes = list(qs)
    estados = {'VENCIDO': 'Vencido', 'PROXIMO': 'Próximo', 'VIGENTE': 'Vigente', 'INACTIVO': 'Inactivo'}
    if p.get('estado') in estados:
        planes = [pl for pl in planes if pl.estado_programacion == estados[p['estado']]]
    rows = [[pl.nombre, str(pl.equipo or pl.ambiente), pl.get_frecuencia_display(), _f(pl.proxima_fecha),
             pl.estado_programacion, pl.tecnico.nombre_completo if pl.tecnico else ''] for pl in planes]
    return ('Plan de mantenimiento preventivo', ['Plan', 'Equipo / ambiente', 'Frecuencia', 'Próxima', 'Estado', 'Técnico'], rows)


def costos(user, p):
    ordenes = _rango(orden_scope(user, OrdenTrabajo.objects.all()), 'fecha_programada', p)
    if p.get('estado'):
        ordenes = ordenes.filter(estado=p['estado'])
    qs = Costo.objects.filter(orden__in=ordenes).select_related('orden')
    rows = [[c.orden.codigo, c.get_concepto_display(), c.descripcion, float(c.monto)] for c in qs]
    for o in ordenes.prefetch_related('repuestos'):
        for r in o.repuestos.all():
            rows.append([o.codigo, 'Repuestos', f'{r.nombre} x{r.cantidad}', float(r.total)])
    return ('Reporte de costos de mantenimiento', ['Orden', 'Concepto', 'Descripción', 'Monto S/'], rows)


TIPOS = {
    'tickets': ('Tickets y solicitudes', tickets), 'ordenes': ('Órdenes de trabajo', ordenes),
    'equipos': ('Equipos', equipos), 'planes': ('Plan preventivo', planes), 'costos': ('Costos', costos),
}
