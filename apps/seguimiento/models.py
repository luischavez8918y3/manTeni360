from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def validar_tamano(f):
    if f.size > 5 * 1024 * 1024:
        raise ValidationError('El archivo no debe superar 5 MB.')


def validar_contenido(f):
    extension = f.name.rsplit('.', 1)[-1].lower() if '.' in f.name else ''
    firma = f.read(8)
    f.seek(0)
    firmas = {
        'jpg': firma.startswith(b'\xff\xd8\xff'),
        'jpeg': firma.startswith(b'\xff\xd8\xff'),
        'png': firma.startswith(b'\x89PNG\r\n\x1a\n'),
        'pdf': firma.startswith(b'%PDF-'),
    }
    if not firmas.get(extension, False):
        raise ValidationError('El contenido del archivo no coincide con un PDF o una imagen JPG/PNG válida.')


class Intervencion(models.Model):
    orden = models.ForeignKey('gestion.OrdenTrabajo', on_delete=models.CASCADE, related_name='intervenciones')
    fecha = models.DateField(default=timezone.localdate)
    descripcion = models.TextField('actividad realizada')
    horas = models.DecimalField(max_digits=5, decimal_places=1, default=Decimal('1.0'),
                                validators=[MinValueValidator(Decimal('0.1'))])
    registrado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, editable=False)

    class Meta:
        ordering = ['fecha', 'pk']
        verbose_name = 'intervención'
        verbose_name_plural = 'intervenciones'

    def __str__(self):
        return f'{self.orden} - {self.fecha}'


class Repuesto(models.Model):
    orden = models.ForeignKey('gestion.OrdenTrabajo', on_delete=models.CASCADE, related_name='repuestos')
    nombre = models.CharField(max_length=150)
    cantidad = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    costo_unitario = models.DecimalField('costo unitario (S/)', max_digits=10, decimal_places=2, default=Decimal('0'),
                                         validators=[MinValueValidator(Decimal('0'))])

    @property
    def total(self):
        return self.cantidad * self.costo_unitario

    def __str__(self):
        return self.nombre


class Costo(models.Model):
    CONCEPTOS = [('MATERIAL', 'Materiales'), ('SERVICIO', 'Servicios'), ('MANO_OBRA', 'Mano de obra')]
    orden = models.ForeignKey('gestion.OrdenTrabajo', on_delete=models.CASCADE, related_name='costos')
    concepto = models.CharField(max_length=10, choices=CONCEPTOS)
    descripcion = models.CharField('descripción', max_length=200)
    monto = models.DecimalField('monto (S/)', max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(Decimal('0'))])

    def __str__(self):
        return f'{self.get_concepto_display()}: {self.monto}'


class Evidencia(models.Model):
    MOMENTOS = [('ANTES', 'Antes de la intervención'), ('DESPUES', 'Después de la intervención')]
    orden = models.ForeignKey('gestion.OrdenTrabajo', on_delete=models.CASCADE, related_name='evidencias')
    momento = models.CharField(max_length=8, choices=MOMENTOS)
    archivo = models.FileField(upload_to='evidencias/%Y/%m/', validators=[
        FileExtensionValidator(['jpg', 'jpeg', 'png', 'pdf']), validar_tamano, validar_contenido])
    descripcion = models.CharField('descripción', max_length=200, blank=True)
    subido = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.get_momento_display()} - {self.orden}'


class Satisfaccion(models.Model):
    ticket = models.OneToOneField('gestion.Ticket', on_delete=models.CASCADE, related_name='satisfaccion')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    calificacion = models.PositiveSmallIntegerField('calificación (1-5)',
                                                    validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'encuesta de satisfacción'
        verbose_name_plural = 'encuestas de satisfacción'

    def __str__(self):
        return f'{self.ticket} - {self.calificacion}/5'
