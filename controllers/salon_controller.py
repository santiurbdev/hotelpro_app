from models.salon_model import SalonModel
from views.gui.salon_view import SalonView
from utils.validators import validate_required, validate_numeric

TREE_KEYS = [
    "id_salon",
    "nombre_salon",
    "ubicacion_en_hotel",
    "capacidad_maxima",
    "tamano_m2",
    "id_hotel",
]

FULL_KEYS = [
    "id_salon",
    "nombre_salon",
    "ubicacion_en_hotel",
    "capacidad_maxima",
    "tamano_m2",
    "id_hotel",
]


class SalonController:

    def __init__(self, db, view: SalonView | None = None):
        self.model = SalonModel(db)
        self.view = view if view is not None else SalonView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de salones...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)

        if not validate_required(data.get("nombre_salon")):
            self.view.mostrar_error("El nombre del salón es obligatorio.")
            return

        if not validate_required(data.get("ubicacion_en_hotel")):
            self.view.mostrar_error("La ubicación en el hotel es obligatoria.")
            return

        ok_cap, capacidad = self._validar_entero_requerido(
            data.get("capacidad_maxima"), "capacidad máxima"
        )
        if not ok_cap:
            return

        ok_tam, tamano = self._validar_decimal_requerido(
            data.get("tamano_m2"), "tamaño en m2"
        )
        if not ok_tam:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        success, result = self.model.insert(
            data.get("nombre_salon"),
            data.get("ubicacion_en_hotel"),
            capacidad,
            tamano,
            id_hotel,
        )

        if success:
            self.view.mostrar_mensaje("Salón guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_salon("actualizar")
        ok, salon_id = validate_numeric(raw_id)
        if not ok or salon_id is None:
            self.view.mostrar_error("Ingresa un id_salon válido.")
            return

        ok_get, encontrado = self.model.get_by_id(salon_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el salón: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Salón no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)

        if not validate_required(data.get("nombre_salon")):
            self.view.mostrar_error("El nombre del salón es obligatorio.")
            return

        if not validate_required(data.get("ubicacion_en_hotel")):
            self.view.mostrar_error("La ubicación en el hotel es obligatoria.")
            return

        ok_cap, capacidad = self._validar_entero_requerido(
            data.get("capacidad_maxima"), "capacidad máxima"
        )
        if not ok_cap:
            return

        ok_tam, tamano = self._validar_decimal_requerido(
            data.get("tamano_m2"), "tamaño en m2"
        )
        if not ok_tam:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        success, result = self.model.update(
            salon_id,
            data.get("nombre_salon"),
            data.get("ubicacion_en_hotel"),
            capacidad,
            tamano,
            id_hotel,
        )

        if success:
            self.view.mostrar_mensaje("Salón actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_salon("eliminar")
        ok, salon_id = validate_numeric(raw_id)
        if not ok or salon_id is None:
            self.view.mostrar_error("Ingresa un id_salon válido.")
            return

        if not self.view.confirmar_eliminacion(salon_id):
            return

        success, result = self.model.delete(salon_id)
        if success:
            self.view.mostrar_mensaje("Salón eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_salon("consultar")
        ok, salon_id = validate_numeric(raw_id)
        if not ok or salon_id is None:
            self.view.mostrar_error("Ingresa un id_salon válido.")
            return

        success, result = self.model.get_by_id(salon_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar salón: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Salón no encontrado.")
            return

        salon_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_salon"):
            self.view.mostrar_detalle_salon(salon_dict)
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

    def _validar_decimal_requerido(self, valor, etiqueta: str):
        if valor is None or str(valor).strip() == "":
            self.view.mostrar_error(f"Ingresa un valor numérico válido para {etiqueta}.")
            return False, None
        try:
            limpio = str(valor).strip().replace(",", ".")
            num = float(limpio)
            return True, num
        except ValueError:
            self.view.mostrar_error(f"Ingresa un valor numérico válido para {etiqueta}.")
            return False, None