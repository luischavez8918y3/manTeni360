import gzip
import tempfile
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Restaura una copia generada con respaldo en una base de datos migrada.'

    def add_arguments(self, parser):
        parser.add_argument('archivo')

    def handle(self, *args, archivo, **options):
        origen = Path(archivo)
        if not origen.is_file():
            self.stderr.write(self.style.ERROR('No se encontró el archivo de respaldo.'))
            return
        with tempfile.TemporaryDirectory() as temporal:
            destino = Path(temporal) / 'respaldo.json'
            with gzip.open(origen, 'rt', encoding='utf-8') as entrada:
                destino.write_text(entrada.read(), encoding='utf-8')
            call_command('loaddata', str(destino))
        self.stdout.write(self.style.SUCCESS('Respaldo restaurado.'))
