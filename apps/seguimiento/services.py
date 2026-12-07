from datetime import timedelta

from django.conf import settings
from django.db.models import Count, Q
from django.utils import timezone

from apps.contactos.models import Equipo


def equipos_recurrentes():
    """Equipos con fallas frecuentes (RF-MA25): >= RECURRENCIA_MIN tickets en RECURRENCIA_DIAS."""
    desde = timezone.now() - timedelta(days=settings.RECURRENCIA_DIAS)
    cond = Q(tickets__fecha_registro__gte=desde) & ~Q(tickets__estado='RECHAZADO')
    return (Equipo.objects.annotate(fallas=Count('tickets', filter=cond, distinct=True))
            .filter(fallas__gte=settings.RECURRENCIA_MIN).order_by('-fallas'))
