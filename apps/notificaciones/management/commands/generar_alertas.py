from django.core.management.base import BaseCommand

from apps.notificaciones.views import generar_alertas


class Command(BaseCommand):
    help = 'Genera avisos de mantenimientos próximos o vencidos (ejecutar a diario con cron).'

    def handle(self, *a, **k):
        self.stdout.write(f'{generar_alertas()} aviso(s) generado(s).')
