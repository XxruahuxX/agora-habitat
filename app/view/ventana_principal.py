import sys

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QMessageBox
)

from app.view.pagina_inicio import PaginaInicio
from app.view.pagina_login import PaginaLogin
from app.view.pagina_registro import PaginaRegistro
from app.view.pagina_admin import PaginaAdmin
from app.view.pagina_socorrista import PaginaSocorrista
from app.view.pagina_usuario import PaginaUsuario

from app.controller.usuario_controller import UsuarioController


class VentanaPrincipal(QWidget):

    def __init__(self):

        super().__init__()

        self.usuario_controller = UsuarioController()
        self.usuario_actual = None

        self.setWindowTitle(
            "Ágora Habitat"
        )

        self.resize(
            900,
            700
        )

        layout = QVBoxLayout()

        self.paginas = QStackedWidget()

        self.inicio = PaginaInicio()
        self.login = PaginaLogin()
        self.registro = PaginaRegistro()

        self.admin = PaginaAdmin()
        self.socorrista = PaginaSocorrista()
        self.usuario = PaginaUsuario()

        self.paginas.addWidget(self.inicio)
        self.paginas.addWidget(self.login)
        self.paginas.addWidget(self.registro)
        self.paginas.addWidget(self.admin)
        self.paginas.addWidget(self.socorrista)
        self.paginas.addWidget(self.usuario)

        layout.addWidget(self.paginas)

        self.setLayout(layout)

        # Navegación

        self.inicio.boton_login.clicked.connect(
            self.ir_login
        )

        self.inicio.boton_registro.clicked.connect(
            self.ir_registro
        )

        self.login.boton_volver.clicked.connect(
            self.ir_inicio
        )

        self.registro.boton_volver.clicked.connect(
            self.ir_inicio
        )

        self.login.boton_entrar.clicked.connect(
            self.validar_login
        )

        self.registro.boton_registrar.clicked.connect(
            self.registrar_usuario
        )

    def ir_inicio(self):

        self.paginas.setCurrentWidget(
            self.inicio
        )

    def ir_login(self):

        self.paginas.setCurrentWidget(
            self.login
        )

    def ir_registro(self):

        self.paginas.setCurrentWidget(
            self.registro
        )

    def validar_login(self):

        identificador = (
            self.login.usuario.text()
        )

        contrasena = (
            self.login.contrasena.text()
        )

        resultado = self.usuario_controller.login(
            identificador,
            contrasena
        )

        if isinstance(resultado, dict):

            self.usuario_actual = resultado

            rol = resultado["rol"]

            if rol == "ADMINISTRADOR":

                self.admin.actualizar_usuario(resultado)

                self.paginas.setCurrentWidget(self.admin)
                    
            elif rol == "SOCORRISTA":

                self.socorrista.actualizar_usuario(resultado)

                self.paginas.setCurrentWidget(self.socorrista)

            else:

                self.usuario.actualizar_usuario(
                    resultado
                )

                self.paginas.setCurrentWidget(
                    self.usuario
                )

        elif resultado == "BLOQUEADO":

            QMessageBox.warning(
                self,
                "Error",
                "Usuario bloqueado"
            )

        elif resultado == "CONTRASENA_INCORRECTA":

            QMessageBox.warning(
                self,
                "Error",
                "Contraseña incorrecta"
            )

        else:

            QMessageBox.warning(
                self,
                "Error",
                "Usuario no encontrado"
            )
    def registrar_usuario(self):

        resultado = self.usuario_controller.registrar_usuario(

            self.registro.nombre.text(),

            self.registro.apellidos.text(),

            self.registro.dni.text(),

            self.registro.telefono.text(),

            self.registro.correo.text(),

            self.registro.contrasena.text(),

            "USUARIO_REGISTRADO",

            self.registro.matricula.text()
        )

        if resultado is True:

            QMessageBox.information(
                self,
                "Registro",
                "Usuario registrado correctamente"
            )

            self.ir_inicio()

        elif resultado == "DNI_INVALIDO":

            QMessageBox.warning(
                self,
                "Error",
                "DNI inválido"
            )

        elif resultado == "TELEFONO_INVALIDO":

            QMessageBox.warning(
                self,
                "Error",
                "Teléfono inválido"
            )

        else:

            QMessageBox.warning(
                self,
                "Error",
                "Ya existe un usuario con ese correo"
            )