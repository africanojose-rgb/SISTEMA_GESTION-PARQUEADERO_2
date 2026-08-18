"""
Módulo de interfaz de usuario del sistema de parqueadero.
"""

from .configuracion import ConfiguracionFrame
from .dashboard import Dashboard
from .entradas import EntradasFrame
from .historial import HistorialFrame
from .reportes import ReportesFrame
from .salidas import SalidasFrame
from .tarifas import TarifasFrame

__all__ = [
    'Dashboard',
    'EntradasFrame',
    'SalidasFrame',
    'HistorialFrame',
    'ReportesFrame',
    'ConfiguracionFrame',
    'TarifasFrame',
]
