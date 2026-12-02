from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout
)


class PaginaAdmin(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        layout.addWidget(
            QLabel("Dashboard Administrador")
        )

        self.setLayout(layout)