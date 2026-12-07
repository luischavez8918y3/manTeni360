from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password

from apps.core.crud import BootstrapForm, BootstrapModelForm

from .models import Perfil

User = get_user_model()


class UsuarioForm(BootstrapModelForm):
    groups = forms.ModelMultipleChoiceField(Group.objects.all(), required=False, label='Roles',
                                            widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'groups', 'is_active']

    def __init__(self, *a, request=None, **k):
        super().__init__(*a, **k)
        self.fields['groups'].widget.attrs['class'] = 'form-check-input'
        self.fields['first_name'].required = self.fields['last_name'].required = self.fields['email'].required = True


class UsuarioCreateForm(UsuarioForm):
    password1 = forms.CharField(label='Contraseña', widget=forms.PasswordInput, strip=False)
    password2 = forms.CharField(label='Repetir contraseña', widget=forms.PasswordInput, strip=False)

    class Meta(UsuarioForm.Meta):
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'groups', 'is_active']

    def clean(self):
        data = super().clean()
        if data.get('password1') != data.get('password2'):
            self.add_error('password2', 'Las contraseñas no coinciden.')
        elif data.get('password1'):
            tmp = User(username=data.get('username', ''), email=data.get('email', ''))
            try:
                validate_password(data['password1'], tmp)
            except forms.ValidationError as e:
                self.add_error('password1', e)
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            self.save_m2m()
        return user


class PerfilForm(BootstrapForm):
    first_name = forms.CharField(label='Nombres', max_length=150)
    last_name = forms.CharField(label='Apellidos', max_length=150)
    email = forms.EmailField(label='Correo electrónico')
    telefono = forms.CharField(label='Teléfono', max_length=20, required=False)
    cargo = forms.CharField(label='Cargo', max_length=100, required=False)

    def __init__(self, user, *a, **k):
        self.user = user
        perfil, _ = Perfil.objects.get_or_create(usuario=user)
        k.setdefault('initial', {}).update(first_name=user.first_name, last_name=user.last_name, email=user.email,
                                          telefono=perfil.telefono, cargo=perfil.cargo)
        super().__init__(*a, **k)

    def save(self):
        d = self.cleaned_data
        self.user.first_name, self.user.last_name, self.user.email = d['first_name'], d['last_name'], d['email']
        self.user.save()
        Perfil.objects.update_or_create(usuario=self.user, defaults={'telefono': d['telefono'], 'cargo': d['cargo']})
