# Diccionario de datos · ManteniTec 360

## contactos_ambiente
*Ambiente*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| codigo | CharField(20) | No | UNIQUE | Código |
| nombre | CharField(120) | No |  | Nombre |
| tipo | CharField(15) | No |  | Tipo |
| ubicacion | CharField(150) | No |  | Ubicación |
| responsable_id | ForeignKey | Sí | FK → auth_user | Responsable |
| activo | BooleanField | No |  | Activo |

## contactos_equipo
*Equipo*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| codigo_interno | CharField(20) | Sí | UNIQUE | Código interno correlativo generado por el sistema (EQ-0001, EQ-0002, etc.) |
| codigo_patrimonial | CharField(30) | No | UNIQUE | Código patrimonial oficial de la institución |
| descripcion | CharField(200) | No |  | Descripción |
| categoria | CharField(15) | No |  | Categoría |
| marca | CharField(80) | No |  | Marca |
| modelo | CharField(80) | No |  | Modelo |
| serie | CharField(80) | No |  | Serie |
| ambiente_id | ForeignKey | No | FK → contactos_ambiente | Ambiente |
| estado | CharField(20) | No |  | Estado: operativo, pendiente de revisión, en mantenimiento, inoperativo o dado de baja |
| sujeto_mantenimiento | BooleanField | No |  | Sujeto a mantenimiento |
| activo | BooleanField | No |  | Activo |

## contactos_tecnico
*Tecnico*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| usuario_id | OneToOneField | Sí | FK → auth_user | Usuario |
| nombres | CharField(80) | No |  | Nombres |
| apellidos | CharField(80) | No |  | Apellidos |
| especialidad | CharField(120) | No |  | Especialidad |
| telefono | CharField(20) | No |  | Teléfono |
| email | CharField(254) | No |  | Email |
| disponibilidad | CharField(150) | No |  | Horario de disponibilidad |
| disponible | BooleanField | No |  | Disponible |

## gestion_planmantenimiento
*Plan de mantenimiento*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| nombre | CharField(120) | No |  | Nombre |
| actividad | TextField | No |  | Actividades a realizar |
| equipo_id | ForeignKey | Sí | FK → contactos_equipo | Equipo |
| ambiente_id | ForeignKey | Sí | FK → contactos_ambiente | Ambiente |
| frecuencia | CharField(12) | No |  | Frecuencia |
| fecha_inicio | DateField | No |  | Fecha de inicio |
| proxima_fecha | DateField | Sí |  | Próxima ejecución |
| tecnico_id | ForeignKey | Sí | FK → contactos_tecnico | Técnico |
| activo | BooleanField | No |  | Activo |

## gestion_ticket
*Ticket*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| codigo | CharField(20) | Sí | UNIQUE | Código |
| solicitante_id | ForeignKey | No | FK → auth_user | Solicitante |
| equipo_id | ForeignKey | Sí | FK → contactos_equipo | Equipo |
| ambiente_id | ForeignKey | Sí | FK → contactos_ambiente | Ambiente |
| asunto | CharField(150) | No |  | Asunto |
| descripcion | TextField | No |  | Descripción |
| tipo_falla | CharField(16) | No |  | Tipo de falla |
| impacto | CharField(6) | No |  | Impacto |
| prioridad | CharField(8) | No |  | Prioridad |
| estado | CharField(12) | No |  | Estado |
| fecha_registro | DateTimeField | No |  | Registrado |
| evaluado_por_id | ForeignKey | Sí | FK → auth_user | Evaluado por |
| fecha_evaluacion | DateTimeField | Sí |  | Fecha evaluacion |
| observacion_evaluacion | TextField | No |  | Observación de evaluación |
| solucion | TextField | No |  | Solución |
| resultado | CharField(12) | No |  | Resultado |
| fecha_cierre | DateTimeField | Sí |  | Cerrado |
| reaperturas | PositiveIntegerField | No |  | Reaperturas |

## gestion_ordentrabajo
*Orden de trabajo*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| codigo | CharField(20) | Sí | UNIQUE | Código |
| tipo | CharField(10) | No |  | Tipo |
| ticket_id | ForeignKey | Sí | FK → gestion_ticket | Ticket |
| plan_id | ForeignKey | Sí | FK → gestion_planmantenimiento | Plan |
| equipo_id | ForeignKey | Sí | FK → contactos_equipo | Equipo |
| ambiente_id | ForeignKey | Sí | FK → contactos_ambiente | Ambiente |
| tecnico_id | ForeignKey | Sí | FK → contactos_tecnico | Técnico |
| estado | CharField(12) | No |  | Estado |
| fecha_programada | DateField | No |  | Fecha programada |
| fecha_inicio | DateTimeField | Sí |  | Inicio |
| fecha_fin | DateTimeField | Sí |  | Fin |
| diagnostico | TextField | No |  | Diagnóstico |
| acciones_recomendadas | TextField | No |  | Acciones recomendadas |
| observaciones | TextField | No |  | Observaciones |
| validado_por_id | ForeignKey | Sí | FK → auth_user | Validado por |
| fecha_validacion | DateTimeField | Sí |  | Validación |
| solucion | TextField | No |  | Solución |
| resultado | CharField(12) | No |  | Resultado |
| fecha_cierre | DateTimeField | Sí |  | Cierre |
| creado | DateTimeField | No |  | Creado |

## seguimiento_intervencion
*Intervención*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| orden_id | ForeignKey | No | FK → gestion_ordentrabajo | Orden |
| fecha | DateField | No |  | Fecha |
| descripcion | TextField | No |  | Actividad realizada |
| horas | DecimalField | No |  | Horas |
| registrado_por_id | ForeignKey | Sí | FK → auth_user | Registrado por |

## seguimiento_repuesto
*Repuesto*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| orden_id | ForeignKey | No | FK → gestion_ordentrabajo | Orden |
| nombre | CharField(150) | No |  | Nombre |
| cantidad | PositiveIntegerField | No |  | Cantidad |
| costo_unitario | DecimalField | No |  | Costo unitario (s/) |

## seguimiento_costo
*Costo*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| orden_id | ForeignKey | No | FK → gestion_ordentrabajo | Orden |
| concepto | CharField(10) | No |  | Concepto |
| descripcion | CharField(200) | No |  | Descripción |
| monto | DecimalField | No |  | Monto (s/) |

## seguimiento_evidencia
*Evidencia*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| orden_id | ForeignKey | No | FK → gestion_ordentrabajo | Orden |
| momento | CharField(8) | No |  | Momento |
| archivo | FileField(100) | No |  | Archivo |
| descripcion | CharField(200) | No |  | Descripción |
| subido | DateTimeField | No |  | Subido |

## seguimiento_satisfaccion
*Encuesta de satisfacción*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| ticket_id | OneToOneField | No | FK → gestion_ticket | Ticket |
| usuario_id | ForeignKey | No | FK → auth_user | Usuario |
| calificacion | PositiveSmallIntegerField | No |  | Calificación (1-5) |
| comentario | TextField | No |  | Comentario |
| fecha | DateTimeField | No |  | Fecha |

## notificaciones_notificacion
*Notificación*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| usuario_id | ForeignKey | No | FK → auth_user | Usuario |
| titulo | CharField(120) | No |  | Titulo |
| mensaje | CharField(300) | No |  | Mensaje |
| url | CharField(200) | No |  | Url |
| leida | BooleanField | No |  | Leida |
| creada | DateTimeField | No |  | Creada |

## auditoria_auditlog
*Registro de auditoría*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| usuario_id | ForeignKey | Sí | FK → auth_user | Usuario |
| usuario_nombre | CharField(150) | No |  | Usuario nombre |
| fecha | DateTimeField | No |  | Fecha |
| accion | CharField(14) | No |  | Accion |
| modelo | CharField(60) | No |  | Modelo |
| objeto_id | CharField(30) | No |  | Objeto id |
| objeto_repr | CharField(200) | No |  | Objeto repr |
| detalle | TextField | No |  | Detalle |
| ip | GenericIPAddressField(39) | Sí |  | Ip |

## usuarios_perfil
*Perfil*

| Campo | Tipo | Nulo | Clave / relación | Descripción |
|---|---|---|---|---|
| id | BigAutoField | No | PK | Id |
| usuario_id | OneToOneField | No | FK → auth_user | Usuario |
| telefono | CharField(20) | No |  | Teléfono |
| cargo | CharField(100) | No |  | Cargo |
