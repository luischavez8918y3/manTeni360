                                                

import apps.seguimiento.models
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('gestion', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Costo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('concepto', models.CharField(choices=[('MATERIAL', 'Materiales'), ('SERVICIO', 'Servicios'), ('MANO_OBRA', 'Mano de obra')], max_length=10)),
                ('descripcion', models.CharField(max_length=200, verbose_name='descripción')),
                ('monto', models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(Decimal('0'))], verbose_name='monto (S/)')),
                ('orden', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='costos', to='gestion.ordentrabajo')),
            ],
        ),
        migrations.CreateModel(
            name='Evidencia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('momento', models.CharField(choices=[('ANTES', 'Antes de la intervención'), ('DESPUES', 'Después de la intervención')], max_length=8)),
                ('archivo', models.FileField(upload_to='evidencias/%Y/%m/', validators=[django.core.validators.FileExtensionValidator(['jpg', 'jpeg', 'png', 'pdf']), apps.seguimiento.models.validar_tamano])),
                ('descripcion', models.CharField(blank=True, max_length=200, verbose_name='descripción')),
                ('subido', models.DateTimeField(auto_now_add=True)),
                ('orden', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='evidencias', to='gestion.ordentrabajo')),
            ],
        ),
        migrations.CreateModel(
            name='Intervencion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fecha', models.DateField(default=django.utils.timezone.localdate)),
                ('descripcion', models.TextField(verbose_name='actividad realizada')),
                ('horas', models.DecimalField(decimal_places=1, default=Decimal('1.0'), max_digits=5, validators=[django.core.validators.MinValueValidator(Decimal('0.1'))])),
                ('orden', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='intervenciones', to='gestion.ordentrabajo')),
                ('registrado_por', models.ForeignKey(editable=False, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'intervención',
                'verbose_name_plural': 'intervenciones',
                'ordering': ['fecha', 'pk'],
            },
        ),
        migrations.CreateModel(
            name='Repuesto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=150)),
                ('cantidad', models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)])),
                ('costo_unitario', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=10, validators=[django.core.validators.MinValueValidator(Decimal('0'))], verbose_name='costo unitario (S/)')),
                ('orden', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='repuestos', to='gestion.ordentrabajo')),
            ],
        ),
        migrations.CreateModel(
            name='Satisfaccion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('calificacion', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)], verbose_name='calificación (1-5)')),
                ('comentario', models.TextField(blank=True)),
                ('fecha', models.DateTimeField(auto_now_add=True)),
                ('ticket', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='satisfaccion', to='gestion.ticket')),
                ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'encuesta de satisfacción',
                'verbose_name_plural': 'encuestas de satisfacción',
                'ordering': ['-fecha'],
            },
        ),
    ]
