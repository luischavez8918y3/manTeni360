from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.contactos.models import Ambiente, Equipo, Tecnico

TIPOS_MANT = [('PREVENTIVO', 'Preventivo'), ('CORRECTIVO', 'Correctivo')]
FRECUENCIAS = [('DIARIA', 'Diaria'), ('SEMANAL', 'Semanal'), ('MENSUAL', 'Mensual'),
               ('TRIMESTRAL', 'Trimestral'), ('ANUAL', 'Anual')]


class PlanMantenimiento(models.Model):
    nombre = models.CharField(max_length=120)
    actividad = models.TextField('actividades a realizar')
    equipo = models.ForeignKey(Equipo, null=True, blank=True, on_delete=models.CASCADE, related_name='planes')
    ambiente = models.ForeignKey(Ambiente, null=True, blank=True, on_delete=models.CASCADE, related_name='planes')
    frecuencia = models.CharField(max_length=12, choices=FRECUENCIAS, default='MENSUAL')
    fecha_inicio = models.DateField('fecha de inicio')
    proxima_fecha = models.DateField('próxima ejecución', null=True, blank=True)
    tecnico = models.ForeignKey(Tecnico, null=True, blank=True, on_delete=models.SET_NULL, related_name='planes',
                                verbose_name='técnico')
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['proxima_fecha']
        verbose_name = 'plan de mantenimiento'
        verbose_name_plural = 'planes de mantenimiento'

    def clean(self):
        if not self.equipo_id and not self.ambiente_id:
            raise ValidationError('Seleccione un equipo o un ambiente.')
        if self.equipo_id and self.ambiente_id and self.equipo.ambiente_id != self.ambiente_id:
            raise ValidationError({'ambiente': 'El ambiente debe coincidir con el ambiente asignado al equipo.'})

    def save(self, *a, **k):
        self.clean()
        if not self.proxima_fecha:
            self.proxima_fecha = self.fecha_inicio
        super().save(*a, **k)

    @property
    def estado_programacion(self):
        from django.conf import settings as s
        if not self.activo:
            return 'Inactivo'
        dias = (self.proxima_fecha - timezone.localdate()).days
        return 'Vencido' if dias < 0 else ('Próximo' if dias <= s.ALERTA_DIAS else 'Vigente')

    def __str__(self):
        return self.nombre


class Ticket(models.Model):
    PRIORIDADES = [('BAJA', 'Baja'), ('MEDIA', 'Media'), ('ALTA', 'Alta'), ('CRITICA', 'Crítica')]
    IMPACTOS = [('BAJO', 'Bajo'), ('MEDIO', 'Medio'), ('ALTO', 'Alto')]
    FALLAS = [('ELECTRICA', 'Eléctrica'), ('MECANICA', 'Mecánica'), ('SOFTWARE', 'Software / sistema'),
              ('RED', 'Red y comunicaciones'), ('MOBILIARIO', 'Mobiliario'),
              ('INFRAESTRUCTURA', 'Infraestructura'), ('OTRA', 'Otra')]
    ESTADOS = [('PENDIENTE', 'Pendiente de evaluación'), ('OBSERVADO', 'Observado'), ('RECHAZADO', 'Rechazado'),
               ('APROBADO', 'Aprobado'), ('EN_ATENCION', 'En atención'), ('CERRADO', 'Cerrado'),
               ('REABIERTO', 'Reabierto')]
    ABIERTOS = ['PENDIENTE', 'OBSERVADO', 'APROBADO', 'EN_ATENCION', 'REABIERTO']

    codigo = models.CharField('código', max_length=20, unique=True, null=True, blank=True, editable=False)
    solicitante = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='tickets')
    equipo = models.ForeignKey(Equipo, null=True, blank=True, on_delete=models.PROTECT, related_name='tickets')
    ambiente = models.ForeignKey(Ambiente, null=True, blank=True, on_delete=models.PROTECT, related_name='tickets')
    asunto = models.CharField(max_length=150)
    descripcion = models.TextField('descripción')
    tipo_falla = models.CharField('tipo de falla', max_length=16, choices=FALLAS, default='OTRA')
    impacto = models.CharField(max_length=6, choices=IMPACTOS, default='MEDIO')
    prioridad = models.CharField(max_length=8, choices=PRIORIDADES, default='MEDIA')
    estado = models.CharField(max_length=12, choices=ESTADOS, default='PENDIENTE')
    fecha_registro = models.DateTimeField('registrado', auto_now_add=True)
    evaluado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='tickets_evaluados')
    fecha_evaluacion = models.DateTimeField(null=True, blank=True)
    observacion_evaluacion = models.TextField('observación de evaluación', blank=True)
    solucion = models.TextField('solución', blank=True)
    resultado = models.CharField(max_length=12, blank=True,
                                 choices=[('RESUELTO', 'Resuelto'), ('PARCIAL', 'Parcial'), ('NO_RESUELTO', 'No resuelto')])
    fecha_cierre = models.DateTimeField('cerrado', null=True, blank=True)
    reaperturas = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-fecha_registro']
        permissions = [('evaluar_ticket', 'Puede aprobar, observar o rechazar solicitudes'),
                       ('reabrir_ticket', 'Puede reabrir tickets'),
                       ('ver_reportes', 'Puede generar reportes y ver todos los indicadores')]

    def clean(self):
        if not self.equipo_id and not self.ambiente_id:
            raise ValidationError('Seleccione un equipo o un ambiente.')
        if self.equipo_id and self.ambiente_id and self.equipo.ambiente_id != self.ambiente_id:
            raise ValidationError({'ambiente': 'El ambiente debe coincidir con el ambiente asignado al equipo.'})

    def save(self, *a, **k):
        if self.equipo_id and not self.ambiente_id:
            self.ambiente_id = self.equipo.ambiente_id
        self.clean()
        super().save(*a, **k)
        if not self.codigo:
            self.codigo = f'TCK-{timezone.localdate().year}-{self.pk:05d}'
            type(self).objects.filter(pk=self.pk).update(codigo=self.codigo)

    @property
    def abierto(self):
        return self.estado in self.ABIERTOS

    def __str__(self):
        return f'{self.codigo} - {self.asunto}'


class OrdenTrabajo(models.Model):
    ESTADOS = [('PROGRAMADA', 'Programada'), ('ASIGNADA', 'Asignada'), ('EN_PROCESO', 'En proceso'),
               ('EJECUTADA', 'Ejecutada'), ('VALIDADA', 'Validada'), ('CERRADA', 'Cerrada')]
    codigo = models.CharField('código', max_length=20, unique=True, null=True, blank=True, editable=False)
    tipo = models.CharField(max_length=10, choices=TIPOS_MANT, default='CORRECTIVO')
    ticket = models.ForeignKey(Ticket, null=True, blank=True, on_delete=models.PROTECT, related_name='ordenes')
    plan = models.ForeignKey(PlanMantenimiento, null=True, blank=True, on_delete=models.SET_NULL, related_name='ordenes')
    equipo = models.ForeignKey(Equipo, null=True, blank=True, on_delete=models.PROTECT, related_name='ordenes')
    ambiente = models.ForeignKey(Ambiente, null=True, blank=True, on_delete=models.PROTECT, related_name='ordenes')
    tecnico = models.ForeignKey(Tecnico, null=True, blank=True, on_delete=models.SET_NULL, related_name='ordenes',
                                verbose_name='técnico')
    estado = models.CharField(max_length=12, choices=ESTADOS, default='PROGRAMADA')
    fecha_programada = models.DateField('fecha programada', default=timezone.localdate)
    fecha_inicio = models.DateTimeField('inicio', null=True, blank=True)
    fecha_fin = models.DateTimeField('fin', null=True, blank=True)
    diagnostico = models.TextField('diagnóstico', blank=True)
    acciones_recomendadas = models.TextField('acciones recomendadas', blank=True)
    observaciones = models.TextField(blank=True)
    validado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='ordenes_validadas')
    fecha_validacion = models.DateTimeField('validación', null=True, blank=True)
    solucion = models.TextField('solución', blank=True)
    resultado = models.CharField(max_length=12, blank=True,
                                 choices=[('RESUELTO', 'Resuelto'), ('PARCIAL', 'Parcial'), ('NO_RESUELTO', 'No resuelto')])
    fecha_cierre = models.DateTimeField('cierre', null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-pk']
        verbose_name = 'orden de trabajo'
        verbose_name_plural = 'órdenes de trabajo'
        permissions = [('asignar_tecnico', 'Puede asignar técnicos y gestionar órdenes'),
                       ('validar_orden', 'Puede validar la atención realizada'),
                       ('cerrar_orden', 'Puede cerrar órdenes')]

    def clean(self):
        if not self.equipo_id and not self.ambiente_id:
            raise ValidationError('Seleccione un equipo o un ambiente.')
        if self.equipo_id and self.ambiente_id and self.equipo.ambiente_id != self.ambiente_id:
            raise ValidationError({'ambiente': 'El ambiente debe coincidir con el ambiente asignado al equipo.'})

    def save(self, *a, **k):
        if self.equipo_id and not self.ambiente_id:
            self.ambiente_id = self.equipo.ambiente_id
        self.clean()
        super().save(*a, **k)
        if not self.codigo:
            self.codigo = f'OT-{timezone.localdate().year}-{self.pk:05d}'
            type(self).objects.filter(pk=self.pk).update(codigo=self.codigo)

    @property
    def costo_total(self):
        from decimal import Decimal
        return (sum((c.monto for c in self.costos.all()), Decimal('0'))
                + sum((r.total for r in self.repuestos.all()), Decimal('0')))

    def __str__(self):
        return f'{self.codigo} ({self.get_tipo_display()})'
