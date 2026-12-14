from datetime import datetime
from decimal import Decimal
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from utils.export_reports import generar_pdf_factura, generar_excel_consumos


class ConsumoMaestroDetalleView(tk.Toplevel):
    """Ventana flotante para registrar una Factura (Maestro-Detalle)."""

    def __init__(self, parent, model, modo_oscuro=False):
        super().__init__(parent)
        self.title("Registrar Consumo (Maestro / Detalle)")
        self.state("zoomed")
        self.minsize(1000, 700)

        self.model = model
        self.servicios_map: dict[str, dict] = {}
        self.clientes_map: dict[str, int] = {}
        self.habitaciones_map: dict[str, int] = {}
        self.empleados_map: dict[str, int] = {}
        self.lineas: list[dict] = []
        self.modo_oscuro = modo_oscuro

        self._configurar_estilos()
        self._build_ui()
        self._cargar_servicios()
        self._cargar_combos()
        self._actualizar_totales()
        self._cargar_facturas()

        if self.modo_oscuro:
            self._aplicar_tema_oscuro()

    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        estilo.configure("Treeview", rowheight=28, font=("TkDefaultFont", 9))
        estilo.configure("Treeview.Heading", font=("TkDefaultFont", 9, "bold"), padding=(6, 6))
        estilo.configure("TLabelframe.Label", font=("TkDefaultFont", 9, "bold"))

        estilo.configure(
            "BtnAgregar.TButton",
            background="#2563EB",
            foreground="#FFFFFF",
            font=("TkDefaultFont", 9, "bold"),
            padding=(12, 6),
            borderwidth=0
        )
        estilo.map("BtnAgregar.TButton", background=[("active", "#1D4ED8")])

        estilo.configure(
            "BtnQuitar.TButton",
            background="#DC2626",
            foreground="#FFFFFF",
            font=("TkDefaultFont", 9, "bold"),
            padding=(12, 6),
            borderwidth=0
        )
        estilo.map("BtnQuitar.TButton", background=[("active", "#B91C1C")])

        estilo.configure(
            "BtnGuardar.TButton",
            background="#16A34A",
            foreground="#FFFFFF",
            font=("TkDefaultFont", 9, "bold"),
            padding=(12, 6),
            borderwidth=0
        )
        estilo.map("BtnGuardar.TButton", background=[("active", "#15803D")])

        estilo.configure(
            "BtnCerrar.TButton",
            background="#DC2626",
            foreground="#FFFFFF",
            font=("TkDefaultFont", 9, "bold"),
            padding=(12, 6),
            borderwidth=0
        )
        estilo.map("BtnCerrar.TButton", background=[("active", "#B91C1C")])

        estilo.configure(
            "BtnExportar.TButton",
            background="#2563EB",
            foreground="#FFFFFF",
            font=("TkDefaultFont", 9, "bold"),
            padding=(10, 5),
            borderwidth=0
        )
        estilo.map("BtnExportar.TButton", background=[("active", "#1D4ED8")])

    def _aplicar_tema_oscuro(self):
        estilo = ttk.Style(self)
        bg = "#0B1120"
        card = "#162032"
        fg = "#F8FAFC"

        estilo.configure("TFrame", background=bg)
        estilo.configure("TLabel", background=bg, foreground=fg)
        estilo.configure("TLabelframe", background=card, bordercolor="#334155", relief="solid")
        estilo.configure("TLabelframe.Label", background=card, foreground=fg)
        estilo.configure("TEntry", fieldbackground="#0F172A", foreground=fg, insertcolor=fg, bordercolor="#334155")
        estilo.configure("TCombobox", fieldbackground="#0F172A", background="#1E293B", foreground=fg, arrowcolor=fg,
                         bordercolor="#334155")
        estilo.map("TCombobox", fieldbackground=[("readonly", "#0F172A")], foreground=[("readonly", fg)])
        estilo.configure("Treeview", background=card, foreground=fg, fieldbackground=card, borderwidth=0)
        estilo.configure("Treeview.Heading", background="#1E293B", foreground=fg)
        estilo.map("Treeview", background=[("selected", "#2563EB")], foreground=[("selected", "#FFFFFF")])

        self.configure(bg=bg)

    def _build_ui(self):
        # ── Contenedor con scroll global ─────────────────────────
        self.main_container = ttk.Frame(self)
        self.main_container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.main_container, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # ── 1. Encabezado ───────────────────────────────────────
        self.grp_enc = ttk.LabelFrame(self.scrollable_frame, text="Datos del Encabezado (Maestro)", padding=12)
        self.grp_enc.pack(fill="x", padx=16, pady=(12, 6))

        ttk.Label(self.grp_enc, text="Cliente:").grid(row=0, column=0, sticky="w", padx=(4, 8), pady=6)
        self.cmb_cliente = ttk.Combobox(self.grp_enc, state="readonly", width=25)
        self.cmb_cliente.grid(row=0, column=1, sticky="w", padx=(0, 22), pady=6, ipady=3)

        ttk.Label(self.grp_enc, text="Habitación:").grid(row=0, column=2, sticky="w", padx=(4, 8), pady=6)
        self.cmb_habitacion = ttk.Combobox(self.grp_enc, state="readonly", width=25)
        self.cmb_habitacion.grid(row=0, column=3, sticky="w", padx=(0, 22), pady=6, ipady=3)

        ttk.Label(self.grp_enc, text="Empleado:").grid(row=0, column=4, sticky="w", padx=(4, 8), pady=6)
        self.cmb_empleado = ttk.Combobox(self.grp_enc, state="readonly", width=25)
        self.cmb_empleado.grid(row=0, column=5, sticky="w", padx=(0, 8), pady=6, ipady=3)

        ttk.Label(self.grp_enc, text="Fecha / Hora:").grid(row=1, column=0, sticky="w", padx=(4, 8), pady=6)
        self.ent_fecha = ttk.Entry(self.grp_enc, width=24)
        self.ent_fecha.grid(row=1, column=1, columnspan=2, sticky="w", padx=(0, 22), pady=6, ipady=3)
        self.ent_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        ttk.Label(self.grp_enc, text="Observaciones:").grid(row=1, column=3, sticky="w", padx=(4, 8), pady=6)
        self.ent_obs = ttk.Entry(self.grp_enc, width=40)
        self.ent_obs.grid(row=1, column=4, columnspan=2, sticky="ew", padx=(0, 4), pady=6, ipady=3)
        self.grp_enc.columnconfigure(5, weight=1)

        # ── 2. Línea de detalle ──────────────────────────────────
        self.grp_det = ttk.LabelFrame(self.scrollable_frame, text="Agregar Servicio al Detalle", padding=12)
        self.grp_det.pack(fill="x", padx=16, pady=6)

        ttk.Label(self.grp_det, text="Servicio:").grid(row=0, column=0, sticky="w", padx=(4, 8), pady=4)
        self.cmb_servicio = ttk.Combobox(self.grp_det, state="readonly", width=30)
        self.cmb_servicio.grid(row=0, column=1, sticky="w", padx=(0, 16), pady=4, ipady=3)
        self.cmb_servicio.bind("<<ComboboxSelected>>", self._on_servicio_change)

        ttk.Label(self.grp_det, text="Precio unit.:").grid(row=0, column=2, sticky="w", padx=(4, 8), pady=4)
        self.var_precio = tk.StringVar(value="0.00")
        ttk.Entry(self.grp_det, textvariable=self.var_precio, width=14, state="readonly").grid(
            row=0, column=3, sticky="w", padx=(0, 16), pady=4, ipady=3
        )

        ttk.Label(self.grp_det, text="Cantidad:").grid(row=0, column=4, sticky="w", padx=(4, 8), pady=4)
        self.ent_cantidad = ttk.Entry(self.grp_det, width=8)
        self.ent_cantidad.grid(row=0, column=5, sticky="w", padx=(0, 18), pady=4, ipady=3)
        self.ent_cantidad.insert(0, "1")

        ttk.Button(self.grp_det, text="Agregar", style="BtnAgregar.TButton", command=self._agregar_linea).grid(
            row=0, column=6, padx=(4, 8), pady=4)
        ttk.Button(self.grp_det, text="Quitar", style="BtnQuitar.TButton", command=self._quitar_linea).grid(
            row=0, column=7, padx=(4, 4), pady=4)

        # ── 3. Detalle de la factura actual ────────────────────
        self.grp_tbl = ttk.LabelFrame(self.scrollable_frame, text="Detalle del Consumo (Factura actual)", padding=8)
        self.grp_tbl.pack(fill="both", expand=True, padx=16, pady=6)

        tbl_frame = ttk.Frame(self.grp_tbl)
        tbl_frame.pack(fill="both", expand=True)

        cols = ("servicio", "cantidad", "precio", "subtotal")
        self.tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", height=3)
        self.tree.heading("servicio", text="Servicio")
        self.tree.heading("cantidad", text="Cantidad")
        self.tree.heading("precio", text="Precio unitario")
        self.tree.heading("subtotal", text="Subtotal")

        self.tree.column("servicio", width=360, anchor="w")
        self.tree.column("cantidad", width=110, anchor="center")
        self.tree.column("precio", width=150, anchor="e")
        self.tree.column("subtotal", width=150, anchor="e")

        scrollbar = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── 4. Facturas Registradas (Maestro) ───────────────────
        self.grp_facturas = ttk.LabelFrame(self.scrollable_frame, text="Facturas Registradas (Maestro)", padding=8)
        self.grp_facturas.pack(fill="both", expand=True, padx=16, pady=6)

        # Barra de filtro por fechas (con DateEntry de tkcalendar)
        filtro_frame = ttk.Frame(self.grp_facturas)
        filtro_frame.pack(fill="x", pady=(0, 6))

        ttk.Label(filtro_frame, text="Desde:").pack(side="left", padx=(0, 4))
        self.date_inicio = DateEntry(filtro_frame, date_pattern="yyyy-mm-dd", width=12)
        self.date_inicio.pack(side="left", padx=(0, 10))
        self.date_inicio.set_date(datetime.now().date())

        ttk.Label(filtro_frame, text="Hasta:").pack(side="left", padx=(0, 4))
        self.date_fin = DateEntry(filtro_frame, date_pattern="yyyy-mm-dd", width=12)
        self.date_fin.pack(side="left", padx=(0, 10))
        self.date_fin.set_date(datetime.now().date())

        ttk.Button(filtro_frame, text="🔍 Filtrar", command=self._filtrar_facturas).pack(side="left", padx=(0, 4))
        ttk.Button(filtro_frame, text="Mostrar Todas", command=self._mostrar_todas_facturas).pack(side="left")

        fact_frame = ttk.Frame(self.grp_facturas)
        fact_frame.pack(fill="both", expand=True)

        cols_fact = ("id_factura", "fecha", "cliente", "habitacion", "empleado", "subtotal", "impuesto", "total")
        self.tree_facturas = ttk.Treeview(fact_frame, columns=cols_fact, show="headings", height=3)
        for col, title, width in [
            ("id_factura", "ID Factura", 70),
            ("fecha", "Fecha", 130),
            ("cliente", "ID Cliente", 70),
            ("habitacion", "ID Hab.", 70),
            ("empleado", "ID Emp.", 70),
            ("subtotal", "Subtotal", 90),
            ("impuesto", "Impuesto", 90),
            ("total", "Total", 90),
        ]:
            self.tree_facturas.heading(col, text=title)
            self.tree_facturas.column(col, width=width, anchor="w")

        scrollbar_f = ttk.Scrollbar(fact_frame, orient="vertical", command=self.tree_facturas.yview)
        self.tree_facturas.configure(yscrollcommand=scrollbar_f.set)

        self.tree_facturas.pack(side="left", fill="both", expand=True)
        scrollbar_f.pack(side="right", fill="y")

        self.tree_facturas.bind("<<TreeviewSelect>>", self._on_select_factura)

        # ── 5. Detalle de la factura seleccionada ──────────────
        self.grp_detalle_sel = ttk.LabelFrame(self.scrollable_frame, text="Detalle de la factura seleccionada", padding=8)
        self.grp_detalle_sel.pack(fill="both", expand=True, padx=16, pady=6)

        det_frame = ttk.Frame(self.grp_detalle_sel)
        det_frame.pack(fill="both", expand=True)

        cols_det = ("servicio", "cantidad", "precio", "subtotal")
        self.tree_detalle = ttk.Treeview(det_frame, columns=cols_det, show="headings", height=3)
        self.tree_detalle.heading("servicio", text="Servicio")
        self.tree_detalle.heading("cantidad", text="Cantidad")
        self.tree_detalle.heading("precio", text="Precio unitario")
        self.tree_detalle.heading("subtotal", text="Subtotal")

        self.tree_detalle.column("servicio", width=360, anchor="w")
        self.tree_detalle.column("cantidad", width=110, anchor="center")
        self.tree_detalle.column("precio", width=150, anchor="e")
        self.tree_detalle.column("subtotal", width=150, anchor="e")

        scrollbar_det = ttk.Scrollbar(det_frame, orient="vertical", command=self.tree_detalle.yview)
        self.tree_detalle.configure(yscrollcommand=scrollbar_det.set)

        self.tree_detalle.pack(side="left", fill="both", expand=True)
        scrollbar_det.pack(side="right", fill="y")

        # ── 6. Totales, exportación y guardar ──────────────────
        pie = ttk.Frame(self.scrollable_frame, padding=(16, 4, 16, 12))
        pie.pack(fill="x", pady=(0, 10))

        self.tot_box = ttk.LabelFrame(pie, text="Resumen de Totales", padding=8)
        self.tot_box.pack(side="left")

        self.var_subtotal = tk.StringVar(value="$0.00")
        self.var_impuesto = tk.StringVar(value="$0.00")
        self.var_total = tk.StringVar(value="$0.00")

        ttk.Label(self.tot_box, text="Subtotal:").grid(row=0, column=0, sticky="w", padx=(4, 16), pady=2)
        ttk.Label(self.tot_box, textvariable=self.var_subtotal).grid(row=0, column=1, sticky="e", padx=4, pady=2)

        ttk.Label(self.tot_box, text="Impuesto:").grid(row=1, column=0, sticky="w", padx=(4, 16), pady=2)
        ttk.Label(self.tot_box, textvariable=self.var_impuesto).grid(row=1, column=1, sticky="e", padx=4, pady=2)

        ttk.Label(self.tot_box, text="Total:", font=("TkDefaultFont", 10, "bold")).grid(
            row=2, column=0, sticky="w", padx=(4, 16), pady=(3, 1)
        )
        ttk.Label(self.tot_box, textvariable=self.var_total, font=("TkDefaultFont", 10, "bold")).grid(
            row=2, column=1, sticky="e", padx=4, pady=(3, 1)
        )

        acc_box = ttk.Frame(pie)
        acc_box.pack(side="right", anchor="se", pady=4)

        ttk.Button(
            acc_box, text="📄 Exportar PDF", style="BtnExportar.TButton", command=self._exportar_pdf
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acc_box, text="📊 Exportar Excel", style="BtnExportar.TButton", command=self._exportar_excel
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acc_box, text="🗑️ Eliminar Factura", style="BtnCerrar.TButton", command=self._eliminar_factura
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            acc_box, text="Cerrar", style="BtnCerrar.TButton", command=self.destroy
        ).pack(side="right", padx=(10, 0))
        ttk.Button(
            acc_box, text="Guardar Transacción", style="BtnGuardar.TButton", command=self._guardar
        ).pack(side="right", padx=(10, 0))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _cargar_servicios(self):
        ok, datos = self.model.get_servicios_adicionales()
        if not ok:
            messagebox.showerror("Error", f"No se pudieron cargar servicios:\n{datos}", parent=self)
            return

        self.servicios_map = {fila["nombre_servicio"]: fila for fila in datos}
        nombres = list(self.servicios_map.keys())
        self.cmb_servicio["values"] = nombres
        if nombres:
            self.cmb_servicio.current(0)
            self._on_servicio_change()

    def _cargar_combos(self):
        ok, clientes = self.model.db.call_procedure("sp_GetAllClientes")
        if ok and clientes:
            self.clientes_map = {f"{c[1]} {c[2]} (ID {c[0]})": c[0] for c in clientes}
            self.cmb_cliente["values"] = list(self.clientes_map.keys())
            if self.clientes_map:
                self.cmb_cliente.current(0)

        ok, habitaciones = self.model.db.call_procedure("sp_GetAllHabitaciones")
        if ok and habitaciones:
            self.habitaciones_map = {f"Hab {h[1]} (ID {h[0]})": h[0] for h in habitaciones}
            self.cmb_habitacion["values"] = list(self.habitaciones_map.keys())
            if self.habitaciones_map:
                self.cmb_habitacion.current(0)

        ok, empleados = self.model.db.call_procedure("sp_GetAllEmpleados")
        if ok and empleados:
            self.empleados_map = {f"{e[1]} {e[2]} (ID {e[0]})": e[0] for e in empleados}
            self.cmb_empleado["values"] = list(self.empleados_map.keys())
            if self.empleados_map:
                self.cmb_empleado.current(0)

    def _on_servicio_change(self, event=None):
        srv = self.servicios_map.get(self.cmb_servicio.get())
        if srv:
            self.var_precio.set(f"{Decimal(str(srv['precio'])):.2f}")
        else:
            self.var_precio.set("0.00")

    def _agregar_linea(self):
        nombre = self.cmb_servicio.get().strip()
        srv = self.servicios_map.get(nombre)
        if not srv:
            messagebox.showwarning("Atención", "Selecciona un servicio.", parent=self)
            return

        try:
            cantidad = int(self.ent_cantidad.get().strip())
            if cantidad <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Atención", "La cantidad debe ser un entero mayor a 0.", parent=self)
            return

        precio = Decimal(str(srv["precio"]))
        subtotal = precio * Decimal(cantidad)

        self.lineas.append({
            "id_servicio_adicional": srv["id_servicio_adicional"],
            "nombre_servicio": nombre,
            "capacidad_maxima": srv.get("capacidad_maxima"),
            "cantidad": cantidad,
            "precio_aplicado": precio,
            "subtotal": subtotal,
        })
        self.tree.insert("", "end", values=(nombre, cantidad, f"{precio:.2f}", f"{subtotal:.2f}"))
        self._actualizar_totales()

    def _quitar_linea(self):
        for sel in self.tree.selection():
            idx = self.tree.index(sel)
            self.tree.delete(sel)
            if 0 <= idx < len(self.lineas):
                self.lineas.pop(idx)
        self._actualizar_totales()

    def _actualizar_totales(self):
        res = self.model.calcular_totales(self.lineas)
        self.var_subtotal.set(f"${res['subtotal']:.2f}")
        self.var_impuesto.set(f"${res['impuesto']:.2f}")
        self.var_total.set(f"${res['total']:.2f}")

    def _cargar_facturas(self, fecha_inicio=None, fecha_fin=None):
        for item in self.tree_facturas.get_children():
            self.tree_facturas.delete(item)

        ok, facturas = self.model.get_all_invoices(fecha_inicio, fecha_fin)
        if not ok:
            messagebox.showerror("Error", f"No se pudieron cargar las facturas:\n{facturas}", parent=self)
            return

        for fila in facturas:
            self.tree_facturas.insert("", "end", values=(
                fila[0], fila[1], fila[2], fila[3], fila[4], fila[6], fila[7], fila[8]
            ))

    def _filtrar_facturas(self):
        fecha_inicio = self.date_inicio.get_date().strftime("%Y-%m-%d 00:00:00")
        fecha_fin = self.date_fin.get_date().strftime("%Y-%m-%d 23:59:59")
        self._cargar_facturas(fecha_inicio, fecha_fin)

    def _mostrar_todas_facturas(self):
        self._cargar_facturas(None, None)

    def _on_select_factura(self, event=None):
        seleccion = self.tree_facturas.selection()
        if not seleccion:
            return

        id_factura = int(self.tree_facturas.item(seleccion[0], "values")[0])

        for item in self.tree_detalle.get_children():
            self.tree_detalle.delete(item)

        try:
            ok, detalles = self.model.db.call_procedure("sp_GetDetalleFactura", (id_factura,))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el detalle:\n{e}", parent=self)
            return

        if not ok:
            messagebox.showerror("Error", f"No se pudo cargar el detalle:\n{detalles}", parent=self)
            return

        for det in detalles:
            self.tree_detalle.insert("", "end", values=(
                det[4], det[1], f"{float(det[2]):.2f}", f"{float(det[3]):.2f}"
            ))

    def _guardar(self):
        try:
            nombre_cliente = self.cmb_cliente.get()
            id_cliente = self.clientes_map.get(nombre_cliente)
            if id_cliente is None:
                raise ValueError("Selecciona un cliente")

            nombre_habitacion = self.cmb_habitacion.get()
            id_habitacion = self.habitaciones_map.get(nombre_habitacion)
            if id_habitacion is None:
                raise ValueError("Selecciona una habitación")

            nombre_empleado = self.cmb_empleado.get()
            id_empleado = self.empleados_map.get(nombre_empleado)
            if id_empleado is None:
                raise ValueError("Selecciona un empleado")
        except ValueError as e:
            messagebox.showwarning("Datos inválidos", str(e), parent=self)
            return

        texto_fecha = self.ent_fecha.get().strip()
        try:
            formato = "%Y-%m-%d %H:%M" if len(texto_fecha) == 16 else "%Y-%m-%d %H:%M:%S"
            fecha_dt = datetime.strptime(texto_fecha, formato)
        except ValueError:
            messagebox.showwarning("Fecha inválida", "Usa el formato YYYY-MM-DD HH:MM:SS.", parent=self)
            return

        encabezado = {
            "id_cliente": id_cliente,
            "id_habitacion": id_habitacion,
            "id_empleado": id_empleado,
            "fecha_hora_consumo": fecha_dt,
            "observaciones": self.ent_obs.get().strip(),
        }

        ok, msg = self.model.guardar_maestro_detalle(encabezado, self.lineas)
        if ok:
            messagebox.showinfo("Éxito", f"Factura guardada correctamente con {msg} línea(s).", parent=self)
            self._cargar_facturas()
            self._limpiar_formulario()
        else:
            messagebox.showerror("Error (ROLLBACK)", f"No se guardó nada.\nMotivo: {msg}", parent=self)

    def _limpiar_formulario(self):
        self.cmb_cliente.set("")
        self.cmb_habitacion.set("")
        self.cmb_empleado.set("")
        self.ent_obs.delete(0, tk.END)
        self.ent_fecha.delete(0, tk.END)
        self.ent_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.lineas.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._actualizar_totales()

    def _exportar_pdf(self):
        seleccion = self.tree_facturas.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona una factura de la tabla de facturas registradas para exportar a PDF.", parent=self)
            return

        id_factura = int(self.tree_facturas.item(seleccion[0], "values")[0])

        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            title="Guardar factura como PDF",
        )
        if not ruta:
            return

        try:
            generar_pdf_factura(ruta, self.model.db, id_factura)
            messagebox.showinfo("Éxito", f"PDF generado en:\n{ruta}", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el PDF:\n{e}", parent=self)

    def _exportar_excel(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivo Excel", "*.xlsx")],
            title="Guardar reporte Excel",
        )
        if not ruta:
            return

        fecha_inicio = self.date_inicio.get_date().strftime("%Y-%m-%d 00:00:00")
        fecha_fin = self.date_fin.get_date().strftime("%Y-%m-%d 23:59:59")

        try:
            generar_excel_consumos(ruta, self.model.db, fecha_inicio, fecha_fin)
            messagebox.showinfo("Éxito", f"Reporte Excel generado en:\n{ruta}", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el Excel:\n{e}", parent=self)

    def _eliminar_factura(self):
        seleccion = self.tree_facturas.selection()
        if not seleccion:
            messagebox.showwarning(
                "Atención",
                "Selecciona una factura de la tabla 'Facturas Registradas (Maestro)' para eliminar.",
                parent=self,
            )
            return

        id_factura = int(self.tree_facturas.item(seleccion[0], "values")[0])

        confirm = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Seguro que deseas eliminar la factura con ID {id_factura}?\n"
            "Se eliminarán también todos sus detalles. Esta acción no se puede deshacer.",
            parent=self,
        )
        if not confirm:
            return

        ok, msg = self.model.delete_invoice(id_factura)
        if ok:
            messagebox.showinfo("Éxito", f"Factura {id_factura} eliminada correctamente.", parent=self)
            self._cargar_facturas()
            for item in self.tree_detalle.get_children():
                self.tree_detalle.delete(item)
        else:
            messagebox.showerror("Error", f"No se pudo eliminar la factura:\n{msg}", parent=self)