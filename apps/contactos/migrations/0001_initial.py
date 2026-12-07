                                                

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Ambiente',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo', models.CharField(max_length=20, unique=True, verbose_name='código')),
                ('nombre', models.CharField(max_length=120)),
                ('tipo', models.CharField(choices=[('OFICINA', 'Oficina'), ('AULA', 'Aula'), ('LABORATORIO', 'Laboratorio'), ('ALMACEN', 'Almacén'), ('INFRA', 'Infraestructura / exterior')], default='AULA', max_length=15)),
                ('ubicacion', models.CharField(blank=True, max_length=150, verbose_name='ubicación')),
                ('activo', models.BooleanField(default=True)),
                ('responsable', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='ambientes_a_cargo', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['codigo'],
            },
        ),
        migrations.CreateModel(
            name='Equipo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo_patrimonial', models.CharField(max_length=30, unique=True, verbose_name='código patrimonial')),
                ('descripcion', models.CharField(max_length=200, verbose_name='descripción')),
                ('categoria', models.CharField(choices=[('EQUIPO', 'Equipo'), ('MOBILIARIO', 'Mobiliario'), ('INFRAESTRUCTURA', 'Infraestructura')], default='EQUIPO', max_length=15, verbose_name='categoría')),
                ('marca', models.CharField(blank=True, max_length=80)),
                ('modelo', models.CharField(blank=True, max_length=80)),
                ('serie', models.CharField(blank=True, max_length=80)),
                ('estado', models.CharField(choices=[('OPERATIVO', 'Operativo'), ('EN_MANTENIMIENTO', 'En mantenimiento'), ('INOPERATIVO', 'Inoperativo')], default='OPERATIVO', max_length=20)),
                ('sujeto_mantenimiento', models.BooleanField(default=True, verbose_name='sujeto a mantenimiento')),
                ('activo', models.BooleanField(default=True)),
                ('ambiente', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='equipos', to='contactos.ambiente')),
            ],
            options={
                'ordering': ['codigo_patrimonial'],
            },
        ),
        migrations.CreateModel(
            name='Tecnico',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombres', models.CharField(max_length=80)),
                ('apellidos', models.CharField(max_length=80)),
                ('especialidad', models.CharField(max_length=120)),
                ('telefono', models.CharField(blank=True, max_length=20, verbose_name='teléfono')),
                ('email', models.EmailField(blank=True, max_length=254)),
                ('disponibilidad', models.CharField(blank=True, max_length=150, verbose_name='horario de disponibilidad')),
                ('disponible', models.BooleanField(default=True)),
                ('usuario', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tecnico', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name_plural': 'técnicos',
                'ordering': ['apellidos', 'nombres'],
            },
        ),
    ]
