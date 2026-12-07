import json
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum
from django.shortcuts import render
from django.utils import timezone

from apps.gestion.models import OrdenTrabajo, PlanMantenimiento, Ticket
from apps.gestion.scopes import orden_scope, ticket_scope
from apps.seguimiento.models import Costo, Repuesto, Satisfaccion
from apps.seguimiento.services import equipos_recurrentes
from apps.core.utils import add_months


def indicadores(user):
    tickets = ticket_scope(user, Ticket.objects.all())
    ordenes = orden_scope(user, OrdenTrabajo.objects.all())
    cerrados = list(tickets.filter(estado='CERRADO', fecha_cierre__isnull=False).values_list('fecha_registro', 'fecha_cierre')[:1000])
    horas = (sum(((c - r).total_seconds() for r, c in cerrados)) / len(cerrados) / 3600) if cerrados else None
    ver_costos = user.has_perm('seguimiento.view_costo')
    costo_total, por_concepto = None, {}
    if ver_costos:
        costos = Costo.objects.filter(orden__in=ordenes)
        por_concepto = {d['concepto']: float(d['t']) for d in costos.values('concepto').annotate(t=Sum('monto'))}
        rep = sum((r.total for r in Repuesto.objects.filter(orden__in=ordenes)), Decimal('0'))
        if rep:
            por_concepto['REPUESTOS'] = float(rep)
        costo_total = sum(por_concepto.values())
    solicitudes = tickets.count()
    resueltos = tickets.filter(estado='CERRADO').count()
    hoy = timezone.localdate()
    meses = []
    for i in range(5, -1, -1):
        ini = add_months(hoy.replace(day=1), -i)
        fin = add_months(ini, 1)
        base = ordenes.filter(fecha_programada__gte=ini, fecha_programada__lt=fin)
        meses.append((f'{ini:%m/%Y}', base.count(), base.filter(estado__in=['EJECUTADA', 'VALIDADA', 'CERRADA']).count()))
    estados = dict(Ticket.ESTADOS)
    prios = dict(Ticket.PRIORIDADES)
    return {
        'solicitudes': solicitudes,
        'pendientes': tickets.filter(estado__in=Ticket.ABIERTOS).count(),
        'resueltos': resueltos,
        'porcentaje_resuelto': round(resueltos * 100 / solicitudes) if solicitudes else 0,
        'programados': ordenes.filter(estado__in=['PROGRAMADA', 'ASIGNADA', 'EN_PROCESO']).count(),
        'ejecutados': ordenes.filter(estado__in=['EJECUTADA', 'VALIDADA', 'CERRADA']).count(),
        'tiempo_atencion': None if horas is None else round(horas, 1),
        'costo_total': costo_total,
        'recurrentes': equipos_recurrentes().count() if user.has_perm('seguimiento.view_intervencion') else None,
        'satisfaccion': Satisfaccion.objects.filter(ticket__in=tickets).aggregate(a=Avg('calificacion'))['a'],
        'g_estados': {estados[k]: tickets.filter(estado=k).count() for k in estados},
        'g_prioridad': {prios[k]: tickets.filter(prioridad=k).count() for k in prios},
        'g_meses': {'labels': [m[0] for m in meses], 'prog': [m[1] for m in meses], 'ejec': [m[2] for m in meses]},
        'g_costos': {dict(Costo.CONCEPTOS).get(k, 'Repuestos'): v for k, v in por_concepto.items()},
    }


@login_required
def dashboard(request):
    d = indicadores(request.user)
    graficos = {k: d.pop(k) for k in list(d) if k.startswith('g_')}
    u = request.user
    ctx = {
        'd': d, 'graficos': graficos,
        'ultimos': ticket_scope(u, Ticket.objects.select_related('equipo'))[:6],
        'proximos': (PlanMantenimiento.objects.filter(activo=True).select_related('equipo', 'ambiente')[:6]
                     if u.has_perm('gestion.view_planmantenimiento') else []),
    }
    return render(request, 'dashboard.html', ctx)
