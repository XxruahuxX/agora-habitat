from PyQt6.QtCore import (
    Qt, QDate, QTime, QTimer, QRectF, QVariantAnimation,
    QPropertyAnimation, QEasingCurve, QEvent
)
from PyQt6.QtGui import QColor, QPainter, QPen, QFont
import math
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout,
    QFrame, QDateEdit, QTimeEdit, QSpinBox, QScrollArea, QSizePolicy,
    QGraphicsDropShadowEffect, QProgressBar
)


class IndicadorPersonas(QWidget):
    """Anillo decorativo que gana relleno al aumentar las personas y sigue girando."""

    def __init__(self):
        super().__init__()
        self.cantidad = 1
        self.angulo = 0.0
        self.relleno = self._calcular_relleno(1)
        self.animacion_relleno = QVariantAnimation(self)
        self.animacion_relleno.setDuration(650)
        self.animacion_relleno.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animacion_relleno.valueChanged.connect(self._actualizar_relleno)
        self.setMinimumWidth(150)
        self.setMinimumHeight(215)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.temporizador = QTimer(self)
        self.temporizador.timeout.connect(self._avanzar)
        self.temporizador.start(65)

    def _calcular_relleno(self, cantidad):
        # Escala visual suavizada (no representa el aforo real de la playa).
        return math.sqrt(min(300, max(1, cantidad)) / 300)

    def _actualizar_relleno(self, valor):
        self.relleno = float(valor)
        self.update()

    def _avanzar(self):
        if self.isVisible():
            self.angulo = (self.angulo + 1.2) % 360
            self.update()

    def set_cantidad(self, cantidad):
        cantidad = min(300, max(1, int(cantidad)))
        if cantidad == self.cantidad:
            return
        self.cantidad = cantidad
        self.animacion_relleno.stop()
        self.animacion_relleno.setStartValue(self.relleno)
        self.animacion_relleno.setEndValue(self._calcular_relleno(cantidad))
        self.animacion_relleno.start()
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        ancho, alto = self.width(), self.height()
        lado = min(ancho - 16, alto - 32, 225)
        if lado < 60:
            return
        cx, cy, radio = ancho / 2, alto / 2 - 5, lado / 2 - 9
        rect = QRectF(cx - radio, cy - radio, 2 * radio, 2 * radio)

        # Anillo de fondo.
        p.setPen(QPen(QColor('#DCEFF0'), 13))
        p.drawEllipse(rect)

        # Un único arco turquesa: su longitud depende de las personas y
        # su inicio avanza continuamente para que EL MISMO arco gire.
        p.setPen(QPen(QColor('#2FB8B0'), 13,
                      Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawArc(rect, round((90 - self.angulo) * 16),
                  -round(360 * 16 * self.relleno))

        p.setPen(QColor('#087F80'))
        fuente = QFont()
        fuente.setPointSize(max(17, min(30, int(lado / 5))))
        fuente.setBold(True)
        p.setFont(fuente)
        p.drawText(int(cx-radio), int(cy-23), int(2*radio), 44,
                   Qt.AlignmentFlag.AlignCenter, str(self.cantidad))
        fuente.setPointSize(10)
        fuente.setBold(False)
        p.setFont(fuente)
        p.setPen(QColor('#607D8B'))
        p.drawText(int(cx-radio), int(cy+21), int(2*radio), 30,
                   Qt.AlignmentFlag.AlignCenter, 'personas')


class PaginaReservaAcceso(QWidget):
    """Formulario responsive. VentanaPrincipal sigue gestionando la confirmación."""

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaReservaAcceso')
        self._disposicion = 'horizontal'
        self._animaciones = {}
        self._resumen_iniciado = False
        self._campos_revisados = set()
        self._sombras_consejos = {}
        self._ultimo_numero = 1
        self._numero_destino = 1
        self._usar_reduccion_movimiento = False  # Cambiar a True para desactivar animaciones.

        self.setStyleSheet('''
            QWidget#paginaReservaAcceso, QWidget#contenedorAcceso,
            QWidget#contenidoCentrado {background:#FBF8F1;}
            QScrollArea#scrollAcceso {background:#FBF8F1;border:none;}
            QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:800;background:transparent;}
            QLabel#descripcionPagina {color:#607D8B;font-size:15px;background:transparent;}
            QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
            QFrame#panelFormulario, QFrame#panelResumen {
                background:white;border:1px solid #DDE8E9;border-radius:18px;}
            QLabel#tituloPanel {color:#0B2A43;font-size:21px;font-weight:bold;background:transparent;}
            QLabel#descripcionPanel {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#labelCampo {color:#0B2A43;font-size:14px;font-weight:bold;background:transparent;}
            QDateEdit, QTimeEdit, QSpinBox {
                background:white;color:#0B2A43;border:1px solid #C8DDE5;
                border-radius:10px;padding:10px 12px;font-size:16px;
                selection-background-color:#08769B;}
            QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus {border:2px solid #087F80;}
            QDateEdit::drop-down, QTimeEdit::up-button, QTimeEdit::down-button,
            QSpinBox::up-button, QSpinBox::down-button {
                background:#E7F3F8;border:none;width:26px;}
            QCalendarWidget QWidget {background:white;color:#0B2A43;}
            QCalendarWidget QAbstractItemView {
                background:white;color:#0B2A43;
                selection-background-color:#08769B;selection-color:white;}
            QFrame#bloqueResumen {
                background:#F0F7F9;border:1px solid #DBEAF0;border-radius:12px;}
            QLabel#etiquetaResumen {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#valorResumen {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
            QLabel#estadoActualizacion {
                background:#E3F5ED;color:#237A57;border-radius:9px;
                padding:11px 14px;font-size:13px;font-weight:bold;}
            QFrame#tarjetaConsejo {
                background:white;border:1px solid #DDE8E9;border-radius:14px;}
            QLabel#tituloConsejo {color:#0B2A43;font-size:16px;font-weight:bold;background:transparent;}
            QLabel#textoConsejo {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#informacion {
                background:#E7F3F8;color:#31566A;border-radius:10px;
                padding:14px;font-size:13px;}
            QFrame#panelProceso {
                background:#FFFFFF;border:1px solid #DDE8E9;border-radius:16px;}
            QLabel#etapaActiva {
                background:#E3F5ED;color:#176B62;border-radius:9px;
                padding:10px;font-size:13px;font-weight:bold;}
            QLabel#etapaPendiente {
                background:#F0F7F9;color:#607D8B;border-radius:9px;
                padding:10px;font-size:13px;}
            QLabel#estadoRevision {
                color:#087F80;font-size:13px;font-weight:bold;background:transparent;}
            QProgressBar#progresoRevision {
                background:#E5F0F3;border:none;border-radius:7px;min-height:13px;
                max-height:13px;text-align:center;}
            QProgressBar#progresoRevision::chunk {
                background:#2FB8B0;border-radius:7px;}
            QPushButton#botonPrincipal {
                background:#087F80;color:white;border:none;border-radius:11px;
                padding:13px 20px;font-size:15px;font-weight:bold;}
            QPushButton#botonPrincipal:hover {background:#066A6B;}
            QPushButton#botonSecundario {
                background:white;color:#08769B;border:1px solid #08769B;
                border-radius:11px;padding:13px 20px;font-size:14px;font-weight:bold;}
            QPushButton#botonSecundario:hover {background:#E7F3F8;}
        ''')

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollAcceso')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorAcceso')
        exterior = QVBoxLayout(self.contenedor)
        exterior.setContentsMargins(14, 0, 14, 0)
        exterior.setSpacing(0)

        # Ancho limitado y contenido centrado para monitores grandes.
        self.contenido_centrado = QWidget()
        self.contenido_centrado.setObjectName('contenidoCentrado')
        self.contenido_centrado.setMaximumWidth(1450)
        self.contenido_centrado.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
        )
        exterior.addWidget(self.contenido_centrado, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        exterior.addStretch()
        layout = QVBoxLayout(self.contenido_centrado)
        layout.setContentsMargins(14, 28, 14, 36)
        layout.setSpacing(21)

        encabezado = QVBoxLayout()
        encabezado.setSpacing(8)
        encabezado.addWidget(self._label('ÁGORA HÁBITAT / RESERVAS', 'etiquetaSuperior'))
        self.titulo = self._label('Reserva tu día de playa', 'tituloPagina')
        encabezado.addWidget(self.titulo)
        encabezado.addWidget(self._label(
            'Elige la fecha, las personas y la hora prevista. Revisa los datos antes de confirmar.',
            'descripcionPagina'
        ))
        layout.addLayout(encabezado)

        # Proceso visual, sin atribuir ninguna confirmación al controlador.
        self.panel_proceso = QFrame()
        self.panel_proceso.setObjectName('panelProceso')
        proceso = QVBoxLayout(self.panel_proceso)
        proceso.setContentsMargins(20, 18, 20, 18)
        proceso.setSpacing(13)
        proceso.addWidget(self._label('Prepara tu solicitud', 'tituloPanel'))
        self.fila_etapas = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_etapas.setSpacing(10)
        self.etapa_datos = self._label('01  Revisar datos', 'etapaActiva')
        self.etapa_disponibilidad = self._label('02  Comprobar disponibilidad', 'etapaPendiente')
        self.etapa_confirmacion = self._label('03  Confirmación', 'etapaPendiente')
        for etapa in (self.etapa_datos, self.etapa_disponibilidad, self.etapa_confirmacion):
            self.fila_etapas.addWidget(etapa, 1)
        proceso.addLayout(self.fila_etapas)
        self.progreso_revision = QProgressBar()
        self.progreso_revision.setObjectName('progresoRevision')
        self.progreso_revision.setRange(0, 100)
        self.progreso_revision.setValue(0)
        self.progreso_revision.setTextVisible(False)
        proceso.addWidget(self.progreso_revision)
        self.estado_revision = self._label('Revisa los tres campos para preparar tu solicitud (0 de 3).', 'estadoRevision')
        proceso.addWidget(self.estado_revision)
        layout.addWidget(self.panel_proceso)

        self.fila_paneles = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_paneles.setSpacing(20)
        self.panel = QFrame()
        self.panel.setObjectName('panelFormulario')
        self._sombra(self.panel)
        formulario = QVBoxLayout(self.panel)
        formulario.setContentsMargins(28, 27, 28, 27)
        formulario.setSpacing(14)
        formulario.addWidget(self._label('Datos de la reserva', 'tituloPanel'))
        formulario.addWidget(self._label(
            'Completa estos tres campos para solicitar tu acceso.', 'descripcionPanel'
        ))
        formulario.addSpacing(7)

        # Dos columnas: campos cortos a la izquierda y medallón animado a la derecha.
        self.fila_formulario_visual = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_formulario_visual.setSpacing(22)
        self.columna_campos = QVBoxLayout()
        self.columna_campos.setSpacing(11)

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat('dd/MM/yyyy')
        self.fecha.setMinimumDate(QDate.currentDate())
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMinimumHeight(54)
        self.columna_campos.addWidget(self._label('01 · Fecha de acceso', 'labelCampo'))
        self.columna_campos.addWidget(self.fecha)
        self.columna_campos.addSpacing(8)

        self.personas = QSpinBox()
        self.personas.setRange(1, 300)
        self.personas.setMinimumHeight(54)
        self.columna_campos.addWidget(self._label('02 · Número de personas', 'labelCampo'))
        self.columna_campos.addWidget(self.personas)
        self.columna_campos.addSpacing(8)

        self.hora = QTimeEdit()
        self.hora.setDisplayFormat('HH:mm')
        self.hora.setTime(QTime(10, 0))
        self.hora.setMinimumHeight(54)
        self.columna_campos.addWidget(self._label('03 · Hora prevista de llegada', 'labelCampo'))
        self.columna_campos.addWidget(self.hora)
        self.fila_formulario_visual.addLayout(self.columna_campos, 3)

        self.indicador_personas = IndicadorPersonas()
        self.indicador_personas.setObjectName('indicadorPersonas')
        self.indicador_personas.set_cantidad(self.personas.value())
        self.fila_formulario_visual.addWidget(self.indicador_personas, 2)
        formulario.addLayout(self.fila_formulario_visual)
        formulario.addSpacing(8)

        formulario.addWidget(self._label(
            'ℹ La confirmación dependerá del aforo disponible para la fecha seleccionada.',
            'informacion'
        ))
        formulario.addStretch()
        botones = QHBoxLayout()
        botones.setSpacing(12)
        self.boton_volver = QPushButton('Volver')
        self.boton_volver.setObjectName('botonSecundario')
        self.boton_volver.setMinimumHeight(50)
        self.boton_reservar = QPushButton('Confirmar reserva')
        self.boton_reservar.setObjectName('botonPrincipal')
        self.boton_reservar.setMinimumHeight(50)
        botones.addWidget(self.boton_volver, 1)
        botones.addWidget(self.boton_reservar, 2)
        formulario.addLayout(botones)

        self.panel_resumen = QFrame()
        self.panel_resumen.setObjectName('panelResumen')
        self._sombra(self.panel_resumen)
        resumen = QVBoxLayout(self.panel_resumen)
        resumen.setContentsMargins(28, 27, 28, 27)
        resumen.setSpacing(14)
        resumen.addWidget(self._label('Tu reserva, de un vistazo', 'tituloPanel'))
        resumen.addWidget(self._label(
            'Los datos cambian a medida que completas el formulario.', 'descripcionPanel'
        ))
        self.estado_actualizacion = self._label('✓ Datos de la reserva actualizados', 'estadoActualizacion')
        resumen.addWidget(self.estado_actualizacion)
        self.resumen_fecha = self._bloque_resumen(resumen, '📅 FECHA DE ACCESO')
        self.resumen_personas = self._bloque_resumen(resumen, '👥 PERSONAS')
        self.resumen_hora = self._bloque_resumen(resumen, '◷ HORA DE LLEGADA')
        resumen.addStretch()
        resumen.addWidget(self._label(
            'Solicitud pendiente de confirmación. No se reserva ninguna plaza hasta pulsar «Confirmar reserva».',
            'informacion'
        ))
        self.fila_paneles.addWidget(self.panel, 3)
        self.fila_paneles.addWidget(self.panel_resumen, 2)
        layout.addLayout(self.fila_paneles)

        layout.addWidget(self._label('Antes de disfrutar de tu día de playa', 'tituloPanel'))
        self.fila_consejos = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_consejos.setSpacing(14)
        consejos = [
            ('01 · PLANIFICA TU VISITA', '📅',
             'Selecciona la fecha, indica cuántas personas asistirán y elige la hora prevista.'),
            ('02 · CONSULTA LAS CONDICIONES', '🚩',
             'Comprueba la bandera y las condiciones de la playa antes de acudir.'),
            ('03 · GESTIONA TU RESERVA', '📋',
             'Consulta el estado de tu solicitud y cancélala desde «Mis reservas» si lo necesitas.')
        ]
        for encabezado, icono, texto in consejos:
            tarjeta = QFrame()
            tarjeta.setObjectName('tarjetaConsejo')
            tarjeta.setMinimumHeight(150)
            tarjeta.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            interior = QVBoxLayout(tarjeta)
            interior.setContentsMargins(20, 18, 20, 18)
            interior.setSpacing(9)
            simbolo = self._label(icono, 'iconoConsejo')
            simbolo.setStyleSheet('font-size:29px;background:transparent;')
            interior.addWidget(simbolo)
            interior.addWidget(self._label(encabezado, 'tituloConsejo'))
            interior.addWidget(self._label(texto, 'textoConsejo'))
            interior.addStretch()
            self._sombra(tarjeta, blur=10, alpha=12)
            tarjeta.installEventFilter(self)
            self.fila_consejos.addWidget(tarjeta, 1)
        layout.addLayout(self.fila_consejos)

        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        # DETECTAR CAMBIOS REALES DEL AREA VISIBLE

        self.scroll.viewport().installEventFilter(self)

        self._reajuste_pendiente = False

        self._temporizador_estado = QTimer(self)
        self._temporizador_estado.setSingleShot(True)
        self._temporizador_estado.timeout.connect(self._finalizar_actualizacion)
        self._ultimo_numero = self.personas.value()
        self._numero_destino = self._ultimo_numero
        self.fecha.dateChanged.connect(lambda _: self._campo_modificado(self.fecha, self.resumen_fecha, 'fecha'))
        self.personas.valueChanged.connect(lambda _: self._campo_modificado(self.personas, self.resumen_personas, 'personas'))
        self.hora.timeChanged.connect(lambda _: self._campo_modificado(self.hora, self.resumen_hora, 'hora'))
        self.actualizar_resumen()
        self._resumen_iniciado = True
        QTimer.singleShot(0, self.actualizar_tamano_panel)

    def _label(self, texto, nombre):
        label = QLabel(texto)
        label.setObjectName(nombre)
        label.setWordWrap(True)
        return label

    def _sombra(self, widget, blur=22, alpha=18):
        sombra = QGraphicsDropShadowEffect(widget)
        sombra.setBlurRadius(blur)
        sombra.setOffset(0, 5)
        sombra.setColor(QColor(11, 42, 67, alpha))
        widget.setGraphicsEffect(sombra)
        if widget.objectName() == 'tarjetaConsejo':
            self._sombras_consejos[widget] = sombra

    def _bloque_resumen(self, layout, nombre):
        bloque = QFrame()
        bloque.setObjectName('bloqueResumen')
        contenido = QVBoxLayout(bloque)
        contenido.setContentsMargins(18, 15, 18, 15)
        contenido.setSpacing(6)
        contenido.addWidget(self._label(nombre, 'etiquetaResumen'))
        valor = self._label('-', 'valorResumen')
        contenido.addWidget(valor)
        layout.addWidget(bloque)
        return valor

    def actualizar_resumen(self, *args):
        self.resumen_fecha.setText(self.fecha.date().toString('dd/MM/yyyy'))
        cantidad = self.personas.value()
        self.resumen_personas.setText(
            f'{cantidad} persona' if cantidad == 1 else f'{cantidad} personas'
        )
        self.resumen_hora.setText(self.hora.time().toString('HH:mm'))

    def _campo_modificado(self, campo, resumen, nombre=None):
        if nombre is None:
            nombre = ('fecha' if campo is self.fecha else
                      'personas' if campo is self.personas else 'hora')
        numero_anterior = self._numero_destino
        if nombre == 'personas':
            self.indicador_personas.set_cantidad(self.personas.value())
            animacion_previa = self._animaciones.get('contador')
            if animacion_previa is not None:
                numero_anterior = round(animacion_previa.currentValue() or numero_anterior)
                animacion_previa.stop()
            self._numero_destino = self.personas.value()
        self.actualizar_resumen()
        if not self._resumen_iniciado:
            return
        self._campos_revisados.add(nombre)
        self._actualizar_progreso()
        self.estado_actualizacion.setText('↻ Actualizando resumen...')
        self.estado_actualizacion.setStyleSheet(
            'background:#E7F3F8;color:#08769B;border-radius:9px;'
            'padding:11px 14px;font-size:13px;font-weight:bold;'
        )
        self._temporizador_estado.start(650)
        self._animar_color(campo, '#C8DDE5', '#087F80', self._estilo_campo, 650)
        self._animar_color(resumen.parentWidget(), '#F0F7F9', '#C8F0E7', self._estilo_bloque, 650)
        if nombre == 'personas':
            self._animar_contador(numero_anterior, self._numero_destino)

    def _actualizar_progreso(self):
        vistos = len(self._campos_revisados)
        porcentaje = round(vistos * 100 / 3)
        if self._usar_reduccion_movimiento:
            self.progreso_revision.setValue(porcentaje)
        else:
            previa = self._animaciones.get('progreso')
            if previa is not None:
                previa.stop()
            animacion = QPropertyAnimation(self.progreso_revision, b'value', self)
            animacion.setStartValue(self.progreso_revision.value())
            animacion.setEndValue(porcentaje)
            animacion.setDuration(650)
            animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._animaciones['progreso'] = animacion
            animacion.start()
        if vistos == 3:
            self.estado_revision.setText('✓ Tres campos revisados. Solicitud preparada para enviar.')
            self.etapa_datos.setText('01  ✓ Datos revisados')
        else:
            self.estado_revision.setText(f'Has revisado {vistos} de 3 campos. Puedes seguir editándolos.')
        # Comprobar disponibilidad y confirmar son acciones reales del controlador externo.

    def _animar_contador(self, inicio, fin):
        if self._usar_reduccion_movimiento or inicio == fin:
            return
        a = QVariantAnimation(self)
        a.setStartValue(int(inicio))
        a.setEndValue(int(fin))
        a.setDuration(450)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        a.valueChanged.connect(
            lambda num: self.resumen_personas.setText(
                f'{int(num)} persona' if int(num) == 1 else f'{int(num)} personas'
            )
        )
        a.finished.connect(self.actualizar_resumen)
        self._animaciones['contador'] = a
        a.start()

    def _finalizar_actualizacion(self):
        self.estado_actualizacion.setText('✓ Datos de la reserva actualizados')
        self.estado_actualizacion.setStyleSheet(
            'background:#E3F5ED;color:#237A57;border-radius:9px;'
            'padding:11px 14px;font-size:13px;font-weight:bold;'
        )

    def _estilo_campo(self, widget, color):
        widget.setStyleSheet(
            f'background:white;color:#0B2A43;border:2px solid {color};'
            'border-radius:10px;padding:10px 12px;font-size:16px;'
        )

    def _estilo_bloque(self, widget, color):
        widget.setStyleSheet(
            f'QFrame#bloqueResumen {{background:{color};'
            'border:1px solid #DBEAF0;border-radius:12px;}'
        )

    def _animar_color(self, widget, base, destacado, aplicar, duracion):
        anterior = self._animaciones.get(widget)
        if anterior is not None:
            anterior.stop()
        if self._usar_reduccion_movimiento:
            aplicar(widget, base)
            return
        animacion = QVariantAnimation(self)
        animacion.setStartValue(QColor(destacado))
        animacion.setEndValue(QColor(base))
        animacion.setDuration(duracion)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        animacion.valueChanged.connect(
            lambda color, w=widget, f=aplicar: f(w, color.name())
        )
        self._animaciones[widget] = animacion
        animacion.start()

    def eventFilter(self, objeto, evento):

        # REAJUSTAR CUANDO CAMBIE EL VIEWPORT

        if (
            objeto is self.scroll.viewport()
            and evento.type() == QEvent.Type.Resize
        ):
            if hasattr(self, '_reajuste_pendiente'):
                self.solicitar_reajuste()

        # ANIMACIONES DE LAS TARJETAS DE CONSEJOS

        if objeto in self._sombras_consejos:

            if evento.type() in (
                QEvent.Type.Enter,
                QEvent.Type.Leave
            ):

                objetivo = (
                    27 if evento.type() == QEvent.Type.Enter
                    else 10
                )

                sombra = self._sombras_consejos[objeto]

                anterior = self._animaciones.get(objeto)

                if anterior is not None:
                    anterior.stop()

                if self._usar_reduccion_movimiento:
                    sombra.setBlurRadius(objetivo)

                else:
                    animacion = QPropertyAnimation(
                        sombra,
                        b'blurRadius',
                        self
                    )

                    animacion.setStartValue(
                        sombra.blurRadius()
                    )

                    animacion.setEndValue(objetivo)
                    animacion.setDuration(220)

                    self._animaciones[objeto] = animacion
                    animacion.start()

        return super().eventFilter(objeto, evento)

    def _organizar_paneles(self, vertical):
        self.fila_paneles.setDirection(
            QBoxLayout.Direction.TopToBottom if vertical else QBoxLayout.Direction.LeftToRight
        )
        self._disposicion = 'vertical' if vertical else 'horizontal'

     # ADAPTAR PAGINA AL TAMAÑO REAL

    def actualizar_tamano_panel(self):

        if not hasattr(self, 'scroll'):
            return

        ancho = self.scroll.viewport().width()

        if ancho <= 0:
            return

        # ANCHO DEL CONTENIDO

        nuevo_ancho = max(
            250,
            min(1450, ancho - 28)
        )

        if self.contenido_centrado.width() != nuevo_ancho:
            self.contenido_centrado.setFixedWidth(nuevo_ancho)

        # DISTRIBUCION DE PANELES

        vertical = ancho < 850
        nueva = 'vertical' if vertical else 'horizontal'

        if nueva != self._disposicion:
            self._organizar_paneles(vertical)

        # TARJETAS DE CONSEJOS

        self.fila_consejos.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 750
            else QBoxLayout.Direction.LeftToRight
        )

        # ETAPAS DEL PROCESO

        self.fila_etapas.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 620
            else QBoxLayout.Direction.LeftToRight
        )

        # INDICADOR ANIMADO

        self.indicador_personas.setVisible(
            ancho >= 650
        )

        # ANCHO DE LOS CAMPOS

        ancho_campos = (
            365 if ancho >= 650 else 16777215
        )

        for campo in (
            self.fecha,
            self.personas,
            self.hora
        ):
            campo.setMaximumWidth(ancho_campos)

        # ACTUALIZAR DISTRIBUCION

        if self.contenido_centrado.layout():
            self.contenido_centrado.layout().activate()

     # SOLICITAR REAJUSTE SIN REPETIR EVENTOS

    def solicitar_reajuste(self):

        if self._reajuste_pendiente:
            return

        self._reajuste_pendiente = True

        QTimer.singleShot(
            0,
            self._aplicar_reajuste
        )

    def _aplicar_reajuste(self):

        self._reajuste_pendiente = False

        if self.isVisible():
            self.actualizar_tamano_panel()

    # AL MOSTRAR LA PAGINA

    def showEvent(self, event):

        super().showEvent(event)

        self.solicitar_reajuste()

    # AL CAMBIAR SU TAMAÑO

    def resizeEvent(self, event):

        super().resizeEvent(event)

        if hasattr(self, '_reajuste_pendiente'):
            self.solicitar_reajuste()
