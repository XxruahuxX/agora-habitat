from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QGroupBox
)


class PaginaSocorrista(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Dashboard Socorrista"
        )

        # ESTADO PLAYA

        grupo_playa = QGroupBox("Estado Playa")

        layout_playa = QVBoxLayout()

        self.bandera = QLabel("Bandera: -")

        self.aforo = QLabel("Aforo: -")

        self.viento = QLabel("Viento: -")

        self.luz = QLabel( "Luz: -")

        layout_playa.addWidget(self.bandera)

        layout_playa.addWidget( self.aforo)

        layout_playa.addWidget(self.viento)

        layout_playa.addWidget(
            self.luz
        )

        grupo_playa.setLayout(
            layout_playa
        )

        # SOMBRILLAS
       
        grupo_sombrillas = QGroupBox(
            "Sombrillas"
        )

        layout_sombrillas = QVBoxLayout()

        self.libres = QLabel(
            "Libres: 0"
        )

        self.reservadas = QLabel(
            "Reservadas: 0"
        )

        self.cerradas = QLabel(
            "Cerradas: 0"
        )

        layout_sombrillas.addWidget(
            self.libres
        )

        layout_sombrillas.addWidget(
            self.reservadas
        )

        layout_sombrillas.addWidget(
            self.cerradas
        )

        grupo_sombrillas.setLayout(
            layout_sombrillas
        )
     
        # ALERTAS
       
        grupo_alertas = QGroupBox(
            "Alertas"
        )

        layout_alertas = QVBoxLayout()

        self.total_alertas = QLabel(
            "Alertas: 0"
        )

        self.ultima_alerta = QLabel(
            "Última alerta: -"
        )

        layout_alertas.addWidget(
            self.total_alertas
        )

        layout_alertas.addWidget(
            self.ultima_alerta
        )

        grupo_alertas.setLayout(
            layout_alertas
        )

        layout.addWidget(
            self.titulo
        )

        layout.addWidget(
            grupo_playa
        )

        layout.addWidget(
            grupo_sombrillas
        )

        layout.addWidget(
            grupo_alertas
        )

        layout.addStretch()

        self.setLayout(layout)

    def actualizar_usuario(
        self,
        usuario
    ):

        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )

    def actualizar_estado(
        self,
        bandera,
        aforo,
        viento,
        luz
    ):

        self.bandera.setText(
            f"Bandera: {bandera}"
        )

        self.aforo.setText(
            f"Aforo: {aforo}"
        )

        self.viento.setText(
            f"Viento: {viento} km/h"
        )

        self.luz.setText(
            f"Luz: {luz} lux"
        )

    def actualizar_sombrillas(
        self,
        libres,
        reservadas,
        cerradas
    ):

        self.libres.setText(
            f"Libres: {libres}"
        )

        self.reservadas.setText(
            f"Reservadas: {reservadas}"
        )

        self.cerradas.setText(
            f"Cerradas: {cerradas}"
        )

    def actualizar_alertas(
        self,
        total,
        ultima
    ):

        self.total_alertas.setText(
            f"Alertas: {total}"
        )

        self.ultima_alerta.setText(
            f"Última alerta: {ultima}"
        )
