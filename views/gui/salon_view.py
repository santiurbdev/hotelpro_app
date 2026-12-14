from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.salon_model import SalonModel

class SalonView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "nombre_salon", "label": "Nombre Salón", "type": "entry"},
            {"name": "ubicacion_en_hotel", "label": "Ubicación", "type": "entry"},
            {"name": "capacidad_maxima", "label": "Capacidad Máx.", "type": "entry"},
            {"name": "tamano_m2", "label": "Tamaño (m²)", "type": "entry"},
            {
                "name": "id_hotel", "label": "Hotel", "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
        ]
        cols = [
            ("id_salon", "ID", 45), ("nombre", "Nombre Salón", 180), ("ubicacion", "Ubicación", 180),
            ("capacidad", "Capacidad Máx.", 100), ("tamano", "Tamaño (m²)", 100), ("id_hotel", "ID Hotel", 75),
        ]
        super().__init__(parent, "salon", BaseGuiController(SalonModel(db)), fields, cols, db, user_role=role)