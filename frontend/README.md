# Frontend Flet (demo)

Este directorio contiene un demo de Flet con un contador. **No es el panel de trabajo de KAIROS y no está integrado con el backend**: no tiene login, navegación de procesos ni llamadas a la API.

## Requisitos

- Python 3.10 o superior.
- Flet 0.86.5 o superior.

## Instalación

```bash
cd frontend
pip install "flet>=0.86.5"
```

También se puede usar `uv`:

```bash
cd frontend
uv sync
```

## Ejecución

### Web

```bash
cd frontend
./run_web.sh
```

Por defecto se abre en `http://localhost:8550`. Para cambiar el puerto:

```bash
./run_web.sh --port 3000
```

También se puede ejecutar directamente:

```bash
cd frontend
python -m flet run --web --port 8550
```

### Escritorio

```bash
cd frontend
./run_web.sh --desktop
```

o:

```bash
cd frontend
python -m flet run
```

## Estructura

```text
frontend/
├── pyproject.toml       # Dependencias y configuración de Flet
├── run_web.sh           # Script de ejecución web/escritorio
├── run_web.py           # Alternativa en Python
├── src/main.py          # Demo: contador
└── tests/test_main.py   # Prueba del contador
```

## Pruebas

```bash
cd frontend
flet test
```

o, si se usa `uv`:

```bash
cd frontend
uv run pytest
```

La prueba actual abre el demo, pulsa el botón de incremento y verifica que el contador pase de `0` a `1`.

## Limitaciones

- No consume la API de KAIROS.
- No tiene autenticación ni manejo de sesión.
- No muestra clientes, expedientes, documentos ni tareas.
- La UI y los textos son de ejemplo.
- `run_web.sh` imprime referencias heredadas a `http://localhost:8000/docs`; esa ruta no existe. La API real está bajo `/api/v1/`.

El backend y el panel web son la interfaz funcional del proyecto. Ver el [`README.md`](../README.md) principal y [`docs/ARQUITECTURA.md`](../docs/ARQUITECTURA.md).
