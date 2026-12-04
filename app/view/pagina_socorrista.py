from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout
)


class PaginaSocorrista(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Dashboard Socorrista"
        )

        self.info = QLabel(
            "Panel de control del socorrista"
        )

        self.boton_alertas = QPushButton(
            "Alertas"
        )

        self.boton_sombrillas = QPushButton(
            "Sombrillas"
        )

        self.boton_banderas = QPushButton(
            "Banderas"
        )

        self.boton_historico = QPushButton(
            "Histórico"
        )

        layout.addWidget(
            self.titulo
        )

        layout.addWidget(
            self.info
        )

        layout.addWidget(
            self.boton_alertas
        )

        layout.addWidget(
            self.boton_sombrillas
        )

        layout.addWidget(
            self.boton_banderas
        )

        layout.addWidget(
            self.boton_historico
        )

        self.setLayout(layout)

    def actualizar_usuario(
        self,
        usuario
    ):

        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )