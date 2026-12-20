from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame,
    QScrollArea, QSizePolicy, QGraphicsDropShadowEffect
)
from app.view.mapa_playa import MapaPlaya
from app.view.bandera_animada import BanderaAnimada
from app.view.pagina_usuario import IconoFarola


class PaginaSocorrista(QWidget):
    """Panel visual del socorrista. La navegacion se conecta en VentanaPrincipal."""

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaSocorrista')
        self._columnas_metricas = 4
        self._mapa_visible = True
        self.setStyleSheet('''
            QWidget#paginaSocorrista, QWidget#contenedorSocorrista {background:#FBF8F1;}
            QScrollArea#scrollSocorrista {background:#FBF8F1;border:none;}
            QLabel#tituloPagina {color:#0B2A43;font-size:28px;font-weight:800;background:transparent;}
            QLabel#subtituloPagina {color:#607D8B;font-size:14px;background:transparent;}
            QLabel#tituloSeccion {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
            QLabel#indicador {background:#E3F5ED;color:#237A57;border-radius:11px;padding:9px 12px;font-weight:bold;}
            QFrame#metrica, QFrame#panel {
                background:white;border:1px solid #E0E9E9;border-radius:16px;
            }
            QFrame#bloque {background:#F0F7F9;border:1px solid #D7E9EE;border-radius:11px;}
            QLabel#etiqueta {color:#607D8B;font-size:12px;font-weight:bold;background:transparent;}
            QLabel#valor {color:#0B2A43;font-size:25px;font-weight:bold;background:transparent;}
            QLabel#icono {color:#08769B;background:#E7F3F8;border-radius:10px;font-size:19px;}
            QLabel#tituloPanel {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
            QLabel#dato {color:#34495E;font-size:14px;background:transparent;}
            QLabel#subtituloBloque {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
            QLabel#notaMapa {color:#607D8B;font-size:13px;background:transparent;}
            QLabel#mensajeBandera {background:#E7F3F8;color:#0B2A43;border-radius:9px;padding:10px;font-weight:bold;}
            QFrame#zonaMapa {background:transparent;border:none;}
        ''')
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setObjectName('scrollSocorrista')
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        contenedor = QWidget()
        contenedor.setObjectName('contenedorSocorrista')
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(24, 24, 24, 30)
        layout.setSpacing(18)

        cabecera = QHBoxLayout()
        textos = QVBoxLayout()
        textos.setSpacing(5)
        self.titulo = QLabel('Estado de la playa')
        self.titulo.setObjectName('tituloPagina')
        self.subtitulo = QLabel('Supervisión de seguridad y control de las instalaciones')
        self.subtitulo.setObjectName('subtituloPagina')
        self.subtitulo.setWordWrap(True)
        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)
        cabecera.addLayout(textos, 1)
        indicador = QLabel('● Datos en tiempo real')
        indicador.setObjectName('indicador')
        cabecera.addWidget(indicador, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(cabecera)

        self.grid_metricas = QGridLayout()
        self.grid_metricas.setSpacing(12)
        t1, self.bandera = self._metrica('BANDERA', 'SIN DATOS', '⚑')
        t2, self.aforo = self._metrica('AFORO ESTIMADO', '0', '♙')
        t3, self.viento = self._metrica('VELOCIDAD DEL VIENTO', '0 km/h', '≋')
        t4, self.luz = self._metrica('NIVEL DE LUZ', '0 lux', '☀')
        self.metricas = [t1, t2, t3, t4]
        self._organizar_metricas(4)
        layout.addLayout(self.grid_metricas)

        titulo_resumen = QLabel('Resumen de supervisión')
        titulo_resumen.setObjectName('tituloSeccion')
        layout.addWidget(titulo_resumen)
        self.grid_paneles = QGridLayout()
        self.grid_paneles.setHorizontalSpacing(18)
        self.grid_paneles.setVerticalSpacing(14)
        self.grid_paneles.setColumnStretch(0, 1)
        self.grid_paneles.setColumnStretch(1, 1)

        panel_condiciones, lc = self._panel('Condiciones de la playa')
        self.bandera_visual = BanderaAnimada()
        lc.addWidget(self.bandera_visual, alignment=Qt.AlignmentFlag.AlignCenter)
        self.mensaje_bandera = QLabel('Consultando condiciones de la playa...')
        self.mensaje_bandera.setObjectName('mensajeBandera')
        self.mensaje_bandera.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mensaje_bandera.setWordWrap(True)
        lc.addWidget(self.mensaje_bandera)
        self.detalle_bandera = QLabel('Bandera: -')
        self.detalle_aforo = QLabel('Aforo estimado: -')
        self.detalle_viento = QLabel('Viento: -')
        for dato in (self.detalle_bandera, self.detalle_aforo, self.detalle_viento):
            dato.setObjectName('dato')
            lc.addWidget(dato)
        bloque_l = QFrame()
        bloque_l.setObjectName('bloque')
        gl = QVBoxLayout(bloque_l)
        gl.setContentsMargins(14, 13, 14, 13)
        gl.setSpacing(8)
        titulo_l = QLabel('ILUMINACIÓN')
        titulo_l.setObjectName('subtituloBloque')
        fila_luz = QHBoxLayout()
        datos_luz = QVBoxLayout()
        datos_luz.setSpacing(8)
        self.detalle_luz = QLabel('Luz: - lux')
        self.detalle_luz.setObjectName('dato')
        self.estado_farolas = QLabel('Estado: APAGADAS')
        self.estado_farolas.setObjectName('dato')
        gl.addWidget(titulo_l)
        datos_luz.addWidget(self.detalle_luz)
        datos_luz.addWidget(self.estado_farolas)
        fila_luz.addLayout(datos_luz, 1)
        self.icono_farola = IconoFarola()
        fila_luz.addWidget(self.icono_farola, alignment=Qt.AlignmentFlag.AlignCenter)
        gl.addLayout(fila_luz)
        lc.addWidget(bloque_l)

        panel_servicios, ls = self._panel('Supervisión de servicios')
        bloque_s = QFrame()
        bloque_s.setObjectName('bloque')
        gs = QVBoxLayout(bloque_s)
        gs.setContentsMargins(14, 13, 14, 13)
        gs.setSpacing(8)
        subtitulo = QLabel('SOMBRILLAS')
        subtitulo.setObjectName('subtituloBloque')
        gs.addWidget(subtitulo)
        self.libres = QLabel('Sombrillas libres: 0')
        self.reservadas = QLabel('Sombrillas reservadas: 0')
        self.cerradas = QLabel('Sombrillas cerradas: 0')
        for dato in (self.libres, self.reservadas, self.cerradas):
            dato.setObjectName('dato')
            gs.addWidget(dato)
        ls.addWidget(bloque_s)
        bloque_a = QFrame()
        bloque_a.setObjectName('bloque')
        ga = QVBoxLayout(bloque_a)
        ga.setContentsMargins(14, 13, 14, 13)
        ga.setSpacing(8)
        subtitulo_a = QLabel('ALERTAS')
        subtitulo_a.setObjectName('subtituloBloque')
        self.total_alertas = QLabel('0 alertas registradas')
        self.total_alertas.setObjectName('dato')
        self.ultima_alerta = QLabel('Última alerta: -')
        self.ultima_alerta.setObjectName('dato')
        self.ultima_alerta.setWordWrap(True)
        ga.addWidget(subtitulo_a)
        ga.addWidget(self.total_alertas)
        ga.addWidget(self.ultima_alerta)
        ls.addWidget(bloque_a)
        self.columna_izquierda = QVBoxLayout()
        self.columna_izquierda.setSpacing(14)
        self.columna_izquierda.addWidget(panel_condiciones)
        self.columna_izquierda.addWidget(panel_servicios)
        self.columna_izquierda.addStretch()
        self.contenedor_izquierda = QWidget()
        self.contenedor_izquierda.setStyleSheet('background:transparent;')
        self.contenedor_izquierda.setLayout(self.columna_izquierda)
        self.grid_paneles.addWidget(self.contenedor_izquierda, 0, 0)

        self.panel_mapa = QFrame()
        self.panel_mapa.setObjectName('zonaMapa')
        lm = QVBoxLayout(self.panel_mapa)
        lm.setContentsMargins(0, 0, 0, 0)
        self.mapa_playa = MapaPlaya('SOCORRISTA')
        self.mapa_playa.setMinimumSize(300, 350)
        lm.addWidget(self.mapa_playa)
        self.grid_paneles.addWidget(self.panel_mapa, 0, 1)
        layout.addLayout(self.grid_paneles)
        layout.addStretch()
        scroll.setWidget(contenedor)
        principal.addWidget(scroll)

    def _sombra(self, widget):
        sombra = QGraphicsDropShadowEffect(widget)
        sombra.setBlurRadius(16)
        sombra.setOffset(0, 3)
        sombra.setColor(QColor(11, 42, 67, 17))
        widget.setGraphicsEffect(sombra)

    def _metrica(self, titulo, valor, icono):
        tarjeta = QFrame()
        tarjeta.setObjectName('metrica')
        tarjeta.setMinimumHeight(105)
        self._sombra(tarjeta)
        fila = QHBoxLayout(tarjeta)
        fila.setContentsMargins(17, 14, 17, 14)
        textos = QVBoxLayout()
        etiqueta = QLabel(titulo)
        etiqueta.setObjectName('etiqueta')
        etiqueta.setWordWrap(True)
        dato = QLabel(valor)
        dato.setObjectName('valor')
        dato.setWordWrap(True)
        textos.addWidget(etiqueta)
        textos.addWidget(dato)
        fila.addLayout(textos, 1)
        insignia = QLabel(icono)
        insignia.setObjectName('icono')
        insignia.setFixedSize(40, 40)
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fila.addWidget(insignia, alignment=Qt.AlignmentFlag.AlignTop)
        return tarjeta, dato

    def _panel(self, titulo, nombre='panel'):
        tarjeta = QFrame()
        tarjeta.setObjectName(nombre)
        tarjeta.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._sombra(tarjeta)
        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(19, 17, 19, 19)
        contenido.setSpacing(11)
        etiqueta = QLabel(titulo)
        etiqueta.setObjectName('tituloPanel')
        contenido.addWidget(etiqueta)
        linea = QFrame()
        linea.setFixedHeight(3)
        linea.setStyleSheet('background:#087F80;border:none;border-radius:1px;')
        contenido.addWidget(linea)
        return tarjeta, contenido

    def _valor_bloque(self, layout, columna, titulo):
        columna_layout = QVBoxLayout()
        etiqueta = QLabel(titulo)
        etiqueta.setObjectName('etiqueta')
        valor = QLabel('0')
        valor.setObjectName('valor')
        columna_layout.addWidget(etiqueta)
        columna_layout.addWidget(valor)
        layout.addLayout(columna_layout, 0, columna)
        layout.setColumnStretch(columna, 1)
        return valor

    def _organizar_metricas(self, columnas):
        while self.grid_metricas.count():
            self.grid_metricas.takeAt(0)
        for i, tarjeta in enumerate(self.metricas):
            self.grid_metricas.addWidget(tarjeta, i // columnas, i % columnas)
        for i in range(4):
            self.grid_metricas.setColumnStretch(i, 1 if i < columnas else 0)

    def actualizar_usuario(self, usuario):
        self.titulo.setText(f"Bienvenido, {usuario['nombre']}")

    def actualizar_estado(self, bandera, aforo, viento, luz):
        estado = str(bandera).upper()
        self.bandera.setText(estado)
        self.aforo.setText(str(aforo))
        self.viento.setText(f'{viento} km/h')
        self.luz.setText(f'{luz} lux')
        color = {'VERDE': '#16804A', 'AMARILLA': '#9A6700', 'ROJA': '#C62828'}.get(estado, '#0B2A43')
        self.bandera.setStyleSheet(f'color:{color};font-size:25px;font-weight:bold;background:transparent;')
        self.bandera_visual.cambiar_estado(estado)
        mensajes = {'VERDE': 'Condiciones favorables para el baño',
                    'AMARILLA': 'Precaución durante el baño', 'ROJA': 'Baño prohibido'}
        fondos = {'VERDE': ('#E3F5ED', '#237A57'),
                  'AMARILLA': ('#FFF4DD', '#8A5A12'), 'ROJA': ('#FCE8E6', '#A93838')}
        fondo, texto = fondos.get(estado, ('#E7F3F8', '#0B2A43'))
        self.mensaje_bandera.setText(mensajes.get(estado, 'Estado no disponible'))
        self.mensaje_bandera.setStyleSheet(
            f'background:{fondo};color:{texto};border-radius:9px;padding:10px;font-weight:bold;')
        self.detalle_bandera.setText(f"Bandera: <span style='color:{color};font-weight:700'>{estado}</span>")
        self.detalle_aforo.setText(
            f'Aforo estimado según reservas: {aforo} personas'
        )
        self.detalle_viento.setText(f'Viento: {viento} km/h')
        self.detalle_luz.setText(f'Luz: {luz} lux')
        self.mapa_playa.actualizar_datos(bandera=estado)

    def actualizar_sombrillas(self, libres, reservadas, cerradas):
        self.libres.setText(f'Sombrillas libres: {libres}')
        self.reservadas.setText(f'Sombrillas reservadas: {reservadas}')
        self.cerradas.setText(f'Sombrillas cerradas: {cerradas}')
        self.libres.setStyleSheet('color:#16804A;font-weight:bold;background:transparent;')
        self.cerradas.setStyleSheet('color:#C62828;font-weight:bold;background:transparent;')

    def actualizar_alertas(self, total, ultima):
        self.total_alertas.setText(f'{total} alertas registradas')
        self.ultima_alerta.setText(f'Última alerta: {ultima}')

    def actualizar_farolas(self, estado):
        texto = str(estado).upper()
        self.estado_farolas.setText(f'Estado: {texto}')
        encendidas = texto in ('ENCENDIDAS', 'ENCENDIDA', 'ENCENDIDO', 'ON')
        color = '#16804A' if encendidas else '#607D8B'
        self.estado_farolas.setStyleSheet(f'color:{color};font-weight:bold;background:transparent;')
        self.icono_farola.cambiar_estado(encendidas)
        self.mapa_playa.actualizar_datos(farolas=texto)

    def actualizar_mapa_datos(self, sombrillas=None, plazas=None):
        """Opcional: pasar listas reales al mapa desde VentanaPrincipal."""
        self.mapa_playa.actualizar_datos(sombrillas=sombrillas, plazas=plazas)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        ancho = self.width()
        columnas = 2 if ancho < 980 else 4
        if columnas != self._columnas_metricas:
            self._columnas_metricas = columnas
            self._organizar_metricas(columnas)
        # En ventanas estrechas, el mapa pasa debajo en vez de desaparecer.
        horizontal = ancho >= 850
        if horizontal != self._mapa_visible:
            self._mapa_visible = horizontal
            self.grid_paneles.removeWidget(self.panel_mapa)
            self.grid_paneles.addWidget(self.panel_mapa, 0 if horizontal else 1,
                                        1 if horizontal else 0)
            self.grid_paneles.setColumnStretch(1, 1 if horizontal else 0)

    # CALCULAR AFORO ESTIMADO

    def calcular_aforo_estimado(self):

        from datetime import date

        # Cargar las reservas registradas
        reservas = self.repo.cargar("reservas") or []

        # Obtener fecha actual
        hoy = date.today().isoformat()

        aforo = 0

        # Recorrer todas las reservas
        for reserva in reservas:

            # Solo reservas de acceso
            if reserva.get("tipo") != "ACCESO":
                continue

            # Solo reservas para hoy
            if reserva.get("dia") != hoy:
                continue

            # Solo reservas pendientes o confirmadas
            if reserva.get("estado") not in (
                "CONFIRMADA",
                "PENDIENTE"
            ):
                continue

            # Sumar personas
            try:
                personas = int(reserva.get("personas", 0) or 0)

                if personas > 0:
                    aforo += personas

            except (ValueError, TypeError):
                pass

        return aforo