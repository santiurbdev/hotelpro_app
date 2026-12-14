import tkinter as tk
from tkinter import ttk, messagebox
from controllers.auditoria_controller import AuditoriaController


class AuditoriaView(ttk.Frame):
    """Pestaña para mostrar la auditoría de cambios (solo lectura)."""

    def __init__(self, parent, db, role):
        super().__init__(parent, padding=15)
        self.db = db
        self.role = role
        self.controller = AuditoriaController(db)

        # ── Título y subtítulo ──────────────────────────────
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(
            header,
            text="📋 Bitácora de Auditoría",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="Registro de cambios realizados en el sistema (solo visible para administradores)",
            font=("Segoe UI", 9),
            foreground="#64748B",
        ).pack(anchor="w", pady=(2, 0))

        # ── Barra de herramientas ───────────────────────────
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Label(toolbar, text="Últimos 100 registros").pack(side="left")

        btn_refresh = ttk.Button(
            toolbar,
            text="🔄 Recargar",
            style="Primary.TButton",
            command=self.refresh,
        )
        btn_refresh.pack(side="right")

        # ── Contenedor para la tabla con scroll horizontal ──
        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True)

        cols = (
            "id_auditoria", "tabla", "accion", "id_registro",
            "usuario", "fecha", "datos_antes", "datos_despues",
        )
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=20)
        for col, title, width in [
            ("id_auditoria", "ID", 50),
            ("tabla", "Tabla", 130),
            ("accion", "Acción", 80),
            ("id_registro", "ID Reg.", 70),
            ("usuario", "Usuario", 140),
            ("fecha", "Fecha", 150),
            ("datos_antes", "Datos antes", 800),  # <-- Aumentar a 800
            ("datos_despues", "Datos después", 800),  # <-- Aumentar a 800
        ]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        ok, rows = self.controller.get_all()
        if not ok:
            messagebox.showerror("Error", f"No se pudo cargar la auditoría:\n{rows}")
            return
        for row in rows:
            self.tree.insert("", "end", values=row)

    def apply_role_permissions(self, role: str):
        self.role = role

    def set_theme(self, dark: bool):
        pass