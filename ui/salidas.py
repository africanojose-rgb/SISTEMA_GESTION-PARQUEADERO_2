"""
Módulo para el registro de salidas de vehículos.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService


class SalidasFrame(ttk.Frame):
    """
    Frame para registrar la salida de vehículos del parqueadero.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Variables
        self.placa_var = tk.StringVar()
        self.observaciones_var = tk.StringVar()
        self.vehiculo_seleccionado = None

        self._crear_widgets()
        self._cargar_activos()

    def _crear_widgets(self):
        """Crea los widgets del formulario."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="📤 REGISTRO DE SALIDA DE VEHÍCULOS",
            font=(UI_CONFIG["font_family"], 14, "bold")
        ).pack(side="left")

        ttk.Button(
            top_frame,
            text="Volver al Dashboard",
            command=lambda: self.controller("dashboard")
        ).pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame principal dividido en dos columnas
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Columna izquierda: Lista de activos
        left_frame = ttk.LabelFrame(main_frame, text="Vehículos Activos", padding=10)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Treeview para activos
        columns = ("Placa", "Tipo", "Hora Entrada")
        self.tree_activos = ttk.Treeview(
            left_frame,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree_activos.heading("Placa", text="Placa")
        self.tree_activos.heading("Tipo", text="Tipo")
        self.tree_activos.heading("Hora Entrada", text="Hora Entrada")

        self.tree_activos.column("Placa", width=100)
        self.tree_activos.column("Tipo", width=80)
        self.tree_activos.column("Hora Entrada", width=100)

        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.tree_activos.yview)
        self.tree_activos.configure(yscrollcommand=scrollbar.set)

        self.tree_activos.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind selección
        self.tree_activos.bind("<<TreeviewSelect>>", self._on_vehiculo_seleccionado)

        # Columna derecha: Formulario de salida
        right_frame = ttk.LabelFrame(main_frame, text="Registrar Salida", padding=20)
        right_frame.grid(row=0, column=1, sticky="nsew")

        # Información del vehículo seleccionado
        ttk.Label(right_frame, text="Vehículo Seleccionado:", font=(UI_CONFIG["font_family"], 10, "bold")).pack(anchor="w", pady=(0, 5))

        self.info_frame = ttk.Frame(right_frame, relief="sunken", padding=10)
        self.info_frame.pack(fill="x", pady=(0, 20))

        self.info_placa = ttk.Label(self.info_frame, text="", font=(UI_CONFIG["font_family"], 12, "bold"))
        self.info_placa.pack(anchor="w")

        self.info_tipo = ttk.Label(self.info_frame, text="")
        self.info_tipo.pack(anchor="w")

        self.info_hora = ttk.Label(self.info_frame, text="")
        self.info_hora.pack(anchor="w")

        self.info_tiempo = ttk.Label(self.info_frame, text="")
        self.info_tiempo.pack(anchor="w")

        # Campo de placa manual
        ttk.Label(right_frame, text="O ingresar placa manualmente:").pack(anchor="w", pady=(10, 5))

        placa_frame = ttk.Frame(right_frame)
        placa_frame.pack(fill="x", pady=(0, 10))

        ttk.Entry(placa_frame, textvariable=self.placa_var, width=15).pack(side="left", padx=(0, 5))
        ttk.Button(
            placa_frame,
            text="Buscar",
            command=self._buscar_por_placa
        ).pack(side="left")

        # Observaciones
        ttk.Label(right_frame, text="Observaciones de salida:").pack(anchor="w", pady=(10, 5))
        ttk.Entry(right_frame, textvariable=self.observaciones_var, width=40).pack(fill="x", pady=(0, 20))

        # Botón de registrar salida
        self.btn_registrar = ttk.Button(
            right_frame,
            text="Registrar Salida",
            command=self._registrar_salida,
            state="disabled",
            style="Accent.TButton"
        )
        self.btn_registrar.pack(pady=10)

        # Configurar estilo
        self.style = ttk.Style()
        self.style.configure("Accent.TButton", font=(UI_CONFIG["font_family"], 10, "bold"))

        # Configurar evento de cambio en placa
        self.placa_var.trace_add("write", self._validar_busqueda)

    def _cargar_activos(self):
        """Carga la lista de vehículos activos."""
        # Limpiar treeview
        for item in self.tree_activos.get_children():
            self.tree_activos.delete(item)

        # Cargar datos
        activos = self.service.obtener_vehiculos_activos()

        for vehiculo in activos:
            self.tree_activos.insert(
                "",
                "end",
                values=(
                    vehiculo["placa"],
                    vehiculo["tipo"].capitalize(),
                    vehiculo["hora_entrada"]
                ),
                tags=(vehiculo,)
            )

        # Actualizar cada 5 segundos
        self.after(5000, self._cargar_activos)

    def _on_vehiculo_seleccionado(self, event):
        """Maneja la selección de un vehículo de la lista."""
        selection = self.tree_activos.selection()
        if selection:
            item = self.tree_activos.item(selection[0])
            vehiculo_data = item.get('tags', [None])[0]

            if vehiculo_data:
                self.vehiculo_seleccionado = vehiculo_data
                self.placa_var.set(vehiculo_data["placa"])
                self._mostrar_info_vehiculo(vehiculo_data)
                self.btn_registrar.config(state="normal")

    def _buscar_por_placa(self):
        """Busca un vehículo por placa."""
        placa = self.placa_var.get().strip().upper()
        if not placa:
            messagebox.showwarning("Advertencia", "Ingrese una placa")
            return

        resultado = self.service.buscar_por_placa(placa)

        if resultado["success"]:
            self.vehiculo_seleccionado = resultado["vehiculo"]
            self._mostrar_info_vehiculo(resultado["vehiculo"])
            self.btn_registrar.config(state="normal")
        else:
            messagebox.showerror("Error", resultado["message"])
            self._limpiar_seleccion()

    def _mostrar_info_vehiculo(self, vehiculo):
        """Muestra la información del vehículo seleccionado."""
        self.info_placa.config(text=f"Placa: {vehiculo['placa']}")
        self.info_tipo.config(text=f"Tipo: {vehiculo['tipo'].capitalize()}")
        self.info_hora.config(text=f"Hora entrada: {vehiculo['hora_entrada']}")

        # Calcular tiempo transcurrido
        from datetime import datetime
        entrada = datetime.strptime(vehiculo['hora_entrada'], "%H:%M:%S").time()
        ahora = datetime.now().time()

        entrada_dt = datetime.combine(datetime.today(), entrada)
        ahora_dt = datetime.combine(datetime.today(), ahora)

        if ahora_dt < entrada_dt:
            # Pasó la medianoche
            from datetime import timedelta
            ahora_dt = ahora_dt + timedelta(days=1)

        diferencia = ahora_dt - entrada_dt
        minutos = int(diferencia.total_seconds() / 60)
        horas = minutos / 60

        self.info_tiempo.config(text=f"Tiempo actual: {minutos} minutos ({horas:.2f} horas)")

    def _registrar_salida(self):
        """Registra la salida del vehículo."""
        if not self.vehiculo_seleccionado:
            return

        observaciones = self.observaciones_var.get().strip()

        resultado = self.service.registrar_salida(
            self.vehiculo_seleccionado["placa"],
            observaciones
        )

        if resultado["success"]:
            # Mostrar resumen
            vehiculo = resultado["vehiculo"]
            mensaje = (
                f"Vehículo: {vehiculo['placa']}\n"
                f"Tipo: {vehiculo['tipo']}\n"
                f"Tiempo: {vehiculo['minutos']} minutos ({vehiculo['horas']} horas)\n"
                f"Tarifa por hora: ${vehiculo['tarifa']:,.0f}\n"
                f"Valor a pagar: ${vehiculo['valor']:,.0f}"
            )

            messagebox.showinfo("Salida Registrada", mensaje)

            self._limpiar_seleccion()
            self._cargar_activos()
        else:
            messagebox.showerror("Error", resultado["message"])

    def _limpiar_seleccion(self):
        """Limpia la selección actual."""
        self.vehiculo_seleccionado = None
        self.placa_var.set("")
        self.observaciones_var.set("")
        self.btn_registrar.config(state="disabled")

        self.info_placa.config(text="")
        self.info_tipo.config(text="")
        self.info_hora.config(text="")
        self.info_tiempo.config(text="")

        # Limpiar selección en treeview
        for item in self.tree_activos.selection():
            self.tree_activos.selection_remove(item)

    def _validar_busqueda(self, *args):
        """Valida si se debe habilitar la búsqueda."""
        pass
