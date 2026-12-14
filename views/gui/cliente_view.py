from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.cliente_model import ClienteModel

class ClienteView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "nombre", "label": "Nombre", "type": "entry"},
            {"name": "apellido", "label": "Apellido", "type": "entry"},
            {"name": "dni", "label": "DNI", "type": "entry"},
            {"name": "nacionalidad", "label": "Nacionalidad", "type": "entry"},
            {"name": "fecha_nacimiento", "label": "F. Nacimiento", "type": "date"},
            {"name": "direccion", "label": "Dirección", "type": "entry"},
            {"name": "telefono", "label": "Teléfono", "type": "entry"},
            {"name": "correo_electronico", "label": "Correo", "type": "entry"},
            {"name": "preferencias_especiales", "label": "Preferencias", "type": "entry"},
            {
                "name": "id_nivel_fidelizacion", "label": "Nivel Fidelización", "type": "combobox",
                "fk_query": "SELECT id_nivel_fidelizacion, nombre_nivel FROM nivel_fidelizacion ORDER BY id_nivel_fidelizacion",
            },
        ]
        cols = [
            ("id_cliente", "ID", 45), ("nombre", "Nombre", 110), ("apellido", "Apellido", 110),
            ("dni", "DNI", 95), ("nacionalidad", "Nacionalidad", 95), ("fecha_nac", "Nacimiento", 95),
            ("direccion", "Dirección", 145), ("telefono", "Teléfono", 95), ("correo", "Correo", 145),
            ("prefs", "Preferencias", 115), ("id_nivel", "ID Nivel", 65),
        ]
        super().__init__(parent, "cliente", BaseGuiController(ClienteModel(db)), fields, cols, db, user_role=role)