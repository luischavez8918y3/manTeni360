import calendar
import datetime

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.auditoria.models import AuditLog
from apps.contactos.models import Tecnico
from apps.core.crud import BootstrapForm, Crud
from apps.core.utils import add_period

from . import services
from .models import OrdenTrabajo, PlanMantenimiento, Ticket
from .scopes import es_tecnico_de, orden_scope, ticket_scope


def _ticket_before(request, obj, creating):
    if creating:
        obj.solicitante, obj.estado = request.user, 'PENDIENTE'


tickets_crud = Crud(
    Ticket, 'ticket', 'Tickets de atención', prefix='tickets',
    columns=['codigo', 'asunto', 'equipo', 'ambiente', 'prioridad', 'estado', 'fecha_registro'],
    search=['codigo', 'asunto', 'descripcion', 'equipo__codigo_patrimonial'],
    filters=['estado', 'prioridad', 'tipo_falla', 'impacto'], select=['equipo', 'ambiente'],
    fields=['equipo', 'ambiente', 'asunto', 'descripcion', 'tipo_falla', 'impacto', 'prioridad'],
    scope=ticket_scope, before_save=_ticket_before,
    after_save=lambda r, o, creating: creating and services.registrar_ticket(o), detail=False, allow_delete=False,
    help_text='Registre la falla indicando el equipo o el ambiente afectado.')
ordenes_crud = Crud(
    OrdenTrabajo, 'orden', 'Órdenes de trabajo', prefix='ordenes',
    columns=['codigo', 'tipo', 'equipo', 'ambiente', 'tecnico', 'fecha_programada', 'estado'],
    search=['codigo', 'equipo__codigo_patrimonial', 'ticket__codigo'], filters=['tipo', 'estado', 'tecnico'],
    select=['equipo', 'ambiente', 'tecnico'], fields=['tipo', 'ticket', 'plan', 'equipo', 'ambiente', 'fecha_programada', 'observaciones'],
    scope=orden_scope, detail=False, allow_delete=False)
planes_crud = Crud(
    PlanMantenimiento, 'plan', 'Planes de mantenimiento', prefix='planes',
    columns=['nombre', 'equipo', 'ambiente', 'frecuencia', 'proxima_fecha', 'estado_programacion', 'activo'],
    search=['nombre', 'actividad', 'equipo__codigo_patrimonial'], filters=['frecuencia', 'activo'],
    select=['equipo', 'ambiente'], fields=['nombre', 'actividad', 'equipo', 'ambiente', 'frecuencia', 'fecha_inicio',
                                           'proxima_fecha', 'tecnico', 'activo'],
    extra_actions=[('Generar orden', 'plan_generar', 'gestion.add_ordentrabajo', 'post')])


@login_required
@require_POST
def plan_generar(request, pk):
    if not request.user.has_perm('gestion.add_ordentrabajo'):
        raise PermissionDenied
    plan = get_object_or_404(PlanMantenimiento, pk=pk)
    try:
        o = services.generar_orden_plan(plan, request.user)
        messages.success(request, f'Orden {o.codigo} generada.')
        return redirect('orden_detail', pk=o.pk)
    except ValidationError as e:
        messages.error(request, ' '.join(e.messages))
        return redirect('plan_list')


                              
class EvaluarForm(BootstrapForm):
    decision = forms.ChoiceField(choices=[('APROBADO', 'Aprobar'), ('OBSERVADO', 'Observar'), ('RECHAZADO', 'Rechazar')],
                                 label='Decisión')
    observacion = forms.CharField(label='Observación', required=False, widget=forms.Textarea(attrs={'rows': 2}))


@login_required
def ticket_detail(request, pk):
    if not request.user.has_perm('gestion.view_ticket'):
        raise PermissionDenied
    t = get_object_or_404(ticket_scope(request.user, Ticket.objects.select_related('equipo', 'ambiente', 'solicitante')), pk=pk)
    u = request.user
    dueno = t.solicitante_id == u.id
    ctx = {
        't': t, 'ordenes': t.ordenes.select_related('tecnico'),
        'historial': AuditLog.objects.filter(modelo='gestion.ticket', objeto_id=str(t.pk))[:30],
        'can_evaluar': u.has_perm('gestion.evaluar_ticket') and t.estado in ('PENDIENTE', 'OBSERVADO'),
        'can_subsanar': dueno and t.estado == 'OBSERVADO',
        'can_generar': u.has_perm('gestion.asignar_tecnico') and t.estado in ('APROBADO', 'REABIERTO'),
        'can_reabrir': t.estado == 'CERRADO' and (dueno or u.has_perm('gestion.reabrir_ticket')),
        'can_calificar': dueno and t.estado == 'CERRADO' and not hasattr(t, 'satisfaccion'),
        'evaluar_form': EvaluarForm(), 'tecnicos': Tecnico.objects.filter(disponible=True),
        'hoy': timezone.localdate(),
    }
    return render(request, 'gestion/ticket_detail.html', ctx)


@login_required
@require_POST
def ticket_accion(request, pk, accion):
    if not request.user.has_perm('gestion.view_ticket'):
        raise PermissionDenied
    t = get_object_or_404(ticket_scope(request.user, Ticket.objects.all()), pk=pk)
    u, p = request.user, request.POST
    try:
        if accion == 'evaluar':
            if not u.has_perm('gestion.evaluar_ticket'):
                raise PermissionDenied
            services.evaluar_ticket(t, u, p.get('decision', ''), p.get('observacion', ''))
        elif accion == 'subsanar':
            if t.solicitante_id != u.id:
                raise PermissionDenied
            services.subsanar_ticket(t, u, p.get('texto', ''))
        elif accion == 'generar':
            if not u.has_perm('gestion.asignar_tecnico'):
                raise PermissionDenied
            tec = Tecnico.objects.filter(pk=p.get('tecnico') or 0).first()
            fecha = datetime.date.fromisoformat(p['fecha']) if p.get('fecha') else None
            o = services.generar_orden(t, u, tec, fecha)
            messages.success(request, f'Orden {o.codigo} generada.')
            return redirect('orden_detail', pk=o.pk)
        elif accion == 'reabrir':
            if not (t.solicitante_id == u.id or u.has_perm('gestion.reabrir_ticket')):
                raise PermissionDenied
            services.reabrir_ticket(t, u, p.get('motivo', ''))
        elif accion == 'calificar':
            from apps.seguimiento.models import Satisfaccion
            if t.solicitante_id != u.id or t.estado != 'CERRADO' or hasattr(t, 'satisfaccion'):
                raise PermissionDenied
            try:
                nota = int(p.get('calificacion', 0))
            except ValueError:
                nota = 0
            if not 1 <= nota <= 5:
                raise ValidationError('La calificación debe ser de 1 a 5.')
            Satisfaccion.objects.create(ticket=t, usuario=u, calificacion=nota, comentario=p.get('comentario', '')[:500])
        else:
            raise PermissionDenied
        messages.success(request, 'Acción registrada.')
    except ValidationError as e:
        messages.error(request, ' '.join(e.messages))
    except ValueError:
        messages.error(request, 'Datos no válidos.')
    return redirect('ticket_detail', pk=t.pk)


                             
class CerrarForm(BootstrapForm):
    solucion = forms.CharField(label='Solución aplicada', widget=forms.Textarea(attrs={'rows': 2}))
    resultado = forms.ChoiceField(choices=[('RESUELTO', 'Resuelto'), ('PARCIAL', 'Parcial'), ('NO_RESUELTO', 'No resuelto')])


def _puede_operar(user, orden):
    return es_tecnico_de(user, orden) or user.has_perm('gestion.asignar_tecnico')


@login_required
def orden_detail(request, pk):
    if not request.user.has_perm('gestion.view_ordentrabajo'):
        raise PermissionDenied
    o = get_object_or_404(orden_scope(request.user, OrdenTrabajo.objects.select_related(
        'equipo', 'ambiente', 'tecnico', 'ticket', 'plan')), pk=pk)
    u = request.user
    editable = o.estado in ('ASIGNADA', 'EN_PROCESO', 'EJECUTADA') and _puede_operar(u, o)
    dueno = bool(o.ticket and o.ticket.solicitante_id == u.id)
    ctx = {
        'o': o, 'editable': editable, 'intervenciones': o.intervenciones.all(), 'repuestos': o.repuestos.all(),
        'costos': o.costos.all(), 'evidencias': o.evidencias.all(),
        'can_asignar': u.has_perm('gestion.asignar_tecnico') and o.estado in ('PROGRAMADA', 'ASIGNADA', 'EN_PROCESO'),
        'can_iniciar': o.estado == 'ASIGNADA' and _puede_operar(u, o),
        'can_diagnosticar': o.estado in ('ASIGNADA', 'EN_PROCESO') and _puede_operar(u, o),
        'can_ejecutar': o.estado == 'EN_PROCESO' and _puede_operar(u, o),
        'can_validar': o.estado == 'EJECUTADA' and u.has_perm('gestion.validar_orden') and (
            u.has_perm('gestion.asignar_tecnico') or dueno),
        'can_cerrar': o.estado == 'VALIDADA' and u.has_perm('gestion.cerrar_orden'),
        'can_costos': u.has_perm('seguimiento.view_costo'),
        'tecnicos': Tecnico.objects.filter(disponible=True), 'cerrar_form': CerrarForm(),
        'historial': AuditLog.objects.filter(modelo='gestion.ordentrabajo', objeto_id=str(o.pk))[:30],
    }
    return render(request, 'gestion/orden_detail.html', ctx)


@login_required
@require_POST
def orden_accion(request, pk, accion):
    if not request.user.has_perm('gestion.view_ordentrabajo'):
        raise PermissionDenied
    o = get_object_or_404(orden_scope(request.user, OrdenTrabajo.objects.all()), pk=pk)
    u, p = request.user, request.POST
    try:
        if accion == 'asignar':
            if not u.has_perm('gestion.asignar_tecnico'):
                raise PermissionDenied
            services.asignar_tecnico(o, get_object_or_404(Tecnico, pk=p.get('tecnico') or 0), u)
        elif accion in ('iniciar', 'diagnostico', 'ejecutar'):
            if not _puede_operar(u, o):
                raise PermissionDenied
            if accion == 'iniciar':
                services.iniciar_orden(o, u)
            elif accion == 'diagnostico':
                services.registrar_diagnostico(o, p.get('diagnostico', ''), p.get('acciones', ''))
            else:
                services.ejecutar_orden(o, u)
        elif accion == 'validar':
            dueno = bool(o.ticket and o.ticket.solicitante_id == u.id)
            if not (u.has_perm('gestion.validar_orden') and (u.has_perm('gestion.asignar_tecnico') or dueno)):
                raise PermissionDenied
            services.validar_orden(o, u)
        elif accion == 'cerrar':
            if not u.has_perm('gestion.cerrar_orden'):
                raise PermissionDenied
            services.cerrar_orden(o, u, p.get('solucion', ''), p.get('resultado', ''))
        else:
            raise PermissionDenied
        messages.success(request, 'Acción registrada.')
    except ValidationError as e:
        messages.error(request, ' '.join(e.messages))
    return redirect('orden_detail', pk=o.pk)


                                            
@login_required
def calendario(request):
    if not request.user.has_perm('gestion.view_planmantenimiento'):
        raise PermissionDenied
    hoy = timezone.localdate()
    try:
        y, m = map(int, request.GET.get('mes', f'{hoy.year}-{hoy.month}').split('-'))
        primero = datetime.date(y, m, 1)
    except ValueError:
        primero = hoy.replace(day=1)
    ultimo = primero.replace(day=calendar.monthrange(primero.year, primero.month)[1])
    eventos = {}
    for pl in PlanMantenimiento.objects.filter(activo=True).select_related('equipo', 'ambiente'):
        f = pl.proxima_fecha
        while f <= ultimo:
            if f >= primero and not pl.ordenes.filter(fecha_programada=f).exists():
                eventos.setdefault(f, []).append({'txt': pl.nombre, 'cls': 'danger' if f < hoy else 'info text-dark',
                                                  'url': '/planes/'})
            f = add_period(f, pl.frecuencia)
    for o in orden_scope(request.user, OrdenTrabajo.objects.filter(fecha_programada__range=(primero, ultimo))):
        hecho = o.estado in ('EJECUTADA', 'VALIDADA', 'CERRADA')
        eventos.setdefault(o.fecha_programada, []).append({
            'txt': o.codigo, 'cls': 'success' if hecho else ('danger' if o.fecha_programada < hoy else 'primary'),
            'url': f'/ordenes/{o.pk}/'})
    semanas = [[{'dia': d, 'ev': eventos.get(d, []), 'fuera': d.month != primero.month, 'hoy': d == hoy} for d in sem]
               for sem in calendar.Calendar(0).monthdatescalendar(primero.year, primero.month)]
    ant = (primero - datetime.timedelta(days=1)).replace(day=1)
    sig = ultimo + datetime.timedelta(days=1)
    return render(request, 'gestion/calendario.html', {
        'semanas': semanas, 'primero': primero, 'ant': f'{ant.year}-{ant.month}', 'sig': f'{sig.year}-{sig.month}',
        'dias': ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']})
