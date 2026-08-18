"""
Módulo del dashboard principal del sistema de parqueadero.
Muestra resumen y permite navegación a otras vistas.
"""

from collections.abc import Callable
from datetime import datetime
from tkinter import messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService


class Dashboard(ttk.Frame):
    """
    Frame principal del dashboard.
    Muestra estadísticas y botones de navegación.
    """

    def __init__(self, parent, controller: Callable | None = None, **kwargs):
        """
        Inicializa el dashboard.
        
        Args:
            parent: Widget padre
            controller: Función para cambiar de vista
        """
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Configurar estilo
        self.style = ttk.Style()
        self.style.configure("Dashboard.TLabel", font=(UI_CONFIG["font_family"], 12))
        self.style.configure("DashboardTitle.TLabel",
                           font=(UI_CONFIG["font_family"], 16, "bold"))
        self.style.configure("Stats.TLabel",
                           font=(UI_CONFIG["font_family"], 24, "bold"))
        self.style.configure("Nav.TButton",
                           font=(UI_CONFIG["font_family"], 11))

        # Crear widgets
        self._crear_widgets()

        # Actualizar datos
        self._actualizar_datos()

        # Configurar actualización automática cada 30 segundos
        self._programar_actualizacion()

    def _crear_widgets(self):
        """Crea los widgets del dashboard."""

        # Frame superior para título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        # Título
        titulo = ttk.Label(
            top_frame,
            text="SISTEMA DE GESTIÓN DE PARQUEADERO",
            style="DashboardTitle.TLabel"
        )
        titulo.pack(side="left")

        # Fecha y hora
        self.fecha_label = ttk.Label(
            top_frame,
            text="",
            style="Dashboard.TLabel"
        )
        self.fecha_label.pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame para estadísticas
        stats_frame = ttk.LabelFrame(self, text="Resumen del Día", padding=20)
        stats_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Grid para estadísticas
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(2, weight=1)

        # Vehículos activos
        ttk.Label(
            stats_frame,
            text="Vehículos Activos",
            style="Dashboard.TLabel"
        ).grid(row=0, column=0, pady=5)

        self.activos_label = ttk.Label(
            stats_frame,
            text="0",
            style="Stats.TLabel"
        )
        self.activos_label.grid(row=1, column=0, pady=5)

        # Ingresos del día
        ttk.Label(
            stats_frame,
            text="Ingresos del Día",
            style="Dashboard.TLabel"
        ).grid(row=0, column=1, pady=5)

        self.ingresos_label = ttk.Label(
            stats_frame,
            text="$0",
            style="Stats.TLabel"
        )
        self.ingresos_label.grid(row=1, column=1, pady=5)

        # Total vehículos hoy
        ttk.Label(
            stats_frame,
            text="Vehículos Hoy",
            style="Dashboard.TLabel"
        ).grid(row=0, column=2, pady=5)

        self.total_hoy_label = ttk.Label(
            stats_frame,
            text="0",
            style="Stats.TLabel"
        )
        self.total_hoy_label.grid(row=1, column=2, pady=5)

        # Frame para navegación
        nav_frame = ttk.LabelFrame(self, text="Navegación Rápida", padding=20)
        nav_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Grid para botones de navegación
        nav_frame.columnconfigure(0, weight=1)
        nav_frame.columnconfigure(1, weight=1)

        # Botones de navegación
        botones = [
            ("🚗 Registrar Entrada", "entradas", 0, 0),
            ("🚙 Registrar Salida", "salidas", 0, 1),
            ("📋 Ver Historial", "historial", 1, 0),
            ("📊 Generar Reportes", "reportes", 1, 1),
            ("⚙️ Configuración", "configuracion", 2, 0),
            ("💰 Tarifas", "tarifas", 2, 1),
        ]

        for texto, vista, row, col in botones:
            btn = ttk.Button(
                nav_frame,
                text=texto,
                style="Nav.TButton",
                command=lambda v=vista: self._navegar(v)
            )
            btn.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Frame inferior para acciones rápidas
        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(fill="x", padx=20, pady=10)

        # Botón de actualizar
        ttk.Button(
            bottom_frame,
            text="🔄 Actualizar",
            command=self._actualizar_datos
        ).pack(side="right", padx=5)

    def _navegar(self, vista: str):
        """Navega a otra vista."""
        if self.controller:
            self.controller(vista)

    def _actualizar_datos(self):
        """Actualiza los datos del dashboard."""
        try:
            # Obtener datos actualizados
            fecha_actual = datetime.now().strftime("%Y-%m-%d")
            ingresos_dia = self.service.obtener_ingresos_dia()
            historial_hoy = self.service.obtener_historial(fecha=fecha_actual)

            # Actualizar labels
            self.activos_label.config(
                text=str(ingresos_dia.get("vehiculos_activos", 0))
            )

            self.ingresos_label.config(
                text=f"${ingresos_dia.get('ingresos', 0):,.0f}"
            )

            self.total_hoy_label.config(
                text=str(len(historial_hoy))
            )

            # Actualizar fecha
            self.fecha_label.config(
                text=datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error actualizando datos: {e}")

    def _programar_actualizacion(self):
        """Programa la actualización automática cada 30 segundos."""
        self._actualizar_datos()
        self.after(30000, self._programar_actualizacion)  # 30 segundos

    def destroy(self):
        """Limpia los recursos al destruir el frame."""
        try:
            # Cancelar actualizaciones programadas
            self.after_cancel(self._programar_actualizacion)
        except Exception:
            pass
        super().destroy()
