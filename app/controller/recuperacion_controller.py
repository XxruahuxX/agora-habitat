import hashlib
import hmac
import os
import secrets
import smtplib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from app.model.repositorio_json import RepositorioJSON


class RecuperacionController:

    def __init__(self):
        self.repositorio = RepositorioJSON()

    def _ahora(self):
        return datetime.now(timezone.utc)

    def _buscar_usuario(self, correo, usuarios):
        return next(
            (
                usuario for usuario in usuarios
                if usuario.get("correo", "").strip().lower()
                == correo.strip().lower()
            ),
            None
        )

    def _enviar_correo(self, destinatario, codigo):
        print("=== COMPROBACIÓN SMTP ===")

        print(
            "Servidor:",
            os.getenv("AGORA_SMTP_HOST")
        )

        print(
            "Puerto:",
            os.getenv("AGORA_SMTP_PORT")
        )

        print(
            "Usuario:",
            os.getenv("AGORA_SMTP_USER")
        )

        print(
            "Contraseña configurada:",
            bool(os.getenv("AGORA_SMTP_PASSWORD"))
        )
        servidor = os.environ["AGORA_SMTP_HOST"]
        puerto = int(os.environ.get("AGORA_SMTP_PORT", "587"))
        remitente = os.environ["AGORA_SMTP_USER"]
        clave = os.environ["AGORA_SMTP_PASSWORD"]

        mensaje = EmailMessage()

        mensaje["Subject"] = (
            "Ágora Hábitat - Recuperación de contraseña"
        )

        mensaje["From"] = remitente
        mensaje["To"] = destinatario

        mensaje.set_content(
            "Has solicitado recuperar tu contraseña.\n\n"
            f"Tu código de verificación es: {codigo}\n\n"
            "El código caduca en 10 minutos.\n\n"
            "Si no has solicitado este cambio, ignora el mensaje."
        )

        with smtplib.SMTP(
            servidor,
            puerto,
            timeout=15
        ) as smtp:

            smtp.starttls()
            smtp.login(remitente, clave)
            smtp.send_message(mensaje)

    def solicitar_codigo(self, correo):

        correo = correo.strip().lower()

        if not correo:
            return "CORREO_VACIO"

        usuarios = self.repositorio.cargar("usuarios")

        usuario = self._buscar_usuario(
            correo,
            usuarios
        )

        # Respuesta genérica para no revelar cuentas existentes
        if usuario is None:
            return "SOLICITUD_PROCESADA"

        ahora = self._ahora()

        # Limitar solicitudes consecutivas
        ultimo_envio = usuario.get(
            "recuperacion_ultimo_envio"
        )

        if ultimo_envio:

            fecha = datetime.fromisoformat(ultimo_envio)

            if ahora - fecha < timedelta(seconds=60):
                return "SOLICITUD_PROCESADA"

        codigo = f"{secrets.randbelow(1000000):06d}"

        # Enviar antes de guardar el código
        try:
            self._enviar_correo(
                usuario["correo"],
                codigo
            )

        except (OSError, smtplib.SMTPException, KeyError, ValueError) as error:

            print("=== ERROR AL ENVIAR CORREO ===")
            print("Tipo:", type(error).__name__)

            if isinstance(error, KeyError):
                print("Falta una variable de entorno SMTP.")
            elif isinstance(error, smtplib.SMTPAuthenticationError):
                print("Gmail ha rechazado la autenticación.")
            else:
                print("Detalle:", error)

            return "ERROR_ENVIO"
        usuario["recuperacion_codigo_hash"] = (
            hashlib.sha256(codigo.encode()).hexdigest()
        )

        usuario["recuperacion_caducidad"] = (
            ahora + timedelta(minutes=10)
        ).isoformat()

        usuario["recuperacion_intentos"] = 0

        usuario["recuperacion_ultimo_envio"] = (
            ahora.isoformat()
        )

        self.repositorio.guardar(
            "usuarios",
            usuarios
        )

        return "SOLICITUD_PROCESADA"

    def cambiar_contrasena(
        self,
        correo,
        codigo,
        nueva,
        repetir
    ):

        if not codigo or len(codigo) != 6 or not codigo.isdigit():
            return "CODIGO_INVALIDO"

        usuarios = self.repositorio.cargar("usuarios")

        usuario = self._buscar_usuario(
            correo,
            usuarios
        )

        if usuario is None:
            return "CODIGO_INVALIDO"

        hash_guardado = usuario.get(
            "recuperacion_codigo_hash"
        )

        caducidad = usuario.get(
            "recuperacion_caducidad"
        )

        if not hash_guardado or not caducidad:
            return "CODIGO_INVALIDO"

        ahora = self._ahora()

        if ahora >= datetime.fromisoformat(caducidad):
            return "CODIGO_CADUCADO"

        intentos = usuario.get(
            "recuperacion_intentos", 0
        )

        if intentos >= 5:
            return "MAX_INTENTOS"

        hash_codigo = hashlib.sha256(
            codigo.encode()
        ).hexdigest()

        if not hmac.compare_digest(
            hash_codigo,
            hash_guardado
        ):

            usuario["recuperacion_intentos"] = (
                intentos + 1
            )

            self.repositorio.guardar(
                "usuarios",
                usuarios
            )

            return "CODIGO_INVALIDO"

        if len(nueva) < 8:
            return "CONTRASENA_CORTA"

        if nueva != repetir:
            return "CONTRASENAS_NO_COINCIDEN"

        # Mantener compatibilidad con el login actual
        usuario["contrasena_hash"] = hashlib.sha256(
            nueva.encode()
        ).hexdigest()

        # Invalidar el código utilizado
        usuario["recuperacion_codigo_hash"] = None
        usuario["recuperacion_caducidad"] = None
        usuario["recuperacion_intentos"] = 0

        # No modificar el bloqueo de inicio de sesión
        self.repositorio.guardar(
            "usuarios",
            usuarios
        )

        return "CONTRASENA_ACTUALIZADA"