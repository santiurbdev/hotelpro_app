from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.checkin_checkout_model import CheckinCheckoutModel

class CheckinCheckoutView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "fecha_hora_llegada_real", "label": "Llegada Real", "type": "datetime"},
            {"name": "fecha_hora_salida_real", "label": "Salida Real", "type": "datetime"},
            {"name": "forma_pago", "label": "Forma Pago", "type": "entry"},
            {"name": "deposito_garantia", "label": "Depósito Garantía", "type": "entry", "default": "0"},
            {"name": "observaciones", "label": "Observaciones", "type": "entry"},
            {
                "name": "id_reserva", "label": "Reserva", "type": "combobox",
                "fk_query": "SELECT id_reserva, CONCAT('Reserva #', id_reserva, ' (', estado_reserva, ')') FROM reserva ORDER BY id_reserva DESC",
            },
            {
                "name": "id_habitacion", "label": "Habitación", "type": "combobox",
                "fk_query": "SELECT id_habitacion, CONCAT('Hab ', numero_habitacion) FROM habitacion ORDER BY numero_habitacion",
            },
            {
                "name": "id_empleado", "label": "Empleado", "type": "combobox",
                "fk_query": "SELECT id_empleado, CONCAT(nombre, ' ', apellido) FROM empleado ORDER BY nombre",
            },
        ]
        cols = [
            ("id_cc", "ID", 45), ("llegada", "Llegada Real", 130), ("salida", "Salida Real", 130),
            ("forma_pago", "Forma Pago", 100), ("deposito", "Depósito", 85), ("observaciones", "Observaciones", 160),
            ("id_reserva", "ID Reserva", 75), ("id_hab", "ID Hab.", 65), ("id_emp", "ID Emp.", 65),
        ]
        super().__init__(parent, "checkin_checkout", BaseGuiController(CheckinCheckoutModel(db)), fields, cols, db, user_role=role)