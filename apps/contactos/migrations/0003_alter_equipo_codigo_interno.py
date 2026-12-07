                                                

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contactos', '0002_equipo_codigo_interno'),
    ]

    operations = [
        migrations.AlterField(
            model_name='equipo',
            name='codigo_interno',
            field=models.CharField(blank=True, editable=False, max_length=20, null=True, unique=True, verbose_name='código interno'),
        ),
    ]
