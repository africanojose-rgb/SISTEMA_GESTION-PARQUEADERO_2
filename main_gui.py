#!/usr/bin/env python3
"""
Punto de entrada de la aplicación de escritorio (Tkinter) del sistema
de parqueadero.

Arranca la ventana principal y gestiona la navegación entre los distintos
frames (dashboard, entradas, salidas, historial, reportes, configuración y
tarifas) usando el patrón ``controller`` que ya esperan los frames de ``ui``.

Uso:
    python main_gui.py
"""

import tkinter as tk

from config import UI_CONFIG
from ui import (
    ConfiguracionFrame,
    Dashboard,
    EntradasFrame,
    HistorialFrame,
    ReportesFrame,
    SalidasFrame,
    TarifasFrame,
)


class ParqueaderoApp(tk.Tk):
    """Ventana principal que contiene y alterna los frames de la UI."""

    def __init__(self):
        super().__init__()

        self.title("Sistema de Gestión de Parqueadero")
        self.geometry("900x650")
        self.minsize(800, 600)

        # Aplicar tema definido en config
        style = tk.ttk.Style()
        if UI_CONFIG.get("theme") in style.theme_names():
            style.theme_use(UI_CONFIG["theme"])

        # Contenedor donde se apilan los frames
        container = tk.ttk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Registrar los frames disponibles
        self.frames = {
            "dashboard": Dashboard,
            "entradas": EntradasFrame,
            "salidas": SalidasFrame,
            "historial": HistorialFrame,
            "reportes": ReportesFrame,
            "configuracion": ConfiguracionFrame,
            "tarifas": TarifasFrame,
        }

        self._instancias = {}
        for nombre, Clase in self.frames.items():
            frame = Clase(container, controller=self.mostrar_vista)
            frame.grid(row=0, column=0, sticky="nsew")
            self._instancias[nombre] = frame

        self.mostrar_vista("dashboard")

    def mostrar_vista(self, nombre: str):
        """Eleva el frame indicado por su nombre y refresca sus datos."""
        frame = self._instancias.get(nombre)
        if frame is None:
            return
        frame.tkraise()
        actualizar = getattr(frame, "actualizar", None)
        if callable(actualizar):
            actualizar()


def main():
    """Crea y ejecuta la aplicación."""
    app = ParqueaderoApp()
    app.mainloop()


if __name__ == "__main__":
    main()
