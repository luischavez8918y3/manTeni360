from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required, permission_required
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from apps.core.crud import Crud
from apps.core.middleware import client_ip

from .forms import PerfilForm, UsuarioCreateForm, UsuarioForm

User = get_user_model()


def _clave(request, username):
    return f'login:{client_ip(request)}:{username.lower()}'


class LoginView(auth_views.LoginView):
    """Inicio de sesión con bloqueo temporal tras intentos fallidos (RNF17)."""
    template_name = 'login.html'
    redirect_authenticated_user = True

    def post(self, request, *a, **k):
        if cache.get(_clave(request, request.POST.get('username', '')), 0) >= settings.LOGIN_MAX_INTENTOS:
            messages.error(request, 'Demasiados intentos fallidos. Espere unos minutos e inténtelo de nuevo.')
            return self.render_to_response(self.get_context_data(form=self.get_form()))
        return super().post(request, *a, **k)

    def form_invalid(self, form):
        k = _clave(self.request, self.request.POST.get('username', ''))
        cache.set(k, cache.get(k, 0) + 1, settings.LOGIN_BLOQUEO_SEGUNDOS)
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(_clave(self.request, self.request.POST.get('username', '')))
        return super().form_valid(form)


@login_required
def perfil(request):
    form = PerfilForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Perfil actualizado.')
        return redirect('perfil')
    return render(request, 'perfil.html', {'form': form})


class CambiarClave(auth_views.PasswordChangeView):
    template_name = 'registration/password_change.html'
    success_url = reverse_lazy('perfil')

    def form_valid(self, form):
        messages.success(self.request, 'Contraseña actualizada.')
        return super().form_valid(form)


@login_required
@permission_required('auth.change_user', raise_exception=True)
@require_POST
def usuario_toggle(request, pk):
    u = get_object_or_404(User, pk=pk)
    if u == request.user:
        messages.error(request, 'No puede desactivar su propio usuario.')
    else:
        u.is_active = not u.is_active
        u.save()
        messages.success(request, f'Usuario {"activado" if u.is_active else "desactivado"}.')
    return redirect('usuario_list')


usuarios_crud = Crud(
    User, 'usuario', 'Usuarios', prefix='usuarios',
    columns=['username', ('Nombre', lambda o: o.get_full_name()), 'email',
             ('Roles', lambda o: ', '.join(g.name for g in o.groups.all())), 'is_active'],
    search=['username', 'first_name', 'last_name', 'email'], filters=['is_active', 'groups'],
    ordering=['username'], form_class=UsuarioForm, create_form_class=UsuarioCreateForm, allow_delete=False,
    detail=False,
    extra_actions=[('Activar / desactivar', 'usuario_toggle', 'auth.change_user', 'post')])
