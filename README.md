# Sistema de Gestión de Parqueadero

Aplicación de escritorio y API para la gestión de un parqueadero, escrita en
Python 3.12. Registra entradas y salidas de motos y carros, calcula tarifas con
redondeo superior y genera reportes e ingresos diarios.

## Características

- Registro de entrada y salida de vehículos (`moto` / `carro`).
- Cálculo de tiempo de estadía con **soporte de cruce de medianoche**.
- Tarifas por tipo y por hora con **redondeo hacia arriba** (90 min -> 2 h).
- Historial consultable por fecha y placa.
- Reportes e ingresos del día.
- Interfaz gráfica en Tkinter y API REST en FastAPI sobre la misma lógica de negocio.
- Persistencia en SQLite (stdlib, sin dependencias externas de base de datos).

## Arquitectura

Una sola pila unificada:

| Capa | Archivo | Responsabilidad |
|------|---------|-----------------|
| Config | `config.py` | Constantes, tarifas, formatos, mensajes y UI |
| Datos | `database.py` | `DatabaseManager` (sqlite3): tablas `vehiculos_activos`, `historial`, `tarifas` |
| Dominio | `models/vehiculo.py` | `Vehiculo` y `TipoVehiculo`: validación y cálculos |
| Servicio | `services/parqueadero_service.py` | Orquesta BD + modelo; devuelve `{"success": bool, ...}` |
| API | `main.py` | FastAPI (entradas, salidas, tarifas, historial, ingresos) |
| GUI | `ui/` | Tkinter: dashboard, entradas, salidas, historial, reportes, configuración, tarifas |
| Entrada GUI | `main_gui.py` | Arranca la interfaz gráfica |

## Requisitos

- Python 3.12+
- Dependencias en `requirements.txt` (FastAPI, Uvicorn, Pydantic, pytest, ruff)

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

### Interfaz gráfica

```bash
python main_gui.py
```

### API (FastAPI)

```bash
uvicorn main:app --reload
```

Documentación interactiva en http://127.0.0.1:8000/docs

Endpoints principales:

- `POST /vehiculos/` — registrar entrada
- `GET  /vehiculos/activos` — listar vehículos activos
- `POST /salidas/` — registrar salida (calcula el valor a pagar)
- `GET  /tarifas/` · `PUT /tarifas/{tipo}` — consultar / actualizar tarifas
- `GET  /historial/` — historial (filtros `fecha`, `placa`)
- `GET  /ingresos/` — ingresos y ocupación del día

## Reglas de negocio

- `placa` se normaliza a mayúsculas; longitud mínima de 5 caracteres.
- `tipo` solo admite `moto` o `carro`.
- Tarifa por hora con redondeo superior; se almacena en la tabla `tarifas`.
- El tiempo de estadía combina fecha y hora y soporta cruces de medianoche.

## Pruebas y calidad

```bash
pytest           # pruebas (BD en archivo temporal por test)
ruff check .     # lint
```

## Variables de entorno

- `PARQUEADERO_DB_PATH` — ruta de la base de datos SQLite (útil para tests y despliegues).

## Estructura del proyecto

```
config.py              constantes centrales
database.py            acceso a datos (sqlite3)
models/vehiculo.py     lógica de dominio
services/              lógica de negocio
main.py                API FastAPI
main_gui.py            entrada de la GUI
ui/                    frames Tkinter
tests/                 pruebas (config, vehículo, BD, servicio, API)
```
