"""
Módulo para el registro de entradas de vehículos.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from config import UI_CONFIG
from models.vehiculo import TipoVehiculo
from services.parqueadero_service import ParqueaderoService


class EntradasFrame(ttk.Frame):
    """
    Frame para registrar la entrada de vehículos al parqueadero.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Variables
        self.placa_var = tk.StringVar()
        self.tipo_var = tk.StringVar(value=TipoVehiculo.MOTO.value)
        self.observaciones_var = tk.StringVar()

        self._crear_widgets()
        self._configurar_eventos()
        self._cargar_activos()

    def _crear_widgets(self):
        """Crea los widgets del formulario."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="📥 REGISTRO DE ENTRADA DE VEHÍCULOS",
            font=(UI_CONFIG["font_family"], 14, "bold")
        ).pack(side="left")

        ttk.Button(
            top_frame,
            text="Volver al Dashboard",
            command=lambda: self.controller("dashboard")
        ).pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame para el formulario
        form_frame = ttk.LabelFrame(self, text="Datos del Vehículo", padding=20)
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Configurar grid
        form_frame.columnconfigure(0, weight=0)
        form_frame.columnconfigure(1, weight=1)

        # Campos del formulario
        row = 0

        # Placa
        ttk.Label(form_frame, text="Placa:").grid(row=row, column=0, sticky="w", pady=5)
        placa_entry = ttk.Entry(form_frame, textvariable=self.placa_var, width=30)
        placa_entry.grid(row=row, column=1, sticky="w", pady=5, padx=(10, 0))
        row += 1

        # Tipo de vehículo
        ttk.Label(form_frame, text="Tipo de Vehículo:").grid(row=row, column=0, sticky="w", pady=5)

        tipo_frame = ttk.Frame(form_frame)
        tipo_frame.grid(row=row, column=1, sticky="w", pady=5, padx=(10, 0))

        for tipo in TipoVehiculo.list():
            rb = ttk.Radiobutton(
                tipo_frame,
                text=tipo.capitalize(),
                variable=self.tipo_var,
                value=tipo
            )
            rb.pack(side="left", padx=5)
        row += 1

        # Observaciones
        ttk.Label(form_frame, text="Observaciones:").grid(row=row, column=0, sticky="w", pady=5)
        obs_entry = ttk.Entry(form_frame, textvariable=self.observaciones_var, width=50)
        obs_entry.grid(row=row, column=1, sticky="w", pady=5, padx=(10, 0))
        row += 1

        # Frame para botones
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)

        ttk.Button(
            button_frame,
            text="Registrar Entrada",
            command=self._registrar_entrada,
            style="Accent.TButton"
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Limpiar Campos",
            command=self._limpiar_campos
        ).pack(side="left", padx=5)

        # Frame para lista de activos
        activos_frame = ttk.LabelFrame(self, text="Vehículos Activos", padding=10)
        activos_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Treeview para activos
        columns = ("Placa", "Tipo", "Hora Entrada", "Observaciones")
        self.tree = ttk.Treeview(
            activos_frame,
            columns=columns,
            show="headings",
            height=6
        )

        # Configurar columnas
        self.tree.heading("Placa", text="Placa")
        self.tree.heading("Tipo", text="Tipo")
        self.tree.heading("Hora Entrada", text="Hora Entrada")
        self.tree.heading("Observaciones", text="Observaciones")

        self.tree.column("Placa", width=120)
        self.tree.column("Tipo", width=100)
        self.tree.column("Hora Entrada", width=120)
        self.tree.column("Observaciones", width=200)

        # Scrollbar
        scrollbar = ttk.Scrollbar(activos_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Configurar estilo del botón de acento
        self.style = ttk.Style()
        self.style.configure("Accent.TButton", font=(UI_CONFIG["font_family"], 10, "bold"))

    def _configurar_eventos(self):
        """Configura los eventos del formulario."""
        self.placa_var.trace_add("write", lambda *args: self.placa_var.set(self.placa_var.get().upper()))

    def _registrar_entrada(self):
        """Registra la entrada del vehículo."""
        placa = self.placa_var.get().strip()
        tipo = self.tipo_var.get()
        observaciones = self.observaciones_var.get().strip()

        if not placa:
            messagebox.showerror("Error", "La placa es obligatoria")
            return

        if len(placa) < 5:
            messagebox.showerror("Error", "La placa debe tener al menos 5 caracteres")
            return

        resultado = self.service.registrar_entrada(placa, tipo, observaciones)

        if resultado["success"]:
            messagebox.showinfo("Éxito", resultado["message"])
            self._limpiar_campos()
            self._cargar_activos()
        else:
            messagebox.showerror("Error", resultado["message"])

    def _limpiar_campos(self):
        """Limpia los campos del formulario."""
        self.placa_var.set("")
        self.tipo_var.set(TipoVehiculo.MOTO.value)
        self.observaciones_var.set("")

    def _cargar_activos(self):
        """Carga la lista de vehículos activos."""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Cargar datos
        try:
            activos = self.service.obtener_vehiculos_activos()

            for vehiculo in activos:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        vehiculo["placa"],
                        vehiculo["tipo"].capitalize(),
                        vehiculo["hora_entrada"],
                        vehiculo["observaciones"][:30] + "..." if len(vehiculo["observaciones"]) > 30 else vehiculo["observaciones"]
                    )
                )
        except Exception as e:
            print(f"Error cargando activos: {e}")

        # Actualizar cada 10 segundos
        self.after(10000, self._cargar_activos)
