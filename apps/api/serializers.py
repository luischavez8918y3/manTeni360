from rest_framework import serializers

from apps.contactos.models import Ambiente, Equipo, Tecnico
from apps.gestion.models import OrdenTrabajo, PlanMantenimiento, Ticket
from apps.notificaciones.models import Notificacion


class AmbienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ambiente
        fields = ['id', 'codigo', 'nombre', 'tipo', 'ubicacion', 'activo']


class EquipoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipo
        fields = ['id', 'codigo_interno', 'codigo_patrimonial', 'descripcion', 'categoria', 'marca', 'modelo', 'serie', 'ambiente',
                  'estado', 'sujeto_mantenimiento', 'activo']


class TecnicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tecnico
        fields = ['id', 'nombres', 'apellidos', 'especialidad', 'disponible']


class PlanSerializer(serializers.ModelSerializer):
    estado_programacion = serializers.ReadOnlyField()

    class Meta:
        model = PlanMantenimiento
        fields = ['id', 'nombre', 'actividad', 'equipo', 'ambiente', 'frecuencia', 'fecha_inicio', 'proxima_fecha',
                  'tecnico', 'activo', 'estado_programacion']

    def validate(self, d):
        if not d.get('equipo') and not d.get('ambiente') and not self.instance:
            raise serializers.ValidationError('Indique un equipo o un ambiente.')
        return d


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'codigo', 'equipo', 'ambiente', 'asunto', 'descripcion', 'tipo_falla', 'impacto', 'prioridad',
                  'estado', 'solicitante', 'fecha_registro', 'fecha_cierre', 'solucion', 'resultado']
        read_only_fields = ['codigo', 'estado', 'solicitante', 'fecha_registro', 'fecha_cierre', 'solucion', 'resultado']

    def validate(self, d):
        if not self.instance and not d.get('equipo') and not d.get('ambiente'):
            raise serializers.ValidationError('Indique un equipo o un ambiente.')
        return d


class OrdenSerializer(serializers.ModelSerializer):
    costo_total = serializers.SerializerMethodField()

    class Meta:
        model = OrdenTrabajo
        fields = ['id', 'codigo', 'tipo', 'ticket', 'plan', 'equipo', 'ambiente', 'tecnico', 'estado',
                  'fecha_programada', 'fecha_inicio', 'fecha_fin', 'diagnostico', 'resultado', 'fecha_cierre',
                  'costo_total']

    def get_costo_total(self, obj):
        req = self.context.get('request')
        if req and req.user.has_perm('seguimiento.view_costo'):
            return str(obj.costo_total)
        return None


class NotificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacion
        fields = ['id', 'titulo', 'mensaje', 'url', 'leida', 'creada']
        read_only_fields = ['titulo', 'mensaje', 'url', 'creada']
