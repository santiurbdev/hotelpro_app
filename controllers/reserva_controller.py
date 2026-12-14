from datetime import datetime
from models.reserva_model import ReservaModel
from views.gui.reserva_view import ReservaView
from utils.validators import validate_required, validate_numeric, validate_datetime_parts

TREE_KEYS = [
    "id_reserva",
    "fecha_creacion",
    "fecha_llegada",
    "fecha_salida",
    "numero_noches",
    "numero_adultos",
    "numero_ninos",
    "deposito_recibido",
    "metodo_pago_deposito",
    "solicitudes_especiales",
    "estado_reserva",
    "id_cliente",
    "id_tipo_habitacion",
    "id_tarifa",
]

FULL_KEYS = [
    "id_reserva",
    "fecha_creacion",
    "fecha_llegada",
    "fecha_salida",
    "numero_noches",
    "numero_adultos",
    "numero_ninos",
    "deposito_recibido",
    "metodo_pago_deposito",
    "solicitudes_especiales",
    "estado_reserva",
    "id_cliente",
    "id_tipo_habitacion",
    "id_tarifa",
]


class ReservaController:

    def __init__(self, db, view: ReservaView | None = None):
        self.model = ReservaModel(db)
        self.view = view if view is not None else ReservaView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de reservas...")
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
            self.view.mostrar_mensaje("Reserva guardada correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_reserva("actualizar")
        ok, reserva_id = validate_numeric(raw_id)
        if not ok or reserva_id is None:
            self.view.mostrar_error("Ingresa un id_reserva válido.")
            return

        ok_get, encontrado = self.model.get_by_id(reserva_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar la reserva: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Reserva no encontrada.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)
        ok_datos, payload = self._validar_y_preparar_datos(data)
        if not ok_datos:
            return

        success, result = self.model.update(reserva_id, *payload)

        if success:
            self.view.mostrar_mensaje("Reserva actualizada.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_reserva("eliminar")
        ok, reserva_id = validate_numeric(raw_id)
        if not ok or reserva_id is None:
            self.view.mostrar_error("Ingresa un id_reserva válido.")
            return

        if not self.view.confirmar_eliminacion(reserva_id):
            return

        success, result = self.model.delete(reserva_id)
        if success:
            self.view.mostrar_mensaje("Reserva eliminada.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_reserva("consultar")
        ok, reserva_id = validate_numeric(raw_id)
        if not ok or reserva_id is None:
            self.view.mostrar_error("Ingresa un id_reserva válido.")
            return

        success, result = self.model.get_by_id(reserva_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar reserva: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Reserva no encontrada.")
            return

        reserva_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_reserva"):
            self.view.mostrar_detalle_reserva(reserva_dict)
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
        ok_crea, fecha_creacion = validate_datetime_parts(
            data.get("fecha_creacion_dia"),
            data.get("hora_creacion"),
            required=True,
        )
        if not ok_crea:
            self.view.mostrar_error(fecha_creacion)
            return False, None

        ok_lleg, fecha_llegada = self._validar_fecha(
            data.get("fecha_llegada"), "fecha de llegada"
        )
        if not ok_lleg:
            return False, None

        ok_sal, fecha_salida = self._validar_fecha(
            data.get("fecha_salida"), "fecha de salida"
        )
        if not ok_sal:
            return False, None

        if fecha_salida < fecha_llegada:
            self.view.mostrar_error("La fecha de salida no puede ser anterior a la fecha de llegada.")
            return False, None

        ok_noches, numero_noches = self._validar_entero_requerido(
            data.get("numero_noches"), "número de noches"
        )
        if not ok_noches:
            return False, None

        ok_adultos, numero_adultos = self._validar_entero_requerido(
            data.get("numero_adultos"), "número de adultos"
        )
        if not ok_adultos:
            return False, None

        ok_ninos, numero_ninos = self._validar_entero_opcional(
            data.get("numero_ninos"), "número de niños", por_defecto=0
        )
        if not ok_ninos:
            return False, None

        ok_dep, deposito_recibido = self._validar_decimal_requerido(
            data.get("deposito_recibido"), "depósito recibido"
        )
        if not ok_dep:
            return False, None

        if not validate_required(data.get("estado_reserva")):
            self.view.mostrar_error("El estado de reserva es obligatorio.")
            return False, None

        ok_cli, id_cliente = self._validar_entero_requerido(
            data.get("id_cliente"), "ID Cliente"
        )
        if not ok_cli:
            return False, None

        ok_tipo, id_tipo_habitacion = self._validar_entero_requerido(
            data.get("id_tipo_habitacion"), "ID Tipo Habitación"
        )
        if not ok_tipo:
            return False, None

        ok_tar, id_tarifa = self._validar_entero_requerido(
            data.get("id_tarifa"), "ID Tarifa"
        )
        if not ok_tar:
            return False, None

        payload = (
            fecha_creacion,
            fecha_llegada,
            fecha_salida,
            numero_noches,
            numero_adultos,
            numero_ninos,
            deposito_recibido,
            data.get("metodo_pago_deposito"),
            data.get("solicitudes_especiales"),
            data.get("estado_reserva"),
            id_cliente,
            id_tipo_habitacion,
            id_tarifa,
        )
        return True, payload

    def _validar_entero_requerido(self, valor, etiqueta: str):
        ok, num = validate_numeric(valor)
        if not ok or num is None:
            self.view.mostrar_error(f"Ingresa un valor numérico válido para {etiqueta}.")
            return False, None
        return True, int(num)

    def _validar_entero_opcional(self, valor, etiqueta: str, por_defecto: int = 0):
        if valor is None or str(valor).strip() == "":
            return True, por_defecto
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