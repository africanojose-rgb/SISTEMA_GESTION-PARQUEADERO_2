"""
Configuración central del sistema de parqueadero.

Todas las constantes de la aplicación (base de datos, formatos de fecha,
mensajes y UI) viven aquí para evitar valores hardcodeados dispersos.
La ruta de la base de datos es overridable vía variable de entorno
PARQUEADERO_DB_PATH (útil para tests y despliegues).
"""

import os

# --- Base de datos ---
DATABASE_CONFIG = {
    "path": os.getenv("PARQUEADERO_DB_PATH", "parqueadero.db"),
    "timeout": 30,
}

# --- Tarifas por defecto (por hora, en COP) ---
DEFAULT_TARIFFS = {
    "moto": 2000.0,
    "carro": 4000.0,
}

# --- Formatos de fecha/hora ---
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"

# --- Mensajes de error ---
ERROR_MESSAGES = {
    "invalid_plate": "La placa debe tener al menos 5 caracteres",
    "vehicle_not_found": "Vehículo no encontrado en los activos",
    "invalid_type": "Tipo de vehículo no válido (use 'moto' o 'carro')",
}

# --- Configuración de la interfaz gráfica (Tkinter) ---
UI_CONFIG = {
    "font_family": "Helvetica",
    "theme": "clam",
}
