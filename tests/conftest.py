"""
Configuración de pruebas.

Redirige la base de datos a un archivo temporal por test para que las
pruebas no toquen el ``parqueadero.db`` de producción ni dejen estado.
"""

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import config  # noqa: E402


@pytest.fixture(autouse=True)
def base_datos_temporal(tmp_path, monkeypatch):
    db_path = tmp_path / "parqueadero_test.db"
    monkeypatch.setitem(config.DATABASE_CONFIG, "path", str(db_path))
    yield
