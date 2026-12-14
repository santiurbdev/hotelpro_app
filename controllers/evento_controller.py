from models.evento_model import EventoModel
from views.gui.evento_view import EventoView
from utils.validators import validate_required, validate_numeric, validate_datetime_parts

TREE_KEYS = [
    "id_evento",
    "tipo_evento",
    "fecha_hora_inicio",
    "duracion",
    "numero_asistentes",
    "montaje_solicitado",
    "precio_total",
    "estado_evento",
    "id_cliente",
    "id_salon",
]

FULL_KEYS = [
    "id_evento",
    "tipo_evento",
    "fecha_hora_inicio",
    "duracion",
    "numero_asistentes",
    "montaje_solicitado",
    "precio_total",
    "estado_evento",
    "id_cliente",
    "id_salon",
]


class EventoController:

    def __init__(self, db, view: EventoView | None = None):
        self.model = EventoModel(db)
        self.view = view if view is not None else EventoView()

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
                self.view.mostrar_mensaje("Saliendo de gestión de eventos...")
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
            self.view.mostrar_mensaje("Evento guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_evento("actualizar")
        ok, evento_id = validate_numeric(raw_id)
        if not ok or evento_id is None:
            self.view.mostrar_error("Ingresa un id_evento válido.")
            return

        ok_get, encontrado = self.model.get_by_id(evento_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el evento: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Evento no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)
        ok_datos, payload = self._validar_y_preparar_datos(data)
        if not ok_datos:
            return

        success, result = self.model.update(evento_id, *payload)

        if success:
            self.view.mostrar_mensaje("Evento actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def eliminar(self):
        raw_id = self.view.pedir_id_evento("eliminar")
        ok, evento_id = validate_numeric(raw_id)
        if not ok or evento_id is None:
            self.view.mostrar_error("Ingresa un id_evento válido.")
            return

        if not self.view.confirmar_eliminacion(evento_id):
            return

        success, result = self.model.delete(evento_id)
        if success:
            self.view.mostrar_mensaje("Evento eliminado.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al eliminar: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_evento("consultar")
        ok, evento_id = validate_numeric(raw_id)
        if not ok or evento_id is None:
            self.view.mostrar_error("Ingresa un id_evento válido.")
            return

        success, result = self.model.get_by_id(evento_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar evento: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Evento no encontrado.")
            return

        evento_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_evento"):
            self.view.mostrar_detalle_evento(evento_dict)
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
        if not validate_required(data.get("tipo_evento")):
            self.view.mostrar_error("El tipo de evento es obligatorio.")
            return False, None

        ok_fecha, fecha_hora_inicio = validate_datetime_parts(
            data.get("fecha_inicio"),
            data.get("hora_inicio"),
            required=True,
        )
        if not ok_fecha:
            self.view.mostrar_error(fecha_hora_inicio)
            return False, None

        ok_dur, duracion = self._validar_decimal_requerido(
            data.get("duracion"), "duración"
        )
        if not ok_dur:
            return False, None

        if duracion <= 0:
            self.view.mostrar_error("La duración debe ser mayor que cero.")
            return False, None

        ok_asis, numero_asistentes = self._validar_entero_requerido(
            data.get("numero_asistentes"), "número de asistentes"
        )
        if not ok_asis:
            return False, None

        if numero_asistentes <= 0:
            self.view.mostrar_error("El número de asistentes debe ser mayor que cero.")
            return False, None

        ok_precio, precio_total = self._validar_decimal_requerido(
            data.get("precio_total"), "precio total"
        )
        if not ok_precio:
            return False, None

        if precio_total < 0:
            self.view.mostrar_error("El precio total no puede ser negativo.")
            return False, None

        if not validate_required(data.get("estado_evento")):
            self.view.mostrar_error("El estado del evento es obligatorio.")
            return False, None

        ok_cli, id_cliente = self._validar_entero_requerido(
            data.get("id_cliente"), "ID Cliente"
        )
        if not ok_cli:
            return False, None

        ok_sal, id_salon = self._validar_entero_requerido(
            data.get("id_salon"), "ID Salón"
        )
        if not ok_sal:
            return False, None

        payload = (
            data.get("tipo_evento"),
            fecha_hora_inicio,
            duracion,
            numero_asistentes,
            data.get("montaje_solicitado"),
            precio_total,
            data.get("estado_evento"),
            id_cliente,
            id_salon,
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