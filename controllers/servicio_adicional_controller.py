from models.servicio_adicional_model import ServicioAdicionalModel


class ServicioAdicionalController:
    def __init__(self, db):
        self.model = ServicioAdicionalModel(db)

    def get_all(self):
        return self.model.get_all()

    def get_by_id(self, servicio_id: int):
        return self.model.get_by_id(servicio_id)

    def create(
        self,
        nombre_servicio,
        descripcion,
        horario_disponibilidad,
        precio,
        duracion_tipica,
        capacidad_maxima,
    ):
        return self.model.insert(
            nombre_servicio,
            descripcion,
            horario_disponibilidad,
            precio,
            duracion_tipica,
            capacidad_maxima,
        )

    def update(
        self,
        servicio_id: int,
        nombre_servicio,
        descripcion,
        horario_disponibilidad,
        precio,
        duracion_tipica,
        capacidad_maxima,
    ):
        return self.model.update(
            servicio_id,
            nombre_servicio,
            descripcion,
            horario_disponibilidad,
            precio,
            duracion_tipica,
            capacidad_maxima,
        )

    def delete(self, servicio_id: int):
        return self.model.delete(servicio_id)