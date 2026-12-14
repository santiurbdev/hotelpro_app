from models.estadisticas_model import EstadisticasModel


class EstadisticasController:
    def __init__(self, db):
        self.model = EstadisticasModel(db)

    def get_consumos_por_mes(self):
        return self.model.get_consumos_por_mes()