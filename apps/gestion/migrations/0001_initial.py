                                                

import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('contactos', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='PlanMantenimiento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=120)),
                ('actividad', models.TextField(verbose_name='actividades a realizar')),
                ('frecuencia', models.CharField(choices=[('DIARIA', 'Diaria'), ('SEMANAL', 'Semanal'), ('MENSUAL', 'Mensual'), ('TRIMESTRAL', 'Trimestral'), ('ANUAL', 'Anual')], default='MENSUAL', max_length=12)),
                ('fecha_inicio', models.DateField(verbose_name='fecha de inicio')),
                ('proxima_fecha', models.DateField(blank=True, null=True, verbose_name='próxima ejecución')),
                ('activo', models.BooleanField(default=True)),
                ('ambiente', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='planes', to='contactos.ambiente')),
                ('equipo', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='planes', to='contactos.equipo')),
                ('tecnico', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='planes', to='contactos.tecnico', verbose_name='técnico')),
            ],
            options={
                'verbose_name': 'plan de mantenimiento',
                'verbose_name_plural': 'planes de mantenimiento',
                'ordering': ['proxima_fecha'],
            },
        ),
        migrations.CreateModel(
            name='Ticket',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo', models.CharField(blank=True, editable=False, max_length=20, null=True, unique=True, verbose_name='código')),
                ('asunto', models.CharField(max_length=150)),
                ('descripcion', models.TextField(verbose_name='descripción')),
                ('tipo_falla', models.CharField(choices=[('ELECTRICA', 'Eléctrica'), ('MECANICA', 'Mecánica'), ('SOFTWARE', 'Software / sistema'), ('RED', 'Red y comunicaciones'), ('MOBILIARIO', 'Mobiliario'), ('INFRAESTRUCTURA', 'Infraestructura'), ('OTRA', 'Otra')], default='OTRA', max_length=16, verbose_name='tipo de falla')),
                ('impacto', models.CharField(choices=[('BAJO', 'Bajo'), ('MEDIO', 'Medio'), ('ALTO', 'Alto')], default='MEDIO', max_length=6)),
                ('prioridad', models.CharField(choices=[('BAJA', 'Baja'), ('MEDIA', 'Media'), ('ALTA', 'Alta'), ('CRITICA', 'Crítica')], default='MEDIA', max_length=8)),
                ('estado', models.CharField(choices=[('PENDIENTE', 'Pendiente de evaluación'), ('OBSERVADO', 'Observado'), ('RECHAZADO', 'Rechazado'), ('APROBADO', 'Aprobado'), ('EN_ATENCION', 'En atención'), ('CERRADO', 'Cerrado'), ('REABIERTO', 'Reabierto')], default='PENDIENTE', max_length=12)),
                ('fecha_registro', models.DateTimeField(auto_now_add=True, verbose_name='registrado')),
                ('fecha_evaluacion', models.DateTimeField(blank=True, null=True)),
                ('observacion_evaluacion', models.TextField(blank=True, verbose_name='observación de evaluación')),
                ('solucion', models.TextField(blank=True, verbose_name='solución')),
                ('resultado', models.CharField(blank=True, choices=[('RESUELTO', 'Resuelto'), ('PARCIAL', 'Parcial'), ('NO_RESUELTO', 'No resuelto')], max_length=12)),
                ('fecha_cierre', models.DateTimeField(blank=True, null=True, verbose_name='cerrado')),
                ('reaperturas', models.PositiveIntegerField(default=0)),
                ('ambiente', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='tickets', to='contactos.ambiente')),
                ('equipo', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='tickets', to='contactos.equipo')),
                ('evaluado_por', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tickets_evaluados', to=settings.AUTH_USER_MODEL)),
                ('solicitante', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='tickets', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-fecha_registro'],
                'permissions': [('evaluar_ticket', 'Puede aprobar, observar o rechazar solicitudes'), ('reabrir_ticket', 'Puede reabrir tickets'), ('ver_reportes', 'Puede generar reportes y ver todos los indicadores')],
            },
        ),
        migrations.CreateModel(
            name='OrdenTrabajo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo', models.CharField(blank=True, editable=False, max_length=20, null=True, unique=True, verbose_name='código')),
                ('tipo', models.CharField(choices=[('PREVENTIVO', 'Preventivo'), ('CORRECTIVO', 'Correctivo')], default='CORRECTIVO', max_length=10)),
                ('estado', models.CharField(choices=[('PROGRAMADA', 'Programada'), ('ASIGNADA', 'Asignada'), ('EN_PROCESO', 'En proceso'), ('EJECUTADA', 'Ejecutada'), ('VALIDADA', 'Validada'), ('CERRADA', 'Cerrada')], default='PROGRAMADA', max_length=12)),
                ('fecha_programada', models.DateField(default=django.utils.timezone.localdate, verbose_name='fecha programada')),
                ('fecha_inicio', models.DateTimeField(blank=True, null=True, verbose_name='inicio')),
                ('fecha_fin', models.DateTimeField(blank=True, null=True, verbose_name='fin')),
                ('diagnostico', models.TextField(blank=True, verbose_name='diagnóstico')),
                ('acciones_recomendadas', models.TextField(blank=True, verbose_name='acciones recomendadas')),
                ('observaciones', models.TextField(blank=True)),
                ('fecha_validacion', models.DateTimeField(blank=True, null=True, verbose_name='validación')),
                ('solucion', models.TextField(blank=True, verbose_name='solución')),
                ('resultado', models.CharField(blank=True, choices=[('RESUELTO', 'Resuelto'), ('PARCIAL', 'Parcial'), ('NO_RESUELTO', 'No resuelto')], max_length=12)),
                ('fecha_cierre', models.DateTimeField(blank=True, null=True, verbose_name='cierre')),
                ('creado', models.DateTimeField(auto_now_add=True)),
                ('ambiente', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='ordenes', to='contactos.ambiente')),
                ('equipo', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='ordenes', to='contactos.equipo')),
                ('tecnico', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='ordenes', to='contactos.tecnico', verbose_name='técnico')),
                ('validado_por', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='ordenes_validadas', to=settings.AUTH_USER_MODEL)),
                ('plan', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='ordenes', to='gestion.planmantenimiento')),
                ('ticket', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='ordenes', to='gestion.ticket')),
            ],
            options={
                'verbose_name': 'orden de trabajo',
                'verbose_name_plural': 'órdenes de trabajo',
                'ordering': ['-pk'],
                'permissions': [('asignar_tecnico', 'Puede asignar técnicos y gestionar órdenes'), ('validar_orden', 'Puede validar la atención realizada'), ('cerrar_orden', 'Puede cerrar órdenes')],
            },
        ),
    ]
