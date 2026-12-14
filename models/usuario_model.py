from models.database import DatabaseConnector


class UsuarioModel:

    def __init__(self, db: DatabaseConnector):
        self.db = db

    def get_all(self):
        return self.db.call_procedure("sp_listar_usuarios")

    def get_by_username(self, username: str):
        return self.db.call_procedure("sp_obtener_usuario_login", (username,))

    def get_by_id(self, usuario_id: int):
        ok, rows = self.db.call_procedure("sp_listar_usuarios")
        if not ok:
            return False, rows
        filtradas = [r for r in (rows or []) if r and int(r[0]) == int(usuario_id)]
        return True, filtradas

    def insert(
        self,
        username,
        password_hash,
        salt,
        rol,
        activo,
        id_empleado,
    ):
        return self.db.call_procedure(
            "sp_crear_usuario",
            (
                username,
                password_hash,
                salt,
                rol,
                activo,
                id_empleado,
            ),
        )

    def update(
        self,
        usuario_id: int,
        rol,
        activo,
        id_empleado,
    ):
        # Si en tu DDL sp_actualizar_usuario recibe también p_username, p_password_hash o p_salt,
        # ajusta la tupla aquí para que coincida con tu procedimiento.
        return self.db.call_procedure(
            "sp_actualizar_usuario",
            (
                usuario_id,
                rol,
                activo,
                id_empleado,
            ),
        )

    def cambiar_estado(self, usuario_id: int, activo: int):
        return self.db.call_procedure(
            "sp_cambiar_estado_usuario",
            (
                usuario_id,
                activo,
            ),
        )