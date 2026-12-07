# Análisis de requerimientos · ManteniTec 360

## 1. Identificación del proyecto

**Nombre:** ManteniTec 360 — Sistema de mantenimiento preventivo y correctivo.

**Institución:** IES Público Chancay.

**Programa:** Desarrollo de Sistemas de Información — VI ciclo.

**Proyecto de referencia:** Proyecto 08 de la especificación institucional.

## 2. Problemática

La institución necesita mantener bajo control los equipos, mobiliario e infraestructura que requieren atención. Cuando las solicitudes de mantenimiento, la programación preventiva, las asignaciones de técnicos y las evidencias de intervención se administran en registros separados, resulta difícil conocer el estado real de cada atención, identificar responsables, consultar antecedentes y verificar los costos o las fallas que se repiten.

ManteniTec 360 centraliza ese proceso en una aplicación web: relaciona cada solicitud con el activo o ambiente afectado, registra su evaluación, genera una orden de trabajo, permite documentar diagnóstico e intervención y conserva la validación, el cierre y el historial.

## 3. Objetivo general

Gestionar solicitudes, incidencias y mantenimiento de equipos, mobiliario e infraestructura con trazabilidad.

## 4. Objetivos específicos

- Mantener un registro consultable de equipos, ambientes y técnicos.
- Programar actividades preventivas por equipo o ambiente con frecuencias configurables.
- Registrar solicitudes correctivas con clasificación de falla, impacto y prioridad.
- Controlar la evaluación, asignación, ejecución, validación, cierre y eventual reapertura de las órdenes.
- Registrar intervenciones, repuestos, costos y evidencias antes y después del trabajo.
- Consultar historial, recurrencia y satisfacción del servicio.
- Proporcionar indicadores, notificaciones, reportes PDF/Excel y una API REST protegida.

## 5. Actores

| Actor | Participación principal |
|---|---|
| Administrador | Gestiona usuarios, roles, permisos y parámetros de operación |
| Responsable de mantenimiento | Evalúa solicitudes, asigna técnicos, administra planes y supervisa órdenes |
| Técnico | Atiende órdenes asignadas y registra diagnóstico, intervenciones, materiales y evidencias |
| Solicitante | Registra solicitudes, consulta su atención, subsana observaciones y califica el servicio |
| Responsable de laboratorio | Reporta necesidades de mantenimiento y consulta activos vinculados a su función |
| Dirección | Consulta indicadores, reportes e historial autorizado |

## 6. Alcance funcional

El sistema cubre los requerimientos generales RF-G01 a RF-G15 y los requerimientos específicos RF-MA01 a RF-MA25. La descripción verificable de cada requisito, su módulo de implementación y su estado se encuentra en `docs/matriz_cumplimiento.md`.

El flujo correctivo principal es:

**Solicitud → Evaluación → Aprobación → Orden de trabajo → Asignación → Diagnóstico e intervención → Evidencias y costos → Validación → Cierre.**

Cuando la falla persiste, se permite reabrir el ticket registrando el motivo. El flujo preventivo parte de un plan por equipo o ambiente, con una frecuencia y fecha siguiente de ejecución, y permite generar su orden correspondiente.

## 7. Requerimientos no funcionales

Se consideran los RNF01 a RNF17 definidos en el documento institucional: usabilidad, responsive, seguridad, control de acceso, integridad, rendimiento, mantenibilidad, escalabilidad, compatibilidad, respaldo, privacidad, interoperabilidad, accesibilidad, trazabilidad, portabilidad, configuración segura y seguridad web.

Los requisitos que necesitan una comprobación fuera del código —por ejemplo, rendimiento inferior a tres segundos, compatibilidad en navegadores concretos, auditoría de accesibilidad, restauración en un VPS y revisión legal de privacidad— se mantienen identificados como pendientes en la matriz de cumplimiento. No deben presentarse como pruebas superadas sin evidencia.

## 8. Reglas importantes del proceso

- Cada ticket debe identificar un equipo o un ambiente.
- Si se seleccionan equipo y ambiente, ambos deben corresponder entre sí.
- Las solicitudes observadas o rechazadas deben incluir una explicación.
- Solo una solicitud aprobada o reabierta puede generar una orden correctiva.
- Para finalizar una orden debe existir diagnóstico y al menos una intervención.
- Una orden ejecutada debe ser validada antes de cerrarse.
- El cierre registra una solución y un resultado.
- La reapertura registra el motivo y conserva el contador de reaperturas.
- Los costos se calculan sumando los costos registrados y los repuestos; no debe duplicarse el mismo gasto en ambos conceptos.
- Las evidencias aceptadas son archivos JPG, JPEG, PNG o PDF de hasta 5 MB y se consultan mediante una vista con autorización.

## 9. Exclusiones y dependencias externas

El sistema no sustituye los procedimientos administrativos internos de la institución. La política integral de privacidad, la definición de plazos de conservación, el correo SMTP institucional, la infraestructura MySQL de producción, la configuración real del VPS, la cuenta/prototipo Figma y las evidencias de pruebas deben ser provistos o validados por la institución.
