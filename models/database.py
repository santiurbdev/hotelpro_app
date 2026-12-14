import mysql.connector
from mysql.connector import Error


class DatabaseConnector:

    def __init__(self, db_config: dict):
        # Si por accidente alguien pasa {"DB_CONFIG": {...}}, lo desenreda
        if isinstance(db_config, dict) and "DB_CONFIG" in db_config and isinstance(db_config["DB_CONFIG"], dict):
            db_config = db_config["DB_CONFIG"]

        self.config = {
            "host": db_config.get("host", "localhost"),
            "port": int(db_config.get("port", 3306)),
            "user": db_config.get("user", "root"),
            "password": db_config.get("password", ""),
            "database": db_config.get("database", "hotelpro"),
        }
        self.connection = None

    def connect(self):
        try:
            if self.connection is None or not self.connection.is_connected():
                self.connection = mysql.connector.connect(**self.config)
            return True, None
        except Error as err:
            mensaje = getattr(err, "msg", None) or str(err)
            return False, mensaje

    def disconnect(self):
        if self.connection is not None and self.connection.is_connected():
            self.connection.close()
            self.connection = None

    def set_current_user(self, user_id: int):
        """Establece el id_usuario actual en la sesión de MySQL para los triggers de auditoría."""
        cursor = None
        try:
            ok, err = self.connect()
            if not ok:
                return False, err
            cursor = self.connection.cursor()
            cursor.execute("SET @id_usuario_actual = %s", (user_id,))
            self.connection.commit()
            return True, None
        except Exception as e:
            return False, str(e)
        finally:
            if cursor:
                cursor.close()

    def call_procedure(self, proc_name: str, params: tuple = ()):
        cursor = None
        try:
            ok, err = self.connect()
            if not ok:
                return False, err

            cursor = self.connection.cursor()
            cursor.callproc(proc_name, params)

            rows = []
            for result in cursor.stored_results():
                rows.extend(result.fetchall())

            if self.connection.in_transaction:
                self.connection.commit()

            return True, rows
        except Error as err:
            try:
                if self.connection is not None and self.connection.in_transaction:
                    self.connection.rollback()
            except Error:
                pass
            mensaje = getattr(err, "msg", None) or str(err)
            return False, mensaje
        finally:
            if cursor is not None:
                cursor.close()

    def execute_in_transaction(self, callback):
        cursor = None
        try:
            ok, err = self.connect()
            if not ok:
                return False, err

            # Si había una transacción pendiente, iniciamos una limpia
            if self.connection.in_transaction:
                self.connection.rollback()

            self.connection.start_transaction()
            cursor = self.connection.cursor()

            resultado = callback(cursor)

            self.connection.commit()
            return True, resultado
        except Exception as err:
            try:
                if self.connection is not None and self.connection.in_transaction:
                    self.connection.rollback()
            except Exception:
                pass
            mensaje = getattr(err, "msg", None) or str(err)
            return False, mensaje
        finally:
            if cursor is not None:
                cursor.close()