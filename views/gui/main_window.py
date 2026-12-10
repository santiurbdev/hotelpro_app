import os
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

from controllers.base_gui_controller import BaseGuiController
from models.checkin_checkout_model import CheckinCheckoutModel
from models.cliente_model import ClienteModel
from models.consumo_servicio_model import ConsumoServicioModel
from models.database import DatabaseConnector
from models.empleado_model import EmpleadoModel
from models.evento_model import EventoModel
from models.habitacion_model import HabitacionModel
from models.hotel_model import HotelModel
from models.reserva_model import ReservaModel
from models.salon_model import SalonModel
from views.gui.base_crud_tab import BaseCrudTab


class HotelProApp(tk.Tk):
    def __init__(self, db_config: dict):
        super().__init__()
        self.title("HotelPro")
        self.geometry("1220x740")
        self.minsize(1020, 620)

        icon_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "assets",
            "images",
            "hotelpro.ico",
        )
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass
            try:
                icon_img = ImageTk.PhotoImage(Image.open(icon_path))
                self.iconphoto(True, icon_img)
                self._icon_ref = icon_img
            except Exception:
                pass
        self.dark_mode = False
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._apply_theme(self.dark_mode)

        self.db = DatabaseConnector(db_config)
        ok, err = self.db.connect()
        if not ok:
            messagebox.showerror(
                "Error de Conexión",
                f"No se pudo conectar a la base de datos MySQL:\n{err}\n\n"
                "La aplicación permanecerá abierta, pero las operaciones de datos fallarán hasta que la conexión esté disponible.",
            )

        self._build_header(ok)
        self._build_notebook()
        self._build_statusbar(db_config)

    def _apply_theme(self, dark: bool):
        style = self.style
        if dark:
            bg, card, field_bg, border, fg = "#0B1120", "#162032", "#0F172A", "#334155", "#F8FAFC"
            sec_bg, sec_active = "#1E293B", "#334155"
            tab_bg, tab_fg = "#162032", "#94A3B8"
        else:
            bg, card, field_bg, border, fg = "#F8FAFC", "#FFFFFF", "#FFFFFF", "#CBD5E1", "#1E293B"
            sec_bg, sec_active = "#E2E8F0", "#CBD5E1"
            tab_bg, tab_fg = "#E2E8F0", "#334155"

        self.configure(bg=bg)
        self.option_add("*TCombobox*Listbox.background", field_bg)
        self.option_add("*TCombobox*Listbox.foreground", fg)
        self.option_add("*TCombobox*Listbox.selectBackground", "#2563EB")
        self.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")

        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 9))
        style.configure("TLabelframe", background=card, bordercolor=border, relief="solid")
        style.configure("TLabelframe.Label", background=card, foreground=fg, font=("Segoe UI", 9, "bold"))
        style.configure("TEntry", fieldbackground=field_bg, foreground=fg, insertcolor=fg, bordercolor=border, padding=4)
        style.configure("TCombobox", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg, bordercolor=border, padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", field_bg)], foreground=[("readonly", fg)])
        style.configure("TSpinbox", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg, bordercolor=border, padding=3)
        style.configure("DateEntry", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg, bordercolor=border, padding=4)
        style.map("DateEntry", fieldbackground=[("readonly", field_bg)], foreground=[("readonly", fg)])
        style.configure("TScrollbar", background=sec_bg, troughcolor=bg, arrowcolor=fg, bordercolor=border)
        style.map("TScrollbar", background=[("active", sec_active)])

        style.configure("TNotebook", background=bg, borderwidth=0)
        style.configure("TNotebook.Tab", background=tab_bg, foreground=tab_fg, padding=(12, 6), font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", "#2563EB"), ("active", sec_active)], foreground=[("selected", "#FFFFFF"), ("active", fg)])

        style.configure("Primary.TButton", background="#2563EB", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"), padding=(12, 5), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1D4ED8")])
        style.configure("Danger.TButton", background="#DC2626", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"), padding=(12, 5), borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#B91C1C")])
        style.configure("Secondary.TButton", background=sec_bg, foreground=fg, font=("Segoe UI", 9, "bold"), padding=(12, 5), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", sec_active)])

        style.configure("Treeview", background=card, foreground=fg, fieldbackground=card, rowheight=27, font=("Segoe UI", 9), borderwidth=0)
        style.configure("Treeview.Heading", background=sec_bg, foreground=fg, font=("Segoe UI", 9, "bold"), padding=(6, 5), borderwidth=0)
        style.map("Treeview", background=[("selected", "#2563EB")], foreground=[("selected", "#FFFFFF")])

        if hasattr(self, "notebook"):
            for tab_id in self.notebook.tabs():
                tab = self.nametowidget(tab_id)
                if hasattr(tab, "set_theme"):
                    tab.set_theme(dark)

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._apply_theme(self.dark_mode)
        self.theme_btn.configure(text="☀️ Modo Claro" if self.dark_mode else "🌙 Modo Oscuro")

    def _build_header(self, db_connected: bool):
        header = tk.Frame(self, bg="#1E293B", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="HotelPro",
            bg="#1E293B",
            fg="#FFFFFF",
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", padx=(16, 8))

        tk.Label(
            header,
            text="Sistema de Gestión Hotelera",
            bg="#1E293B",
            fg="#94A3B8",
            font=("Segoe UI", 10),
        ).pack(side="left")

        status_text = "● Conectado a MySQL" if db_connected else "● Sin conexión a MySQL"
        status_color = "#4ADE80" if db_connected else "#F87171"
        self.theme_btn = tk.Button(
            header,
            text="🌙 Modo Oscuro",
            bg="#334155",
            fg="#F8FAFC",
            activebackground="#475569",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(0, 12))

        tk.Label(
            header,
            text=status_text,
            bg="#1E293B",
            fg=status_color,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right", padx=12)

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(10, 4))
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        notebook = self.notebook

        # 1. Hoteles (con módulo de imagen)
        hotel_fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "categoria_estrellas", "label": "Estrellas", "type": "entry"},
            {"name": "direccion", "label": "Dirección", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "anio_inauguracion", "label": "Año Inaug.", "type": "entry"},
            {"name": "numero_total_habitaciones", "label": "Total Hab.", "type": "entry"},
            {"name": "hora_checkin", "label": "Hora Check-in", "type": "time", "default": "15:00:00"},
            {"name": "hora_checkout", "label": "Hora Check-out", "type": "time", "default": "12:00:00"},
            {
                "name": "id_gerente",
                "label": "Gerente",
                "type": "combobox",
                "fk_query": "SELECT id_empleado, CONCAT(nombre, ' ', apellido) FROM empleado ORDER BY nombre",
            },
        ]
        hotel_cols = [
            ("id_hotel", "ID", 45),
            ("nombre", "Nombre", 160),
            ("estrellas", "Estrellas", 65),
            ("direccion", "Dirección", 180),
            ("telefono", "Teléfono", 105),
            ("correo", "Correo", 160),
            ("anio", "Año", 55),
            ("total_hab", "Hab.", 55),
            ("checkin", "Check-in", 75),
            ("checkout", "Check-out", 75),
            ("id_gerente", "ID Gerente", 75),
        ]
        notebook.add(
            BaseCrudTab(notebook, "hotel", BaseGuiController(HotelModel(self.db)), hotel_fields, hotel_cols, self.db, has_image=True),
            text="Hoteles",
        )

        # 2. Clientes
        cliente_fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "apellido", "label": "Apellido", "type": "entry"},
            {"name": "dni", "label": "DNI", "type": "entry"},
            {"name": "nacionalidad", "label": "Nacionalidad", "type": "entry"},
            {"name": "fecha_nacimiento", "label": "F. Nacimiento", "type": "date"},
            {"name": "direccion", "label": "Dirección", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "preferencias_especiales", "label": "Preferencias", "type": "entry"},
            {
                "name": "id_nivel_fidelizacion",
                "label": "Nivel Fidelización",
                "type": "combobox",
                "fk_query": "SELECT id_nivel_fidelizacion, nombre_nivel FROM nivel_fidelizacion ORDER BY id_nivel_fidelizacion",
            },
        ]
        cliente_cols = [
            ("id_cliente", "ID", 45),
            ("nombre", "Nombre", 110),
            ("apellido", "Apellido", 110),
            ("dni", "DNI", 95),
            ("nacionalidad", "Nacionalidad", 95),
            ("fecha_nac", "Nacimiento", 95),
            ("direccion", "Dirección", 145),
            ("telefono", "Teléfono", 95),
            ("correo", "Correo", 145),
            ("prefs", "Preferencias", 115),
            ("id_nivel", "ID Nivel", 65),
        ]
        notebook.add(
            BaseCrudTab(notebook, "cliente", BaseGuiController(ClienteModel(self.db)), cliente_fields, cliente_cols, self.db),
            text="Clientes",
        )

        # 3. Empleados
        empleado_fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "apellido", "label": "Apellido", "type": "entry"},
            {"name": "dni", "label": "DNI", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "cargo", "label": "Cargo", "type": "entry"},
            {"name": "fecha_contratacion", "label": "F. Contratación", "type": "date"},
            {
                "name": "id_hotel",
                "label": "Hotel",
                "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
        ]
        empleado_cols = [
            ("id_empleado", "ID", 45),
            ("nombre", "Nombre", 115),
            ("apellido", "Apellido", 115),
            ("dni", "DNI", 95),
            ("telefono", "Teléfono", 100),
            ("correo", "Correo", 160),
            ("cargo", "Cargo", 120),
            ("fecha_contratacion", "Contratación", 100),
            ("id_hotel", "ID Hotel", 70),
        ]
        notebook.add(
            BaseCrudTab(notebook, "empleado", BaseGuiController(EmpleadoModel(self.db)), empleado_fields, empleado_cols, self.db, has_image=True),
            text="Empleados",
        )

        # 4. Habitaciones
        hab_fields = [
            {"name": "numero_habitacion", "label": "Número", "type": "entry"},
            {"name": "piso", "label": "Piso", "type": "entry"},
            {"name": "orientacion", "label": "Orientación", "type": "entry"},
            {"name": "estado_actual", "label": "Estado", "type": "entry", "default": "Disponible"},
            {"name": "caracteristicas_especiales", "label": "Características", "type": "entry"},
            {"name": "tarifa_base", "label": "Tarifa Base", "type": "entry"},
            {
                "name": "id_hotel",
                "label": "Hotel",
                "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
            {
                "name": "id_tipo_habitacion",
                "label": "Tipo Habitación",
                "type": "combobox",
                "fk_query": "SELECT id_tipo_habitacion, descripcion FROM tipo_habitacion ORDER BY id_tipo_habitacion",
            },
        ]
        hab_cols = [
            ("id_habitacion", "ID", 45),
            ("numero", "Número", 75),
            ("piso", "Piso", 55),
            ("orientacion", "Orientación", 100),
            ("estado", "Estado", 100),
            ("caracteristicas", "Características", 180),
            ("tarifa_base", "Tarifa Base", 90),
            ("id_hotel", "ID Hotel", 70),
            ("id_tipo", "ID Tipo", 70),
        ]
        notebook.add(
            BaseCrudTab(notebook, "habitacion", BaseGuiController(HabitacionModel(self.db)), hab_fields, hab_cols, self.db),
            text="Habitaciones",
        )

        # 5. Reservas
        res_fields = [
            {"name": "fecha_creacion", "label": "F. Creación", "type": "datetime"},
            {"name": "fecha_llegada", "label": "F. Llegada", "type": "date"},
            {"name": "fecha_salida", "label": "F. Salida", "type": "date"},
            {"name": "numero_noches", "label": "Noches", "type": "entry"},
            {"name": "numero_adultos", "label": "Adultos", "type": "entry"},
            {"name": "numero_ninos", "label": "Niños", "type": "entry", "default": "0"},
            {"name": "deposito_recibido", "label": "Depósito", "type": "entry", "default": "0"},
            {"name": "metodo_pago_deposito", "label": "Método Pago", "type": "entry"},
            {"name": "solicitudes_especiales", "label": "Solicitudes", "type": "entry"},
            {"name": "estado_reserva", "label": "Estado", "type": "entry", "default": "Pendiente"},
            {
                "name": "id_cliente",
                "label": "Cliente",
                "type": "combobox",
                "fk_query": "SELECT id_cliente, CONCAT(nombre, ' ', apellido) FROM cliente ORDER BY nombre",
            },
            {
                "name": "id_tipo_habitacion",
                "label": "Tipo Habitación",
                "type": "combobox",
                "fk_query": "SELECT id_tipo_habitacion, descripcion FROM tipo_habitacion ORDER BY id_tipo_habitacion",
            },
            {
                "name": "id_tarifa",
                "label": "Tarifa",
                "type": "combobox",
                "fk_query": "SELECT id_tarifa, CONCAT('$', tarifa_base, ' - ', COALESCE(condiciones_especiales, 'Estándar')) FROM tarifa ORDER BY id_tarifa",
            },
        ]
        res_cols = [
            ("id_reserva", "ID", 45),
            ("fecha_creacion", "Creación", 125),
            ("fecha_llegada", "Llegada", 85),
            ("fecha_salida", "Salida", 85),
            ("noches", "Noches", 55),
            ("adultos", "Adultos", 55),
            ("ninos", "Niños", 55),
            ("deposito", "Depósito", 75),
            ("metodo", "Método", 85),
            ("solicitudes", "Solicitudes", 115),
            ("estado", "Estado", 85),
            ("id_cliente", "ID Cliente", 65),
            ("id_tipo", "ID Tipo", 65),
            ("id_tarifa", "ID Tarifa", 65),
        ]
        notebook.add(
            BaseCrudTab(notebook, "reserva", BaseGuiController(ReservaModel(self.db)), res_fields, res_cols, self.db),
            text="Reservas",
        )

        # 6. Check-in / Check-out
        cc_fields = [
            {"name": "fecha_hora_llegada_real", "label": "Llegada Real", "type": "datetime"},
            {"name": "fecha_hora_salida_real", "label": "Salida Real", "type": "datetime"},
            {"name": "forma_pago", "label": "Forma Pago", "type": "entry"},
            {"name": "deposito_garantia", "label": "Depósito Garantía", "type": "entry", "default": "0"},
            {"name": "observaciones", "label": "Observaciones", "type": "entry"},
            {
                "name": "id_reserva",
                "label": "Reserva",
                "type": "combobox",
                "fk_query": "SELECT id_reserva, CONCAT('Reserva #', id_reserva, ' (', estado_reserva, ')') FROM reserva ORDER BY id_reserva DESC",
            },
            {
                "name": "id_habitacion",
                "label": "Habitación",
                "type": "combobox",
                "fk_query": "SELECT id_habitacion, CONCAT('Hab ', numero_habitacion) FROM habitacion ORDER BY numero_habitacion",
            },
            {
                "name": "id_empleado",
                "label": "Empleado",
                "type": "combobox",
                "fk_query": "SELECT id_empleado, CONCAT(nombre, ' ', apellido) FROM empleado ORDER BY nombre",
            },
        ]
        cc_cols = [
            ("id_cc", "ID", 45),
            ("llegada", "Llegada Real", 130),
            ("salida", "Salida Real", 130),
            ("forma_pago", "Forma Pago", 100),
            ("deposito", "Depósito", 85),
            ("observaciones", "Observaciones", 160),
            ("id_reserva", "ID Reserva", 75),
            ("id_hab", "ID Hab.", 65),
            ("id_emp", "ID Emp.", 65),
        ]
        notebook.add(
            BaseCrudTab(notebook, "checkin_checkout", BaseGuiController(CheckinCheckoutModel(self.db)), cc_fields, cc_cols, self.db),
            text="Check-in / Out",
        )

        # 7. Consumo Servicio
        cs_fields = [
            {"name": "fecha_hora_consumo", "label": "Fecha/Hora", "type": "datetime"},
            {"name": "cantidad", "label": "Cantidad", "type": "entry", "default": "1"},
            {"name": "precio_aplicado", "label": "Precio Aplicado", "type": "entry"},
            {"name": "observaciones", "label": "Observaciones", "type": "entry"},
            {
                "name": "id_cliente",
                "label": "Cliente",
                "type": "combobox",
                "fk_query": "SELECT id_cliente, CONCAT(nombre, ' ', apellido) FROM cliente ORDER BY nombre",
            },
            {
                "name": "id_habitacion",
                "label": "Habitación",
                "type": "combobox",
                "fk_query": "SELECT id_habitacion, CONCAT('Hab ', numero_habitacion) FROM habitacion ORDER BY numero_habitacion",
            },
            {
                "name": "id_servicio_adicional",
                "label": "Servicio Adicional",
                "type": "combobox",
                "fk_query": "SELECT id_servicio_adicional, nombre_servicio FROM servicio_adicional ORDER BY nombre_servicio",
            },
            {
                "name": "id_empleado",
                "label": "Empleado",
                "type": "combobox",
                "fk_query": "SELECT id_empleado, CONCAT(nombre, ' ', apellido) FROM empleado ORDER BY nombre",
            },
        ]
        cs_cols = [
            ("id_consumo", "ID", 45),
            ("fecha_hora", "Fecha/Hora", 130),
            ("cantidad", "Cant.", 55),
            ("precio", "Precio", 85),
            ("observaciones", "Observaciones", 160),
            ("id_cliente", "ID Cliente", 70),
            ("id_hab", "ID Hab.", 65),
            ("id_servicio", "ID Serv.", 65),
            ("id_emp", "ID Emp.", 65),
        ]
        notebook.add(
            BaseCrudTab(notebook, "consumo_servicio", BaseGuiController(ConsumoServicioModel(self.db)), cs_fields, cs_cols, self.db),
            text="Consumos",
        )

        # 8. Eventos
        ev_fields = [
            {"name": "tipo_evento", "label": "Tipo Evento", "type": "entry"},
            {"name": "fecha_hora_inicio", "label": "Inicio", "type": "datetime"},
            {"name": "duracion", "label": "Duración (horas)", "type": "entry"},
            {"name": "numero_asistentes", "label": "Asistentes", "type": "entry"},
            {"name": "montaje_solicitado", "label": "Montaje", "type": "entry"},
            {"name": "precio_total", "label": "Precio Total", "type": "entry"},
            {"name": "estado_evento", "label": "Estado", "type": "entry", "default": "Programado"},
            {
                "name": "id_cliente",
                "label": "Cliente",
                "type": "combobox",
                "fk_query": "SELECT id_cliente, CONCAT(nombre, ' ', apellido) FROM cliente ORDER BY nombre",
            },
            {
                "name": "id_salon",
                "label": "Salón",
                "type": "combobox",
                "fk_query": "SELECT id_salon, nombre_salon FROM salon ORDER BY nombre_salon",
            },
        ]
        ev_cols = [
            ("id_evento", "ID", 45),
            ("tipo", "Tipo Evento", 120),
            ("inicio", "Inicio", 130),
            ("duracion", "Duración", 70),
            ("asistentes", "Asist.", 60),
            ("montaje", "Montaje", 110),
            ("precio", "Precio Total", 85),
            ("estado", "Estado", 90),
            ("id_cliente", "ID Cliente", 70),
            ("id_salon", "ID Salón", 70),
        ]
        notebook.add(
            BaseCrudTab(notebook, "evento", BaseGuiController(EventoModel(self.db)), ev_fields, ev_cols, self.db),
            text="Eventos",
        )

        # 9. Salones
        salon_fields = [
            {"name": "nombre_salon", "label": "Nombre Salón", "type": "entry"},
            {"name": "ubicacion_en_hotel", "label": "Ubicación", "type": "entry"},
            {"name": "capacidad_maxima", "label": "Capacidad Máx.", "type": "entry"},
            {"name": "tamano_m2", "label": "Tamaño (m²)", "type": "entry"},
            {
                "name": "id_hotel",
                "label": "Hotel",
                "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
        ]
        salon_cols = [
            ("id_salon", "ID", 45),
            ("nombre", "Nombre Salón", 180),
            ("ubicacion", "Ubicación", 180),
            ("capacidad", "Capacidad Máx.", 100),
            ("tamano", "Tamaño (m²)", 100),
            ("id_hotel", "ID Hotel", 75),
        ]
        notebook.add(
            BaseCrudTab(notebook, "salon", BaseGuiController(SalonModel(self.db)), salon_fields, salon_cols, self.db),
            text="Salones",
        )

    def _on_tab_changed(self, _event):
        tab_id = self.notebook.select()
        if not tab_id:
            return
        tab = self.nametowidget(tab_id)
        if hasattr(tab, "load_fk_options"):
            tab.load_fk_options()

    def _build_statusbar(self, db_config: dict):
        status = tk.Frame(self, bg="#1E293B", height=26)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)

        db_name = db_config.get("database", "hotelpro")
        host = db_config.get("host", "localhost")
        tk.Label(
            status,
            text=f"Base de datos: {db_name} ({host})",
            bg="#1E293B",
            fg="#94A3B8",
            font=("Segoe UI", 8),
        ).pack(side="left", padx=12)

        tk.Label(
            status,
            text="HotelPro MVC • Tema Oscuro",
            bg="#1E293B",
            fg="#64748B",
            font=("Segoe UI", 8),
        ).pack(side="right", padx=12)
