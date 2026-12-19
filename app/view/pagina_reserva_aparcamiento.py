from PyQt6.QtCore import Qt, QDate, QTimer, QVariantAnimation, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout, QGridLayout,
    QFrame, QComboBox, QDateEdit, QLineEdit, QScrollArea, QSizePolicy,
    QGraphicsDropShadowEffect, QProgressBar
)


class AnimacionAparcamiento(QWidget):
    """Plaza esquemática con carretera animada, sin representar ocupación inventada."""

    def __init__(self):
        super().__init__()
        self.fase = 0
        self.seleccion = False
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.avanzar)
        self.timer.start(65)

    def avanzar(self):
        if self.isVisible():
            self.fase = (self.fase + 2) % 36
            self.update()

    def set_seleccion(self, seleccion):
        self.seleccion = bool(seleccion)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor('#E7F3F8'))
        p.drawRoundedRect(0, 0, w, h, 12, 12)
        # Carril con marcas que se desplazan suavemente.
        p.setBrush(QColor('#B7CBD2'))
        p.drawRoundedRect(10, h - 48, max(1, w-20), 38, 8, 8)
        p.setBrush(QColor('#FFFFFF'))
        for x in range(-30 + self.fase, w-15, 36):
            p.drawRoundedRect(x, h - 31, 19, 4, 2, 2)
        # Coche de perfil, con carrocería, ventanillas, faros y ruedas.
        # Conservamos el verde/azul turquesa de la ilustración anterior.
        cx = w // 2
        cy = max(49, (h - 48) // 2)
        color_coche = QColor('#087F80' if self.seleccion else '#7BAAB9')
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color_coche)
        p.drawRoundedRect(cx - 76, cy - 2, 152, 37, 12, 12)
        p.drawRoundedRect(cx - 43, cy - 26, 86, 39, 13, 13)
        # Cristales: delantero y trasero.
        p.setBrush(QColor('#CDE9ED'))
        p.drawRoundedRect(cx - 35, cy - 20, 33, 22, 5, 5)
        p.drawRoundedRect(cx + 5, cy - 20, 30, 22, 5, 5)
        # Puertas y manillas.
        p.setPen(QPen(QColor('#CDE9ED'), 2))
        p.drawLine(cx + 1, cy + 3, cx + 1, cy + 30)
        p.drawLine(cx - 21, cy + 10, cx - 12, cy + 10)
        p.drawLine(cx + 15, cy + 10, cx + 24, cy + 10)
        p.setPen(Qt.PenStyle.NoPen)
        # Ruedas y centros.
        p.setBrush(QColor('#0B2A43'))
        p.drawEllipse(cx - 54, cy + 23, 27, 27)
        p.drawEllipse(cx + 29, cy + 23, 27, 27)
        p.setBrush(QColor('#CDE9ED'))
        p.drawEllipse(cx - 47, cy + 30, 13, 13)
        p.drawEllipse(cx + 36, cy + 30, 13, 13)
        p.setBrush(QColor('#F9E9C5'))
        p.drawRoundedRect(cx + 69, cy + 10, 8, 12, 3, 3)
        p.setBrush(QColor('#D98272'))
        p.drawRoundedRect(cx - 77, cy + 10, 7, 12, 3, 3)
        p.end()


class PaginaReservaAparcamiento(QWidget):
    """Vista de aparcamiento. La reserva se confirma desde el controlador externo."""

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaReservaAparcamiento')
        self._animaciones = {}
        self._datos_plazas = []
        self._disposicion = None
        self._columnas_plazas = None
        self.botones_plazas = {}

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollAparcamiento')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorAparcamiento')
        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 26, 25, 30)
        layout.setSpacing(18)

        layout.addWidget(self._label('ÁGORA HÁBITAT / RESERVAS', 'etiquetaSuperior'))
        self.titulo = self._label('Reservar aparcamiento', 'tituloPagina')
        layout.addWidget(self.titulo)
        layout.addWidget(self._label(
            'Selecciona una fecha, elige una plaza disponible e indica la matrícula del vehículo.',
            'descripcionPagina'))

        self.fila_paneles = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_paneles.setSpacing(19)
        self.panel = self._tarjeta('panelFormulario')
        formulario = QVBoxLayout(self.panel)
        formulario.setContentsMargins(26, 24, 26, 24)
        formulario.setSpacing(13)
        formulario.addWidget(self._label('Datos de la reserva', 'tituloPanel'))
        formulario.addWidget(self._label('Completa los datos para solicitar tu plaza.', 'descripcionPagina'))

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat('dd/MM/yyyy')
        self.fecha.setMinimumDate(QDate.currentDate())
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMinimumHeight(49)
        formulario.addWidget(self._label('01 · Fecha de reserva', 'labelCampo'))
        # Accesos rápidos: evita tener que escribir la fecha manualmente.
        self.fila_fecha = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_fecha.setSpacing(9)
        self.fila_fecha.addWidget(self.fecha, 1)
        self.boton_hoy = QPushButton('Hoy')
        self.boton_manana = QPushButton('Mañana')
        self.boton_semana = QPushButton('+7 días')
        for boton in (self.boton_hoy, self.boton_manana, self.boton_semana):
            boton.setObjectName('botonFecha')
            boton.setMinimumHeight(49)
            self.fila_fecha.addWidget(boton)
        self.boton_hoy.clicked.connect(
            lambda: self.fecha.setDate(QDate.currentDate()))
        self.boton_manana.clicked.connect(
            lambda: self.fecha.setDate(QDate.currentDate().addDays(1)))
        self.boton_semana.clicked.connect(
            lambda: self.fecha.setDate(self.fecha.date().addDays(7)))
        formulario.addLayout(self.fila_fecha)
        formulario.addWidget(self._label(
            'También puedes elegir cualquier día desde el calendario del campo de fecha.',
            'descripcionPagina'))

        # Se conserva el QComboBox como fuente de datos para VentanaPrincipal,
        # pero el usuario elige visualmente desde los botones de plaza.
        self.plaza = QComboBox()
        self.plaza.hide()
        self.texto_plazas = self._label('Selecciona una plaza libre en el mapa.', 'descripcionPagina')
        formulario.addWidget(self.texto_plazas)
        self.zona_plazas = QFrame()
        self.zona_plazas.setObjectName('zonaPlazas')
        contenido_plazas = QVBoxLayout(self.zona_plazas)
        contenido_plazas.setContentsMargins(12, 14, 12, 14)
        self.grid_plazas = QGridLayout()
        self.grid_plazas.setSpacing(10)
        contenido_plazas.addLayout(self.grid_plazas)
        formulario.addWidget(self.zona_plazas)

        self.matricula = QLineEdit()
        self.matricula.setPlaceholderText('Ejemplo: 1234ABC')
        self.matricula.setMaxLength(10)
        self.matricula.setMinimumHeight(49)
        formulario.addWidget(self._label('03 · Matrícula del vehículo', 'labelCampo'))
        formulario.addWidget(self.matricula)
        formulario.addWidget(self._label(
            'Solo aparecerán las plazas disponibles para la fecha seleccionada.', 'informacion'))
        formulario.addStretch()
        botones = QHBoxLayout()
        botones.setSpacing(11)
        self.boton_volver = QPushButton('Volver')
        self.boton_volver.setObjectName('botonSecundario')
        self.boton_reservar = QPushButton('Confirmar reserva')
        self.boton_reservar.setObjectName('botonPrincipal')
        for b in (self.boton_volver, self.boton_reservar):
            b.setMinimumHeight(49)
        botones.addWidget(self.boton_volver, 1)
        botones.addWidget(self.boton_reservar, 2)
        formulario.addLayout(botones)

        self.panel_resumen = self._tarjeta('panelResumen')
        resumen = QVBoxLayout(self.panel_resumen)
        resumen.setContentsMargins(25, 24, 25, 24)
        resumen.setSpacing(13)
        resumen.addWidget(self._label('Tu plaza, de un vistazo', 'tituloPanel'))
        self.estado = self._label('Esperando disponibilidad...', 'estadoResumen')
        resumen.addWidget(self.estado)
        self.dibujo = AnimacionAparcamiento()
        resumen.addWidget(self.dibujo)
        self.resumen_fecha = self._dato(resumen, 'FECHA', self.fecha.date().toString('dd/MM/yyyy'))
        self.resumen_plaza = self._dato(resumen, 'PLAZA', 'Sin seleccionar')
        self.resumen_matricula = self._dato(resumen, 'MATRÍCULA', 'Sin escribir')
        self.resumen_disponibles = self._dato(resumen, 'PLAZAS DISPONIBLES', 'Pendiente de consulta')
        resumen.addStretch()
        resumen.addWidget(self._label(
            'La plaza no está reservada hasta que la confirmación se complete correctamente.',
            'informacion'))

        self.fila_paneles.addWidget(self.panel, 3)
        self.fila_paneles.addWidget(self.panel_resumen, 2)
        layout.addLayout(self.fila_paneles)
        # Franja inferior con instrucciones, aprovecha el espacio disponible.
        self.panel_pasos = self._tarjeta('panelPasos')
        pasos = QVBoxLayout(self.panel_pasos)
        pasos.setContentsMargins(22, 19, 22, 19)
        pasos.addWidget(self._label('Cómo reservar tu aparcamiento', 'tituloPanel'))
        self.fila_pasos = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_pasos.setSpacing(12)
        for titulo, detalle in (
            ('01 · Elige el día', 'Consulta qué plazas están libres.'),
            ('02 · Escoge plaza', 'Pulsa sobre una plaza del mapa.'),
            ('03 · Añade matrícula', 'Revisa los datos antes de confirmar.')
        ):
            tarjeta = QFrame()
            tarjeta.setObjectName('bloqueResumen')
            columna = QVBoxLayout(tarjeta)
            columna.addWidget(self._label(titulo, 'etiquetaResumen'))
            columna.addWidget(self._label(detalle, 'descripcionPagina'))
            self.fila_pasos.addWidget(tarjeta, 1)
        pasos.addLayout(self.fila_pasos)
        layout.addWidget(self.panel_pasos)

        # Progreso visual de los tres datos del formulario (no de la reserva).
        self.panel_progreso = self._tarjeta('panelProgreso')
        bloque_progreso = QVBoxLayout(self.panel_progreso)
        bloque_progreso.setContentsMargins(22, 18, 22, 18)
        bloque_progreso.setSpacing(10)
        bloque_progreso.addWidget(self._label('Progreso de tu solicitud', 'tituloPanel'))
        self.texto_progreso = self._label('', 'estadoProgreso')
        bloque_progreso.addWidget(self.texto_progreso)
        self.barra_progreso = QProgressBar()
        self.barra_progreso.setObjectName('barraProgreso')
        self.barra_progreso.setRange(0, 100)
        self.barra_progreso.setMinimumHeight(22)
        self.barra_progreso.setValue(0)
        self.barra_progreso.setFormat('%p%')
        bloque_progreso.addWidget(self.barra_progreso)
        self.detalle_progreso = self._label('', 'descripcionPagina')
        bloque_progreso.addWidget(self.detalle_progreso)
        layout.addWidget(self.panel_progreso)
        layout.addStretch()
        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        self.setStyleSheet(ESTILOS)

        self.fecha.dateChanged.connect(self._cambiar_fecha)
        self.plaza.currentIndexChanged.connect(self._actualizar_resumen)
        self.matricula.textChanged.connect(self._actualizar_resumen)
        self._actualizar_progreso(animar=False)
        QTimer.singleShot(0, self.actualizar_tamano_panel)

    def _label(self, texto, objeto):
        label = QLabel(texto)
        label.setObjectName(objeto)
        label.setWordWrap(True)
        return label

    def _tarjeta(self, objeto):
        frame = QFrame()
        frame.setObjectName(objeto)
        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(20)
        sombra.setOffset(0, 5)
        sombra.setColor(QColor(11, 42, 67, 18))
        frame.setGraphicsEffect(sombra)
        return frame

    def _dato(self, layout, nombre, contenido):
        bloque = QFrame()
        bloque.setObjectName('bloqueResumen')
        interno = QVBoxLayout(bloque)
        interno.setContentsMargins(14, 10, 14, 10)
        interno.setSpacing(4)
        interno.addWidget(self._label(nombre, 'etiquetaResumen'))
        valor = self._label(contenido, 'valorResumen')
        interno.addWidget(valor)
        layout.addWidget(bloque)
        return valor

    def _cambiar_fecha(self, fecha):
        self.resumen_fecha.setText(fecha.toString('dd/MM/yyyy'))
        # Evita enseñar plazas de otro día mientras el controlador consulta.
        self.plaza.clear()
        self._vaciar_mapa()
        self._datos_plazas = []
        self.resumen_disponibles.setText('Esperando consulta')
        self.texto_plazas.setText('Consultando plazas para el día seleccionado...')
        self.estado.setText('↻ Consultando plazas para la nueva fecha...')
        self._actualizar_resumen()
        self._actualizar_progreso()

    def _vaciar_mapa(self):
        while self.grid_plazas.count():
            item = self.grid_plazas.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.botones_plazas.clear()
        self._columnas_plazas = None

    def actualizar_plazas(self, plazas):
        """Mantiene el combo interno sincronizado con las plazas ofrecidas."""
        self._datos_plazas = list(plazas or [])
        self.plaza.blockSignals(True)
        self.plaza.clear()
        for plaza in self._datos_plazas:
            self.plaza.addItem(f"Plaza {plaza['id']}", plaza['id'])
        self.plaza.setCurrentIndex(-1)  # Se elige haciendo clic en el mapa.
        self.plaza.blockSignals(False)
        self._vaciar_mapa()
        for i, plaza in enumerate(self._datos_plazas):
            codigo = plaza['id']
            boton = QPushButton(f'🚗\n{codigo}')
            boton.setObjectName('botonPlaza')
            boton.setProperty('seleccionada', 'false')
            boton.setMinimumHeight(76)
            boton.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            boton.clicked.connect(lambda checked=False, indice=i: self._seleccionar_plaza(indice))
            self.botones_plazas[i] = boton
        self._redistribuir_plazas()
        total = len(self._datos_plazas)
        self.resumen_disponibles.setText(f'{total} plazas libres para esta fecha')
        self.estado.setText('✓ Disponibilidad actualizada' if total else 'No hay plazas disponibles')
        self.texto_plazas.setText('Elige una plaza libre:' if total else 'No hay plazas disponibles para este día.')
        self._actualizar_resumen()
        self._animar_color(self.estado)

    def _seleccionar_plaza(self, indice):
        self.plaza.setCurrentIndex(indice)
        for i, boton in self.botones_plazas.items():
            boton.setProperty('seleccionada', 'true' if i == indice else 'false')
            boton.style().unpolish(boton)
            boton.style().polish(boton)
            boton.update()
        self.estado.setText('✓ Plaza elegida · Pendiente de confirmar')
        self._animar_color(self.estado)

    def _redistribuir_plazas(self):
        if not hasattr(self, 'grid_plazas'):
            return
        ancho = self.scroll.viewport().width()
        ancho_estimado = ancho - 75 if ancho < 850 else (ancho * 0.57 - 75)
        columnas = 1 if ancho_estimado < 210 else (2 if ancho_estimado < 390 else 3)
        if self._columnas_plazas == columnas:
            return
        self._columnas_plazas = columnas
        while self.grid_plazas.count():
            self.grid_plazas.takeAt(0)
        for i, boton in self.botones_plazas.items():
            self.grid_plazas.addWidget(boton, i // columnas, i % columnas)
        for i in range(3):
            self.grid_plazas.setColumnStretch(i, 1 if i < columnas else 0)

    def _actualizar_resumen(self, *args):
        dato = self.plaza.currentData()
        self.resumen_plaza.setText(f'Plaza {dato}' if dato is not None else 'Sin seleccionar')
        matricula = self.matricula.text().strip().upper()
        self.resumen_matricula.setText(matricula if matricula else 'Sin escribir')
        self.dibujo.set_seleccion(dato is not None)
        if matricula:
            self._animar_color(self.resumen_matricula.parentWidget())
        self._actualizar_progreso()

    def _actualizar_progreso(self, animar=True):
        # Una fecha preseleccionada cuenta como dato rellenado.
        tiene_fecha = self.fecha.date().isValid()
        tiene_plaza = self.plaza.currentData() is not None
        tiene_matricula = bool(self.matricula.text().strip())
        completos = sum((tiene_fecha, tiene_plaza, tiene_matricula))
        porcentaje = round(completos * 100 / 3)

        self.texto_progreso.setText(f'{completos} de 3 datos rellenados')
        pendientes = []
        if not tiene_fecha:
            pendientes.append('fecha')
        if not tiene_plaza:
            pendientes.append('plaza')
        if not tiene_matricula:
            pendientes.append('matrícula')
        if not pendientes:
            self.detalle_progreso.setText(
                '✓ Formulario rellenado. Revisa los datos antes de confirmar.')
        else:
            self.detalle_progreso.setText('Pendiente: ' + ', '.join(pendientes) + '.')

        anterior = self._animaciones.get('progreso')
        if anterior is not None:
            anterior.stop()
        if animar and self.barra_progreso.value() != porcentaje:
            animacion = QPropertyAnimation(self.barra_progreso, b'value', self)
            animacion.setStartValue(self.barra_progreso.value())
            animacion.setEndValue(porcentaje)
            animacion.setDuration(650)
            animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._animaciones['progreso'] = animacion
            animacion.start()
        else:
            self.barra_progreso.setValue(porcentaje)

    def _animar_color(self, widget):
        anterior = self._animaciones.get(widget)
        if anterior:
            anterior.stop()
        animacion = QVariantAnimation(self)
        animacion.setStartValue(QColor('#C8F0E7'))
        animacion.setEndValue(QColor('#F0F7F9'))
        animacion.setDuration(600)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        if widget is self.estado:
            animacion.valueChanged.connect(lambda c: widget.setStyleSheet(
                f'background:{c.name()};color:#237A57;border-radius:9px;padding:11px;font-weight:bold;'))
        else:
            animacion.valueChanged.connect(lambda c: widget.setStyleSheet(
                f'background:{c.name()};border:1px solid #DBEAF0;border-radius:12px;'))
        self._animaciones[widget] = animacion
        animacion.start()

    def actualizar_tamano_panel(self):
        if not hasattr(self, 'fila_paneles'):
            return
        ancho = self.scroll.viewport().width()
        vertical = ancho < 850
        nueva = 'vertical' if vertical else 'horizontal'
        if nueva != self._disposicion:
            self.fila_paneles.setDirection(
                QBoxLayout.Direction.TopToBottom if vertical else QBoxLayout.Direction.LeftToRight)
            self._disposicion = nueva
        self.fila_pasos.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 690 else QBoxLayout.Direction.LeftToRight)
        self.fila_fecha.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 1120 else QBoxLayout.Direction.LeftToRight)
        self._redistribuir_plazas()
        margenes = 15 if ancho < 550 else 25
        self.contenedor.layout().setContentsMargins(margenes, 24, margenes, 28)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.actualizar_tamano_panel()


ESTILOS = '''
QWidget#paginaReservaAparcamiento, QWidget#contenedorAparcamiento {background:#FBF8F1;}
QScrollArea#scrollAparcamiento {background:#FBF8F1;border:none;}
QFrame#panelFormulario, QFrame#panelResumen, QFrame#panelPasos, QFrame#panelProgreso {background:white;border:1px solid #DDE8E9;border-radius:18px;}
QLabel#estadoProgreso {color:#087F80;font-size:14px;font-weight:bold;background:transparent;}
QProgressBar#barraProgreso {background:#E4F0F2;color:#0B2A43;border:none;border-radius:9px;text-align:center;font-weight:bold;}
QProgressBar#barraProgreso::chunk {background:#2FB8B0;border-radius:9px;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#tituloPanel {color:#0B2A43;font-size:20px;font-weight:bold;background:transparent;}
QLabel#descripcionPagina {color:#607D8B;font-size:14px;background:transparent;}
QLabel#labelCampo {color:#0B2A43;font-size:14px;font-weight:bold;background:transparent;}
QDateEdit, QComboBox, QLineEdit {background:white;color:#0B2A43;border:1px solid #C8DDE5;border-radius:10px;padding:10px;font-size:15px;}
QDateEdit:focus, QComboBox:focus, QLineEdit:focus {border:2px solid #087F80;}
QComboBox::drop-down, QDateEdit::drop-down {background:#E7F3F8;border:none;width:29px;}
QComboBox QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;}
QCalendarWidget QWidget {background:white;color:#0B2A43;}
QCalendarWidget QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;selection-color:white;}
QFrame#zonaPlazas {background:#F1E2C5;border:0;border-radius:12px;}
QPushButton#botonFecha {background:#E7F3F8;color:#08769B;border:1px solid #B8D9E8;border-radius:10px;padding:9px 12px;font-weight:bold;}
QPushButton#botonFecha:hover {background:#D3EAF3;}
QPushButton#botonPlaza {background:#DFF3E7;color:#1E8E5A;border:2px solid #1E8E5A;border-radius:10px;font-size:16px;font-weight:bold;}
QPushButton#botonPlaza:hover {background:#C6EED9;}
QPushButton#botonPlaza[seleccionada="true"] {background:#087F80;color:white;border-color:#066A6B;}
QFrame#bloqueResumen {background:#F0F7F9;border:1px solid #DBEAF0;border-radius:12px;}
QLabel#etiquetaResumen {color:#607D8B;font-size:12px;background:transparent;}
QLabel#valorResumen {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
QLabel#estadoResumen {background:#E3F5ED;color:#237A57;border-radius:9px;padding:11px;font-weight:bold;}
QLabel#informacion {background:#E7F3F8;color:#31566A;border-radius:10px;padding:12px;font-size:13px;}
QPushButton#botonPrincipal {background:#087F80;color:white;border:0;border-radius:10px;padding:12px;font-weight:bold;}
QPushButton#botonPrincipal:hover {background:#066A6B;}
QPushButton#botonSecundario {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px;font-weight:bold;}
QPushButton#botonSecundario:hover {background:#E7F3F8;}
'''
