"""
Módulo para visualizar el historial de vehículos.
"""

import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService


class HistorialFrame(ttk.Frame):
    """
    Frame para mostrar el historial de vehículos con filtros.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Variables
        self.fecha_var = tk.StringVar()
        self.placa_busqueda_var = tk.StringVar()

        self._crear_widgets()
        self._cargar_historial()

    def _crear_widgets(self):
        """Crea los widgets del historial."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="📋 HISTORIAL DE VEHÍCULOS",
            font=(UI_CONFIG["font_family"], 14, "bold")
        ).pack(side="left")

        ttk.Button(
            top_frame,
            text="Volver al Dashboard",
            command=lambda: self.controller("dashboard")
        ).pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame para filtros
        filter_frame = ttk.LabelFrame(self, text="Filtros", padding=10)
        filter_frame.pack(fill="x", padx=20, pady=10)

        # Fecha
        ttk.Label(filter_frame, text="Fecha:").grid(row=0, column=0, padx=5, pady=5)

        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        self.fecha_entry = ttk.Entry(filter_frame, textvariable=self.fecha_var, width=15)
        self.fecha_entry.grid(row=0, column=1, padx=5, pady=5)
        self.fecha_var.set(fecha_actual)

        ttk.Button(
            filter_frame,
            text="Hoy",
            command=self._set_fecha_hoy
        ).grid(row=0, column=2, padx=2, pady=5)

        ttk.Button(
            filter_frame,
            text="Ayer",
            command=self._set_fecha_ayer
        ).grid(row=0, column=3, padx=2, pady=5)

        # Búsqueda por placa
        ttk.Label(filter_frame, text="Buscar Placa:").grid(row=0, column=4, padx=(20, 5), pady=5)

        self.busqueda_entry = ttk.Entry(filter_frame, textvariable=self.placa_busqueda_var, width=20)
        self.busqueda_entry.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(
            filter_frame,
            text="🔍 Buscar",
            command=self._aplicar_filtros
        ).grid(row=0, column=6, padx=5, pady=5)

        ttk.Button(
            filter_frame,
            text="Limpiar Filtros",
            command=self._limpiar_filtros
        ).grid(row=0, column=7, padx=5, pady=5)

        # Frame para la tabla
        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Treeview para historial
        columns = ("ID", "Placa", "Tipo", "Hora Entrada", "Hora Salida",
                   "Tiempo (min)", "Valor", "Fecha Salida", "Observaciones")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        # Configurar columnas
        self.tree.heading("ID", text="ID")
        self.tree.heading("Placa", text="Placa")
        self.tree.heading("Tipo", text="Tipo")
        self.tree.heading("Hora Entrada", text="Hora Entrada")
        self.tree.heading("Hora Salida", text="Hora Salida")
        self.tree.heading("Tiempo (min)", text="Tiempo (min)")
        self.tree.heading("Valor", text="Valor")
        self.tree.heading("Fecha Salida", text="Fecha Salida")
        self.tree.heading("Observaciones", text="Observaciones")

        # Ancho de columnas
        self.tree.column("ID", width=50)
        self.tree.column("Placa", width=100)
        self.tree.column("Tipo", width=80)
        self.tree.column("Hora Entrada", width=100)
        self.tree.column("Hora Salida", width=100)
        self.tree.column("Tiempo (min)", width=100)
        self.tree.column("Valor", width=100)
        self.tree.column("Fecha Salida", width=100)
        self.tree.column("Observaciones", width=200)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Frame inferior con estadísticas
        stats_frame = ttk.Frame(self)
        stats_frame.pack(fill="x", padx=20, pady=10)

        self.stats_label = ttk.Label(
            stats_frame,
            text="",
            font=(UI_CONFIG["font_family"], 10, "bold")
        )
        self.stats_label.pack(side="left")

        ttk.Button(
            stats_frame,
            text="Actualizar",
            command=self._cargar_historial
        ).pack(side="right")

    def _set_fecha_hoy(self):
        """Establece la fecha actual."""
        self.fecha_var.set(datetime.now().strftime("%Y-%m-%d"))
        self._aplicar_filtros()

    def _set_fecha_ayer(self):
        """Establece la fecha de ayer."""
        ayer = datetime.now() - timedelta(days=1)
        self.fecha_var.set(ayer.strftime("%Y-%m-%d"))
        self._aplicar_filtros()

    def _aplicar_filtros(self):
        """Aplica los filtros seleccionados."""
        self._cargar_historial()

    def _limpiar_filtros(self):
        """Limpia todos los filtros."""
        self.fecha_var.set("")
        self.placa_busqueda_var.set("")
        self._cargar_historial()

    def _cargar_historial(self):
        """Carga el historial con los filtros aplicados."""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Obtener filtros
        fecha = self.fecha_var.get().strip()
        placa = self.placa_busqueda_var.get().strip()

        if not fecha:
            fecha = None

        if not placa:
            placa = None

        # Cargar datos
        try:
            historial = self.service.obtener_historial(fecha, placa)

            total_valor = 0
            for registro in historial:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        registro["id"],
                        registro["placa"],
                        registro["tipo"].capitalize(),
                        registro["hora_entrada"],
                        registro["hora_salida"],
                        registro["tiempo_minutos"],
                        f"${registro['valor_total']:,.0f}",
                        registro["fecha_salida"],
                        registro["observaciones"][:50] + "..." if len(registro["observaciones"]) > 50 else registro["observaciones"]
                    )
                )
                total_valor += registro["valor_total"]

            # Actualizar estadísticas
            self.stats_label.config(
                text=f"Registros: {len(historial)} | Total ingresos: ${total_valor:,.0f}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando historial: {e}")
            self.stats_label.config(text="Error cargando datos")
