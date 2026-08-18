from datetime import datetime, timedelta

import pytest

from models.vehiculo import TipoVehiculo, Vehiculo


def test_placa_se_normaliza_a_mayusculas():
    vehiculo = Vehiculo("abc123", "moto")
    assert vehiculo.placa == "ABC123"


def test_tipo_invalido_lanza_value_error():
    with pytest.raises(ValueError):
        Vehiculo("ABC123", "bicicleta")


def test_tipo_valido_en_lista():
    assert set(TipoVehiculo.list()) == {"moto", "carro"}


def test_calcular_valor_redondea_hacia_arriba():
    vehiculo = Vehiculo("ABC123", "moto")
    # 90 minutos -> 2 horas
    assert vehiculo.calcular_valor(1000.0, 90) == 2000.0
    # 60 minutos -> 1 hora exacta
    assert vehiculo.calcular_valor(1000.0, 60) == 1000.0
    # 1 minuto -> 1 hora (redondeo superior)
    assert vehiculo.calcular_valor(1000.0, 1) == 1000.0


def test_tiempo_mismo_dia():
    entrada = datetime(2024, 1, 1, 10, 0, 0)
    vehiculo = Vehiculo(
        "ABC123",
        "moto",
        hora_entrada=entrada.strftime("%H:%M:%S"),
        fecha_entrada=entrada.strftime("%Y-%m-%d"),
    )
    salida = entrada + timedelta(minutes=90)
    minutos = vehiculo.calcular_tiempo_estadia(
        salida.strftime("%H:%M:%S"), salida.strftime("%Y-%m-%d")
    )
    assert minutos == 90


def test_tiempo_cruce_medianoche():
    # Entra hoy 23:00, sale mañana 01:30 -> 150 minutos.
    entrada = datetime(2024, 1, 1, 23, 0, 0)
    vehiculo = Vehiculo(
        "ABC123",
        "moto",
        hora_entrada=entrada.strftime("%H:%M:%S"),
        fecha_entrada=entrada.strftime("%Y-%m-%d"),
    )
    salida = entrada + timedelta(hours=2, minutes=30)
    minutos = vehiculo.calcular_tiempo_estadia(
        salida.strftime("%H:%M:%S"), salida.strftime("%Y-%m-%d")
    )
    assert minutos == 150


def test_tiempo_sin_fecha_salida_asume_mismo_dia():
    entrada = datetime(2024, 1, 1, 23, 0, 0)
    vehiculo = Vehiculo(
        "ABC123",
        "moto",
        hora_entrada=entrada.strftime("%H:%M:%S"),
        fecha_entrada=entrada.strftime("%Y-%m-%d"),
    )
    # Hora de salida menor que la de entrada -> se asume cruce de medianoche.
    minutos = vehiculo.calcular_tiempo_estadia("01:30:00")
    assert minutos == 150
