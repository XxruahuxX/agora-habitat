from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QScrollArea, QButtonGroup
)
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QPolygonF


class GraficaViento(QWidget):
    """Gráfica de viento con QPainter: no añade dependencias a requirements.txt."""

    def __init__(self):
        super().__init__()
        self.valores = []
        self.umbral = 50
        self.setMinimumHeight(260)

    def actualizar(self, valores, umbral):
        self.valores = valores
        self.umbral = umbral
        self.update()

    def paintEvent(self, event):
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)

        margen = 30
        ancho = self.width() - 2 * margen
        alto = self.height() - 2 * margen
        maximo = max(self.valores + [self.umbral]) * 1.1

        def y(valor):
            return margen + alto - valor / maximo * alto

        # LINEA DEL UMBRAL

        pintor.setPen(QPen(QColor("#D9442B"), 1, Qt.PenStyle.DashLine))
        pintor.drawLine(margen, int(y(self.umbral)), margen + ancho, int(y(self.umbral)))
        pintor.drawText(margen + 5, int(y(self.umbral)) - 6, f"Umbral {self.umbral} km/h")

        # LINEA DEL VIENTO

        if len(self.valores) > 1:
            paso = ancho / (len(self.valores) - 1)
            puntos = [QPointF(margen + i * paso, y(v)) for i, v in enumerate(self.valores)]
            pintor.setPen(QPen(QColor("#0B6E99"), 2))
            pintor.drawPolyline(QPolygonF(puntos))

        pintor.end()


class PaginaControlSombrillas(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaControlSombrillas")
        self.botones_sombrilla = {}

        self.setStyleSheet("""
            QWidget#paginaControlSombrillas, QWidget#contenedorSombrillas { background-color: #FBF8F1; }
            QLabel#tituloPagina { color: #08769B; font-size: 30px; font-weight: bold; }
            QLabel#subtituloPagina { color: #607D8B; font-size: 15px; }
            QFrame#tarjeta { background-color: #FFFFFF; border: 1px solid #E5DDD0; border-radius: 15px; }
            QLabel#tituloTarjeta { color: #0B2A43; font-size: 18px; font-weight: bold; border: none; }
            QPushButton#botonOpcion { background-color: #FFFFFF; color: #0B6E99; border: 1px solid #0B6E99;
                border-radius: 18px; padding: 8px 18px; font-size: 14px; }
            QPushButton#botonOpcion:checked, QPushButton#botonPrincipal { background-color: #0B6E99; color: #FFFFFF; }
            QPushButton#botonPrincipal { border: none; border-radius: 22px; padding: 10px 22px; font-size: 15px; }
            QPushButton#botonSombrilla { border: 2px solid #0B6E99; border-radius: 10px; min-height: 60px;
                font-weight: bold; background-color: #DDEBF2; color: #0B6E99; }
            QPushButton#botonSombrilla[estado="LIBRE"] { border-color: #1E8E5A; background-color: #DFF3E7; color: #1E8E5A; }
            QPushButton#botonSombrilla[estado="CERRADA"] { border-color: #8A97A0; background-color: #ECEEF0; color: #8A97A0; }
            QPushButton#botonSombrilla:checked { border: 3px solid #F0664A; }
        """)

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorSombrillas")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 35)
        layout.setSpacing(25)

        # CABECERA

        self.titulo = QLabel("Control de sombrillas")
        self.titulo.setObjectName("tituloPagina")

        self.subtitulo = QLabel("- sombrillas · modo -")
        self.subtitulo.setObjectName("subtituloPagina")

        layout.addWidget(self.titulo)
        layout.addWidget(self.subtitulo)

        fila = QHBoxLayout()
        fila.setSpacing(20)

        # TARJETA GRAFICA

        tarjeta_grafica = QFrame()
        tarjeta_grafica.setObjectName("tarjeta")
        layout_grafica = QVBoxLayout(tarjeta_grafica)
        layout_grafica.setContentsMargins(25, 22, 25, 22)

        titulo_grafica = QLabel("Viento hoy (km/h)")
        titulo_grafica.setObjectName("tituloTarjeta")
        self.grafica = GraficaViento()

        layout_grafica.addWidget(titulo_grafica)
        layout_grafica.addWidget(self.grafica)

        # TARJETA ACCIONES MANUALES

        tarjeta_acciones = QFrame()
        tarjeta_acciones.setObjectName("tarjeta")
        layout_acciones = QVBoxLayout(tarjeta_acciones)
        layout_acciones.setContentsMargins(25, 22, 25, 22)
        layout_acciones.setSpacing(14)

        titulo_acciones = QLabel("Acciones manuales")
        titulo_acciones.setObjectName("tituloTarjeta")
        layout_acciones.addWidget(titulo_acciones)

        # MODO

        layout_acciones.addWidget(QLabel("Modo"))
        self.boton_automatico = self._opcion("Automático")
        self.boton_manual = self._opcion("Manual")
        layout_acciones.addLayout(self._grupo([self.boton_automatico, self.boton_manual]))

        # FORZAR

        self.boton_forzar_apertura = QPushButton("Forzar apertura")
        self.boton_forzar_apertura.setObjectName("botonOpcion")
        self.boton_forzar_cierre = QPushButton("Forzar cierre")
        self.boton_forzar_cierre.setObjectName("botonPrincipal")

        fila_forzar = QHBoxLayout()
        fila_forzar.addWidget(self.boton_forzar_apertura)
        fila_forzar.addWidget(self.boton_forzar_cierre)
        layout_acciones.addLayout(fila_forzar)

        # APLICAR A

        layout_acciones.addWidget(QLabel("Aplicar a"))
        self.boton_todas = self._opcion("Todas")
        self.boton_fila1 = self._opcion("1.ª línea")
        self.boton_seleccionadas = self._opcion("Seleccionadas")
        self.boton_todas.setChecked(True)
        layout_acciones.addLayout(
            self._grupo([self.boton_todas, self.boton_fila1, self.boton_seleccionadas])
        )

        aviso = QLabel("Al forzar el cierre se genera una alerta de seguridad "
                       "y se avisa a los usuarios con reserva.")
        aviso.setWordWrap(True)
        layout_acciones.addWidget(aviso)
        layout_acciones.addStretch()

        fila.addWidget(tarjeta_grafica, 3)
        fila.addWidget(tarjeta_acciones, 2)
        layout.addLayout(fila)

        # TARJETA ESTADO DE CADA SOMBRILLA

        tarjeta_estado = QFrame()
        tarjeta_estado.setObjectName("tarjeta")
        layout_estado = QVBoxLayout(tarjeta_estado)
        layout_estado.setContentsMargins(25, 22, 25, 22)

        titulo_estado = QLabel("Estado de cada sombrilla")
        titulo_estado.setObjectName("tituloTarjeta")
        layout_estado.addWidget(titulo_estado)

        self.grid_sombrillas = QGridLayout()
        self.grid_sombrillas.setSpacing(12)
        layout_estado.addLayout(self.grid_sombrillas)
        leyenda = QLabel(
            "🟢 Libre    🔵 Reservada    ⚪ Cerrada    "
            "Borde naranja: seleccionada"
        )
        leyenda.setStyleSheet("color: #607D8B; font-size: 13px; border: none;")
        layout_estado.addWidget(leyenda)

        layout.addWidget(tarjeta_estado)
        layout.addStretch()

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

    # AUXILIARES

    def _opcion(self, texto):
        boton = QPushButton(texto)
        boton.setObjectName("botonOpcion")
        boton.setCheckable(True)
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        return boton

    def _grupo(self, botones):
        grupo = QButtonGroup(self)
        grupo.setExclusive(True)
        layout = QHBoxLayout()
        for boton in botones:
            grupo.addButton(boton)
            layout.addWidget(boton)
        layout.addStretch()
        return layout

    # ACTUALIZAR

    def actualizar_modo(self, modo):
        self.boton_automatico.setChecked(modo == "AUTOMATICO")
        self.boton_manual.setChecked(modo == "MANUAL")
        texto = "modo automático" if modo == "AUTOMATICO" else "modo manual"
        self.subtitulo.setText(f"{len(self.botones_sombrilla)} sombrillas · {texto}")

    def actualizar_sombrillas(self, sombrillas):
        # Los botones se crean una vez; luego solo cambia su estado (no se pierde la selección)
        for indice, sombrilla in enumerate(sombrillas):
            boton = self.botones_sombrilla.get(sombrilla["id"])
            if boton is None:
                boton = QPushButton(sombrilla["id"].upper())
                boton.setObjectName("botonSombrilla")
                boton.setCheckable(True)
                self.grid_sombrillas.addWidget(boton, indice // 12, indice % 12)
                self.botones_sombrilla[sombrilla["id"]] = boton
            boton.setProperty("estado", sombrilla["estado"])
            boton.style().unpolish(boton)
            boton.style().polish(boton)

    def ambito(self):
        """Devuelve lo que espera SombrillaController.forzar()."""
        if self.boton_fila1.isChecked():
            return "FILA_1"
        if self.boton_seleccionadas.isChecked():
            return [i for i, b in self.botones_sombrilla.items() if b.isChecked()]
        return "TODAS"