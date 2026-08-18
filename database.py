"""
Módulo de base de datos para el sistema de parqueadero.
Maneja todas las operaciones con SQLite3.
"""

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime

import config
from config import DATE_FORMAT, DATETIME_FORMAT, DEFAULT_TARIFFS, TIME_FORMAT

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """Excepción personalizada para errores de base de datos."""
    pass


class DatabaseManager:
    """
    Maneja la conexión y operaciones con la base de datos SQLite.

    La ruta y el timeout se pueden inyectar (p. ej. una base temporal en
    tests); si no se pasan, se toman de ``config.DATABASE_CONFIG``.
    """

    def __init__(self, db_path: str | None = None, timeout: int | None = None):
        self.db_path = db_path or config.DATABASE_CONFIG["path"]
        self.timeout = timeout if timeout is not None else config.DATABASE_CONFIG["timeout"]
        self._init_database()

    def _init_database(self):
        """Inicializa la base de datos creando las tablas necesarias."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Tabla de vehículos activos
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS vehiculos_activos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        placa TEXT NOT NULL UNIQUE,
                        tipo TEXT NOT NULL CHECK(tipo IN ('moto', 'carro')),
                        hora_entrada TEXT NOT NULL,
                        observaciones TEXT,
                        fecha_entrada TEXT NOT NULL
                    )
                """)

                # Tabla de historial
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS historial (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        placa TEXT NOT NULL,
                        tipo TEXT NOT NULL,
                        hora_entrada TEXT NOT NULL,
                        hora_salida TEXT NOT NULL,
                        tiempo_minutos INTEGER NOT NULL,
                        valor_total REAL NOT NULL,
                        fecha_salida TEXT NOT NULL,
                        observaciones TEXT
                    )
                """)

                # Tabla de tarifas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tarifas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tipo TEXT NOT NULL UNIQUE,
                        tarifa_hora REAL NOT NULL,
                        fecha_actualizacion TEXT NOT NULL
                    )
                """)

                # Insertar tarifas por defecto si no existen
                for tipo, tarifa in config.DEFAULT_TARIFFS.items():
                    cursor.execute("""
                        INSERT OR IGNORE INTO tarifas (tipo, tarifa_hora, fecha_actualizacion)
                        VALUES (?, ?, ?)
                    """, (tipo, tarifa, datetime.now().strftime(DATETIME_FORMAT)))

                conn.commit()
                logger.info("Base de datos inicializada correctamente")

        except sqlite3.Error as e:
            logger.error(f"Error inicializando base de datos: {e}")
            raise DatabaseError(f"No se pudo inicializar la base de datos: {e}") from e

    @contextmanager
    def get_connection(self):
        """Context manager para manejar conexiones a la base de datos."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=self.timeout)
            conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            logger.error(f"Error de conexión a la base de datos: {e}")
            raise DatabaseError(f"Error de conexión: {e}") from e
        finally:
            if conn:
                conn.close()

    # Métodos para vehículos activos
    def registrar_entrada(self, placa: str, tipo: str, observaciones: str = "") -> int:
        """
        Registra la entrada de un vehículo.
        Retorna el ID del registro creado.
        """
        ahora = datetime.now()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO vehiculos_activos (placa, tipo, hora_entrada, observaciones, fecha_entrada)
                    VALUES (?, ?, ?, ?, ?)
                """, (placa.upper(), tipo, ahora.strftime(TIME_FORMAT),
                      observaciones, ahora.strftime(DATE_FORMAT)))
                conn.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError as e:
                raise DatabaseError("Ya existe un vehículo activo con esta placa") from e

    def obtener_activos(self) -> list[tuple]:
        """Obtiene todos los vehículos activos."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, placa, tipo, hora_entrada, observaciones, fecha_entrada
                FROM vehiculos_activos
                ORDER BY id DESC
            """)
            return cursor.fetchall()

    def buscar_activo_por_placa(self, placa: str) -> tuple | None:
        """Busca un vehículo activo por su placa."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, placa, tipo, hora_entrada, observaciones, fecha_entrada
                FROM vehiculos_activos
                WHERE placa = ?
            """, (placa.upper(),))
            return cursor.fetchone()

    def eliminar_activo(self, placa: str) -> bool:
        """Elimina un vehículo de activos (cuando sale)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vehiculos_activos WHERE placa = ?", (placa.upper(),))
            conn.commit()
            return cursor.rowcount > 0

    # Métodos para historial
    def registrar_salida(self, placa: str, tipo: str, hora_entrada: str,
                         tiempo_minutos: int, valor_total: float, observaciones: str = "") -> int:
        """Registra la salida de un vehículo en el historial."""
        ahora = datetime.now()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO historial (placa, tipo, hora_entrada, hora_salida,
                                      tiempo_minutos, valor_total, fecha_salida, observaciones)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (placa.upper(), tipo, hora_entrada, ahora.strftime(TIME_FORMAT),
                  tiempo_minutos, valor_total, ahora.strftime(DATE_FORMAT), observaciones))
            conn.commit()
            return cursor.lastrowid

    def obtener_historial(self, fecha: str | None = None, placa: str | None = None) -> list[tuple]:
        """Obtiene el historial con filtros opcionales por fecha y placa."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM historial WHERE 1=1"
            params = []

            if fecha:
                query += " AND fecha_salida = ?"
                params.append(fecha)

            if placa:
                query += " AND placa LIKE ?"
                params.append(f"%{placa.upper()}%")

            query += " ORDER BY id DESC"

            cursor.execute(query, params)
            return cursor.fetchall()

    def obtener_historial_dia(self, fecha: str) -> list[tuple]:
        """Obtiene el historial de un día específico."""
        return self.obtener_historial(fecha=fecha)

    # Métodos para tarifas
    def obtener_tarifas(self) -> dict:
        """Obtiene todas las tarifas configuradas."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT tipo, tarifa_hora FROM tarifas")
            return {row[0]: row[1] for row in cursor.fetchall()}

    def obtener_tarifa(self, tipo: str) -> float:
        """Obtiene la tarifa para un tipo de vehículo específico."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT tarifa_hora FROM tarifas WHERE tipo = ?", (tipo,))
            result = cursor.fetchone()
            return result[0] if result else DEFAULT_TARIFFS.get(tipo, 0)

    def actualizar_tarifa(self, tipo: str, nueva_tarifa: float) -> bool:
        """Actualiza la tarifa para un tipo de vehículo."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE tarifas
                SET tarifa_hora = ?, fecha_actualizacion = ?
                WHERE tipo = ?
            """, (nueva_tarifa, datetime.now().strftime(DATETIME_FORMAT), tipo))
            conn.commit()
            return cursor.rowcount > 0

    # Métodos para reportes
    def obtener_ingresos_dia(self, fecha: str | None = None) -> float:
        """Calcula el total de ingresos para un día específico."""
        if fecha is None:
            fecha = datetime.now().strftime(DATE_FORMAT)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COALESCE(SUM(valor_total), 0) as total
                FROM historial
                WHERE fecha_salida = ?
            """, (fecha,))
            result = cursor.fetchone()
            return result[0] if result else 0.0

    def obtener_vehiculos_activos_count(self) -> int:
        """Obtiene el número de vehículos activos."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM vehiculos_activos")
            return cursor.fetchone()[0]
