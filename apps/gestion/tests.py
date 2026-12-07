from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.auditoria.models import AuditLog
from apps.contactos.models import Ambiente, Equipo, Tecnico
from apps.notificaciones.models import Notificacion
from apps.seguimiento.models import Costo, Intervencion, Repuesto
from apps.usuarios.roles import crear_roles

from . import services
from .models import PlanMantenimiento, Ticket

User = get_user_model()


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        crear_roles()
        def mk(n, rol):
            u = User.objects.create_user(n, f'{n}@t.pe', 'Prueba2026#Ok')
            u.groups.add(Group.objects.get(name=rol))
            return u
        cls.jefe = mk('jefe', 'Responsable de mantenimiento')
        cls.tec_u = mk('tec', 'Técnico')
        cls.doc = mk('doc', 'Solicitante')
        cls.otro = mk('otro', 'Solicitante')
        cls.dir = mk('dir', 'Dirección')
        cls.amb = Ambiente.objects.create(codigo='A1', nombre='Lab 1', tipo='LABORATORIO')
        cls.eq = Equipo.objects.create(codigo_patrimonial='E1', descripcion='PC', ambiente=cls.amb)
        cls.tec = Tecnico.objects.create(usuario=cls.tec_u, nombres='Ana', apellidos='Ruiz', especialidad='HW')


class FlujoTests(Base):
    def test_equipo_y_ambiente_deben_coincidir(self):
        otro_ambiente = Ambiente.objects.create(codigo='A2', nombre='Lab 2', tipo='LABORATORIO')
        with self.assertRaises(ValidationError):
            Ticket.objects.create(solicitante=self.doc, equipo=self.eq, ambiente=otro_ambiente,
                                  asunto='Ubicación inválida', descripcion='Prueba')

    def test_flujo_completo(self):
        t = Ticket.objects.create(solicitante=self.doc, equipo=self.eq, asunto='Falla', descripcion='x')
        self.assertTrue(t.codigo.startswith('TCK-'))
        services.registrar_ticket(t)
        self.assertTrue(Notificacion.objects.filter(usuario=self.jefe).exists())
        with self.assertRaises(ValidationError):
            services.evaluar_ticket(t, self.jefe, 'RECHAZADO', '')
        services.evaluar_ticket(t, self.jefe, 'APROBADO')
        o = services.generar_orden(t, self.jefe, self.tec)
        self.assertEqual(o.estado, 'ASIGNADA')
        services.iniciar_orden(o, self.tec_u)
        self.eq.refresh_from_db()
        self.assertEqual(self.eq.estado, 'EN_MANTENIMIENTO')
        with self.assertRaises(ValidationError):
            services.ejecutar_orden(o, self.tec_u)                                   
        services.registrar_diagnostico(o, 'Fuente dañada')
        Intervencion.objects.create(orden=o, descripcion='Cambio', horas=1)
        Repuesto.objects.create(orden=o, nombre='Fuente', cantidad=2, costo_unitario=50)
        Costo.objects.create(orden=o, concepto='MANO_OBRA', descripcion='x', monto=30)
        services.ejecutar_orden(o, self.tec_u)
        services.validar_orden(o, self.jefe)
        services.cerrar_orden(o, self.jefe, 'Reparado', 'RESUELTO')
        t.refresh_from_db(); self.eq.refresh_from_db()
        self.assertEqual(t.estado, 'CERRADO')
        self.assertEqual(self.eq.estado, 'OPERATIVO')
        self.assertEqual(float(o.costo_total), 130.0)
        services.reabrir_ticket(t, self.doc, 'Sigue fallando')
        t.refresh_from_db()
        self.assertEqual((t.estado, t.reaperturas), ('REABIERTO', 1))
        self.assertTrue(AuditLog.objects.filter(modelo='gestion.ticket', accion='MODIFICAR').exists())

    def test_plan_genera_orden_y_avanza_fecha(self):
        import datetime
        p = PlanMantenimiento.objects.create(nombre='P', actividad='a', equipo=self.eq, frecuencia='MENSUAL',
                                             fecha_inicio=datetime.date(2026, 1, 31), tecnico=self.tec)
        o = services.generar_orden_plan(p, self.jefe)
        p.refresh_from_db()
        self.assertEqual(o.tipo, 'PREVENTIVO')
        self.assertEqual(p.proxima_fecha, datetime.date(2026, 2, 28))


class PermisosTests(Base):

    def test_usuario_sin_permiso_no_abre_detalles(self):
        usuario = User.objects.create_user('sin_rol', 'sinrol@t.pe', 'Prueba2026#Ok')
        ticket = Ticket.objects.create(solicitante=usuario, equipo=self.eq, asunto='Privado', descripcion='x')
        from .models import OrdenTrabajo
        orden = OrdenTrabajo.objects.create(ticket=ticket, equipo=self.eq)
        self.client.force_login(usuario)
        self.assertEqual(self.client.get(reverse('ticket_detail', args=[ticket.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('orden_detail', args=[orden.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('orden_pdf', args=[orden.pk])).status_code, 403)

    def test_requiere_login(self):
        self.assertEqual(self.client.get(reverse('ticket_list')).status_code, 302)

    def test_solicitante_solo_ve_sus_tickets(self):
        Ticket.objects.create(solicitante=self.doc, equipo=self.eq, asunto='Mio', descripcion='x')
        t2 = Ticket.objects.create(solicitante=self.otro, equipo=self.eq, asunto='Ajeno', descripcion='x')
        self.client.force_login(self.doc)
        r = self.client.get(reverse('ticket_list'))
        self.assertContains(r, 'Mio'); self.assertNotContains(r, 'Ajeno')
        self.assertEqual(self.client.get(reverse('ticket_detail', args=[t2.pk])).status_code, 404)

    def test_solicitante_no_accede_a_modulos_restringidos(self):
        self.client.force_login(self.doc)
        for name in ('usuario_list', 'auditoria_list', 'reportes', 'plan_list', 'tecnico_list'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)

    def test_solicitante_no_puede_evaluar(self):
        t = Ticket.objects.create(solicitante=self.doc, equipo=self.eq, asunto='x', descripcion='x')
        self.client.force_login(self.doc)
        r = self.client.post(reverse('ticket_accion', args=[t.pk, 'evaluar']), {'decision': 'APROBADO'})
        self.assertEqual(r.status_code, 403)

    def test_crear_ticket_desde_la_web(self):
        self.client.force_login(self.doc)
        r = self.client.post(reverse('ticket_create'), {'equipo': self.eq.pk, 'asunto': 'Nuevo', 'descripcion': 'd',
                                                         'tipo_falla': 'RED', 'impacto': 'MEDIO', 'prioridad': 'MEDIA'})
        self.assertEqual(r.status_code, 302)
        t = Ticket.objects.get(asunto='Nuevo')
        self.assertEqual((t.solicitante, t.estado), (self.doc, 'PENDIENTE'))

    def test_reportes_y_dashboard(self):
        self.client.force_login(self.dir)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)
        for tipo in ('tickets', 'ordenes', 'equipos', 'planes', 'costos'):
            for fmt, ct in (('pdf', 'application/pdf'), ('xlsx', 'spreadsheetml')):
                r = self.client.get(reverse('reporte_descargar', args=[tipo, fmt]))
                self.assertEqual(r.status_code, 200); self.assertIn(ct, r['Content-Type'])

    def test_todas_las_pantallas_del_jefe(self):
        t = Ticket.objects.create(solicitante=self.doc, equipo=self.eq, asunto='x', descripcion='x')
        services.evaluar_ticket(t, self.jefe, 'APROBADO')
        o = services.generar_orden(t, self.jefe, self.tec)
        self.client.force_login(self.jefe)
        urls = [reverse(n) for n in ('dashboard', 'ticket_list', 'ticket_create', 'orden_list', 'plan_list', 'plan_create',
                                      'calendario', 'equipo_list', 'ambiente_list', 'tecnico_list', 'recurrencia',
                                      'satisfaccion_list', 'reportes', 'auditoria_list',
                                      'notificaciones', 'perfil')]
        urls += [reverse('ticket_detail', args=[t.pk]), reverse('orden_detail', args=[o.pk]), reverse('orden_pdf', args=[o.pk]),
                 reverse('equipo_detail', args=[self.eq.pk]), reverse('equipo_historial', args=[self.eq.pk]),
                 reverse('equipo_qr', args=[self.eq.pk]), reverse('ticket_update', args=[t.pk]),
                 reverse('orden_agregar', args=[o.pk, 'intervencion'])]
        for u in urls:
            self.assertEqual(self.client.get(u).status_code, 200, u)

    def test_bloqueo_por_intentos(self):
        from django.core.cache import cache
        cache.clear()
        for _ in range(5):
            self.client.post(reverse('login'), {'username': 'jefe', 'password': 'mala'})
        r = self.client.post(reverse('login'), {'username': 'jefe', 'password': 'Prueba2026#Ok'})
        self.assertEqual(r.status_code, 200)                          
        cache.clear()

    def test_admin_gestiona_usuarios(self):
        adm = User.objects.create_user('adm', 'a@t.pe', 'Prueba2026#Ok')
        adm.groups.add(Group.objects.get(name='Administrador'))
        self.client.force_login(adm)
        self.assertEqual(self.client.get(reverse('usuario_list')).status_code, 200)
        r = self.client.post(reverse('usuario_create'), {
            'username': 'nuevo', 'first_name': 'N', 'last_name': 'U', 'email': 'n@t.pe',
            'password1': 'Clave#Segura2026', 'password2': 'Clave#Segura2026',
            'groups': [Group.objects.get(name='Técnico').pk], 'is_active': 'on'})
        self.assertEqual(r.status_code, 302)
        nu = User.objects.get(username='nuevo')
        self.assertTrue(nu.check_password('Clave#Segura2026'))
        self.client.post(reverse('usuario_toggle', args=[nu.pk]))
        nu.refresh_from_db()
        self.assertFalse(nu.is_active)
