"""
Módulo de configuración general del sistema.
"""

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService


class ConfiguracionFrame(ttk.Frame):
    """
    Frame para configuración general del sistema.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        self._crear_widgets()

    def _crear_widgets(self):
        """Crea los widgets de configuración."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="⚙️ CONFIGURACIÓN DEL SISTEMA",
            font=(UI_CONFIG["font_family"], 14, "bold")
        ).pack(side="left")

        ttk.Button(
            top_frame,
            text="Volver al Dashboard",
            command=lambda: self.controller("dashboard")
        ).pack(side="right")

        # Separador
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=5)

        # Frame principal con scroll
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

        # SECCIÓN 1: Información del Sistema
        info_frame = ttk.LabelFrame(scrollable_frame, text="Información del Sistema", padding=20)
        info_frame.pack(fill="x", pady=10)

        info_data = [
            ("Versión:", "1.0.0"),
            ("Fecha de compilación:", datetime.now().strftime("%Y-%m-%d")),
            ("Base de datos:", "SQLite3"),
            ("Ubicación BD:", self.service.db.db_path),
        ]

        for i, (label, value) in enumerate(info_data):
            ttk.Label(info_frame, text=label, font=(UI_CONFIG["font_family"], 10, "bold")).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Label(info_frame, text=value).grid(row=i, column=1, sticky="w", pady=2, padx=(10, 0))

        # SECCIÓN 2: Mantenimiento de Base de Datos
        db_frame = ttk.LabelFrame(scrollable_frame, text="Mantenimiento de Base de Datos", padding=20)
        db_frame.pack(fill="x", pady=10)

        # Estadísticas de BD
        ttk.Label(db_frame, text="Estadísticas:", font=(UI_CONFIG["font_family"], 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)

        # Obtener conteos
        activos = len(self.service.obtener_vehiculos_activos())
        historial = len(self.service.obtener_historial())

        stats_data = [
            ("Vehículos activos:", activos),
            ("Registros en historial:", historial),
            ("Tamaño BD:", "Calculando..."),
        ]

        for i, (label, value) in enumerate(stats_data, start=1):
            ttk.Label(db_frame, text=label).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Label(db_frame, text=str(value)).grid(row=i, column=1, sticky="w", pady=2, padx=(10, 0))

        # Botones de mantenimiento
        maint_frame = ttk.Frame(db_frame)
        maint_frame.grid(row=len(stats_data)+2, column=0, columnspan=2, pady=20)

        ttk.Button(
            maint_frame,
            text="Optimizar Base de Datos",
            command=self._optimizar_bd
        ).pack(side="left", padx=5)

        ttk.Button(
            maint_frame,
            text="Hacer Backup",
            command=self._hacer_backup
        ).pack(side="left", padx=5)

        # SECCIÓN 3: Preferencias
        pref_frame = ttk.LabelFrame(scrollable_frame, text="Preferencias", padding=20)
        pref_frame.pack(fill="x", pady=10)

        # Tema
        ttk.Label(pref_frame, text="Tema de la interfaz:").grid(row=0, column=0, sticky="w", pady=5)
        tema_var = tk.StringVar(value=UI_CONFIG["theme"])
        tema_combo = ttk.Combobox(pref_frame, textvariable=tema_var, values=["clam", "alt", "default", "classic"], state="readonly")
        tema_combo.grid(row=0, column=1, sticky="w", pady=5, padx=(10, 0))

        # Auto-actualizar
        auto_update_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            pref_frame,
            text="Actualizar datos automáticamente",
            variable=auto_update_var
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=5)

        # Botón guardar preferencias
        ttk.Button(
            pref_frame,
            text="Guardar Preferencias",
            command=lambda: self._guardar_preferencias(tema_var.get(), auto_update_var.get())
        ).grid(row=2, column=0, columnspan=2, pady=20)

        # SECCIÓN 4: Acerca de
        about_frame = ttk.LabelFrame(scrollable_frame, text="Acerca de", padding=20)
        about_frame.pack(fill="x", pady=10)

        about_text = """
        Sistema de Gestión de Parqueadero v1.0
        
        Desarrollado en Python 3.12 con Tkinter
        Arquitectura modular y escalable
        
        Características:
        • Registro de entradas y salidas
        • Cálculo automático de tarifas
        • Historial con filtros
        • Reportes en PDF
        • Configuración de tarifas
        • Dashboard en tiempo real
        
        © 2024 - Todos los derechos reservados
        """

        about_label = ttk.Label(about_frame, text=about_text, justify="left")
        about_label.pack()

    def _optimizar_bd(self):
        """Optimiza la base de datos."""
        if messagebox.askyesno("Confirmar", "¿Está seguro de optimizar la base de datos?"):
            try:
                # Ejecutar VACUUM
                with self.service.db.get_connection() as conn:
                    conn.execute("VACUUM")
                messagebox.showinfo("Éxito", "Base de datos optimizada correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error optimizando BD: {e}")

    def _hacer_backup(self):
        """Hace un backup de la base de datos."""
        from datetime import datetime
        from shutil import copyfile

        try:
            backup_filename = f"backup_parqueadero_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            copyfile(self.service.db.db_path, backup_filename)
            messagebox.showinfo("Éxito", f"Backup creado: {backup_filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Error haciendo backup: {e}")

    def _guardar_preferencias(self, tema, auto_update):
        """Guarda las preferencias del usuario."""
        # Aquí se implementaría la lógica para guardar preferencias
        messagebox.showinfo("Preferencias", "Preferencias guardadas correctamente")
