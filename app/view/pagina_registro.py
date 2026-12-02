from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout
)


class PaginaRegistro(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        titulo = QLabel(
            "Registro"
        )

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(titulo)
        layout.addWidget(self.boton_volver)

        self.setLayout(layout)