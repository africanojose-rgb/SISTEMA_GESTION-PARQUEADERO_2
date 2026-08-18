import pytest

from database import DatabaseError, DatabaseManager


def test_init_crea_tablas():
    db = DatabaseManager()
    assert isinstance(db.obtener_activos(), list)


def test_registrar_y_obtener_activo():
    db = DatabaseManager()
    db.registrar_entrada("XYZ789", "carro")
    placas = [a["placa"] for a in db.obtener_activos()]
    assert "XYZ789" in placas


def test_registro_duplicado_lanza_database_error():
    db = DatabaseManager()
    db.registrar_entrada("DUP123", "moto")
    with pytest.raises(DatabaseError):
        db.registrar_entrada("DUP123", "moto")


def test_registrar_salida_mueve_a_historial():
    db = DatabaseManager()
    db.registrar_entrada("SAL123", "moto")
    db.registrar_salida("SAL123", "moto", "23:00:00", 120, 3000.0, "")
    # La salida escribe el historial; el servicio se encarga de eliminar el activo.
    db.eliminar_activo("SAL123")
    assert db.buscar_activo_por_placa("SAL123") is None
    assert any(h["placa"] == "SAL123" for h in db.obtener_historial())


def test_tarifas_y_actualizacion():
    db = DatabaseManager()
    tarifas = db.obtener_tarifas()
    assert tarifas["moto"] == 2000.0
    assert tarifas["carro"] == 4000.0
    assert db.actualizar_tarifa("moto", 2500.0) is True
    assert db.obtener_tarifa("moto") == 2500.0


def test_actualizar_tarifa_tipo_inexistente():
    db = DatabaseManager()
    # No debe lanzar; debe indicar fallo devolviendo False.
    assert db.actualizar_tarifa("avion", 999.0) is False


def test_ingresos_del_dia():
    db = DatabaseManager()
    db.registrar_entrada("INC123", "carro")
    db.registrar_salida("INC123", "carro", "10:00:00", 60, 4000.0, "")
    assert db.obtener_ingresos_dia() == 4000.0
