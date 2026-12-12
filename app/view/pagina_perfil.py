from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt


class PaginaPerfil(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaPerfil")

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # AREA DESPLAZABLE

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # CONTENEDOR

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorPerfil")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 30, 25, 30)
        layout.setSpacing(20)

        # TITULO

        self.titulo = QLabel("Mi perfil")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta la información asociada a tu cuenta."
        )
        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # PANEL CENTRAL

        self.panel = QFrame()
        self.panel.setObjectName("panelPerfil")

        self.panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        layout_panel = QVBoxLayout(self.panel)
        layout_panel.setContentsMargins(30, 30, 30, 30)
        layout_panel.setSpacing(15)

        # TITULO DEL PANEL

        titulo_panel = QLabel("Información personal")
        titulo_panel.setObjectName("tituloPanel")

        layout_panel.addWidget(titulo_panel)

        # DATOS PERSONALES

        self.nombre = QLabel("Nombre: -")
        self.apellidos = QLabel("Apellidos: -")
        self.dni = QLabel("DNI: -")
        self.correo = QLabel("Correo: -")
        self.telefono = QLabel("Teléfono: -")
        self.matricula = QLabel("Matrícula: -")

        datos = [
            self.nombre,
            self.apellidos,
            self.dni,
            self.correo,
            self.telefono,
            self.matricula
        ]

        for dato in datos:

            dato.setObjectName("datoPerfil")
            dato.setWordWrap(True)

            layout_panel.addWidget(dato)

        # BOTONES

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_volver = QPushButton("Volver")
        self.boton_volver.setObjectName("botonSecundario")
        self.boton_volver.setMinimumHeight(45)

        botones.addWidget(self.boton_volver)

        layout_panel.addLayout(botones)

        # AÑADIR PANEL

        layout.addWidget(
            self.panel,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        layout.addStretch()

        self.scroll.setWidget(self.contenedor)
        layout_principal.addWidget(self.scroll)

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaPerfil,
            QWidget#contenedorPerfil {
                background-color: #FBF8F1;
            }

            QScrollArea {
                background-color: #FBF8F1;
                border: none;
            }

            QLabel#tituloPagina {
                color: #08769B;
                font-size: 28px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionPagina {
                color: #607D8B;
                font-size: 15px;
                background: transparent;
            }

            QFrame#panelPerfil {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
            }

            QLabel#tituloPanel {
                color: #0B2A43;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#datoPerfil {
                color: #34495E;
                font-size: 15px;
                background: transparent;
                padding: 10px;
                border-bottom: 1px solid #E5DDD0;
            }

            QPushButton#botonSecundario {
                background-color: #FFFFFF;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#botonSecundario:hover {
                background-color: #E7F3F8;
            }

        """)

        self.actualizar_tamano_panel()

    # ADAPTAR PANEL A LA VENTANA

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.actualizar_tamano_panel()

    def actualizar_tamano_panel(self):

        ancho = self.scroll.viewport().width()

        if ancho >= 1400:
            nuevo_ancho = int(ancho * 0.75)

        elif ancho >= 900:
            nuevo_ancho = int(ancho * 0.85)

        else:
            nuevo_ancho = ancho - 70

        nuevo_ancho = max(1, nuevo_ancho)

        self.panel.setFixedWidth(nuevo_ancho)

    # ACTUALIZAR DATOS DEL USUARIO

    def actualizar_usuario(self, usuario):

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