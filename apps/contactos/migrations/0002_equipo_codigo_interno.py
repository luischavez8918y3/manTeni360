from django.db import migrations, models


def generar_codigos_internos(apps, schema_editor):
    Equipo = apps.get_model('contactos', 'Equipo')

    for equipo in Equipo.objects.order_by('pk').iterator():
        Equipo.objects.filter(pk=equipo.pk).update(
            codigo_interno=f'EQ-{equipo.pk:04d}'
        )

class Migration(migrations.Migration):

    dependencies = [
        ('contactos', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='equipo',
            name='codigo_interno',
            field=models.CharField(blank=True, max_length=20, null=True, unique=True,
                                   verbose_name='código interno'),
        ),
        migrations.RunPython(generar_codigos_internos, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='equipo',
            name='estado',
            field=models.CharField(
                choices=[
                    ('OPERATIVO', 'Operativo'),
                    ('PENDIENTE_REVISION', 'Pendiente de revisión'),
                    ('EN_MANTENIMIENTO', 'En mantenimiento'),
                    ('INOPERATIVO', 'Inoperativo'),
                    ('BAJA', 'Dado de baja'),
                ],
                default='OPERATIVO',
                max_length=20,
            ),
        ),
    ]
