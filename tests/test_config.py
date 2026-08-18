import config


def test_constantes_esenciales_presentes():
    assert config.DATABASE_CONFIG["path"]
    assert config.DEFAULT_TARIFFS == {"moto": 2000.0, "carro": 4000.0}
    assert config.DATETIME_FORMAT and config.DATE_FORMAT and config.TIME_FORMAT
    assert "invalid_plate" in config.ERROR_MESSAGES
    assert "vehicle_not_found" in config.ERROR_MESSAGES
    assert config.UI_CONFIG["font_family"]
    assert config.UI_CONFIG["theme"]
