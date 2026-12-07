from django.urls import path

from . import views

urlpatterns = [
    path('reportes/', views.indice, name='reportes'),
    path('reportes/<str:tipo>/<str:formato>/', views.descargar, name='reporte_descargar'),
    path('ordenes/<int:pk>/pdf/', views.orden_pdf, name='orden_pdf'),
]
