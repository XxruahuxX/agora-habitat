import math

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QPainterPath


class BanderaAnimada(QWidget):

    COLORES = {
        "VERDE": "#1E8E5A",
        "AMARILLA": "#E3A21A",
        "ROJA": "#D9442B"
    }

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(130, 110)

        self.estado = None
        self.fase = 0.0

        self.color_actual = QColor("#8A97A0")
        self.color_origen = QColor("#8A97A0")
        self.color_destino = QColor("#8A97A0")

        self.progreso = 1.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animar)
        self.timer.start(40)

    def cambiar_estado(self, estado):

        estado = str(estado).upper()

        if estado == self.estado:
            return

        self.estado = estado

        self.color_origen = QColor(self.color_actual)
        self.color_destino = QColor(
            self.COLORES.get(estado, "#8A97A0")
        )

        self.progreso = 0.0

    def animar(self):

        self.fase += 0.12

        if self.progreso < 1.0:

            self.progreso = min(
                1.0,
                self.progreso + 0.06
            )

            # Transición suave InOutCubic

            t = self.progreso

            suavizado = (
                4 * t ** 3
                if t < 0.5
                else 1 - ((-2 * t + 2) ** 3) / 2
            )

            r = int(
                self.color_origen.red()
                + (
                    self.color_destino.red()
                    - self.color_origen.red()
                ) * suavizado
            )

            g = int(
                self.color_origen.green()
                + (
                    self.color_destino.green()
                    - self.color_origen.green()
                ) * suavizado
            )

            b = int(
                self.color_origen.blue()
                + (
                    self.color_destino.blue()
                    - self.color_origen.blue()
                ) * suavizado
            )

            self.color_actual = QColor(r, g, b)

        self.update()

    def paintEvent(self, event):

        pintor = QPainter(self)
        pintor.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        ancho = self.width()
        alto = self.height()

        # MÁSTIL

        x_mastil = ancho * 0.22

        pintor.setPen(
            QPen(QColor("#607D8B"), 5)
        )

        pintor.drawLine(
            int(x_mastil),
            15,
            int(x_mastil),
            alto - 12
        )

        # BANDERA ONDEANDO

        x_inicio = x_mastil
        y_inicio = 20

        ancho_bandera = ancho * 0.65
        alto_bandera = alto * 0.45

        camino = QPainterPath()

        camino.moveTo(
            x_inicio,
            y_inicio
        )

        segmentos = 30

        # BORDE SUPERIOR

        for i in range(segmentos + 1):

            t = i / segmentos

            x = x_inicio + t * ancho_bandera

            y = (
                y_inicio
                + math.sin(
                    t * math.pi * 2 + self.fase
                ) * 6 * t
            )

            camino.lineTo(x, y)

        # BORDE INFERIOR

        for i in range(segmentos, -1, -1):

            t = i / segmentos

            x = x_inicio + t * ancho_bandera

            y = (
                y_inicio
                + alto_bandera
                + math.sin(
                    t * math.pi * 2 + self.fase
                ) * 6 * t
            )

            camino.lineTo(x, y)

        camino.closeSubpath()

        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(self.color_actual)

        pintor.drawPath(camino)

        pintor.end()