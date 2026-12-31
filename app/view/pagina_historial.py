from datetime import datetime
from PyQt6.QtCore import Qt, QDate, QEvent, QTimer, QPointF, QRectF
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout,
    QGridLayout, QFrame, QScrollArea, QDateEdit, QComboBox, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QGraphicsDropShadowEffect,
    QSizePolicy, QFileDialog, QMessageBox
)

from app.controller.exportador_csv import ExportadorCSV

ESTILOS = '''
QWidget#paginaHistorial, QWidget#contenedorHistorial {background:#FBF8F1;}
QScrollArea#scrollHistorial {background:#FBF8F1;border:none;}
QFrame#tarjeta {background:white;border:1px solid #DDE8E9;border-radius:16px;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#tituloTarjeta {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
QLabel#descripcion {color:#607D8B;font-size:13px;background:transparent;}
QLabel#valorKpi {font-size:28px;font-weight:bold;background:transparent;}
QLabel#textoKpi {color:#607D8B;font-size:13px;background:transparent;}
QComboBox,QLineEdit,QDateEdit {background:white;color:#0B2A43;border:1px solid #C8DDE5;border-radius:9px;padding:9px;font-size:14px;}
QComboBox:focus,QLineEdit:focus,QDateEdit:focus {border:2px solid #087F80;}
QComboBox QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;selection-color:white;}
QPushButton#botonPrincipal {background:#087F80;color:white;border:0;border-radius:10px;padding:12px 18px;font-weight:bold;}
QPushButton#botonPrincipal:hover {background:#066A6B;}
QPushButton#botonSecundario {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px 18px;font-weight:bold;}
QPushButton#botonSecundario:hover {background:#E7F3F8;}
QTableWidget#tablaHistorial {background:white;color:#0B2A43;alternate-background-color:#F3F8F8;border:1px solid #DDE8E9;border-radius:10px;gridline-color:#E2ECEC;selection-background-color:#D5F0ED;selection-color:#0B2A43;}
QHeaderView::section {background:#E7F3F8;color:#0B2A43;font-weight:bold;padding:10px;border:none;border-bottom:1px solid #D5E6E8;}
'''


class GraficaMedidas(QWidget):
    """Gráfica 2D con horas reales, sin datos simulados."""

    def __init__(self, titulo, unidad, color, parent=None):
        super().__init__(parent)
        self.titulo = titulo
        self.unidad = unidad
        self.color = QColor(color)
        self.datos = []
        self._puntos = []
        self._hover = None
        self.setMouseTracking(True)
        self.setMinimumHeight(260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

    def actualizar(self, medidas):
        puntos = []
        for medida in medidas:
            try:
                valor = float(medida.get('valor'))
                fecha_texto = str(medida.get('fecha', ''))
                # No convertir fechas sin hora en puntos arbitrarios de medianoche.
                if 'T' not in fecha_texto and ' ' not in fecha_texto:
                    continue
                momento = datetime.fromisoformat(fecha_texto.replace('Z', '+00:00'))
                segundos = momento.hour * 3600 + momento.minute * 60 + momento.second
                if abs(valor) != float('inf') and valor == valor:
                    puntos.append((segundos, valor, momento.strftime('%H:%M:%S')))
            except (TypeError, ValueError, OverflowError):
                continue
        self.datos = sorted(puntos, key=lambda p: p[0])
        self._hover = None
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        izquierda, derecha, arriba, abajo = 58, 20, 28, 45
        ancho = max(1, w - izquierda - derecha)
        alto = max(1, h - arriba - abajo)
        p.fillRect(self.rect(), QColor('white'))
        self._puntos = []
        p.setPen(QPen(QColor('#DFE8EB'), 1))
        for i in range(5):
            y = arriba + alto * i / 4
            p.drawLine(QPointF(izquierda, y), QPointF(izquierda + ancho, y))
        if not self.datos:
            p.setPen(QColor('#607D8B'))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, 'No hay mediciones con hora válida para esta fecha')
            p.end()
            return
        valores = [dato[1] for dato in self.datos]
        minimo, maximo = min(0, min(valores)), max(valores)
        if maximo <= minimo:
            maximo = minimo + 1
        rango = maximo - minimo
        inicio, fin = self.datos[0][0], self.datos[-1][0]
        # Una única medición se sitúa en el centro.
        def convertir(dato):
            x = izquierda + (ancho / 2 if fin == inicio else ancho * (dato[0] - inicio) / (fin - inicio))
            y = arriba + alto * (maximo - dato[1]) / rango
            return QPointF(x, y)
        p.setPen(QColor('#607D8B'))
        for i in range(5):
            valor = maximo - rango * i / 4
            p.drawText(QRectF(0, arriba + alto * i / 4 - 10, izquierda - 8, 20),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f'{valor:.1f}')
        if inicio != fin:
            for i in range(5):
                segundos = round(inicio + (fin - inicio) * i / 4)
                etiqueta = f'{segundos // 3600:02d}:{(segundos % 3600) // 60:02d}'
                x = izquierda + ancho * i / 4
                p.drawText(QRectF(x - 30, h - 37, 60, 24), Qt.AlignmentFlag.AlignCenter, etiqueta)
        elif self.datos:
            p.drawText(QRectF(izquierda, h - 37, ancho, 24), Qt.AlignmentFlag.AlignCenter, self.datos[0][2][:5])
        trazo = QPainterPath()
        for i, dato in enumerate(self.datos):
            punto = convertir(dato)
            self._puntos.append((punto, dato))
            if i == 0:
                trazo.moveTo(punto)
            else:
                trazo.lineTo(punto)
        p.setPen(QPen(self.color, 2.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(trazo)
        # Evitar saturar la visualización en registros extensos.
        if len(self.datos) <= 150:
            p.setBrush(self.color)
            for punto, _ in self._puntos:
                p.drawEllipse(punto, 3, 3)
        if self._hover is not None and self._hover < len(self._puntos):
            punto, dato = self._puntos[self._hover]
            p.setBrush(QColor('white'))
            p.setPen(QPen(self.color, 2))
            p.drawEllipse(punto, 6, 6)
            texto = f'{dato[2]} · {dato[1]:g} {self.unidad}'
            caja = QRectF(max(4, min(w - 175, punto.x() - 85)), max(2, punto.y() - 40), 171, 28)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor('#0B2A43'))
            p.drawRoundedRect(caja, 7, 7)
            p.setPen(QColor('white'))
            p.drawText(caja, Qt.AlignmentFlag.AlignCenter, texto)
        p.end()

    def mouseMoveEvent(self, event):
        posicion = event.position()
        candidato, distancia = None, float('inf')
        for i, (punto, _) in enumerate(self._puntos):
            d = (punto.x() - posicion.x()) ** 2 + (punto.y() - posicion.y()) ** 2
            if d < distancia:
                candidato, distancia = i, d
        nuevo = candidato if distancia < 18 ** 2 else None
        if nuevo != self._hover:
            self._hover = nuevo
            self.update()

    def leaveEvent(self, event):
        self._hover = None
        self.update()
        super().leaveEvent(event)


class PaginaHistorial(QWidget):
    """Historial real de sensores; no modifica el repositorio."""

    def __init__(self, historial_controller, reserva_controller=None, parent=None):
        super().__init__(parent)
        self.setObjectName('paginaHistorial')
        self.historial_controller = historial_controller
        self.reserva_controller = reserva_controller
        self.exportador = ExportadorCSV()
        self._medidas = []
        self._medidas_visibles = []
        self._reajuste_pendiente = False
        self._disposicion = None

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollHistorial')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorHistorial')
        contenido = QVBoxLayout(self.contenedor)
        contenido.setContentsMargins(28, 25, 28, 30)
        contenido.setSpacing(18)
        contenido.addWidget(self._label('ÁGORA HÁBITAT / ADMINISTRACIÓN', 'etiquetaSuperior'))
        contenido.addWidget(self._label('Historial de medidas', 'tituloPagina'))
        contenido.addWidget(self._label('Consulta las mediciones reales de viento y luminosidad por fecha.', 'descripcion'))

        filtros, filtro_layout = self._tarjeta()
        filtro_layout.addWidget(self._label('Selecciona una fecha', 'tituloTarjeta'))
        self.fila_filtros = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_filtros.setSpacing(10)
        self.selector_fecha = QDateEdit()
        self.selector_fecha.setCalendarPopup(True)
        self.selector_fecha.setDisplayFormat('dd/MM/yyyy')
        self.selector_fecha.setMinimumHeight(44)
        self.selector_fecha.setDate(QDate.currentDate())
        self.boton_hoy = QPushButton('Hoy')
        self.boton_hoy.setObjectName('botonSecundario')
        self.boton_actualizar = QPushButton('Actualizar')
        self.boton_actualizar.setObjectName('botonPrincipal')
        self.fila_filtros.addWidget(self.selector_fecha, 2)
        self.fila_filtros.addWidget(self.boton_hoy, 1)
        self.fila_filtros.addWidget(self.boton_actualizar, 1)
        filtro_layout.addLayout(self.fila_filtros)
        self.fechas_info = self._label('', 'descripcion')
        filtro_layout.addWidget(self.fechas_info)
        contenido.addWidget(filtros)

        self.fila_kpi = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_kpi.setSpacing(12)
        self.kpis = {}
        for clave, titulo, color in (
            ('total_medidas', 'Mediciones totales', '#08769B'),
            ('media_viento', 'Viento medio · km/h', '#087F80'),
            ('maximo_viento', 'Viento máximo · km/h', '#A45A3A'),
            ('media_luz', 'Luz media · lux', '#9A6700')
        ):
            tarjeta, interno = self._tarjeta()
            valor = self._label('0', 'valorKpi')
            valor.setStyleSheet(f'color:{color};font-size:28px;font-weight:bold;background:transparent;')
            interno.addWidget(valor)
            interno.addWidget(self._label(titulo, 'textoKpi'))
            self.kpis[clave] = valor
            self.fila_kpi.addWidget(tarjeta, 1)
        contenido.addLayout(self.fila_kpi)

        self.fila_graficas = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_graficas.setSpacing(16)
        graf_v, graf_v_layout = self._tarjeta()
        graf_v_layout.addWidget(self._label('Evolución del viento · km/h', 'tituloTarjeta'))
        self.grafica_viento = GraficaMedidas('Viento', 'km/h', '#087F80')
        graf_v_layout.addWidget(self.grafica_viento)
        graf_l, graf_l_layout = self._tarjeta()
        graf_l_layout.addWidget(self._label('Evolución de la luz · lux', 'tituloTarjeta'))
        self.grafica_luz = GraficaMedidas('Luz', 'lux', '#D29A22')
        graf_l_layout.addWidget(self.grafica_luz)
        self.fila_graficas.addWidget(graf_v, 1)
        self.fila_graficas.addWidget(graf_l, 1)
        contenido.addLayout(self.fila_graficas)

        panel_tabla, tabla_layout = self._tarjeta()
        tabla_layout.addWidget(self._label('Mediciones registradas', 'tituloTarjeta'))
        self.fila_busqueda = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.filtro_sensor = QComboBox()
        self.filtro_sensor.addItem('Todos los sensores', None)
        self.filtro_sensor.addItem('Viento', 'se01')
        self.filtro_sensor.addItem('Luminosidad', 'se04')
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText('Buscar identificador, sensor, valor o fecha...')
        self.busqueda.setClearButtonEnabled(True)
        self.fila_busqueda.addWidget(self.filtro_sensor, 1)
        self.fila_busqueda.addWidget(self.busqueda, 2)
        tabla_layout.addLayout(self.fila_busqueda)
        self.contador = self._label('0 registros', 'descripcion')
        tabla_layout.addWidget(self.contador)
        self.fila_exportar = QHBoxLayout()
        self.boton_exportar_medidas = QPushButton('Exportar medidas (CSV)')
        self.boton_exportar_medidas.setObjectName('botonSecundario')
        self.boton_exportar_reservas = QPushButton('Exportar reservas (CSV)')
        self.boton_exportar_reservas.setObjectName('botonSecundario')
        self.boton_exportar_reservas.setVisible(self.reserva_controller is not None)
        self.fila_exportar.addStretch(1)
        self.fila_exportar.addWidget(self.boton_exportar_medidas)
        self.fila_exportar.addWidget(self.boton_exportar_reservas)
        tabla_layout.addLayout(self.fila_exportar)
        self.tabla = QTableWidget(0, 4)
        self.tabla.setObjectName('tablaHistorial')
        self.tabla.setHorizontalHeaderLabels(['ID', 'Sensor', 'Valor', 'Fecha y hora'])
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setMinimumHeight(300)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tabla_layout.addWidget(self.tabla)
        contenido.addWidget(panel_tabla)
        self.boton_volver = QPushButton('Volver al administrador')
        self.boton_volver.setObjectName('botonSecundario')
        contenido.addWidget(self.boton_volver, alignment=Qt.AlignmentFlag.AlignRight)
        contenido.addStretch()
        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        self.setStyleSheet(ESTILOS)
        self.scroll.viewport().installEventFilter(self)
        self.selector_fecha.dateChanged.connect(self.actualizar)
        self.boton_actualizar.clicked.connect(self.actualizar)
        self.boton_exportar_medidas.clicked.connect(self.exportar_medidas)
        self.boton_exportar_reservas.clicked.connect(self.exportar_reservas)
        self.boton_hoy.clicked.connect(lambda: self.selector_fecha.setDate(QDate.currentDate()))
        self.filtro_sensor.currentIndexChanged.connect(self.mostrar_registros)
        self.busqueda.textChanged.connect(self.mostrar_registros)
        self._establecer_fecha_inicial()
        QTimer.singleShot(0, self.solicitar_reajuste)

    def _label(self, texto, nombre):
        etiqueta = QLabel(str(texto))
        etiqueta.setObjectName(nombre)
        etiqueta.setWordWrap(True)
        return etiqueta

    def _tarjeta(self):
        frame = QFrame()
        frame.setObjectName('tarjeta')
        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(18)
        sombra.setOffset(0, 4)
        sombra.setColor(QColor(11, 42, 67, 18))
        frame.setGraphicsEffect(sombra)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)
        return frame, layout

    def _establecer_fecha_inicial(self):
        fechas = self.historial_controller.obtener_fechas_disponibles()
        fecha = QDate.fromString(fechas[0], 'yyyy-MM-dd') if fechas else QDate.currentDate()
        self.selector_fecha.blockSignals(True)
        self.selector_fecha.setDate(fecha if fecha.isValid() else QDate.currentDate())
        self.selector_fecha.blockSignals(False)
        self.actualizar()

    def actualizar(self, *args):
        fecha = self.selector_fecha.date().toString('yyyy-MM-dd')
        self._medidas = list(self.historial_controller.obtener_medidas_por_dia(fecha) or [])
        estadisticas = self.historial_controller.obtener_estadisticas_dia(fecha)
        for clave, etiqueta in self.kpis.items():
            etiqueta.setText(str(estadisticas.get(clave, 0)))
        viento = [m for m in self._medidas if m.get('sensor_id') == 'se01']
        luz = [m for m in self._medidas if m.get('sensor_id') == 'se04']
        self.grafica_viento.actualizar(viento)
        self.grafica_luz.actualizar(luz)
        fechas = self.historial_controller.obtener_fechas_disponibles()
        self.fechas_info.setText(f'{len(fechas)} días con mediciones registradas · Fecha seleccionada: {self.selector_fecha.date().toString("dd/MM/yyyy")}')
        self.mostrar_registros()

    def mostrar_registros(self, *args):
        sensor = self.filtro_sensor.currentData()
        texto = self.busqueda.text().strip().casefold()
        medidas = []
        for dato in self._medidas:
            if sensor and dato.get('sensor_id') != sensor:
                continue
            if texto and texto not in ' '.join(str(v) for v in dato.values()).casefold():
                continue
            medidas.append(dato)
        medidas.sort(key=lambda m: str(m.get('fecha', '')), reverse=True)
        self._medidas_visibles = medidas
        self.contador.setText(f'{len(medidas)} registros encontrados')
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(len(medidas))
        for fila, medida in enumerate(medidas):
            for columna, valor in enumerate((medida.get('id', ''), medida.get('sensor_id', ''),
                                              medida.get('valor', ''), medida.get('fecha', ''))):
                self.tabla.setItem(fila, columna, QTableWidgetItem(str(valor)))
        self.tabla.setSortingEnabled(True)

    # EXPORTAR A CSV

    def _pedir_ruta(self, nombre_sugerido):
        ruta, _ = QFileDialog.getSaveFileName(
            self, 'Guardar como CSV', nombre_sugerido, 'CSV (*.csv)'
        )
        return ruta

    def _exportar(self, nombre_sugerido, funcion, datos):
        if not datos:
            QMessageBox.information(self, 'Exportar', 'No hay datos que exportar.')
            return
        ruta = self._pedir_ruta(nombre_sugerido)
        if not ruta:
            return
        try:
            total = funcion(ruta, datos)
        except OSError as error:
            QMessageBox.critical(self, 'Exportar', f'No se ha podido guardar el fichero:\n{error}')
            return
        QMessageBox.information(self, 'Exportar', f'Se han exportado {total} registros.')

    def exportar_medidas(self):
        # Exporta lo que se ve en la tabla: respeta el filtro de sensor y la búsqueda.
        fecha = self.selector_fecha.date().toString('yyyy-MM-dd')
        self._exportar(f'medidas_{fecha}.csv', self.exportador.exportar_medidas,
                       self._medidas_visibles)

    def exportar_reservas(self):
        if self.reserva_controller is None:
            return
        hoy = QDate.currentDate().toString('yyyy-MM-dd')
        self._exportar(f'reservas_{hoy}.csv', self.exportador.exportar_reservas,
                       self.reserva_controller.listar())

    def solicitar_reajuste(self):
        if self._reajuste_pendiente:
            return
        self._reajuste_pendiente = True
        QTimer.singleShot(0, self._aplicar_reajuste)

    def _aplicar_reajuste(self):
        self._reajuste_pendiente = False
        if self.isVisible():
            self.actualizar_tamano_panel()

    def actualizar_tamano_panel(self):
        ancho = self.scroll.viewport().width()
        if ancho < 100:
            return
        self.fila_kpi.setDirection(QBoxLayout.Direction.TopToBottom if ancho < 700 else QBoxLayout.Direction.LeftToRight)
        self.fila_graficas.setDirection(QBoxLayout.Direction.TopToBottom if ancho < 1050 else QBoxLayout.Direction.LeftToRight)
        self.fila_filtros.setDirection(QBoxLayout.Direction.TopToBottom if ancho < 560 else QBoxLayout.Direction.LeftToRight)
        self.fila_busqueda.setDirection(QBoxLayout.Direction.TopToBottom if ancho < 650 else QBoxLayout.Direction.LeftToRight)
        margen = 14 if ancho < 570 else 28
        self.contenedor.layout().setContentsMargins(margen, 25, margen, 30)

    def showEvent(self, event):
        super().showEvent(event)
        self.solicitar_reajuste()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, '_reajuste_pendiente'):
            self.solicitar_reajuste()

    def eventFilter(self, objeto, evento):
        if objeto is self.scroll.viewport() and evento.type() == QEvent.Type.Resize:
            self.solicitar_reajuste()
        return super().eventFilter(objeto, evento)
