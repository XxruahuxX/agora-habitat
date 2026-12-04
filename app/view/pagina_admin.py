from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout
)


class PaginaAdmin(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel(
            "Dashboard Administrador"
        )

        self.boton_usuarios = QPushButton(
            "Usuarios"
        )

        self.boton_socorristas = QPushButton(
            "Socorristas"
        )

        self.boton_reservas = QPushButton(
            "Reservas"
        )

        self.boton_historico = QPushButton(
            "Histórico"
        )

        self.boton_configuracion = QPushButton(
            "Configuración"
        )

        self.boton_roles = QPushButton(
            "Gestión de Roles"
        )

        layout.addWidget(
            self.titulo
        )

        layout.addWidget(
            self.boton_usuarios
        )

        layout.addWidget(
            self.boton_socorristas
        )

        layout.addWidget(
            self.boton_reservas
        )

        layout.addWidget(
            self.boton_historico
        )

        layout.addWidget(
            self.boton_configuracion
        )

        layout.addWidget(
            self.boton_roles
        )

        self.setLayout(layout)

    def actualizar_usuario(
        self,
        usuario
    ):

        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )