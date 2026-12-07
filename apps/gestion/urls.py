from django.urls import path

from . import views

urlpatterns = views.tickets_crud.urls() + views.ordenes_crud.urls() + views.planes_crud.urls() + [
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('tickets/<int:pk>/<str:accion>/', views.ticket_accion, name='ticket_accion'),
    path('ordenes/<int:pk>/', views.orden_detail, name='orden_detail'),
    path('ordenes/<int:pk>/accion/<str:accion>/', views.orden_accion, name='orden_accion'),
    path('planes/<int:pk>/generar/', views.plan_generar, name='plan_generar'),
    path('calendario/', views.calendario, name='calendario'),
]
