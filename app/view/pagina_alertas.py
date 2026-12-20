from PyQt6.QtCore import Qt, QTimer, QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout,
    QFrame, QLineEdit, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QAbstractItemView, QGraphicsDropShadowEffect, QProgressBar
)
from app.view.bandera_animada import BanderaAnimada

ORIGENES = {
    'SENSOR': 'Sensor',
    'REGLA_AUTOMATICA': 'Regla automática',
    'SOCORRISTA_MANUAL': 'Socorrista (manual)',
}


class GraficoAlertas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.valores = [0, 0, 0]
        self.progreso = 1.0
        self.setMinimumHeight(205)
        self.animacion = QVariantAnimation(self)
        self.animacion.setDuration(650)
        self.animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animacion.valueChanged.connect(self._animar)

    def _animar(self, valor):
        self.progreso = float(valor)
        self.update()

    def actualizar(self, alertas):
        valores = [sum(str(a.get('nivel', '')).upper() == n for a in alertas)
                   for n in ('VERDE', 'AMARILLA', 'ROJA')]
        if valores == self.valores:
            return
        self.valores = valores
        self.animacion.stop()
        self.animacion.setStartValue(0.0)
        self.animacion.setEndValue(1.0)
        self.animacion.start()

    def paintEvent(self, event):
        from PyQt6.QtGui import QPainter, QColor, QFont
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        ancho, alto = self.width(), self.height()
        maximo = max(1, *self.valores)
        base = alto - 35
        disponible = max(40, alto - 85)
        nombres = ('Verdes', 'Amarillas', 'Rojas')
        colores = ('#27A776', '#E9B744', '#E96358')
        for i, (nombre, color, cantidad) in enumerate(zip(nombres, colores, self.valores)):
            centro = ancho * (i + 0.5) / 3
            barra_ancho = min(92, ancho / 5)
            altura = disponible * cantidad / maximo * self.progreso
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor('#EDF3F4'))
            painter.drawRoundedRect(int(centro-barra_ancho/2), int(base-disponible), int(barra_ancho), int(disponible), 8, 8)
            painter.setBrush(QColor(color))
            if altura > 0:
                painter.drawRoundedRect(int(centro-barra_ancho/2), int(base-altura), int(barra_ancho), max(1,int(altura)), 8, 8)
            painter.setPen(QColor('#0B2A43'))
            painter.setFont(QFont('Arial', 11, QFont.Weight.Bold))
            painter.drawText(int(centro-45), int(base-altura-27), 90, 24, Qt.AlignmentFlag.AlignCenter, str(cantidad))
            painter.drawText(int(centro-55), int(base+5), 110, 26, Qt.AlignmentFlag.AlignCenter, nombre)
        painter.end()


class PaginaAlertas(QWidget):
    """Vista de control de bandera y consulta de alertas, sin lógica de persistencia."""

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaAlertas')
        self.bandera_seleccionada = None
        self._bandera_actual = 'SIN DATOS'
        self._alertas = []
        self._firma_alerta = None
        self._disposicion_vertical = False
        self._animacion_fila = None
        self._animacion_boton = None
        self._fila_destacada = None
        self._viento_actual = None
        self._umbral_viento = None
        self._animacion_viento = None
        self._animacion_ultima = None

        self.setStyleSheet('''
            QWidget#paginaAlertas, QWidget#contenedorAlertas {background:#FBF8F1;}
            QScrollArea#scrollAlertas {background:#FBF8F1;border:none;}
            QLabel#tituloPagina {color:#0B2A43;font-size:29px;font-weight:800;background:transparent;}
            QLabel#subtituloPagina {color:#607D8B;font-size:14px;background:transparent;}
            QLabel#tituloTarjeta {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
            QLabel#tituloCampo {color:#0B2A43;font-size:13px;font-weight:bold;background:transparent;}
            QLabel#detalleModo, QLabel#notaPie {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#banderaTexto {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
            QFrame#tarjeta {background:white;border:1px solid #DDE8E9;border-radius:17px;}
            QFrame#bloqueEstado {background:#F0F7F9;border:1px solid #DDEBF0;border-radius:12px;}
            QFrame#metrica {background:#F0F7F9;border:1px solid #DDEBF0;border-radius:12px;}
            QLabel#etiquetaMetrica {color:#607D8B;font-size:12px;background:transparent;}
            QLabel#valorMetrica {color:#0B2A43;font-size:26px;font-weight:bold;background:transparent;}
            QPushButton#botonBandera {background:white;border:2px solid #DDE8E9;
                border-radius:12px;min-height:75px;font-size:15px;font-weight:bold;color:#0B2A43;}
            QLineEdit {background:white;color:#0B2A43;border:1px solid #D5E5EC;
                border-radius:9px;padding:10px;font-size:14px;}
            QLineEdit:focus {border:2px solid #087F80;}
            QPushButton#botonAlerta {background:#F0664A;color:white;border:none;
                border-radius:11px;min-height:46px;font-size:14px;font-weight:bold;}
            QPushButton#botonAlerta:hover {background:#D9553D;}
            QPushButton#botonAutomatico {background:#087F80;color:white;border:none;
                border-radius:11px;min-height:46px;font-size:14px;font-weight:bold;}
            QPushButton#botonAutomatico:hover {background:#066A6B;}
            QPushButton#botonAutomatico:disabled {background:#D9E9E9;color:#607D8B;}
            QComboBox {background:white;color:#0B2A43;border:1px solid #D5E5EC;
                border-radius:8px;padding:7px 10px;min-height:24px;}
            QComboBox::drop-down {background:#E7F3F8;border:0;border-top-right-radius:8px;
                border-bottom-right-radius:8px;width:27px;}
            QComboBox QAbstractItemView {background:#FFFFFF;color:#0B2A43;
                border:1px solid #D5E5EC;selection-background-color:#D7F0ED;
                selection-color:#0B2A43;outline:0;padding:4px;}
            QFrame#tarjetaInferior {background:white;border:1px solid #DDE8E9;border-radius:15px;}
            QLabel#tituloInferior {color:#0B2A43;font-size:17px;font-weight:bold;background:transparent;}
            QLabel#datoInferior {color:#34495E;font-size:14px;background:transparent;}
            QLabel#valorViento {color:#08769B;font-size:25px;font-weight:bold;background:transparent;}
            QTableWidget {background:white;color:#0B2A43;border:1px solid #E0E9E9;
                gridline-color:#E0E9E9;selection-background-color:#E7F3F8;
                selection-color:#0B2A43;font-size:13px;}
            QHeaderView::section {background:#E7F3F8;color:#0B2A43;
                padding:10px;border:none;font-weight:bold;}
        ''')
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollAlertas')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        contenedor = QWidget()
        contenedor.setObjectName('contenedorAlertas')
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(26, 24, 26, 30)
        layout.setSpacing(18)

        cabecera = QVBoxLayout()
        cabecera.setSpacing(5)
        self.titulo = QLabel('Alertas y banderas')
        self.titulo.setObjectName('tituloPagina')
        self.subtitulo = QLabel('Hoy · 0 alertas')
        self.subtitulo.setObjectName('subtituloPagina')
        cabecera.addWidget(self.titulo)
        cabecera.addWidget(self.subtitulo)
        layout.addLayout(cabecera)

        self.fila_tarjetas = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_tarjetas.setSpacing(16)
        self.tarjeta_bandera = QFrame()
        self.tarjeta_bandera.setObjectName('tarjeta')
        self._sombra(self.tarjeta_bandera)
        lb = QVBoxLayout(self.tarjeta_bandera)
        lb.setContentsMargins(22, 20, 22, 22)
        lb.setSpacing(12)
        titulo = QLabel('Control de la bandera')
        titulo.setObjectName('tituloTarjeta')
        lb.addWidget(titulo)

        bloque_estado = QFrame()
        bloque_estado.setObjectName('bloqueEstado')
        le = QVBoxLayout(bloque_estado)
        le.setContentsMargins(14, 12, 14, 12)
        le.setSpacing(6)
        self.bandera_visual = BanderaAnimada()
        self.bandera_visual.setFixedHeight(110)
        le.addWidget(self.bandera_visual, alignment=Qt.AlignmentFlag.AlignCenter)
        self.texto_bandera_actual = QLabel('Bandera actual: SIN DATOS')
        self.texto_bandera_actual.setObjectName('banderaTexto')
        self.texto_bandera_actual.setAlignment(Qt.AlignmentFlag.AlignCenter)
        le.addWidget(self.texto_bandera_actual)
        lb.addWidget(bloque_estado)

        self.indicador_modo_bandera = QLabel('Modo AUTOMÁTICO')
        self.indicador_modo_bandera.setWordWrap(True)
        lb.addWidget(self.indicador_modo_bandera)
        self.detalle_modo_bandera = QLabel('La bandera se determina según el viento.')
        self.detalle_modo_bandera.setObjectName('detalleModo')
        self.detalle_modo_bandera.setWordWrap(True)
        lb.addWidget(self.detalle_modo_bandera)

        titulo_manual = QLabel('Cambiar bandera manualmente')
        titulo_manual.setObjectName('tituloCampo')
        lb.addWidget(titulo_manual)
        botones = QHBoxLayout()
        botones.setSpacing(8)
        self.botones_bandera = {}
        for clave, texto in [('VERDE', 'Verde'), ('AMARILLA', 'Amarilla'), ('ROJA', 'Roja')]:
            boton = QPushButton(texto)
            boton.setObjectName('botonBandera')
            boton.setCheckable(True)
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.clicked.connect(lambda _, c=clave: self.seleccionar_bandera(c))
            botones.addWidget(boton)
            self.botones_bandera[clave] = boton
        lb.addLayout(botones)
        self.aviso_seleccion = QLabel('Selecciona una bandera y escribe el motivo para confirmar el cambio.')
        self.aviso_seleccion.setObjectName('detalleModo')
        self.aviso_seleccion.setWordWrap(True)
        lb.addWidget(self.aviso_seleccion)
        etiqueta_motivo = QLabel('Motivo')
        etiqueta_motivo.setObjectName('tituloCampo')
        lb.addWidget(etiqueta_motivo)
        self.motivo = QLineEdit()
        self.motivo.setPlaceholderText('Ej.: corrientes en la zona de la escollera')
        self.motivo.setMinimumHeight(45)
        lb.addWidget(self.motivo)
        self.boton_generar_alerta = QPushButton('Generar alerta de seguridad')
        self.boton_generar_alerta.setObjectName('botonAlerta')
        lb.addWidget(self.boton_generar_alerta)
        self.boton_bandera_automatica = QPushButton('Activar control automático')
        self.boton_bandera_automatica.setObjectName('botonAutomatico')
        self.boton_bandera_automatica.setCursor(Qt.CursorShape.PointingHandCursor)
        lb.addWidget(self.boton_bandera_automatica)
        nota = QLabel('En automático, el viento determina la bandera. En manual, '
                      'se respeta la decisión del socorrista salvo que el viento '
                      'exija una bandera más restrictiva.')
        nota.setObjectName('notaPie')
        nota.setWordWrap(True)
        lb.addWidget(nota)
        lb.addStretch()

        self.tarjeta_tabla = QFrame()
        self.tarjeta_tabla.setObjectName('tarjeta')
        self._sombra(self.tarjeta_tabla)
        lt = QVBoxLayout(self.tarjeta_tabla)
        lt.setContentsMargins(22, 20, 22, 22)
        lt.setSpacing(13)
        titulo_tabla = QLabel('Alertas de hoy')
        titulo_tabla.setObjectName('tituloTarjeta')
        lt.addWidget(titulo_tabla)
        estadisticas = QHBoxLayout()
        estadisticas.setSpacing(10)
        self.valor_total = self._metrica(estadisticas, 'TOTAL', '0')
        self.valor_automaticas = self._metrica(estadisticas, 'AUTOMÁTICAS', '0')
        self.valor_manuales = self._metrica(estadisticas, 'MANUALES', '0')
        lt.addLayout(estadisticas)

        fila_filtro = QHBoxLayout()
        texto_filtro = QLabel('Filtrar por origen')
        texto_filtro.setObjectName('tituloCampo')
        self.filtro_origen = QComboBox()
        self.filtro_origen.addItem('☷  Todas', 'TODAS')
        self.filtro_origen.addItem('⚙  Automáticas', 'AUTOMATICAS')
        self.filtro_origen.addItem('✎  Manuales', 'MANUALES')
        self.filtro_origen.view().setAlternatingRowColors(False)
        self.filtro_origen.view().setStyleSheet(
            'QListView {background:#FFFFFF;color:#0B2A43;border:1px solid #D5E5EC;'
            'selection-background-color:#D7F0ED;selection-color:#0B2A43;outline:0;}'
            'QListView::item {background:#FFFFFF;color:#0B2A43;min-height:30px;padding:5px;}'
            'QListView::item:selected {background:#D7F0ED;color:#0B2A43;}'
        )
        self.filtro_origen.currentIndexChanged.connect(self._mostrar_alertas)
        fila_filtro.addWidget(texto_filtro)
        fila_filtro.addStretch()
        fila_filtro.addWidget(self.filtro_origen)
        self.boton_desplegar_filtro = QPushButton('▾')
        self.boton_desplegar_filtro.setToolTip('Mostrar opciones de origen')
        self.boton_desplegar_filtro.setAccessibleName('Desplegar filtro de origen')
        self.boton_desplegar_filtro.setCursor(Qt.CursorShape.PointingHandCursor)
        self.boton_desplegar_filtro.setFixedSize(34, 36)
        self.boton_desplegar_filtro.setStyleSheet(
            'QPushButton{background:#E7F3F8;color:#08769B;border:1px solid #D5E5EC;'
            'border-radius:8px;font-size:21px;font-weight:bold;}'
            'QPushButton:hover{background:#D7F0ED;}')
        self.boton_desplegar_filtro.clicked.connect(self.filtro_origen.showPopup)
        fila_filtro.addWidget(self.boton_desplegar_filtro)
        lt.addLayout(fila_filtro)

        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(['Hora', 'Alerta', 'Nivel', 'Origen'])
        cab = self.tabla.horizontalHeader()
        cab.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        cab.setStretchLastSection(True)
        cab.setMinimumSectionSize(65)
        self.tabla.setColumnWidth(0, 75)
        self.tabla.setColumnWidth(1, 290)
        self.tabla.setColumnWidth(2, 90)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.verticalHeader().setDefaultSectionSize(38)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setMinimumHeight(400)
        self.tabla.setWordWrap(True)
        lt.addWidget(self.tabla, 1)

        self.fila_tarjetas.addWidget(self.tarjeta_bandera, 2)
        self.fila_tarjetas.addWidget(self.tarjeta_tabla, 3)
        layout.addLayout(self.fila_tarjetas)


        self.fila_inferior = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        inferior = self.fila_inferior
        inferior.setSpacing(16)
        tarjeta_grafico = QFrame()
        tarjeta_grafico.setObjectName('tarjeta')
        lg = QVBoxLayout(tarjeta_grafico)
        lg.setContentsMargins(22, 20, 22, 18)
        titulo_grafico = QLabel('Distribución de alertas de hoy')
        titulo_grafico.setObjectName('tituloTarjeta')
        lg.addWidget(titulo_grafico)
        self.grafico_alertas = GraficoAlertas()
        lg.addWidget(self.grafico_alertas)
        inferior.addWidget(tarjeta_grafico, 3)

        tarjeta_recomendada = QFrame()
        tarjeta_recomendada.setObjectName('tarjeta')
        lr = QVBoxLayout(tarjeta_recomendada)
        lr.setContentsMargins(24, 20, 24, 20)
        lr.setSpacing(14)
        titulo_recomendada = QLabel('Bandera recomendada')
        titulo_recomendada.setObjectName('tituloTarjeta')
        lr.addWidget(titulo_recomendada)
        self.recomendada_icono = QLabel('⚑')
        self.recomendada_icono.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.recomendada_icono.setStyleSheet('color:#08769B;font-size:64px;background:transparent;')
        lr.addWidget(self.recomendada_icono)
        self.recomendada_nombre = QLabel('Esperando lectura')
        self.recomendada_nombre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.recomendada_nombre.setStyleSheet('color:#0B2A43;font-size:24px;font-weight:bold;background:transparent;')
        lr.addWidget(self.recomendada_nombre)
        self.recomendada_detalle = QLabel('Calculada según el viento y la configuración del sistema.')
        self.recomendada_detalle.setWordWrap(True)
        self.recomendada_detalle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.recomendada_detalle.setObjectName('notaPie')
        lr.addWidget(self.recomendada_detalle)
        lr.addStretch()
        inferior.addWidget(tarjeta_recomendada, 2)
        layout.addLayout(inferior)
        layout.addStretch()
        self.scroll.setWidget(contenedor)
        principal.addWidget(self.scroll)
        self.actualizar_modo_bandera('AUTOMATICO', None)
        self._estilizar_botones()

    def _tarjeta_inferior(self, titulo):
        tarjeta = QFrame()
        tarjeta.setObjectName('tarjetaInferior')
        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(20, 18, 20, 18)
        contenido.setSpacing(11)
        encabezado = QLabel(titulo)
        encabezado.setObjectName('tituloInferior')
        encabezado.setWordWrap(True)
        contenido.addWidget(encabezado)
        return tarjeta, contenido

    def actualizar_recomendacion(self, bandera, viento=None):
        clave = str(bandera).upper()
        datos = {
            'VERDE': ('#16804A', 'Baño permitido'),
            'AMARILLA': ('#A77900', 'Baño con precaución'),
            'ROJA': ('#C62828', 'Baño prohibido')
        }
        if clave not in datos:
            return
        color, mensaje = datos[clave]
        self.recomendada_nombre.setText(clave.capitalize())
        self.recomendada_nombre.setStyleSheet(f'color:{color};font-size:24px;font-weight:bold;background:transparent;')
        self.recomendada_icono.setStyleSheet(f'color:{color};font-size:64px;background:transparent;')
        detalle = mensaje
        if viento is not None:
            detalle += f' · Viento: {float(viento):.1f} km/h'
        self.recomendada_detalle.setText(detalle + '\nRecomendación informativa, no cambia la bandera activa.')

    def actualizar_viento(self, viento, umbral):
        pass

    def _sombra(self, widget):
        efecto = QGraphicsDropShadowEffect(widget)
        efecto.setBlurRadius(18)
        efecto.setOffset(0, 4)
        efecto.setColor(QColor(11, 42, 67, 18))
        widget.setGraphicsEffect(efecto)

    def _metrica(self, layout, nombre, valor):
        tarjeta = QFrame()
        tarjeta.setObjectName('metrica')
        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(12, 12, 12, 12)
        etiqueta = QLabel(nombre)
        etiqueta.setObjectName('etiquetaMetrica')
        etiqueta.setWordWrap(True)
        cifra = QLabel(valor)
        cifra.setObjectName('valorMetrica')
        contenido.addWidget(etiqueta)
        contenido.addWidget(cifra)
        layout.addWidget(tarjeta, 1)
        return cifra

    def _estilizar_botones(self):
        paleta = {
            'VERDE': ('#E3F5ED', '#16804A'),
            'AMARILLA': ('#FFF4DD', '#9A6700'),
            'ROJA': ('#FCE8E6', '#C62828')
        }
        for nombre, boton in self.botones_bandera.items():
            fondo, color = paleta[nombre]
            activo = self.bandera_seleccionada == nombre
            boton.setChecked(activo)
            boton.setStyleSheet(
                f'background:{fondo if activo else "white"};'
                f'color:{color};border:2px solid {color if activo else "#DDE8E9"};'
                'border-radius:12px;min-height:75px;font-size:15px;font-weight:bold;'
            )

    def seleccionar_bandera(self, clave):
        self.bandera_seleccionada = clave
        self._estilizar_botones()
        self.aviso_seleccion.setText(
            f'Has seleccionado {clave}. Introduce el motivo y pulsa «Generar alerta» para aplicar el cambio.'
        )
        boton = self.botones_bandera[clave]
        if self._animacion_boton is not None:
            self._animacion_boton.stop()
        animacion = QVariantAnimation(self)
        animacion.setStartValue(QColor('#FFFFFF'))
        animacion.setEndValue(QColor({'VERDE':'#E3F5ED','AMARILLA':'#FFF4DD','ROJA':'#FCE8E6'}[clave]))
        animacion.setDuration(350)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        color_borde = {'VERDE':'#16804A','AMARILLA':'#9A6700','ROJA':'#C62828'}[clave]
        animacion.valueChanged.connect(
            lambda c, b=boton, color=color_borde: b.setStyleSheet(
                f'background:{c.name()};color:{color};border:2px solid {color};'
                'border-radius:12px;min-height:75px;font-size:15px;font-weight:bold;'
            )
        )
        self._animacion_boton = animacion
        animacion.start()

    def actualizar_bandera(self, bandera):
        estado = str(bandera).upper()
        if estado != self._bandera_actual:
            self._bandera_actual = estado
            self.bandera_visual.cambiar_estado(estado)
        color = {'VERDE':'#16804A','AMARILLA':'#9A6700','ROJA':'#C62828'}.get(estado, '#0B2A43')
        self.texto_bandera_actual.setText(f'Bandera actual: {estado}')
        mensajes = {'VERDE': 'Baño permitido', 'AMARILLA': 'Precaución durante el baño',
                    'ROJA': 'Baño prohibido'}
        self.texto_bandera_actual.setStyleSheet(
            f'color:{color};font-size:18px;font-weight:bold;background:transparent;'
        )
        for nombre, boton in self.botones_bandera.items():
            texto = nombre.capitalize()
            boton.setText(f'{texto}\nActiva' if nombre == estado else texto)
        # No modificar bandera_seleccionada: el refresco no debe pisar el formulario.

    def actualizar_modo_bandera(self, modo, bandera_manual=None):
        manual = str(modo).upper() == 'MANUAL'
        if manual:
            self.indicador_modo_bandera.setText('Modo MANUAL · Socorrista')
            self.indicador_modo_bandera.setStyleSheet(
                'background:#FFF4DD;color:#8A5A12;border-radius:10px;'
                'padding:12px;font-size:14px;font-weight:bold;')
            self.detalle_modo_bandera.setText(
                f'Bandera elegida por el socorrista: {bandera_manual or "-"}. '
                'El sistema solo puede elevar el nivel de peligro.')
        else:
            self.indicador_modo_bandera.setText('Modo AUTOMÁTICO · Sensor de viento')
            self.indicador_modo_bandera.setStyleSheet(
                'background:#E3F5ED;color:#237A57;border-radius:10px;'
                'padding:12px;font-size:14px;font-weight:bold;')
            self.detalle_modo_bandera.setText('La bandera se determina según el viento.')
        self.boton_bandera_automatica.setEnabled(manual)

    def actualizar_alertas(self, alertas):
        nuevas = list(alertas)
        firma = tuple((str(a.get('id', '')), str(a.get('hora', '')),
                       str(a.get('descripcion', '')), str(a.get('nivel', '')))
                      for a in nuevas)
        if firma == self._firma_alerta:
            return
        anterior = self._firma_alerta
        self._firma_alerta = firma
        self._alertas = nuevas
        self.subtitulo.setText(f'Hoy · {len(nuevas)} alertas')
        automaticas = sum(a.get('origen') in ('REGLA_AUTOMATICA', 'SENSOR') for a in nuevas)
        manuales = sum(a.get('origen') == 'SOCORRISTA_MANUAL' for a in nuevas)
        self.valor_total.setText(str(len(nuevas)))
        self.valor_automaticas.setText(str(automaticas))
        self.valor_manuales.setText(str(manuales))
        self._mostrar_alertas()
        self.grafico_alertas.actualizar(nuevas)
        if anterior is not None and len(nuevas) > len(anterior):
            if self.filtro_origen.currentData() == 'TODAS':
                self._resaltar_primera_fila()

    def _mostrar_alertas(self, *args):
        filtro = self.filtro_origen.currentData()
        visibles = []
        for alerta in reversed(self._alertas):
            origen = alerta.get('origen')
            if filtro == 'AUTOMATICAS' and origen not in ('REGLA_AUTOMATICA', 'SENSOR'):
                continue
            if filtro == 'MANUALES' and origen != 'SOCORRISTA_MANUAL':
                continue
            visibles.append(alerta)
        self.tabla.setUpdatesEnabled(False)
        self.tabla.setRowCount(len(visibles))
        colores = {'VERDE': '#16804A', 'AMARILLA': '#9A6700', 'ROJA': '#C62828'}
        for fila, alerta in enumerate(visibles):
            nivel = str(alerta.get('nivel', '')).upper()
            datos = [
                str(alerta.get('hora', ''))[11:16],
                str(alerta.get('descripcion', '')),
                nivel.capitalize(),
                ORIGENES.get(alerta.get('origen'), str(alerta.get('origen', '')))
            ]
            for columna, texto in enumerate(datos):
                item = QTableWidgetItem(texto)
                if columna == 2:
                    item.setForeground(QColor(colores.get(nivel, '#0B2A43')))
                    fuente = item.font()
                    fuente.setBold(True)
                    item.setFont(fuente)
                self.tabla.setItem(fila, columna, item)
        self.tabla.setUpdatesEnabled(True)

    def _resaltar_primera_fila(self):
        if self.tabla.rowCount() == 0:
            return
        if self._animacion_fila is not None:
            self._animacion_fila.stop()
        animacion = QVariantAnimation(self)
        animacion.setStartValue(QColor('#D4F2E9'))
        animacion.setEndValue(QColor('#FFFFFF'))
        animacion.setDuration(1000)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        def pintar(color):
            if self.tabla.rowCount():
                for columna in range(self.tabla.columnCount()):
                    item = self.tabla.item(0, columna)
                    if item is not None:
                        item.setBackground(color)
        animacion.valueChanged.connect(pintar)
        self._animacion_fila = animacion
        animacion.start()

    def limpiar(self):
        self.motivo.clear()
        self.bandera_seleccionada = None
        self._estilizar_botones()
        self.aviso_seleccion.setText('Selecciona una bandera y escribe el motivo para confirmar el cambio.')

    def resizeEvent(self, event):
        super().resizeEvent(event)
        vertical = self.width() < 920
        if vertical != self._disposicion_vertical:
            self._disposicion_vertical = vertical
            self.fila_tarjetas.setDirection(
                QBoxLayout.Direction.TopToBottom if vertical else QBoxLayout.Direction.LeftToRight
            )
        self.fila_inferior.setDirection(
            QBoxLayout.Direction.TopToBottom if self.width() < 920 else QBoxLayout.Direction.LeftToRight
        )
