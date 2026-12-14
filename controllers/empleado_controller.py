from datetime import datetime
from models.empleado_model import EmpleadoModel
from views.gui.empleado_view import EmpleadoView
from utils.validators import validate_required, validate_numeric

TREE_KEYS = [
    "id_empleado",
    "nombre",
    "apellido",
    "DNI",
    "telefono",
    "correo_electronico",
    "cargo",
    "fecha_contratacion",
    "id_hotel",
]

FULL_KEYS = [
    "id_empleado",
    "nombre",
    "apellido",
    "DNI",
    "telefono",
    "correo_electronico",
    "cargo",
    "fecha_contratacion",
    "id_hotel",
]


class EmpleadoController:

    def __init__(self, db, view: EmpleadoView | None = None):
        self.model = EmpleadoModel(db)
        self.view = view if view is not None else EmpleadoView()

    def ejecutar(self):

        while True:
            opcion = self.view.mostrar_menu()

            if opcion == "1":
                self.cargar_lista()
                self.view.pausar()
            elif opcion == "2":
                self.buscar()
                self.view.pausar()
            elif opcion == "3":
                self.guardar()
                self.view.pausar()
            elif opcion == "4":
                self.actualizar()
                self.view.pausar()
            elif opcion == "5":
                self.eliminar()
                self.view.pausar()
            elif opcion == "0":
                self.view.mostrar_mensaje("Saliendo de gestión de empleados...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)

        if not validate_required(data.get("nombre")):
            self.view.mostrar_error("El nombre es obligatorio.")
            return

        if not validate_required(data.get("apellido")):
            self.view.mostrar_error("El apellido es obligatorio.")
            return

        if not validate_required(data.get("DNI")):
            self.view.mostrar_error("El DNI es obligatorio.")
            return

        if not validate_required(data.get("correo_electronico")):
            self.view.mostrar_error("El correo electrónico es obligatorio.")
            return

        if not validate_required(data.get("cargo")):
            self.view.mostrar_error("El cargo es obligatorio.")
            return

        ok_fecha, fecha_contratacion = self._validar_fecha(
            data.get("fecha_contratacion"), "fecha de contratación"
        )
        if not ok_fecha:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        success, result = self.model.insert(
            data.get("nombre"),
            data.get("apellido"),
            data.get("DNI"),
            data.get("telefono"),
            data.get("correo_electronico"),
            data.get("cargo"),
            fecha_contratacion,
            id_hotel,
        )

        if success:
            self.view.mostrar_mensaje("Empleado guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_empleado("actualizar")
        ok, empleado_id = validate_numeric(raw_id)
        if not ok or empleado_id is None:
            self.view.mostrar_error("Ingresa un id_empleado válido.")
            return

        ok_get, encontrado = self.model.get_by_id(empleado_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el empleado: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Empleado no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)

        if not validate_required(data.get("nombre")):
            self.view.mostrar_error("El nombre es obligatorio.")
            return

        if not validate_required(data.get("apellido")):
            self.view.mostrar_error("El apellido es obligatorio.")
            return

        if not validate_required(data.get("DNI")):
            self.view.mostrar_error("El DNI es obligatorio.")
            return

        if not validate_required(data.get("correo_electronico")):
            self.view.mostrar_error("El correo electrónico es obligatorio.")
            return

        if not validate_required(data.get("cargo")):
            self.view.mostrar_error("El cargo es obligatorio.")
            return

        ok_fecha, fecha_contratacion = self._validar_fecha(
            data.get("fecha_contratacion"), "fecha de contratación"
        )
        if not ok_fecha:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        success, result = self.model.update(
            empleado_id,
            data.get("nombre"),
            data.get("apellido"),
            data.get("DNI"),
            data.get("telefono"),
            data.get("correo_electronico"),
            data.get("cargo"),
            fecha_contratacion,
            id_hotel,
        )

        if success:
            self.view.mostrar_mensaje("Empleado actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_empleado("eliminar")
        ok, empleado_id = validate_numeric(raw_id)
        if not ok or empleado_id is None:
            self.view.mostrar_error("Ingresa un id_empleado válido.")
            return

        if not self.view.confirmar_eliminacion(empleado_id):
            return

        success, result = self.model.delete(empleado_id)
        if success:
            self.view.mostrar_mensaje("Empleado eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_empleado("consultar")
        ok, empleado_id = validate_numeric(raw_id)
        if not ok or empleado_id is None:
            self.view.mostrar_error("Ingresa un id_empleado válido.")
            return

        success, result = self.model.get_by_id(empleado_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar empleado: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Empleado no encontrado.")
            return

        empleado_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_empleado"):
            self.view.mostrar_detalle_empleado(empleado_dict)
        else:
            self.view.set_tree_data(result)

    def limpiar(self):
        if hasattr(self.view, "clear_form"):
            self.view.clear_form()

    def cargar_lista(self):
        success, result = self.model.get_all()
        if success:
            self.view.set_tree_data(result)
        else:
            self.view.mostrar_error(f"No se pudo cargar la lista: {result}")

    def on_select(self, event=None):
        values = self.view.get_selected_tree_values()
        if values:
            self.view.set_form_data(dict(zip(TREE_KEYS, values)))

    # ── Helpers internos ────────────────────────────────────────
    def _fila_a_diccionario(self, fila) -> dict:
        if len(fila) >= len(FULL_KEYS):
            return dict(zip(FULL_KEYS, fila))
        return dict(zip(TREE_KEYS, fila))

    def _validar_entero_requerido(self, valor, etiqueta: str):
        ok, num = validate_numeric(valor)
        if not ok or num is None:
            self.view.mostrar_error(f"Ingresa un valor numérico válido para {etiqueta}.")
            return False, None
        return True, int(num)

    def _validar_fecha(self, valor, etiqueta: str):
        if valor is None or str(valor).strip() == "":
            self.view.mostrar_error(f"La {etiqueta} es obligatoria (formato YYYY-MM-DD).")
            return False, None
        texto = str(valor).strip()
        try:
            fecha = datetime.strptime(texto, "%Y-%m-%d").date()
            return True, fecha.strftime("%Y-%m-%d")
        except ValueError:
            self.view.mostrar_error(f"Ingresa una {etiqueta} válida con formato YYYY-MM-DD.")
            return False, None