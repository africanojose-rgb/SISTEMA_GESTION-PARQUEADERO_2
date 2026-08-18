"""
Punto de entrada de la API (FastAPI) del sistema de parqueadero.

Unifica los endpoints sobre el servicio de negocio ``ParqueaderoService``
(stack sqlite3 + stdlib). La inyección de dependencias se hace con
``Depends`` para facilitar el testeo y la sustitución del servicio.
"""


from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from config import ERROR_MESSAGES
from models.vehiculo import TipoVehiculo
from services.parqueadero_service import ParqueaderoService

app = FastAPI(title="Sistema de Parqueadero", version="1.0.0")


# --------------------------------------------------------------------------- #
# Dependencias
# --------------------------------------------------------------------------- #
def get_service() -> ParqueaderoService:
    return ParqueaderoService()


# --------------------------------------------------------------------------- #
# Esquemas (Pydantic)
# --------------------------------------------------------------------------- #
class VehiculoEntrada(BaseModel):
    placa: str
    tipo: str
    observaciones: str = ""

    @field_validator("placa")
    @classmethod
    def normalizar_placa(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("tipo")
    @classmethod
    def validar_tipo(cls, value: str) -> str:
        if value not in TipoVehiculo.list():
            raise ValueError(ERROR_MESSAGES["invalid_type"])
        return value


class SalidaRequest(BaseModel):
    placa: str
    observaciones: str = ""

    @field_validator("placa")
    @classmethod
    def normalizar_placa(cls, value: str) -> str:
        return value.strip().upper()


class TarifaUpdate(BaseModel):
    tarifa: float

    @field_validator("tarifa")
    @classmethod
    def validar_tarifa(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("La tarifa debe ser mayor a 0")
        return value


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _fallar(resultado: dict, status_no_encontrado: int = 404) -> None:
    mensaje = resultado.get("message", "Error desconocido")
    estado = status_no_encontrado if "no encontrado" in mensaje else 400
    raise HTTPException(status_code=estado, detail=mensaje)


# --------------------------------------------------------------------------- #
# Endpoints
# --------------------------------------------------------------------------- #
@app.post("/vehiculos/", summary="Registrar entrada de vehículo")
def registrar_entrada(
    datos: VehiculoEntrada,
    svc: ParqueaderoService = Depends(get_service),
):
    resultado = svc.registrar_entrada(datos.placa, datos.tipo, datos.observaciones)
    if not resultado["success"]:
        _fallar(resultado)
    return resultado


@app.get("/vehiculos/activos", summary="Listar vehículos activos")
def vehiculos_activos(svc: ParqueaderoService = Depends(get_service)):
    return svc.obtener_vehiculos_activos()


@app.post("/salidas/", summary="Registrar salida de vehículo")
def registrar_salida(
    datos: SalidaRequest,
    svc: ParqueaderoService = Depends(get_service),
):
    resultado = svc.registrar_salida(datos.placa, datos.observaciones)
    if not resultado["success"]:
        _fallar(resultado)
    return resultado


@app.get("/tarifas/", summary="Obtener tarifas actuales")
def obtener_tarifas(svc: ParqueaderoService = Depends(get_service)):
    return svc.obtener_tarifas()


@app.put("/tarifas/{tipo}", summary="Actualizar tarifa por tipo")
def actualizar_tarifa(
    tipo: str,
    datos: TarifaUpdate,
    svc: ParqueaderoService = Depends(get_service),
):
    if tipo not in TipoVehiculo.list():
        raise HTTPException(status_code=400, detail=ERROR_MESSAGES["invalid_type"])
    resultado = svc.actualizar_tarifa(tipo, datos.tarifa)
    if not resultado["success"]:
        _fallar(resultado)
    return resultado


@app.get("/historial/", summary="Obtener historial (filtros opcionales)")
def obtener_historial(
    fecha: str | None = None,
    placa: str | None = None,
    svc: ParqueaderoService = Depends(get_service),
):
    return svc.obtener_historial(fecha, placa)


@app.get("/ingresos/", summary="Ingresos y ocupación del día")
def obtener_ingresos(fecha: str | None = None, svc: ParqueaderoService = Depends(get_service)):
    return svc.obtener_ingresos_dia(fecha)
