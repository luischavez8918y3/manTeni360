import ipaddress
import threading

_local = threading.local()


def client_ip(request):
    value = request.META.get('HTTP_X_REAL_IP') or request.META.get('REMOTE_ADDR')
    try:
        return str(ipaddress.ip_address(value)) if value else None
    except ValueError:
        return request.META.get('REMOTE_ADDR')


def get_current_user():
    return getattr(_local, 'user', None)


def get_current_ip():
    return getattr(_local, 'ip', None)


def set_current(user=None, ip=None):
    _local.user = user if (user is not None and getattr(user, 'is_authenticated', False)) else None
    if ip is not None:
        _local.ip = ip


class CurrentUserMiddleware:
    """Guarda usuario e IP de la petición para la auditoría (RF-G13)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        set_current(getattr(request, 'user', None), client_ip(request))
        try:
            return self.get_response(request)
        finally:
            _local.user = None
            _local.ip = None
