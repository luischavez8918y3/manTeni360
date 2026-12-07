# Plan de pruebas · ManteniTec 360

## Preparación

1. Instalar las dependencias de `requirements.txt`.
2. Configurar `.env` con `DJANGO_DEBUG=True` y una base de datos de pruebas SQLite o una instancia MySQL separada.
3. Ejecutar `python manage.py migrate`.
4. Ejecutar `python manage.py check`.
5. Ejecutar `python manage.py test apps`.

No se deben ejecutar estas pruebas contra la base de datos institucional de producción.

## Pruebas funcionales automatizadas definidas

| ID | Caso | Requerimiento | Resultado esperado | Prueba automatizada |
|---|---|---|---|---|
| PF-01 | Flujo solicitud a cierre | RF-MA09 a RF-MA21 | Ticket cerrado, equipo actualizado y costo total correcto | `FlujoTests.test_flujo_completo` |
| PF-02 | Observar o rechazar sin motivo | RF-MA12 | La operación es rechazada por validación | `FlujoTests.test_flujo_completo` |
| PF-03 | Finalizar sin diagnóstico o intervención | RF-MA15, RF-MA16 | La orden no se puede finalizar | `FlujoTests.test_flujo_completo` |
| PF-04 | Reapertura de ticket | RF-MA22 | Estado reabierto y contador incrementado | `FlujoTests.test_flujo_completo` |
| PF-05 | Generar orden desde plan | RF-MA05, RF-MA06 | Orden preventiva y siguiente fecha calculada | `FlujoTests.test_plan_genera_orden_y_avanza_fecha` |
| PF-06 | Alertas de mantenimiento | RF-MA08 | Se crean avisos internos | Comando `generar_alertas` |
| PF-07 | Reportes PDF y Excel | RF-G11, RF-G12 | Descarga con contenido y formato correcto | `PermisosTests.test_reportes_y_dashboard` |
| PF-08 | Dashboard | RF-G07 | Indicadores y gráficos disponibles | `PermisosTests.test_reportes_y_dashboard` |
| PF-09 | Administración de usuarios | RF-G02 a RF-G04 | Alta, asignación de rol y desactivación | `PermisosTests.test_admin_gestiona_usuarios` |
| PF-10 | Navegación de módulos | RNF01 | Las vistas autorizadas responden correctamente | `PermisosTests.test_todas_las_pantallas_del_jefe` |
| PF-11 | Filtros de reportes | RF-G08, RF-G11, RF-G12 | Acepta rangos válidos y rechaza fechas, rangos o estados no válidos | `ParametrosReporteTests` |

## Pruebas de seguridad automatizadas definidas

| ID | Caso | Requerimiento | Resultado esperado | Prueba |
|---|---|---|---|---|
| PS-01 | Acceso sin sesión | RF-G01 | Redirección al login | `PermisosTests.test_requiere_login` |
| PS-02 | Alcance de tickets | RNF04 | El solicitante solo ve sus tickets | `PermisosTests.test_solicitante_solo_ve_sus_tickets` |
| PS-03 | Módulos por rol | RF-G04 | Respuesta 403 para módulos sin permiso | `PermisosTests.test_solicitante_no_accede_a_modulos_restringidos` |
| PS-04 | Acción sin permiso | RNF04 | Respuesta 403 | `PermisosTests.test_solicitante_no_puede_evaluar` |
| PS-05 | Intentos fallidos de login | RNF17 | Bloqueo temporal al alcanzar el límite | `PermisosTests.test_bloqueo_por_intentos` |
| PS-06 | API sin token | RF-G15 | Respuesta 401 | `ApiTests.test_sin_token_401` |
| PS-07 | Permisos y alcance API | RNF04, RNF12 | Respuestas 403 y datos limitados al usuario | `ApiTests` |

## Pruebas manuales y evidencia por obtener

| ID | Comprobación | Requerimiento | Evidencia que debe guardarse |
|---|---|---|---|
| PM-01 | Diseños en escritorio, tablet y móvil | RNF02 | Capturas en resoluciones distintas |
| PM-02 | Navegación completa con teclado y foco visible | RNF13 | Lista de pasos y capturas |
| PM-03 | Auditoría de accesibilidad | RNF13 | Informe de herramienta y revisión manual |
| PM-04 | Validación de carga y descarga de JPG, PNG y PDF; rechazo de archivos no válidos y mayores a 5 MB | RF-MA19, RNF17 | Capturas y archivos de prueba |
| PM-05 | Rendimiento bajo una carga definida | RNF06 | Herramienta, número de usuarios, duración y tiempos medidos |
| PM-06 | Respaldo y restauración de base de datos de prueba | RNF10 | Archivo creado y registro de restauración exitosa |
| PM-07 | SMTP de recuperación de contraseña | RF-G06 | Correo de prueba recibido |
| PM-08 | Despliegue con HTTPS en VPS Linux | RNF15, RNF16 | URL, certificado, logs y configuración sin secretos |
| PM-09 | Matriz de navegadores modernos | RNF09 | Versiones y resultados por navegador |
| PM-10 | Revisión de privacidad y tratamiento de datos | RNF11 | Aprobación y política institucional |

## Registro de resultados

Las pruebas definidas en este documento todavía deben ejecutarse en el entorno del proyecto. Completar una fila de resultados con fecha, responsable, entorno, resultado obtenido, observaciones y evidencia antes de afirmar que una prueba fue superada.
