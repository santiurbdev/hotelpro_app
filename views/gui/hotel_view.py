from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.hotel_model import HotelModel

class HotelView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "categoria_estrellas", "label": "Estrellas", "type": "entry"},
            {"name": "direccion", "label": "Dirección", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "anio_inauguracion", "label": "Año Inaug.", "type": "entry"},
            {"name": "numero_total_habitaciones", "label": "Total Hab.", "type": "entry"},
            {"name": "hora_checkin", "label": "Hora Check-in", "type": "time", "default": "15:00:00"},
            {"name": "hora_checkout", "label": "Hora Check-out", "type": "time", "default": "12:00:00"},
            {
                "name": "id_gerente", "label": "Gerente", "type": "combobox",
                "fk_query": "SELECT id_empleado, CONCAT(nombre, ' ', apellido) FROM empleado ORDER BY nombre",
            },
        ]
        cols = [
            ("id_hotel", "ID", 45), ("nombre", "Nombre", 160), ("estrellas", "Estrellas", 65),
            ("direccion", "Dirección", 180), ("telefono", "Teléfono", 105), ("correo", "Correo", 160),
            ("anio", "Año", 55), ("total_hab", "Hab.", 55), ("checkin", "Check-in", 75),
            ("checkout", "Check-out", 75), ("id_gerente", "ID Gerente", 75),
        ]
        super().__init__(parent, "hotel", BaseGuiController(HotelModel(db)), fields, cols, db, has_image=True, user_role=role)