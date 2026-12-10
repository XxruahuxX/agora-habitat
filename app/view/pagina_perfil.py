from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox
)


class PaginaPerfil(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Perfil de Usuario"
        )

        grupo = QGroupBox(
            "Información personal"
        )

        layout_datos = QVBoxLayout()

        self.nombre = QLabel("Nombre: -")
        self.apellidos = QLabel("Apellidos: -")
        self.dni = QLabel("DNI: -")
        self.correo = QLabel("Correo: -")
        self.telefono = QLabel("Teléfono: -")
        self.matricula = QLabel("Matrícula: -")

        layout_datos.addWidget(self.nombre)
        layout_datos.addWidget(self.apellidos)
        layout_datos.addWidget(self.dni)
        layout_datos.addWidget(self.correo)
        layout_datos.addWidget(self.telefono)
        layout_datos.addWidget(self.matricula)

        grupo.setLayout(layout_datos)

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(self.titulo)
        layout.addWidget(grupo)
        layout.addWidget(self.boton_volver)

        self.setLayout(layout)

    def actualizar_usuario(
        self,
        usuario
    ):

        self.nombre.setText(
            f"Nombre: {usuario['nombre']}"
        )

        self.apellidos.setText(
            f"Apellidos: {usuario['apellidos']}"
        )

        self.dni.setText(
            f"DNI: {usuario['dni']}"
        )

        self.correo.setText(
            f"Correo: {usuario['correo']}"
        )

        self.telefono.setText(
            f"Teléfono: {usuario['telefono']}"
        )

        self.matricula.setText(
            f"Matrícula: {usuario['matricula']}"
        )