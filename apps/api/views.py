from rest_framework import mixins, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.contactos.models import Ambiente, Equipo, Tecnico
from apps.core.middleware import set_current
from apps.gestion.models import OrdenTrabajo, PlanMantenimiento, Ticket
from apps.gestion.scopes import orden_scope, ticket_scope
from apps.gestion import services
from apps.notificaciones.models import Notificacion

from . import serializers as s


class AuditMixin:
    """Registra en la auditoría al usuario autenticado por JWT/sesión."""

    def initial(self, request, *a, **k):
        super().initial(request, *a, **k)
        set_current(request.user)


class Base(AuditMixin, viewsets.ModelViewSet):
    pass


class AmbienteViewSet(Base):
    queryset, serializer_class = Ambiente.objects.all(), s.AmbienteSerializer


class EquipoViewSet(Base):
    queryset, serializer_class = Equipo.objects.select_related('ambiente'), s.EquipoSerializer


class TecnicoViewSet(Base):
    queryset, serializer_class = Tecnico.objects.all(), s.TecnicoSerializer


class PlanViewSet(Base):
    queryset, serializer_class = PlanMantenimiento.objects.all(), s.PlanSerializer


class TicketViewSet(AuditMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin,
                    mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = s.TicketSerializer
    queryset = Ticket.objects.all()

    def get_queryset(self):
        qs = ticket_scope(self.request.user, Ticket.objects.all())
        estado = self.request.query_params.get('estado')
        return qs.filter(estado=estado) if estado else qs

    def perform_create(self, serializer):
        t = serializer.save(solicitante=self.request.user, estado='PENDIENTE')
        services.registrar_ticket(t)


class OrdenViewSet(AuditMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = s.OrdenSerializer
    queryset = OrdenTrabajo.objects.all()

    def get_queryset(self):
        return orden_scope(self.request.user, OrdenTrabajo.objects.all())


class NotificacionViewSet(AuditMixin, mixins.ListModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = s.NotificacionSerializer
    permission_classes = [IsAuthenticated]
    queryset = Notificacion.objects.none()

    def get_queryset(self):
        return Notificacion.objects.filter(usuario=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resumen(request):
    from apps.dashboard.views import indicadores
    d = indicadores(request.user)
    return Response({k: v for k, v in d.items() if not k.startswith('g_')})
