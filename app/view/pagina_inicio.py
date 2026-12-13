from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame
)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QColor


class PaginaInicio(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaInicio")

        # RUTAS

        ruta_assets = Path(__file__).resolve().parents[2] / "assets"

        ruta_logo = ruta_assets / "logo.png"
        ruta_fondo = ruta_assets / "playa_fondo.jpg"

        # IMAGEN DE FONDO

        self.fondo = QPixmap(str(ruta_fondo))

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(20, 30, 20, 30)
        layout_principal.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # PANEL CENTRAL

        panel_central = QFrame()
        panel_central.setObjectName("panelCentral")
        panel_central.setFixedWidth(470)
        panel_central.setMaximumHeight(650)

        layout_central = QVBoxLayout(panel_central)
        layout_central.setContentsMargins(45, 40, 45, 40)
        layout_central.setSpacing(18)

        # LOGO

        self.logo = QLabel()
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if ruta_logo.exists():

            imagen = QPixmap(str(ruta_logo))

            self.logo.setPixmap(
                imagen.scaled(
                    160,
                    160,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        layout_central.addWidget(self.logo)

        # TEXTOS

        self.titulo = QLabel("Bienvenido a Ágora Hábitat")
        self.titulo.setObjectName("tituloInicio")
        self.titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.titulo.setWordWrap(True)

        self.descripcion = QLabel("Tu playa, más inteligente")
        self.descripcion.setObjectName("descripcionInicio")
        self.descripcion.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.eslogan = QLabel(
            "Vivir en comunidad, a pie de playa."
        )
        self.eslogan.setObjectName("esloganInicio")
        self.eslogan.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_central.addWidget(self.titulo)
        layout_central.addWidget(self.descripcion)
        layout_central.addWidget(self.eslogan)

        layout_central.addSpacing(25)

        # BOTONES

        self.boton_login = QPushButton("Iniciar sesión")
        self.boton_login.setObjectName("botonPrincipal")

        self.boton_registro = QPushButton("Crear cuenta")
        self.boton_registro.setObjectName("botonSecundario")

        self.boton_login.setMinimumHeight(50)
        self.boton_registro.setMinimumHeight(50)

        layout_central.addWidget(self.boton_login)
        layout_central.addWidget(self.boton_registro)

        # AÑADIR PANEL AL CENTRO

        layout_principal.addWidget(
            panel_central,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        # ESTILOS

        self.setStyleSheet("""
            QWidget#paginaInicio {
                background: transparent;
            }

            QFrame#panelCentral {
                background-color: rgba(255, 255, 255, 235);
                border-radius: 24px;
            }

            QLabel#tituloInicio {
                color: #0B2A43;
                font-size: 28px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionInicio {
                color: #0B6E99;
                font-size: 20px;
                background: transparent;
            }

            QLabel#esloganInicio {
                color: #555555;
                font-size: 15px;
                background: transparent;
            }

            QPushButton#botonPrincipal {
                background-color: #0B6E99;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
                padding: 12px;
            }

            QPushButton#botonPrincipal:hover {
                background-color: #095A7D;
            }

            QPushButton#botonSecundario {
                background-color: #2FB8B0;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
                padding: 12px;
            }

            QPushButton#botonSecundario:hover {
                background-color: #249B94;
            }
        """)

    # DIBUJAR FONDO DE PLAYA

    def paintEvent(self, event):

        painter = QPainter(self)

        if not self.fondo.isNull():

            imagen_escalada = self.fondo.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = (self.width() - imagen_escalada.width()) // 2
            y = (self.height() - imagen_escalada.height()) // 2

            painter.drawPixmap(x, y, imagen_escalada)

        else:

            painter.fillRect(
                self.rect(),
                QColor("#DCEEF2")
            )

        painter.end()