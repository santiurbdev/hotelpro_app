import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

from models.database import DatabaseConnector
from utils.security import hash_password


class HotelProApp(tk.Tk):
    def __init__(
            self,
            db_config: dict,
            current_user: dict | None = None,
            start_hidden: bool = False,
    ):
        super().__init__()
        if start_hidden:
            self.withdraw()

        self.current_user = current_user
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

        if self.current_user:
            self.set_current_user(self.current_user)

    def _current_role(self) -> str:
        if isinstance(self.current_user, dict):
            role = (self.current_user.get("rol") or "operador").strip().lower()
            return role if role else "operador"
        return "operador"

    def _sync_admin_tabs(self, role: str):
        if not hasattr(self, "notebook") or not hasattr(self, "usuarios_tab"):
            return
        tab_path = str(self.usuarios_tab)
        present = tab_path in self.notebook.tabs()
        if role == "admin":
            if not present:
                self.notebook.add(self.usuarios_tab, text="Usuarios")
                if hasattr(self.usuarios_tab, "refresh_users"):
                    self.usuarios_tab.refresh_users()
            if hasattr(self, "auditoria_tab") and str(self.auditoria_tab) not in self.notebook.tabs():
                self.notebook.add(self.auditoria_tab, text="Auditoría")
                if hasattr(self.auditoria_tab, "refresh"):
                    self.auditoria_tab.refresh()
        else:
            if present:
                self.notebook.forget(self.usuarios_tab)
            if hasattr(self, "auditoria_tab") and str(self.auditoria_tab) in self.notebook.tabs():
                self.notebook.forget(self.auditoria_tab)

    def set_current_user(self, user_data: dict):
        self.current_user = user_data
        role = self._current_role()
        username = user_data.get("username", "usuario") if isinstance(user_data, dict) else "usuario"

        if hasattr(self, "user_status_lbl"):
            self.user_status_lbl.configure(text=f"Usuario: {username} ({role})")

        if hasattr(self, "notebook"):
            self._sync_admin_tabs(role)
            for tab_id in self.notebook.tabs():
                tab = self.nametowidget(tab_id)
                if hasattr(tab, "apply_role_permissions"):
                    tab.apply_role_permissions(role)

        # Establecer el id_usuario en la sesión de MySQL para los triggers de auditoría
        if isinstance(user_data, dict) and user_data.get("id_usuario"):
            self.db.set_current_user(user_data["id_usuario"])

    def _logout_and_exit(self):
        if messagebox.askyesno(
                "Cerrar sesión",
                "¿Deseas cerrar la sesión actual y salir de HotelPro?",
        ):
            self.current_user = None
            try:
                self.quit()
                self.destroy()
            except Exception:
                pass
            sys.exit(0)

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
        style.configure("TEntry", fieldbackground=field_bg, foreground=fg, insertcolor=fg, bordercolor=border,
                        padding=4)
        style.configure("TCombobox", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg,
                        bordercolor=border, padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", field_bg)], foreground=[("readonly", fg)])
        style.configure("TSpinbox", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg,
                        bordercolor=border, padding=3)
        style.configure("DateEntry", fieldbackground=field_bg, background=sec_bg, foreground=fg, arrowcolor=fg,
                        bordercolor=border, padding=4)
        style.map("DateEntry", fieldbackground=[("readonly", field_bg)], foreground=[("readonly", fg)])
        style.configure("TScrollbar", background=sec_bg, troughcolor=bg, arrowcolor=fg, bordercolor=border)
        style.map("TScrollbar", background=[("active", sec_active)])

        style.configure("TNotebook", background=bg, borderwidth=0)
        style.configure("TNotebook.Tab", background=tab_bg, foreground=tab_fg, padding=(12, 6),
                        font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", "#2563EB"), ("active", sec_active)],
                  foreground=[("selected", "#FFFFFF"), ("active", fg)])

        style.configure("Primary.TButton", background="#2563EB", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"),
                        padding=(12, 5), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1D4ED8")])
        style.configure("Danger.TButton", background="#DC2626", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"),
                        padding=(12, 5), borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#B91C1C")])
        style.configure("Secondary.TButton", background=sec_bg, foreground=fg, font=("Segoe UI", 9, "bold"),
                        padding=(12, 5), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", sec_active)])

        style.configure("Treeview", background=card, foreground=fg, fieldbackground=card, rowheight=27,
                        font=("Segoe UI", 9), borderwidth=0)
        style.configure("Treeview.Heading", background=sec_bg, foreground=fg, font=("Segoe UI", 9, "bold"),
                        padding=(6, 5), borderwidth=0)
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

        tk.Label(header, text="HotelPro", bg="#1E293B", fg="#FFFFFF", font=("Segoe UI", 15, "bold")).pack(side="left",
                                                                                                          padx=(16, 8))
        tk.Label(header, text="Sistema de Gestión Hotelera", bg="#1E293B", fg="#94A3B8", font=("Segoe UI", 10)).pack(
            side="left")

        status_text = "● Conectado a MySQL" if db_connected else "● Sin conexión a MySQL"
        status_color = "#4ADE80" if db_connected else "#F87171"

        # Botón de Cerrar sesión
        tk.Button(
            header, text="Cerrar sesión", bg="#991B1B", fg="#FFFFFF",
            activebackground="#B91C1C", activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=4,
            cursor="hand2", command=self._logout_and_exit,
        ).pack(side="right", padx=(0, 12))

        # Botón de Modo Oscuro
        self.theme_btn = tk.Button(
            header, text="🌙 Modo Oscuro", bg="#334155", fg="#F8FAFC",
            activebackground="#475569", activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=4,
            cursor="hand2", command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(0, 8))

    def _abrir_maestro_detalle(self):
        from controllers.consumo_maestro_detalle_controller import ConsumoMaestroDetalleController
        from views.gui.consumo_maestro_detalle_view import ConsumoMaestroDetalleView

        try:
            controller = ConsumoMaestroDetalleController(self.db)
            modo_oscuro = getattr(self, "dark_mode", False)
            ventana = ConsumoMaestroDetalleView(
                parent=self,
                model=controller.model,
                modo_oscuro=modo_oscuro
            )
            self.wait_window(ventana)
            for tab_id in self.notebook.tabs():
                tab = self.nametowidget(tab_id)
                if hasattr(tab, "load_data"):
                    tab.load_data()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la ventana Maestro-Detalle:\n{e}")

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(10, 4))
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        role = self._current_role()

        from views.gui.hotel_view import HotelView
        from views.gui.cliente_view import ClienteView
        from views.gui.empleado_view import EmpleadoView
        from views.gui.habitacion_view import HabitacionView
        from views.gui.reserva_view import ReservaView
        from views.gui.checkin_checkout_view import CheckinCheckoutView
        from views.gui.servicio_adicional_view import ServicioAdicionalView
        from views.gui.evento_view import EventoView
        from views.gui.salon_view import SalonView
        from views.gui.auditoria_view import AuditoriaView
        from views.gui.estadisticas_view import EstadisticasView

        self.notebook.add(HotelView(self.notebook, self.db, role), text="Hoteles")
        self.notebook.add(ClienteView(self.notebook, self.db, role), text="Clientes")
        self.notebook.add(EmpleadoView(self.notebook, self.db, role), text="Empleados")
        self.notebook.add(HabitacionView(self.notebook, self.db, role), text="Habitaciones")
        self.notebook.add(ReservaView(self.notebook, self.db, role), text="Reservas")
        self.notebook.add(CheckinCheckoutView(self.notebook, self.db, role), text="Check-in / Out")
        self.notebook.add(ServicioAdicionalView(self.notebook, self.db, role), text="Servicios")
        self.notebook.add(EventoView(self.notebook, self.db, role), text="Eventos")
        self.notebook.add(SalonView(self.notebook, self.db, role), text="Salones")
        self.notebook.add(EstadisticasView(self.notebook, self.db, role), text="Estadísticas")

        # 🔥 CREAMOS SIEMPRE las pestañas de admin (pero no las agregamos aún) 🔥
        self.usuarios_tab = self._build_usuarios_tab(self.notebook)
        self.auditoria_tab = AuditoriaView(self.notebook, self.db, role)

        # Solo se agregan si el rol es admin
        if role == "admin":
            self.notebook.add(self.usuarios_tab, text="Usuarios")
            self.notebook.add(self.auditoria_tab, text="Auditoría")

    def _on_tab_changed(self, _event):
        tab_id = self.notebook.select()
        if not tab_id:
            return
        tab = self.nametowidget(tab_id)
        if hasattr(tab, "load_fk_options"):
            tab.load_fk_options()
        elif hasattr(tab, "refresh_users"):
            tab.refresh_users()
        elif hasattr(tab, "refresh"):
            tab.refresh()

    def _build_statusbar(self, db_config: dict):
        status = tk.Frame(self, bg="#1E293B", height=26)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)

        db_name = db_config.get("database", "hotelpro")
        host = db_config.get("host", "localhost")
        tk.Label(
            status, text=f"Base de datos: {db_name} ({host})",
            bg="#1E293B", fg="#94A3B8", font=("Segoe UI", 8),
        ).pack(side="left", padx=12)

        role = self._current_role()
        username = (
            self.current_user.get("username")
            if isinstance(self.current_user, dict) and self.current_user.get("username")
            else "sin sesión"
        )
        self.user_status_lbl = tk.Label(
            status, text=f"Usuario: {username} ({role})",
            bg="#1E293B", fg="#E2E8F0", font=("Segoe UI", 8, "bold"),
        )
        self.user_status_lbl.pack(side="right", padx=12)

    # ── PESTAÑA DE USUARIOS (TU CÓDIGO ORIGINAL INTACTO) ────────
    def _build_usuarios_tab(self, parent) -> ttk.Frame:
        tab = ttk.Frame(parent, padding=10)
        pane = ttk.PanedWindow(tab, orient="horizontal")
        pane.pack(fill="both", expand=True)

        form = ttk.LabelFrame(pane, text="Gestión de Usuario", padding=12)
        pane.add(form, weight=1)

        selected_id = {"value": None}
        users_by_id: dict[int, dict] = {}
        emp_map: dict[str, int | None] = {"Sin asignar": None}
        emp_rev: dict[int | None, str] = {None: "Sin asignar"}

        username_var = tk.StringVar()
        password_var = tk.StringVar()
        confirm_password_var = tk.StringVar()
        show_pwd_var = tk.BooleanVar(value=False)
        rol_var = tk.StringVar(value="operador")
        empleado_var = tk.StringVar(value="Sin asignar")
        activo_var = tk.BooleanVar(value=True)

        ttk.Label(form, text="Usuario:").pack(anchor="w")
        username_entry = ttk.Entry(form, textvariable=username_var)
        username_entry.pack(fill="x", pady=(3, 10))

        ttk.Label(form, text="Nueva contraseña:").pack(anchor="w")
        pwd_entry = ttk.Entry(form, textvariable=password_var, show="•")
        pwd_entry.pack(fill="x", pady=(3, 10))

        ttk.Label(form, text="Confirmar contraseña:").pack(anchor="w")
        confirm_pwd_entry = ttk.Entry(form, textvariable=confirm_password_var, show="•")
        confirm_pwd_entry.pack(fill="x", pady=(3, 6))

        def toggle_password_visibility():
            char_mask = "" if show_pwd_var.get() else "•"
            pwd_entry.configure(show=char_mask)
            confirm_pwd_entry.configure(show=char_mask)

        ttk.Checkbutton(
            form, text="Mostrar contraseñas", variable=show_pwd_var, command=toggle_password_visibility,
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(form, text="Rol:").pack(anchor="w")
        ttk.Combobox(
            form, textvariable=rol_var, values=["operador", "admin"], state="readonly",
        ).pack(fill="x", pady=(3, 10))

        ttk.Label(form, text="Empleado:").pack(anchor="w")
        empleado_combo = ttk.Combobox(
            form, textvariable=empleado_var, values=["Sin asignar"], state="readonly",
        )
        empleado_combo.pack(fill="x", pady=(3, 10))

        ttk.Checkbutton(form, text="Activo", variable=activo_var).pack(anchor="w", pady=(2, 14))

        right = ttk.LabelFrame(pane, text="Usuarios", padding=10)
        pane.add(right, weight=3)

        cols = ("id_usuario", "username", "rol", "activo", "id_empleado")
        tree = ttk.Treeview(right, columns=cols, show="headings", height=16)
        for col, title, width in [
            ("id_usuario", "ID", 55),
            ("username", "Usuario", 160),
            ("rol", "Rol", 100),
            ("activo", "Estado", 85),
            ("id_empleado", "ID Empleado", 100),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="center" if col != "username" else "w")

        sb = ttk.Scrollbar(right, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        def refresh_users():
            nonlocal emp_map, emp_rev
            emp_map, emp_rev, vals = {"Sin asignar": None}, {None: "Sin asignar"}, ["Sin asignar"]
            ok_e, emps = self.db.call_procedure("sp_GetAllEmpleados")
            if ok_e and emps:
                for emp in emps:
                    eid = emp[0]
                    name = f"{emp[1]} {emp[2]}" if len(emp) >= 3 else str(emp[1])
                    label = f"{eid} - {name}"
                    emp_map[label], emp_rev[eid], vals = eid, label, vals + [label]
            empleado_combo.configure(values=vals)
            if empleado_var.get() not in vals:
                empleado_var.set("Sin asignar")

            ok, rows = self.db.call_procedure("sp_listar_usuarios")
            if not ok:
                messagebox.showerror("Error", f"No se pudieron cargar los usuarios:\n{rows}")
                return
            users_by_id.clear()
            tree.delete(*tree.get_children())
            for row in rows or []:
                uid, uname, rol, act, eid = (
                    row[0], row[1],
                    row[4] if len(row) >= 7 else row[2],
                    row[5] if len(row) >= 7 else row[3],
                    row[6] if len(row) >= 7 else row[4],
                )
                users_by_id[int(uid)] = {
                    "id_usuario": uid, "username": uname, "rol": rol,
                    "activo": int(act or 0), "id_empleado": eid,
                }
                tree.insert(
                    "", "end", iid=str(uid),
                    values=(uid, uname, rol, "Activo" if int(act or 0) == 1 else "Inactivo",
                            eid if eid is not None else "-"),
                )

        def on_empleado_change(_event=None):
            if selected_id["value"] is None:
                chosen = empleado_var.get()
                if chosen and chosen != "Sin asignar" and " - " in chosen:
                    username_var.set(chosen.split(" - ", 1)[1].strip())

        def clear_form():
            selected_id["value"] = None
            username_entry.configure(state="normal")
            username_var.set("")
            password_var.set("")
            confirm_password_var.set("")
            show_pwd_var.set(False)
            toggle_password_visibility()
            rol_var.set("operador")
            empleado_var.set("Sin asignar")
            activo_var.set(True)
            tree.selection_remove(*tree.selection())

        def on_select(_event):
            sel = tree.selection()
            if sel and int(sel[0]) in users_by_id:
                u = users_by_id[int(sel[0])]
                selected_id["value"] = u["id_usuario"]
                username_var.set(u["username"])
                username_entry.configure(state="readonly")
                password_var.set("")
                confirm_password_var.set("")
                rol_var.set((u["rol"] or "operador").lower())
                activo_var.set(u["activo"] == 1)
                empleado_var.set(emp_rev.get(u["id_empleado"], "Sin asignar"))

        def save_user():
            uname = username_var.get().strip()
            raw_pwd = password_var.get()
            confirm_pwd = confirm_password_var.get()
            rol = (rol_var.get() or "operador").strip().lower()
            act = 1 if activo_var.get() else 0
            eid = emp_map.get(empleado_var.get(), None)
            if not uname or rol not in ("admin", "operador"):
                messagebox.showwarning("Validación", "Verifica el usuario y el rol.")
                return
            if selected_id["value"] is None:
                if not raw_pwd:
                    messagebox.showwarning("Validación", "Ingresa una contraseña para el nuevo usuario.")
                    return
                if raw_pwd != confirm_pwd:
                    messagebox.showwarning("Validación", "Las contraseñas no coinciden.")
                    return
                phash, salt = hash_password(raw_pwd)
                ok, res = self.db.call_procedure("sp_crear_usuario", (uname, phash, salt, rol, eid))
                if not ok:
                    messagebox.showerror("Error", f"No se pudo crear el usuario:\n{res}")
                    return
                messagebox.showinfo("Éxito", "Usuario creado.")
                clear_form()
            else:
                uid = selected_id["value"]
                if raw_pwd or confirm_pwd:
                    if raw_pwd != confirm_pwd:
                        messagebox.showwarning("Validación", "Las contraseñas no coinciden.")
                        return
                    phash, salt = hash_password(raw_pwd)
                else:
                    phash, salt = None, None
                ok, res = self.db.call_procedure(
                    "sp_actualizar_usuario",
                    (uid, rol, eid, phash, salt),
                )
                if not ok:
                    messagebox.showerror("Error", f"No se pudo actualizar el usuario:\n{res}")
                    return
                if uid in users_by_id and int(users_by_id[uid]["activo"]) != act:
                    ok_st, res_st = self.db.call_procedure("sp_cambiar_estado_usuario", (uid, act))
                    if not ok_st:
                        messagebox.showerror("Error", f"Usuario actualizado, pero falló cambiar estado:\n{res_st}")
                        refresh_users()
                        return
                messagebox.showinfo("Éxito", "Usuario actualizado.")
                password_var.set("")
                confirm_password_var.set("")
            refresh_users()

        empleado_combo.bind("<<ComboboxSelected>>", on_empleado_change)
        ttk.Button(form, text="Limpiar", style="Secondary.TButton", command=clear_form).pack(fill="x", pady=(0, 6))
        ttk.Button(form, text="Guardar", style="Primary.TButton", command=save_user).pack(fill="x")
        tree.bind("<<TreeviewSelect>>", on_select)
        tab.refresh_users = refresh_users
        refresh_users()
        return tab