from models.checkin_checkout_model import CheckinCheckoutModel
from views.gui.checkin_checkout_view import CheckinCheckoutView
from utils.validators import validate_required, validate_numeric, validate_datetime_parts

TREE_KEYS = [
    "id_checkin_checkout",
    "fecha_hora_llegada_real",
    "fecha_hora_salida_real",
    "forma_pago",
    "deposito_garantia",
    "observaciones",
    "id_reserva",
    "id_habitacion",
    "id_empleado",
]

FULL_KEYS = [
    "id_checkin_checkout",
    "fecha_hora_llegada_real",
    "fecha_hora_salida_real",
    "forma_pago",
    "deposito_garantia",
    "observaciones",
    "id_reserva",
    "id_habitacion",
    "id_empleado",
]


class CheckinCheckoutController:

    def __init__(self, db, view: CheckinCheckoutView | None = None):
        self.model = CheckinCheckoutModel(db)
        self.view = view if view is not None else CheckinCheckoutView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de check-in / check-out...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)
        ok_datos, payload = self._validar_y_preparar_datos(data)
        if not ok_datos:
            return

        success, result = self.model.insert(*payload)

        if success:
            self.view.mostrar_mensaje("Registro de check-in / check-out guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_checkin_checkout("actualizar")
        ok, cc_id = validate_numeric(raw_id)
        if not ok or cc_id is None:
            self.view.mostrar_error("Ingresa un id_checkin_checkout válido.")
            return

        ok_get, encontrado = self.model.get_by_id(cc_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el registro: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Registro de check-in / check-out no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)
        ok_datos, payload = self._validar_y_preparar_datos(data)
        if not ok_datos:
            return

        success, result = self.model.update(cc_id, *payload)

        if success:
            self.view.mostrar_mensaje("Registro de check-in / check-out actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_checkin_checkout("eliminar")
        ok, cc_id = validate_numeric(raw_id)
        if not ok or cc_id is None:
            self.view.mostrar_error("Ingresa un id_checkin_checkout válido.")
            return

        if not self.view.confirmar_eliminacion(cc_id):
            return

        success, result = self.model.delete(cc_id)
        if success:
            self.view.mostrar_mensaje("Registro de check-in / check-out eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_checkin_checkout("consultar")
        ok, cc_id = validate_numeric(raw_id)
        if not ok or cc_id is None:
            self.view.mostrar_error("Ingresa un id_checkin_checkout válido.")
            return

        success, result = self.model.get_by_id(cc_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar registro: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Registro de check-in / check-out no encontrado.")
            return

        registro_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_checkin_checkout"):
            self.view.mostrar_detalle_checkin_checkout(registro_dict)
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

    def _validar_y_preparar_datos(self, data: dict):
        ok_lleg, fecha_hora_llegada_real = validate_datetime_parts(
            data.get("fecha_llegada_real"),
            data.get("hora_llegada_real"),
            required=True,
        )
        if not ok_lleg:
            self.view.mostrar_error(fecha_hora_llegada_real)
            return False, None

        ok_sal, fecha_hora_salida_real = validate_datetime_parts(
            data.get("fecha_salida_real"),
            data.get("hora_salida_real"),
            required=False,
        )
        if not ok_sal:
            self.view.mostrar_error(fecha_hora_salida_real)
            return False, None

        if fecha_hora_salida_real is not None and fecha_hora_salida_real < fecha_hora_llegada_real:
            self.view.mostrar_error(
                "La fecha y hora de salida real no puede ser anterior a la llegada real."
            )
            return False, None

        if not validate_required(data.get("forma_pago")):
            self.view.mostrar_error("La forma de pago es obligatoria.")
            return False, None

        ok_dep, deposito_garantia = self._validar_decimal_requerido(
            data.get("deposito_garantia"), "depósito de garantía"
        )
        if not ok_dep:
            return False, None

        ok_res, id_reserva = self._validar_entero_requerido(
            data.get("id_reserva"), "ID Reserva"
        )
        if not ok_res:
            return False, None

        ok_hab, id_habitacion = self._validar_entero_requerido(
            data.get("id_habitacion"), "ID Habitación"
        )
        if not ok_hab:
            return False, None

        ok_emp, id_empleado = self._validar_entero_requerido(
            data.get("id_empleado"), "ID Empleado"
        )
        if not ok_emp:
            return False, None

        payload = (
            fecha_hora_llegada_real,
            fecha_hora_salida_real,
            data.get("forma_pago"),
            deposito_garantia,
            data.get("observaciones"),
            id_reserva,
            id_habitacion,
            id_empleado,
        )
        return True, payload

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