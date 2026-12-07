import datetime
from types import SimpleNamespace

from django.test import SimpleTestCase

from .views import _parametros


class ParametrosReporteTests(SimpleTestCase):
    def request(self, **params):
        return SimpleNamespace(GET=params)

    def test_acepta_rango_y_estado(self):
        valores = _parametros(self.request(desde='2026-01-01', hasta='2026-01-31', estado='CERRADO'), 'tickets')
        self.assertEqual(valores['desde'], datetime.date(2026, 1, 1))
        self.assertEqual(valores['hasta'], datetime.date(2026, 1, 31))
        self.assertEqual(valores['estado'], 'CERRADO')

    def test_rechaza_fecha_invalida(self):
        with self.assertRaises(ValueError):
            _parametros(self.request(desde='31/01/2026'), 'tickets')

    def test_rechaza_rango_invertido(self):
        with self.assertRaises(ValueError):
            _parametros(self.request(desde='2026-02-01', hasta='2026-01-01'), 'ordenes')

    def test_rechaza_estado_ajeno_al_reporte(self):
        with self.assertRaises(ValueError):
            _parametros(self.request(estado='NO_EXISTE'), 'equipos')
