# Arquitectura de KAIROS

Este documento describe la implementación actual del software de la gestoría KAIROS. Su objetivo es servir como mapa técnico del repositorio, no como especificación de funcionalidades futuras. Las ideas no implementadas están en [`ROADMAP.md`](ROADMAP.md).

## Visión general

KAIROS es una aplicación Django con tres superficies principales:

1. **Landing pública** — página de presentación, formulario de contacto y login por sesión.
2. **Panel de trabajo** — vistas HTML para gestor, operador y cliente, protegidas por rol.
3. **API REST** — endpoints versionados bajo `/api/v1/` para clientes, procesos, documentos, tareas y generación de documentos.

El frontend Flet de `frontend/` es un demo separado. No forma parte del flujo principal y no consume la API.

## Estructura del repositorio

```text
Kairos/
├── backend/
│   ├── kairos/                 # Configuración Django (settings, urls, wsgi, asgi)
│   ├── apps/
│   │   ├── core/               # Usuarios, roles, perfiles y auditoría
│   │   ├── clients/            # Clientes de la gestoría
│   │   ├── processes/          # Expedientes, tipos, pasos y plantillas
│   │   ├── documents/          # Documentos subidos
│   │   ├── tasks/              # Tareas internas
│   │   ├── panel/              # Vistas HTML por rol
│   │   └── landing/            # Landing, contacto, login y logout
│   ├── docgen/                 # Generación de PDFs con WeasyPrint
│   ├── templates/              # Templates globales y del panel
│   ├── static/                 # CSS y recursos estáticos
│   ├── media/                  # Archivos subidos en desarrollo
│   └── manage.py
├── frontend/                   # Demo Flet independiente
├── docs/                       # Documentación del proyecto
├── requirements.txt            # Referencia a backend/requirements.txt
└── README.md
```

Las dependencias Python se declaran una sola vez en `backend/requirements.txt`.

## Aplicaciones Django

### `apps.core`

Núcleo de identidad y permisos.

- `Role`: roles `client`, `manager`, `operator` y `admin`.
- `UserProfile`: extiende `django.contrib.auth.models.User` con rol, empresa, teléfono y estado.
- `Audit`: registro de acciones de usuario.

La autenticación web usa sesión de Django. La API usa JWT.

### `apps.clients`

- `Client`: persona o entidad atendida por la gestoría.
- Tipos de documento: `dni`, `nie`, `pasaporte`, `cuit`, `cuil`, `otro`.
- Estados: `active`, `inactive`.
- Relaciones con `assigned_to` (gestor responsable) y `created_by`.

### `apps.processes`

- `ProcessType`: categorías `extranjeria`, `marcas`, `constituciones`, `contabilidad`, `legal`, `otro`.
- `Process`: expediente con `file_number` autogenerado (`EXP-00001`), estado, prioridad, fechas, gestor y operador.
- `ProcessStep`: pasos de un expediente, con estados `pending`, `in_progress`, `completed`, `skipped`.
- `ProcessTemplate` y `ProcessTemplateStep`: plantillas reutilizables de pasos. `ProcessTemplate.apply_to(process)` copia sus pasos al expediente.

Estados de `Process`:

`draft → pending → in_progress → review → waiting_client → submitted → approved → rejected → completed → closed`

Prioridades: `low`, `medium`, `high`, `urgent`.

### `apps.documents`

- `Document`: archivo subido, vinculado opcionalmente a un cliente y a un proceso.
- Extensiones permitidas: `pdf`, `doc`, `docx`, `xls`, `xlsx`, `jpg`, `jpeg`, `png`.
- Ruta de almacenamiento: `documents/<cliente>/<tipo_proceso>/<file_number>/<archivo>`.
- Tipos: `original`, `processed`, `evidence`, `report`, `form`, `certificate`, `contract`.

### `apps.tasks`

- `Task`: tarea interna con estado, prioridad, creador, asignado y fechas.
- Estados: `pending`, `assigned`, `in_progress`, `review`, `completed`, `rejected`.
- Prioridades: `low`, `medium`, `high`, `urgent`.

### `apps.panel`

No define modelos. Contiene las vistas HTML de trabajo:

- **Gestor/admin** (`GestorRequiredMixin`): resumen, clientes, procesos, pasos, documentos, plantillas y generación de documentos.
- **Operador**: listado y detalle de tareas asignadas, actualización de estado y subida de documentos.
- **Cliente**: sus procesos, detalle de proceso y perfil. La relación se resuelve por el email del usuario contra `Client.email`.

### `apps.landing`

- `ContactMessage`: mensajes del formulario de contacto, con estado `pending`, `read`, `replied`, `archived`.
- Vistas: landing, contacto, login, logout y dashboard por rol.

### `docgen`

Aplicación sin modelos de base de datos. Genera PDFs desde templates HTML:

- `docgen/templates/docgen/pdf/base.html`
- `docgen/templates/docgen/pdf/process_summary.html`
- `docgen/templates/docgen/pdf/client_report.html`

La generación usa WeasyPrint. La dependencia **no** está en `backend/requirements.txt`; si no está instalada, los endpoints de PDF responden `503` con un mensaje de error.

## Rutas principales

### Web

| Ruta | Descripción |
|---|---|
| `/` | Landing pública |
| `/contacto/` | Envío del formulario de contacto |
| `/login/` | Login por sesión |
| `/logout/` | Cierre de sesión |
| `/dashboard/` | Dashboard genérico por rol |
| `/panel/` | Panel del gestor/admin |
| `/panel/clientes/` | Clientes |
| `/panel/procesos/` | Expedientes |
| `/panel/documentos/` | Documentos |
| `/panel/plantillas/` | Plantillas de procesos |
| `/panel/operador/` | Panel del operador |
| `/panel/mis-procesos/` | Procesos del cliente |
| `/panel/mi-perfil/` | Perfil del cliente |
| `/admin/` | Django Admin |

### API

La API se monta con un prefijo por aplicación y cada router agrega su propia colección. Las rutas completas quedan así:

| Recurso | Ruta |
|---|---|
| Token JWT | `POST /api/v1/auth/token/` |
| Refresco de token | `POST /api/v1/auth/token/refresh/` |
| Perfil | `GET /api/v1/auth/user/profile/` |
| Actualizar perfil | `PUT/PATCH /api/v1/auth/user/update_profile/` |
| Cambiar contraseña | `POST /api/v1/auth/user/change_password/` |
| Roles | `GET /api/v1/auth/roles/` |
| Rol propio | `GET /api/v1/auth/roles/my_role/` |
| Estado de autenticación | `GET /api/v1/auth/auth/status/` |
| Registro | `POST /api/v1/auth/auth/register/` |
| Clientes | `/api/v1/clients/clients/` |
| Clientes asignados | `GET /api/v1/clients/clients/my_clients/` |
| Procesos de un cliente | `GET /api/v1/clients/clients/{id}/processes/` |
| Documentos de un cliente | `GET /api/v1/clients/clients/{id}/documents/` |
| PDF de un cliente | `GET /api/v1/clients/clients/{id}/pdf/` |
| Procesos | `/api/v1/processes/processes/` |
| Tipos de proceso | `/api/v1/processes/process-types/` |
| Procesos por estado | `GET /api/v1/processes/processes/by_status/` |
| Documentos de un proceso | `GET /api/v1/processes/processes/{id}/documents/` |
| PDF de un proceso | `GET /api/v1/processes/processes/{id}/pdf/` |
| Agregar paso | `POST /api/v1/processes/processes/{id}/add_step/` |
| Documentos | `/api/v1/documents/documents/` |
| Documentos propios | `GET /api/v1/documents/documents/my_documents/` |
| Tareas | `/api/v1/tasks/tasks/` |
| Templates de documento | `GET /api/v1/docgen/templates/` |
| Generar documento | `POST /api/v1/docgen/generate/` |

La API navegable de DRF está en `/api/v1/auth/api-auth/`.

## Autenticación y permisos

### Web

1. El usuario envía usuario y contraseña a `/login/`.
2. Django autentica con sesión.
3. El sistema lee `request.user.profile.role.name`.
4. Redirige según el rol:
   - `admin` o `manager` → `/panel/`
   - `operator` → `/panel/operador/`
   - `client` → `/panel/mis-procesos/`

Los mixins y comprobaciones de rol están en `apps/panel/views/common.py` y en cada vista.

### API

- Todos los endpoints de negocio requieren `IsAuthenticated`.
- El cliente obtiene un access token en `/api/v1/auth/token/` y lo envía como `Authorization: Bearer <token>`.
- Los permisos actuales son filtros por rol y por relación:
  - Clientes: `admin` y `manager` ven todos; el resto ve clientes asignados o creados por él.
  - Procesos: `admin` y `manager` ven todos; el resto ve procesos donde es gestor, operador o cliente asignado.
  - Documentos: cada usuario ve los documentos de los que es `owner`.
  - Tareas: cada usuario ve tareas asignadas o creadas por él.
- No hay permisos a nivel de objeto (por ejemplo, `django-guardian`).

## Archivos y almacenamiento

- Desarrollo: SQLite en `backend/db.sqlite3`.
- Archivos subidos: `backend/media/`, servidos por Django solo cuando `DEBUG=True`.
- Archivos estáticos: `backend/static/` y `backend/staticfiles/` tras `collectstatic`.
- No hay integración con S3, MinIO ni otro almacenamiento externo.

## Pruebas

Desde `backend/`:

```bash
../venv/bin/python -m pytest
```

Las pruebas cubren modelos, API, panel, landing y reglas de dependencias. El test de higiene de dependencias revisa que la documentación y las plantillas no fijen versiones vulnerables.

## Limitaciones actuales

- WeasyPrint no está instalado por defecto; la generación de PDF no funciona hasta agregarlo.
- El frontend Flet es un demo con un contador; no tiene login, navegación real ni integración con la API.
- No hay notificaciones por email, tareas asincrónicas, WebSockets ni monitoreo externo.
- No hay permisos a nivel de objeto.
- La relación cliente-usuario en el panel se resuelve por email; en la API se resuelve por asignación. Son criterios distintos y conviene unificarlos si se amplía el portal del cliente.
- Las rutas de la API conservan el prefijo de cada aplicación y la colección del router, por lo que algunas quedan duplicadas (`/clients/clients/`, `/processes/processes/`). Es el comportamiento actual, no una ruta amigable.
