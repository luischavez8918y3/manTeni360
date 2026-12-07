import io

import qrcode
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from apps.core.crud import Crud

from .models import Ambiente, Equipo, Tecnico

ambientes_crud = Crud(
    Ambiente, 'ambiente', 'Ambientes', columns=['codigo', 'nombre', 'tipo', 'ubicacion', 'activo'],
    search=['codigo', 'nombre', 'ubicacion'], filters=['tipo', 'activo'], select=['responsable'], exclude=[])
equipos_crud = Crud(
    Equipo, 'equipo', 'Equipos y bienes', prefix='equipos',
    columns=[
        'codigo_interno', 'descripcion', 'categoria', 'ambiente',
        ('Ubicación', lambda equipo: equipo.ubicacion_completa),
        'codigo_patrimonial', 'estado',
    ],
    search=['codigo_interno', 'codigo_patrimonial', 'descripcion', 'marca', 'modelo', 'serie',
            'ambiente__nombre', 'ambiente__ubicacion'],
    filters=['categoria', 'estado', 'ambiente', 'activo'], select=['ambiente'], exclude=[],
    extra_actions=[('Historial', 'equipo_historial', 'seguimiento.view_intervencion'),
                   ('Etiqueta QR', 'equipo_qr', 'contactos.view_equipo')])
tecnicos_crud = Crud(
    Tecnico, 'tecnico', 'Técnicos', columns=['nombre_completo', 'especialidad', 'telefono', 'disponibilidad', 'disponible'],
    prefix='tecnicos', search=['nombres', 'apellidos', 'especialidad'], filters=['disponible'], exclude=[])


@login_required
@permission_required('contactos.view_equipo', raise_exception=True)
def equipo_qr(request, pk):
    """Etiqueta QR del equipo: apunta a su ficha en el sistema."""
    eq = get_object_or_404(Equipo, pk=pk)
    img = qrcode.make(request.build_absolute_uri(f'/equipos/{eq.pk}/'))
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return HttpResponse(buf.getvalue(), content_type='image/png')
