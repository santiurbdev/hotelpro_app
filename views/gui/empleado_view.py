from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.empleado_model import EmpleadoModel

class EmpleadoView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "apellido", "label": "Apellido", "type": "entry"},
            {"name": "dni", "label": "DNI", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "cargo", "label": "Cargo", "type": "entry"},
            {"name": "fecha_contratacion", "label": "F. Contratación", "type": "date"},
            {
                "name": "id_hotel", "label": "Hotel", "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
        ]
        cols = [
            ("id_empleado", "ID", 45), ("nombre", "Nombre", 115), ("apellido", "Apellido", 115),
            ("dni", "DNI", 95), ("telefono", "Teléfono", 100), ("correo", "Correo", 160),
            ("cargo", "Cargo", 120), ("fecha_contratacion", "Contratación", 100), ("id_hotel", "ID Hotel", 70),
        ]
        super().__init__(parent, "empleado", BaseGuiController(EmpleadoModel(db)), fields, cols, db, has_image=True, user_role=role)