import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageOps, ImageTk

from models.database import DatabaseConnector
from utils.security import verify_password


class LoginWindow(tk.Toplevel):
    def __init__(self, parent: tk.Misc, db: DatabaseConnector, on_success):
        super().__init__(parent)
        self.withdraw()

        self.db = db
        self.on_success = on_success
        self._authenticated = False
        self._icon_ref = None
        self._logo_ref = None

        self.title("HotelPro — Iniciar Sesión")
        self.geometry("480x390")
        self.minsize(460, 380)
        self.configure(bg="#F1F5F9")

        self._setup_styles()
        self._set_icon()
        self._build_ui()
        self._center_window()

        self.deiconify()
        if hasattr(parent, "state") and parent.state() != "withdrawn":
            self.transient(parent)
        self.update_idletasks()
        try:
            self.grab_set()
        except tk.TclError:
            pass

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.lift()
        self.username_entry.focus_set()

    def _get_icon_path(self) -> str:
        return os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "assets",
            "images",
            "hotelpro.ico",
        )

    def _load_brand_logo(self, size: tuple[int, int] = (44, 44)):
        icon_path = self._get_icon_path()
        if os.path.exists(icon_path):
            try:
                img = Image.open(icon_path)
                img = ImageOps.fit(img, size, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self._logo_ref = photo
                return photo
            except Exception:
                pass
        return None

    def _setup_styles(self):
        style = ttk.Style(self)
        style.configure(
            "LoginCard.TEntry",
            fieldbackground="#F8FAFC",
            foreground="#0F172A",
            insertcolor="#2563EB",
            bordercolor="#CBD5E1",
            padding=7,
        )
        style.map(
            "LoginCard.TEntry",
            fieldbackground=[("focus", "#FFFFFF")],
            bordercolor=[("focus", "#2563EB")],
        )
        style.configure(
            "LoginShow.TCheckbutton",
            background="#FFFFFF",
            foreground="#475569",
            font=("Segoe UI", 9),
        )
        style.map(
            "LoginShow.TCheckbutton",
            background=[("active", "#FFFFFF")],
            foreground=[("active", "#0F172A")],
        )
        style.configure(
            "LoginPrimary.TButton",
            background="#2563EB",
            foreground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padding=(18, 7),
            borderwidth=0,
        )
        style.map(
            "LoginPrimary.TButton",
            background=[("active", "#1D4ED8")],
        )
        style.configure(
            "LoginSecondary.TButton",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Segoe UI", 9, "bold"),
            padding=(16, 7),
            borderwidth=0,
        )
        style.map(
            "LoginSecondary.TButton",
            background=[("active", "#CBD5E1")],
        )

    def _set_icon(self):
        icon_path = self._get_icon_path()
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass
            try:
                icon_img = ImageTk.PhotoImage(Image.open(icon_path))
                self.iconphoto(False, icon_img)
                self._icon_ref = icon_img
            except Exception:
                pass

    def _center_window(self):
        self.update_idletasks()
        w = max(self.winfo_width(), 480)
        h = max(self.winfo_height(), 390)
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        header = tk.Frame(self, bg="#0F172A", height=74)
        header.pack(fill="x")
        header.pack_propagate(False)

        logo_img = self._load_brand_logo((44, 44))
        if logo_img is not None:
            tk.Label(
                header,
                image=logo_img,
                bg="#0F172A",
            ).pack(side="left", padx=(20, 12))
        else:
            badge = tk.Frame(header, bg="#2563EB", padx=10, pady=6)
            badge.pack(side="left", padx=(20, 12))
            tk.Label(
                badge,
                text="HP",
                bg="#2563EB",
                fg="#FFFFFF",
                font=("Segoe UI", 12, "bold"),
            ).pack()

        title_box = tk.Frame(header, bg="#0F172A")
        title_box.pack(side="left", pady=12)
        tk.Label(
            title_box,
            text="HotelPro",
            bg="#0F172A",
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="Control de Acceso • Gestión Hotelera",
            bg="#0F172A",
            fg="#94A3B8",
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        card = tk.Frame(
            self,
            bg="#FFFFFF",
            padx=26,
            pady=22,
            highlightbackground="#CBD5E1",
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            card,
            text="Usuario",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(
            card,
            textvariable=self.username_var,
            style="LoginCard.TEntry",
            font=("Segoe UI", 10),
        )
        self.username_entry.pack(fill="x", pady=(5, 14))
        self.username_entry.bind("<Return>", lambda _e: self.password_entry.focus_set())

        tk.Label(
            card,
            text="Contraseña",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        pwd_row = tk.Frame(card, bg="#FFFFFF")
        pwd_row.pack(fill="x", pady=(5, 6))

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            pwd_row,
            textvariable=self.password_var,
            style="LoginCard.TEntry",
            show="•",
            font=("Segoe UI", 10),
        )
        self.password_entry.pack(side="left", fill="x", expand=True)
        self.password_entry.bind("<Return>", lambda _e: self._attempt_login())

        self.show_pwd_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            pwd_row,
            text="Mostrar",
            style="LoginShow.TCheckbutton",
            variable=self.show_pwd_var,
            command=self._toggle_password,
        ).pack(side="left", padx=(10, 0))

        self.status_lbl = tk.Label(
            card,
            text="",
            bg="#FFFFFF",
            fg="#DC2626",
            font=("Segoe UI", 8, "bold"),
            wraplength=380,
            justify="left",
        )
        self.status_lbl.pack(anchor="w", pady=(4, 14))

        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(fill="x", side="bottom")

        ttk.Button(
            btn_row,
            text="Salir",
            style="LoginSecondary.TButton",
            command=self._on_close,
        ).pack(side="right", padx=(10, 0))

        ttk.Button(
            btn_row,
            text="Ingresar",
            style="LoginPrimary.TButton",
            command=self._attempt_login,
        ).pack(side="right")

    def _toggle_password(self):
        self.password_entry.configure(show="" if self.show_pwd_var.get() else "•")

    def _set_error(self, message: str):
        self.status_lbl.configure(text=message)

    def _attempt_login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            self._set_error("Ingresa tu usuario y contraseña.")
            return

        ok, rows = self.db.call_procedure("sp_obtener_usuario_login", (username,))
        if not ok:
            messagebox.showerror("Error de Base de Datos", f"No se pudo consultar el usuario:\n{rows}")
            return

        if not rows:
            self._set_error("Usuario o contraseña incorrectos.")
            return

        # (id_usuario, username, password_hash, salt, rol, activo, id_empleado)
        id_usuario, db_username, stored_hash, stored_salt, rol, activo, id_empleado = rows[0]

        if not verify_password(password, stored_hash, stored_salt):
            self._set_error("Usuario o contraseña incorrectos.")
            return

        if int(activo or 0) != 1:
            self._set_error("Esta cuenta está desactivada. Contacta al administrador.")
            return

        user_data = {
            "id_usuario": id_usuario,
            "username": db_username,
            "rol": rol,
            "id_empleado": id_empleado,
        }
        self._authenticated = True
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
        self.on_success(user_data)

    def _on_close(self):
        if not self._authenticated:
            try:
                self.grab_release()
            except tk.TclError:
                pass
            root = self.winfo_toplevel()
            try:
                root.quit()
                root.destroy()
            except Exception:
                pass
            sys.exit(0)