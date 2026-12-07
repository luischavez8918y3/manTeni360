from django.urls import path

from . import views

urlpatterns = views.satisfaccion_crud.urls() + [
    path('ordenes/<int:pk>/agregar/<str:kind>/', views.agregar, name='orden_agregar'),
    path('ordenes/<int:pk>/quitar/<str:kind>/<int:child>/', views.quitar, name='orden_quitar'),
    path('evidencias/<int:pk>/archivo/', views.evidencia_archivo, name='evidencia_archivo'),
    path('equipos/<int:pk>/historial/', views.equipo_historial, name='equipo_historial'),
    path('recurrencia/', views.recurrencia, name='recurrencia'),
]
