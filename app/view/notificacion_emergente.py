from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QHBoxLayout,
    QPushButton,
    QSizePolicy
)

from PyQt6.QtCore import Qt, QTimer


class NotificacionEmergente(QFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.setObjectName("notificacionEmergente")

        self.setFixedWidth(360)
        self.setMinimumHeight(75)

        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Preferred
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        # LAYOUT

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 12, 12, 12)
        layout.setSpacing(12)

        # ICONO

        self.icono = QLabel("✓")
        self.icono.setObjectName("iconoNotificacion")
        self.icono.setFixedWidth(25)

        layout.addWidget(self.icono)

        # MENSAJE

        self.mensaje = QLabel("")
        self.mensaje.setObjectName("mensajeNotificacion")
        self.mensaje.setWordWrap(True)

        layout.addWidget(self.mensaje, 1)

        # CERRAR

        self.boton_cerrar = QPushButton("×")
        self.boton_cerrar.setObjectName("cerrarNotificacion")
        self.boton_cerrar.setFixedSize(25, 25)

        self.boton_cerrar.clicked.connect(self.hide)

        layout.addWidget(self.boton_cerrar)

        # TEMPORIZADOR

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)

        self.hide()

    def mostrar(self, mensaje, tipo="exito"):

        self.mensaje.setText(mensaje)

        if tipo == "exito":

            fondo = "#E3F5ED"
            borde = "#2FB8B0"
            texto = "#237A57"
            icono = "✓"

        elif tipo == "error":

            fondo = "#FCE8E6"
            borde = "#C84C4C"
            texto = "#A93838"
            icono = "✕"

        else:

            fondo = "#FFF4DD"
            borde = "#E3A33D"
            texto = "#8A5A12"
            icono = "!"

        self.icono.setText(icono)

        self.setStyleSheet(f"""
            QFrame#notificacionEmergente {{
                background-color: {fondo};
                border: 1px solid {borde};
                border-radius: 12px;
            }}

            QLabel#iconoNotificacion {{
                color: {texto};
                font-size: 22px;
                font-weight: bold;
                background: transparent;
                border: none;
            }}

            QLabel#mensajeNotificacion {{
                color: {texto};
                font-size: 14px;
                font-weight: bold;
                background: transparent;
                border: none;
            }}

            QPushButton#cerrarNotificacion {{
                color: {texto};
                background: transparent;
                border: none;
                font-size: 20px;
            }}

            QPushButton#cerrarNotificacion:hover {{
                background-color: {borde};
                color: white;
                border-radius: 5px;
            }}
        """)

        self.adjustSize()
        self.recolocar()

        self.show()
        self.raise_()

        self.timer.start(4000)

    def recolocar(self):

        if self.parent() is None:
            return

        margen = 25

        ancho_disponible = self.parent().width()

        self.setFixedWidth(
            min(360, max(1, ancho_disponible - 2 * margen))
        )

        self.adjustSize()

        x = self.parent().width() - self.width() - margen
        y = 35

        self.move(max(0, x), y)