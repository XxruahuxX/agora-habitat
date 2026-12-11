from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox,
    QSpinBox,
    QDateEdit,
    QTimeEdit
)

from PyQt6.QtCore import QDate, QTime


class PaginaReservaAcceso(QWidget):

    def __init__(self):

        super().__init__()

        layout_principal = QVBoxLayout()

        self.titulo = QLabel("Reservar Acceso a la Playa")

        grupo_reserva = QGroupBox("Datos de la Reserva")

        layout_reserva = QVBoxLayout()

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("dd/MM/yyyy")
        self.fecha.setMinimumDate(QDate.currentDate())
        self.fecha.setDate( QDate.currentDate())
        self.personas = QSpinBox()
        self.personas.setMinimum(1)
        self.personas.setMaximum(300)
        self.hora = QTimeEdit()
        self.hora.setDisplayFormat("HH:mm")
        self.hora.setTime(QTime(10, 0))


        layout_reserva.addWidget(QLabel("Fecha de acceso:"))
        layout_reserva.addWidget(self.fecha)
        layout_reserva.addWidget(QLabel("Número de personas:"))
        layout_reserva.addWidget(self.personas)
        layout_reserva.addWidget(QLabel("Hora prevista de llegada:"))
        layout_reserva.addWidget(self.hora)

        grupo_reserva.setLayout(layout_reserva)

        self.boton_reservar = QPushButton("Confirmar Reserva")
        self.boton_volver = QPushButton("Volver")

        layout_principal.addWidget(self.titulo)
        layout_principal.addWidget(grupo_reserva)
        layout_principal.addStretch()
        layout_principal.addWidget(self.boton_reservar)
        layout_principal.addWidget(self.boton_volver)
        self.setLayout(layout_principal)