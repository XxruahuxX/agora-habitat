from PyQt6.QtWidgets import (
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout
)


class PaginaInicio(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        titulo = QLabel(
            "Ágora Habitat"
        )

        boton_login = QPushButton(
            "Iniciar Sesión"
        )

        boton_registro = QPushButton(
            "Crear Cuenta"
        )

        layout.addWidget(titulo)
        layout.addWidget(boton_login)
        layout.addWidget(boton_registro)

        self.boton_login = boton_login
        self.boton_registro = boton_registro

        self.setLayout(layout)