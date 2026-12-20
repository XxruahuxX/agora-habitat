from datetime import datetime
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout,
    QGridLayout, QFrame, QScrollArea, QComboBox, QLineEdit,
    QGraphicsDropShadowEffect
)


ESTILOS = '''
QWidget#paginaNotificaciones, QWidget#contenedorNotificaciones, QWidget#contenedorTarjetas {background:#FBF8F1;}
QScrollArea#scrollNotificaciones {background:#FBF8F1;border:none;}
QFrame#tarjeta, QFrame#tarjetaNotificacion {background:white;border:1px solid #DDE8E9;border-radius:16px;}
QFrame#tarjetaNotificacion[leida="false"] {border:1px solid #8FCFD0;background:#F7FCFC;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#tituloTarjeta {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
QLabel#descripcionPagina {color:#607D8B;font-size:14px;background:transparent;}
QLabel#valorEstadistica {font-size:30px;font-weight:bold;background:transparent;}
QLabel#etiquetaEstadistica {color:#607D8B;font-size:13px;background:transparent;}
QLabel#tituloNotificacion {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
QLabel#mensajeNotificacion {color:#34495E;font-size:14px;background:transparent;}
QLabel#fechaNotificacion {color:#78909C;font-size:12px;background:transparent;}
QLabel#categoriaReserva {background:#E3F5ED;color:#237A57;border-radius:8px;padding:8px 12px;font-weight:bold;}
QLabel#categoriaAlerta {background:#FFF1E9;color:#A45A3A;border-radius:8px;padding:8px 12px;font-weight:bold;}
QLabel#categoriaInformacion {background:#E7F3F8;color:#08769B;border-radius:8px;padding:8px 12px;font-weight:bold;}
QLabel#estadoLeida {background:#E3F5ED;color:#237A57;border-radius:8px;padding:8px 12px;font-weight:bold;}
QLabel#estadoSinLeer {background:#E7F3F8;color:#08769B;border-radius:8px;padding:8px 12px;font-weight:bold;}
QComboBox, QLineEdit {background:white;color:#0B2A43;border:1px solid #C8DDE5;border-radius:9px;padding:9px;font-size:14px;}
QComboBox QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;selection-color:white;}
QComboBox:focus, QLineEdit:focus {border:2px solid #087F80;}
QPushButton#botonPrincipal {background:#087F80;color:white;border:none;border-radius:10px;padding:12px 18px;font-weight:bold;}
QPushButton#botonPrincipal:hover {background:#066A6B;}
QPushButton#botonLeida {background:#E7F3F8;color:#08769B;border:1px solid #B8D9E8;border-radius:9px;padding:10px 15px;font-weight:bold;}
QPushButton#botonLeida:hover {background:#D3EAF3;}
QPushButton#botonEliminar {background:#FCE8E6;color:#A93838;border:1px solid #F0C8C4;border-radius:9px;padding:10px 15px;font-weight:bold;}
QPushButton#botonEliminar:hover {background:#F5D2CE;}
QPushButton#botonSecundario {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px 20px;font-weight:bold;}
QPushButton#botonSecundario:hover {background:#E7F3F8;}
QPushButton:disabled {background:#EEF1F4;color:#9BAAB2;border-color:#DDE8E9;}
QLabel#sinNotificaciones {background:white;color:#607D8B;border:1px dashed #C8DDE5;border-radius:12px;padding:30px;font-size:15px;}
'''


class PaginaNotificaciones(QWidget):

    marcar_leida_solicitada = pyqtSignal(int)
    eliminar_solicitada = pyqtSignal(int)
    marcar_todas_solicitada = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaNotificaciones')
        self.lista_notificaciones = []
        self._animaciones = {}
        self._tarjetas_visibles = []
        self._columnas = None

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollNotificaciones')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorNotificaciones')
        contenido = QVBoxLayout(self.contenedor)
        contenido.setContentsMargins(28, 25, 28, 30)
        contenido.setSpacing(18)

        # CABECERA

        contenido.addWidget(self._label('ÁGORA HÁBITAT / NOTIFICACIONES', 'etiquetaSuperior'))
        self.titulo = self._label('Mis notificaciones', 'tituloPagina')
        contenido.addWidget(self.titulo)
        contenido.addWidget(self._label(
            'Mantente al día de tus reservas, avisos y novedades de la playa.',
            'descripcionPagina'
        ))

        # ESTADÍSTICAS

        self.fila_estadisticas = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_estadisticas.setSpacing(12)
        self.estadisticas = {}

        for clave, titulo, color in (
            ('total', 'Notificaciones totales', '#08769B'),
            ('sin_leer', 'Sin leer', '#C28B32'),
            ('leidas', 'Leídas', '#237A57')
        ):
            tarjeta, interior = self._tarjeta()
            valor = self._label('0', 'valorEstadistica')
            valor.setStyleSheet(f'color:{color};font-size:30px;font-weight:bold;background:transparent;')
            interior.addWidget(valor)
            interior.addWidget(self._label(titulo, 'etiquetaEstadistica'))
            self.fila_estadisticas.addWidget(tarjeta, 1)
            self.estadisticas[clave] = valor

        contenido.addLayout(self.fila_estadisticas)

        # FILTROS

        filtros_panel, filtros = self._tarjeta()
        filtros.addWidget(self._label('Encuentra tus notificaciones', 'tituloTarjeta'))

        self.fila_filtros = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_filtros.setSpacing(12)

        self.filtro = QComboBox()
        self.filtro.addItems(['Todas', 'Sin leer', 'Leídas'])
        self.filtro.setMinimumHeight(44)

        self.filtro_tipo = QComboBox()
        self.filtro_tipo.addItems(['Todas las categorías', 'Reservas', 'Alertas', 'Información'])
        self.filtro_tipo.setMinimumHeight(44)

        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText('Buscar notificaciones...')
        self.busqueda.setClearButtonEnabled(True)
        self.busqueda.setMinimumHeight(44)

        self.fila_filtros.addWidget(self.filtro, 1)
        self.fila_filtros.addWidget(self.filtro_tipo, 1)
        self.fila_filtros.addWidget(self.busqueda, 2)
        filtros.addLayout(self.fila_filtros)
        contenido.addWidget(filtros_panel)

        # LISTADO

        encabezado = QHBoxLayout()
        encabezado.addWidget(self._label('Tus notificaciones', 'tituloTarjeta'))
        encabezado.addStretch()

        self.contador = self._label('0 notificaciones', 'descripcionPagina')
        encabezado.addWidget(self.contador)
        contenido.addLayout(encabezado)

        # ACCIONES GENERALES

        self.boton_marcar_todas = QPushButton('✓ Marcar todas como leídas')
        self.boton_marcar_todas.setObjectName('botonPrincipal')
        self.boton_marcar_todas.setMinimumHeight(44)
        self.boton_marcar_todas.setEnabled(False)
        contenido.addWidget(self.boton_marcar_todas, alignment=Qt.AlignmentFlag.AlignRight)

        # CONTENEDOR DE TARJETAS

        self.contenedor_tarjetas = QWidget()
        self.contenedor_tarjetas.setObjectName('contenedorTarjetas')

        self.layout_tarjetas = QGridLayout(self.contenedor_tarjetas)
        self.layout_tarjetas.setContentsMargins(0, 0, 0, 0)
        self.layout_tarjetas.setSpacing(14)
        contenido.addWidget(self.contenedor_tarjetas)
        contenido.addStretch()

        # VOLVER

        self.boton_volver = QPushButton('Volver al inicio')
        self.boton_volver.setObjectName('botonSecundario')
        contenido.addWidget(self.boton_volver, alignment=Qt.AlignmentFlag.AlignRight)

        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        self.setStyleSheet(ESTILOS)

        # CONEXIONES

        self.filtro.currentTextChanged.connect(lambda _: self.mostrar_notificaciones())
        self.filtro_tipo.currentTextChanged.connect(lambda _: self.mostrar_notificaciones())
        self.busqueda.textChanged.connect(lambda _: self.mostrar_notificaciones())
        self.boton_marcar_todas.clicked.connect(self.marcar_todas_solicitada.emit)

        self.mostrar_notificaciones()
        QTimer.singleShot(0, self.actualizar_tamano_panel)

    def _label(self, texto, nombre):
        etiqueta = QLabel(str(texto))
        etiqueta.setObjectName(nombre)
        etiqueta.setWordWrap(True)
        return etiqueta

    def _tarjeta(self, nombre='tarjeta'):
        frame = QFrame()
        frame.setObjectName(nombre)

        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(22)
        sombra.setOffset(0, 5)
        sombra.setColor(QColor(11, 42, 67, 18))
        frame.setGraphicsEffect(sombra)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)
        return frame, layout

    # ACTUALIZAR NOTIFICACIONES

    def actualizar_notificaciones(self, notificaciones):
        entradas = list(notificaciones or [])

        if entradas == self.lista_notificaciones:
            return

        self.lista_notificaciones = entradas
        self._actualizar_estadisticas()
        self.mostrar_notificaciones()

    # ESTADÍSTICAS ANIMADAS

    def _actualizar_estadisticas(self):
        total = len(self.lista_notificaciones)
        sin_leer = sum(not n.get('leida', False) for n in self.lista_notificaciones)
        cantidades = {'total': total, 'sin_leer': sin_leer, 'leidas': total - sin_leer}

        for clave, destino in cantidades.items():
            etiqueta = self.estadisticas[clave]
            anterior = self._animaciones.get(clave)

            if anterior:
                anterior.stop()

            inicio = int(etiqueta.text()) if etiqueta.text().isdigit() else 0
            animacion = QVariantAnimation(self)
            animacion.setStartValue(inicio)
            animacion.setEndValue(destino)
            animacion.setDuration(550)
            animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
            animacion.valueChanged.connect(lambda valor, lbl=etiqueta: lbl.setText(str(int(valor))))
            animacion.finished.connect(lambda lbl=etiqueta, valor=destino: lbl.setText(str(valor)))
            self._animaciones[clave] = animacion
            animacion.start()

        self.boton_marcar_todas.setEnabled(sin_leer > 0)

    # CATEGORÍAS

    @staticmethod
    def _categoria(notificacion):
        tipo = str(notificacion.get('tipo', '')).upper()
        mensaje = str(notificacion.get('mensaje', '')).lower()

        if any(p in tipo for p in ('RESERVA', 'ACCESO', 'SOMBRILLA', 'APARCAMIENTO')):
            return 'Reservas'
        if any(p in tipo for p in ('ALERTA', 'ADVERTENCIA', 'PELIGRO')):
            return 'Alertas'
        if any(p in tipo for p in ('INFORMACION', 'INFO')):
            return 'Información'

        if any(p in mensaje for p in ('reserva', 'aparcamiento')):
            return 'Reservas'
        if any(p in mensaje for p in ('alerta', 'peligro', 'viento', 'bandera roja')):
            return 'Alertas'
        return 'Información'

    # FILTRAR NOTIFICACIONES

    def _filtrar(self):
        texto = self.busqueda.text().strip().casefold()
        estado = self.filtro.currentText()
        categoria = self.filtro_tipo.currentText()
        elegidas = []

        for notificacion in self.lista_notificaciones:
            leida = notificacion.get('leida', False)
            tipo = self._categoria(notificacion)

            if estado == 'Sin leer' and leida:
                continue
            if estado == 'Leídas' and not leida:
                continue
            if categoria != 'Todas las categorías' and tipo != categoria:
                continue

            contenido = ' '.join([
                str(notificacion.get('titulo', '')),
                str(notificacion.get('mensaje', '')),
                str(notificacion.get('fecha', '')),
                tipo
            ]).casefold()

            if texto and texto not in contenido:
                continue

            elegidas.append(notificacion)

        return sorted(elegidas, key=lambda n: str(n.get('fecha', '')), reverse=True)

    # MOSTRAR NOTIFICACIONES

    def mostrar_notificaciones(self):
        while self.layout_tarjetas.count():
            item = self.layout_tarjetas.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()

        self._tarjetas_visibles = []
        notificaciones = self._filtrar()
        total = len(notificaciones)

        self.contador.setText(f'{total} notificación' if total == 1 else f'{total} notificaciones')

        if not notificaciones:
            texto = ('Todavía no tienes notificaciones.' if not self.lista_notificaciones
                     else 'No hay notificaciones que coincidan con los filtros.')
            mensaje = self._label(texto, 'sinNotificaciones')
            mensaje.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._tarjetas_visibles.append(mensaje)
        else:
            for notificacion in notificaciones:
                self._tarjetas_visibles.append(self.crear_tarjeta(notificacion))

        self._columnas = None
        self._organizar_tarjetas()

    # TARJETAS ADAPTABLES

    def _organizar_tarjetas(self):
        if not hasattr(self, 'layout_tarjetas'):
            return

        ancho = self.scroll.viewport().width()
        columnas = 2 if ancho >= 1050 else 1

        if columnas == self._columnas:
            return

        self._columnas = columnas

        while self.layout_tarjetas.count():
            self.layout_tarjetas.takeAt(0)

        for indice, tarjeta in enumerate(self._tarjetas_visibles):
            self.layout_tarjetas.addWidget(tarjeta, indice // columnas, indice % columnas)

        self.layout_tarjetas.setColumnStretch(0, 1)
        self.layout_tarjetas.setColumnStretch(1, 1 if columnas == 2 else 0)

    # CREAR TARJETA

    def crear_tarjeta(self, notificacion):
        tarjeta, layout = self._tarjeta('tarjetaNotificacion')
        leida = bool(notificacion.get('leida', False))
        categoria = self._categoria(notificacion)
        indice = notificacion.get('_indice_repo')

        tarjeta.setProperty('leida', 'true' if leida else 'false')

        # CABECERA

        encabezado = QHBoxLayout()

        categorias = {
            'Reservas': ('☀ Reservas', 'categoriaReserva'),
            'Alertas': ('⚠ Alertas', 'categoriaAlerta'),
            'Información': ('● Información', 'categoriaInformacion')
        }

        texto_categoria, estilo_categoria = categorias[categoria]
        encabezado.addWidget(self._label(texto_categoria, estilo_categoria))
        encabezado.addStretch()

        estado = self._label('✓ Leída' if leida else '● Sin leer',
                             'estadoLeida' if leida else 'estadoSinLeer')
        encabezado.addWidget(estado)
        layout.addLayout(encabezado)

        # TÍTULO Y MENSAJE

        titulos = {
            'Reservas': 'Actualización de reserva',
            'Alertas': 'Aviso importante',
            'Información': 'Notificación'
        }

        titulo = notificacion.get('titulo') or titulos[categoria]
        layout.addWidget(self._label(titulo, 'tituloNotificacion'))
        layout.addWidget(self._label(notificacion.get('mensaje', ''), 'mensajeNotificacion'))

        # FECHA

        fecha_texto = str(notificacion.get('fecha', ''))

        try:
            fecha_objeto = datetime.fromisoformat(fecha_texto.replace('Z', '+00:00'))
            fecha_texto = fecha_objeto.strftime('%d/%m/%Y · %H:%M')
        except (ValueError, TypeError):
            pass

        layout.addWidget(self._label(f'◷ {fecha_texto}', 'fechaNotificacion'))

        # ACCIONES

        acciones = QHBoxLayout()

        if not leida and indice is not None:
            boton_leida = QPushButton('✓ Marcar como leída')
            boton_leida.setObjectName('botonLeida')
            boton_leida.clicked.connect(
                lambda checked=False, i=indice: self.marcar_leida_solicitada.emit(i)
            )
            acciones.addWidget(boton_leida)

        acciones.addStretch()

        if indice is not None:
            boton_eliminar = QPushButton('Eliminar')
            boton_eliminar.setObjectName('botonEliminar')
            boton_eliminar.clicked.connect(
                lambda checked=False, i=indice: self.eliminar_solicitada.emit(i)
            )
            acciones.addWidget(boton_eliminar)

        layout.addLayout(acciones)
        return tarjeta

    # DISEÑO ADAPTABLE

    def actualizar_tamano_panel(self):
        ancho = self.scroll.viewport().width()

        self.fila_estadisticas.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 570
            else QBoxLayout.Direction.LeftToRight
        )

        self.fila_filtros.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 760
            else QBoxLayout.Direction.LeftToRight
        )

        self._organizar_tarjetas()

        margen = 14 if ancho < 570 else 28
        self.contenedor.layout().setContentsMargins(margen, 25, margen, 30)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'fila_filtros'):
            self.actualizar_tamano_panel()