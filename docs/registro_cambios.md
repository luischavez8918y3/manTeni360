# Registro de cambios local · ManteniTec 360

## Ajustes aplicados

- Se mantuvo Python, Django, MySQL, Django ORM, templates y arquitectura MVT.
- Se corrigió la ruta pública de archivos estáticos para que CSS, JavaScript y recursos se resuelvan también en páginas internas.
- Se ajustó la inicialización de GSAP para animar encabezados, indicadores y paneles con movimientos breves. El contenido no depende de GSAP para mostrarse y se omiten animaciones cuando el navegador solicita movimiento reducido.
- Se reforzó el control de permisos en la consulta de tickets, órdenes, PDF de órdenes e historial de equipos.
- Se evitó que la pantalla de perfil falle cuando un usuario antiguo todavía no tiene un registro relacionado de perfil.
- Se aseguró que los grupos y permisos se creen después de que Django haya registrado los permisos de las aplicaciones.
- Se validan fechas, rangos y estados antes de generar reportes. El reporte de costos también permite filtrar por estado de orden.
- Se evita una división entre cero en el indicador porcentual del dashboard.
- Se limpian los archivos temporales usados al restaurar respaldos.
- Se añadieron pruebas para filtros de reportes y accesos a detalles sin permisos.

## Comprobaciones realizadas en esta sesión

- `python -m compileall -q .`: correcto.
- `node --check static/js/app.js`: correcto.
- `unzip -t` del paquete final: correcto.

No se ejecutaron `manage.py check`, migraciones ni pruebas Django porque el entorno de trabajo no tiene Django ni mysqlclient instalados y no pudo acceder al índice de paquetes para instalarlos. Ejecuta esas verificaciones después de instalar `requirements.txt` en tu entorno local.

## Pendientes externos al código

- Conectar y verificar la instancia MySQL que usarás.
- Ejecutar las pruebas Django y guardar sus evidencias.
- Configurar SMTP institucional para recuperar contraseñas por correo.
- Programar el comando de alertas y el respaldo en el Programador de tareas de Windows o cron.
- Realizar pruebas de rendimiento, compatibilidad de navegadores y accesibilidad.
- Validar la política institucional de privacidad y conservación de datos.
- Preparar el prototipo en Figma y validar el despliegue en VPS Linux con HTTPS.

## GitHub

El ZIP recibido no incluye la carpeta `.git`. Los cambios entregados son locales y no contienen commits ni publicaciones remotas. Copia o integra estos archivos en tu clon local y revisa el diff antes de hacer tu propio commit y push.
