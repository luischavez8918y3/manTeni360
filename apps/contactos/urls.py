from django.urls import path

from . import views

urlpatterns = (views.ambientes_crud.urls() + views.equipos_crud.urls() + views.tecnicos_crud.urls()
               + [path('equipos/<int:pk>/qr/', views.equipo_qr, name='equipo_qr')])
