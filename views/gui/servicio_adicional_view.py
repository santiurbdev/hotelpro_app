import tkinter as tk
from tkinter import ttk, messagebox
from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.servicio_adicional_model import ServicioAdicionalModel


class ServicioAdicionalView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "nombre_servicio", "label": "Nombre", "type": "entry"},
            {"name": "descripcion", "label": "Descripción", "type": "entry"},
            {"name": "horario_disponibilidad", "label": "Horario", "type": "entry"},
            {"name": "precio", "label": "Precio", "type": "entry"},
            {"name": "duracion_tipica", "label": "Duración", "type": "entry"},
            {"name": "capacidad_maxima", "label": "Capacidad Máx.", "type": "entry"},
        ]
        cols = [
            ("id_servicio_adicional", "ID", 45),
            ("nombre_servicio", "Nombre", 150),
            ("descripcion", "Descripción", 200),
            ("horario_disponibilidad", "Horario", 120),
            ("precio", "Precio", 90),
            ("duracion_tipica", "Duración", 90),
            ("capacidad_maxima", "Capacidad", 80),
        ]
        super().__init__(
            parent,
            "servicio_adicional",
            BaseGuiController(ServicioAdicionalModel(db)),
            fields,
            cols,
            db,
            user_role=role,
        )

        self.db = db
        self.after(50, self._agregar_boton_maestro_detalle)

    def _agregar_boton_maestro_detalle(self):
        def _buscar_boton_limpiar(contenedor):
            for widget in contenedor.winfo_children():
                if isinstance(widget, (tk.Button, ttk.Button)):
                    if str(widget.cget("text")).strip() == "Limpiar":
                        return widget
                res = _buscar_boton_limpiar(widget)
                if res:
                    return res
            return None

        boton_limpiar = _buscar_boton_limpiar(self)
        if boton_limpiar:
            contenedor = boton_limpiar.master

            boton_md = ttk.Button(
                contenedor,
                text="📝 Nueva Factura",
                style="Primary.TButton",
                command=self._abrir_ventana_md
            )

            if boton_limpiar.winfo_manager() == "grid":
                info = boton_limpiar.grid_info()
                fila = int(info["row"])
                columna = int(info["column"]) + 1
                boton_md.grid(row=fila, column=columna, padx=(6, 0), pady=info["pady"])
            else:
                boton_md.pack(side="left", padx=(6, 0))

    def _abrir_ventana_md(self):
        from controllers.consumo_maestro_detalle_controller import ConsumoMaestroDetalleController
        from views.gui.consumo_maestro_detalle_view import ConsumoMaestroDetalleView

        try:
            controller = ConsumoMaestroDetalleController(self.db)
            app_principal = self.winfo_toplevel()
            modo_oscuro = getattr(app_principal, "dark_mode", False)

            ventana = ConsumoMaestroDetalleView(
                parent=app_principal,
                model=controller.model,
                modo_oscuro=modo_oscuro
            )
            app_principal.wait_window(ventana)
            self.load_data()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la ventana Maestro-Detalle:\n{e}")