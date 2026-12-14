from models.cliente_model import ClienteModel
from views.gui.cliente_view import ClienteView
from utils.validators import validate_required, validate_numeric

TREE_KEYS = [
    "id_cliente",
    "nombre",
    "apellido",
    "DNI",
    "telefono",
    "correo_electronico",
    "nivel_fidelizacion",
]

FULL_KEYS = [
    "id_cliente",
    "nombre",
    "apellido",
    "DNI",
    "nacionalidad",
    "fecha_nacimiento",
    "direccion",
    "telefono",
    "correo_electronico",
    "preferencias_especiales",
    "id_nivel_fidelizacion",
    "nivel_fidelizacion",
]


class ClienteController:

    def __init__(self, db, view: ClienteView | None = None):
        self.model = ClienteModel(db)
        self.view = view if view is not None else ClienteView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de clientes...")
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

        ok_nivel, id_nivel = self._validar_id_opcional(
            data.get("id_nivel_fidelizacion"),
            "ID Nivel fidelización",
        )
        if not ok_nivel:
            return

        preferencias = data.get("preferencias_especiales") or None

        success, result = self.model.insert(
            data.get("nombre"),
            data.get("apellido"),
            data.get("DNI"),
            data.get("nacionalidad") or None,
            data.get("fecha_nacimiento") or None,
            data.get("direccion") or None,
            data.get("telefono") or None,
            data.get("correo_electronico"),
            preferencias,
            id_nivel,
        )

        if success:
            self.view.mostrar_mensaje("Cliente guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_cliente("actualizar")
        ok, cliente_id = validate_numeric(raw_id)
        if not ok or cliente_id is None:
            self.view.mostrar_error("Ingresa un id_cliente válido.")
            return

        ok_get, encontrado = self.model.get_by_id(cliente_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el cliente: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Cliente no encontrado.")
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

        ok_nivel, id_nivel = self._validar_id_opcional(
            data.get("id_nivel_fidelizacion"),
            "ID Nivel fidelización",
        )
        if not ok_nivel:
            return

        preferencias = data.get("preferencias_especiales") or None

        success, result = self.model.update(
            cliente_id,
            data.get("nombre"),
            data.get("apellido"),
            data.get("DNI"),
            data.get("nacionalidad") or None,
            data.get("fecha_nacimiento") or None,
            data.get("direccion") or None,
            data.get("telefono") or None,
            data.get("correo_electronico"),
            preferencias,
            id_nivel,
        )

        if success:
            self.view.mostrar_mensaje("Cliente actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_cliente("eliminar")
        ok, cliente_id = validate_numeric(raw_id)
        if not ok or cliente_id is None:
            self.view.mostrar_error("Ingresa un id_cliente válido.")
            return

        if not self.view.confirmar_eliminacion(cliente_id):
            return

        success, result = self.model.delete(cliente_id)
        if success:
            self.view.mostrar_mensaje("Cliente eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_cliente("consultar")
        ok, cliente_id = validate_numeric(raw_id)
        if not ok or cliente_id is None:
            self.view.mostrar_error("Ingresa un id_cliente válido.")
            return

        success, result = self.model.get_by_id(cliente_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar cliente: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Cliente no encontrado.")
            return

        cliente_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_cliente"):
            self.view.mostrar_detalle_cliente(cliente_dict)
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

    def _validar_id_opcional(self, valor, etiqueta: str):
        if valor is None or str(valor).strip() == "":
            return True, None
        ok, num = validate_numeric(valor)
        if not ok or num is None:
            self.view.mostrar_error(f"Ingresa un {etiqueta} válido o déjalo vacío.")
            return False, None
        return True, num