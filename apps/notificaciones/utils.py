from .models import Notificacion


def notify(users, titulo, mensaje='', url=''):
    """Crea avisos internos (RF-G10) evitando duplicados de destinatario."""
    ids = {u.pk for u in users if u is not None}
    Notificacion.objects.bulk_create([Notificacion(usuario_id=i, titulo=titulo[:120], mensaje=mensaje[:300], url=url)
                                      for i in ids])
