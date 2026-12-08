# Roadmap de KAIROS

Este documento reúne ideas y trabajo pendiente. **Nada de lo listado aquí está implementado salvo que se indique expresamente.** El estado real del código está en [`ARQUITECTURA.md`](ARQUITECTURA.md).

## Prioridades técnicas

### 1. Generación de PDF confiable

Estado actual: existen templates y endpoints, pero WeasyPrint no está incluido en `backend/requirements.txt`. Sin la dependencia, los endpoints responden `503`.

Trabajo pendiente:

- Decidir si WeasyPrint se incorpora como dependencia obligatoria o si se usa otra alternativa.
- Cubrir la generación de PDF con pruebas automatizadas.
- Definir qué documentos se generan desde el panel y cuáles desde la API.
- Evitar archivos temporales huérfanos en `media/pdfs/`.

### 2. Unificar el acceso del cliente

El panel identifica al cliente por `Client.email`, mientras que la API filtra por `assigned_to`. Esa diferencia puede producir resultados distintos según la superficie.

Trabajo pendiente:

- Definir una relación explícita entre el usuario y su cliente.
- Aplicar el mismo criterio en panel, API y permisos.
- Agregar pruebas de aislamiento entre clientes.

### 3. Permisos a nivel de objeto

Estado actual: los permisos son filtros por rol y relación. No se usa `django-guardian` ni un equivalente.

Trabajo pendiente:

- Evaluar permisos por objeto para documentos y expedientes.
- Definir quién puede ver, descargar y modificar cada archivo.
- Probar accesos permitidos y denegados por rol y por relación.

### 4. Notificaciones y trabajo asincrónico

Estado actual: no hay envío de emails, colas de tareas ni WebSockets.

Ideas:

- Notificar asignación y cambio de estado de tareas.
- Enviar avisos al cliente cuando un expediente avanza.
- Mover generación de PDFs y envíos de email a una cola (por ejemplo, Celery + Redis).
- Evaluar notificaciones en tiempo real solo si el flujo lo justifica.

### 5. Almacenamiento externo

Estado actual: los archivos se guardan en `backend/media/`.

Ideas:

- Integrar S3 o MinIO para producción.
- Definir política de respaldo, retención y acceso a archivos.
- Mantener la ruta por cliente, tipo de proceso y expediente para facilitar la exportación.

### 6. Frontend Flet

Estado actual: el demo de `frontend/` muestra un contador. No tiene autenticación ni llamadas al backend.

Trabajo pendiente:

- Decidir si el frontend Flet se integra o se reemplaza por el panel web.
- Si se integra: login JWT, manejo de tokens, listado de procesos y documentos.
- Agregar pruebas de integración reales.

### 7. Operación y calidad

Ideas:

- Monitoreo de errores (por ejemplo, Sentry).
- Métricas básicas de uso y tiempos de respuesta.
- Pruebas end-to-end del flujo gestor → operador → cliente.
- Revisar el script `setup_complete.sh`: no es el flujo recomendado de instalación y no debería usarse como configuración de producción.
- Documentar un procedimiento de despliegue con Gunicorn/Nginx y variables de entorno seguras.

## Fuera de alcance por ahora

- Registro público de clientes sin revisión.
- Facturación.
- Firma digital.
- Aplicaciones móviles nativas.
