import math
from PyQt6.QtCore import Qt, QDate, QTimer, QEvent, QVariantAnimation, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout,
    QGridLayout, QFrame, QDateEdit, QScrollArea, QProgressBar, QGraphicsDropShadowEffect, QSizePolicy)

ESTILOS = '''
QWidget#paginaReservaSombrilla, QWidget#contenedorSombrilla {background:#FBF8F1;}
QScrollArea {background:#FBF8F1;border:none;}
QFrame#tarjeta {background:white;border:1px solid #DDE8E9;border-radius:18px;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#tituloTarjeta {color:#0B2A43;font-size:20px;font-weight:bold;background:transparent;}
QLabel#descripcionPagina {color:#607D8B;font-size:13px;background:transparent;}
QDateEdit#selectorFecha {background:#F8FAFC;color:#0B2A43;border:1px solid #C8DDE5;border-radius:10px;padding:10px;font-size:15px;font-weight:bold;}
QDateEdit#selectorFecha::drop-down {background:#E7F3F8;border:0;width:32px;}
QCalendarWidget QWidget {background:white;color:#0B2A43;}
QCalendarWidget QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;selection-color:white;}
QPushButton#botonFecha {background:#E7F3F8;color:#08769B;border:1px solid #B8D9E8;border-radius:10px;padding:10px 18px;font-weight:bold;}
QPushButton#botonFecha:hover {background:#D3EAF3;}
QFrame#zonaArena {background:#F1E2C5;border:0;border-radius:12px;}
QPushButton#botonSombrilla {background:#DFF3E7;color:#1E8E5A;border:2px solid #1E8E5A;border-radius:10px;font-size:15px;font-weight:bold;}
QPushButton#botonSombrilla:hover {background:#C2EBD5;}
QPushButton#botonSombrilla[estado="RESERVADA"] {background:#DDEBF2;color:#0B6E99;border-color:#0B6E99;}
QPushButton#botonSombrilla[estado="CERRADA"] {background:#ECEEF0;color:#8A97A0;border-color:#8A97A0;}
QPushButton#botonSombrilla[seleccionada="true"] {background:#087F80;color:white;border-color:#065F60;}
QLabel#leyendaLibre {color:#1E8E5A;background:transparent;}
QLabel#leyendaReservada {color:#0B6E99;background:transparent;}
QLabel#leyendaCerrada {color:#8A97A0;background:transparent;}
QFrame#bloqueResumen {background:#F0F7F9;border:1px solid #DBEAF0;border-radius:12px;}
QLabel#etiquetaResumen {color:#607D8B;font-size:12px;background:transparent;}
QLabel#valorResumen {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
QLabel#textoSeleccion {color:#0B2A43;font-size:17px;font-weight:bold;background:transparent;}
QLabel#estadoResumen {background:#E3F5ED;color:#237A57;border-radius:9px;padding:11px;font-weight:bold;}
QLabel#avisoViento {background:#FFF1E9;color:#A45A3A;border-radius:9px;padding:12px;}
QProgressBar {background:#DDEBF0;color:#0B2A43;border:none;border-radius:8px;text-align:center;min-height:22px;font-weight:bold;}
QProgressBar::chunk {background:#2FB8B0;border-radius:8px;}
QPushButton#botonPrincipal {background:#087F80;color:white;border:none;border-radius:10px;padding:12px;font-weight:bold;}
QPushButton#botonPrincipal:hover {background:#066A6B;}
QPushButton#botonPrincipal:disabled {background:#B8C9D0;}
QPushButton#botonSecundario {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px 20px;font-weight:bold;}
QPushButton#botonSecundario:hover {background:#E7F3F8;}
'''

class OlasAnimadas(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(33)
        self.fase = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.avanzar)
        self.timer.start(90)

    def avanzar(self):
        if self.isVisible():
            self.fase += 0.15
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for numero, color, base in [(0, '#BDE8EA', 9), (1, '#60C5CF', 18), (2, '#08769B', 27)]:
            ruta = QPainterPath()
            ruta.moveTo(0, base)
            for x in range(0, self.width() + 4, 4):
                ruta.lineTo(x, base + 3 * math.sin(x / 38 + self.fase + numero))
            p.setPen(QPen(QColor(color), 2.5))
            p.drawPath(ruta)
        p.end()


class PaginaReservaSombrilla(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName('paginaReservaSombrilla')
        self.sombrilla_seleccionada = None
        self.datos_sombrilla_seleccionada = None
        self.botones_sombrillas = {}
        self._lista = []
        self._columnas = None
        self._disposicion = None
        self._animaciones = {}
        self._esperando = True
        self._reajuste_pendiente = False

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollSombrilla')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorSombrilla')
        contenido = QVBoxLayout(self.contenedor)
        contenido.setContentsMargins(28, 25, 28, 30)
        contenido.setSpacing(18)
        contenido.addWidget(self._label('ÁGORA HÁBITAT / RESERVAS', 'etiquetaSuperior'))
        self.titulo = self._label('Reserva tu sombrilla', 'tituloPagina')
        contenido.addWidget(self.titulo)
        contenido.addWidget(self._label('Selecciona una fecha y elige una sombrilla disponible en el mapa.', 'descripcionPagina'))

        fecha_panel, fecha_layout = self._tarjeta()
        fecha_layout.addWidget(self._label('¿Cuándo quieres reservar?', 'tituloTarjeta'))
        fecha_layout.addWidget(self._label('Selecciona un día para consultar la disponibilidad.', 'descripcionPagina'))
        self.fila_fecha = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_fecha.setSpacing(10)
        self.fecha = QDateEdit()
        self.fecha.setObjectName('selectorFecha')
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat('dd MMMM yyyy')
        self.fecha.setMinimumDate(QDate.currentDate())
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMinimumHeight(48)
        self.fecha.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.boton_hoy = QPushButton('Hoy')
        self.boton_manana = QPushButton('Mañana')
        for boton in (self.boton_hoy, self.boton_manana):
            boton.setObjectName('botonFecha')
            boton.setMinimumHeight(48)
        self.boton_hoy.clicked.connect(lambda: self.fecha.setDate(QDate.currentDate()))
        self.boton_manana.clicked.connect(lambda: self.fecha.setDate(QDate.currentDate().addDays(1)))
        self.fila_fecha.addWidget(self.fecha, 1)
        self.fila_fecha.addWidget(self.boton_hoy)
        self.fila_fecha.addWidget(self.boton_manana)
        fecha_layout.addLayout(self.fila_fecha)
        contenido.addWidget(fecha_panel)

        self.zona_contenido = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.zona_contenido.setSpacing(18)
        self.panel_mapa, mapa = self._tarjeta()
        mapa.addWidget(self._label('Elige tu sombrilla', 'tituloTarjeta'))
        self.estado_mapa = self._label('Esperando disponibilidad...', 'descripcionPagina')
        mapa.addWidget(self.estado_mapa)
        orilla = self._label('Ágora Hábitat', 'etiquetaSuperior')
        orilla.setAlignment(Qt.AlignmentFlag.AlignRight)
        mapa.addWidget(orilla)
        mapa.addWidget(OlasAnimadas())
        arena = QFrame()
        arena.setObjectName('zonaArena')
        interior_arena = QVBoxLayout(arena)
        interior_arena.setContentsMargins(12, 15, 12, 15)
        self.grid_sombrillas = QGridLayout()
        self.grid_sombrillas.setSpacing(10)
        interior_arena.addLayout(self.grid_sombrillas)
        mapa.addWidget(arena)
        leyenda = QHBoxLayout()
        for texto, nombre in [('● Libre', 'leyendaLibre'), ('● Reservada', 'leyendaReservada'), ('● Cerrada', 'leyendaCerrada')]:
            leyenda.addWidget(self._label(texto, nombre))
        mapa.addLayout(leyenda)
        estadistica = QFrame()
        estadistica.setObjectName('bloqueResumen')
        stats = QVBoxLayout(estadistica)
        stats.addWidget(self._label('Disponibilidad del día', 'tituloTarjeta'))
        self.info_disponibilidad = self._label('Pendiente de consultar', 'valorResumen')
        stats.addWidget(self.info_disponibilidad)
        self.barra_disponibilidad = QProgressBar()
        self.barra_disponibilidad.setRange(0, 100)
        self.barra_disponibilidad.setValue(0)
        self.barra_disponibilidad.setFormat('%p% libres')
        stats.addWidget(self.barra_disponibilidad)
        self.detalle_estados = self._label('Sin información todavía', 'descripcionPagina')
        stats.addWidget(self.detalle_estados)
        mapa.addWidget(estadistica)
        mapa.addStretch()

        self.panel_seleccion, seleccion = self._tarjeta()
        seleccion.addWidget(self._label('Tu selección', 'tituloTarjeta'))
        self.estado_actualizacion = self._label('○ Pendiente de selección', 'estadoResumen')
        seleccion.addWidget(self.estado_actualizacion)
        self.label_seleccion = self._label('Selecciona una sombrilla disponible', 'textoSeleccion')
        seleccion.addWidget(self.label_seleccion)
        self.label_fecha_seleccion = self._label('', 'descripcionPagina')
        seleccion.addWidget(self.label_fecha_seleccion)
        self.resumen_fecha = self._dato(seleccion, 'FECHA', self.fecha.date().toString('dd/MM/yyyy'))
        self.resumen_sombrilla = self._dato(seleccion, 'SOMBRILLA', 'Sin seleccionar')
        self.resumen_fila = self._dato(seleccion, 'UBICACIÓN', 'Sin seleccionar')
        seleccion.addWidget(self._label('Si el viento supera el umbral de seguridad, las sombrillas pueden cerrarse automáticamente.', 'avisoViento'))
        seleccion.addStretch()
        self.boton_reservar = QPushButton('Confirmar reserva')
        self.boton_reservar.setObjectName('botonPrincipal')
        self.boton_reservar.setMinimumHeight(48)
        self.boton_reservar.setEnabled(False)
        seleccion.addWidget(self.boton_reservar)
        self.zona_contenido.addWidget(self.panel_mapa, 3)
        self.zona_contenido.addWidget(self.panel_seleccion, 2)
        contenido.addLayout(self.zona_contenido)
        self.boton_volver = QPushButton('Volver al inicio')
        self.boton_volver.setObjectName('botonSecundario')
        contenido.addWidget(self.boton_volver, alignment=Qt.AlignmentFlag.AlignRight)
        contenido.addStretch()
        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        self.setStyleSheet(ESTILOS)
        self.scroll.viewport().installEventFilter(self)
        self.fecha.dateChanged.connect(self._fecha_cambiada)
        QTimer.singleShot(0, self.solicitar_reajuste)

    def _label(self, texto, nombre):
        etiqueta = QLabel(texto)
        etiqueta.setObjectName(nombre)
        etiqueta.setWordWrap(True)
        return etiqueta

    def _tarjeta(self):
        frame = QFrame()
        frame.setObjectName('tarjeta')
        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(22)
        sombra.setOffset(0, 5)
        sombra.setColor(QColor(11, 42, 67, 18))
        frame.setGraphicsEffect(sombra)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)
        return frame, layout

    def _dato(self, layout, nombre, texto):
        frame = QFrame()
        frame.setObjectName('bloqueResumen')
        vertical = QVBoxLayout(frame)
        vertical.addWidget(self._label(nombre, 'etiquetaResumen'))
        valor = self._label(texto, 'valorResumen')
        vertical.addWidget(valor)
        layout.addWidget(frame)
        return valor

    def _fecha_cambiada(self, fecha):
        self.resumen_fecha.setText(fecha.toString('dd/MM/yyyy'))
        self._limpiar_seleccion()
        self._esperando = True
        self.estado_mapa.setText('Esperando disponibilidad de la fecha seleccionada...')
        self.estado_actualizacion.setText('↻ Consultando disponibilidad...')
        self.info_disponibilidad.setText('Esperando datos')
        self.detalle_estados.setText('Pendiente de actualización desde el controlador')
        for boton in self.botones_sombrillas.values():
            boton.setEnabled(False)
        self._animar_barra(0)
        self._destello(self.estado_actualizacion)

    def actualizar_sombrillas(self, sombrillas):
        self._esperando = False
        self._limpiar_seleccion()
        self._lista = list(sombrillas or [])
        while self.grid_sombrillas.count():
            item = self.grid_sombrillas.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.botones_sombrillas.clear()
        for s in self._lista:
            estado = str(s.get('estado_visual', 'CERRADA')).upper()
            boton = QPushButton(f"☂\n{str(s['id']).upper()}")
            boton.setObjectName('botonSombrilla')
            boton.setProperty('estado', estado)
            boton.setProperty('seleccionada', 'false')
            boton.setMinimumSize(68, 70)
            boton.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            if estado == 'LIBRE':
                boton.clicked.connect(lambda checked=False, dato=s: self.seleccionar_sombrilla(dato))
            else:
                boton.setEnabled(False)
            self.botones_sombrillas[s['id']] = boton
        self._columnas = None
        self._redistribuir_sombrillas()
        total = len(self._lista)
        libres = sum(str(s.get('estado_visual', '')).upper() == 'LIBRE' for s in self._lista)
        reservadas = sum(str(s.get('estado_visual', '')).upper() == 'RESERVADA' for s in self._lista)
        cerradas = sum(str(s.get('estado_visual', '')).upper() == 'CERRADA' for s in self._lista)
        porcentaje = round(100 * libres / total) if total else 0
        self.info_disponibilidad.setText(f'{libres} de {total} sombrillas disponibles')
        self.detalle_estados.setText(f'Libres: {libres} · Reservadas: {reservadas} · Cerradas: {cerradas}')
        self.estado_mapa.setText('✓ Disponibilidad actualizada' if total else 'No hay sombrillas para esta fecha')
        self.estado_actualizacion.setText('✓ Datos actualizados · Elige una sombrilla')
        self._animar_barra(porcentaje)
        self._destello(self.estado_actualizacion)

    def _redistribuir_sombrillas(self):
        if not hasattr(self, 'grid_sombrillas'):
            return
        # Usar el ancho del mapa una vez visible, no un ancho provisional de la pagina.
        ancho = self.panel_mapa.width()
        if ancho < 100:
            ancho_panel = self.scroll.viewport().width()
            ancho = ancho_panel * (0.6 if ancho_panel >= 850 else 1.0) - 65
        columnas = 1 if ancho < 220 else (2 if ancho < 390 else 3)
        if columnas == self._columnas:
            return
        self._columnas = columnas
        while self.grid_sombrillas.count():
            self.grid_sombrillas.takeAt(0)
        fila_grid = 0
        for fila in sorted({s.get('fila', 0) for s in self._lista}, key=str):
            grupo = [s for s in self._lista if s.get('fila', 0) == fila]
            for indice, s in enumerate(grupo):
                self.grid_sombrillas.addWidget(self.botones_sombrillas[s['id']], fila_grid + indice // columnas, indice % columnas)
            fila_grid += (len(grupo) + columnas - 1) // columnas
        for i in range(3):
            self.grid_sombrillas.setColumnStretch(i, 1 if i < columnas else 0)

    def seleccionar_sombrilla(self, sombrilla):
        if self._esperando or str(sombrilla.get('estado_visual', '')).upper() != 'LIBRE':
            return
        self.sombrilla_seleccionada = sombrilla['id']
        self.datos_sombrilla_seleccionada = sombrilla
        codigo = str(sombrilla['id']).upper()
        fila = sombrilla.get('fila', '-')
        fecha = self.fecha.date().toString('dd/MM/yyyy')
        self.label_seleccion.setText(f'☂ Sombrilla {codigo}')
        self.label_fecha_seleccion.setText(f'Fila {fila} · {fecha}')
        self.resumen_sombrilla.setText(codigo)
        self.resumen_fila.setText(f'Fila {fila}')
        self.estado_actualizacion.setText('✓ Disponible · Pendiente de confirmar')
        self.boton_reservar.setEnabled(True)
        for id_sombrilla, boton in self.botones_sombrillas.items():
            boton.setProperty('seleccionada', 'true' if id_sombrilla == sombrilla['id'] else 'false')
            boton.style().unpolish(boton)
            boton.style().polish(boton)
        self._destello(self.estado_actualizacion)
        self._destello(self.resumen_sombrilla.parentWidget())

    def _limpiar_seleccion(self):
        self.sombrilla_seleccionada = None
        self.datos_sombrilla_seleccionada = None
        self.label_seleccion.setText('Selecciona una sombrilla disponible')
        self.label_fecha_seleccion.clear()
        self.resumen_sombrilla.setText('Sin seleccionar')
        self.resumen_fila.setText('Sin seleccionar')
        self.boton_reservar.setEnabled(False)
        for boton in self.botones_sombrillas.values():
            boton.setProperty('seleccionada', 'false')
            boton.style().unpolish(boton)
            boton.style().polish(boton)

    def obtener_sombrilla_seleccionada(self):
        return self.sombrilla_seleccionada

    def _animar_barra(self, porcentaje):
        anterior = self._animaciones.get('barra')
        if anterior:
            anterior.stop()
        a = QPropertyAnimation(self.barra_disponibilidad, b'value', self)
        a.setStartValue(self.barra_disponibilidad.value())
        a.setEndValue(porcentaje)
        a.setDuration(750)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animaciones['barra'] = a
        a.start()

    def _destello(self, widget):
        clave = id(widget)
        if clave in self._animaciones:
            self._animaciones[clave].stop()
        a = QVariantAnimation(self)
        a.setStartValue(QColor('#B9EFE1'))
        a.setEndValue(QColor('#F0F7F9'))
        a.setDuration(700)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        def aplicar(color):
            if widget.objectName() == 'estadoResumen':
                widget.setStyleSheet(f'background:{color.name()};color:#237A57;border-radius:9px;padding:11px;font-weight:bold;')
            else:
                widget.setStyleSheet(f'background:{color.name()};border:1px solid #DBEAF0;border-radius:12px;')
        a.valueChanged.connect(aplicar)
        self._animaciones[clave] = a
        a.start()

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
        if not hasattr(self, 'zona_contenido'):
            return
        ancho = self.scroll.viewport().width()
        if ancho < 100:
            return
        nuevo = 'vertical' if ancho < 850 else 'horizontal'
        if nuevo != self._disposicion:
            self.zona_contenido.setDirection(
                QBoxLayout.Direction.TopToBottom if nuevo == 'vertical' else QBoxLayout.Direction.LeftToRight)
            self._disposicion = nuevo
        self.fila_fecha.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 500 else QBoxLayout.Direction.LeftToRight)
        self.contenedor.layout().activate()
        self._redistribuir_sombrillas()

    def eventFilter(self, objeto, evento):
        if objeto is self.scroll.viewport() and evento.type() == QEvent.Type.Resize:
            self.solicitar_reajuste()
        return super().eventFilter(objeto, evento)

    def showEvent(self, event):
        super().showEvent(event)
        self.solicitar_reajuste()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, '_reajuste_pendiente'):
            self.solicitar_reajuste()
