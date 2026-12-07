from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views as v

router = DefaultRouter()
router.register('ambientes', v.AmbienteViewSet)
router.register('equipos', v.EquipoViewSet)
router.register('tecnicos', v.TecnicoViewSet)
router.register('planes', v.PlanViewSet)
router.register('tickets', v.TicketViewSet)
router.register('ordenes', v.OrdenViewSet)
router.register('notificaciones', v.NotificacionViewSet)

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('resumen/', v.resumen, name='api_resumen'),
    path('', include(router.urls)),
]
