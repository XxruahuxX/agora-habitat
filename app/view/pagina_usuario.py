from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QFrame
)


class PaginaUsuario(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel("Bienvenido")

        separador = QFrame()
        separador.setFrameShape(QFrame.Shape.HLine)

        self.bandera = QLabel("Bandera: VERDE")
        self.aforo = QLabel("Aforo: 87")
        self.viento = QLabel("Viento: 22.2 km/h")
        self.luz = QLabel("Luz: 123.0 lux")

        self.boton_reservas = QPushButton("Mis Reservas")
        self.boton_sombrilla = QPushButton("Reservar Sombrilla")
        self.boton_aparcamiento = QPushButton("Reservar Aparcamiento")
        self.boton_estado_playa = QPushButton("Estado Playa")
        self.boton_perfil = QPushButton("Perfil")

        layout.addWidget(self.titulo)
        layout.addWidget(separador)

        layout.addWidget(self.bandera)
        layout.addWidget(self.aforo)
        layout.addWidget(self.viento)
        layout.addWidget(self.luz)

        layout.addStretch()

        layout.addWidget(self.boton_reservas)
        layout.addWidget(self.boton_sombrilla)
        layout.addWidget(self.boton_aparcamiento)
        layout.addWidget(self.boton_estado_playa)
        layout.addWidget(self.boton_perfil)

        self.setLayout(layout)

    def actualizar_usuario(self, usuario):
        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )