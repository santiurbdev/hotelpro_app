from models.auditoria_model import AuditoriaModel


class AuditoriaController:
    def __init__(self, db):
        self.model = AuditoriaModel(db)

    def get_all(self):
        return self.model.get_all()