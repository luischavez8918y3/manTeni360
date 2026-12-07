from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from .models import validar_contenido, validar_tamano


class EvidenciaValidatorTests(SimpleTestCase):
    def test_acepta_firmas_validas(self):
        archivos = [
            SimpleUploadedFile('foto.jpg', b'\xff\xd8\xff\xe0\x00\x10\x4a\x46'),
            SimpleUploadedFile('foto.png', b'\x89PNG\r\n\x1a\n'),
            SimpleUploadedFile('acta.pdf', b'%PDF-1.7'),
        ]
        for archivo in archivos:
            validar_contenido(archivo)

    def test_rechaza_extension_con_contenido_distinto(self):
        archivo = SimpleUploadedFile('documento.pdf', b'contenido no valido')
        with self.assertRaises(ValidationError):
            validar_contenido(archivo)

    def test_rechaza_archivos_mayores_a_5_mb(self):
        archivo = SimpleUploadedFile('archivo.pdf', b'x' * (5 * 1024 * 1024 + 1))
        with self.assertRaises(ValidationError):
            validar_tamano(archivo)
