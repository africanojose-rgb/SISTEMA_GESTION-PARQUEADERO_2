import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client():
    return TestClient(main.app)


def test_registrar_y_listar_activos(client):
    r = client.post("/vehiculos/", json={"placa": "API123", "tipo": "moto"})
    assert r.status_code == 200
    r2 = client.get("/vehiculos/activos")
    assert any(v["placa"] == "API123" for v in r2.json())


def test_tipo_invalido_retorna_422(client):
    r = client.post("/vehiculos/", json={"placa": "API999", "tipo": "bicicleta"})
    assert r.status_code == 422


def test_salida_flujo(client):
    client.post("/vehiculos/", json={"placa": "SALE01", "tipo": "carro"})
    r = client.post("/salidas/", json={"placa": "SALE01"})
    assert r.status_code == 200


def test_salida_inexistente_404(client):
    r = client.post("/salidas/", json={"placa": "NOPE01"})
    assert r.status_code == 404


def test_tarifas_y_actualizacion(client):
    r = client.get("/tarifas/")
    assert r.status_code == 200
    assert "moto" in r.json()
    r2 = client.put("/tarifas/moto", json={"tarifa": 3000.0})
    assert r2.status_code == 200
    # Tarifa <= 0 debe ser rechazada con 422.
    r3 = client.put("/tarifas/moto", json={"tarifa": -1})
    assert r3.status_code == 422


def test_tarifa_tipo_invalido_400(client):
    r = client.put("/tarifas/bicicleta", json={"tarifa": 100.0})
    assert r.status_code == 400


def test_historial_e_ingresos(client):
    assert client.get("/historial/").status_code == 200
    assert client.get("/ingresos/").status_code == 200
