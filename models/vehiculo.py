"""
Modelo de Vehículo para el sistema de parqueadero.
Define la estructura y lógica de negocio para vehículos.
"""

from datetime import datetime, timedelta
from enum import Enum


class TipoVehiculo(Enum):
    """Enumeración para tipos de vehículo."""
    MOTO = "moto"
    CARRO = "carro"

    @classmethod
    def list(cls):
        return [tipo.value for tipo in cls]


class Vehiculo:
    """
    Clase que representa un vehículo en el parqueadero.
    Maneja la lógica de cálculo de tiempo y valor.
    """

    def __init__(self, placa: str, tipo: str, hora_entrada: str | None = None,
                 observaciones: str = "", id: int | None = None,
                 fecha_entrada: str | None = None):
        """
        Inicializa un vehículo.

        Args:
            placa: Placa del vehículo
            tipo: Tipo de vehículo (moto/carro)
            hora_entrada: Hora de entrada "HH:MM:SS" (opcional, por defecto ahora)
            observaciones: Observaciones adicionales
            id: ID del registro (opcional)
            fecha_entrada: Fecha de entrada "AAAA-MM-DD" (opcional, por defecto hoy)
        """
        self.id = id
        self.placa = placa.upper()
        self.tipo = tipo.lower()

        # Validar tipo
        if self.tipo not in TipoVehiculo.list():
            raise ValueError(f"Tipo de vehículo no válido: {tipo}")

        # Configurar hora de entrada
        self.hora_entrada = hora_entrada or datetime.now().strftime("%H:%M:%S")
        self.fecha_entrada = fecha_entrada or datetime.now().strftime("%Y-%m-%d")

        self.observaciones = observaciones

    def calcular_tiempo_estadia(
        self,
        hora_salida: str | None = None,
        fecha_salida: str | None = None,
    ) -> int:
        """
        Calcula el tiempo de estadía en minutos combinando fecha y hora,
        de modo que se soporten estadías que cruzan la medianoche.

        Args:
            hora_salida: Hora de salida "HH:MM:SS" (opcional, por defecto ahora)
            fecha_salida: Fecha de salida "AAAA-MM-DD" (opcional)

        Returns:
            int: Minutos de estadía (mínimo 1)
        """
        entrada_dt = datetime.strptime(
            f"{self.fecha_entrada} {self.hora_entrada}", "%Y-%m-%d %H:%M:%S"
        )

        if hora_salida:
            if fecha_salida:
                salida_dt = datetime.strptime(
                    f"{fecha_salida} {hora_salida}", "%Y-%m-%d %H:%M:%S"
                )
            else:
                # Sin fecha de salida: mismo día de entrada; si la hora de
                # salida es menor, se asume que cruzó la medianoche.
                salida_dt = datetime.strptime(
                    f"{self.fecha_entrada} {hora_salida}", "%Y-%m-%d %H:%M:%S"
                )
                if salida_dt < entrada_dt:
                    salida_dt = salida_dt + timedelta(days=1)
        else:
            salida_dt = datetime.now()

        segundos = int((salida_dt - entrada_dt).total_seconds())
        # Mínimo 1 minuto; redondeo hacia arriba en minutos completos.
        return max(1, (segundos + 59) // 60 if segundos >= 0 else 1)

    def calcular_valor(self, tarifa_hora: float, minutos: int | None = None) -> float:
        """
        Calcula el valor a pagar basado en el tiempo y tarifa.

        Args:
            tarifa_hora: Tarifa por hora
            minutos: Minutos de estadía (opcional, calcula si no se proporciona)

        Returns:
            float: Valor total a pagar
        """
        if minutos is None:
            minutos = self.calcular_tiempo_estadia()

        # Calcular horas (redondeando hacia arriba)
        horas = (minutos + 59) // 60  # Redondeo superior

        return horas * tarifa_hora

    def to_dict(self) -> dict:
        """Convierte el vehículo a diccionario."""
        return {
            'id': self.id,
            'placa': self.placa,
            'tipo': self.tipo,
            'hora_entrada': self.hora_entrada,
            'fecha_entrada': self.fecha_entrada,
            'observaciones': self.observaciones
        }

    @classmethod
    def from_db_row(cls, row) -> 'Vehiculo':
        """Crea un vehículo desde una fila de la base de datos."""
        return cls(
            id=row[0],
            placa=row[1],
            tipo=row[2],
            hora_entrada=row[3],
            observaciones=row[4] if len(row) > 4 else ""
        )

    def __str__(self) -> str:
        """Representación en string del vehículo."""
        return f"{self.tipo.upper()} - {self.placa} - Entrada: {self.hora_entrada}"

    def __repr__(self) -> str:
        """Representación oficial del vehículo."""
        return f"Vehiculo(placa='{self.placa}', tipo='{self.tipo}')"
