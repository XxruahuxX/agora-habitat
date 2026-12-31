from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap


class PaginaLogin(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaLogin")

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)

        # AREA DESPLAZABLE

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setObjectName("scrollLogin")

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorLogin")

        layout_contenedor = QVBoxLayout(self.contenedor)
        layout_contenedor.setContentsMargins(20, 25, 20, 25)
        layout_contenedor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # PANEL CENTRAL

        self.panel_central = QFrame()
        self.panel_central.setObjectName("panelLogin")

        self.panel_central.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        layout_central = QVBoxLayout(self.panel_central)
        layout_central.setContentsMargins(45, 40, 45, 40)
        layout_central.setSpacing(18)

        # CABECERA CON LOGO

        cabecera = QHBoxLayout()
        cabecera.setSpacing(15)

        self.logo = QLabel()
        self.logo.setFixedSize(70, 70)
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        ruta_logo = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "logo.png"
        )

        if ruta_logo.exists():

            imagen = QPixmap(str(ruta_logo))

            self.logo.setPixmap(
                imagen.scaled(
                    65,
                    65,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        cabecera.addWidget(self.logo)

        # TITULO Y DESCRIPCION

        textos_cabecera = QVBoxLayout()
        textos_cabecera.setSpacing(4)

        self.titulo = QLabel("Iniciar sesión")
        self.titulo.setObjectName("tituloLogin")

        self.descripcion = QLabel(
            "Accede a tu cuenta de Ágora Hábitat"
        )
        self.descripcion.setObjectName("descripcionLogin")

        textos_cabecera.addWidget(self.titulo)
        textos_cabecera.addWidget(self.descripcion)

        cabecera.addLayout(textos_cabecera)
        cabecera.addStretch()

        layout_central.addLayout(cabecera)

        # LINEA SEPARADORA

        separador = QFrame()
        separador.setObjectName("separadorLogin")
        separador.setFixedHeight(1)

        layout_central.addWidget(separador)

        # CAMPO USUARIO

        self.label_usuario = QLabel("Correo electrónico o DNI")
        self.label_usuario.setObjectName("labelCampo")

        self.usuario = QLineEdit()
        self.usuario.setPlaceholderText(
            "Introduce tu correo electrónico o DNI"
        )
        self.usuario.setMinimumHeight(48)

        layout_central.addWidget(self.label_usuario)
        layout_central.addWidget(self.usuario)

        # CAMPO CONTRASEÑA

        self.label_contrasena = QLabel("Contraseña")
        self.label_contrasena.setObjectName("labelCampo")

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText(
            "Introduce tu contraseña"
        )

        self.contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.contrasena.setMinimumHeight(48)

        layout_central.addWidget(self.label_contrasena)
        layout_central.addWidget(self.contrasena)

        # ESPACIO

        layout_central.addSpacing(15)

        # MENSAJE INFORMATIVO

        self.informacion = QLabel(
            "Accede con tu cuenta para consultar el estado "
            "de la playa, gestionar tus reservas y utilizar "
            "los servicios de Ágora Hábitat."
        )

        self.informacion.setObjectName("informacionLogin")
        self.informacion.setWordWrap(True)
        self.informacion.setMinimumHeight(55)

        layout_central.addWidget(self.informacion)

        # BOTONES

        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(12)

        layout_botones.addStretch()

        # BOTON VOLVER

        self.boton_volver = QPushButton(
            "Volver al inicio"
        )

        self.boton_volver.setObjectName("botonVolver")
        self.boton_volver.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_volver)

        # BOTON ENTRAR

        self.boton_entrar = QPushButton("Iniciar sesión")
        self.boton_entrar.setObjectName("botonEntrar")
        self.boton_entrar.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_entrar)

        layout_central.addLayout(layout_botones)

        # INICIAR SESIÓN PULSANDO ENTER

        self.usuario.returnPressed.connect(
            self.boton_entrar.click
        )

        self.contrasena.returnPressed.connect(
            self.boton_entrar.click
        )

        # AÑADIR PANEL AL CONTENEDOR

        layout_contenedor.addWidget(
            self.panel_central,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.scroll.setWidget(self.contenedor)
        layout_principal.addWidget(self.scroll)

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaLogin {
                background-color: #FBF8F1;
            }

            QScrollArea#scrollLogin {
                background-color: #FBF8F1;
                border: none;
            }

            QWidget#contenedorLogin {
                background-color: #FBF8F1;
            }

            QFrame#panelLogin {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
            }

            QLabel#tituloLogin {
                color: #08769B;
                font-size: 26px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionLogin {
                color: #78909C;
                font-size: 13px;
                background: transparent;
            }

            QFrame#separadorLogin {
                background-color: #E5DDD0;
                border: none;
            }

            QLabel#labelCampo {
                color: #607D8B;
                font-size: 13px;
                font-weight: bold;
                background: transparent;
            }

            QLineEdit {
                background-color: #FFFFFF;
                border: 1px solid #D8D2C7;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
                color: #0B2A43;
            }

            QLineEdit:focus {
                border: 2px solid #08769B;
            }

            QLabel#informacionLogin {
                background-color: #E7F3F8;
                color: #31566A;
                border-radius: 8px;
                padding: 12px;
                font-size: 12px;
            }

            QPushButton#botonEntrar {
                background-color: #08769B;
                color: white;
                border: none;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 22px;
            }

            QPushButton#botonEntrar:hover {
                background-color: #065F7D;
            }

            QPushButton#botonVolver {
                background-color: #FFFFFF;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }

            QPushButton#botonVolver:hover {
                background-color: #E7F3F8;
            }

        """)

        # AJUSTAR TAMAÑO INICIAL

        self.actualizar_tamano_panel()

    # ADAPTAR EL FORMULARIO AL TAMAÑO DE LA VENTANA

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
            nuevo_ancho = ancho - 50

        # EVITAR QUE EL PANEL SUPERE EL ESPACIO DISPONIBLE

        nuevo_ancho = max(320, nuevo_ancho)

        self.panel_central.setFixedWidth(nuevo_ancho)