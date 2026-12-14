import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.ticker as mtick
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from controllers.estadisticas_controller import EstadisticasController


class EstadisticasView(ttk.Frame):
    """Pestaña con un gráfico de barras de consumos por mes."""

    def __init__(self, parent, db, role):
        super().__init__(parent, padding=15)
        self.db = db
        self.role = role
        self.controller = EstadisticasController(db)

        # Título
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(
            header,
            text="📊 Estadísticas de Consumos",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="Total de consumos por mes (Maestro-Detalle)",
            font=("Segoe UI", 9),
            foreground="#64748B",
        ).pack(anchor="w", pady=(2, 0))

        # Botón de recargar
        btn_refresh = ttk.Button(
            header,
            text="🔄 Recargar",
            style="Primary.TButton",
            command=self.refresh,
        )
        btn_refresh.pack(side="right")

        # Figura de Matplotlib
        self.fig = Figure(figsize=(9, 4.5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.fig.subplots_adjust(left=0.08, right=0.95, top=0.90, bottom=0.15)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        self.ax.clear()
        ok, rows = self.controller.get_consumos_por_mes()
        if not ok or not rows:
            self.ax.set_title("Sin datos")
            self.ax.set_xlabel("Mes")
            self.ax.set_ylabel("Total ($)")
            self.canvas.draw()
            return

        meses = [f"Mes {row[0]}" for row in rows]
        totales = [float(row[1]) for row in rows]

        barras = self.ax.bar(meses, totales, color="#2563EB", edgecolor="#1D4ED8", width=0.5)

        for barra in barras:
            altura = barra.get_height()
            self.ax.annotate(
                f"${altura:,.0f}",
                xy=(barra.get_x() + barra.get_width() / 2, altura),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9,
                color="#1E293B",
            )

        self.ax.set_title("Consumos totales por mes", fontsize=13, fontweight="bold", pad=12)
        self.ax.set_xlabel("Mes", fontsize=10)
        self.ax.set_ylabel("Total ($)", fontsize=10)
        self.ax.grid(axis="y", linestyle="--", alpha=0.5)

        self.ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))

        self.fig.tight_layout()
        self.canvas.draw()

    def apply_role_permissions(self, role: str):
        self.role = role

    def set_theme(self, dark: bool):
        if dark:
            self.fig.patch.set_facecolor("#162032")
            self.ax.set_facecolor("#162032")
            self.ax.tick_params(colors="#F8FAFC")
            self.ax.xaxis.label.set_color("#F8FAFC")
            self.ax.yaxis.label.set_color("#F8FAFC")
            self.ax.title.set_color("#F8FAFC")
        else:
            self.fig.patch.set_facecolor("#FFFFFF")
            self.ax.set_facecolor("#FFFFFF")
            self.ax.tick_params(colors="#1E293B")
            self.ax.xaxis.label.set_color("#1E293B")
            self.ax.yaxis.label.set_color("#1E293B")
            self.ax.title.set_color("#1E293B")
        self.canvas.draw()