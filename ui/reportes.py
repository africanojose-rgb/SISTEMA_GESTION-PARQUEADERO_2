"""
Módulo para generar reportes del parqueadero.
"""

import tkinter as tk
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox, ttk

from config import UI_CONFIG
from services.parqueadero_service import ParqueaderoService

# Intentar importar reportlab
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


class ReportesFrame(ttk.Frame):
    """
    Frame para generar y exportar reportes.
    """

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.service = ParqueaderoService()

        # Variables
        self.fecha_desde_var = tk.StringVar()
        self.fecha_hasta_var = tk.StringVar()

        self._crear_widgets()
        self._establecer_fechas_por_defecto()

    def _establecer_fechas_por_defecto(self):
        """Establece las fechas por defecto (hoy)."""
        hoy = datetime.now().strftime("%Y-%m-%d")
        self.fecha_desde_var.set(hoy)
        self.fecha_hasta_var.set(hoy)

    def _crear_widgets(self):
        """Crea los widgets del formulario de reportes."""

        # Frame para el título
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(
            top_frame,
            text="📊 GENERACIÓN DE REPORTES",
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

        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Columna izquierda: Parámetros del reporte
        left_frame = ttk.LabelFrame(main_frame, text="Parámetros del Reporte", padding=20)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Fecha desde
        ttk.Label(left_frame, text="Fecha Desde:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(left_frame, textvariable=self.fecha_desde_var, width=15).grid(row=0, column=1, sticky="w", pady=5, padx=5)

        # Fecha hasta
        ttk.Label(left_frame, text="Fecha Hasta:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(left_frame, textvariable=self.fecha_hasta_var, width=15).grid(row=1, column=1, sticky="w", pady=5, padx=5)

        # Botones de fechas rápidas
        ttk.Label(left_frame, text="Períodos rápidos:").grid(row=2, column=0, columnspan=2, sticky="w", pady=(20, 5))

        quick_frame = ttk.Frame(left_frame)
        quick_frame.grid(row=3, column=0, columnspan=2, sticky="w", pady=5)

        ttk.Button(
            quick_frame,
            text="Hoy",
            command=self._set_hoy
        ).pack(side="left", padx=2)

        ttk.Button(
            quick_frame,
            text="Ayer",
            command=self._set_ayer
        ).pack(side="left", padx=2)

        ttk.Button(
            quick_frame,
            text="Esta Semana",
            command=self._set_semana
        ).pack(side="left", padx=2)

        ttk.Button(
            quick_frame,
            text="Este Mes",
            command=self._set_mes
        ).pack(side="left", padx=2)

        # Botones de acción
        action_frame = ttk.Frame(left_frame)
        action_frame.grid(row=4, column=0, columnspan=2, pady=30)

        ttk.Button(
            action_frame,
            text="📋 Generar Reporte",
            command=self._generar_reporte,
            style="Accent.TButton"
        ).pack(side="left", padx=5)

        ttk.Button(
            action_frame,
            text="💾 Exportar a PDF",
            command=self._exportar_pdf,
            state="normal" if REPORTLAB_AVAILABLE else "disabled"
        ).pack(side="left", padx=5)

        if not REPORTLAB_AVAILABLE:
            ttk.Label(
                left_frame,
                text="Nota: Para exportar a PDF instale reportlab",
                foreground="red"
            ).grid(row=5, column=0, columnspan=2, pady=10)

        # Columna derecha: Resultados
        right_frame = ttk.LabelFrame(main_frame, text="Resultados", padding=10)
        right_frame.grid(row=0, column=1, sticky="nsew")

        # Treeview para resultados
        columns = ("Fecha", "Placa", "Tipo", "Entrada", "Salida", "Tiempo", "Valor")
        self.tree_resultados = ttk.Treeview(
            right_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.tree_resultados.heading("Fecha", text="Fecha")
        self.tree_resultados.heading("Placa", text="Placa")
        self.tree_resultados.heading("Tipo", text="Tipo")
        self.tree_resultados.heading("Entrada", text="Entrada")
        self.tree_resultados.heading("Salida", text="Salida")
        self.tree_resultados.heading("Tiempo", text="Tiempo (min)")
        self.tree_resultados.heading("Valor", text="Valor")

        self.tree_resultados.column("Fecha", width=80)
        self.tree_resultados.column("Placa", width=80)
        self.tree_resultados.column("Tipo", width=60)
        self.tree_resultados.column("Entrada", width=70)
        self.tree_resultados.column("Salida", width=70)
        self.tree_resultados.column("Tiempo", width=70)
        self.tree_resultados.column("Valor", width=80)

        scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=self.tree_resultados.yview)
        self.tree_resultados.configure(yscrollcommand=scrollbar.set)

        self.tree_resultados.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Frame para estadísticas
        stats_frame = ttk.Frame(right_frame)
        stats_frame.pack(fill="x", pady=10)

        self.stats_text = tk.Text(stats_frame, height=5, width=40, state="disabled")
        self.stats_text.pack(fill="x")

        # Configurar estilo
        self.style = ttk.Style()
        self.style.configure("Accent.TButton", font=(UI_CONFIG["font_family"], 10, "bold"))

    def _set_hoy(self):
        """Establece fechas para hoy."""
        hoy = datetime.now().strftime("%Y-%m-%d")
        self.fecha_desde_var.set(hoy)
        self.fecha_hasta_var.set(hoy)

    def _set_ayer(self):
        """Establece fechas para ayer."""
        ayer = datetime.now() - timedelta(days=1)
        fecha_ayer = ayer.strftime("%Y-%m-%d")
        self.fecha_desde_var.set(fecha_ayer)
        self.fecha_hasta_var.set(fecha_ayer)

    def _set_semana(self):
        """Establece fechas para la semana actual."""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        self.fecha_desde_var.set(inicio_semana.strftime("%Y-%m-%d"))
        self.fecha_hasta_var.set(hoy.strftime("%Y-%m-%d"))

    def _set_mes(self):
        """Establece fechas para el mes actual."""
        hoy = datetime.now()
        inicio_mes = datetime(hoy.year, hoy.month, 1)
        self.fecha_desde_var.set(inicio_mes.strftime("%Y-%m-%d"))
        self.fecha_hasta_var.set(hoy.strftime("%Y-%m-%d"))

    def _generar_reporte(self):
        """Genera el reporte con las fechas seleccionadas."""
        try:
            desde = self.fecha_desde_var.get().strip()
            hasta = self.fecha_hasta_var.get().strip()

            if not desde or not hasta:
                messagebox.showwarning("Advertencia", "Seleccione ambas fechas")
                return

            # Limpiar resultados anteriores
            for item in self.tree_resultados.get_children():
                self.tree_resultados.delete(item)

            # Obtener historial para el período
            # Nota: Necesitaríamos modificar el servicio para filtrar por rango
            # Por ahora, obtenemos todos y filtramos
            historial = self.service.obtener_historial()

            # Filtrar por rango de fechas
            resultados = []
            total_ingresos = 0
            total_vehiculos = 0
            motos = 0
            carros = 0

            fecha_desde = datetime.strptime(desde, "%Y-%m-%d").date()
            fecha_hasta = datetime.strptime(hasta, "%Y-%m-%d").date()

            for registro in historial:
                fecha_registro = datetime.strptime(registro["fecha_salida"], "%Y-%m-%d").date()
                if fecha_desde <= fecha_registro <= fecha_hasta:
                    resultados.append(registro)
                    total_ingresos += registro["valor_total"]
                    total_vehiculos += 1
                    if registro["tipo"] == "moto":
                        motos += 1
                    else:
                        carros += 1

            # Mostrar resultados
            for registro in resultados:
                self.tree_resultados.insert(
                    "",
                    "end",
                    values=(
                        registro["fecha_salida"],
                        registro["placa"],
                        registro["tipo"].capitalize(),
                        registro["hora_entrada"],
                        registro["hora_salida"],
                        registro["tiempo_minutos"],
                        f"${registro['valor_total']:,.0f}"
                    )
                )

            # Mostrar estadísticas
            self._mostrar_estadisticas(desde, hasta, total_vehiculos, motos, carros, total_ingresos)

        except Exception as e:
            messagebox.showerror("Error", f"Error generando reporte: {e}")

    def _mostrar_estadisticas(self, desde, hasta, total, motos, carros, ingresos):
        """Muestra las estadísticas del reporte."""
        self.stats_text.config(state="normal")
        self.stats_text.delete(1.0, tk.END)

        stats = f"""
        REPORTE DEL {desde} AL {hasta}
        {'='*40}
        
        Total vehículos: {total}
        Motos: {motos}
        Carros: {carros}
        
        Total ingresos: ${ingresos:,.0f}
        Promedio por vehículo: ${(ingresos/total if total > 0 else 0):,.0f}
        """

        self.stats_text.insert(1.0, stats)
        self.stats_text.config(state="disabled")

    def _exportar_pdf(self):
        """Exporta el reporte actual a PDF."""
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror("Error", "ReportLab no está instalado.\nInstale con: pip install reportlab")
            return

        try:
            # Seleccionar archivo
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                initialfile=f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            )

            if not filename:
                return

            # Obtener datos del reporte
            desde = self.fecha_desde_var.get()
            hasta = self.fecha_hasta_var.get()

            # Crear PDF
            doc = SimpleDocTemplate(filename, pagesize=landscape(letter))
            elements = []

            # Estilos
            styles = getSampleStyleSheet()
            title_style = styles['Title']
            normal_style = styles['Normal']

            # Título
            elements.append(Paragraph("Reporte de Parqueadero", title_style))
            elements.append(Paragraph(f"Período: {desde} al {hasta}", normal_style))
            elements.append(Spacer(1, 0.2 * inch))

            # Datos de la tabla
            data = [["Fecha", "Placa", "Tipo", "Entrada", "Salida", "Tiempo", "Valor"]]

            for item in self.tree_resultados.get_children():
                values = self.tree_resultados.item(item)['values']
                data.append(values)

            # Tabla
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            elements.append(table)

            # Estadísticas
            elements.append(Spacer(1, 0.3 * inch))
            elements.append(Paragraph(self.stats_text.get(1.0, tk.END), normal_style))

            # Generar PDF
            doc.build(elements)

            messagebox.showinfo("Éxito", f"Reporte exportado a:\n{filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Error exportando a PDF: {e}")
