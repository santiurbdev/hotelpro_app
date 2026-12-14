from models.hotel_model import HotelModel
from views.gui.hotel_view import HotelView
from utils.validators import validate_required, validate_numeric

TREE_KEYS = [
    "id_hotel",
    "nombre",
    "categoria_estrellas",
    "telefono",
    "correo_electronico",
    "numero_total_habitaciones",
    "id_gerente",
]

FULL_KEYS = [
    "id_hotel",
    "nombre",
    "categoria_estrellas",
    "direccion",
    "telefono",
    "correo_electronico",
    "anio_inauguracion",
    "numero_total_habitaciones",
    "hora_checkin",
    "hora_checkout",
    "id_gerente",
]


class HotelController:

    def __init__(self, db, view: HotelView | None = None):
        self.model = HotelModel(db)
        self.view = view if view is not None else HotelView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de hoteles...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)

        if not validate_required(data.get("nombre")):
            self.view.mostrar_error("El nombre del hotel es obligatorio.")
            return

        if not validate_required(data.get("direccion")):
            self.view.mostrar_error("La dirección es obligatoria.")
            return

        if not validate_required(data.get("correo_electronico")):
            self.view.mostrar_error("El correo electrónico es obligatorio.")
            return

        if not validate_required(data.get("hora_checkin")) or not validate_required(data.get("hora_checkout")):
            self.view.mostrar_error("Las horas de check-in y check-out son obligatorias.")
            return

        ok_est, estrellas = self._validar_entero_requerido(
            data.get("categoria_estrellas"), "categoría de estrellas"
        )
        if not ok_est:
            return

        ok_anio, anio = self._validar_entero_requerido(
            data.get("anio_inauguracion"), "año de inauguración"
        )
        if not ok_anio:
            return

        ok_hab, total_hab = self._validar_entero_requerido(
            data.get("numero_total_habitaciones"), "número total de habitaciones"
        )
        if not ok_hab:
            return

        ok_ger, id_gerente = self._validar_id_opcional(
            data.get("id_gerente"),
            "ID Gerente",
        )
        if not ok_ger:
            return

        success, result = self.model.insert(
            data.get("nombre"),
            estrellas,
            data.get("direccion"),
            data.get("telefono") or None,
            data.get("correo_electronico"),
            anio,
            total_hab,
            data.get("hora_checkin"),
            data.get("hora_checkout"),
            id_gerente,
        )

        if success:
            self.view.mostrar_mensaje("Hotel guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_hotel("actualizar")
        ok, hotel_id = validate_numeric(raw_id)
        if not ok or hotel_id is None:
            self.view.mostrar_error("Ingresa un id_hotel válido.")
            return

        ok_get, encontrado = self.model.get_by_id(hotel_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el hotel: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Hotel no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)

        if not validate_required(data.get("nombre")):
            self.view.mostrar_error("El nombre del hotel es obligatorio.")
            return

        if not validate_required(data.get("direccion")):
            self.view.mostrar_error("La dirección es obligatoria.")
            return

        if not validate_required(data.get("correo_electronico")):
            self.view.mostrar_error("El correo electrónico es obligatorio.")
            return

        if not validate_required(data.get("hora_checkin")) or not validate_required(data.get("hora_checkout")):
            self.view.mostrar_error("Las horas de check-in y check-out son obligatorias.")
            return

        ok_est, estrellas = self._validar_entero_requerido(
            data.get("categoria_estrellas"), "categoría de estrellas"
        )
        if not ok_est:
            return

        ok_anio, anio = self._validar_entero_requerido(
            data.get("anio_inauguracion"), "año de inauguración"
        )
        if not ok_anio:
            return

        ok_hab, total_hab = self._validar_entero_requerido(
            data.get("numero_total_habitaciones"), "número total de habitaciones"
        )
        if not ok_hab:
            return

        ok_ger, id_gerente = self._validar_id_opcional(
            data.get("id_gerente"),
            "ID Gerente",
        )
        if not ok_ger:
            return

        success, result = self.model.update(
            hotel_id,
            data.get("nombre"),
            estrellas,
            data.get("direccion"),
            data.get("telefono") or None,
            data.get("correo_electronico"),
            anio,
            total_hab,
            data.get("hora_checkin"),
            data.get("hora_checkout"),
            id_gerente,
        )

        if success:
            self.view.mostrar_mensaje("Hotel actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_hotel("eliminar")
        ok, hotel_id = validate_numeric(raw_id)
        if not ok or hotel_id is None:
            self.view.mostrar_error("Ingresa un id_hotel válido.")
            return

        if not self.view.confirmar_eliminacion(hotel_id):
            return

        success, result = self.model.delete(hotel_id)
        if success:
            self.view.mostrar_mensaje("Hotel eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_hotel("consultar")
        ok, hotel_id = validate_numeric(raw_id)
        if not ok or hotel_id is None:
            self.view.mostrar_error("Ingresa un id_hotel válido.")
            return

        success, result = self.model.get_by_id(hotel_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar hotel: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Hotel no encontrado.")
            return

        hotel_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_hotel"):
            self.view.mostrar_detalle_hotel(hotel_dict)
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
        return True, num

    def _validar_id_opcional(self, valor, etiqueta: str):
        if valor is None or str(valor).strip() == "":
            return True, None
        ok, num = validate_numeric(valor)
        if not ok or num is None:
            self.view.mostrar_error(f"Ingresa un {etiqueta} válido o déjalo vacío.")
            return False, None
        return True, num