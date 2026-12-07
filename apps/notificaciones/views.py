from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.core.utils import users_with_perm

from .models import Notificacion
from .utils import notify


@login_required
def lista(request):
    from django.core.paginator import Paginator
    page = Paginator(Notificacion.objects.filter(usuario=request.user), 15).get_page(request.GET.get('page'))
    return render(request, 'notificaciones/lista.html', {'page_obj': page})


@login_required
def abrir(request, pk):
    n = get_object_or_404(Notificacion, pk=pk, usuario=request.user)
    n.leida = True
    n.save(update_fields=['leida'])
    return redirect(n.url or 'notificaciones')


@login_required
@require_POST
def marcar_todas(request):
    Notificacion.objects.filter(usuario=request.user, leida=False).update(leida=True)
    return redirect('notificaciones')


def generar_alertas():
    """Avisa mantenimientos próximos o vencidos (RF-MA08). Devuelve la cantidad de avisos."""
    from apps.gestion.models import OrdenTrabajo, PlanMantenimiento
    hoy = timezone.localdate()
    limite = hoy + timedelta(days=settings.ALERTA_DIAS)
    gestores = list(users_with_perm('gestion.asignar_tecnico'))
    n = 0
    for pl in PlanMantenimiento.objects.filter(activo=True, proxima_fecha__lte=limite).select_related('tecnico__usuario'):
        estado = 'VENCIDO' if pl.proxima_fecha < hoy else 'próximo'
        titulo = f'Mantenimiento {estado}: {pl.nombre}'
        if Notificacion.objects.filter(titulo=titulo[:120], creada__date=hoy).exists():
            continue
        dest = gestores + ([pl.tecnico.usuario] if pl.tecnico and pl.tecnico.usuario else [])
        notify(dest, titulo, f'Programado para {pl.proxima_fecha:%d/%m/%Y}', '/planes/')
        n += 1
    abiertas = OrdenTrabajo.objects.filter(fecha_programada__lt=hoy, estado__in=['PROGRAMADA', 'ASIGNADA', 'EN_PROCESO'])
    for o in abiertas.select_related('tecnico__usuario'):
        titulo = f'Orden vencida: {o.codigo}'
        if Notificacion.objects.filter(titulo=titulo, creada__date=hoy).exists():
            continue
        dest = gestores + ([o.tecnico.usuario] if o.tecnico and o.tecnico.usuario else [])
        notify(dest, titulo, f'Programada para {o.fecha_programada:%d/%m/%Y}', f'/ordenes/{o.pk}/')
        n += 1
    return n


@login_required
@require_POST
def alertas(request):
    if not request.user.has_perm('gestion.asignar_tecnico'):
        raise PermissionDenied
    messages.success(request, f'Se generaron {generar_alertas()} aviso(s).')
    return redirect('notificaciones')
