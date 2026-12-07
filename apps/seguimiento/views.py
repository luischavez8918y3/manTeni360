import mimetypes

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.forms import modelform_factory
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.contactos.models import Equipo
from apps.core.crud import BootstrapModelForm, Crud, formfield_cb
from apps.gestion.models import OrdenTrabajo
from apps.gestion.scopes import es_tecnico_de, orden_scope

from .models import Costo, Evidencia, Intervencion, Repuesto, Satisfaccion
from .services import equipos_recurrentes

KINDS = {
    'intervencion': (Intervencion, ['fecha', 'descripcion', 'horas'], 'Registrar intervención'),
    'repuesto': (Repuesto, ['nombre', 'cantidad', 'costo_unitario'], 'Registrar repuesto o material'),
    'costo': (Costo, ['concepto', 'descripcion', 'monto'], 'Registrar costo'),
    'evidencia': (Evidencia, ['momento', 'archivo', 'descripcion'], 'Adjuntar evidencia'),
}


def _orden_operable(request, pk, kind, accion):
    orden = get_object_or_404(orden_scope(request.user, OrdenTrabajo.objects.all()), pk=pk)
    model = KINDS[kind][0]
    perm = f'seguimiento.{accion}_{model._meta.model_name}'
    if not request.user.has_perm(perm):
        raise PermissionDenied
    if orden.estado not in ('ASIGNADA', 'EN_PROCESO', 'EJECUTADA'):
        raise PermissionDenied
    if not (es_tecnico_de(request.user, orden) or request.user.has_perm('gestion.asignar_tecnico')):
        raise PermissionDenied
    return orden


@login_required
def agregar(request, pk, kind):
    if kind not in KINDS:
        raise Http404
    orden = _orden_operable(request, pk, kind, 'add')
    model, fields, titulo = KINDS[kind]
    Form = modelform_factory(model, form=BootstrapModelForm, fields=fields, formfield_callback=formfield_cb)
    form = Form(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.orden = orden
        if kind == 'intervencion':
            obj.registrado_por = request.user
        obj.save()
        messages.success(request, 'Registro agregado.')
        return redirect('orden_detail', pk=orden.pk)
    return render(request, 'crud/form.html', {'form': form, 'titulo': titulo, 'cancel_url': f'/ordenes/{orden.pk}/',
                                              'creating': True, 'multipart': True})


@login_required
@require_POST
def quitar(request, pk, kind, child):
    if kind not in KINDS:
        raise Http404
    orden = _orden_operable(request, pk, kind, 'delete')
    get_object_or_404(KINDS[kind][0], pk=child, orden=orden).delete()
    messages.success(request, 'Registro eliminado.')
    return redirect('orden_detail', pk=orden.pk)


@login_required
def evidencia_archivo(request, pk):
    """Las evidencias solo se descargan con sesión y acceso a la orden (no hay /media/ público)."""
    ev = get_object_or_404(Evidencia, pk=pk)
    get_object_or_404(orden_scope(request.user, OrdenTrabajo.objects.all()), pk=ev.orden_id)
    if not request.user.has_perm('seguimiento.view_evidencia') and not request.user.has_perm('gestion.view_ordentrabajo'):
        raise PermissionDenied
    ctype = mimetypes.guess_type(ev.archivo.name)[0] or 'application/octet-stream'
    response = FileResponse(ev.archivo.open('rb'), content_type=ctype)
    response['X-Content-Type-Options'] = 'nosniff'
    response['Content-Security-Policy'] = "default-src 'none'; sandbox"
    return response


@login_required
def equipo_historial(request, pk):
    if not request.user.has_perm('contactos.view_equipo') or not request.user.has_perm('seguimiento.view_intervencion'):
        raise PermissionDenied
    eq = get_object_or_404(Equipo, pk=pk)
    ordenes = eq.ordenes.prefetch_related('intervenciones', 'costos', 'repuestos').select_related('tecnico')
    return render(request, 'seguimiento/equipo_historial.html', {
        'eq': eq, 'ordenes': ordenes, 'ver_costos': request.user.has_perm('seguimiento.view_costo')})


@login_required
def recurrencia(request):
    if not request.user.has_perm('contactos.view_equipo') or not request.user.has_perm('seguimiento.view_intervencion'):
        raise PermissionDenied
    return render(request, 'seguimiento/recurrencia.html', {'equipos': equipos_recurrentes()})


def _scope_sat(user, qs):
    return qs if user.has_perm('gestion.ver_reportes') else qs.filter(ticket__solicitante=user)


satisfaccion_crud = Crud(
    Satisfaccion, 'satisfaccion', 'Satisfacción del servicio', prefix='satisfaccion',
    columns=['ticket', 'calificacion', 'comentario', 'usuario', 'fecha'], search=['ticket__codigo', 'comentario'],
    filters=['calificacion'], select=['ticket', 'usuario'], scope=_scope_sat,
    allow_add=False, allow_edit=False, allow_delete=False, detail=False, exclude=[])
