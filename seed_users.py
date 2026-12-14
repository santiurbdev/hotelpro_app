from config import DB_CONFIG
from models.database import DatabaseConnector
from utils.security import hash_password


def crear_usuario_seed(
    db: DatabaseConnector,
    username: str,
    password: str,
    rol: str,
    id_empleado: int | None = None,
) -> None:
    password_hash, salt = hash_password(password)

    ok, resultado = db.call_procedure(
        "sp_crear_usuario",
        (username, password_hash, salt, rol, id_empleado),
    )

    if not ok:
        print(f"Error creando '{username}': {resultado}")
        return

    nuevo_id = resultado[0][0] if resultado and resultado[0] else None
    print(f"Usuario '{username}' ({rol}) creado con ID: {nuevo_id}")


if __name__ == "__main__":
    db = DatabaseConnector(DB_CONFIG)
    try:
        crear_usuario_seed(db, "admin", "Admin123*", "admin", None)
        crear_usuario_seed(db, "operador", "Operador123*", "operador", None)
    finally:
        db.disconnect()