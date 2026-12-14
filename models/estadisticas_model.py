from models.database import DatabaseConnector


class EstadisticasModel:
    def __init__(self, db: DatabaseConnector):
        self.db = db

    def get_consumos_por_mes(self):
        return self.db.call_procedure("sp_ConsumosPorMes")