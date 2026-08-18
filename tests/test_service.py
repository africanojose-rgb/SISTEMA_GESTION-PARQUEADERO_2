from services.parqueadero_service import ParqueaderoService


def test_registrar_entrada_ok():
    svc = ParqueaderoService()
    resultado = svc.registrar_entrada("SVC123", "moto", "ninguna")
    assert resultado["success"] is True
    assert resultado["vehiculo"]["placa"] == "SVC123"


def test_registrar_entrada_placa_corta_falla():
    svc = ParqueaderoService()
    resultado = svc.registrar_entrada("AB", "moto")
    assert resultado["success"] is False


def test_registrar_entrada_tipo_invalido_falla():
    svc = ParqueaderoService()
    resultado = svc.registrar_entrada("SVC999", "bicicleta")
    assert resultado["success"] is False


def test_flujo_salida():
    svc = ParqueaderoService()
    svc.registrar_entrada("OUT123", "carro")
    resultado = svc.registrar_salida("OUT123")
    assert resultado["success"] is True
    assert resultado["vehiculo"]["valor"] > 0
    assert resultado["vehiculo"]["horas"] >= 0


def test_salida_vehiculo_inexistente():
    svc = ParqueaderoService()
    resultado = svc.registrar_salida("NOEXISTE")
    assert resultado["success"] is False


def test_actualizar_tarifa_cero_rechazada():
    svc = ParqueaderoService()
    resultado = svc.actualizar_tarifa("moto", 0)
    assert resultado["success"] is False


def test_obtener_ingresos_dia():
    svc = ParqueaderoService()
    svc.registrar_entrada("ING123", "moto")
    svc.registrar_salida("ING123", observaciones_salida="")
    dia = svc.obtener_ingresos_dia()
    assert dia["vehiculos_activos"] == 0
    assert dia["ingresos"] > 0


def test_buscar_por_placa():
    svc = ParqueaderoService()
    svc.registrar_entrada("BUS123", "moto")
    resultado = svc.buscar_por_placa("BUS123")
    assert resultado["success"] is True
    assert resultado["vehiculo"]["placa"] == "BUS123"
