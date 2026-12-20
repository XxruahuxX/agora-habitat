import math

from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor, QPainter, QPainterPath, QPen,
    QPolygonF, QFont, QLinearGradient
)
from PyQt6.QtWidgets import QWidget, QSizePolicy


COLORES = {
    'LIBRE': '#28A66F',
    'RESERVADA': '#D84D4D',
    'OCUPADA': '#A63838',
    'CERRADA': '#8999A1',
    'VERDE': '#28A66F',
    'AMARILLA': '#F2CA42',
    'ROJA': '#D84D4D'
}


PERMISOS = {
    'USUARIO_REGISTRADO': {
        'sombrillas': 'Reservar sombrilla',
        'aparcamiento': 'Reservar aparcamiento',
        'playa': 'Reservar acceso a la playa'
    },
    'SOCORRISTA': {
        'sombrillas': 'Control de sombrillas',
        'aparcamiento': 'Reservar aparcamiento',
        'bandera': 'Gestionar banderas',
        'torres': 'Gestionar alertas'
    },
    'ADMINISTRADOR': {
    'sombrillas': 'Consultar sombrillas',
    'aparcamiento': 'Consultar aparcamiento',
    'bandera': 'Ver historial y condiciones',
    'playa': 'Panel de administración',
    'torres': 'Gestionar usuarios y personal',
    'farolas': 'Consultar historial de sensores'
    }
}


class MapaPlaya(QWidget):

    zona_seleccionada = pyqtSignal(str)

    def __init__(self, rol='USUARIO_REGISTRADO'):
        super().__init__()

        self.setObjectName('mapaPlaya')
        self.setMinimumSize(300, 350)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.rol = str(rol).upper()
        self.sombrillas = []
        self.plazas = []
        self.bandera = 'SIN DATOS'
        self.farolas_encendidas = False

        self.fase = 0
        self.zona_hover = None

        self.ancho_escena = 900
        self.alto_escena = 700

        self.setMouseTracking(True)

        # GEOMETRÍA DEL HEXÁGONO

        self.hexagono = self._poligono_puntos([
            (245, 60), (655, 60),
            (880, 325), (655, 615),
            (245, 615), (20, 325)
        ])

        # PASARELA DE MADERA

        self.pasarela = self._poligono_puntos([
            (510, 330), (560, 330),
            (580, 510), (490, 510)
        ])

        # CARTEL DE ACCESO

        self.zona_cartel = self._poligono_puntos([
            (480, 283), (605, 283),
            (605, 321), (480, 321)
        ])

        # ZONAS GENERALES

        self.zonas = {
            'playa': self.pasarela,

            'bandera': self._poligono_puntos([
                (300, 155), (385, 155),
                (385, 310), (300, 310)
            ]),

            'sombrillas': self._poligono_puntos([
                (155, 345), (745, 345),
                (735, 505), (165, 505)
            ]),

            'aparcamiento': self._poligono_puntos([
                (190, 535), (710, 535),
                (655, 615), (245, 615)
            ])
        }

        # TORRES DE SOCORRISMO

        self.posiciones_torres = [
            (170, 340),
            (420, 265),
            (790, 310)
        ]

        self.zonas_torres = [
            self._poligono_puntos([
                (130, 255), (210, 255),
                (210, 375), (130, 375)
            ]),
            self._poligono_puntos([
                (380, 180), (465, 180),
                (465, 305), (380, 305)
            ]),
            self._poligono_puntos([
                (750, 255), (830, 255),
                (830, 345), (750, 375)
            ])
        ]

        # ANIMACIÓN

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animar)
        self.timer.start(60)

    # ==================================================
    # CONFIGURACIÓN
    # ==================================================

    def establecer_rol(self, rol):
        self.rol = str(rol).upper()
        self.zona_hover = None
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.setToolTip('')
        self.update()

    def actualizar_datos(self, sombrillas=None, plazas=None,
                         bandera=None, farolas=None):

        cambios = False

        if sombrillas is not None:
            nuevas = list(sombrillas)
            if nuevas != self.sombrillas:
                self.sombrillas = nuevas
                cambios = True

        if plazas is not None:
            nuevas = list(plazas)
            if nuevas != self.plazas:
                self.plazas = nuevas
                cambios = True

        if bandera is not None:
            nueva = str(bandera).upper()
            if nueva != self.bandera:
                self.bandera = nueva
                cambios = True

        if farolas is not None:
            encendidas = (
                str(farolas).upper()
                in ('ENCENDIDAS', 'ENCENDIDA', 'ON', 'TRUE')
            )
            if encendidas != self.farolas_encendidas:
                self.farolas_encendidas = encendidas
                cambios = True

        if cambios:
            self.update()

    # ==================================================
    # ANIMACIÓN
    # ==================================================

    def animar(self):
        if not self.isVisible():
            return

        velocidades = {
            'VERDE': 0.025,
            'AMARILLA': 0.050,
            'ROJA': 0.085
        }

        self.fase += velocidades.get(self.bandera, 0.025)
        self.update()

    # ==================================================
    # HERRAMIENTAS DE DIBUJO
    # ==================================================

    @staticmethod
    def _poligono_puntos(puntos):
        return QPolygonF([
            QPointF(x, y) for x, y in puntos
        ])

    def _poligono(self, p, puntos, color, borde=None, grosor=1):
        p.setBrush(QColor(color))
        p.setPen(
            QPen(QColor(borde), grosor)
            if borde else Qt.PenStyle.NoPen
        )
        p.drawPolygon(self._poligono_puntos(puntos))

    def _linea(self, p, x1, y1, x2, y2, color, grosor=2):
        p.setPen(QPen(QColor(color), grosor))
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    def _texto(self, p, texto, x, y, tamano=12,
               color='#0B2A43'):

        fuente = QFont('Arial', tamano)
        fuente.setBold(True)

        p.setFont(fuente)
        p.setPen(QColor(color))
        p.drawText(QPointF(x, y), str(texto))

    def _etiqueta(self, p, texto, x, y,
                  fondo='#FFFFFF', texto_color='#0B2A43'):

        p.setPen(QPen(QColor('#087F80'), 2))
        p.setBrush(QColor(fondo))
        p.drawEllipse(QRectF(x - 14, y - 14, 28, 28))

        fuente = QFont('Arial', 8)
        fuente.setBold(True)

        p.setFont(fuente)
        p.setPen(QColor(texto_color))

        p.drawText(
            QRectF(x - 26, y - 14, 52, 28),
            Qt.AlignmentFlag.AlignCenter,
            str(texto)
        )

    # ==================================================
    # PLATAFORMA HEXAGONAL
    # ==================================================

    def _dibujar_base(self, p):

        # SOMBRA GENERAL

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(11, 42, 67, 30))
        p.drawEllipse(QRectF(120, 630, 660, 40))

        # LATERALES CON PROFUNDIDAD

        self._poligono(p, [
            (20, 325), (245, 615),
            (245, 660), (20, 370)
        ], '#B99562')

        self._poligono(p, [
            (245, 615), (655, 615),
            (655, 660), (245, 660)
        ], '#94764E')

        self._poligono(p, [
            (655, 615), (880, 325),
            (880, 370), (655, 660)
        ], '#7D6245')

        # SUPERFICIE SUPERIOR

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor('#F2D69E'))
        p.drawPolygon(self.hexagono)

    def _dibujar_borde_hexagono(self, p):

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor('#087F80'), 4))
        p.drawPolygon(self.hexagono)

    # ==================================================
    # MAR ANIMADO
    # ==================================================

    def _dibujar_mar(self, p):

        configuracion = {
            'VERDE': (3, 2, '#40B8CC'),
            'AMARILLA': (8, 4, '#279FB9'),
            'ROJA': (14, 6, '#168BAA')
        }

        amplitud, grosor_espuma, color = configuracion.get(
            self.bandera, configuracion['VERDE']
        )

        p.save()

        recorte = QPainterPath()
        recorte.addPolygon(self.hexagono)
        p.setClipPath(recorte)

        ruta = QPainterPath()
        ruta.moveTo(245, 60)
        ruta.lineTo(655, 60)
        ruta.lineTo(795, 225)

        for x in range(795, 104, -5):
            y = 225 + amplitud * math.sin(
                x / 48 + self.fase
            )
            ruta.lineTo(x, y)

        ruta.lineTo(
            105,
            225 + amplitud * math.sin(105 / 48 + self.fase)
        )
        ruta.closeSubpath()

        gradiente = QLinearGradient(0, 60, 0, 240)
        gradiente.setColorAt(0, QColor('#08769B'))
        gradiente.setColorAt(1, QColor(color))

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(gradiente)
        p.drawPath(ruta)

        # OLAS INTERIORES

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(220, 250, 252, 180), 2))

        for fila in range(3):
            for indice in range(9):

                x = 170 + indice * 68
                y = 118 + fila * 31

                movimiento = amplitud * math.sin(
                    self.fase + indice * 0.7 + fila
                )

                p.drawArc(
                    QRectF(
                        x, y + movimiento,
                        29 + amplitud,
                        10 + amplitud / 3
                    ),
                    0, -180 * 16
                )

        # ESPUMA DE LA ORILLA

        espuma = QPainterPath()
        espuma.moveTo(
            105,
            225 + amplitud * math.sin(105 / 48 + self.fase)
        )

        for x in range(105, 796, 5):
            espuma.lineTo(
                x,
                225 + amplitud * math.sin(
                    x / 48 + self.fase
                )
            )

        p.setPen(QPen(QColor('#FFFFFF'), grosor_espuma))
        p.drawPath(espuma)

        # ESPUMA ADICIONAL CON BANDERA ROJA

        if self.bandera == 'ROJA':
            p.setPen(QPen(
                QColor(255, 255, 255, 145), 3
            ))

            for indice in range(10):
                x = 170 + indice * 58
                y = 180 + 9 * math.sin(
                    self.fase * 1.3 + indice
                )

                p.drawArc(
                    QRectF(x, y, 38, 14),
                    0, -180 * 16
                )

        p.restore()

    # ==================================================
    # ARENA DETALLADA
    # ==================================================

    def _dibujar_arena(self, p):

        p.save()

        # RECORTE PARA LA ZONA DE ARENA

        recorte = QPainterPath()
        recorte.addPolygon(self._poligono_puntos([
            (105, 246), (795, 246),
            (880, 325), (735, 505),
            (165, 505), (20, 325)
        ]))

        p.setClipPath(recorte)

        # MANCHAS DE DIFERENTES TONOS

        for i in range(24):

            x = 130 + (i * 137) % 640
            y = 265 + (i * 71) % 235

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(210, 170, 104, 18))
            p.drawEllipse(QRectF(x, y, 65, 24))

        # GRANOS DE ARENA

        tonos = [
            QColor(184, 143, 82, 65),
            QColor(255, 245, 217, 130),
            QColor(204, 164, 100, 75)
        ]

        for i in range(320):

            x = 115 + (i * 97) % 670
            y = 255 + (i * 53) % 245

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(tonos[i % 3])

            tamano = 1.5 + (i % 3) * 0.6
            p.drawEllipse(QRectF(x, y, tamano, tamano))

        # ONDULACIONES

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(203, 164, 105, 65), 1.5))

        for fila in range(8):
            y = 270 + fila * 29

            for columna in range(7):
                x = 155 + columna * 95

                ruta = QPainterPath()
                ruta.moveTo(x, y)
                ruta.cubicTo(
                    x + 12, y - 4,
                    x + 25, y + 4,
                    x + 40, y
                )
                p.drawPath(ruta)

        # CONCHAS

        conchas = [
            (210, 365), (350, 325),
            (680, 355), (245, 445),
            (710, 465), (360, 465),
            (585, 300), (640, 460)
        ]

        for x, y in conchas:

            p.setPen(QPen(QColor('#D7A77B'), 1))
            p.setBrush(QColor('#FFF0D5'))
            p.drawEllipse(QRectF(x, y, 11, 7))

            for desplazamiento in (-2, 0, 2):
                self._linea(
                    p, x + 5, y + 6,
                    x + 5 + desplazamiento,
                    y + 1,
                    '#D7A77B', 0.7
                )

        # PIEDRAS

        piedras = [
            (145, 380), (175, 415),
            (740, 385), (765, 430),
            (280, 330), (680, 450)
        ]

        for x, y in piedras:

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor('#C4B6A1'))
            p.drawEllipse(QRectF(x, y, 13, 7))

            p.setBrush(QColor('#E5D9C7'))
            p.drawEllipse(QRectF(x + 2, y + 1, 6, 3))

        p.restore()

    # ==================================================
    # PASARELA DE MADERA
    # ==================================================

    def _dibujar_pasarela(self, p):

        seleccionada = self.zona_hover == 'playa'

        madera = '#D8B17A' if seleccionada else '#B9824A'
        borde = '#087F80' if seleccionada else '#8E6845'

        # SOMBRA

        self._poligono(p, [
            (507, 337), (563, 337),
            (586, 514), (484, 514)
        ], '#C59B63')

        # SUPERFICIE

        self._poligono(p, [
            (510, 330), (560, 330),
            (580, 510), (490, 510)
        ], madera, borde, 3 if seleccionada else 2)

        # TABLAS DE MADERA

        for indice in range(14):

            progreso = indice / 14
            y = 337 + progreso * 168
            mitad = 25 + progreso * 19

            self._linea(
                p,
                535 - mitad, y,
                535 + mitad, y,
                '#805633', 2
            )

        # VETAS

        for indice in range(8):

            y = 345 + indice * 20

            self._linea(
                p,
                525, y,
                530, y + 9,
                '#D8A66B', 1
            )

    # ==================================================
    # CARTEL DE ACCESO
    # ==================================================

    def _dibujar_cartel_acceso(self, p):

        seleccionado = self.zona_hover == 'playa'

        # DOS POSTES DE MADERA

        for x in (497, 590):
            self._linea(
                p, x, 322,
                x, 305,
                '#765436', 4
            )

        # SOMBRA

        self._poligono(p, [
            (482, 288), (607, 288),
            (607, 319), (482, 319)
        ], '#6D472C')

        # CARTEL PRINCIPAL

        fondo = '#A47745' if seleccionado else '#8D603A'
        borde = '#087F80' if seleccionado else '#5E412C'

        self._poligono(p, [
            (480, 283), (605, 283),
            (605, 314), (480, 314)
        ], fondo, borde, 2)

        # TEXTO CENTRADO

        fuente = QFont('Arial', 10)
        fuente.setBold(True)

        p.setFont(fuente)
        p.setPen(QColor('#FFFFFF'))

        p.drawText(
            QRectF(483, 286, 119, 25),
            Qt.AlignmentFlag.AlignCenter,
            'ACCESO PLAYA'
        )

    # ==================================================
    # TORRES DE SOCORRISMO
    # ==================================================

    def _dibujar_torre(self, p, x, y, numero):

        # SOMBRA

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(80, 65, 40, 40))
        p.drawEllipse(QRectF(x - 31, y + 26, 70, 18))

        # PATAS

        self._linea(p, x - 20, y, x - 26, y + 33, '#8E6845', 5)
        self._linea(p, x + 20, y, x + 27, y + 33, '#8E6845', 5)

        # CASETA

        self._poligono(p, [
            (x - 26, y - 31),
            (x + 25, y - 31),
            (x + 25, y + 5),
            (x - 26, y + 5)
        ], '#FFFDF5', '#8E6845', 2)

        # TEJADO

        self._poligono(p, [
            (x - 34, y - 32),
            (x, y - 52),
            (x + 34, y - 32),
            (x, y - 19)
        ], '#D94D42', '#A93838', 2)

        # CRUZ

        self._linea(p, x, y - 17, x, y - 2, '#D94D42', 4)
        self._linea(p, x - 7, y - 10, x + 7, y - 10, '#D94D42', 4)

        # ESCALERA

        self._linea(p, x + 18, y + 7, x + 35, y + 35, '#8E6845', 3)
        self._linea(p, x + 9, y + 7, x + 26, y + 35, '#8E6845', 3)

        for paso in range(3):
            altura = y + 13 + paso * 8

            self._linea(
                p,
                x + 12 + paso * 5, altura,
                x + 23 + paso * 5, altura,
                '#8E6845', 2
            )

        self._etiqueta(p, numero, x, y - 78)

    def _dibujar_torres(self, p):

        for numero, (x, y) in enumerate(
            self.posiciones_torres, 1
        ):
            self._dibujar_torre(p, x, y, numero)

    # ==================================================
    # BANDERA ANIMADA
    # ==================================================

    def _dibujar_bandera(self, p):

        x = 315
        y = 275

        color = COLORES.get(self.bandera, '#94A3A8')

        # SOMBRA

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(80, 65, 40, 45))
        p.drawEllipse(QRectF(x - 15, y - 3, 30, 10))

        # MÁSTIL

        self._linea(
            p, x, y,
            x, y - 105,
            '#607D8B', 5
        )

        # TELA ONDEANDO

        movimiento = math.sin(self.fase) * 6

        ruta = QPainterPath()
        ruta.moveTo(x + 3, y - 103)

        ruta.cubicTo(
            x + 25, y - 113 + movimiento,
            x + 45, y - 92 - movimiento,
            x + 65, y - 103 + movimiento
        )

        ruta.lineTo(x + 65, y - 67 + movimiento)

        ruta.cubicTo(
            x + 42, y - 78 - movimiento,
            x + 25, y - 59 + movimiento,
            x + 3, y - 70
        )

        ruta.closeSubpath()

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(color))
        p.drawPath(ruta)

        self._texto(
            p, self.bandera,
            x - 15, y + 22, 10
        )

    # ==================================================
    # TUMBONAS
    # ==================================================

    def _dibujar_tumbona(self, p, x, y):

        # SOMBRA

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(80, 60, 35, 35))
        p.drawEllipse(QRectF(x - 17, y + 12, 42, 10))

        # PATAS

        self._linea(p, x - 11, y + 9, x - 11, y + 17, '#8B623D', 3)
        self._linea(p, x + 21, y + 9, x + 21, y + 17, '#8B623D', 3)

        # ESTRUCTURA

        self._poligono(p, [
            (x - 16, y), (x + 13, y),
            (x + 29, y + 13), (x, y + 13)
        ], '#A87A47', '#805B36', 1)

        # COLCHONETA

        self._poligono(p, [
            (x - 13, y - 1), (x + 11, y - 1),
            (x + 25, y + 10), (x + 1, y + 10)
        ], '#F8F6ED', '#D5D5CE', 1)

        # RESPALDO

        self._poligono(p, [
            (x - 13, y - 1), (x - 20, y - 18),
            (x + 5, y - 18), (x + 11, y - 1)
        ], '#FFFFFF', '#A87A47', 1)

        # COJÍN

        self._linea(
            p,
            x - 9, y - 12,
            x + 3, y - 12,
            '#C6DFDF', 2
        )

    # ==================================================
    # SOMBRILLAS DE PAJA
    # ==================================================

    def _dibujar_sombrilla(self, p, x, y, estado, numero):

        color_estado = COLORES.get(estado, '#8999A1')

        # SOMBRA

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(90, 67, 38, 45))
        p.drawEllipse(QRectF(x - 46, y + 16, 92, 23))

        # MÁSTIL

        self._linea(
            p, x, y + 23,
            x, y - 18,
            '#795333', 5
        )

        # ESTRUCTURA INFERIOR

        self._poligono(p, [
            (x - 40, y - 12),
            (x, y - 3),
            (x + 40, y - 12),
            (x, y - 29)
        ], '#B78543')

        # CUBIERTA DE PAJA

        cubierta = QPainterPath()
        cubierta.moveTo(x - 44, y - 12)

        cubierta.quadTo(
            x - 26, y - 40,
            x, y - 43
        )

        cubierta.quadTo(
            x + 26, y - 40,
            x + 44, y - 12
        )

        cubierta.quadTo(
            x, y + 1,
            x - 44, y - 12
        )

        cubierta.closeSubpath()

        p.setPen(QPen(QColor('#A47738'), 2))
        p.setBrush(QColor('#D7AF65'))
        p.drawPath(cubierta)

        # SECCIONES DE PAJA

        for desplazamiento in (-30, -15, 0, 15, 30):

            self._linea(
                p,
                x, y - 43,
                x + desplazamiento,
                y - 11 + abs(desplazamiento) * 0.15,
                '#B88743', 1.2
            )

        # FIBRAS

        p.setPen(QPen(QColor('#AA793B'), 1))

        for i in range(38):

            desplazamiento = -38 + (i * 17) % 76
            altura = y - 22 + 7 * math.sin(i * 1.7)

            inicio = QPointF(x + desplazamiento, altura)
            final = QPointF(x + desplazamiento + 6, altura + 3)

            if cubierta.contains(inicio) and cubierta.contains(final):
                p.drawLine(inicio, final)

        # FLECOS

        p.setPen(QPen(QColor('#A8793B'), 2))

        for i in range(17):

            desplazamiento = -40 + i * 5
            altura = y - 13 + 8 * (
                1 - abs(desplazamiento) / 45
            )

            p.drawLine(
                QPointF(x + desplazamiento, altura),
                QPointF(
                    x + desplazamiento + 2,
                    altura + 7 + i % 3
                )
            )

        # DOS TUMBONAS

        self._dibujar_tumbona(p, x - 45, y + 29)
        self._dibujar_tumbona(p, x + 38, y + 29)

        # INDICADOR DE DISPONIBILIDAD

        p.setPen(QPen(QColor('#FFFFFF'), 2))
        p.setBrush(QColor(color_estado))
        p.drawEllipse(QRectF(x - 15, y - 67, 30, 30))

        fuente = QFont('Arial', 8)
        fuente.setBold(True)

        p.setFont(fuente)
        p.setPen(QColor('#FFFFFF'))

        p.drawText(
            QRectF(x - 30, y - 67, 60, 30),
            Qt.AlignmentFlag.AlignCenter,
            str(numero)
        )

    # ==================================================
    # DISTRIBUCIÓN DE SOMBRILLAS
    # ==================================================

    def _dibujar_sombrillas(self, p):

        # DOS FILAS CON ESPACIO PARA LAS TUMBONAS

        posiciones = [
            (265, 375),
            (390, 375),
            (690, 375),

            (265, 445),
            (390, 445),
            (690, 445)
        ]

        for indice, sombrilla in enumerate(
            self.sombrillas[:len(posiciones)]
        ):

            x, y = posiciones[indice]

            estado = str(
                sombrilla.get(
                    'estado_visual',
                    sombrilla.get('estado', 'CERRADA')
                )
            ).upper()

            numero = sombrilla.get('id', indice + 1)

            self._dibujar_sombrilla(
                p, x, y, estado, numero
            )

    # ==================================================
    # PASEO MARÍTIMO
    # ==================================================

    def _dibujar_paseo(self, p):

        # PASEO JUNTO AL APARCAMIENTO

        self._poligono(p, [
            (175, 510), (725, 510),
            (710, 535), (190, 535)
        ], '#D5D5D0')

        # BORDE SUPERIOR

        self._linea(
            p, 175, 510,
            725, 510,
            '#BABCB8', 2
        )

        # BALDOSAS

        for x in range(215, 700, 40):

            self._linea(
                p,
                x, 512,
                x + 5, 533,
                '#B8BBB9', 1
            )

        # BANCOS LATERALES

        for x in (300, 430, 650):

            self._poligono(p, [
                (x - 22, 520),
                (x + 22, 520),
                (x + 15, 530),
                (x - 27, 530)
            ], '#95663C')

        # FAROLAS

        for x in (220, 680):

            color = (
                '#FFD05A'
                if self.farolas_encendidas
                else '#AABCC5'
            )

            self._linea(
                p,
                x, 525,
                x, 478,
                '#34495E', 4
            )

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(color))
            p.drawEllipse(QRectF(x - 8, 471, 16, 16))

    # ==================================================
    # APARCAMIENTO
    # ==================================================

    def _dibujar_aparcamiento(self, p):

        # ASFALTO HASTA EL BORDE FRONTAL

        self._poligono(p, [
            (190, 535), (710, 535),
            (655, 615), (245, 615)
        ], '#464F58')

        # BORDE SUPERIOR

        self._linea(
            p, 190, 535,
            710, 535,
            '#687680', 3
        )

        # LÍNEA DE CIRCULACIÓN

        self._linea(
            p, 230, 550,
            670, 550,
            '#A6AFB5', 2
        )

        # PLAZAS

        posiciones = [
            (282, 565),
            (349, 565),
            (416, 565),
            (483, 565),
            (550, 565),
            (617, 565)
        ]

        for indice, plaza in enumerate(
            self.plazas[:len(posiciones)]
        ):

            x, y = posiciones[indice]

            estado = str(
                plaza.get(
                    'estado_visual',
                    plaza.get('estado', 'LIBRE')
                )
            ).upper()

            color = COLORES.get(estado, '#8999A1')

            # PLAZA EN PERSPECTIVA

            self._poligono(p, [
                (x - 24, y),
                (x + 24, y),
                (x + 5, y + 35),
                (x - 43, y + 35)
            ], color, '#FFFFFF', 2)

            numero = plaza.get('id', indice + 1)

            # IDENTIFICADOR

            fuente = QFont('Arial', 9)
            fuente.setBold(True)

            p.setFont(fuente)
            p.setPen(QColor('#FFFFFF'))

            p.drawText(
                QRectF(x - 32, y - 18, 64, 16),
                Qt.AlignmentFlag.AlignCenter,
                str(numero)
            )

            # SÍMBOLO P

            fuente.setPointSize(14)
            p.setFont(fuente)

            p.drawText(
                QRectF(x - 25, y + 5, 40, 25),
                Qt.AlignmentFlag.AlignCenter,
                'P'
            )

    # ==================================================
    # RESALTADO DE ZONAS
    # ==================================================

    def _dibujar_hover(self, p):

        if self.zona_hover is None:
            return

        # RESALTAR FAROLAS

        if self.zona_hover == "farolas":

            p.setPen(
                QPen(QColor("#087F80"), 3)
            )

            p.setBrush(
                QColor(47, 184, 176, 55)
            )

            for x in (220, 680):

                p.drawEllipse(
                    QRectF(
                        x - 18,
                        460,
                        36,
                        67
                    )
                )

            return

        # LA PASARELA TIENE SU PROPIO EFECTO

        if self.zona_hover == 'playa':
            return

        p.setPen(QPen(QColor('#087F80'), 4))
        p.setBrush(QColor(47, 184, 176, 40))

        if self.zona_hover == 'torres':

            for torre in self.zonas_torres:
                p.drawPolygon(torre)

            return

        zona = self.zonas.get(self.zona_hover)

        if zona is not None:
            p.drawPolygon(zona)

    # ==================================================
    # DIBUJO PRINCIPAL
    # ==================================================

    def paintEvent(self, event):

        p = QPainter(self)
        p.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        escala = min(
            self.width() / self.ancho_escena,
            self.height() / self.alto_escena
        )

        dx = (
            self.width() - self.ancho_escena * escala
        ) / 2

        dy = (
            self.height() - self.alto_escena * escala
        ) / 2

        p.translate(dx, dy)
        p.scale(escala, escala)

        # BASE

        self._dibujar_base(p)
        self._dibujar_mar(p)
        self._dibujar_arena(p)

        # INSTALACIONES DEL FONDO

        self._dibujar_pasarela(p)
        self._dibujar_paseo(p)
        self._dibujar_aparcamiento(p)

        # ELEMENTOS DE LA PLAYA

        self._dibujar_sombrillas(p)
        self._dibujar_torres(p)
        self._dibujar_bandera(p)

        # CARTEL EN PRIMER PLANO

        self._dibujar_cartel_acceso(p)

        # RESALTADO INTERACTIVO

        self._dibujar_hover(p)

        # BORDE EXTERIOR

        self._dibujar_borde_hexagono(p)

        p.end()

    # ==================================================
    # COORDENADAS DEL RATÓN
    # ==================================================

    def _posicion_escena(self, posicion):

        escala = min(
            self.width() / self.ancho_escena,
            self.height() / self.alto_escena
        )

        if escala <= 0:
            return QPointF(-1, -1)

        dx = (
            self.width() - self.ancho_escena * escala
        ) / 2

        dy = (
            self.height() - self.alto_escena * escala
        ) / 2

        return QPointF(
            (posicion.x() - dx) / escala,
            (posicion.y() - dy) / escala
        )

    # ==================================================
    # DETECTAR ZONAS INTERACTIVAS
    # ==================================================

    def _detectar_zona(self, posicion):

        punto = self._posicion_escena(posicion)
        permisos = PERMISOS.get(self.rol, {})

        # DETECTAR FAROLAS DEL PASEO

        if "farolas" in permisos:

            for x in (220, 680):

                zona_farola = QRectF(
                    x - 18,
                    460,
                    36,
                    67
                )

                if zona_farola.contains(punto):
                    return "farolas"

        # BANDERA

        if 'bandera' in permisos:

            if self.zonas['bandera'].containsPoint(
                punto, Qt.FillRule.OddEvenFill
            ):
                return 'bandera'

        # TORRES

        if 'torres' in permisos:

            for torre in self.zonas_torres:

                if torre.containsPoint(
                    punto, Qt.FillRule.OddEvenFill
                ):
                    return 'torres'

        # CARTEL Y PASARELA

        if 'playa' in permisos:

            if self.zona_cartel.containsPoint(
                punto, Qt.FillRule.OddEvenFill
            ):
                return 'playa'

            if self.pasarela.containsPoint(
                punto, Qt.FillRule.OddEvenFill
            ):
                return 'playa'

        # APARCAMIENTO Y SOMBRILLAS

        for nombre in ('aparcamiento', 'sombrillas'):

            if nombre not in permisos:
                continue

            if self.zonas[nombre].containsPoint(
                punto, Qt.FillRule.OddEvenFill
            ):
                return nombre

        return None

    # ==================================================
    # CLIC
    # ==================================================

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:

            zona = self._detectar_zona(
                event.position()
            )

            if zona is not None:
                self.zona_seleccionada.emit(zona)

        super().mousePressEvent(event)

    # ==================================================
    # EFECTO AL PASAR EL RATÓN
    # ==================================================

    def mouseMoveEvent(self, event):

        zona = self._detectar_zona(
            event.position()
        )

        if zona != self.zona_hover:

            self.zona_hover = zona

            self.setCursor(
                Qt.CursorShape.PointingHandCursor
                if zona else Qt.CursorShape.ArrowCursor
            )

            self.setToolTip(
                PERMISOS.get(self.rol, {}).get(zona, '')
            )

            self.update()

        super().mouseMoveEvent(event)

    # ==================================================
    # SALIR DEL MAPA
    # ==================================================

    def leaveEvent(self, event):

        self.zona_hover = None
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.setToolTip('')
        self.update()

        super().leaveEvent(event)