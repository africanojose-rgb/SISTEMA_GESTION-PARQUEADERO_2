"""
Módulo para configuración de tarifas.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService


class TarifasFrame(ttk.Frame):
    """
    Frame para configurar las tarifas del parqueadero.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Variables para tarifas
        self.tarifa_moto_var = tk.StringVar()
        self.tarifa_carro_var = tk.StringVar()

        self._crear_widgets()
        self._cargar_tarifas()

    def _crear_widgets(self):
        """Crea los widgets de configuración de tarifas."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="💰 CONFIGURACIÓN DE TARIFAS",
            font=(UI_CONFIG["font_family"], 14, "bold")
        ).pack(side="left")

        ttk.Button(
            top_frame,
            text="Volver al Dashboard",
            command=lambda: self.controller("dashboard")
        ).pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Frame para tarifas actuales
        current_frame = ttk.LabelFrame(main_frame, text="Tarifas Actuales", padding=20)
        current_frame.pack(fill="x", pady=10)

        # Mostrar tarifas actuales
        ttk.Label(current_frame, text="Tarifa Moto (por hora):", font=(UI_CONFIG["font_family"], 11)).grid(row=0, column=0, sticky="w", pady=5)
        self.current_moto_label = ttk.Label(current_frame, text="", font=(UI_CONFIG["font_family"], 11, "bold"))
        self.current_moto_label.grid(row=0, column=1, sticky="w", pady=5, padx=(10, 0))

        ttk.Label(current_frame, text="Tarifa Carro (por hora):", font=(UI_CONFIG["font_family"], 11)).grid(row=1, column=0, sticky="w", pady=5)
        self.current_carro_label = ttk.Label(current_frame, text="", font=(UI_CONFIG["font_family"], 11, "bold"))
        self.current_carro_label.grid(row=1, column=1, sticky="w", pady=5, padx=(10, 0))

        ttk.Label(
            current_frame,
            text="Nota: Las tarifas se aplican por hora o fracción",
            foreground="gray"
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(20, 0))

        # Frame para actualizar tarifas
        update_frame = ttk.LabelFrame(main_frame, text="Actualizar Tarifas", padding=20)
        update_frame.pack(fill="x", pady=10)

        # Formulario de actualización
        # Moto
        ttk.Label(update_frame, text="Nueva tarifa moto ($):").grid(row=0, column=0, sticky="w", pady=5)
        moto_entry = ttk.Entry(update_frame, textvariable=self.tarifa_moto_var, width=15)
        moto_entry.grid(row=0, column=1, sticky="w", pady=5, padx=(10, 0))

        # Carro
        ttk.Label(update_frame, text="Nueva tarifa carro ($):").grid(row=1, column=0, sticky="w", pady=5)
        carro_entry = ttk.Entry(update_frame, textvariable=self.tarifa_carro_var, width=15)
        carro_entry.grid(row=1, column=1, sticky="w", pady=5, padx=(10, 0))

        # Botones
        button_frame = ttk.Frame(update_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)

        ttk.Button(
            button_frame,
            text="Actualizar Tarifas",
            command=self._actualizar_tarifas,
            style="Accent.TButton"
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Restablecer Valores",
            command=self._restablecer_valores
        ).pack(side="left", padx=5)

        # Frame informativo
        info_frame = ttk.LabelFrame(main_frame, text="Información de Tarifas", padding=20)
        info_frame.pack(fill="x", pady=10)

        info_text = """
        • Las tarifas se calculan por hora o fracción (se redondea hacia arriba)
        • Ejemplo: 1 hora 10 minutos se cobra como 2 horas
        • Los valores deben ser números enteros positivos
        • La actualización es inmediata para nuevos registros
        """

        info_label = ttk.Label(info_frame, text=info_text, justify="left")
        info_label.pack()

        # Frame de ejemplo
        example_frame = ttk.LabelFrame(main_frame, text="Ejemplo de Cálculo", padding=20)
        example_frame.pack(fill="x", pady=10)

        self.example_text = tk.Text(example_frame, height=5, width=60, state="disabled")
        self.example_text.pack()

        # Configurar estilo
        self.style = ttk.Style()
        self.style.configure("Accent.TButton", font=(UI_CONFIG["font_family"], 10, "bold"))

        # Vincular eventos
        self.tarifa_moto_var.trace_add("write", self._actualizar_ejemplo)
        self.tarifa_carro_var.trace_add("write", self._actualizar_ejemplo)

    def _cargar_tarifas(self):
        """Carga las tarifas actuales desde la base de datos."""
        tarifas = self.service.obtener_tarifas()

        tarifa_moto = tarifas.get("moto", 0)
        tarifa_carro = tarifas.get("carro", 0)

        self.current_moto_label.config(text=f"${tarifa_moto:,.0f} por hora")
        self.current_carro_label.config(text=f"${tarifa_carro:,.0f} por hora")

        self.tarifa_moto_var.set(str(tarifa_moto))
        self.tarifa_carro_var.set(str(tarifa_carro))

        self._actualizar_ejemplo()

    def _actualizar_tarifas(self):
        """Actualiza las tarifas en la base de datos."""
        try:
            # Validar valores
            tarifa_moto = self._validar_tarifa(self.tarifa_moto_var.get(), "moto")
            tarifa_carro = self._validar_tarifa(self.tarifa_carro_var.get(), "carro")

            # Actualizar en BD
            if tarifa_moto is not None:
                resultado = self.service.actualizar_tarifa("moto", tarifa_moto)
                if not resultado["success"]:
                    messagebox.showerror("Error", resultado["message"])
                    return

            if tarifa_carro is not None:
                resultado = self.service.actualizar_tarifa("carro", tarifa_carro)
                if not resultado["success"]:
                    messagebox.showerror("Error", resultado["message"])
                    return

            messagebox.showinfo("Éxito", "Tarifas actualizadas correctamente")
            self._cargar_tarifas()

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _validar_tarifa(self, valor_str: str, tipo: str) -> float:
        """Valida que la tarifa sea un número válido."""
        if not valor_str.strip():
            return None

        try:
            valor = float(valor_str)
            if valor <= 0:
                raise ValueError(f"La tarifa de {tipo} debe ser mayor a 0")
            return valor
        except ValueError as e:
            raise ValueError(f"Valor inválido para tarifa de {tipo}") from e

    def _restablecer_valores(self):
        """Restablece los valores a las tarifas actuales."""
        self._cargar_tarifas()

    def _actualizar_ejemplo(self, *args):
        """Actualiza el ejemplo de cálculo."""
        try:
            tarifa_moto = float(self.tarifa_moto_var.get() or 0)
            tarifa_carro = float(self.tarifa_carro_var.get() or 0)
        except ValueError:
            return

        self.example_text.config(state="normal")
        self.example_text.delete(1.0, tk.END)

        ejemplo = f"""
        EJEMPLOS DE CÁLCULO:
        
        Moto - 2 horas 30 minutos:
        Tiempo: 150 minutos → 3 horas (redondeo)
        Valor: 3 × ${tarifa_moto:,.0f} = ${tarifa_moto * 3:,.0f}
        
        Carro - 1 hora 10 minutos:
        Tiempo: 70 minutos → 2 horas (redondeo)
        Valor: 2 × ${tarifa_carro:,.0f} = ${tarifa_carro * 2:,.0f}
        """

        self.example_text.insert(1.0, ejemplo)
        self.example_text.config(state="disabled")
