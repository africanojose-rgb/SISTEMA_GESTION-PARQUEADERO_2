"""
Servicio principal de parqueadero.
Coordina las operaciones entre la UI, la base de datos y los modelos.
"""

import logging
from datetime import datetime
from typing import Any

from config import DATE_FORMAT, ERROR_MESSAGES
from database import DatabaseError, DatabaseManager
from models.vehiculo import TipoVehiculo, Vehiculo


class ParqueaderoService:
    """
    Servicio que encapsula toda la lógica de negocio del parqueadero.
    Actúa como intermediario entre la UI y la base de datos.
    """

    def __init__(self):
        """Inicializa el servicio con el manejador de base de datos."""
        self.db = DatabaseManager()
        self.logger = logging.getLogger(__name__)

    def registrar_entrada(self, placa: str, tipo: str, observaciones: str = "") -> dict[str, Any]:
        """
        Registra la entrada de un vehículo.

        Args:
            placa: Placa del vehículo
            tipo: Tipo de vehículo
            observaciones: Observaciones adicionales

        Returns:
            Dict con resultado de la operación

        Raises:
            ValueError: Si los datos son inválidos
        """
        try:
            # Validar placa
            if not placa or len(placa.strip()) < 5:
                raise ValueError(ERROR_MESSAGES["invalid_plate"])

            # Validar tipo
            if tipo not in TipoVehiculo.list():
                raise ValueError(f"Tipo de vehículo no válido: {tipo}")

            # Crear vehículo
            vehiculo = Vehiculo(placa, tipo, observaciones=observaciones)

            # Registrar en BD
            id_registro = self.db.registrar_entrada(
                vehiculo.placa,
                vehiculo.tipo,
                vehiculo.observaciones
            )

            self.logger.info(f"Entrada registrada: {vehiculo.placa}")

            return {
                "success": True,
                "message": f"Vehículo {vehiculo.placa} registrado exitosamente",
                "id": id_registro,
                "vehiculo": vehiculo.to_dict()
            }

        except DatabaseError as e:
            self.logger.error(f"Error BD registrando entrada: {e}")
            return {"success": False, "message": str(e)}
        except Exception as e:
            self.logger.error(f"Error inesperado registrando entrada: {e}")
            return {"success": False, "message": f"Error inesperado: {e}"}

    def registrar_salida(self, placa: str, observaciones_salida: str = "") -> dict[str, Any]:
        """
        Registra la salida de un vehículo y calcula el valor a pagar.

        Args:
            placa: Placa del vehículo
            observaciones_salida: Observaciones adicionales para la salida

        Returns:
            Dict con resultado de la operación
        """
        try:
            # Buscar vehículo activo
            vehiculo_data = self.db.buscar_activo_por_placa(placa)

            if not vehiculo_data:
                return {"success": False, "message": ERROR_MESSAGES["vehicle_not_found"]}

            # Crear objeto vehículo
            vehiculo = Vehiculo.from_db_row(vehiculo_data)

            # Obtener tarifa
            tarifa = self.db.obtener_tarifa(vehiculo.tipo)

            # Calcular tiempo y valor
            minutos = vehiculo.calcular_tiempo_estadia()
            valor = vehiculo.calcular_valor(tarifa, minutos)

            # Registrar en historial
            self.db.registrar_salida(
                vehiculo.placa,
                vehiculo.tipo,
                vehiculo.hora_entrada,
                minutos,
                valor,
                observaciones_salida
            )

            # Eliminar de activos
            self.db.eliminar_activo(vehiculo.placa)

            # Calcular horas para mostrar
            horas = minutos / 60

            self.logger.info(f"Salida registrada: {vehiculo.placa} - Valor: ${valor:,.0f}")

            return {
                "success": True,
                "message": "Salida registrada exitosamente",
                "vehiculo": {
                    "placa": vehiculo.placa,
                    "tipo": vehiculo.tipo,
                    "hora_entrada": vehiculo.hora_entrada,
                    "minutos": minutos,
                    "horas": round(horas, 2),
                    "valor": valor,
                    "tarifa": tarifa
                }
            }

        except DatabaseError as e:
            self.logger.error(f"Error BD registrando salida: {e}")
            return {"success": False, "message": str(e)}
        except Exception as e:
            self.logger.error(f"Error inesperado registrando salida: {e}")
            return {"success": False, "message": f"Error inesperado: {e}"}

    def obtener_vehiculos_activos(self) -> list[dict]:
        """Obtiene todos los vehículos activos como diccionarios."""
        try:
            activos = self.db.obtener_activos()
            return [
                {
                    "id": v[0],
                    "placa": v[1],
                    "tipo": v[2],
                    "hora_entrada": v[3],
                    "observaciones": v[4],
                    "fecha_entrada": v[5]
                }
                for v in activos
            ]
        except Exception as e:
            self.logger.error(f"Error obteniendo activos: {e}")
            return []

    def obtener_historial(self, fecha: str = None, placa: str = None) -> list[dict]:
        """Obtiene el historial con filtros opcionales."""
        try:
            historial = self.db.obtener_historial(fecha, placa)
            return [
                {
                    "id": h[0],
                    "placa": h[1],
                    "tipo": h[2],
                    "hora_entrada": h[3],
                    "hora_salida": h[4],
                    "tiempo_minutos": h[5],
                    "valor_total": h[6],
                    "fecha_salida": h[7],
                    "observaciones": h[8] if len(h) > 8 else ""
                }
                for h in historial
            ]
        except Exception as e:
            self.logger.error(f"Error obteniendo historial: {e}")
            return []

    def obtener_tarifas(self) -> dict[str, float]:
        """Obtiene las tarifas actuales."""
        try:
            return self.db.obtener_tarifas()
        except Exception as e:
            self.logger.error(f"Error obteniendo tarifas: {e}")
            return {}

    def actualizar_tarifa(self, tipo: str, nueva_tarifa: float) -> dict[str, Any]:
        """Actualiza la tarifa para un tipo de vehículo."""
        try:
            if nueva_tarifa <= 0:
                return {"success": False, "message": "La tarifa debe ser mayor a 0"}

            if tipo not in TipoVehiculo.list():
                return {"success": False, "message": f"Tipo no válido: {tipo}"}

            self.db.actualizar_tarifa(tipo, nueva_tarifa)

            self.logger.info(f"Tarifa actualizada - {tipo}: ${nueva_tarifa:,.0f}")

            return {
                "success": True,
                "message": f"Tarifa de {tipo} actualizada a ${nueva_tarifa:,.0f}"
            }

        except Exception as e:
            self.logger.error(f"Error actualizando tarifa: {e}")
            return {"success": False, "message": str(e)}

    def obtener_ingresos_dia(self, fecha: str = None) -> dict[str, Any]:
        """Obtiene los ingresos de un día específico."""
        try:
            if fecha is None:
                fecha = datetime.now().strftime(DATE_FORMAT)

            ingresos = self.db.obtener_ingresos_dia(fecha)
            activos = self.db.obtener_vehiculos_activos_count()

            return {
                "fecha": fecha,
                "ingresos": ingresos,
                "vehiculos_activos": activos
            }

        except Exception as e:
            self.logger.error(f"Error obteniendo ingresos del día: {e}")
            return {
                "fecha": fecha,
                "ingresos": 0,
                "vehiculos_activos": 0
            }

    def buscar_por_placa(self, placa: str) -> dict[str, Any]:
        """Busca un vehículo por placa en activos."""
        try:
            vehiculo = self.db.buscar_activo_por_placa(placa)
            if vehiculo:
                return {
                    "success": True,
                    "vehiculo": Vehiculo.from_db_row(vehiculo).to_dict()
                }
            return {"success": False, "message": "Vehículo no encontrado"}
        except Exception as e:
            self.logger.error(f"Error buscando vehículo: {e}")
            return {"success": False, "message": str(e)}

    def generar_reporte_diario(self, fecha: str = None) -> dict[str, Any]:
        """Genera un reporte detallado del día."""
        try:
            if fecha is None:
                fecha = datetime.now().strftime(DATE_FORMAT)

            historial = self.obtener_historial(fecha=fecha)
            ingresos = self.db.obtener_ingresos_dia(fecha)

            # Estadísticas
            total_vehiculos = len(historial)
            motos = sum(1 for h in historial if h["tipo"] == "moto")
            carros = sum(1 for h in historial if h["tipo"] == "carro")

            tiempo_promedio = 0
            if total_vehiculos > 0:
                tiempo_promedio = sum(h["tiempo_minutos"] for h in historial) / total_vehiculos

            return {
                "fecha": fecha,
                "total_vehiculos": total_vehiculos,
                "motos": motos,
                "carros": carros,
                "ingresos_totales": ingresos,
                "tiempo_promedio_minutos": round(tiempo_promedio, 1),
                "detalle": historial
            }

        except Exception as e:
            self.logger.error(f"Error generando reporte: {e}")
            return {
                "fecha": fecha,
                "total_vehiculos": 0,
                "motos": 0,
                "carros": 0,
                "ingresos_totales": 0,
                "tiempo_promedio_minutos": 0,
                "detalle": []
            }
