from django.conf import settings
from django.db import models


class Ambiente(models.Model):
    TIPOS = [('OFICINA', 'Oficina'), ('AULA', 'Aula'), ('LABORATORIO', 'Laboratorio'),
             ('ALMACEN', 'Almacén'), ('INFRA', 'Infraestructura / exterior')]
    codigo = models.CharField('código', max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    tipo = models.CharField(max_length=15, choices=TIPOS, default='AULA')
    ubicacion = models.CharField('ubicación', max_length=150, blank=True)
    responsable = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name='ambientes_a_cargo')
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['codigo']

    def __str__(self):
        ubicacion = f' · {self.ubicacion}' if self.ubicacion else ''
        return f'{self.codigo} - {self.nombre}{ubicacion}'


class Equipo(models.Model):
    CATEGORIAS = [('EQUIPO', 'Equipo'), ('MOBILIARIO', 'Mobiliario'), ('INFRAESTRUCTURA', 'Infraestructura')]
    ESTADOS = [
        ('OPERATIVO', 'Operativo'),
        ('PENDIENTE_REVISION', 'Pendiente de revisión'),
        ('EN_MANTENIMIENTO', 'En mantenimiento'),
        ('INOPERATIVO', 'Inoperativo'),
        ('BAJA', 'Dado de baja'),
    ]
    codigo_interno = models.CharField(
        'código interno', max_length=20, unique=True, null=True, blank=True, editable=False
    )
    codigo_patrimonial = models.CharField('código patrimonial', max_length=30, unique=True)
    descripcion = models.CharField('descripción', max_length=200)
    categoria = models.CharField('categoría', max_length=15, choices=CATEGORIAS, default='EQUIPO')
    marca = models.CharField(max_length=80, blank=True)
    modelo = models.CharField(max_length=80, blank=True)
    serie = models.CharField(max_length=80, blank=True)
    ambiente = models.ForeignKey(Ambiente, on_delete=models.PROTECT, related_name='equipos')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='OPERATIVO')
    sujeto_mantenimiento = models.BooleanField('sujeto a mantenimiento', default=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['codigo_patrimonial']

    @property
    def ubicacion_completa(self):
        if not self.ambiente_id:
            return 'Sin ambiente asignado'
        return self.ambiente.ubicacion or self.ambiente.nombre

    def save(self, *args, **kwargs):
        es_nuevo = self.pk is None
        super().save(*args, **kwargs)
                                                                              
                                                                             
        if es_nuevo and not self.codigo_interno:
            self.codigo_interno = f'EQ-{self.pk:04d}'
            type(self).objects.filter(pk=self.pk).update(codigo_interno=self.codigo_interno)

    def __str__(self):
        codigo = self.codigo_interno or f'EQ-{self.pk:04d}' if self.pk else 'Equipo nuevo'
        ambiente = self.ambiente.nombre if self.ambiente_id else 'Sin ambiente'
        ubicacion = self.ambiente.ubicacion if self.ambiente_id and self.ambiente.ubicacion else ''
        detalle_ubicacion = f' · {ubicacion}' if ubicacion else ''
        return (
            f'{codigo} – {self.descripcion} | {ambiente}{detalle_ubicacion} '
            f'| Patrimonial: {self.codigo_patrimonial}'
        )


class Tecnico(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='tecnico')
    nombres = models.CharField(max_length=80)
    apellidos = models.CharField(max_length=80)
    especialidad = models.CharField(max_length=120)
    telefono = models.CharField('teléfono', max_length=20, blank=True)
    email = models.EmailField(blank=True)
    disponibilidad = models.CharField('horario de disponibilidad', max_length=150, blank=True)
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name_plural = 'técnicos'

    @property
    def nombre_completo(self):
        return f'{self.nombres} {self.apellidos}'

    def __str__(self):
        return f'{self.nombre_completo} ({self.especialidad})'
