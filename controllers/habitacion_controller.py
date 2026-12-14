from models.habitacion_model import HabitacionModel
from views.gui.habitacion_view import HabitacionView
from utils.validators import validate_required, validate_numeric

TREE_KEYS = [
    "id_habitacion",
    "numero_habitacion",
    "piso",
    "orientacion",
    "estado_actual",
    "caracteristicas_especiales",
    "tarifa_base",
    "id_hotel",
    "id_tipo_habitacion",
]

FULL_KEYS = [
    "id_habitacion",
    "numero_habitacion",
    "piso",
    "orientacion",
    "estado_actual",
    "caracteristicas_especiales",
    "tarifa_base",
    "id_hotel",
    "id_tipo_habitacion",
]


class HabitacionController:

    def __init__(self, db, view: HabitacionView | None = None):
        self.model = HabitacionModel(db)
        self.view = view if view is not None else HabitacionView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de habitaciones...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)

        if not validate_required(data.get("numero_habitacion")):
            self.view.mostrar_error("El número de habitación es obligatorio.")
            return

        ok_piso, piso = self._validar_entero_requerido(data.get("piso"), "piso")
        if not ok_piso:
            return

        if not validate_required(data.get("estado_actual")):
            self.view.mostrar_error("El estado actual es obligatorio.")
            return

        ok_tarifa, tarifa_base = self._validar_decimal_requerido(
            data.get("tarifa_base"), "tarifa base"
        )
        if not ok_tarifa:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        ok_tipo, id_tipo_habitacion = self._validar_entero_requerido(
            data.get("id_tipo_habitacion"), "ID Tipo Habitación"
        )
        if not ok_tipo:
            return

        success, result = self.model.insert(
            data.get("numero_habitacion"),
            piso,
            data.get("orientacion"),
            data.get("estado_actual"),
            data.get("caracteristicas_especiales"),
            tarifa_base,
            id_hotel,
            id_tipo_habitacion,
        )

        if success:
            self.view.mostrar_mensaje("Habitación guardada correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_habitacion("actualizar")
        ok, habitacion_id = validate_numeric(raw_id)
        if not ok or habitacion_id is None:
            self.view.mostrar_error("Ingresa un id_habitacion válido.")
            return

        ok_get, encontrado = self.model.get_by_id(habitacion_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar la habitación: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Habitación no encontrada.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)

        if not validate_required(data.get("numero_habitacion")):
            self.view.mostrar_error("El número de habitación es obligatorio.")
            return

        ok_piso, piso = self._validar_entero_requerido(data.get("piso"), "piso")
        if not ok_piso:
            return

        if not validate_required(data.get("estado_actual")):
            self.view.mostrar_error("El estado actual es obligatorio.")
            return

        ok_tarifa, tarifa_base = self._validar_decimal_requerido(
            data.get("tarifa_base"), "tarifa base"
        )
        if not ok_tarifa:
            return

        ok_hotel, id_hotel = self._validar_entero_requerido(
            data.get("id_hotel"), "ID Hotel"
        )
        if not ok_hotel:
            return

        ok_tipo, id_tipo_habitacion = self._validar_entero_requerido(
            data.get("id_tipo_habitacion"), "ID Tipo Habitación"
        )
        if not ok_tipo:
            return

        success, result = self.model.update(
            habitacion_id,
            data.get("numero_habitacion"),
            piso,
            data.get("orientacion"),
            data.get("estado_actual"),
            data.get("caracteristicas_especiales"),
            tarifa_base,
            id_hotel,
            id_tipo_habitacion,
        )

        if success:
            self.view.mostrar_mensaje("Habitación actualizada.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_habitacion("eliminar")
        ok, habitacion_id = validate_numeric(raw_id)
        if not ok or habitacion_id is None:
            self.view.mostrar_error("Ingresa un id_habitacion válido.")
            return

        if not self.view.confirmar_eliminacion(habitacion_id):
            return

        success, result = self.model.delete(habitacion_id)
        if success:
            self.view.mostrar_mensaje("Habitación eliminada.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_habitacion("consultar")
        ok, habitacion_id = validate_numeric(raw_id)
        if not ok or habitacion_id is None:
            self.view.mostrar_error("Ingresa un id_habitacion válido.")
            return

        success, result = self.model.get_by_id(habitacion_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar habitación: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Habitación no encontrada.")
            return

        habitacion_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_habitacion"):
            self.view.mostrar_detalle_habitacion(habitacion_dict)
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