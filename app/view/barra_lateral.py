from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QScrollArea,
    QFrame
)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap


class BarraLateral(QWidget):

    def __init__(self, rol):
        super().__init__()

        self.rol = rol
        self.botones = {}

        self.setObjectName("barraLateral")
        self.setFixedWidth(250)

        self.setStyleSheet("""

            QWidget#barraLateral {
                background-color: #0B2A43;
                border-right: 1px solid #16415F;
            }

            QScrollArea {
                background-color: #0B2A43;
                border: none;
            }

            QWidget#contenedorBarra {
                background-color: #0B2A43;
            }

            QLabel#logoBarra {
                background: transparent;
            }

            QLabel#tituloBarra {
                color: #FFFFFF;
                font-size: 21px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#subtituloBarra {
                color: #B8D1DF;
                font-size: 13px;
                background: transparent;
            }

            QPushButton#botonMenu {
                background-color: transparent;
                color: #FFFFFF;
                border: none;
                border-radius: 9px;
                text-align: left;
                padding: 10px 15px;
                font-size: 14px;
            }

            QPushButton#botonMenu:hover {
                background-color: #164B68;
                color: #FFFFFF;
            }

            QPushButton#botonMenu[activo="true"] {
                background-color: #2FB8B0;
                color: #FFFFFF;
                font-weight: bold;
            }

            QPushButton#botonMenu:disabled {
                color: #A0B4C0;
                background-color: transparent;
            }

            QPushButton#botonCerrarSesion {
                background-color: #FCE8E6;
                color: #B3261E;
                border: none;
                border-radius: 9px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#botonCerrarSesion:hover {
                background-color: #F8D7D4;
            }

        """)

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        # AREA DESPLAZABLE

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # CONTENEDOR

        contenedor = QWidget()
        contenedor.setObjectName("contenedorBarra")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(15, 25, 15, 20)
        layout.setSpacing(10)

        # LOGO

        logo = QLabel()
        logo.setObjectName("logoBarra")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        ruta_logo = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "logo.png"
        )

        if ruta_logo.exists():

            imagen = QPixmap(str(ruta_logo))

            logo.setPixmap(
                imagen.scaled(
                    85,
                    85,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        layout.addWidget(logo)

        # TITULO

        titulo = QLabel("Ágora Hábitat")
        titulo.setObjectName("tituloBarra")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(titulo)

        # ROL

        nombres_roles = {
            "USUARIO_REGISTRADO": "Área de usuario",
            "ADMINISTRADOR": "Administración",
            "SOCORRISTA": "Área de socorrista"
        }

        subtitulo = QLabel(
            nombres_roles.get(rol, "")
        )

        subtitulo.setObjectName("subtituloBarra")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(subtitulo)
        layout.addSpacing(25)

        # OPCIONES SEGUN EL ROL

        if rol == "USUARIO_REGISTRADO":

            opciones = [
                ("inicio", "Inicio"),
                ("acceso", "Reservar acceso"),
                ("sombrilla", "Reservar sombrilla"),
                ("aparcamiento", "Reservar aparcamiento"),
                ("reservas", "Mis reservas"),
                ("notificaciones", "Mis notificaciones"),
                ("perfil", "Mi perfil")
            ]

        elif rol == "ADMINISTRADOR":

            opciones = [
                ("inicio", "Inicio"),
                ("gestion", "Gestión de usuarios y personal"),
                ("recursos", "Gestión de recursos"),
                ("historial", "Historial de medidas")
            ]

        elif rol == "SOCORRISTA":

            opciones = [
                ("estado_playa", "Estado de la playa"),
                ("sombrillas", "Control de sombrillas"),
                ("alertas", "Alertas"),
                ("aparcamiento", "Reservar aparcamiento"),
                ("reservas", "Mis reservas")
            ]

        else:
            opciones = []

        # CREAR BOTONES

        for clave, texto in opciones:

            boton = QPushButton(texto)
            boton.setObjectName("botonMenu")

            boton.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            boton.setMinimumHeight(45)

            layout.addWidget(boton)

            self.botones[clave] = boton

        layout.addStretch()

        # CERRAR SESION

        self.boton_cerrar_sesion = QPushButton(
            "Cerrar sesión"
        )

        self.boton_cerrar_sesion.setObjectName(
            "botonCerrarSesion"
        )

        self.boton_cerrar_sesion.setMinimumHeight(45)

        layout.addWidget(self.boton_cerrar_sesion)

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

    # MARCAR OPCION ACTIVA

    def marcar_activo(self, clave):

        for nombre, boton in self.botones.items():

            boton.setProperty(
                "activo",
                "true" if nombre == clave else "false"
            )

            boton.style().unpolish(boton)
            boton.style().polish(boton)
            boton.update()

    def actualizar_notificaciones(self, cantidad):

        if "notificaciones" not in self.botones:
            return

        boton = self.botones["notificaciones"]

        if cantidad > 0:

            boton.setText(
                f"Mis notificaciones ({cantidad})"
            )

        else:

            boton.setText("Mis notificaciones")