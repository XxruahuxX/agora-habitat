from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QLineEdit
)

class PaginaReservas(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Mis Reservas"
        )

        self.reservas = QTextEdit()

        self.reservas.setReadOnly(
            True
        )
        self.id_reserva = QLineEdit()

        self.id_reserva.setPlaceholderText(
            "Introduce el ID de la reserva"
        )

        self.boton_cancelar = QPushButton(
            "Cancelar Reserva"
        )

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(
            self.titulo
        )

        layout.addWidget(
            self.reservas
        )
        layout.addWidget(
            self.id_reserva
        )

        layout.addWidget(
            self.boton_cancelar
        )

        layout.addWidget(
            self.boton_volver
        )

        self.setLayout(layout)

    def actualizar_reservas(
        self,
        reservas
    ):

        if not reservas:

            self.reservas.setText(
                "No tienes reservas."
            )

            return

        texto = ""

        for reserva in reservas:

            texto += (
                f"Reserva: {reserva['id']}\n"
            )

            texto += (
                f"Tipo: {reserva['tipo']}\n"
            )

            texto += (
                f"Estado: {reserva['estado']}\n"
            )

            texto += (
                f"Fecha: {reserva['dia']}\n"
            )

            texto += (
                "\n------------------\n\n"
            )

        self.reservas.setText(
            texto
        )