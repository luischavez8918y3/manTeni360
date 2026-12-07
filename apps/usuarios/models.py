from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Perfil(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    telefono = models.CharField('teléfono', max_length=20, blank=True)
    cargo = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f'Perfil de {self.usuario}'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, **kw):
    if created and not kw.get('raw'):
        Perfil.objects.get_or_create(usuario=instance)
