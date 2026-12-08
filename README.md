# KAIROS

Software a medida para la gestión interna de la gestoría KAIROS: clientes, expedientes, documentos, tareas y acceso por roles.

El proyecto combina un backend Django con API REST, un panel web de trabajo y una landing pública. El frontend Flet incluido en `frontend/` es un demo independiente y todavía no está integrado con el backend.

## Estado actual

- Backend Django con aplicaciones para clientes, procesos, documentos, tareas, panel y landing.
- API REST versionada bajo `/api/v1/` con autenticación JWT.
- Panel web con vistas diferenciadas para gestor, operador y cliente.
- Landing pública con formulario de contacto y login por sesión.
- Generación de PDF opcional mediante WeasyPrint. La dependencia no está incluida en `requirements.txt`, por lo que los endpoints de PDF responden `503` hasta instalarla.
- Frontend Flet de ejemplo, sin autenticación ni llamadas al backend.

## Stack

| Componente | Versión / uso |
|---|---|
| Python | 3.13 (CI) / 3.14 (entorno local) |
| Django | 5.2 LTS |
| Django REST Framework | 3.18 |
| Autenticación API | JWT con `djangorestframework-simplejwt` |
| Base de datos de desarrollo | SQLite (`backend/db.sqlite3`) |
| UI web | Bootstrap 5.3 e iconos Bootstrap Icons |
| PDF | WeasyPrint (opcional, no instalado por defecto) |
| Frontend demo | Flet 0.86+ |

Las dependencias Python están centralizadas en `backend/requirements.txt`; el `requirements.txt` de la raíz solo lo referencia.

## Puesta en marcha

### 1. Crear y activar el entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Preparar la base de datos

```bash
cd backend
python manage.py migrate
python manage.py createsuperuser
```

### 4. Crear roles y asignar el perfil del administrador

El sistema usa `Role` y `UserProfile`. Un superusuario sin perfil no puede entrar al panel. Después de crear el superusuario, ejecutá desde `backend/`:

```bash
python manage.py shell -c "
from django.contrib.auth.models import User
from apps.core.models import Role, UserProfile
for name in ('client', 'manager', 'operator', 'admin'):
    Role.objects.get_or_create(name=name)
user = User.objects.filter(is_superuser=True).order_by('id').first()
UserProfile.objects.get_or_create(user=user, defaults={'role': Role.objects.get(name='admin')})
"
```

### 5. Ejecutar el servidor

```bash
python manage.py runserver
```

La aplicación queda disponible en `http://127.0.0.1:8000/`. Para usar otro puerto:

```bash
python manage.py runserver 8001
```

## Accesos

| Destino | URL |
|---|---|
| Landing pública | `/` |
| Login web | `/login/` |
| Panel de trabajo | `/panel/` |
| Django Admin | `/admin/` |
| API REST | `/api/v1/` |

El login web redirige según el rol del `UserProfile`:

- `admin` y `manager` → `/panel/`
- `operator` → `/panel/operador/`
- `client` → `/panel/mis-procesos/`

## Roles

| Rol | Uso |
|---|---|
| `client` | Consulta sus procesos y documentos, y accede a su perfil. |
| `manager` | Gestiona clientes, expedientes, pasos, documentos y plantillas. |
| `operator` | Trabaja sobre tareas asignadas y sube documentos. |
| `admin` | Acceso completo al panel y al Django Admin. |

## API REST

La API usa autenticación JWT. Los endpoints de token son:

- `POST /api/v1/auth/token/`
- `POST /api/v1/auth/token/refresh/`

Enviar el token en cada request:

```http
Authorization: Bearer <access_token>
```

Los routers de la API están montados con un prefijo por aplicación. Las rutas principales son:

| Recurso | Ruta base |
|---|---|
| Usuarios y roles | `/api/v1/auth/` |
| Clientes | `/api/v1/clients/clients/` |
| Procesos | `/api/v1/processes/processes/` |
| Tipos de proceso | `/api/v1/processes/process-types/` |
| Documentos | `/api/v1/documents/documents/` |
| Tareas | `/api/v1/tasks/tasks/` |
| Generación de documentos | `/api/v1/docgen/` |

Acciones adicionales relevantes:

- `GET /api/v1/auth/user/profile/`
- `POST /api/v1/auth/user/change_password/`
- `GET /api/v1/clients/clients/my_clients/`
- `GET /api/v1/clients/clients/{id}/processes/`
- `GET /api/v1/clients/clients/{id}/documents/`
- `GET /api/v1/clients/clients/{id}/pdf/`
- `GET /api/v1/processes/processes/by_status/`
- `GET /api/v1/processes/processes/{id}/documents/`
- `GET /api/v1/processes/processes/{id}/pdf/`
- `POST /api/v1/processes/processes/{id}/add_step/`
- `GET /api/v1/documents/documents/my_documents/`

La API navegable de DRF está disponible en `/api/v1/auth/api-auth/`.

## Pruebas

Desde la raíz del repositorio:

```bash
cd backend
../venv/bin/python -m pytest
```

La suite cubre modelos, API, panel, landing y reglas de dependencias. El test `backend/apps/core/tests/test_dependency_hygiene.py` verifica que la documentación y las plantillas no vuelvan a fijar versiones vulnerables.

## Documentación

- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) — aplicaciones, modelos, rutas, autenticación, archivos y limitaciones actuales.
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — ideas y trabajo futuro, separados de lo ya implementado.
- [`frontend/README.md`](frontend/README.md) — alcance y ejecución del demo Flet.

## Contacto

- Email: `info@kairos.local`

Proyecto privado de la gestoría KAIROS.
