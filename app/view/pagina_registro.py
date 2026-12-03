from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout
)


class PaginaRegistro(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        titulo = QLabel(
            "Crear Cuenta"
        )

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText(
            "Nombre"
        )

        self.apellidos = QLineEdit()
        self.apellidos.setPlaceholderText(
            "Apellidos"
        )

        self.dni = QLineEdit()
        self.dni.setPlaceholderText(
            "DNI"
        )

        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText(
            "Teléfono"
        )

        self.correo = QLineEdit()
        self.correo.setPlaceholderText(
            "Correo electrónico"
        )

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText(
            "Contraseña"
        )

        self.contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.matricula = QLineEdit()
        self.matricula.setPlaceholderText(
            "Matrícula (opcional)"
        )

        self.boton_registrar = QPushButton(
            "Registrar"
        )

        self.boton_volver = QPushButton(
            "Volver"
        )

        layout.addWidget(titulo)

        layout.addWidget(self.nombre)
        layout.addWidget(self.apellidos)
        layout.addWidget(self.dni)
        layout.addWidget(self.telefono)
        layout.addWidget(self.correo)
        layout.addWidget(self.contrasena)
        layout.addWidget(self.matricula)

        layout.addWidget(self.boton_registrar)
        layout.addWidget(self.boton_volver)

        self.setLayout(layout)