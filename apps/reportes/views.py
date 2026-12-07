import datetime

from django.contrib.auth.decorators import login_required, permission_required
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib import colors

from apps.gestion.models import OrdenTrabajo, PlanMantenimiento, Ticket
from apps.contactos.models import Equipo
from apps.gestion.scopes import orden_scope

from . import builders, render as rr


def _parametros(request, tipo):
    valores = {}
    for nombre in ('desde', 'hasta'):
        valor = request.GET.get(nombre, '').strip()
        try:
            valores[nombre] = datetime.date.fromisoformat(valor) if valor else None
        except ValueError as exc:
            raise ValueError(f'La fecha «{nombre}» no tiene un formato válido.') from exc
    if valores['desde'] and valores['hasta'] and valores['desde'] > valores['hasta']:
        raise ValueError('La fecha «Desde» no puede ser posterior a «Hasta».')

    estado = request.GET.get('estado', '').strip()
    opciones = {
        'tickets': {codigo for codigo, _ in Ticket.ESTADOS},
        'ordenes': {codigo for codigo, _ in OrdenTrabajo.ESTADOS},
        'equipos': {codigo for codigo, _ in Equipo.ESTADOS},
        'planes': {'VENCIDO', 'PROXIMO', 'VIGENTE', 'INACTIVO'},
        'costos': {codigo for codigo, _ in OrdenTrabajo.ESTADOS},
    }
    if estado and estado not in opciones.get(tipo, set()):
        raise ValueError('El estado seleccionado no es válido para este reporte.')
    valores['estado'] = estado
    return valores


@login_required
@permission_required('gestion.ver_reportes', raise_exception=True)
def indice(request):
    return render(request, 'reportes/indice.html', {
        'tipos': builders.TIPOS, 'estados_ticket': Ticket.ESTADOS, 'estados_orden': OrdenTrabajo.ESTADOS,
        'estados_equipo': Equipo.ESTADOS, 'estados_plan': [('VENCIDO', 'Vencido'), ('PROXIMO', 'Próximo'),
                                                            ('VIGENTE', 'Vigente'), ('INACTIVO', 'Inactivo')]})


@login_required
@permission_required('gestion.ver_reportes', raise_exception=True)
def descargar(request, tipo, formato):
    if tipo not in builders.TIPOS or formato not in ('pdf', 'xlsx'):
        raise Http404
    try:
        p = _parametros(request, tipo)
    except ValueError as exc:
        return HttpResponseBadRequest(str(exc), content_type='text/plain; charset=utf-8')
    titulo, headers, rows = builders.TIPOS[tipo][1](request.user, p)
    if formato == 'pdf':
        data, ctype = rr.pdf(titulo, headers, rows, request.user.get_username()), 'application/pdf'
    else:
        data, ctype = rr.xlsx(titulo, headers, rows), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    resp = HttpResponse(data, content_type=ctype)
    resp['Content-Disposition'] = f'attachment; filename="{tipo}_{timezone.localdate():%Y%m%d}.{formato}"'
    return resp


@login_required
def orden_pdf(request, pk):
    from django.core.exceptions import PermissionDenied
    if not request.user.has_perm('gestion.view_ordentrabajo'):
        raise PermissionDenied
    o = get_object_or_404(orden_scope(request.user, OrdenTrabajo.objects.select_related('equipo', 'ambiente', 'tecnico', 'ticket')), pk=pk)
    ss = getSampleStyleSheet()
    filas = [['Tipo', o.get_tipo_display()], ['Estado', o.get_estado_display()],
             ['Equipo / ambiente', str(o.equipo or o.ambiente)], ['Técnico', o.tecnico.nombre_completo if o.tecnico else '—'],
             ['Ticket', o.ticket.codigo if o.ticket else '—'], ['Programada', f'{o.fecha_programada:%d/%m/%Y}'],
             ['Diagnóstico', o.diagnostico or '—'], ['Acciones recomendadas', o.acciones_recomendadas or '—'],
             ['Solución', o.solucion or '—'], ['Resultado', o.get_resultado_display() if o.resultado else '—']]
    if request.user.has_perm('seguimiento.view_costo'):
        filas.append(['Costo total', f'S/ {o.costo_total:.2f}'])
    from xml.sax.saxutils import escape
    t = Table([[Paragraph(f'<b>{escape(str(a))}</b>', ss['BodyText']), Paragraph(escape(str(b)).replace("\n", "<br/>"), ss['BodyText'])] for a, b in filas],
              colWidths=[130, 380])
    t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.25, colors.lightgrey), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B9DCF2'))]))
                                               
    import io
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Spacer
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1.5 * cm,
                            bottomMargin=1.8 * cm, title=f'Orden {o.codigo}')
    rows = [[f'{i.fecha:%d/%m/%Y}', i.descripcion, str(i.horas)] for i in o.intervenciones.all()]
    inter = Table([['Fecha', 'Intervención', 'Horas']] + rows, colWidths=[70, 370, 70])
    inter.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), rr.AZUL), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                               ('GRID', (0, 0), (-1, -1), 0.25, colors.lightgrey), ('FONTSIZE', (0, 0), (-1, -1), 8)]))
    doc.build([Paragraph(f'Orden de trabajo {o.codigo}', ss['Title']), t, Spacer(1, 14),
               Paragraph('<b>Intervenciones</b>', ss['Heading3']), inter], onFirstPage=rr._pie, onLaterPages=rr._pie)
    resp = HttpResponse(buf.getvalue(), content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="{o.codigo}.pdf"'
    return resp
