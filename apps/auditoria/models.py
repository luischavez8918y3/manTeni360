from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    ACCIONES = [('CREAR', 'Creación'), ('MODIFICAR', 'Modificación'), ('ELIMINAR', 'Eliminación'),
                ('LOGIN', 'Inicio de sesión'), ('LOGOUT', 'Cierre de sesión'), ('LOGIN_FALLIDO', 'Intento fallido')]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                related_name='+')
    usuario_nombre = models.CharField(max_length=150, blank=True)
    fecha = models.DateTimeField(auto_now_add=True, db_index=True)
    accion = models.CharField(max_length=14, choices=ACCIONES)
    modelo = models.CharField(max_length=60, blank=True, db_index=True)
    objeto_id = models.CharField(max_length=30, blank=True)
    objeto_repr = models.CharField(max_length=200, blank=True)
    detalle = models.TextField(blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-fecha', '-pk']
        default_permissions = ('view',)
        verbose_name = 'registro de auditoría'
        verbose_name_plural = 'registros de auditoría'

    def __str__(self):
        return f'{self.fecha:%d/%m/%Y %H:%M} {self.usuario_nombre} {self.accion} {self.objeto_repr}'
