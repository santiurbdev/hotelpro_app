import json
import os
import shutil
import tkinter as tk
import uuid
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageOps, ImageTk
from tkcalendar import DateEntry


IMAGE_MAP_PATH = os.path.join("assets", "images", "image_map.json")
IMAGES_DIR = os.path.join("assets", "images")


def _load_image_map() -> dict:
    if os.path.exists(IMAGE_MAP_PATH):
        try:
            with open(IMAGE_MAP_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save_image_map(data: dict) -> None:
    os.makedirs(IMAGES_DIR, exist_ok=True)
    with open(IMAGE_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class BaseCrudTab(ttk.Frame):
    """Pestaña CRUD reutilizable con formulario, Treeview, búsqueda, Combobox FK e imagen opcional."""

    def __init__(
        self,
        parent,
        table_name: str,
        controller,
        fields: list[dict],
        columns: list[tuple[str, str, int]],
        db,
        has_image: bool = False,
        user_role: str = "admin",
    ):
        """
        fields: lista de dicts con:
- name: str (clave)
- label: str (etiqueta)
- type: 'entry' | 'combobox' | 'date' | 'datetime' | 'time'
- fk_query: str (SQL SELECT id, nombre FROM ... para combobox)
- default: str (opcional)
        columns: lista de (col_id, heading, width) para el Treeview.
        user_role: rol activo ('admin' | 'operador'). Solo 'admin' puede eliminar.
        """
        super().__init__(parent, padding=10)
        self.table_name = table_name
        self.controller = controller
        self.fields = fields
        self.columns = columns
        self.db = db
        self.has_image = has_image
        self.user_role = (user_role or "operador").strip().lower()

        self.selected_id = None
        self.widgets = {}
        self.fk_maps = {}  # field_name -> {display_text: id}
        self.fk_reverse_maps = {}  # field_name -> {id: display_text}
        self.current_image_rel_path = None
        self._photo_ref = None

        self._build_ui()
        self.apply_role_permissions(self.user_role)
        self.load_fk_options()
        self.load_data()

    def apply_role_permissions(self, role: str):
        self.user_role = (role or "operador").strip().lower()
        can_delete = self.user_role == "admin"
        if hasattr(self, "delete_btn"):
            self.delete_btn.configure(state="normal" if can_delete else "disabled")

    def _build_ui(self):
        # Contenedor superior: Formulario + (opcional) Imagen
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", pady=(0, 8))

        form_frame = ttk.LabelFrame(top_frame, text="Datos del Registro", padding=10)
        form_frame.pack(side="left", fill="both", expand=True)

        for idx, field in enumerate(self.fields):
            row = idx // 2
            col = (idx % 2) * 2
            ttk.Label(form_frame, text=f"{field['label']}:").grid(
                row=row, column=col, sticky="w", padx=(0, 6), pady=4
            )
            ftype = field.get("type", "entry")
            if ftype == "combobox":
                widget = ttk.Combobox(form_frame, state="readonly", width=26)
                widget.grid(row=row, column=col + 1, sticky="ew", padx=(0, 14), pady=4)
            elif ftype == "date":
                widget = DateEntry(form_frame, date_pattern="yyyy-mm-dd", width=25)
                widget.grid(row=row, column=col + 1, sticky="ew", padx=(0, 14), pady=4)
            elif ftype == "datetime":
                dt_frame = ttk.Frame(form_frame)
                dt_frame.grid(row=row, column=col + 1, sticky="ew", padx=(0, 14), pady=4)
                de = DateEntry(dt_frame, date_pattern="yyyy-mm-dd", width=12)
                de.pack(side="left", padx=(0, 6))
                hh = ttk.Spinbox(dt_frame, from_=0, to=23, width=3, format="%02.0f", wrap=True)
                hh.set("12")
                hh.pack(side="left")
                ttk.Label(dt_frame, text=":").pack(side="left", padx=2)
                mm = ttk.Spinbox(dt_frame, from_=0, to=59, width=3, format="%02.0f", wrap=True)
                mm.set("00")
                mm.pack(side="left")
                widget = {"date": de, "hour": hh, "minute": mm}
            elif ftype == "time":
                t_frame = ttk.Frame(form_frame)
                t_frame.grid(row=row, column=col + 1, sticky="ew", padx=(0, 14), pady=4)
                default_t = field.get("default", "12:00:00").split(":")
                hh = ttk.Spinbox(t_frame, from_=0, to=23, width=4, format="%02.0f", wrap=True)
                hh.set(default_t[0].zfill(2) if len(default_t) > 0 else "12")
                hh.pack(side="left")
                ttk.Label(t_frame, text=":").pack(side="left", padx=2)
                mm = ttk.Spinbox(t_frame, from_=0, to=59, width=4, format="%02.0f", wrap=True)
                mm.set(default_t[1].zfill(2) if len(default_t) > 1 else "00")
                mm.pack(side="left")
                widget = {"hour": hh, "minute": mm}
            else:
                widget = ttk.Entry(form_frame, width=28)
                if "default" in field:
                    widget.insert(0, field["default"])
                widget.grid(row=row, column=col + 1, sticky="ew", padx=(0, 14), pady=4)
            self.widgets[field["name"]] = widget

        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(3, weight=1)

        if self.has_image:
            img_frame = ttk.LabelFrame(top_frame, text="Imagen", padding=8)
            img_frame.pack(side="right", fill="y", padx=(10, 0))

            self.img_box = tk.Frame(img_frame, width=160, height=160, bg="#E2E8F0", relief="groove", bd=1)
            self.img_box.pack(pady=(0, 8))
            self.img_box.pack_propagate(False)

            self.img_label = ttk.Label(self.img_box, text="Sin imagen", anchor="center")
            self.img_label.pack(fill="both", expand=True)

            ttk.Button(
                img_frame, text="Seleccionar Imagen", command=self._select_image
            ).pack(fill="x")

        # Barra de botones y búsqueda
        action_frame = ttk.Frame(self)
        action_frame.pack(fill="x", pady=8)

        ttk.Button(
            action_frame, text="Crear", style="Primary.TButton", command=self.create_record
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            action_frame, text="Actualizar", style="Secondary.TButton", command=self.update_record
        ).pack(side="left", padx=6)
        self.delete_btn = ttk.Button(
            action_frame, text="Eliminar", style="Danger.TButton", command=self.delete_record
        )
        self.delete_btn.pack(side="left", padx=6)
        ttk.Button(
            action_frame, text="Limpiar", style="Secondary.TButton", command=self.clear_form
        ).pack(side="left", padx=6)

        # Búsqueda por ID (GetById) o texto
        ttk.Button(
            action_frame, text="Mostrar Todos", style="Secondary.TButton", command=self.load_data
        ).pack(side="right", padx=(6, 0))
        ttk.Button(
            action_frame, text="Buscar", style="Primary.TButton", command=self.search_record
        ).pack(side="right", padx=6)
        self.search_var = tk.StringVar()
        ttk.Entry(action_frame, textvariable=self.search_var, width=22).pack(
            side="right", padx=5
        )
        ttk.Label(action_frame, text="Buscar (ID o texto):").pack(side="right")

        # Treeview
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill="both", expand=True)

        col_ids = [c[0] for c in self.columns]
        self.tree = ttk.Treeview(
            tree_frame, columns=col_ids, show="headings", selectmode="browse"
        )
        for col_id, heading, width in self.columns:
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width, anchor="w")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.tree.tag_configure("even", background="#FFFFFF", foreground="#1E293B")
        self.tree.tag_configure("odd", background="#F1F5F9", foreground="#1E293B")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def load_fk_options(self):
        for field in self.fields:
            if field.get("type") != "combobox" or not field.get("fk_query"):
                continue
            ok, res = self._run_select(field["fk_query"])
            mapping = {}
            rev_mapping = {}
            values = []
            if ok and res:
                for row in res:
                    fk_id, fk_label = row[0], str(row[1])
                    display = f"{fk_label} (ID: {fk_id})"
                    mapping[display] = fk_id
                    rev_mapping[str(fk_id)] = display
                    values.append(display)
            self.fk_maps[field["name"]] = mapping
            self.fk_reverse_maps[field["name"]] = rev_mapping
            self.widgets[field["name"]]["values"] = values

    def _run_select(self, query: str):
        try:
            ok, err = self.db.connect()
            if not ok:
                return False, err
            cursor = self.db.connection.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            cursor.close()
            return True, rows
        except Exception as e:
            return False, str(e)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        ok, rows = self.controller.get_all()
        if not ok:
            messagebox.showerror("Error", f"No se pudieron cargar los datos:\n{rows}")
            return
        for idx, row in enumerate(rows):
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree.insert("", "end", values=row, tags=(tag,))

    def search_record(self):
        term = self.search_var.get().strip()
        if not term:
            self.load_data()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        if term.isdigit():
            ok, rows = self.controller.get_by_id(int(term))
            if not ok:
                messagebox.showerror("Error", f"Error al buscar:\n{rows}")
                return
            for idx, row in enumerate(rows):
                tag = "even" if idx % 2 == 0 else "odd"
                self.tree.insert("", "end", values=row, tags=(tag,))
        else:
            ok, rows = self.controller.get_all()
            if not ok:
                messagebox.showerror("Error", f"Error al buscar:\n{rows}")
                return
            term_low = term.lower()
            idx = 0
            for row in rows:
                if any(term_low in str(val).lower() for val in row if val is not None):
                    tag = "even" if idx % 2 == 0 else "odd"
                    self.tree.insert("", "end", values=row, tags=(tag,))
                    idx += 1

    def _get_form_values(self) -> list:
        values = []
        for field in self.fields:
            name = field["name"]
            widget = self.widgets[name]
            ftype = field.get("type", "entry")
            if ftype == "combobox":
                val = widget.get().strip()
                fk_id = self.fk_maps.get(name, {}).get(val)
                values.append(fk_id)
            elif ftype == "date":
                values.append(widget.get_date().strftime("%Y-%m-%d"))
            elif ftype == "datetime":
                d_str = widget["date"].get_date().strftime("%Y-%m-%d")
                h_str = widget["hour"].get().strip().zfill(2)
                m_str = widget["minute"].get().strip().zfill(2)
                values.append(f"{d_str} {h_str}:{m_str}:00")
            elif ftype == "time":
                h_str = widget["hour"].get().strip().zfill(2)
                m_str = widget["minute"].get().strip().zfill(2)
                values.append(f"{h_str}:{m_str}:00")
            else:
                val = widget.get().strip()
                values.append(val if val != "" else None)
        return values

    def _on_tree_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        row_values = self.tree.item(sel[0], "values")
        if not row_values:
            return
        self.selected_id = int(row_values[0])

        for idx, field in enumerate(self.fields):
            col_idx = idx + 1  # Asumiendo columna 0 es el ID
            if col_idx >= len(row_values):
                break
            raw_val = row_values[col_idx]
            name = field["name"]
            widget = self.widgets[name]
            ftype = field.get("type", "entry")
            if ftype == "combobox":
                display = self.fk_reverse_maps.get(name, {}).get(str(raw_val), "")
                widget.set(display)
            elif ftype == "date":
                if raw_val is not None and str(raw_val) != "None":
                    try:
                        widget.set_date(str(raw_val)[:10])
                    except Exception:
                        pass
            elif ftype == "datetime":
                if raw_val is not None and str(raw_val) != "None":
                    s = str(raw_val).strip()
                    parts = s.split(" ")
                    try:
                        widget["date"].set_date(parts[0][:10])
                    except Exception:
                        pass
                    if len(parts) > 1 and ":" in parts[1]:
                        t_parts = parts[1].split(":")
                        widget["hour"].set(t_parts[0].zfill(2))
                        widget["minute"].set(t_parts[1].zfill(2))
            elif ftype == "time":
                if raw_val is not None and str(raw_val) != "None":
                    t_parts = str(raw_val).strip().split(":")
                    if len(t_parts) >= 2:
                        widget["hour"].set(t_parts[0].zfill(2))
                        widget["minute"].set(t_parts[1].zfill(2))
            else:
                widget.delete(0, tk.END)
                if raw_val is not None and str(raw_val) != "None":
                    widget.insert(0, str(raw_val))

        if self.has_image:
            img_map = _load_image_map()
            rel_path = img_map.get(f"{self.table_name}:{self.selected_id}")
            self.current_image_rel_path = rel_path
            self._show_image_preview(rel_path)

    def _select_image(self):
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp")],
        )
        if not file_path:
            return
        os.makedirs(IMAGES_DIR, exist_ok=True)
        ext = os.path.splitext(file_path)[1].lower()
        unique_name = f"{uuid.uuid4().hex}{ext}"
        dest_path = os.path.join(IMAGES_DIR, unique_name)
        try:
            shutil.copy2(file_path, dest_path)
            rel_path = os.path.join("assets", "images", unique_name).replace("\\", "/")
            self.current_image_rel_path = rel_path
            self._show_image_preview(rel_path)
            if self.selected_id is not None:
                img_map = _load_image_map()
                img_map[f"{self.table_name}:{self.selected_id}"] = rel_path
                _save_image_map(img_map)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo copiar la imagen:\n{e}")

    def _show_image_preview(self, rel_path: str | None):
        if not rel_path or not os.path.exists(rel_path):
            self.img_label.configure(image="", text="Sin imagen")
            self._photo_ref = None
            return
        try:
            img = Image.open(rel_path)
            img = ImageOps.fit(img, (160, 160), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self._photo_ref = photo
            self.img_label.configure(image=photo, text="")
        except Exception:
            self.img_label.configure(image="", text="Sin imagen")
            self._photo_ref = None

    def create_record(self):
        vals = self._get_form_values()
        ok, res = self.controller.create(*vals)
        if not ok:
            messagebox.showerror("Error al crear", str(res))
            return
        messagebox.showinfo("Éxito", "Registro creado correctamente.")
        self.clear_form()
        self.load_data()

    def update_record(self):
        if self.selected_id is None:
            messagebox.showwarning("Atención", "Selecciona un registro de la tabla.")
            return
        vals = self._get_form_values()
        ok, res = self.controller.update(self.selected_id, *vals)
        if not ok:
            messagebox.showerror("Error al actualizar", str(res))
            return
        if self.has_image and self.current_image_rel_path:
            img_map = _load_image_map()
            img_map[f"{self.table_name}:{self.selected_id}"] = self.current_image_rel_path
            _save_image_map(img_map)
        messagebox.showinfo("Éxito", "Registro actualizado correctamente.")
        self.clear_form()
        self.load_data()

    def delete_record(self):
        if self.user_role != "admin":
            messagebox.showwarning(
                "Permiso denegado",
                "Solo los usuarios con rol 'admin' pueden eliminar registros.",
            )
            return
        if self.selected_id is None:
            messagebox.showwarning("Atención", "Selecciona un registro para eliminar.")
            return
        confirm = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Seguro que deseas eliminar el registro ID {self.selected_id}?",
        )
        if not confirm:
            return
        ok, res = self.controller.delete(self.selected_id)
        if not ok:
            messagebox.showerror("Error al eliminar", str(res))
            return
        messagebox.showinfo("Éxito", "Registro eliminado correctamente.")
        self.clear_form()
        self.load_data()

    def set_theme(self, dark: bool):
        if dark:
            self.tree.tag_configure("even", background="#1E293B", foreground="#F8FAFC")
            self.tree.tag_configure("odd", background="#0F172A", foreground="#F8FAFC")
            if hasattr(self, "img_box"):
                self.img_box.configure(bg="#1E293B")
            cal_cfg = {
                "background": "#1E293B",
                "foreground": "#F8FAFC",
                "headersbackground": "#0F172A",
                "headersforeground": "#F8FAFC",
                "normalbackground": "#162032",
                "normalforeground": "#F8FAFC",
                "weekendbackground": "#1E293B",
                "weekendforeground": "#94A3B8",
                "othermonthbackground": "#0B1120",
                "othermonthforeground": "#475569",
                "selectbackground": "#2563EB",
                "selectforeground": "#FFFFFF",
            }
        else:
            self.tree.tag_configure("even", background="#FFFFFF", foreground="#1E293B")
            self.tree.tag_configure("odd", background="#F1F5F9", foreground="#1E293B")
            if hasattr(self, "img_box"):
                self.img_box.configure(bg="#E2E8F0")
            cal_cfg = {
                "background": "#2563EB",
                "foreground": "#FFFFFF",
                "headersbackground": "#E2E8F0",
                "headersforeground": "#1E293B",
                "normalbackground": "#FFFFFF",
                "normalforeground": "#1E293B",
                "weekendbackground": "#F1F5F9",
                "weekendforeground": "#64748B",
                "othermonthbackground": "#F8FAFC",
                "othermonthforeground": "#94A3B8",
                "selectbackground": "#2563EB",
                "selectforeground": "#FFFFFF",
            }

        for field in self.fields:
            ftype = field.get("type", "entry")
            widget = self.widgets.get(field["name"])
            if ftype == "date" and widget is not None:
                widget.configure(**cal_cfg)
            elif ftype == "datetime" and isinstance(widget, dict):
                widget["date"].configure(**cal_cfg)

    def clear_form(self):
        self.selected_id = None
        self.current_image_rel_path = None
        for field in self.fields:
            widget = self.widgets[field["name"]]
            ftype = field.get("type", "entry")
            if ftype == "combobox":
                widget.set("")
            elif ftype == "date":
                pass
            elif ftype == "datetime":
                widget["hour"].set("12")
                widget["minute"].set("00")
            elif ftype == "time":
                default_t = field.get("default", "12:00:00").split(":")
                widget["hour"].set(default_t[0].zfill(2) if len(default_t) > 0 else "12")
                widget["minute"].set(default_t[1].zfill(2) if len(default_t) > 1 else "00")
            else:
                widget.delete(0, tk.END)
                if "default" in field:
                    widget.insert(0, field["default"])
        if self.has_image:
            self._show_image_preview(None)