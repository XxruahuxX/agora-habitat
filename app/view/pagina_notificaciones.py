from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout
)


class PaginaNotificaciones(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Mis Notificaciones"
        )

        self.notificaciones = QTextEdit()

        self.notificaciones.setReadOnly(
            True
        )

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(
            self.titulo
        )

        layout.addWidget(
            self.notificaciones
        )

        layout.addWidget(
            self.boton_volver
        )

        self.setLayout(layout)

    def actualizar_notificaciones(
        self,
        notificaciones
    ):

        if not notificaciones:

            self.notificaciones.setText(
                "No tienes notificaciones."
            )

            return

        texto = ""

        for notificacion in notificaciones:

            texto += (
                f"ID: {notificacion['id']}\n"
            )

            texto += (
                f"Fecha: {notificacion['fecha']}\n"
            )

            texto += (
                f"Mensaje: {notificacion['mensaje']}\n"
            )

            texto += (
                "\n------------------\n\n"
            )

        self.notificaciones.setText(
            texto
        )