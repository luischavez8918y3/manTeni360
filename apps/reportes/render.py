import io
from datetime import datetime
from xml.sax.saxutils import escape

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

AZUL, CELESTE = colors.HexColor('#102747'), colors.HexColor('#B9DCF2')


def _pie(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(1.5 * cm, 1 * cm, 'ManteniTec 360 · IES Público Chancay')
    canvas.drawRightString(doc.pagesize[0] - 1.5 * cm, 1 * cm, f'Página {doc.page}')
    canvas.restoreState()


def pdf(titulo, headers, rows, usuario='', horizontal=True, extra=None):
    buf = io.BytesIO()
    size = landscape(A4) if horizontal else A4
    doc = SimpleDocTemplate(buf, pagesize=size, leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1.5 * cm,
                            bottomMargin=1.8 * cm, title=titulo)
    ss = getSampleStyleSheet()
    h = ParagraphStyle('h', parent=ss['Title'], textColor=AZUL, fontSize=16, alignment=0)
    c = ParagraphStyle('c', parent=ss['BodyText'], fontSize=8, leading=10)
    ch = ParagraphStyle('ch', parent=c, textColor=colors.white, fontName='Helvetica-Bold')
    story = [Paragraph(titulo, h),
             Paragraph(f'Generado el {timezone.localtime():%d/%m/%Y %H:%M} por {usuario}', ss['Normal']), Spacer(1, 10)]
    data = [[Paragraph(escape(str(x)), ch) for x in headers]] + [[Paragraph(escape(str(x if x is not None else '')).replace('\n', '<br/>'), c) for x in r] for r in rows]
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), AZUL), ('GRID', (0, 0), (-1, -1), 0.25, colors.lightgrey),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F4F7FB')]),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    story.append(t)
    if not rows:
        story.append(Paragraph('Sin registros para los filtros indicados.', ss['Normal']))
    for blk in (extra or []):
        story.append(Spacer(1, 12))
        story.append(blk)
    doc.build(story, onFirstPage=_pie, onLaterPages=_pie)
    return buf.getvalue()


def _seguro(v):
                                                   
    if isinstance(v, str) and v[:1] in ('=', '+', '-', '@'):
        return "'" + v
    return v


def xlsx(titulo, headers, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = titulo[:31]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='102747')
        cell.alignment = Alignment(vertical='center')
    for r in rows:
        ws.append([_seguro(v) for v in r])
    for i, hd in enumerate(headers, 1):
        ancho = max([len(str(hd))] + [len(str(r[i - 1])) for r in rows[:200]]) + 2
        ws.column_dimensions[get_column_letter(i)].width = min(ancho, 60)
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
