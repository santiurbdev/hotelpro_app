from models.usuario_model import UsuarioModel
from utils.security import hash_password
from utils.validators import validate_numeric, validate_required
from views.gui.usuario_view import UsuarioView

TREE_KEYS = [
    "id_usuario",
    "username",
    "rol",
    "activo",
    "id_empleado",
]

FULL_KEYS = [
    "id_usuario",
    "username",
    "password_hash",
    "salt",
    "rol",
    "activo",
    "id_empleado",
]


class UsuarioController:

    def __init__(self, db, view: UsuarioView | None = None):
        self.model = UsuarioModel(db)
        self.view = view if view is not None else UsuarioView()

    def ejecutar(self):
        while True:
            opcion = self.view.mostrar_menu()

            if opcion == "1":
                self.cargar_lista()
                self.view.pausar()
            elif opcion == "2":
                self.buscar()
                self.view.pausar()
            elif opcion == "3":
                self.guardar()
                self.view.pausar()
            elif opcion == "4":
                self.actualizar()
                self.view.pausar()
            elif opcion == "5":
                self.cambiar_estado()
                self.view.pausar()
            elif opcion == "0":
                self.view.mostrar_mensaje("Saliendo de gestión de usuarios...")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente nuevamente.")
                self.view.pausar()

    def guardar(self):
        data = self.view.get_form_data(incluir_id=False)

        if not validate_required(data.get("username")):
            self.view.mostrar_error("El nombre de usuario es obligatorio.")
            return

        rol = (data.get("rol") or "").strip().lower()
        if rol not in ("admin", "operador"):
            self.view.mostrar_error("El rol debe ser 'admin' u 'operador'.")
            return

        raw_password = data.get("password")
        if not validate_required(raw_password):
            self.view.mostrar_error("La contraseña es obligatoria.")
            return

        ok_emp, id_empleado = self._validar_id_opcional(
            data.get("id_empleado"),
            "ID Empleado",
        )
        if not ok_emp:
            return

        ok_act, activo = self._validar_activo(data.get("activo", 1))
        if not ok_act:
            return

        password_hash, salt = hash_password(raw_password)

        success, result = self.model.insert(
            data.get("username"),
            password_hash,
            salt,
            rol,
            activo,
            id_empleado,
        )

        if success:
            self.view.mostrar_mensaje("Usuario guardado correctamente.")
            self.limpiar()
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al guardar: {result}")

    def actualizar(self):
        raw_id = self.view.pedir_id_usuario("actualizar")
        ok, usuario_id = validate_numeric(raw_id)
        if not ok or usuario_id is None:
            self.view.mostrar_error("Ingresa un id_usuario válido.")
            return

        ok_get, encontrado = self.model.get_by_id(usuario_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el usuario: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Usuario no encontrado.")
            return

        actuales = self._fila_a_diccionario(encontrado[0])
        data = self.view.get_form_data(incluir_id=False, valores_actuales=actuales)

        rol = (data.get("rol") or "").strip().lower()
        if rol not in ("admin", "operador"):
            self.view.mostrar_error("El rol debe ser 'admin' u 'operador'.")
            return

        ok_emp, id_empleado = self._validar_id_opcional(
            data.get("id_empleado"),
            "ID Empleado",
        )
        if not ok_emp:
            return

        ok_act, activo = self._validar_activo(data.get("activo", actuales.get("activo", 1)))
        if not ok_act:
            return

        success, result = self.model.update(
            usuario_id,
            rol,
            activo,
            id_empleado,
        )

        if success:
            self.view.mostrar_mensaje("Usuario actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al actualizar: {result}")

    def cambiar_estado(self):
        raw_id = self.view.pedir_id_usuario("cambiar estado")
        ok, usuario_id = validate_numeric(raw_id)
        if not ok or usuario_id is None:
            self.view.mostrar_error("Ingresa un id_usuario válido.")
            return

        ok_get, encontrado = self.model.get_by_id(usuario_id)
        if not ok_get:
            self.view.mostrar_error(f"Error al consultar el usuario: {encontrado}")
            return

        if not encontrado:
            self.view.mostrar_mensaje("Usuario no encontrado.")
            return

        actual = self._fila_a_diccionario(encontrado[0])
        nuevo_estado = 0 if int(actual.get("activo") or 0) == 1 else 1

        success, result = self.model.cambiar_estado(usuario_id, nuevo_estado)
        if success:
            self.view.mostrar_mensaje("Estado de usuario actualizado.")
            self.cargar_lista()
        else:
            self.view.mostrar_error(f"Error al cambiar estado: {result}")

    def buscar(self):
        raw_id = self.view.pedir_id_usuario("consultar")
        ok, usuario_id = validate_numeric(raw_id)
        if not ok or usuario_id is None:
            self.view.mostrar_error("Ingresa un id_usuario válido.")
            return

        success, result = self.model.get_by_id(usuario_id)
        if not success:
            self.view.mostrar_error(f"Error al buscar usuario: {result}")
            return

        if not result:
            self.view.mostrar_mensaje("Usuario no encontrado.")
            return

        usuario_dict = self._fila_a_diccionario(result[0])
        if hasattr(self.view, "mostrar_detalle_usuario"):
            self.view.mostrar_detalle_usuario(usuario_dict)
        else:
            self.view.set_tree_data(result)

    def limpiar(self):
        if hasattr(self.view, "clear_form"):
            self.view.clear_form()

    def cargar_lista(self):
        success, result = self.model.get_all()
        if success:
            self.view.set_tree_data(result)
        else:
            self.view.mostrar_error(f"No se pudo cargar la lista: {result}")

    def on_select(self, event=None):
        values = self.view.get_selected_tree_values()
        if values:
            self.view.set_form_data(dict(zip(TREE_KEYS, values)))

    # ── Helpers internos ────────────────────────────────────────
    def _fila_a_diccionario(self, fila) -> dict:
        if len(fila) >= len(FULL_KEYS):
            return dict(zip(FULL_KEYS, fila))
        return dict(zip(TREE_KEYS, fila))

    def _validar_id_opcional(self, valor, etiqueta: str):
        if valor is None or str(valor).strip() == "":
            return True, None
        ok, num = validate_numeric(valor)
        if not ok or num is None:
            self.view.mostrar_error(f"Ingresa un {etiqueta} válido o déjalo vacío.")
            return False, None
        return True, num

    def _validar_activo(self, valor):
        if isinstance(valor, bool):
            return True, 1 if valor else 0
        if isinstance(valor, int):
            return True, 1 if valor != 0 else 0
        texto = str(valor).strip().lower()
        if texto in ("1", "s", "si", "sí", "true", "activo"):
            return True, 1
        if texto in ("0", "n", "no", "false", "inactivo"):
            return True, 0
        self.view.mostrar_error("El estado activo debe ser 1 (Sí) o 0 (No).")
        return False, None