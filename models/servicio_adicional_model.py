from models.database import DatabaseConnector


class ServicioAdicionalModel:
    def __init__(self, db: DatabaseConnector):
        self.db = db

    def get_all(self):
        return self.db.call_procedure("sp_GetAllServiciosAdicionales")

    def get_by_id(self, servicio_id: int):
        return self.db.call_procedure("sp_GetServicioAdicionalById", (servicio_id,))

    def insert(
        self,
        nombre_servicio,
        descripcion,
        horario_disponibilidad,
        precio,
        duracion_tipica,
        capacidad_maxima,
    ):
        return self.db.call_procedure(
            "sp_InsertServicioAdicional",
            (
                nombre_servicio,
                descripcion,
                horario_disponibilidad,
                precio,
                duracion_tipica,
                capacidad_maxima,
            ),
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
        return self.db.call_procedure(
            "sp_UpdateServicioAdicional",
            (
                servicio_id,
                nombre_servicio,
                descripcion,
                horario_disponibilidad,
                precio,
                duracion_tipica,
                capacidad_maxima,
            ),
        )

    def delete(self, servicio_id: int):
        return self.db.call_procedure("sp_DeleteServicioAdicional", (servicio_id,))