from models.database import DatabaseConnector


class AuditoriaModel:
    def __init__(self, db: DatabaseConnector):
        self.db = db

    def get_all(self):
        return self.db.call_procedure("sp_GetAuditoria")