class BaseGuiController:
    """Controlador base para las pestañas CRUD de la interfaz gráfica."""

    def __init__(self, model):
        self.model = model

    def get_all(self):
        return self.model.get_all()

    def get_by_id(self, record_id: int):
        if hasattr(self.model, "get_by_id"):
            return self.model.get_by_id(record_id)
        return False, "El modelo no soporta búsqueda por ID."

    def create(self, *args):
        return self.model.insert(*args)

    def update(self, record_id: int, *args):
        return self.model.update(record_id, *args)

    def delete(self, record_id: int):
        return self.model.delete(record_id)
