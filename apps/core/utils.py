import calendar
import datetime

from django.contrib.auth import get_user_model
from django.db.models import Q


def add_months(d, n):
    m = d.month - 1 + n
    y = d.year + m // 12
    m = m % 12 + 1
    return d.replace(year=y, month=m, day=min(d.day, calendar.monthrange(y, m)[1]))


def add_period(d, frecuencia):
    if frecuencia == 'DIARIA':
        return d + datetime.timedelta(days=1)
    if frecuencia == 'SEMANAL':
        return d + datetime.timedelta(days=7)
    meses = {'MENSUAL': 1, 'TRIMESTRAL': 3, 'ANUAL': 12}[frecuencia]
    return add_months(d, meses)


def users_with_perm(perm):
    """Usuarios activos que tienen un permiso 'app.codename' (directo, por grupo o superusuario)."""
    app, code = perm.split('.')
    User = get_user_model()
    return User.objects.filter(is_active=True).filter(
        Q(is_superuser=True)
        | Q(groups__permissions__codename=code, groups__permissions__content_type__app_label=app)
        | Q(user_permissions__codename=code, user_permissions__content_type__app_label=app)
    ).distinct()
