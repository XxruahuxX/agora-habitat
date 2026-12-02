from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout
)


class PaginaSocorrista(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        layout.addWidget(
            QLabel("Dashboard Socorrista")
        )

        self.setLayout(layout)