from apps.core.crud import Crud

from .models import AuditLog

auditoria_crud = Crud(
    AuditLog, 'auditoria', 'Auditoría del sistema', prefix='auditoria',
    columns=['fecha', 'usuario_nombre', 'accion', 'modelo', 'objeto_repr', 'detalle', 'ip'],
    search=['usuario_nombre', 'objeto_repr', 'detalle', 'modelo'], filters=['accion', 'modelo'],
    allow_add=False, allow_edit=False, allow_delete=False, detail=False, exclude=[], per_page=25)
