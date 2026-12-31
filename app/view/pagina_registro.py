from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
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


class PaginaRegistro(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaRegistro")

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

        self.scroll.setObjectName(
            "scrollRegistro"
        )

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

        self.contenedor.setObjectName(
            "contenedorRegistro"
        )

        layout_contenedor = QVBoxLayout(
            self.contenedor
        )

        layout_contenedor.setContentsMargins(
            15, 20, 15, 20
        )

        layout_contenedor.addStretch()

        # PANEL CENTRAL
        self.panel_central = QFrame()

        self.panel_central.setObjectName(
            "panelRegistro"
        )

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
            40, 30, 40, 35
        )

        layout_central.setSpacing(16)

        # CABECERA
        cabecera = QHBoxLayout()
        cabecera.setSpacing(15)

        # LOGO
        self.logo = QLabel()
        self.logo.setFixedSize(65, 65)

        self.logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        if ruta_logo.exists():

            imagen = QPixmap(str(ruta_logo))

            self.logo.setPixmap(
                imagen.scaled(
                    60,
                    60,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        cabecera.addWidget(self.logo)

        # TÍTULO Y DESCRIPCIÓN
        textos_cabecera = QVBoxLayout()
        textos_cabecera.setSpacing(4)

        self.titulo = QLabel("Crear cuenta")
        self.titulo.setObjectName("tituloRegistro")

        self.descripcion = QLabel(
            "Ágora Hábitat · Registro de usuario"
        )

        self.descripcion.setObjectName(
            "descripcionRegistro"
        )

        self.descripcion.setWordWrap(True)

        textos_cabecera.addWidget(self.titulo)
        textos_cabecera.addWidget(self.descripcion)

        cabecera.addLayout(textos_cabecera)
        cabecera.addStretch()

        layout_central.addLayout(cabecera)

        # SEPARADOR
        separador = QFrame()

        separador.setObjectName(
            "separadorRegistro"
        )

        separador.setFixedHeight(1)

        layout_central.addWidget(separador)

        # FORMULARIO
        formulario = QGridLayout()

        formulario.setHorizontalSpacing(22)
        formulario.setVerticalSpacing(12)

        formulario.setColumnStretch(0, 1)
        formulario.setColumnStretch(1, 1)

        # CAMPOS
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText(
            "Introduce tu nombre"
        )

        self.apellidos = QLineEdit()
        self.apellidos.setPlaceholderText(
            "Introduce tus apellidos"
        )

        self.dni = QLineEdit()
        self.dni.setPlaceholderText("12345678A")

        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText("600 000 000")

        self.correo = QLineEdit()
        self.correo.setPlaceholderText(
            "correo@ejemplo.com"
        )

        self.matricula = QLineEdit()
        self.matricula.setPlaceholderText(
            "1234 ABC (opcional)"
        )

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText(
            "Introduce tu contraseña"
        )

        self.contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.repetir_contrasena = QLineEdit()

        self.repetir_contrasena.setPlaceholderText(
            "Repite tu contraseña"
        )

        self.repetir_contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        campos = [
            self.nombre,
            self.apellidos,
            self.dni,
            self.telefono,
            self.correo,
            self.matricula,
            self.contrasena,
            self.repetir_contrasena
        ]

        for campo in campos:
            campo.setMinimumHeight(45)

        # ETIQUETAS
        etiquetas = [
            QLabel("Nombre"),
            QLabel("Apellidos"),
            QLabel("DNI (8 números y letra)"),
            QLabel("Teléfono (9 cifras)"),
            QLabel("Correo electrónico"),
            QLabel("Matrícula del coche (opcional)"),
            QLabel("Contraseña"),
            QLabel("Repetir contraseña")
        ]

        for etiqueta in etiquetas:
            etiqueta.setObjectName("labelCampo")

        # FILA 1
        formulario.addWidget(etiquetas[0], 0, 0)
        formulario.addWidget(etiquetas[1], 0, 1)

        formulario.addWidget(self.nombre, 1, 0)
        formulario.addWidget(self.apellidos, 1, 1)

        # FILA 2
        formulario.addWidget(etiquetas[2], 2, 0)
        formulario.addWidget(etiquetas[3], 2, 1)

        formulario.addWidget(self.dni, 3, 0)
        formulario.addWidget(self.telefono, 3, 1)

        # FILA 3
        formulario.addWidget(etiquetas[4], 4, 0)
        formulario.addWidget(etiquetas[5], 4, 1)

        formulario.addWidget(self.correo, 5, 0)
        formulario.addWidget(self.matricula, 5, 1)

        # FILA 4
        formulario.addWidget(etiquetas[6], 6, 0)
        formulario.addWidget(etiquetas[7], 6, 1)

        formulario.addWidget(self.contrasena, 7, 0)
        formulario.addWidget(self.repetir_contrasena, 7, 1)

        layout_central.addLayout(formulario)

        # INFORMACIÓN
        self.informacion = QLabel(
            "Con tu cuenta podrás reservar acceso a la playa, "
            "sombrillas y plazas de aparcamiento. "
            "Las cuentas de socorrista y administrador "
            "las crea el administrador."
        )

        self.informacion.setObjectName(
            "informacionRegistro"
        )

        self.informacion.setWordWrap(True)

        layout_central.addWidget(self.informacion)

        # BOTONES
        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(12)

        self.boton_volver = QPushButton(
            "Volver al inicio de sesión"
        )

        self.boton_volver.setObjectName(
            "botonVolver"
        )

        self.boton_volver.setMinimumHeight(45)

        self.boton_registrar = QPushButton(
            "Crear cuenta"
        )

        self.boton_registrar.setObjectName(
            "botonRegistrar"
        )

        self.boton_registrar.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_volver)
        layout_botones.addWidget(self.boton_registrar)

        layout_central.addLayout(layout_botones)

        # REGISTRO CON ENTER
        for campo in campos:

            campo.returnPressed.connect(
                self.boton_registrar.click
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

            QWidget#paginaRegistro {
                background: transparent;
            }

            QScrollArea#scrollRegistro {
                background: transparent;
                border: none;
            }

            QWidget#contenedorRegistro {
                background: transparent;
            }

            QFrame#panelRegistro {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 24px;
            }

            QLabel#tituloRegistro {
                color: #08769B;
                font-size: 26px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionRegistro {
                color: #78909C;
                font-size: 13px;
                background: transparent;
            }

            QFrame#separadorRegistro {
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

            QLabel#informacionRegistro {
                background-color: #E7F3F8;
                color: #31566A;
                border-radius: 8px;
                padding: 12px;
                font-size: 12px;
            }

            QPushButton#botonRegistrar {
                background-color: #08769B;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }

            QPushButton#botonRegistrar:hover {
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
            850,
            max(300, ancho - 40)
        )

        self.panel_central.setFixedWidth(
            nuevo_ancho
        )

        if ancho < 600:

            self.panel_central.layout().setContentsMargins(
                18, 25, 18, 25
            )

        else:

            self.panel_central.layout().setContentsMargins(
                40, 30, 40, 35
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