import getpass

from utils.security import hash_password


class UsuarioView:

    def mostrar_menu(self):
        print("\n" + "=" * 45)
        print("         GESTIÓN DE USUARIOS (HOTELPRO)")
        print("=" * 45)
        print("1. Listar todos los usuarios")
        print("2. Buscar usuario por ID")
        print("3. Registrar nuevo usuario")
        print("4. Actualizar usuario / contraseña")
        print("5. Cambiar estado (activar / desactivar)")
        print("0. Salir / Volver")
        print("=" * 45)
        return input("Seleccione una opción: ").strip()

    def mostrar_mensaje(self, mensaje: str):
        print(f"\n[INFO] {mensaje}")

    def mostrar_error(self, error: str):
        print(f"\n[ERROR] {error}")

    def pausar(self):
        input("\nPresione ENTER para continuar...")

    def get_form_data(self, incluir_id: bool = True, valores_actuales: dict | None = None) -> dict:
        actual = valores_actuales or {}

        def pedir(etiqueta: str, clave: str, requerido: bool = False, limpiar_con_guion: bool = False):
            defecto = actual.get(clave)
            sufijo = f" [{defecto}]" if defecto not in (None, "") else (" [N/A]" if not requerido else "")
            while True:
                valor = input(f"{etiqueta}{sufijo}: ").strip()
                if valor == "" and defecto not in (None, ""):
                    return str(defecto)
                if limpiar_con_guion and valor in ("-", "n/a", "N/A"):
                    return None
                if valor == "" and requerido:
                    print("  -> Este campo es obligatorio.")
                    continue
                return valor if valor != "" else None

        def pedir_rol() -> str:
            defecto = (actual.get("rol") or "operador").strip().lower()
            while True:
                valor = input(f"Rol (admin/operador) [{defecto}]: ").strip().lower()
                if valor == "":
                    return defecto if defecto in ("admin", "operador") else "operador"
                if valor in ("admin", "operador"):
                    return valor
                print("  -> Ingrese 'admin' o 'operador'.")

        def pedir_activo() -> int:
            defecto = actual.get("activo", 1)
            defecto_int = 1 if str(defecto).lower() in ("1", "true", "activo", "sí", "si") else 0
            while True:
                valor = input(f"Activo (1=Sí / 0=No) [{defecto_int}]: ").strip().lower()
                if valor == "":
                    return defecto_int
                if valor in ("1", "s", "si", "sí", "true", "activo"):
                    return 1
                if valor in ("0", "n", "no", "false", "inactivo"):
                    return 0
                print("  -> Ingrese 1 (activo) o 0 (inactivo).")

        def pedir_password(requerido: bool) -> tuple[str | None, str | None]:
            while True:
                aviso = " (obligatoria)" if requerido else " (vacía para conservar actual)"
                pwd = getpass.getpass(f"Contraseña{aviso}: ")
                if not pwd:
                    if requerido:
                        print("  -> Este campo es obligatorio.")
                        continue
                    return None, None
                confirm = getpass.getpass("Confirmar contraseña: ")
                if pwd != confirm:
                    print("  -> Las contraseñas no coinciden.")
                    continue
                return hash_password(pwd)

        data = {}
        if incluir_id:
            data["id_usuario"] = pedir("ID Usuario", "id_usuario", requerido=True)

        data["username"] = pedir("Usuario", "username", requerido=True)
        pwd_hash, salt = pedir_password(requerido=not incluir_id)
        if pwd_hash and salt:
            data["password_hash"] = pwd_hash
            data["salt"] = salt

        data["rol"] = pedir_rol()
        data["activo"] = pedir_activo()
        data["id_empleado"] = pedir(
            "ID Empleado (opcional)",
            "id_empleado",
            requerido=False,
            limpiar_con_guion=True,
        )
        return data

    def pedir_id_usuario(self, accion: str = "consultar") -> str:
        while True:
            id_val = input(f"Ingrese el ID del usuario a {accion}: ").strip()
            if id_val:
                return id_val
            print("  -> Debe ingresar un ID válido.")

    def confirmar_eliminacion(self, id_usuario) -> bool:
        resp = input(f"¿Seguro que desea eliminar al usuario con ID {id_usuario}? (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_detalle_usuario(self, usuario: dict):
        activo_val = usuario.get("activo")
        estado_txt = "Activo" if str(activo_val) in ("1", "True", "Activo") else "Inactivo"

        print("\n" + "=" * 50)
        print("           DETALLE DEL USUARIO")
        print("=" * 50)
        print(f"ID Usuario       : {usuario.get('id_usuario')}")
        print(f"Usuario          : {usuario.get('username')}")
        print(f"Rol              : {usuario.get('rol') or 'N/A'}")
        print(f"Estado           : {estado_txt}")
        print(f"ID Empleado      : {usuario.get('id_empleado') if usuario.get('id_empleado') is not None else 'N/A'}")
        print("=" * 50)

    def set_tree_data(self, rows):
        print("\n--- LISTA DE USUARIOS ---")
        if not rows:
            print("No hay usuarios registrados.")
            return

        encabezados = [
            f"{'ID':<5}",
            f"{'Usuario':<22}",
            f"{'Rol':<12}",
            f"{'Estado':<10}",
            f"{'ID Empleado':<12}",
        ]
        linea = " | ".join(encabezados)
        print(linea)
        print("-" * len(linea))

        for row in rows:
            # Soporta filas con o sin hash/salt
            if len(row) >= 7:
                id_u, uname, _, _, rol, act, id_emp = row[:7]
            elif len(row) >= 5:
                id_u, uname, rol, act, id_emp = row[:5]
            else:
                continue

            estado_txt = "Activo" if str(act) in ("1", "True", "Activo") else "Inactivo"
            fila = [
                f"{str(id_u or ''):<5}",
                f"{str(uname or ''):<22}",
                f"{str(rol or 'N/A'):<12}",
                f"{estado_txt:<10}",
                f"{str(id_emp if id_emp is not None else 'N/A'):<12}",
            ]
            print(" | ".join(fila))