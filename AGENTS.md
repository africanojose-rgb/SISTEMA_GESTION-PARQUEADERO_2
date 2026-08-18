# AGENTS.md

Sistema de gestión de parqueadero (parking lot) — Python 3.12, interfaz en español.
Arquitectura **unificada** en una sola pila: SQLite (stdlib) + servicio de
negocio + API FastAPI + GUI Tkinter.

## Arquitectura (una sola pila)

- `config.py` — constantes centrales (ruta BD, tarifas, formatos, mensajes, UI).
  La ruta de la BD es overridable con la env var `PARQUEADERO_DB_PATH`.
- `database.py` — `DatabaseManager` (sqlite3). Acceso a datos; tablas
  `vehiculos_activos`, `historial`, `tarifas`. Acepta `db_path`/`timeout`
  inyectados (clave para los tests).
- `models/vehiculo.py` — `Vehiculo` (lógica de dominio: validación moto/carro,
  cálculo de tiempo/valor con cruce de medianoche) y `TipoVehiculo`.
- `services/parqueadero_service.py` — orquesta BD + modelo. Devuelve diccionarios
  `{"success": bool, ...}` (lo consume la GUI).
- `main.py` — API FastAPI (vehículos, salidas, tarifas, historial, ingresos) con
  esquemas Pydantic y `Depends` para inyectar el servicio.
- `ui/` — GUI Tkinter (dashboard, entradas, salidas, historial, reportes,
  configuración, tarifas). Cada frame usa `services.ParqueaderoService`.

> Nota histórica: el repo tuvo un stack SQLAlchemy duplicado (`database/`,
> `repositorios/`, `modelos/`, `servicios/`, `interfaz/`). Fue **eliminado**;
> `import database` ahora resuelve a `database.py` sin ambigüedad.

## Comandos

```bash
# Instalar dependencias (requirements.txt estaba vacío; ahora declaradas)
.venv/bin/python -m pip install -r requirements.txt

# API
uvicorn main:app --reload

# Tests (pytest, BD en archivo temporal por test)
.venv/bin/python -m pytest

# Lint (ruff, config en pyproject.toml)
.venv/bin/python -m ruff check .
```

## Reglas de dominio y convenciones

- Nombres en **español**: `servicios`→`services`, `Vehiculo`, `Parqueadero`,
  `registrar_entrada`, `calcular_tiempo_estadia`, etc.
- `placa` siempre en mayúsculas; `tipo` solo `'moto'` o `'carro'`
  (validado en `models/vehiculo.py` y en los esquemas Pydantic de `main.py`).
- Tarifas: por tipo, por hora, con **redondeo hacia arriba** (90 min → 2 h).
  Se guardan en la tabla `tarifas`.
- El tiempo de estadía combina fecha+hora y soporta cruce de medianoche
  (`models/vehiculo.py::calcular_tiempo_estadia`).

## Tests

- `tests/test_config.py` — constantes de `config`.
- `tests/test_vehiculo.py` — normalización de placa, validación de tipo,
  redondeo de valor y **cruce de medianoche** (regresión).
- `tests/test_database.py` — `DatabaseManager` (entrada/salida, duplicado,
  tarifas, ingresos).
- `tests/test_service.py` — `ParqueaderoService` (flujos éxito/fallo).
- `tests/test_api.py` — `FastAPI TestClient` (endpoints, 422/404, validación).
- `tests/conftest.py` redirige la BD a un `.db` temporal por test.

## Tooling

- `pyproject.toml`: reglas de ruff (E, F, W, I, UP, B) y config de pytest.
  `main.py` ignora `B008` (Depends en defaults) y `ui/` ignora W291/W293
  (espacios en textos de presentación).
- `diagnostico.py` queda fuera del lint (utilidad de soporte).
- Sin README ni framework de migraciones; la BD se crea sola al instanciar
  `DatabaseManager`.
