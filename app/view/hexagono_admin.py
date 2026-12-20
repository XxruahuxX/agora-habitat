from PyQt6.QtCore import Qt, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPolygonF, QColor, QPen, QBrush, QFont
from PyQt6.QtWidgets import QWidget


class HexagonoAdmin(QWidget):
    seccion_seleccionada = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(570, 340)
        self.setMouseTracking(True)

        self.secciones = [
            ("Usuarios", "usuarios"),
            ("Reservas", "reservas"),
            ("Alertas", "alertas"),
            ("Sensores", "sensores"),
            ("Historial", "historial"),
            ("Configuración", "configuracion"),
        ]

        self.poligonos = []
        self.seleccionado = None
        self.resaltado = None

    def _crear_hexagono(self, centro_x, centro_y, ancho, alto):
        puntos = [
            QPointF(centro_x - ancho * 0.25, centro_y - alto * 0.5),
            QPointF(centro_x + ancho * 0.25, centro_y - alto * 0.5),
            QPointF(centro_x + ancho * 0.5, centro_y),
            QPointF(centro_x + ancho * 0.25, centro_y + alto * 0.5),
            QPointF(centro_x - ancho * 0.25, centro_y + alto * 0.5),
            QPointF(centro_x - ancho * 0.5, centro_y),
        ]
        return QPolygonF(puntos)

    def _clave_en(self, posicion):
        """Devuelve la sección que hay bajo el ratón, o None."""
        for poligono, clave in self.poligonos:
            if poligono.containsPoint(
                posicion,
                Qt.FillRule.OddEvenFill
            ):
                return clave

        return None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.fillRect(self.rect(), QColor("#FBF8F1"))

        ancho = min(150, self.width() * 0.27)
        alto = min(112, self.height() * 0.37)

        posiciones = [
            (0.20, 0.31),
            (0.50, 0.31),
            (0.80, 0.31),
            (0.20, 0.72),
            (0.50, 0.72),
            (0.80, 0.72),
        ]

        self.poligonos = []

        colores = [
            "#dceafe",
            "#d9f2e6",
            "#fde2e2",
            "#fff0cf",
            "#e9e0fa",
            "#dcecf0",
        ]

        for indice, (nombre, clave) in enumerate(self.secciones):
            x = self.width() * posiciones[indice][0]
            y = self.height() * posiciones[indice][1]

            poligono = self._crear_hexagono(x, y, ancho, alto)
            self.poligonos.append((poligono, clave))

            color = QColor(colores[indice])

            if self.seleccionado == clave or self.resaltado == clave:
                color = color.darker(110)

            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor("#344054"), 2))
            painter.drawPolygon(poligono)

            painter.setPen(QColor("#172b4d"))
            fuente = QFont()
            fuente.setPointSize(10)
            fuente.setBold(True)
            painter.setFont(fuente)

            painter.drawText(
                poligono.boundingRect(),
                Qt.AlignmentFlag.AlignCenter,
                nombre
            )

    def mousePressEvent(self, event):
        clave = self._clave_en(event.position())

        if clave is not None:
            self.seleccionado = clave
            self.seccion_seleccionada.emit(clave)
            self.update()

    def mouseMoveEvent(self, event):
        clave = self._clave_en(event.position())

        if clave is not None:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

        if clave != self.resaltado:
            self.resaltado = clave
            self.update()

    def leaveEvent(self, event):
        self.resaltado = None
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.update()

        super().leaveEvent(event)