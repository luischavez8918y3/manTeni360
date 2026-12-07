from django.urls import path

from . import views

urlpatterns = [
    path('notificaciones/', views.lista, name='notificaciones'),
    path('notificaciones/<int:pk>/abrir/', views.abrir, name='notificacion_abrir'),
    path('notificaciones/leer-todas/', views.marcar_todas, name='notificaciones_leer'),
    path('notificaciones/alertas/', views.alertas, name='notificaciones_alertas'),
]
