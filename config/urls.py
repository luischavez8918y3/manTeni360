from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('', include('apps.dashboard.urls')),
    path('', include('apps.usuarios.urls')),
    path('', include('apps.contactos.urls')),
    path('', include('apps.gestion.urls')),
    path('', include('apps.seguimiento.urls')),
    path('', include('apps.notificaciones.urls')),
    path('', include('apps.reportes.urls')),
    path('', include('apps.auditoria.urls')),
    path('api/', include('apps.api.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
