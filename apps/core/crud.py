"""CRUD genérico con búsqueda, filtros, paginación (RF-G08, RF-G09) y permisos por rol (RF-G04)."""
from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db import models
from django.db.models import ProtectedError, Q
from django.forms import modelform_factory
from django.shortcuts import redirect
from django.urls import path, reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

BADGES = {
    'PENDIENTE': 'warning text-dark', 'OBSERVADO': 'secondary', 'RECHAZADO': 'danger', 'APROBADO': 'info text-dark',
    'EN_ATENCION': 'primary', 'CERRADO': 'success', 'REABIERTO': 'danger', 'PROGRAMADA': 'secondary',
    'ASIGNADA': 'info text-dark', 'EN_PROCESO': 'primary', 'EJECUTADA': 'warning text-dark', 'VALIDADA': 'success',
    'OPERATIVO': 'success', 'PENDIENTE_REVISION': 'warning text-dark', 'EN_MANTENIMIENTO': 'warning text-dark', 'INOPERATIVO': 'danger', 'BAJA': 'secondary',
    'BAJA': 'success', 'MEDIA': 'warning text-dark', 'ALTA': 'danger', 'CRITICA': 'dark',
    'BAJO': 'success', 'MEDIO': 'warning text-dark', 'ALTO': 'danger',
    'RESUELTO': 'success', 'PARCIAL': 'warning text-dark', 'NO_RESUELTO': 'danger',
}
BADGE_FIELDS = {'estado', 'prioridad', 'impacto', 'resultado'}


def formfield_cb(field, **kw):
    if isinstance(field, models.DateTimeField):
        kw['widget'] = forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M')
    elif isinstance(field, models.DateField):
        kw['widget'] = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
    elif isinstance(field, models.TextField):
        kw['widget'] = forms.Textarea(attrs={'rows': 3})
    ff = field.formfield(**kw)
    if ff is not None:
        style_field(ff)
    return ff


def style_field(ff):
    w = ff.widget
    if isinstance(w, forms.CheckboxInput):
        cls = 'form-check-input'
    elif isinstance(w, (forms.Select, forms.SelectMultiple)):
        cls = 'form-select'
    else:
        cls = 'form-control'
    w.attrs['class'] = (w.attrs.get('class', '') + ' ' + cls).strip()


class BootstrapForm(forms.Form):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for f in self.fields.values():
            style_field(f)


class BootstrapModelForm(forms.ModelForm):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for f in self.fields.values():
            style_field(f)


def cell(obj, col):
    """Devuelve (texto, clase_badge|None) para una columna (nombre de campo o (etiqueta, callable))."""
    if isinstance(col, tuple):
        val = col[1](obj)
        return (('—' if val in (None, '') else val), None)
    try:
        field = obj._meta.get_field(col)
    except Exception:
        field = None
    val = getattr(obj, col, None)
    if callable(val):
        val = val()
    if field is not None and getattr(field, 'choices', None):
        raw = val
        text = getattr(obj, f'get_{col}_display')()
        return text, (BADGES.get(raw, 'secondary') if col in BADGE_FIELDS else None)
    if isinstance(val, bool):
        return ('Sí' if val else 'No'), ('success' if val else 'secondary')
    if val is None or val == '':
        return '—', None
    if isinstance(val, models.fields.datetime.datetime):
        from django.utils import timezone
        return timezone.localtime(val).strftime('%d/%m/%Y %H:%M') if timezone.is_aware(val) else val.strftime('%d/%m/%Y %H:%M'), None
    if hasattr(val, 'strftime'):
        return val.strftime('%d/%m/%Y'), None
    return val, None


def col_label(model, col):
    if isinstance(col, tuple):
        return col[0]
    try:
        return str(model._meta.get_field(col).verbose_name).capitalize()
    except Exception:
        return col.replace('_', ' ').capitalize()


class PermMixin(PermissionRequiredMixin):
    raise_exception = True

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect_to_login(self.request.get_full_path())
        raise PermissionDenied


class Crud:
    def __init__(self, model, slug, title, columns, prefix=None, search=(), filters=(), fields=None, exclude=None,
                 ordering=None, select=(), scope=None, before_save=None, allow_add=True, allow_edit=True,
                 allow_delete=True, detail=True, after_save=None, extra_actions=(), form_class=None, create_form_class=None,
                 help_text='', per_page=15, list_template='crud/list.html'):
        self.model, self.slug, self.title = model, slug, title
        self.columns, self.prefix = columns, prefix or slug + 's'
        self.search, self.filters, self.fields, self.exclude = search, filters, fields, exclude
        self.ordering, self.select, self.scope, self.before_save = ordering, select, scope, before_save
        self.after_save = after_save
        self.allow_add, self.allow_edit, self.allow_delete, self.detail = allow_add, allow_edit, allow_delete, detail
        self.extra_actions, self.form_class, self.create_form_class = extra_actions, form_class, create_form_class
        self.help_text, self.per_page, self.list_template = help_text, per_page, list_template
        m = model._meta
        self.perm = {a: f'{m.app_label}.{a}_{m.model_name}' for a in ('view', 'add', 'change', 'delete')}

                      
    def n(self, action):
        return f'{self.slug}_{action}'

    def queryset(self, request):
        qs = self.model.objects.all()
        if self.select:
            qs = qs.select_related(*self.select)
        if self.scope:
            qs = self.scope(request.user, qs)
        return qs

    def get_form_class(self, creating):
        base = (self.create_form_class if creating and self.create_form_class else self.form_class)
        if base:
            return base
        kw = {'fields': self.fields} if self.fields else {'exclude': self.exclude or []}
        return modelform_factory(self.model, form=BootstrapModelForm, formfield_callback=formfield_cb, **kw)

    def urls(self):
        p, s = self.prefix, self.slug
        out = [path(f'{p}/', self._list(), name=self.n('list'))]
        if self.allow_add:
            out.append(path(f'{p}/nuevo/', self._create(), name=self.n('create')))
        if self.detail:
            out.append(path(f'{p}/<int:pk>/', self._detail(), name=self.n('detail')))
        if self.allow_edit:
            out.append(path(f'{p}/<int:pk>/editar/', self._update(), name=self.n('update')))
        if self.allow_delete:
            out.append(path(f'{p}/<int:pk>/eliminar/', self._delete(), name=self.n('delete')))
        return out

                      
    def _ctx(self, request):
        u = request.user
        return {'crud': self, 'can_add': self.allow_add and u.has_perm(self.perm['add']),
                'can_change': self.allow_edit and u.has_perm(self.perm['change']),
                'can_delete': self.allow_delete and u.has_perm(self.perm['delete'])}

    def _list(self):
        crud = self

        class V(PermMixin, ListView):
            permission_required = crud.perm['view']
            template_name = crud.list_template
            paginate_by = crud.per_page
            context_object_name = 'objects'

            def get_queryset(self):
                qs = crud.queryset(self.request)
                q = self.request.GET.get('q', '').strip()
                if q and crud.search:
                    cond = Q()
                    for f in crud.search:
                        cond |= Q(**{f + '__icontains': q})
                    qs = qs.filter(cond)
                for f in crud.filters:
                    v = self.request.GET.get(f)
                    if v not in (None, ''):
                        qs = qs.filter(**{f: v})
                if crud.ordering:
                    qs = qs.order_by(*crud.ordering)
                return qs.distinct()

            def get_context_data(self, **kw):
                ctx = super().get_context_data(**kw)
                ctx.update(crud._ctx(self.request))
                ctx['headers'] = [col_label(crud.model, c) for c in crud.columns]
                ctx['rows'] = [{'obj': o, 'cells': [cell(o, c) for c in crud.columns]} for o in ctx['page_obj']]
                flt = []
                for f in crud.filters:
                    field = crud.model._meta.get_field(f)
                    if field.choices:
                        opts = [(str(k), v) for k, v in field.choices]
                    elif isinstance(field, models.BooleanField):
                        opts = [('True', 'Sí'), ('False', 'No')]
                    elif field.is_relation:
                        opts = [(str(o.pk), str(o)) for o in field.related_model.objects.all()[:200]]
                    else:
                        continue
                    flt.append({'name': f, 'label': str(field.verbose_name).capitalize(), 'options': opts,
                                'value': self.request.GET.get(f, '')})
                ctx['filter_fields'] = flt
                params = self.request.GET.copy()
                params.pop('page', None)
                ctx['qs'] = params.urlencode()
                ctx['q'] = self.request.GET.get('q', '')
                ctx['actions'] = [a for a in crud.extra_actions if self.request.user.has_perm(a[2])]
                return ctx
        return V.as_view()

    def _detail(self):
        crud = self

        class V(PermMixin, DetailView):
            permission_required = crud.perm['view']
            template_name = 'crud/detail.html'

            def get_queryset(self):
                return crud.queryset(self.request)

            def get_context_data(self, **kw):
                ctx = super().get_context_data(**kw)
                ctx.update(crud._ctx(self.request))
                cols = [f.name for f in crud.model._meta.fields if f.name not in ('id', 'password')]
                ctx['items'] = [(col_label(crud.model, c), cell(self.object, c)) for c in cols]
                ctx['actions'] = [a for a in crud.extra_actions if self.request.user.has_perm(a[2])]
                return ctx
        return V.as_view()

    def _form_view(self, base, creating):
        crud = self

        class V(PermMixin, base):
            permission_required = crud.perm['add' if creating else 'change']
            template_name = 'crud/form.html'

            def get_queryset(self):
                return crud.queryset(self.request)

            def get_form_class(self):
                return crud.get_form_class(creating)

            def get_form_kwargs(self):
                kw = super().get_form_kwargs()
                if crud.form_class or crud.create_form_class:
                    kw['request'] = self.request
                return kw

            def get_context_data(self, **kw):
                ctx = super().get_context_data(**kw)
                ctx.update(crud._ctx(self.request))
                ctx['creating'] = creating
                return ctx

            def form_valid(self, form):
                if crud.before_save:
                    crud.before_save(self.request, form.instance, creating)
                resp = super().form_valid(form)
                if crud.after_save:
                    crud.after_save(self.request, self.object, creating)
                messages.success(self.request, 'Registro guardado correctamente.')
                return resp

            def get_success_url(self):
                return reverse(crud.n('list'))
        return V.as_view()

    def _create(self):
        return self._form_view(CreateView, True)

    def _update(self):
        return self._form_view(UpdateView, False)

    def _delete(self):
        crud = self

        class V(PermMixin, DeleteView):
            permission_required = crud.perm['delete']
            template_name = 'crud/delete.html'

            def get_queryset(self):
                return crud.queryset(self.request)

            def get_context_data(self, **kw):
                ctx = super().get_context_data(**kw)
                ctx['crud'] = crud
                return ctx

            def form_valid(self, form):
                try:
                    self.object.delete()
                    messages.success(self.request, 'Registro eliminado.')
                except ProtectedError:
                    messages.error(self.request, 'No se puede eliminar: el registro tiene información relacionada.')
                return redirect(crud.n('list'))
        return V.as_view()
