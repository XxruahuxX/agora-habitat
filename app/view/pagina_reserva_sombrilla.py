from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox,
    QComboBox,
    QDateEdit
)

from PyQt6.QtCore import QDate


class PaginaReservaSombrilla(QWidget):

    def __init__(self):

        super().__init__()

        layout_principal = QVBoxLayout()

        self.titulo = QLabel("Reservar Sombrilla")

        # DATOS DE LA RESERVA

        grupo_reserva = QGroupBox("Datos de la Reserva")

        layout_reserva = QVBoxLayout()

        # Fecha de reserva

        self.fecha = QDateEdit()

        self.fecha.setCalendarPopup(True)

        self.fecha.setDisplayFormat( "dd/MM/yyyy")

        self.fecha.setMinimumDate( QDate.currentDate())

        self.fecha.setDate( QDate.currentDate() )

        # Seleccionar sombrilla

        self.sombrilla = QComboBox()

        # Botones

        self.boton_reservar = QPushButton("Confirmar Reserva")

        self.boton_volver = QPushButton("Volver")

        # LAYOUT

        layout_reserva.addWidget(QLabel("Fecha de reserva:"))

        layout_reserva.addWidget(self.fecha)

        layout_reserva.addWidget(QLabel("Sombrilla disponible:"))

        layout_reserva.addWidget(self.sombrilla)

        grupo_reserva.setLayout(layout_reserva)

        layout_principal.addWidget( self.titulo)

        layout_principal.addWidget(grupo_reserva)

        layout_principal.addStretch()

        layout_principal.addWidget(self.boton_reservar)

        layout_principal.addWidget(self.boton_volver)

        self.setLayout(layout_principal)

    # Cargar las sombrillas disponibles

    def actualizar_sombrillas(self, sombrillas):

        self.sombrilla.clear()

        for sombrilla in sombrillas:

            self.sombrilla.addItem(
                f"Sombrilla {sombrilla['id']} - Fila {sombrilla['fila']}",
                sombrilla["id"]
            )