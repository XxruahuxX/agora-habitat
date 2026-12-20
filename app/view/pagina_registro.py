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

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap


class PaginaRegistro(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaRegistro")

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)

        # AREA DESPLAZABLE

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setObjectName("scrollRegistro")
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorRegistro")

        layout_contenedor = QVBoxLayout(self.contenedor)
        layout_contenedor.setContentsMargins(20, 25, 20, 25)
        layout_contenedor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # PANEL CENTRAL

        self.panel_central = QFrame()
        self.panel_central.setObjectName("panelRegistro")

        self.panel_central.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        layout_central = QVBoxLayout(self.panel_central)
        layout_central.setContentsMargins(40, 30, 40, 35)
        layout_central.setSpacing(18)

        # CABECERA

        cabecera = QHBoxLayout()
        cabecera.setSpacing(15)

        # LOGO

        self.logo = QLabel()
        self.logo.setFixedSize(65, 65)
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
                    60,
                    60,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        cabecera.addWidget(self.logo)

        # TITULO Y DESCRIPCION

        textos_cabecera = QVBoxLayout()
        textos_cabecera.setSpacing(4)

        self.titulo = QLabel("Crear cuenta")
        self.titulo.setObjectName("tituloRegistro")

        self.descripcion = QLabel(
            "Ágora Hábitat · Registro de usuario"
        )
        self.descripcion.setObjectName("descripcionRegistro")

        textos_cabecera.addWidget(self.titulo)
        textos_cabecera.addWidget(self.descripcion)

        cabecera.addLayout(textos_cabecera)
        cabecera.addStretch()

        layout_central.addLayout(cabecera)

        # LINEA SEPARADORA

        separador = QFrame()
        separador.setObjectName("separadorRegistro")
        separador.setFixedHeight(1)

        layout_central.addWidget(separador)

        # FORMULARIO

        formulario = QGridLayout()
        formulario.setHorizontalSpacing(22)
        formulario.setVerticalSpacing(12)

        formulario.setColumnStretch(0, 1)
        formulario.setColumnStretch(1, 1)

        # NOMBRE

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Introduce tu nombre")

        # APELLIDOS

        self.apellidos = QLineEdit()
        self.apellidos.setPlaceholderText("Introduce tus apellidos")

        # DNI

        self.dni = QLineEdit()
        self.dni.setPlaceholderText("12345678A")

        # TELEFONO

        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText("600 000 000")

        # CORREO

        self.correo = QLineEdit()
        self.correo.setPlaceholderText("correo@ejemplo.com")

        # MATRICULA

        self.matricula = QLineEdit()
        self.matricula.setPlaceholderText("1234 ABC (opcional)")

        # CONTRASEÑA

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText("Introduce tu contraseña")
        self.contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        # REPETIR CONTRASEÑA

        self.repetir_contrasena = QLineEdit()
        self.repetir_contrasena.setPlaceholderText(
            "Repite tu contraseña"
        )
        self.repetir_contrasena.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        # ALTURA DE LOS CAMPOS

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

        label_nombre = QLabel("Nombre")
        label_apellidos = QLabel("Apellidos")
        label_dni = QLabel("DNI (8 números y letra)")
        label_telefono = QLabel("Teléfono (9 cifras)")
        label_correo = QLabel("Correo electrónico")
        label_matricula = QLabel("Matrícula del coche (opcional)")
        label_contrasena = QLabel("Contraseña")
        label_repetir = QLabel("Repetir contraseña")

        etiquetas = [
            label_nombre,
            label_apellidos,
            label_dni,
            label_telefono,
            label_correo,
            label_matricula,
            label_contrasena,
            label_repetir
        ]

        for etiqueta in etiquetas:
            etiqueta.setObjectName("labelCampo")

        # FILA 1

        formulario.addWidget(label_nombre, 0, 0)
        formulario.addWidget(label_apellidos, 0, 1)

        formulario.addWidget(self.nombre, 1, 0)
        formulario.addWidget(self.apellidos, 1, 1)

        # FILA 2

        formulario.addWidget(label_dni, 2, 0)
        formulario.addWidget(label_telefono, 2, 1)

        formulario.addWidget(self.dni, 3, 0)
        formulario.addWidget(self.telefono, 3, 1)

        # FILA 3

        formulario.addWidget(label_correo, 4, 0)
        formulario.addWidget(label_matricula, 4, 1)

        formulario.addWidget(self.correo, 5, 0)
        formulario.addWidget(self.matricula, 5, 1)

        # FILA 4

        formulario.addWidget(label_contrasena, 6, 0)
        formulario.addWidget(label_repetir, 6, 1)

        formulario.addWidget(self.contrasena, 7, 0)
        formulario.addWidget(self.repetir_contrasena, 7, 1)

        layout_central.addLayout(formulario)

        # MENSAJE INFORMATIVO

        self.informacion = QLabel(
            "Con tu cuenta podrás reservar acceso a la playa, "
            "sombrillas y plazas de aparcamiento. "
            "Las cuentas de socorrista y administrador "
            "las crea el administrador."
        )

        self.informacion.setObjectName("informacionRegistro")
        self.informacion.setWordWrap(True)
        self.informacion.setMinimumHeight(55)

        layout_central.addWidget(self.informacion)

        # BOTONES

        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(12)

        layout_botones.addStretch()

        # BOTON VOLVER

        self.boton_volver = QPushButton(
            "Volver al inicio de sesión"
        )
        self.boton_volver.setObjectName("botonVolver")
        self.boton_volver.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_volver)

        # BOTON REGISTRAR

        self.boton_registrar = QPushButton("Crear cuenta")
        self.boton_registrar.setObjectName("botonRegistrar")
        self.boton_registrar.setMinimumHeight(45)

        layout_botones.addWidget(self.boton_registrar)

        layout_central.addLayout(layout_botones)

        # CREAR CUENTA PULSANDO ENTER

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

            campo.returnPressed.connect(
                self.boton_registrar.click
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

            QWidget#paginaRegistro {
                background-color: #FBF8F1;
            }

            QScrollArea#scrollRegistro {
                background-color: #FBF8F1;
                border: none;
            }

            QWidget#contenedorRegistro {
                background-color: #FBF8F1;
            }

            QFrame#panelRegistro {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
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
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 22px;
            }

            QPushButton#botonRegistrar:hover {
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