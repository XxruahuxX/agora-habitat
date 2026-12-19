from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush, QPolygonF
from PyQt6.QtCore import QPointF
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QScrollArea, QSizePolicy, QProgressBar, QGraphicsDropShadowEffect
)
from app.view.bandera_animada import BanderaAnimada
from app.view.mapa_playa import MapaPlaya

class IconoFarola(QWidget):
    """Icono vectorial de farola; se ilumina al encenderse."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.encendida = False
        self.setFixedSize(64, 76)
        self.setToolTip('Farola apagada')

    def cambiar_estado(self, encendida):
        self.encendida = bool(encendida)
        self.setToolTip('Farola encendida' if self.encendida else 'Farola apagada')
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.encendida:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 204, 74, 50))
            p.drawEllipse(1, 7, 62, 54)
            p.setBrush(QColor(255, 210, 78, 95))
            p.drawEllipse(12, 15, 40, 35)
        p.setPen(QPen(QColor('#245B73'), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(23, 68, 23, 12)
        p.drawLine(23, 12, 47, 12)
        p.drawLine(47, 12, 47, 19)
        p.setPen(QPen(QColor('#245B73'), 2))
        p.setBrush(QColor('#FFD05A') if self.encendida else QColor('#AABCC5'))
        p.drawPolygon(QPolygonF([QPointF(37, 19), QPointF(57, 19), QPointF(53, 29), QPointF(41, 29)]))
        p.setPen(QPen(QColor('#245B73'), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(13, 69, 34, 69)
        p.end()


class PaginaUsuario(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName('paginaUsuario')
        self.proximas_reservas = []
        self.disposicion_reservas = 'horizontal'
        self._columnas_metricas = 4
        self._animaciones_barras = {}
        self.setStyleSheet('''
            QWidget#paginaUsuario, QWidget#contenedorUsuario {background:#FBF8F1;}
            QScrollArea#scrollUsuario {background:#FBF8F1;border:none;}
            QLabel#tituloUsuario {color:#0B2A43;font-size:28px;font-weight:800;background:transparent;}
            QLabel#subtituloUsuario {color:#607D8B;font-size:14px;background:transparent;}
            QLabel#tituloSeccion {color:#0B2A43;font-size:19px;font-weight:700;background:transparent;}
            QLabel#estadoTiempoReal {background:#E3F5ED;color:#237A57;border-radius:11px;padding:9px 12px;font-weight:bold;}
            QFrame#metrica, QFrame#panel {
                background:white;border:1px solid #E0E9E9;border-radius:16px;
            }
            QFrame#bloqueServicio {background:#F0F7F9;border:1px solid #D7E9EE;border-radius:11px;}
            QLabel#etiquetaMetrica {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#valorMetrica {color:#0B2A43;font-size:27px;font-weight:800;background:transparent;}
            QLabel#iconoMetrica {color:#08769B;background:#E7F3F8;border-radius:10px;font-size:18px;}
            QLabel#tituloTarjeta {color:#0B2A43;font-size:18px;font-weight:700;background:transparent;}
            QLabel#datoTarjeta {color:#34495E;font-size:14px;background:transparent;border:none;}
            QLabel#tituloBloque {color:#087F80;font-size:12px;font-weight:bold;background:transparent;border:none;}
            QLabel#mensajeBandera {background:#E7F3F8;color:#0B2A43;border-radius:9px;padding:9px;font-weight:bold;}
            QFrame#zonaHexagono {background:transparent;border:none;}
        ''')
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setObjectName('scrollUsuario')
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        contenedor = QWidget()
        contenedor.setObjectName('contenedorUsuario')
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(24, 24, 24, 30)
        layout.setSpacing(18)

        cabecera = QHBoxLayout()
        textos = QVBoxLayout()
        self.titulo = QLabel('Bienvenido')
        self.titulo.setObjectName('tituloUsuario')
        self.subtitulo = QLabel('Consulta el estado de la playa y sus servicios')
        self.subtitulo.setObjectName('subtituloUsuario')
        self.subtitulo.setWordWrap(True)
        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)
        cabecera.addLayout(textos, 1)
        self.indicador = QLabel('● Datos en tiempo real')
        self.indicador.setObjectName('estadoTiempoReal')
        cabecera.addWidget(self.indicador, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(cabecera)

        self.grid_metricas = QGridLayout()
        self.grid_metricas.setSpacing(12)
        m1, self.valor_bandera = self._metrica('Estado del baño', '-', '⚑')
        m2, self.valor_viento = self._metrica('Viento', '-', '≋')
        m3, self.valor_sombrillas = self._metrica('Sombrillas libres', '0', '☂')
        m4, self.valor_aparcamiento = self._metrica('Plazas libres', '0', 'P')
        self.metricas = [m1, m2, m3, m4]
        self._organizar_metricas(4)
        layout.addLayout(self.grid_metricas)

        seccion = QLabel('Resumen de la playa')
        seccion.setObjectName('tituloSeccion')
        layout.addWidget(seccion)

        # Columna izquierda con los dos paneles. La derecha queda libre.
        self.grid_paneles = QGridLayout()
        self.grid_paneles.setHorizontalSpacing(20)
        self.grid_paneles.setVerticalSpacing(15)
        self.grid_paneles.setColumnStretch(0, 1)
        self.grid_paneles.setColumnStretch(1, 1)

        playa, lp = self._panel('Condiciones de la playa')
        self.bandera_visual = BanderaAnimada()
        lp.addWidget(self.bandera_visual, alignment=Qt.AlignmentFlag.AlignCenter)
        self.mensaje_bandera = QLabel('Consultando condiciones de la playa...')
        self.mensaje_bandera.setObjectName('mensajeBandera')
        self.mensaje_bandera.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mensaje_bandera.setWordWrap(True)
        lp.addWidget(self.mensaje_bandera)
        self.bandera = QLabel('Bandera: -')
        self.aforo = QLabel('Aforo: -')
        self.viento = QLabel('Viento: -')
        self._datos(lp, [self.bandera, self.aforo, self.viento])

        bloque_l, gl = self._grupo_servicio('ILUMINACIÓN')
        fila_luz = QHBoxLayout()
        datos_luz = QVBoxLayout()
        self.luz = QLabel('Luz: -')
        self.estado_farolas = QLabel('Estado: APAGADAS')
        self._datos(datos_luz, [self.luz, self.estado_farolas])
        fila_luz.addLayout(datos_luz, 1)
        self.icono_farola = IconoFarola()
        fila_luz.addWidget(self.icono_farola, alignment=Qt.AlignmentFlag.AlignCenter)
        gl.addLayout(fila_luz)
        lp.addWidget(bloque_l)

        servicios, ls = self._panel('Disponibilidad de servicios')
        ls.setSpacing(12)
        bloque_s, gs = self._grupo_servicio('SOMBRILLAS')
        self.libres = QLabel('Sombrillas libres: 0')
        self.reservadas = QLabel('Sombrillas reservadas: 0')
        self.cerradas = QLabel('Sombrillas cerradas: 0')
        self.viento_sombrillas = QLabel('Viento actual: - km/h')
        self._datos(gs, [self.libres, self.reservadas, self.cerradas, self.viento_sombrillas])
        self.porcentaje_sombrillas = QLabel('Disponibilidad: 0 %')
        self.porcentaje_sombrillas.setObjectName('datoTarjeta')
        gs.addWidget(self.porcentaje_sombrillas)
        self.barra_sombrillas = self._barra()
        gs.addWidget(self.barra_sombrillas)
        ls.addWidget(bloque_s)

        bloque_a, ga = self._grupo_servicio('APARCAMIENTO')
        self.plazas_libres = QLabel('Plazas libres: 0')
        self.plazas_ocupadas = QLabel('Plazas ocupadas: 0')
        self.plazas_reservadas = QLabel('Plazas reservadas: 0')
        self._datos(ga, [self.plazas_libres, self.plazas_ocupadas, self.plazas_reservadas])
        self.porcentaje_aparcamiento = QLabel('Disponibilidad: 0 %')
        self.porcentaje_aparcamiento.setObjectName('datoTarjeta')
        ga.addWidget(self.porcentaje_aparcamiento)
        self.barra_aparcamiento = self._barra()
        ga.addWidget(self.barra_aparcamiento)
        ls.addWidget(bloque_a)

        self.paneles = [playa, servicios]
        self.grid_paneles.addWidget(playa, 0, 0)
        self.grid_paneles.addWidget(servicios, 1, 0)
        # MAPA ISOMÉTRICO INTERACTIVO

        self.zona_hexagono = QFrame()
        self.zona_hexagono.setObjectName('zonaHexagono')
        self.zona_hexagono.setMinimumWidth(0)

        layout_mapa = QVBoxLayout(self.zona_hexagono)
        layout_mapa.setContentsMargins(0, 0, 0, 0)
        layout_mapa.setSpacing(10)

        self.mapa_playa = MapaPlaya('USUARIO_REGISTRADO')

        layout_mapa.addWidget(self.mapa_playa)

        self.grid_paneles.addWidget(
            self.zona_hexagono, 0, 1, 2, 1
        )
        layout.addLayout(self.grid_paneles)
        layout.addStretch()

        # Se conservan los botones usados para la navegación por el controlador.
        self.boton_reservas = QPushButton('Mis Reservas')
        self.boton_acceso = QPushButton('Reservar Acceso a la Playa')
        self.boton_sombrilla = QPushButton('Reservar Sombrilla')
        self.boton_aparcamiento = QPushButton('Reservar Aparcamiento')
        self.boton_estado_playa = QPushButton('Estado Playa')
        self.boton_perfil = QPushButton('Perfil')
        self.boton_notificaciones = QPushButton('Mis Notificaciones')
        self.botones_ocultos = [
            self.boton_reservas, self.boton_acceso, self.boton_sombrilla,
            self.boton_aparcamiento, self.boton_estado_playa,
            self.boton_perfil, self.boton_notificaciones
        ]
        for boton in self.botones_ocultos:
            boton.setParent(self)
            boton.hide()
        scroll.setWidget(contenedor)
        principal.addWidget(scroll)

    def _sombra(self, widget):
        sombra = QGraphicsDropShadowEffect(widget)
        sombra.setBlurRadius(16)
        sombra.setOffset(0, 3)
        sombra.setColor(QColor(11, 42, 67, 17))
        widget.setGraphicsEffect(sombra)

    def _metrica(self, nombre, valor, icono):
        tarjeta = QFrame()
        tarjeta.setObjectName('metrica')
        tarjeta.setMinimumHeight(105)
        self._sombra(tarjeta)
        fila = QHBoxLayout(tarjeta)
        fila.setContentsMargins(17, 14, 17, 14)
        textos = QVBoxLayout()
        etiqueta = QLabel(nombre)
        etiqueta.setObjectName('etiquetaMetrica')
        etiqueta.setWordWrap(True)
        cifra = QLabel(valor)
        cifra.setObjectName('valorMetrica')
        cifra.setWordWrap(True)
        textos.addWidget(etiqueta)
        textos.addWidget(cifra)
        fila.addLayout(textos, 1)
        icono_label = QLabel(icono)
        icono_label.setObjectName('iconoMetrica')
        icono_label.setFixedSize(40, 40)
        icono_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fila.addWidget(icono_label, alignment=Qt.AlignmentFlag.AlignTop)
        return tarjeta, cifra

    def _panel(self, titulo):
        tarjeta = QFrame()
        tarjeta.setObjectName('panel')
        tarjeta.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._sombra(tarjeta)
        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(20, 18, 20, 20)
        contenido.setSpacing(9)
        encabezado = QLabel(titulo)
        encabezado.setObjectName('tituloTarjeta')
        contenido.addWidget(encabezado)
        linea = QFrame()
        linea.setFixedHeight(3)
        linea.setStyleSheet('background:#087F80;border:0;border-radius:1px;')
        contenido.addWidget(linea)
        return tarjeta, contenido

    def _grupo_servicio(self, titulo):
        bloque = QFrame()
        bloque.setObjectName('bloqueServicio')
        bloque.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        grupo = QVBoxLayout(bloque)
        grupo.setContentsMargins(13, 12, 13, 13)
        grupo.setSpacing(8)
        etiqueta = QLabel(titulo)
        etiqueta.setObjectName('tituloBloque')
        grupo.addWidget(etiqueta)
        return bloque, grupo

    def _datos(self, layout, etiquetas):
        for etiqueta in etiquetas:
            etiqueta.setObjectName('datoTarjeta')
            etiqueta.setWordWrap(True)
            etiqueta.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
            layout.addWidget(etiqueta)

    def _barra(self):
        barra = QProgressBar()
        barra.setRange(0, 100)
        barra.setValue(0)
        barra.setTextVisible(False)
        barra.setFixedHeight(10)
        barra.setStyleSheet('''
            QProgressBar {background:#E7F3F8;border:0;border-radius:5px;}
            QProgressBar::chunk {background:#087F80;border-radius:5px;}
        ''')
        return barra

    def _porcentaje(self, libres, *otros):
        try:
            valores = [max(0, int(x)) for x in (libres, *otros)]
            total = sum(valores)
            return round(100 * valores[0] / total) if total else 0
        except (TypeError, ValueError):
            return 0

    def _actualizar_disponibilidad(self, barra, etiqueta, libres, *otros):
        porcentaje = self._porcentaje(libres, *otros)
        etiqueta.setText(f'Disponibilidad: {porcentaje} %')
        color = '#16804A' if porcentaje >= 50 else '#9A6700' if porcentaje > 0 else '#C62828'
        etiqueta.setStyleSheet(f'color:{color};font-weight:bold;background:transparent;border:none;')
        anterior = self._animaciones_barras.get(barra)
        if anterior is not None:
            anterior.stop()
        animacion = QPropertyAnimation(barra, b'value', self)
        animacion.setDuration(550)
        animacion.setStartValue(barra.value())
        animacion.setEndValue(porcentaje)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animaciones_barras[barra] = animacion
        animacion.start()

    def _organizar_metricas(self, columnas):
        while self.grid_metricas.count():
            self.grid_metricas.takeAt(0)
        for i, tarjeta in enumerate(self.metricas):
            self.grid_metricas.addWidget(tarjeta, i // columnas, i % columnas)
        for i in range(4):
            self.grid_metricas.setColumnStretch(i, 1 if i < columnas else 0)

    def actualizar_usuario(self, usuario):
        self.titulo.setText(f"Bienvenido, {usuario['nombre']}")

    def actualizar_estado_playa(self, bandera, aforo, viento, luz):
        self.bandera_visual.cambiar_estado(bandera)
        estado = str(bandera).upper()
        mensajes = {
            'VERDE': 'Condiciones favorables para el baño',
            'AMARILLA': 'Precaución durante el baño',
            'ROJA': 'Baño prohibido'
        }
        colores = {
            'VERDE': ('#E3F5ED', '#237A57'),
            'AMARILLA': ('#FFF4DD', '#8A5A12'),
            'ROJA': ('#FCE8E6', '#A93838')
        }
        fondo, texto = colores.get(estado, ('#E7F3F8', '#0B2A43'))
        self.mensaje_bandera.setText(mensajes.get(estado, 'Estado de la playa no disponible'))
        self.mensaje_bandera.setStyleSheet(
            f'background:{fondo};color:{texto};border-radius:9px;padding:9px;font-weight:bold;'
        )
        color = {'ROJA': '#C62828', 'AMARILLA': '#9A6700', 'VERDE': '#16804A'}.get(estado, '#0B2A43')
        self.valor_bandera.setText(estado)
        self.valor_bandera.setStyleSheet(f'color:{color};background:transparent;font-size:27px;font-weight:800;')
        self.bandera.setText(f"Bandera: <span style='color:{color};font-weight:700'>{estado}</span>")
        self.valor_viento.setText(f'{viento} km/h')
        self.actualizar_dato_animado(self.aforo, f'Aforo: {aforo}')
        self.actualizar_dato_animado(self.viento, f'Viento: {viento} km/h')
        self.actualizar_dato_animado(self.viento_sombrillas, f'Viento actual: {viento} km/h')
        self.actualizar_dato_animado(self.luz, f'Luz: {luz} lux')

    def actualizar_dato_animado(self, etiqueta, nuevo_texto):
        anterior = getattr(etiqueta, '_animacion', None)
        if anterior is not None:
            anterior.stop()
            etiqueta._animacion = None
        if etiqueta.graphicsEffect() is not None:
            etiqueta.setGraphicsEffect(None)
        if etiqueta.text() != nuevo_texto:
            etiqueta.setText(nuevo_texto)
        etiqueta.setVisible(True)

    def actualizar_sombrillas(self, libres, reservadas, cerradas):
        self.actualizar_dato_animado(self.libres, f'Sombrillas libres: {libres}')
        self.actualizar_dato_animado(self.reservadas, f'Sombrillas reservadas: {reservadas}')
        self.actualizar_dato_animado(self.cerradas, f'Sombrillas cerradas: {cerradas}')
        self.valor_sombrillas.setText(str(libres))
        self._actualizar_disponibilidad(self.barra_sombrillas, self.porcentaje_sombrillas,
                                       libres, reservadas, cerradas)

    def actualizar_plazas(self, libres, ocupadas, reservadas):
        self.actualizar_dato_animado(self.plazas_libres, f'Plazas libres: {libres}')
        self.actualizar_dato_animado(self.plazas_ocupadas, f'Plazas ocupadas: {ocupadas}')
        self.actualizar_dato_animado(self.plazas_reservadas, f'Plazas reservadas: {reservadas}')
        self.valor_aparcamiento.setText(str(libres))
        self._actualizar_disponibilidad(self.barra_aparcamiento, self.porcentaje_aparcamiento,
                                       libres, ocupadas, reservadas)

    def actualizar_farolas(self, estado):
        texto = str(estado).strip().upper()
        self.actualizar_dato_animado(self.estado_farolas, f'Estado: {texto}')
        encendidas = texto in ('ENCENDIDAS', 'ENCENDIDA', 'ENCENDIDO', 'ON')
        color = '#16804A' if encendidas else '#607D8B'
        self.estado_farolas.setStyleSheet(
            f'color:{color};font-weight:bold;background:transparent;border:none;'
        )
        self.icono_farola.cambiar_estado(encendidas)

    # Compatibilidad con el controlador: las reservas siguen en "Mis reservas".
    def actualizar_reservas(self, reservas):
        self.proximas_reservas = []

    def crear_tarjeta_reserva(self, reserva):
        return QFrame()

    def mostrar_tarjetas_reservas(self):
        pass

    def resizeEvent(self, event):
        super().resizeEvent(event)
        ancho = self.width()
        columnas = 2 if ancho < 980 else 4
        if columnas != self._columnas_metricas:
            self._columnas_metricas = columnas
            self._organizar_metricas(columnas)
        # A anchuras pequeñas los paneles usan toda la fila.
        self.zona_hexagono.setVisible(ancho >= 850)
        if ancho >= 850:
            self.grid_paneles.setColumnStretch(0, 1)
            self.grid_paneles.setColumnStretch(1, 1)
        else:
            self.grid_paneles.setColumnStretch(0, 1)
            self.grid_paneles.setColumnStretch(1, 0)

    def actualizar_notificaciones(self, cantidad):
        if cantidad > 0:
            self.boton_notificaciones.setText(f'Mis Notificaciones ({cantidad} sin leer)')
        else:
            self.boton_notificaciones.setText('Mis Notificaciones')
