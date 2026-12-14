import hashlib
from app.model.repositorio_json import RepositorioJSON


class UsuarioController:

    def __init__(self):
        self.repositorio = RepositorioJSON()

    def cargar_usuarios(self):
        return self.repositorio.cargar("usuarios")

    def validar_dni(self, dni):

        if len(dni) != 9:
            return False

        numeros = dni[:8]
        letra = dni[8]

        if not numeros.isdigit():
            return False

        if not letra.isalpha():
            return False

        return True

    def validar_telefono(self, telefono):

        if len(telefono) != 9:
            return False

        if not telefono.isdigit():
            return False

        return True

    def login(self, identificador, contrasena):

        usuarios = self.cargar_usuarios()

        hash_contrasena = hashlib.sha256(contrasena.encode()).hexdigest()

        for usuario in usuarios:

            if (usuario["correo"] == identificador or usuario["dni"] == identificador):

                if usuario["estado"] != "ACTIVO":
                    return "BLOQUEADO"

                if usuario["contrasena_hash"] == hash_contrasena:
                    return usuario

                return "CONTRASENA_INCORRECTA"

        return "USUARIO_NO_ENCONTRADO"


    def registrar_usuario(
        self,
        nombre,
        apellidos,
        dni,
        telefono,
        correo,
        contrasena,
        rol="USUARIO_REGISTRADO",
        matricula=None
    ):

        if rol != "USUARIO_REGISTRADO":
            return "ROL_NO_PERMITIDO"

        if not self.validar_dni(dni):
            return "DNI_INVALIDO"

        if not self.validar_telefono(telefono):
            return "TELEFONO_INVALIDO"

        usuarios = self.cargar_usuarios()

        for usuario in usuarios:

            if usuario["correo"].lower() == correo.lower():
                return "CORREO_EXISTENTE"

            if usuario["dni"].upper() == dni.upper():
                return "DNI_EXISTENTE"

        nuevo_usuario = {
            "id": self.repositorio.siguiente_id("u"),
            "nombre": nombre,
            "apellidos": apellidos,
            "dni": dni.upper(),
            "telefono": telefono,
            "correo": correo.lower(),
            "contrasena_hash": hashlib.sha256(
                contrasena.encode()
            ).hexdigest(),
            "estado": "ACTIVO",
            "rol": "USUARIO_REGISTRADO",
            "matricula": matricula
        }

        usuarios.append(nuevo_usuario)

        self.repositorio.guardar("usuarios",usuarios)

        return True

    def crear_personal(
        self,
        administrador_id,
        nombre,
        apellidos,
        dni,
        telefono,
        correo,
        contrasena,
        rol,
        torre=None
    ):

        usuarios = self.cargar_usuarios()

        administrador = None

        for usuario in usuarios:

            if usuario["id"] == administrador_id:
                administrador = usuario
                break

        if administrador is None:
            return "SIN_PERMISOS"

        if (administrador["rol"] != "ADMINISTRADOR" or administrador["estado"] != "ACTIVO"):
            return "SIN_PERMISOS"


        if rol not in ("ADMINISTRADOR", "SOCORRISTA"):
            return "ROL_NO_PERMITIDO"

        if not self.validar_dni(dni):
            return "DNI_INVALIDO"

        if not self.validar_telefono(telefono):
            return "TELEFONO_INVALIDO"

        if not nombre.strip() or not apellidos.strip():
            return "DATOS_INCOMPLETOS"

        if not correo.strip() or not contrasena:
            return "DATOS_INCOMPLETOS"


        for usuario in usuarios:

            if usuario["correo"].lower() == correo.lower():
                return "CORREO_EXISTENTE"

            if usuario["dni"].upper() == dni.upper():
                return "DNI_EXISTENTE"

        nuevo_usuario = {
            "id": self.repositorio.siguiente_id("u"),
            "nombre": nombre.strip(),
            "apellidos": apellidos.strip(),
            "dni": dni.upper(),
            "telefono": telefono,
            "correo": correo.lower().strip(),
            "contrasena_hash": hashlib.sha256(
                contrasena.encode()
            ).hexdigest(),
            "estado": "ACTIVO",
            "rol": rol
        }

        if rol == "SOCORRISTA":

            nuevo_usuario["torre"] = torre

        usuarios.append(nuevo_usuario)

        self.repositorio.guardar("usuarios",usuarios)

        return True

    def obtener_usuarios(self, administrador_id):

        usuarios = self.cargar_usuarios()

        administrador = None

        for usuario in usuarios:

            if usuario["id"] == administrador_id:
                administrador = usuario
                break

        if administrador is None:
            return "SIN_PERMISOS"

        if (administrador["rol"] != "ADMINISTRADOR"  or administrador["estado"] != "ACTIVO"):
            return "SIN_PERMISOS"

        return usuarios

    def cambiar_estado_usuario(self,administrador_id,usuario_id,nuevo_estado):

        usuarios = self.cargar_usuarios()

        administrador = None

        for usuario in usuarios:

            if usuario["id"] == administrador_id:
                administrador = usuario
                break

        if administrador is None:
            return "SIN_PERMISOS"

        if (administrador["rol"] != "ADMINISTRADOR" or administrador["estado"] != "ACTIVO"):
            return "SIN_PERMISOS"

        if nuevo_estado not in ("ACTIVO", "BLOQUEADO"):
            return "ESTADO_INVALIDO"

        if administrador_id == usuario_id:
            return "MISMO_USUARIO"

        for usuario in usuarios:

            if usuario["id"] == usuario_id:

                if usuario["estado"] == nuevo_estado:
                    return "MISMO_ESTADO"

                usuario["estado"] = nuevo_estado

                self.repositorio.guardar( "usuarios",usuarios)

                return True

        return "USUARIO_NO_EXISTE"

    def actualizar_perfil(
        self,
        usuario_id,
        nombre,
        apellidos,
        correo,
        telefono,
        matricula
    ):

        usuarios = self.cargar_usuarios()

        usuario_actual = None

        for usuario in usuarios:

            if usuario["id"] == usuario_id:
                usuario_actual = usuario
                break

        if usuario_actual is None:
            return "USUARIO_NO_EXISTE"

        if usuario_actual["estado"] != "ACTIVO":
            return "USUARIO_BLOQUEADO"

        # LIMPIAR DATOS

        nombre = nombre.strip()
        apellidos = apellidos.strip()
        correo = correo.strip().lower()
        telefono = telefono.strip()
        matricula = (matricula or "").strip().upper()

        # VALIDACIONES

        if not nombre or not apellidos or not correo:
            return "DATOS_INCOMPLETOS"

        if not self.validar_telefono(telefono):
            return "TELEFONO_INVALIDO"

        if (
            correo.count("@") != 1
            or "." not in correo.split("@")[-1]
            or any(c.isspace() for c in correo)
        ):
            return "CORREO_INVALIDO"

        # COMPROBAR CORREO DUPLICADO

        for usuario in usuarios:

            if usuario["id"] != usuario_id:

                if usuario["correo"].lower() == correo:
                    return "CORREO_EXISTENTE"

        # ACTUALIZAR DATOS

        usuario_actual["nombre"] = nombre
        usuario_actual["apellidos"] = apellidos
        usuario_actual["correo"] = correo
        usuario_actual["telefono"] = telefono
        usuario_actual["matricula"] = matricula

        # GUARDAR CAMBIOS

        self.repositorio.guardar(
            "usuarios",
            usuarios
        )

        return usuario_actual.copy()

    def cambiar_contrasena(
        self,
        usuario_id,
        contrasena_actual,
        nueva_contrasena,
        repetir_contrasena
    ):

        usuarios = self.cargar_usuarios()

        usuario_actual = None

        for usuario in usuarios:

            if usuario["id"] == usuario_id:
                usuario_actual = usuario
                break

        if usuario_actual is None:
            return "USUARIO_NO_EXISTE"

        if usuario_actual["estado"] != "ACTIVO":
            return "USUARIO_BLOQUEADO"

        # COMPROBAR CONTRASEÑA ACTUAL

        hash_actual = hashlib.sha256(
            contrasena_actual.encode()
        ).hexdigest()

        if usuario_actual["contrasena_hash"] != hash_actual:
            return "CONTRASENA_INCORRECTA"

        # COMPROBAR NUEVA CONTRASEÑA

        if len(nueva_contrasena) < 8:
            return "CONTRASENA_CORTA"

        if nueva_contrasena != repetir_contrasena:
            return "CONTRASENAS_NO_COINCIDEN"

        if contrasena_actual == nueva_contrasena:
            return "MISMA_CONTRASENA"

        # GUARDAR NUEVA CONTRASEÑA

        usuario_actual["contrasena_hash"] = hashlib.sha256(
            nueva_contrasena.encode()
        ).hexdigest()

        self.repositorio.guardar(
            "usuarios",
            usuarios
        )

        return True