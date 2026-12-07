"""Flujo: solicitud -> evaluación -> orden -> diagnóstico/intervención -> validación -> cierre (RF-MA09..MA22)."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.core.utils import add_period, users_with_perm
from apps.notificaciones.utils import notify

from .models import OrdenTrabajo, Ticket


def _url_t(t):
    return reverse('ticket_detail', args=[t.pk])


def _url_o(o):
    return reverse('orden_detail', args=[o.pk])


def registrar_ticket(ticket):
    notify(users_with_perm('gestion.evaluar_ticket'), 'Nueva solicitud de atención',
           f'{ticket.codigo}: {ticket.asunto}', _url_t(ticket))


@transaction.atomic
def evaluar_ticket(ticket, user, decision, observacion=''):
    if ticket.estado not in ('PENDIENTE', 'OBSERVADO'):
        raise ValidationError('Solo se evalúan solicitudes pendientes u observadas.')
    if decision not in ('APROBADO', 'OBSERVADO', 'RECHAZADO'):
        raise ValidationError('Decisión no válida.')
    if decision != 'APROBADO' and not observacion.strip():
        raise ValidationError('Indique el motivo al observar o rechazar la solicitud.')
    ticket.estado, ticket.evaluado_por = decision, user
    ticket.fecha_evaluacion, ticket.observacion_evaluacion = timezone.now(), observacion
    ticket.save()
    notify([ticket.solicitante], f'Solicitud {ticket.get_estado_display().lower()}', ticket.codigo, _url_t(ticket))


@transaction.atomic
def subsanar_ticket(ticket, user, texto):
    if ticket.estado != 'OBSERVADO':
        raise ValidationError('La solicitud no está observada.')
    if not texto.strip():
        raise ValidationError('Escriba la subsanación.')
    ticket.descripcion += f'\n[Subsanación {timezone.localdate():%d/%m/%Y}]: {texto.strip()}'
    ticket.estado = 'PENDIENTE'
    ticket.save()
    notify(users_with_perm('gestion.evaluar_ticket'), 'Solicitud subsanada', ticket.codigo, _url_t(ticket))


@transaction.atomic
def generar_orden(ticket, user, tecnico=None, fecha=None):
    if ticket.estado not in ('APROBADO', 'REABIERTO'):
        raise ValidationError('Solo se generan órdenes de solicitudes aprobadas o reabiertas.')
    if ticket.ordenes.exclude(estado='CERRADA').exists():
        raise ValidationError('La solicitud ya tiene una orden en curso.')
    orden = OrdenTrabajo.objects.create(
        tipo='CORRECTIVO', ticket=ticket, equipo=ticket.equipo, ambiente=ticket.ambiente,
        fecha_programada=fecha or timezone.localdate(), estado='PROGRAMADA')
    ticket.estado = 'EN_ATENCION'
    ticket.save()
    if tecnico:
        asignar_tecnico(orden, tecnico, user)
    return orden


@transaction.atomic
def asignar_tecnico(orden, tecnico, user):
    if orden.estado not in ('PROGRAMADA', 'ASIGNADA', 'EN_PROCESO'):
        raise ValidationError('La orden ya no admite cambio de técnico.')
    if not tecnico.disponible:
        raise ValidationError('El técnico seleccionado no está disponible.')
    orden.tecnico = tecnico
    if orden.estado == 'PROGRAMADA':
        orden.estado = 'ASIGNADA'
    orden.save()
    if tecnico.usuario:
        notify([tecnico.usuario], 'Orden de trabajo asignada', f'{orden.codigo}', _url_o(orden))


@transaction.atomic
def iniciar_orden(orden, user):
    if orden.estado != 'ASIGNADA':
        raise ValidationError('Asigne un técnico antes de iniciar la orden.')
    orden.estado, orden.fecha_inicio = 'EN_PROCESO', timezone.now()
    orden.save()
    if orden.equipo and orden.equipo.estado == 'OPERATIVO':
        orden.equipo.estado = 'EN_MANTENIMIENTO'
        orden.equipo.save()


@transaction.atomic
def registrar_diagnostico(orden, diagnostico, acciones=''):
    if orden.estado not in ('ASIGNADA', 'EN_PROCESO'):
        raise ValidationError('La orden no admite diagnóstico en su estado actual.')
    if not diagnostico.strip():
        raise ValidationError('Describa el diagnóstico.')
    orden.diagnostico, orden.acciones_recomendadas = diagnostico, acciones
    orden.save()


@transaction.atomic
def ejecutar_orden(orden, user):
    if orden.estado != 'EN_PROCESO':
        raise ValidationError('La orden debe estar en proceso.')
    if not orden.diagnostico.strip():
        raise ValidationError('Registre el diagnóstico antes de finalizar.')
    if not orden.intervenciones.exists():
        raise ValidationError('Registre al menos una intervención antes de finalizar.')
    orden.estado, orden.fecha_fin = 'EJECUTADA', timezone.now()
    orden.save()
    dest = list(users_with_perm('gestion.cerrar_orden'))
    if orden.ticket:
        dest.append(orden.ticket.solicitante)
    notify(dest, 'Atención realizada: pendiente de validación', orden.codigo, _url_o(orden))


@transaction.atomic
def validar_orden(orden, user):
    if orden.estado != 'EJECUTADA':
        raise ValidationError('Solo se validan órdenes ejecutadas.')
    orden.estado, orden.validado_por, orden.fecha_validacion = 'VALIDADA', user, timezone.now()
    orden.save()
    if orden.equipo and orden.equipo.estado == 'EN_MANTENIMIENTO':
        orden.equipo.estado = 'OPERATIVO'
        orden.equipo.save()
    notify(users_with_perm('gestion.cerrar_orden'), 'Orden validada: lista para cierre', orden.codigo, _url_o(orden))


@transaction.atomic
def cerrar_orden(orden, user, solucion, resultado):
    if orden.estado != 'VALIDADA':
        raise ValidationError('La orden debe estar validada para cerrarse.')
    if not solucion.strip() or resultado not in ('RESUELTO', 'PARCIAL', 'NO_RESUELTO'):
        raise ValidationError('Registre la solución y el resultado.')
    ahora = timezone.now()
    orden.estado, orden.solucion, orden.resultado, orden.fecha_cierre = 'CERRADA', solucion, resultado, ahora
    orden.save()
    t = orden.ticket
    if t:
        t.estado, t.solucion, t.resultado, t.fecha_cierre = 'CERRADO', solucion, resultado, ahora
        t.save()
        notify([t.solicitante], 'Su solicitud fue atendida: califique el servicio', t.codigo, _url_t(t))


@transaction.atomic
def reabrir_ticket(ticket, user, motivo):
    if ticket.estado != 'CERRADO':
        raise ValidationError('Solo se reabren tickets cerrados.')
    if not motivo.strip():
        raise ValidationError('Indique por qué persiste la falla.')
    ticket.estado, ticket.fecha_cierre = 'REABIERTO', None
    ticket.reaperturas += 1
    ticket.descripcion += f'\n[Reapertura {timezone.localdate():%d/%m/%Y}]: {motivo.strip()}'
    ticket.save()
    notify(users_with_perm('gestion.asignar_tecnico'), 'Ticket reabierto', ticket.codigo, _url_t(ticket))


@transaction.atomic
def generar_orden_plan(plan, user):
    if not plan.activo:
        raise ValidationError('El plan está inactivo.')
    if plan.ordenes.filter(fecha_programada=plan.proxima_fecha).exists():
        raise ValidationError('Ya existe una orden para la fecha programada de este plan.')
    orden = OrdenTrabajo.objects.create(
        tipo='PREVENTIVO', plan=plan, equipo=plan.equipo, ambiente=plan.ambiente,
        fecha_programada=plan.proxima_fecha, observaciones=plan.actividad)
    plan.proxima_fecha = add_period(plan.proxima_fecha, plan.frecuencia)
    plan.save()
    if plan.tecnico and plan.tecnico.disponible:
        asignar_tecnico(orden, plan.tecnico, user)
    return orden
