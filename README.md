# ManteniTec 360

Sistema web institucional de mantenimiento preventivo y correctivo para el IES Público Chancay.

**Tecnologías:** Python, Django, MySQL, Django ORM, HTML5, CSS3, Bootstrap 5, JavaScript, GSAP, Chart.js, Django REST Framework, Simple JWT, ReportLab, Openpyxl y QRCode.

## Requisitos previos

- Python 3.10 o superior compatible con la versión de Django instalada.
- MySQL 8 o una versión compatible de MySQL/MariaDB.
- Git y un entorno de desarrollo como Visual Studio Code.
- MySQL Workbench para administrar la base de datos.

## Instalación local en Windows

Abre PowerShell en la carpeta del proyecto:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` y configura el nombre, usuario, contraseña, host y puerto de MySQL. Genera una clave nueva para `DJANGO_SECRET_KEY`; no reutilices la clave de ejemplo.

Crea la base de datos desde MySQL Workbench:

```sql
CREATE DATABASE manteni360 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Después ejecuta:

```powershell
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abre `http://127.0.0.1:8000/`.

## Entorno de pruebas SQLite

Para pruebas locales sin conectar MySQL, cambia temporalmente estas variables en `.env`:

```env
DJANGO_DEBUG=True
DB_ENGINE=sqlite
```

Luego ejecuta:

```powershell
python manage.py migrate
python manage.py test apps
```

No uses la base de datos de producción para ejecutar pruebas automatizadas.

## Funciones incluidas

- Inicio/cierre de sesión, recuperación y cambio de contraseña.
- Gestión de usuarios, grupos, roles y permisos.
- Dashboard con indicadores y gráficos Chart.js.
- Gestión de equipos, ambientes y técnicos.
- Planes preventivos, frecuencias, calendario y alertas.
- Tickets, evaluación, asignación, órdenes de trabajo y reapertura.
- Diagnóstico, intervenciones, repuestos, costos y evidencias antes/después.
- Validación y cierre de órdenes, historial, recurrencia y satisfacción.
- Reportes PDF y Excel.
- API REST protegida con JWT y permisos de Django.
- Auditoría y comandos de respaldo/restauración.
- Interfaz responsive con animaciones GSAP discretas y soporte para movimiento reducido.

## Roles

Los grupos se crean automáticamente después de ejecutar las migraciones:

- Administrador
- Responsable de mantenimiento
- Técnico
- Solicitante
- Responsable de laboratorio
- Dirección

Los permisos se definen en `apps/usuarios/roles.py`.

## Arquitectura

```text
config/                 Configuración del proyecto Django
apps/usuarios/          Autenticación, perfil, usuarios y roles
apps/contactos/         Equipos, ambientes, técnicos y QR
apps/gestion/           Planes, tickets, órdenes y flujo de atención
apps/seguimiento/       Intervenciones, repuestos, costos, evidencias e historial
apps/notificaciones/    Avisos internos y alertas
apps/reportes/          Exportaciones PDF y Excel
apps/auditoria/         Registro de operaciones
apps/dashboard/         Indicadores y gráficos
apps/api/               API REST y autenticación JWT
apps/core/              CRUD, middleware y utilidades
templates/              Plantillas Django
static/                 CSS, JavaScript, imágenes y recursos
media/                  Evidencias cargadas, no expuestas públicamente
docs/                   Análisis, matriz, ER, diccionario y pruebas
```

## API REST

Obtén un token en `POST /api/token/` y envía el acceso como `Authorization: Bearer <token>`.

Endpoints principales:

- `/api/ambientes/`
- `/api/equipos/`
- `/api/tecnicos/`
- `/api/planes/`
- `/api/tickets/`
- `/api/ordenes/`
- `/api/notificaciones/`
- `/api/resumen/`

La API aplica autenticación, permisos de Django y alcance de datos según el usuario.

## Comandos de operación

```powershell
python manage.py generar_alertas
python manage.py respaldo
python manage.py restaurar ruta\al\respaldo.json.gz
python manage.py generar_diccionario
```

Programa `generar_alertas` en el Programador de tareas de Windows o cron en Linux para ejecutar las alertas de forma periódica.

## Correo de recuperación de contraseña

El entorno local usa el backend de consola de Django. Para enviar mensajes reales configura SMTP institucional en `.env`: `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` y `DEFAULT_FROM_EMAIL`. No guardes credenciales reales en GitHub.

## GSAP y librerías del navegador

GSAP 3.12.5, Bootstrap 5.3.3, Bootstrap Icons y Chart.js 4.4.3 se cargan desde CDN en las plantillas. Se requiere acceso a esos recursos durante la navegación. Las animaciones respetan `prefers-reduced-motion` y no ocultan el contenido cuando GSAP no está disponible.

## Despliegue Linux

El directorio `deploy/` contiene una configuración base para Gunicorn, Nginx y HTTPS. Antes de usarla:

1. Define `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` y las credenciales MySQL en el `.env` de producción.
2. Instala las dependencias en un entorno virtual del servidor.
3. Ejecuta las migraciones y `python manage.py collectstatic --noinput`.
4. Configura el servicio Gunicorn y Nginx con las rutas y dominio del servidor.
5. Instala y renueva el certificado HTTPS.
6. Programa alertas y respaldos, y prueba una restauración.

El despliegue no se ha ejecutado desde este ZIP; debe validarse en el VPS de la institución.

## Documentación y cumplimiento

- `docs/analisis_requerimientos.md`: problemática, objetivos, actores y reglas.
- `docs/matriz_cumplimiento.md`: trazabilidad de los requisitos generales, específicos y no funcionales.
- `docs/diagrama_er.md`: diagrama entidad-relación.
- `docs/diccionario_datos.md`: diccionario de datos.
- `docs/plan_pruebas.md`: pruebas automatizadas y manuales.
- `docs/manual_tecnico.md`: arquitectura y reglas de operación.

El prototipo Figma, las evidencias de pruebas, la validación legal institucional de privacidad y la sustentación siguen siendo entregables externos al código.

## Seguridad de los archivos

El archivo `.env` no forma parte del paquete. Crea una copia local de `.env.example` y nunca publiques credenciales. Los archivos cargados se guardan en `media/` y se descargan mediante una vista autenticada; no configures Nginx para exponer `/media/` públicamente.
