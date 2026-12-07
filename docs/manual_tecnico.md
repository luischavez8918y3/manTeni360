# Manual técnico · ManteniTec 360
## Estados
**Ticket:** Pendiente → (Observado ↔ Pendiente) / Rechazado / Aprobado → En atención → Cerrado → (Reabierto → En atención).
**Orden:** Programada → Asignada → En proceso → Ejecutada → Validada → Cerrada.
Las transiciones están centralizadas en `apps/gestion/services.py` (una sola fuente de reglas, usada por la web y probada).

## Permisos personalizados
`gestion.evaluar_ticket`, `reabrir_ticket`, `ver_reportes`, `asignar_tecnico`, `validar_orden`, `cerrar_orden`.
Alcance de datos: `apps/gestion/scopes.py` (solicitante: sus tickets; técnico: sus órdenes; gestión/dirección: todo).

## Auditoría
`apps/auditoria/signals.py` registra creación, modificación (campo anterior → nuevo), eliminación, login, logout y fallos, con usuario e IP.
La API también registra al usuario autenticado por JWT.

## Extender
Para un nuevo módulo CRUD: modelo + `Crud(...)` en `views.py` + `urls = crud.urls()`; hereda búsqueda, filtros, paginación y permisos.

## Instalación y configuración

La instalación local se describe en `README.md`. Las credenciales y claves se leen desde `.env`; el archivo real no debe incluirse en Git. Para producción se requiere MySQL, `DEBUG=False`, hosts y orígenes CSRF válidos, SMTP institucional, HTTPS y una ubicación privada para `media/`.

## Animaciones de interfaz

La interfaz utiliza GSAP para entradas discretas de bloques y tarjetas. El contenido permanece visible cuando GSAP no carga y se omiten las animaciones si el navegador solicita movimiento reducido.
