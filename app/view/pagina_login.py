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

from PyQt6.QtCore import Qt, QTimer

from PyQt6.QtGui import (
    QPixmap,
    QPainter,
    QColor
)


class PaginaLogin(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaLogin")

        # RECURSOS
        ruta_assets = (
            Path(__file__).resolve().parents[2]
            / "assets"
        )

        self.fondo = QPixmap(
            str(ruta_assets / "playa_fondo.jpg")
        )

        ruta_logo = ruta_assets / "logo.png"

        # LAYOUT PRINCIPAL
        layout_principal = QVBoxLayout(self)

        layout_principal.setContentsMargins(
            15, 15, 15, 15
        )

        # ÁREA DESPLAZABLE
        self.scroll = QScrollArea()

        self.scroll.setObjectName("scrollLogin")

        self.scroll.setWidgetResizable(True)

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll.setAutoFillBackground(False)

        self.scroll.viewport().setAutoFillBackground(
            False
        )

        # CONTENEDOR
        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorLogin")

        layout_contenedor = QVBoxLayout(
            self.contenedor
        )

        layout_contenedor.setContentsMargins(
            15, 20, 15, 20
        )

        layout_contenedor.addStretch()

        # PANEL CENTRAL
        self.panel_central = QFrame()
        self.panel_central.setObjectName("panelLogin")

        self.panel_central.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.panel_central.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Preferred
        )

        layout_central = QVBoxLayout(
            self.panel_central
        )

        layout_central.setContentsMargins(
            40, 35, 40, 35
        )

        layout_central.setSpacing(16)

        # CABECERA
        cabecera = QHBoxLayout()
        cabecera.setSpacing(15)

        # LOGO
        self.logo = QLabel()
        self.logo.setFixedSize(70, 70)

        self.logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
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

        # TÍTULO
        textos_cabecera = QVBoxLayout()
        textos_cabecera.setSpacing(6)

        self.titulo = QLabel("Iniciar sesión")
        self.titulo.setObjectName("tituloLogin")

        self.descripcion = QLabel(
            "Accede a tu cuenta de Ágora Hábitat"
        )

        self.descripcion.setObjectName(
            "descripcionLogin"
        )

        self.descripcion.setWordWrap(True)

        self.descripcion.setMinimumHeight(42)

        self.descripcion.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        textos_cabecera.addWidget(self.titulo)
        textos_cabecera.addWidget(self.descripcion)

        cabecera.addLayout(textos_cabecera)
        cabecera.addStretch()

        layout_central.addLayout(cabecera)

        # SEPARADOR
        separador = QFrame()
        separador.setObjectName("separadorLogin")
        separador.setFixedHeight(1)

        layout_central.addWidget(separador)

        # USUARIO
        self.label_usuario = QLabel(
            "Correo electrónico o DNI"
        )

        self.label_usuario.setObjectName("labelCampo")

        self.usuario = QLineEdit()

        self.usuario.setPlaceholderText(
            "Introduce tu correo electrónico o DNI"
        )

        self.usuario.setMinimumHeight(48)

        layout_central.addWidget(self.label_usuario)
        layout_central.addWidget(self.usuario)

        # CONTRASEÑA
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

        # RECUPERAR CONTRASEÑA
        self.boton_recuperar = QPushButton(
            "¿Has olvidado tu contraseña?"
        )

        self.boton_recuperar.setObjectName(
            "botonRecuperar"
        )

        self.boton_recuperar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        layout_central.addWidget(
            self.boton_recuperar,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        # MENSAJE INFORMATIVO
        self.informacion = QLabel(
            "Accede con tu cuenta para consultar el estado "
            "de la playa, gestionar tus reservas y utilizar "
            "los servicios de Ágora Hábitat."
        )

        self.informacion.setObjectName(
            "informacionLogin"
        )

        self.informacion.setWordWrap(True)

        layout_central.addWidget(self.informacion)

        # BOTONES
        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(12)

        self.boton_volver = QPushButton(
            "Volver al inicio"
        )

        self.boton_volver.setObjectName(
            "botonVolver"
        )

        self.boton_volver.setMinimumHeight(45)

        self.boton_entrar = QPushButton(
            "Iniciar sesión"
        )

        self.boton_entrar.setObjectName(
            "botonEntrar"
        )

        self.boton_entrar.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_volver)
        layout_botones.addWidget(self.boton_entrar)

        layout_central.addLayout(layout_botones)

        # INICIAR SESIÓN CON ENTER
        self.usuario.returnPressed.connect(
            self.boton_entrar.click
        )

        self.contrasena.returnPressed.connect(
            self.boton_entrar.click
        )

        # AÑADIR PANEL
        layout_contenedor.addWidget(
            self.panel_central,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        layout_contenedor.addStretch()

        self.scroll.setWidget(self.contenedor)

        layout_principal.addWidget(self.scroll)

        # ESTILOS
        self.configurar_estilos()

        QTimer.singleShot(
            0,
            self.actualizar_tamano_panel
        )

    def configurar_estilos(self):

        self.setStyleSheet("""

            QWidget#paginaLogin {
                background: transparent;
            }

            QScrollArea#scrollLogin {
                background: transparent;
                border: none;
            }

            QWidget#contenedorLogin {
                background: transparent;
            }

            QFrame#panelLogin {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 24px;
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

            QLabel#labelCampo {
                color: #607D8B;
                font-size: 13px;
                font-weight: bold;
                background: transparent;
            }

            QFrame#separadorLogin {
                background-color: #E5DDD0;
                border: none;
            }

            QLineEdit {
                background-color: #FFFFFF;
                border: 1px solid #D8D2C7;
                border-radius: 9px;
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
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }

            QPushButton#botonEntrar:hover {
                background-color: #065F7D;
            }

            QPushButton#botonVolver {
                background-color: white;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }

            QPushButton#botonVolver:hover {
                background-color: #E7F3F8;
            }

            QPushButton#botonRecuperar {
                background: transparent;
                border: none;
                color: #08769B;
                font-size: 13px;
                font-weight: bold;
                padding: 8px;
            }

            QPushButton#botonRecuperar:hover {
                color: #065F7D;
                text-decoration: underline;
            }

        """)

    # RESPONSIVE
    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.actualizar_tamano_panel()

    def actualizar_tamano_panel(self):

        if not hasattr(self, "scroll"):
            return

        ancho = self.scroll.viewport().width()

        if ancho <= 0:
            return

        nuevo_ancho = min(
            650,
            max(260, ancho - 40)
        )

        self.panel_central.setFixedWidth(
            nuevo_ancho
        )

        if ancho < 550:

            self.panel_central.layout().setContentsMargins(
                18, 25, 18, 25
            )

        else:

            self.panel_central.layout().setContentsMargins(
                40, 35, 40, 35
            )

    # FONDO DE PLAYA
    def paintEvent(self, event):

        painter = QPainter(self)

        if not self.fondo.isNull():

            imagen = self.fondo.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = (self.width() - imagen.width()) // 2
            y = (self.height() - imagen.height()) // 2

            painter.drawPixmap(x, y, imagen)

        else:

            painter.fillRect(
                self.rect(),
                QColor("#DCEEF2")
            )

        painter.end()