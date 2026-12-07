# Diagrama Entidad-Relación

Compatible con Mermaid (GitHub, VS Code).

```mermaid
erDiagram
    contactos_ambiente {
        BigAutoField id PK
        CharField codigo
        CharField nombre
        CharField tipo
        CharField ubicacion
        ForeignKey responsable_id FK
        BooleanField activo
    }
    contactos_equipo {
        BigAutoField id PK
        CharField codigo_interno UNIQUE
        CharField codigo_patrimonial
        CharField descripcion
        CharField categoria
        CharField marca
        CharField modelo
        CharField serie
        ForeignKey ambiente_id FK
        CharField estado
        BooleanField sujeto_mantenimiento
        BooleanField activo
    }
    contactos_tecnico {
        BigAutoField id PK
        OneToOneField usuario_id FK
        CharField nombres
        CharField apellidos
        CharField especialidad
        CharField telefono
        CharField email
        CharField disponibilidad
        BooleanField disponible
    }
    gestion_planmantenimiento {
        BigAutoField id PK
        CharField nombre
        TextField actividad
        ForeignKey equipo_id FK
        ForeignKey ambiente_id FK
        CharField frecuencia
        DateField fecha_inicio
        DateField proxima_fecha
        ForeignKey tecnico_id FK
        BooleanField activo
    }
    gestion_ticket {
        BigAutoField id PK
        CharField codigo
        ForeignKey solicitante_id FK
        ForeignKey equipo_id FK
        ForeignKey ambiente_id FK
        CharField asunto
        TextField descripcion
        CharField tipo_falla
        CharField impacto
        CharField prioridad
        CharField estado
        DateTimeField fecha_registro
        ForeignKey evaluado_por_id FK
        DateTimeField fecha_evaluacion
        TextField observacion_evaluacion
        TextField solucion
        CharField resultado
        DateTimeField fecha_cierre
        PositiveIntegerField reaperturas
    }
    gestion_ordentrabajo {
        BigAutoField id PK
        CharField codigo
        CharField tipo
        ForeignKey ticket_id FK
        ForeignKey plan_id FK
        ForeignKey equipo_id FK
        ForeignKey ambiente_id FK
        ForeignKey tecnico_id FK
        CharField estado
        DateField fecha_programada
        DateTimeField fecha_inicio
        DateTimeField fecha_fin
        TextField diagnostico
        TextField acciones_recomendadas
        TextField observaciones
        ForeignKey validado_por_id FK
        DateTimeField fecha_validacion
        TextField solucion
        CharField resultado
        DateTimeField fecha_cierre
        DateTimeField creado
    }
    seguimiento_intervencion {
        BigAutoField id PK
        ForeignKey orden_id FK
        DateField fecha
        TextField descripcion
        DecimalField horas
        ForeignKey registrado_por_id FK
    }
    seguimiento_repuesto {
        BigAutoField id PK
        ForeignKey orden_id FK
        CharField nombre
        PositiveIntegerField cantidad
        DecimalField costo_unitario
    }
    seguimiento_costo {
        BigAutoField id PK
        ForeignKey orden_id FK
        CharField concepto
        CharField descripcion
        DecimalField monto
    }
    seguimiento_evidencia {
        BigAutoField id PK
        ForeignKey orden_id FK
        CharField momento
        FileField archivo
        CharField descripcion
        DateTimeField subido
    }
    seguimiento_satisfaccion {
        BigAutoField id PK
        OneToOneField ticket_id FK
        ForeignKey usuario_id FK
        PositiveSmallIntegerField calificacion
        TextField comentario
        DateTimeField fecha
    }
    notificaciones_notificacion {
        BigAutoField id PK
        ForeignKey usuario_id FK
        CharField titulo
        CharField mensaje
        CharField url
        BooleanField leida
        DateTimeField creada
    }
    auditoria_auditlog {
        BigAutoField id PK
        ForeignKey usuario_id FK
        CharField usuario_nombre
        DateTimeField fecha
        CharField accion
        CharField modelo
        CharField objeto_id
        CharField objeto_repr
        TextField detalle
        GenericIPAddressField ip
    }
    usuarios_perfil {
        BigAutoField id PK
        OneToOneField usuario_id FK
        CharField telefono
        CharField cargo
    }
    contactos_ambiente }o--o| auth_user : "responsable"
    contactos_equipo }o--|| contactos_ambiente : "ambiente"
    contactos_tecnico ||--o| auth_user : "usuario"
    gestion_planmantenimiento }o--o| contactos_equipo : "equipo"
    gestion_planmantenimiento }o--o| contactos_ambiente : "ambiente"
    gestion_planmantenimiento }o--o| contactos_tecnico : "tecnico"
    gestion_ticket }o--|| auth_user : "solicitante"
    gestion_ticket }o--o| contactos_equipo : "equipo"
    gestion_ticket }o--o| contactos_ambiente : "ambiente"
    gestion_ticket }o--o| auth_user : "evaluado_por"
    gestion_ordentrabajo }o--o| gestion_ticket : "ticket"
    gestion_ordentrabajo }o--o| gestion_planmantenimiento : "plan"
    gestion_ordentrabajo }o--o| contactos_equipo : "equipo"
    gestion_ordentrabajo }o--o| contactos_ambiente : "ambiente"
    gestion_ordentrabajo }o--o| contactos_tecnico : "tecnico"
    gestion_ordentrabajo }o--o| auth_user : "validado_por"
    seguimiento_intervencion }o--|| gestion_ordentrabajo : "orden"
    seguimiento_intervencion }o--o| auth_user : "registrado_por"
    seguimiento_repuesto }o--|| gestion_ordentrabajo : "orden"
    seguimiento_costo }o--|| gestion_ordentrabajo : "orden"
    seguimiento_evidencia }o--|| gestion_ordentrabajo : "orden"
    seguimiento_satisfaccion ||--o| gestion_ticket : "ticket"
    seguimiento_satisfaccion }o--|| auth_user : "usuario"
    notificaciones_notificacion }o--|| auth_user : "usuario"
    auditoria_auditlog }o--o| auth_user : "usuario"
    usuarios_perfil ||--o| auth_user : "usuario"
```