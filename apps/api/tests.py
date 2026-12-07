from django.urls import reverse
from rest_framework.test import APIClient

from apps.gestion.tests import Base
from apps.gestion.models import Ticket


class ApiTests(Base):
    def token(self, user, pwd='Prueba2026#Ok'):
        r = APIClient().post(reverse('token'), {'username': user, 'password': pwd}, format='json')
        self.assertEqual(r.status_code, 200)
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])
        return c

    def test_sin_token_401(self):
        self.assertEqual(APIClient().get('/api/tickets/').status_code, 401)

    def test_solicitante_crea_y_lista_sus_tickets(self):
        c = self.token('doc')
        r = c.post('/api/tickets/', {'equipo': self.eq.pk, 'asunto': 'API', 'descripcion': 'd', 'tipo_falla': 'RED',
                                      'impacto': 'BAJO', 'prioridad': 'BAJA'}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        Ticket.objects.create(solicitante=self.otro, equipo=self.eq, asunto='Ajeno', descripcion='x')
        self.assertEqual(c.get('/api/tickets/').data['count'], 1)

    def test_permisos_por_rol(self):
        c = self.token('doc')
        self.assertEqual(c.post('/api/equipos/', {}, format='json').status_code, 403)
        self.assertEqual(c.get('/api/planes/').status_code, 403)
        self.assertEqual(self.token('jefe').get('/api/planes/').status_code, 200)
        self.assertEqual(self.token('dir').get('/api/resumen/').status_code, 200)
