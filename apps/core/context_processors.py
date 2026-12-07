def global_context(request):
    ctx = {'APP_NAME': 'ManteniTec 360'}
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        from apps.notificaciones.models import Notificacion
        qs = Notificacion.objects.filter(usuario=user, leida=False)
        ctx['notif_count'] = qs.count()
        ctx['notif_recent'] = list(qs[:5])
    return ctx
