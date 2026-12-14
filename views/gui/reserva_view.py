from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.reserva_model import ReservaModel

class ReservaView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "fecha_creacion", "label": "F. Creación", "type": "datetime"},
            {"name": "fecha_llegada", "label": "F. Llegada", "type": "date"},
            {"name": "fecha_salida", "label": "F. Salida", "type": "date"},
            {"name": "numero_noches", "label": "Noches", "type": "entry"},
            {"name": "numero_adultos", "label": "Adultos", "type": "entry"},
            {"name": "numero_ninos", "label": "Niños", "type": "entry", "default": "0"},
            {"name": "deposito_recibido", "label": "Depósito", "type": "entry", "default": "0"},
            {"name": "metodo_pago_deposito", "label": "Método Pago", "type": "entry"},
            {"name": "solicitudes_especiales", "label": "Solicitudes", "type": "entry"},
            {"name": "estado_reserva", "label": "Estado", "type": "entry", "default": "Pendiente"},
            {
                "name": "id_cliente", "label": "Cliente", "type": "combobox",
                "fk_query": "SELECT id_cliente, CONCAT(nombre, ' ', apellido) FROM cliente ORDER BY nombre",
            },
            {
                "name": "id_tipo_habitacion", "label": "Tipo Habitación", "type": "combobox",
                "fk_query": "SELECT id_tipo_habitacion, descripcion FROM tipo_habitacion ORDER BY id_tipo_habitacion",
            },
            {
                "name": "id_tarifa", "label": "Tarifa", "type": "combobox",
                "fk_query": "SELECT id_tarifa, CONCAT('$', tarifa_base, ' - ', COALESCE(condiciones_especiales, 'Estándar')) FROM tarifa ORDER BY id_tarifa",
            },
        ]
        cols = [
            ("id_reserva", "ID", 45), ("fecha_creacion", "Creación", 125), ("fecha_llegada", "Llegada", 85),
            ("fecha_salida", "Salida", 85), ("noches", "Noches", 55), ("adultos", "Adultos", 55),
            ("ninos", "Niños", 55), ("deposito", "Depósito", 75), ("metodo", "Método", 85),
            ("solicitudes", "Solicitudes", 115), ("estado", "Estado", 85), ("id_cliente", "ID Cliente", 65),
            ("id_tipo", "ID Tipo", 65), ("id_tarifa", "ID Tarifa", 65),
        ]
        super().__init__(parent, "reserva", BaseGuiController(ReservaModel(db)), fields, cols, db, user_role=role)