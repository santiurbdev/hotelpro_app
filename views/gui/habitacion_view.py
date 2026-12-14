from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.habitacion_model import HabitacionModel

class HabitacionView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "numero_habitacion", "label": "Número", "type": "entry"},
            {"name": "piso", "label": "Piso", "type": "entry"},
            {"name": "orientacion", "label": "Orientación", "type": "entry"},
            {"name": "estado_actual", "label": "Estado", "type": "entry", "default": "Disponible"},
            {"name": "caracteristicas_especiales", "label": "Características", "type": "entry"},
            {"name": "tarifa_base", "label": "Tarifa Base", "type": "entry"},
            {
                "name": "id_hotel", "label": "Hotel", "type": "combobox",
                "fk_query": "SELECT id_hotel, nombre FROM hotel ORDER BY nombre",
            },
            {
                "name": "id_tipo_habitacion", "label": "Tipo Habitación", "type": "combobox",
                "fk_query": "SELECT id_tipo_habitacion, descripcion FROM tipo_habitacion ORDER BY id_tipo_habitacion",
            },
        ]
        cols = [
            ("id_habitacion", "ID", 45), ("numero", "Número", 75), ("piso", "Piso", 55),
            ("orientacion", "Orientación", 100), ("estado", "Estado", 100), ("caracteristicas", "Características", 180),
            ("tarifa_base", "Tarifa Base", 90), ("id_hotel", "ID Hotel", 70), ("id_tipo", "ID Tipo", 70),
        ]
        super().__init__(parent, "habitacion", BaseGuiController(HabitacionModel(db)), fields, cols, db, user_role=role)