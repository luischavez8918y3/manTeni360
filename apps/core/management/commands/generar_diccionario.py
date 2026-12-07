from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand

APPS = ['contactos', 'gestion', 'seguimiento', 'notificaciones', 'auditoria', 'usuarios']


class Command(BaseCommand):
    help = 'Genera docs/diccionario_datos.md y docs/diagrama_er.md a partir de los modelos.'

    def handle(self, *a, **k):
        out = ['# Diccionario de datos · ManteniTec 360', '']
        er = ['# Diagrama Entidad-Relación', '', 'Compatible con Mermaid (GitHub, VS Code).', '', '```mermaid', 'erDiagram']
        for label in APPS:
            for m in apps.get_app_config(label).get_models():
                out += [f'## {m._meta.db_table}', f'*{m._meta.verbose_name.capitalize()}*', '',
                        '| Campo | Tipo | Nulo | Clave / relación | Descripción |', '|---|---|---|---|---|']
                er.append(f'    {m._meta.db_table} {{')
                for f in m._meta.concrete_fields:
                    tipo = f.get_internal_type()
                    rel = ''
                    if f.primary_key:
                        rel = 'PK'
                    elif f.is_relation:
                        rel = f'FK → {f.related_model._meta.db_table}'
                    elif f.unique:
                        rel = 'UNIQUE'
                    if getattr(f, 'max_length', None):
                        tipo += f'({f.max_length})'
                    out.append(f'| {f.column} | {tipo} | {"Sí" if f.null else "No"} | {rel} | {str(f.verbose_name).capitalize()} |')
                    er.append(f'        {f.get_internal_type()} {f.column}{" PK" if f.primary_key else (" FK" if f.is_relation else "")}')
                out.append('')
                er.append('    }')
        for label in APPS:
            for m in apps.get_app_config(label).get_models():
                for f in m._meta.concrete_fields:
                    if f.is_relation:
                        t = f.related_model._meta.db_table
                        card = '||--o|' if f.one_to_one else ('}o--o|' if f.null else '}o--||')
                        er.append(f'    {m._meta.db_table} {card} {t} : "{f.name}"')
        er.append('```')
        d = settings.BASE_DIR / 'docs'
        d.mkdir(exist_ok=True)
        (d / 'diccionario_datos.md').write_text('\n'.join(out), encoding='utf-8')
        (d / 'diagrama_er.md').write_text('\n'.join(er), encoding='utf-8')
        self.stdout.write(self.style.SUCCESS('Documentos generados en docs/.'))
