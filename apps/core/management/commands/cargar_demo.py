from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.contactos.models import Ambiente, Equipo, Tecnico
from apps.gestion import services
from apps.gestion.models import PlanMantenimiento, Ticket
from apps.seguimiento.models import Costo, Intervencion, Repuesto
from apps.usuarios.roles import crear_roles

User = get_user_model()
CLAVE = 'Demo2026#Segura'


class Command(BaseCommand):
    help = 'Carga datos de demostración y usuarios por rol (solo con DJANGO_DEBUG=True).'

    def handle(self, *a, **k):
        if not settings.DEBUG:
            raise CommandError('Solo disponible en modo desarrollo (DJANGO_DEBUG=True).')
        crear_roles()
        usuarios = {'admin': ('Administrador', True), 'jefe': ('Responsable de mantenimiento', False),
                    'tecnico': ('Técnico', False), 'docente': ('Solicitante', False),
                    'laboratorio': ('Responsable de laboratorio', False), 'direccion': ('Dirección', False)}
        us = {}
        for nombre, (rol, su) in usuarios.items():
            u, nuevo = User.objects.get_or_create(username=nombre, defaults={
                'first_name': nombre.capitalize(), 'last_name': 'Demo', 'email': f'{nombre}@demo.pe',
                'is_staff': su, 'is_superuser': su})
            if nuevo:
                u.set_password(CLAVE)
                u.save()
            u.groups.set([Group.objects.get(name=rol)])
            us[nombre] = u
        lab, _ = Ambiente.objects.get_or_create(codigo='LAB-01', defaults={'nombre': 'Laboratorio de cómputo 1', 'tipo': 'LABORATORIO', 'ubicacion': 'Pabellón A, 2.º piso', 'responsable': us['laboratorio']})
        aula, _ = Ambiente.objects.get_or_create(codigo='AUL-12', defaults={'nombre': 'Aula 12', 'tipo': 'AULA', 'ubicacion': 'Pabellón B'})
        pcs = [Equipo.objects.get_or_create(codigo_patrimonial=f'PC-{i:04d}', defaults={
            'descripcion': f'Computadora de escritorio {i}', 'marca': 'HP', 'modelo': 'ProDesk 400', 'serie': f'SN{i}00',
            'ambiente': lab}) [0] for i in range(1, 6)]
        proy, _ = Equipo.objects.get_or_create(codigo_patrimonial='PRY-0001', defaults={
            'descripcion': 'Proyector multimedia', 'marca': 'Epson', 'modelo': 'X49', 'ambiente': aula})
        tec, _ = Tecnico.objects.get_or_create(nombres='Carlos', apellidos='Quispe', defaults={
            'usuario': us['tecnico'], 'especialidad': 'Hardware y redes', 'telefono': '999111222', 'disponibilidad': 'Lun-Vie 8:00-16:00'})
        hoy = timezone.localdate()
        if not PlanMantenimiento.objects.exists():
            PlanMantenimiento.objects.create(nombre='Limpieza preventiva de PCs', actividad='Limpieza interna y revisión de ventiladores',
                                             ambiente=lab, frecuencia='TRIMESTRAL', fecha_inicio=hoy + timedelta(days=3), tecnico=tec)
            PlanMantenimiento.objects.create(nombre='Revisión de proyector', actividad='Limpieza de filtro y lámpara', equipo=proy,
                                             frecuencia='MENSUAL', fecha_inicio=hoy - timedelta(days=2), tecnico=tec)
        if not Ticket.objects.exists():
            jefe = us['jefe']
            for i, pc in enumerate(pcs[:4]):
                t = Ticket.objects.create(solicitante=us['docente'], equipo=pc, asunto=f'PC {i + 1} no enciende',
                                          descripcion='El equipo no responde al presionar el botón de encendido.', tipo_falla='ELECTRICA',
                                          impacto='ALTO', prioridad='ALTA')
                services.registrar_ticket(t)
                if i == 0:
                    continue
                services.evaluar_ticket(t, jefe, 'APROBADO')
                if i == 1:
                    continue
                o = services.generar_orden(t, jefe, tec)
                if i == 2:
                    continue
                services.iniciar_orden(o, us['tecnico'])
                services.registrar_diagnostico(o, 'Fuente de poder dañada', 'Reemplazar fuente')
                Intervencion.objects.create(orden=o, fecha=hoy, descripcion='Cambio de fuente de poder', horas=2)
                Repuesto.objects.create(orden=o, nombre='Fuente de poder 500W', cantidad=1, costo_unitario=120)
                Costo.objects.create(orden=o, concepto='MANO_OBRA', descripcion='Servicio técnico', monto=40)
                services.ejecutar_orden(o, us['tecnico'])
                services.validar_orden(o, us['laboratorio'] if False else jefe)
                services.cerrar_orden(o, jefe, 'Se reemplazó la fuente de poder', 'RESUELTO')
        self.stdout.write(self.style.SUCCESS(f'Datos de demostración listos. Usuarios: {", ".join(usuarios)} · clave: {CLAVE}'))
