from views.gui.base_crud_tab import BaseCrudTab
from controllers.base_gui_controller import BaseGuiController
from models.evento_model import EventoModel

class EventoView(BaseCrudTab):
    def __init__(self, parent, db, role):
        fields = [
            {"name": "tipo_evento", "label": "Tipo Evento", "type": "entry"},
            {"name": "fecha_hora_inicio", "label": "Inicio", "type": "datetime"},
            {"name": "duracion", "label": "Duración (horas)", "type": "entry"},
            {"name": "numero_asistentes", "label": "Asistentes", "type": "entry"},
            {"name": "montaje_solicitado", "label": "Montaje", "type": "entry"},
            {"name": "precio_total", "label": "Precio Total", "type": "entry"},
            {"name": "estado_evento", "label": "Estado", "type": "entry", "default": "Programado"},
            {
                "name": "id_cliente", "label": "Cliente", "type": "combobox",
                "fk_query": "SELECT id_cliente, CONCAT(nombre, ' ', apellido) FROM cliente ORDER BY nombre",
            },
            {
                "name": "id_salon", "label": "Salón", "type": "combobox",
                "fk_query": "SELECT id_salon, nombre_salon FROM salon ORDER BY nombre_salon",
            },
        ]
        cols = [
            ("id_evento", "ID", 45), ("tipo", "Tipo Evento", 120), ("inicio", "Inicio", 130),
            ("duracion", "Duración", 70), ("asistentes", "Asist.", 60), ("montaje", "Montaje", 110),
            ("precio", "Precio Total", 85), ("estado", "Estado", 90), ("id_cliente", "ID Cliente", 70),
            ("id_salon", "ID Salón", 70),
        ]
        super().__init__(parent, "evento", BaseGuiController(EventoModel(db)), fields, cols, db, user_role=role)