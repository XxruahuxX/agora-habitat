from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox
)


class PaginaAdmin(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel( "Dashboard Administrador")

        grupo_estadisticas = QGroupBox("Estadísticas del Sistema")

        layout_stats = QVBoxLayout()

        self.usuarios = QLabel("Usuarios registrados: 0")

        self.reservas = QLabel("Reservas totales: 0")

        self.alertas = QLabel("Alertas: 0")

        self.max_viento = QLabel("Viento máximo: 0 km/h")

        self.media_viento = QLabel("Media viento: 0 km/h")

        self.media_luz = QLabel("Media luz: 0 lux")

        self.estado_farolas = QLabel("Estado farolas: APAGADAS")

        layout_stats.addWidget(self.usuarios)

        layout_stats.addWidget(self.reservas)

        layout_stats.addWidget(self.alertas)

        layout_stats.addWidget(self.max_viento)

        layout_stats.addWidget(self.media_viento)

        layout_stats.addWidget(self.media_luz)

        layout_stats.addWidget(self.estado_farolas)

        grupo_estadisticas.setLayout(layout_stats)

        layout.addWidget(self.titulo)

        layout.addWidget(grupo_estadisticas)

        self.boton_gestion_personal = QPushButton("Gestionar Personal")

        self.boton_gestion_usuarios = QPushButton("Gestionar Usuarios")

        layout.addWidget(self.boton_gestion_personal)

        layout.addWidget(self.boton_gestion_usuarios)

        layout.addStretch()

        self.setLayout(layout)

    def actualizar_usuario(self,usuario):

        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )

    def actualizar_estadisticas(self,usuarios,reservas,alertas,max_viento,media_viento,media_luz,estado_farolas):

        self.usuarios.setText(f"Usuarios registrados: {usuarios}")

        self.reservas.setText(f"Reservas totales: {reservas}")

        self.alertas.setText(f"Alertas: {alertas}")

        self.max_viento.setText(f"Viento máximo: {max_viento} km/h")

        self.media_viento.setText(f"Media viento: {media_viento} km/h")

        self.media_luz.setText(f"Media luz: {media_luz} lux")

        self.estado_farolas.setText(f"Estado farolas: {estado_farolas}")