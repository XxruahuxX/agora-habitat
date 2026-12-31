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

        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Preferred
        )

        # LAYOUT PRINCIPAL
        self.layout_principal = QHBoxLayout(self)
        self.layout_principal.setContentsMargins(
            18, 16, 12, 16
        )
        self.layout_principal.setSpacing(12)

        # ICONO
        self.icono = QLabel("✓")
        self.icono.setObjectName("iconoNotificacion")
        self.icono.setFixedWidth(25)

        self.icono.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.layout_principal.addWidget(
            self.icono,
            alignment=Qt.AlignmentFlag.AlignVCenter
        )

        # MENSAJE
        self.mensaje = QLabel("")
        self.mensaje.setObjectName("mensajeNotificacion")

        self.mensaje.setWordWrap(True)

        self.mensaje.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        self.mensaje.setAlignment(
            Qt.AlignmentFlag.AlignVCenter
            | Qt.AlignmentFlag.AlignLeft
        )

        self.layout_principal.addWidget(
            self.mensaje, 1
        )

        # BOTÓN CERRAR
        self.boton_cerrar = QPushButton("×")
        self.boton_cerrar.setObjectName("cerrarNotificacion")
        self.boton_cerrar.setFixedSize(25, 25)

        self.boton_cerrar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.boton_cerrar.clicked.connect(self.hide)

        self.layout_principal.addWidget(
            self.boton_cerrar,
            alignment=Qt.AlignmentFlag.AlignVCenter
        )

        # TEMPORIZADOR
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)

        self.hide()

    def mostrar(self, mensaje, tipo="exito"):

        self.timer.stop()

        # CONFIGURAR MENSAJE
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

        # ESTILOS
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

        # CALCULAR ANCHO DISPONIBLE
        margen = 25

        ancho_padre = self.parent().width()

        ancho = min(
            360,
            max(150, ancho_padre - margen * 2)
        )

        self.setFixedWidth(ancho)

        # ACTUALIZAR LAYOUT
        self.mensaje.updateGeometry()

        self.layout_principal.invalidate()
        self.layout_principal.activate()

        # CALCULAR ALTURA NECESARIA
        margenes = self.layout_principal.contentsMargins()

        ancho_texto = (
            ancho
            - margenes.left()
            - margenes.right()
            - self.icono.width()
            - self.boton_cerrar.width()
            - self.layout_principal.spacing() * 2
        )

        ancho_texto = max(50, ancho_texto)

        self.mensaje.setFixedWidth(ancho_texto)

        # Calcular altura real del texto
        altura_texto = self.mensaje.heightForWidth(
            ancho_texto
        )

        altura = max(
            75,
            altura_texto
            + margenes.top()
            + margenes.bottom()
            + 4
        )

        self.setFixedHeight(altura)

        # RECOLOCAR
        self.recolocar()

        # MOSTRAR
        self.show()
        self.raise_()

        # TEMPORIZADOR
        self.timer.start(6000)

    def recolocar(self):

        if self.parent() is None:
            return

        margen = 25

        ancho_padre = self.parent().width()

        x = ancho_padre - self.width() - margen
        y = 35

        self.move(
            max(0, x),
            y
        )