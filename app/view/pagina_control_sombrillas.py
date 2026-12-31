from PyQt6.QtWidgets import (QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFrame, QScrollArea, QButtonGroup, QBoxLayout, QSizePolicy, QProgressBar)
from PyQt6.QtCore import Qt, QPointF, QVariantAnimation, QEasingCurve, QTimer
from PyQt6.QtGui import QPainter, QPen, QColor, QPolygonF, QFont


class GraficaViento(QWidget):
    """Indicador continuo: el extremo derecho se mueve suavemente con cada lectura."""
    def __init__(self):
        super().__init__()
        self.valores = []
        self.umbral = 50.0
        self.actual = None
        self.anterior = None
        self.visual = None
        self.setMinimumHeight(175)
        self.animacion = QVariantAnimation(self)
        self.animacion.setDuration(850)
        self.animacion.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.animacion.valueChanged.connect(self._animar)

    def _animar(self, valor):
        self.visual = float(valor)
        self.update()

    def actualizar(self, valores, umbral):
        nuevos = [float(v) for v in valores if v is not None]
        umbral = max(.01, float(umbral))
        self.valores = nuevos
        self.umbral = umbral
        if not nuevos:
            self.actual = self.visual = None
            self.update()
            return
        nuevo = nuevos[-1]
        if nuevo == self.actual:
            self.update()
            return
        partida = self.visual if self.visual is not None else nuevo
        self.anterior = partida
        self.actual = nuevo
        self.animacion.stop()
        self.animacion.setStartValue(partida)
        self.animacion.setEndValue(nuevo)
        self.animacion.start()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        m = 36
        ancho, alto = max(1, self.width()-2*m), max(1, self.height()-2*m)
        escala = max(self.umbral*1.2, (self.visual or 0)*1.15, 1)
        def y(v):
            return m + alto - v/escala*alto
        p.setPen(QPen(QColor('#E6EEF0'), 1))
        for i in range(5):
            yy = int(m+alto*i/4)
            p.drawLine(m, yy, m+ancho, yy)
        p.setPen(QPen(QColor('#D9442B'), 1.5, Qt.PenStyle.DashLine))
        p.drawLine(m, int(y(self.umbral)), m+ancho, int(y(self.umbral)))
        p.drawText(m+5, max(15,int(y(self.umbral))-7), f'Umbral {self.umbral:g} km/h')
        if self.visual is not None:
            p.setPen(QPen(QColor('#08769B'), 3))
            p.drawLine(QPointF(m,y(self.visual)), QPointF(m+ancho,y(self.visual)))
            p.setPen(QPen(QColor('#08769B'), 9))
            p.drawPoint(QPointF(m+ancho,y(self.visual)))
        p.end()


class PaginaControlSombrillas(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName('paginaControlSombrillas')
        self.botones_sombrilla = {}
        self._estados = {}
        self._modo = 'AUTOMATICO'
        self.setStyleSheet('''
            QWidget#paginaControlSombrillas, QWidget#contenedorSombrillas {background:#FBF8F1;}
            QScrollArea {background:#FBF8F1;border:none;}
            QLabel#tituloPagina {color:#08769B;font-size:30px;font-weight:bold;background:transparent;}
            QLabel#subtituloPagina, QLabel#nota {color:#607D8B;font-size:14px;background:transparent;}
            QFrame#tarjeta {background:#FFFFFF;border:1px solid #DDE8E9;border-radius:15px;}
            QFrame#metrica {background:#F0F7F9;border:1px solid #DDE8E9;border-radius:12px;}
            QLabel#tituloTarjeta {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
            QLabel#dato {color:#0B2A43;font-size:26px;font-weight:bold;background:transparent;}
            QLabel#etiqueta {color:#607D8B;font-size:13px;background:transparent;}
            QPushButton#botonOpcion {background:#FFFFFF;color:#0B6E99;border:1px solid #0B6E99;
                border-radius:14px;padding:9px 12px;font-size:13px;}
            QPushButton#botonOpcion:checked {background:#087F80;color:white;border-color:#087F80;}
            QPushButton#botonPrincipal {background:#08769B;color:white;border:none;
                border-radius:12px;padding:11px 15px;font-weight:bold;}
            QPushButton#botonPrincipal:hover {background:#065C7A;}
            QPushButton#botonSombrilla {border:2px solid #DDE8E9;border-radius:12px;
                min-height:100px;background:#F4F7F8;color:#0B2A43;font-weight:bold;font-size:14px;}
            QPushButton#botonSombrilla:hover {border-color:#087F80;}
            QPushButton#botonSombrilla:checked {border:3px solid #F0664A;}
        ''')
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0,0,0,0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        contenedor = QWidget()
        contenedor.setObjectName('contenedorSombrillas')
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(30,25,30,30)
        layout.setSpacing(12)
        titulo = QLabel('Control de sombrillas')
        titulo.setObjectName('tituloPagina')
        self.subtitulo = QLabel('0 sombrillas · modo automático')
        self.subtitulo.setObjectName('subtituloPagina')
        layout.addWidget(titulo)
        layout.addWidget(self.subtitulo)
        self.fila_superior = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_superior.setSpacing(16)
        grafica_card, lg = self._tarjeta('Viento hoy (km/h)')
        self.grafica = GraficaViento()
        lg.addWidget(self.grafica)
        self.lectura_viento = QLabel('Última lectura: sin datos')
        self.lectura_viento.setObjectName('nota')
        lg.addWidget(self.lectura_viento)
        self.grafica.animacion.valueChanged.connect(self._actualizar_lectura)
        acciones, la = self._tarjeta('Acciones manuales')
        la.addWidget(self._etiqueta('Modo de control'))
        self.boton_automatico = self._opcion('Automático')
        self.boton_manual = self._opcion('Manual')
        la.addLayout(self._grupo([self.boton_automatico, self.boton_manual]))
        la.addWidget(self._etiqueta('Acción'))
        self.boton_forzar_apertura = QPushButton('☀  Forzar apertura')
        self.boton_forzar_apertura.setObjectName('botonOpcion')
        self.boton_forzar_cierre = QPushButton('✕  Forzar cierre')
        self.boton_forzar_cierre.setObjectName('botonPrincipal')
        fila = QHBoxLayout()
        fila.addWidget(self.boton_forzar_apertura)
        fila.addWidget(self.boton_forzar_cierre)
        self.boton_forzar_apertura.clicked.connect(lambda: self._accion_pulsada('APERTURA'))
        self.boton_forzar_cierre.clicked.connect(lambda: self._accion_pulsada('CIERRE'))
        la.addLayout(fila)
        self.aviso_accion = QLabel('Selecciona una acción para aplicarla al ámbito elegido.')
        self.aviso_accion.setObjectName('nota')
        self.aviso_accion.setWordWrap(True)
        la.addWidget(self.aviso_accion)
        la.addWidget(self._etiqueta('Aplicar a'))
        self.boton_todas = self._opcion('Todas')
        self.boton_fila1 = self._opcion('1.ª línea')
        self.boton_seleccionadas = self._opcion('Seleccionadas')
        self.boton_todas.setChecked(True)
        la.addLayout(self._grupo([self.boton_todas, self.boton_fila1, self.boton_seleccionadas]))
        aviso = QLabel('Al forzar el cierre se genera una alerta de seguridad y se avisa a los usuarios con reserva.')
        aviso.setObjectName('nota')
        aviso.setWordWrap(True)
        la.addWidget(aviso)
        la.addStretch()
        self.panel_acciones = acciones
        self.panel_grafica = grafica_card
        # El viento es una banda de información, no una tarjeta aislada.
        layout.addWidget(grafica_card)
        resumen = QHBoxLayout()
        resumen.setSpacing(12)
        self.total_libres = self._metrica(resumen, 'LIBRES', '#16804A')
        self.total_reservadas = self._metrica(resumen, 'RESERVADAS', '#08769B')
        self.total_cerradas = self._metrica(resumen, 'CERRADAS', '#8263A5')
        self.resumen_layout = resumen
        estado_card, le = self._tarjeta('Estado de cada sombrilla')
        self.grid_sombrillas = QGridLayout()
        self.grid_sombrillas.setSpacing(18)
        le.addWidget(self._etiqueta('ZONA DE ARENA  ·  Pulsa una sombrilla para seleccionarla'))
        self.area_arena = QFrame()
        self.area_arena.setStyleSheet('QFrame{background:#F7E9CF;border:1px solid #E6D1A8;border-radius:16px;}')
        arena_layout = QVBoxLayout(self.area_arena)
        arena_layout.setContentsMargins(18,24,18,24)
        arena_layout.addLayout(self.grid_sombrillas)
        le.addWidget(self.area_arena)

        leyenda = QLabel('● Libre     ● Reservada     ● Cerrada      · Borde naranja: seleccionada')
        leyenda.setObjectName('nota')
        leyenda.setWordWrap(True)
        le.addWidget(leyenda)
        self.panel_playa = estado_card
        self.zona_operaciones = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.zona_operaciones.setSpacing(14)
        self.zona_operaciones.addWidget(estado_card, 3)
        self.zona_operaciones.addWidget(acciones, 2)
        layout.addLayout(self.zona_operaciones)
        layout.addLayout(resumen)
        estado_inferior, li = self._tarjeta('Supervisión en tiempo real')
        self.indicador_inferior = QLabel('●  Esperando cambios en las sombrillas')
        self.indicador_inferior.setStyleSheet('color:#08769B;font-size:19px;font-weight:bold;background:transparent;')
        li.addWidget(self.indicador_inferior)
        self.detalle_inferior = QLabel('Los cambios confirmados se reflejarán aquí al actualizarse los estados.')
        self.detalle_inferior.setObjectName('nota')
        self.detalle_inferior.setWordWrap(True)
        li.addWidget(self.detalle_inferior)
        self.pulso = QProgressBar()
        self.pulso.setRange(0,100)
        self.pulso.setValue(0)
        self.pulso.setTextVisible(False)
        self.pulso.setFixedHeight(10)
        self.pulso.setStyleSheet('QProgressBar{background:#E7F3F8;border:0;border-radius:5px;}QProgressBar::chunk{background:#087F80;border-radius:5px;}')
        li.addWidget(self.pulso)
        self.animacion_pulso = QVariantAnimation(self)
        self.animacion_pulso.setDuration(700)
        self.animacion_pulso.setStartValue(0)
        self.animacion_pulso.setEndValue(100)
        self.animacion_pulso.valueChanged.connect(lambda v: self.pulso.setValue(int(v)))
        layout.addWidget(estado_inferior)
        layout.addStretch()
        scroll.setWidget(contenedor)
        principal.addWidget(scroll)
        self._columnas = 0
        self._accion_pendiente = None

    def _actualizar_lectura(self, valor):
        if self.grafica.actual is not None:
            self.lectura_viento.setText(f'Última lectura: {self.grafica.actual:.1f} km/h  ·  Indicador: {float(valor):.1f} km/h')

    def _accion_pulsada(self, accion):
        # El controlador conectado a clicked ejecuta la operación real.
        # Este mensaje no afirma que la operación haya tenido éxito.
        self._accion_pendiente = accion
        nombre = 'apertura' if accion == 'APERTURA' else 'cierre'
        self.aviso_accion.setText(f'Solicitud de {nombre} enviada. Comprueba el estado actualizado de las sombrillas.')
        self.boton_forzar_apertura.setStyleSheet('background:#E3F5ED;color:#16804A;border:2px solid #16804A;border-radius:12px;padding:11px;font-weight:bold;' if accion == 'APERTURA' else '')
        self.boton_forzar_cierre.setStyleSheet('background:#FCE8E6;color:#C62828;border:2px solid #C62828;border-radius:12px;padding:11px;font-weight:bold;' if accion == 'CIERRE' else '')
        QTimer.singleShot(950, lambda: (self.boton_forzar_apertura.setStyleSheet(''), self.boton_forzar_cierre.setStyleSheet('')))

    def _tarjeta(self, titulo):
        frame = QFrame()
        frame.setObjectName('tarjeta')
        caja = QVBoxLayout(frame)
        caja.setContentsMargins(22,20,22,20)
        caja.setSpacing(13)
        label = QLabel(titulo)
        label.setObjectName('tituloTarjeta')
        caja.addWidget(label)
        return frame, caja

    def _etiqueta(self, texto):
        label = QLabel(texto)
        label.setObjectName('etiqueta')
        return label

    def _metrica(self, fila, nombre, color):
        tarjeta = QFrame()
        tarjeta.setObjectName('metrica')
        caja = QVBoxLayout(tarjeta)
        caja.setContentsMargins(18,12,18,12)
        nombre_label = self._etiqueta(nombre)
        cifra = QLabel('0')
        cifra.setObjectName('dato')
        cifra.setStyleSheet(f'color:{color};background:transparent;font-size:26px;font-weight:bold;')
        caja.addWidget(nombre_label)
        caja.addWidget(cifra)
        fila.addWidget(tarjeta)
        return cifra

    def _opcion(self, texto):
        boton = QPushButton(texto)
        boton.setObjectName('botonOpcion')
        boton.setCheckable(True)
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        return boton

    def _grupo(self, botones):
        grupo = QButtonGroup(self)
        grupo.setExclusive(True)
        fila = QHBoxLayout()
        for boton in botones:
            grupo.addButton(boton)
            fila.addWidget(boton)
        return fila

    def actualizar_modo(self, modo):
        self._modo = modo
        self.boton_automatico.setChecked(modo == 'AUTOMATICO')
        self.boton_manual.setChecked(modo == 'MANUAL')
        self._actualizar_subtitulo()

    def _actualizar_subtitulo(self):
        texto = 'modo automático' if self._modo == 'AUTOMATICO' else 'modo manual'
        self.subtitulo.setText(f'{len(self.botones_sombrilla)} sombrillas · {texto}')

    def actualizar_sombrillas(self, sombrillas):
        anteriores = dict(self._estados)
        ids_actuales = {s['id'] for s in sombrillas}
        for id_ in list(self.botones_sombrilla):
            if id_ not in ids_actuales:
                boton = self.botones_sombrilla.pop(id_)
                self.grid_sombrillas.removeWidget(boton)
                boton.deleteLater()
                self._estados.pop(id_, None)
        colores = {
            'LIBRE': ('#E3F5ED','#16804A','☂','Libre'),
            'RESERVADA': ('#E7F3F8','#08769B','☂','Reservada'),
            'CERRADA': ('#F0ECF7','#8263A5','☂','Cerrada')
        }
        for sombrilla in sombrillas:
            id_ = sombrilla['id']
            boton = self.botones_sombrilla.get(id_)
            if boton is None:
                boton = QPushButton()
                boton.setObjectName('botonSombrilla')
                boton.setCheckable(True)
                boton.setCursor(Qt.CursorShape.PointingHandCursor)
                self.botones_sombrilla[id_] = boton
            estado = sombrilla['estado']
            if self._estados.get(id_) != estado:
                fondo, color, icono, texto = colores.get(estado, ('#F4F7F8','#607D8B','☂',estado.title()))
                boton.setText(f'{icono}\n{id_.upper()}\n{texto}')
                boton.setStyleSheet(
                    f'QPushButton{{background:{fondo};color:{color};border:2px solid {color};'
                    'border-radius:12px;min-height:100px;font-size:14px;font-weight:bold;}'
                    'QPushButton:checked{border:4px solid #F0664A;}'
                )
                self._estados[id_] = estado
        cambios = [(s['id'], anteriores[s['id']], s['estado']) for s in sombrillas
                   if s['id'] in anteriores and anteriores[s['id']] != s['estado']]
        if cambios:
            self.indicador_inferior.setText(f'●  {len(cambios)} sombrilla(s) han cambiado de estado')
            self.detalle_inferior.setText(' · '.join(f'{i.upper()}: {antes.lower()} → {despues.lower()}'
                                                      for i, antes, despues in cambios[:5]))
            self.animacion_pulso.stop()
            self.animacion_pulso.start()
        self._redistribuir()
        self.total_libres.setText(str(sum(s['estado']=='LIBRE' for s in sombrillas)))
        self.total_reservadas.setText(str(sum(s['estado']=='RESERVADA' for s in sombrillas)))
        self.total_cerradas.setText(str(sum(s['estado']=='CERRADA' for s in sombrillas)))
        self._actualizar_subtitulo()

    def _redistribuir(self):
        columnas = 2 if self.width() < 850 else 3
        if columnas == self._columnas and self.grid_sombrillas.count() == len(self.botones_sombrilla):
            return
        self._columnas = columnas
        for boton in self.botones_sombrilla.values():
            self.grid_sombrillas.removeWidget(boton)
        for i, boton in enumerate(self.botones_sombrilla.values()):
            self.grid_sombrillas.addWidget(boton, i//columnas, i%columnas)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.zona_operaciones.setDirection(QBoxLayout.Direction.TopToBottom if self.width()<850
                                        else QBoxLayout.Direction.LeftToRight)
        self._redistribuir()

    def ambito(self):
        if self.boton_fila1.isChecked():
            return 'FILA_1'
        if self.boton_seleccionadas.isChecked():
            return [i for i,b in self.botones_sombrilla.items() if b.isChecked()]
        return 'TODAS'
