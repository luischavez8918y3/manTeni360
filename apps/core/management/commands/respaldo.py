import gzip
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Genera una copia de respaldo (JSON comprimido, independiente del motor de BD). RNF10.'

    def add_arguments(self, p):
        p.add_argument('--dir', default=str(settings.BASE_DIR / 'backups'))

    def handle(self, *a, dir, **k):
        Path(dir).mkdir(parents=True, exist_ok=True)
        destino = Path(dir) / f'manteni360_{datetime.now():%Y%m%d_%H%M%S}.json.gz'
        import io
        buf = io.StringIO()
        call_command('dumpdata', '--natural-foreign', '--natural-primary', '--exclude=contenttypes',
                     '--exclude=auth.permission', '--exclude=sessions', '--indent=1', stdout=buf)
        with gzip.open(destino, 'wt', encoding='utf-8') as f:
            f.write(buf.getvalue())
        self.stdout.write(self.style.SUCCESS(f'Respaldo creado: {destino}'))
