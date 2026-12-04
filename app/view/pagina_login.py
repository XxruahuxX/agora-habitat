from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout
)


class PaginaLogin(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        titulo = QLabel(
            "Iniciar Sesión"
        )

        self.usuario = QLineEdit()

        self.usuario.setPlaceholderText(
            "Correo o DNI"
        )

        self.contrasena = QLineEdit()

        self.contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.contrasena.setPlaceholderText(
            "Contraseña"
        )

        self.boton_entrar = QPushButton(
            "Entrar"
        )

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(titulo)
        layout.addWidget(self.usuario)
        layout.addWidget(self.contrasena)
        layout.addWidget(self.boton_entrar)
        layout.addWidget(self.boton_volver)

        self.setLayout(layout)
