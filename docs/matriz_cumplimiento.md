# Matriz de cumplimiento · ManteniTec 360

Referencia: *Especificación de requerimientos de ocho sistemas web institucionales*, Proyecto 08, páginas 16–20.

## Requerimientos generales

| Código | Verificación en el proyecto | Estado |
|---|---|---|
| RF-G01 Autenticación | Django Authentication, sesiones, login y logout | Implementado |
| RF-G02 Gestión de usuarios | CRUD de usuarios, activación y desactivación | Implementado |
| RF-G03 Roles | Grupos de Django definidos en `apps/usuarios/roles.py` | Implementado |
| RF-G04 Permisos | Permisos por vista, módulo y API; alcance por usuario | Implementado |
| RF-G05 Perfil | Edición de datos personales y cambio de contraseña | Implementado |
| RF-G06 Recuperación de contraseña | Vistas de recuperación de Django | Implementado; requiere SMTP real para enviar correos fuera del entorno local |
| RF-G07 Dashboard | Indicadores y gráficos de Chart.js con datos del ORM | Implementado |
| RF-G08 Búsqueda y filtros | Búsqueda y filtros en listados CRUD y reportes; valida fechas, rangos y estados recibidos en exportaciones | Implementado |
| RF-G09 Paginación | Paginación de listados CRUD, notificaciones y API | Implementado |
| RF-G10 Notificaciones | Avisos internos por usuario y alertas de mantenimiento | Implementado |
| RF-G11 Reportes PDF | Generación con ReportLab | Implementado |
| RF-G12 Reportes Excel | Exportación XLSX con Openpyxl | Implementado |
| RF-G13 Auditoría | Registro de usuario, fecha, IP, acción y cambios | Implementado |
| RF-G14 Historial | Historial de equipo, tickets y órdenes basado en auditoría | Implementado |
| RF-G15 API REST | Django REST Framework y tokens JWT | Implementado |

## Requerimientos específicos RF-MA

| Código | Funcionalidad | Componentes principales | Estado |
|---|---|---|---|
| RF-MA01 | Equipos | `apps/contactos/models.py`, `views.py` | Implementado |
| RF-MA02 | Ambientes | `Ambiente`, CRUD y filtros | Implementado |
| RF-MA03 | Técnicos | `Tecnico`, disponibilidad y especialidad | Implementado |
| RF-MA04 | Tipos preventivo/correctivo | `OrdenTrabajo.tipo` | Implementado |
| RF-MA05 | Planes por equipo o ambiente | `PlanMantenimiento` | Implementado |
| RF-MA06 | Frecuencias | Diaria, semanal, mensual, trimestral y anual | Implementado |
| RF-MA07 | Calendario | Vista mensual con planes y órdenes | Implementado |
| RF-MA08 | Alertas | Comando `generar_alertas` y notificaciones internas | Implementado; debe programarse en cron/Task Scheduler |
| RF-MA09 | Solicitudes | Tickets de atención | Implementado |
| RF-MA10 | Tickets | Código correlativo `TCK-año-número` | Implementado |
| RF-MA11 | Incidencias | Tipo de falla, impacto y prioridad | Implementado |
| RF-MA12 | Evaluación | Aprobar, observar, rechazar y solicitar subsanación | Implementado |
| RF-MA13 | Asignación | Técnico responsable y disponibilidad | Implementado |
| RF-MA14 | Órdenes | Orden preventiva o correctiva | Implementado |
| RF-MA15 | Diagnóstico | Diagnóstico y acciones recomendadas | Implementado |
| RF-MA16 | Intervenciones | Fecha, actividad, horas y responsable | Implementado |
| RF-MA17 | Repuestos | Cantidad, costo unitario y total calculado | Implementado |
| RF-MA18 | Costos | Materiales, servicios y mano de obra | Implementado |
| RF-MA19 | Evidencias | Adjuntos antes/después; extensión, firma de archivo y tamaño validados | Implementado |
| RF-MA20 | Validación | Confirmación de atención ejecutada | Implementado |
| RF-MA21 | Cierre | Solución, resultado y fecha de cierre | Implementado |
| RF-MA22 | Reapertura | Motivo y contador de reaperturas | Implementado |
| RF-MA23 | Historial | Intervenciones, costos y cambios por equipo/orden | Implementado |
| RF-MA24 | Satisfacción | Encuesta de 1 a 5 por ticket cerrado | Implementado |
| RF-MA25 | Recurrencia | Equipos con fallas repetidas en periodo configurable | Implementado |

## Requerimientos no funcionales

| Código | Evaluación | Estado |
|---|---|---|
| RNF01 Usabilidad | Navegación consistente, formularios y mensajes claros | Implementado en interfaz |
| RNF02 Responsive | Bootstrap 5 y reglas para tablet y móvil | Implementado en interfaz; falta validación visual en dispositivos reales |
| RNF03 Seguridad | Hash de contraseñas gestionado por Django, cookies seguras en producción | Implementado en código; requiere configuración de producción |
| RNF04 Acceso | Permisos en vistas y API, scopes para tickets y órdenes | Implementado |
| RNF05 Integridad | Claves foráneas, restricciones, validación de relación equipo/ambiente y flujo | Implementado en código; falta prueba sobre la BD destino |
| RNF06 Rendimiento | El objetivo es responder en menos de tres segundos | Pendiente de prueba de carga con condiciones definidas |
| RNF07 Mantenibilidad | Aplicaciones separadas por dominio y lógica de negocio centralizada | Implementado |
| RNF08 Escalabilidad | Módulos independientes y ORM | Implementado a nivel de arquitectura |
| RNF09 Compatibilidad | HTML5, CSS3, Bootstrap 5 y JavaScript moderno | Implementado; falta matriz de navegadores probada |
| RNF10 Respaldo | Comandos `respaldo` y `restaurar` | Implementado en código; falta evidencia de restauración en servidor |
| RNF11 Privacidad | Aviso de tratamiento de datos y controles de acceso | Parcial; la política institucional, base legal, conservación y autorizaciones requieren revisión de la institución |
| RNF12 Interoperabilidad | API REST protegida con JWT y permisos | Implementado |
| RNF13 Accesibilidad | Etiquetas, foco visible, enlace para saltar al contenido y preferencias de movimiento reducido respetadas por GSAP | Parcial; falta auditoría WCAG y pruebas completas con teclado/lector de pantalla |
| RNF14 Trazabilidad | Auditoría automática de creación, modificación, eliminación y autenticación | Implementado |
| RNF15 Portabilidad | Configuración Gunicorn, Nginx y servicio para VPS Linux | Preparado; despliegue real pendiente |
| RNF16 Configuración segura | Variables en `.env`, `.env.example` y exclusión de secretos del repositorio | Implementado; cada entorno debe definir sus secretos |
| RNF17 Seguridad web | CSRF, autoescape, ORM, límites de carga, validación de archivos y permisos | Implementado en código; requiere prueba de seguridad antes de producción |

## Tecnologías obligatorias

| Tecnología del documento | Evidencia del proyecto | Estado |
|---|---|---|
| Python y Django | `requirements.txt`, `config/`, `apps/` | Implementado |
| MySQL y Django ORM | Motor MySQL configurado por defecto; modelos Django | Implementado; conexión real depende de MySQL local |
| HTML5, CSS3, Bootstrap 5, JavaScript y Templates | `templates/`, `static/` | Implementado |
| Django Authentication | Sesiones y vistas de autenticación | Implementado |
| Django Groups y Permissions | Roles en `apps/usuarios/roles.py` | Implementado |
| Django REST Framework y Simple JWT | `apps/api/` | Implementado |
| Chart.js | Gráficos del dashboard | Implementado |
| ReportLab y Openpyxl | PDF y XLSX | Implementado |
| QRCode | Etiqueta QR de equipos | Implementado |
| Git y GitHub | No se incluye la carpeta `.git` en el ZIP recibido | No verificado; no se realizó push ni commit |
| VS Code y MySQL Workbench | Herramientas del entorno de desarrollo | Requiere uso local |
| Gunicorn, Nginx, VPS Linux y HTTPS | Archivos de `deploy/` | Preparado; despliegue real pendiente |

## Entregables

| Entregable del documento | Situación |
|---|---|
| Problemática, objetivos y actores | Incorporados en `docs/analisis_requerimientos.md` |
| RF y RNF | Cubiertos en esta matriz y en el código |
| Diagrama entidad-relación | `docs/diagrama_er.md` |
| Diccionario de datos | `docs/diccionario_datos.md` |
| Prototipo Figma | Pendiente de crear/exportar desde una cuenta Figma institucional |
| Implementación Django/MySQL | Código del proyecto; la conexión a la instancia local debe configurarse |
| Plan de pruebas | `docs/plan_pruebas.md` |
| Evidencias de pruebas funcionales y de seguridad | Pendientes de ejecutar y capturar en el equipo/servidor de destino |
| Manual técnico e instalación | `docs/manual_tecnico.md` y `README.md` |
| Entorno de pruebas | Preparación local pendiente de ejecutar con dependencias y base de datos instaladas |
| Sustentación | Actividad académica pendiente |

## Alcance de esta verificación

La revisión se realizó sobre el código fuente del ZIP entregado y los documentos del proyecto. El entorno de ejecución de esta sesión no dispone de Django ni de `mysqlclient`, y no fue posible instalar dependencias desde Internet. Por ello no se afirma que el servidor o las pruebas automatizadas hayan sido ejecutados aquí. Antes de presentar el proyecto deben ejecutarse los comandos del README, completar la configuración SMTP si se usará recuperación por correo, verificar la conexión a MySQL y guardar evidencias de las pruebas pendientes.
