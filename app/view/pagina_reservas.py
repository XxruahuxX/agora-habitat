from PyQt6.QtCore import Qt, pyqtSignal, QVariantAnimation, QPropertyAnimation, QEasingCurve, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QBoxLayout, QGridLayout,
    QFrame, QScrollArea, QComboBox, QLineEdit, QGraphicsDropShadowEffect, QGraphicsOpacityEffect,
    QSizePolicy
)

from app.controller.reserva_controller import ReservaController


ACTIVAS = {'PENDIENTE', 'CONFIRMADA', 'ACTIVA'}
HISTORIAL = {'CANCELADA', 'FINALIZADA', 'COMPLETADA'}


class PaginaReservas(QWidget):
    """Consulta y filtrado de reservas. La cancelación la ejecuta VentanaPrincipal."""

    cancelar_solicitada = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName('paginaReservas')
        self.lista_reservas = []
        self.filtro_actual = 'Activas'
        self._animaciones = {}
        self._tarjetas_visibles = []
        self._columnas_actuales = None
        # Estados de cada tarjeta, independientes de la reconstrucción periódica.
        self._detalles_abiertos = set()
        self._confirmaciones_abiertas = set()
        self._solicitudes_enviadas = set()

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollReservas')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorReservas')
        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(28, 28, 28, 32)
        layout.setSpacing(20)

        layout.addWidget(self._label('ÁGORA HÁBITAT / RESERVAS', 'etiquetaSuperior'))
        self.titulo = self._label('Mis reservas', 'tituloPagina')
        layout.addWidget(self.titulo)
        layout.addWidget(self._label('Consulta, filtra y gestiona tus reservas de Ágora Hábitat.', 'descripcionPagina'))

        # Resumen general de datos proporcionados por el controlador.
        self.fila_estadisticas = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_estadisticas.setSpacing(12)
        self.estadisticas = {}
        for clave, titulo, color in (
            ('total', 'Reservas totales', '#08769B'),
            ('activas', 'Activas', '#1C8F73'),
            ('historial', 'Historial', '#8E6B45'),
            ('canceladas', 'Canceladas', '#B65B52')
        ):
            tarjeta = self._tarjeta('tarjetaEstadistica')
            interior = QVBoxLayout(tarjeta)
            interior.setSpacing(8)
            interior.setContentsMargins(18, 16, 18, 16)
            numero = self._label('0', 'valorEstadistica')
            numero.setStyleSheet(f'color:{color};font-size:29px;font-weight:bold;background:transparent;')
            interior.addWidget(numero)
            interior.addWidget(self._label(titulo, 'etiquetaEstadistica'))
            self.fila_estadisticas.addWidget(tarjeta, 1)
            self.estadisticas[clave] = numero
        layout.addLayout(self.fila_estadisticas)

        # Filtros: mantener filtro original por compatibilidad y añadir búsqueda/tipos.
        filtros_panel = self._tarjeta('panelFiltros')
        panel = QVBoxLayout(filtros_panel)
        panel.setContentsMargins(20, 18, 20, 18)
        panel.setSpacing(11)
        panel.addWidget(self._label('Encuentra tu reserva', 'tituloTarjeta'))
        self.fila_filtros = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.fila_filtros.setSpacing(12)
        self.filtro = QComboBox()
        self.filtro.addItems(['Activas', 'Historial', 'Todas'])
        self.filtro.setMinimumHeight(44)
        self.filtro_tipo = QComboBox()
        self.filtro_tipo.addItems(['Todos los tipos', 'Acceso', 'Sombrilla', 'Aparcamiento'])
        self.filtro_tipo.setMinimumHeight(44)
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText('Buscar ID, matrícula, fecha...')
        self.busqueda.setClearButtonEnabled(True)
        self.busqueda.setMinimumHeight(44)
        self.fila_filtros.addWidget(self.filtro, 1)
        self.fila_filtros.addWidget(self.filtro_tipo, 1)
        self.fila_filtros.addWidget(self.busqueda, 2)
        panel.addLayout(self.fila_filtros)
        layout.addWidget(filtros_panel)

        encabezado_lista = QHBoxLayout()
        encabezado_lista.addWidget(self._label('Tus reservas', 'tituloTarjeta'))
        encabezado_lista.addStretch()
        self.contador_visibles = self._label('0 resultados', 'descripcionPagina')
        encabezado_lista.addWidget(self.contador_visibles)
        layout.addLayout(encabezado_lista)

        # Avisos integrados, incluso si la tarjeta desaparece del filtro Activas.
        self.aviso_global = self._label('', 'avisoGlobal')
        self.aviso_global.hide()
        layout.addWidget(self.aviso_global)

        self.contenedor_tarjetas = QWidget()
        self.contenedor_tarjetas.setObjectName('contenedorTarjetas')
        self.layout_tarjetas = QGridLayout(self.contenedor_tarjetas)
        self.layout_tarjetas.setContentsMargins(0, 0, 0, 0)
        self.layout_tarjetas.setSpacing(14)
        layout.addWidget(self.contenedor_tarjetas)
        layout.addStretch()
        self.boton_volver = QPushButton('Volver al inicio')
        self.boton_volver.setObjectName('botonVolver')
        layout.addWidget(self.boton_volver, alignment=Qt.AlignmentFlag.AlignRight)

        # Compatibilidad con las conexiones anteriores de VentanaPrincipal.
        self.id_reserva = QLineEdit(self)
        self.id_reserva.hide()
        self.boton_cancelar = QPushButton(self)
        self.boton_cancelar.hide()

        self.filtro.currentTextChanged.connect(self.cambiar_filtro)
        self.filtro_tipo.currentTextChanged.connect(lambda _: self.mostrar_reservas())
        self.busqueda.textChanged.connect(lambda _: self.mostrar_reservas())
        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)
        self.setStyleSheet(ESTILOS)
        self.mostrar_reservas()
        QTimer.singleShot(0, self.actualizar_tamano_panel)

    def _label(self, texto, nombre):
        etiqueta = QLabel(texto)
        etiqueta.setObjectName(nombre)
        etiqueta.setWordWrap(True)
        return etiqueta

    def _tarjeta(self, nombre):
        frame = QFrame()
        frame.setObjectName(nombre)
        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(20)
        sombra.setOffset(0, 4)
        sombra.setColor(QColor(11, 42, 67, 17))
        frame.setGraphicsEffect(sombra)
        return frame

    def actualizar_reservas(self, reservas):
        entradas = list(reservas or [])
        # VentanaPrincipal puede llamar periódicamente con los MISMOS datos.
        # Si no hay cambios, no destruir la tarjeta ni cerrar sus desplegables.
        if entradas == self.lista_reservas:
            return
        estados_antes = {str(r.get('id')): str(r.get('estado', '')).upper()
                         for r in self.lista_reservas}
        estados_despues = {str(r.get('id')): str(r.get('estado', '')).upper()
                           for r in entradas}
        canceladas_confirmadas = [
            rid for rid in self._solicitudes_enviadas
            if estados_despues.get(rid) == 'CANCELADA'
            and estados_antes.get(rid) != 'CANCELADA'
        ]
        for rid in canceladas_confirmadas:
            self._solicitudes_enviadas.discard(rid)
            self._confirmaciones_abiertas.discard(rid)
        self.lista_reservas = entradas
        self._actualizar_estadisticas()
        self.mostrar_reservas()
        if canceladas_confirmadas:
            self._mostrar_aviso(
                '✓ Reserva cancelada correctamente: ' + ', '.join(canceladas_confirmadas),
                correcto=True)

    def _mostrar_aviso(self, texto, correcto=False):
        self.aviso_global.setText(texto)
        self.aviso_global.setProperty('correcto', correcto)
        fondo = '#E3F5ED' if correcto else '#E7F3F8'
        color = '#237A57' if correcto else '#08769B'
        self.aviso_global.setStyleSheet(
            f'background:{fondo};color:{color};border-radius:10px;'
            'padding:16px;font-size:14px;font-weight:bold;')
        self.aviso_global.show()
        # Aparece suavemente, sin abrir ventanas emergentes.
        animacion_anterior = self._animaciones.get('aviso')
        if animacion_anterior:
            animacion_anterior.stop()
        efecto = self.aviso_global.graphicsEffect()
        if not isinstance(efecto, QGraphicsOpacityEffect):
            efecto = QGraphicsOpacityEffect(self.aviso_global)
            self.aviso_global.setGraphicsEffect(efecto)
        efecto.setOpacity(0.2)
        animacion = QPropertyAnimation(efecto, b'opacity', self)
        animacion.setStartValue(0.2)
        animacion.setEndValue(1.0)
        animacion.setDuration(550)
        animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animaciones['aviso'] = animacion
        animacion.start()

    def _actualizar_estadisticas(self):
        estados = [str(r.get('estado', '')).upper() for r in self.lista_reservas]
        cantidades = {
            'total': len(estados),
            'activas': sum(e in ACTIVAS for e in estados),
            'historial': sum(e in HISTORIAL for e in estados),
            'canceladas': estados.count('CANCELADA')
        }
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

    def cambiar_filtro(self, filtro):
        self.filtro_actual = filtro
        self.mostrar_reservas()

    @staticmethod
    def _categoria(tipo):
        t = tipo.upper().replace('_', ' ')
        if 'APARCAMIENTO' in t or 'PARKING' in t:
            return 'Aparcamiento'
        if 'SOMBRILLA' in t:
            return 'Sombrilla'
        if 'ACCESO' in t or 'PLAYA' in t:
            return 'Acceso'
        return 'Otro'

    def _filtrar(self):
        texto = self.busqueda.text().strip().casefold()
        tipo_seleccionado = self.filtro_tipo.currentText()
        elegidas = []
        for reserva in self.lista_reservas:
            estado = str(reserva.get('estado', '')).upper()
            if self.filtro_actual == 'Activas' and estado not in ACTIVAS:
                continue
            if self.filtro_actual == 'Historial' and estado not in HISTORIAL:
                continue
            if tipo_seleccionado != 'Todos los tipos' and self._categoria(str(reserva.get('tipo', ''))) != tipo_seleccionado:
                continue
            contenido = ' '.join(str(v) for v in reserva.values()).casefold()
            if texto and texto not in contenido:
                continue
            elegidas.append(reserva)
        return elegidas

    def mostrar_reservas(self):
        # Reconstruir las tarjetas solo cuando cambian datos o filtros.
        while self.layout_tarjetas.count():
            elemento = self.layout_tarjetas.takeAt(0)
            if elemento.widget() is not None:
                elemento.widget().deleteLater()
        self._tarjetas_visibles = []
        reservas_filtradas = self._filtrar()
        n = len(reservas_filtradas)
        self.contador_visibles.setText(f'{n} reserva' if n == 1 else f'{n} reservas')
        if not reservas_filtradas:
            texto = ('Todavía no hay reservas registradas.' if not self.lista_reservas else
                     'No hay reservas que coincidan con los filtros.')
            mensaje = self._label(texto, 'sinReservas')
            mensaje.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._tarjetas_visibles.append(mensaje)
        else:
            for reserva in reservas_filtradas:
                self._tarjetas_visibles.append(self.crear_tarjeta(reserva))
        self._columnas_actuales = None
        self._organizar_tarjetas()

    def _organizar_tarjetas(self):
        if not hasattr(self, 'layout_tarjetas'):
            return
        ancho = self.scroll.viewport().width()
        columnas = 2 if ancho >= 1050 else 1
        if columnas == self._columnas_actuales:
            return
        self._columnas_actuales = columnas
        while self.layout_tarjetas.count():
            self.layout_tarjetas.takeAt(0)
        for indice, tarjeta in enumerate(self._tarjetas_visibles):
            self.layout_tarjetas.addWidget(tarjeta, indice // columnas, indice % columnas)
        self.layout_tarjetas.setColumnStretch(0, 1)
        self.layout_tarjetas.setColumnStretch(1, 1 if columnas == 2 else 0)

    def crear_tarjeta(self, reserva):
        tarjeta = self._tarjeta('tarjetaReserva')
        layout = QVBoxLayout(tarjeta)
        layout.setContentsMargins(19, 17, 19, 17)
        layout.setSpacing(10)
        reserva_id = str(reserva.get('id', '-'))
        tipo = str(reserva.get('tipo', '-'))
        fecha = str(reserva.get('dia', '-'))
        estado = str(reserva.get('estado', '-')).upper()
        categoria = self._categoria(tipo)
        encabezado = QHBoxLayout()
        iconos = {'Acceso': '☀', 'Sombrilla': '☂', 'Aparcamiento': '🚗'}
        encabezado.addWidget(self._label(f"{iconos.get(categoria, '▣')} {tipo.replace('_', ' ').title()}", 'tipoReserva'))
        encabezado.addStretch()
        fondos = {
            'CONFIRMADA': ('#E3F5ED', '#237A57'),
            'ACTIVA': ('#E3F5ED', '#237A57'),
            'PENDIENTE': ('#FFF4DD', '#8A5A12'),
            'CANCELADA': ('#FCE8E6', '#A93838'),
            'FINALIZADA': ('#EEF1F4', '#607D8B'),
            'COMPLETADA': ('#EEF1F4', '#607D8B')
        }
        fondo, color = fondos.get(estado, ('#EEF1F4', '#607D8B'))
        etiqueta_estado = self._label(estado, 'estadoReserva')
        etiqueta_estado.setStyleSheet(
            f'background:{fondo};color:{color};border-radius:8px;padding:8px 12px;font-weight:bold;')
        encabezado.addWidget(etiqueta_estado)
        layout.addLayout(encabezado)

        layout.addWidget(self._label(f'Fecha: {fecha}    ·    ID: {reserva_id}', 'datoReserva'))
        # Añadir únicamente los campos que contiene la reserva, sin inventar información.
        campos = (
            ('plaza_id', 'Plaza'), ('matricula', 'Matrícula'),
            ('sombrilla_id', 'Sombrilla'), ('personas', 'Personas'),
            ('hora', 'Hora'), ('hora_llegada', 'Hora de llegada')
        )
        for clave, titulo in campos:
            dato = reserva.get(clave)
            if dato is not None and dato != '':
                layout.addWidget(self._label(f'{titulo}: {dato}', 'datoReserva'))

        botones = QHBoxLayout()
        self_boton = QPushButton('Ver detalles')
        self_boton.setObjectName('botonDetalles')
        self_boton.setCheckable(True)
        extra = QFrame()
        extra.setObjectName('detalleOculto')
        detalle_layout = QVBoxLayout(extra)
        detalle_layout.setContentsMargins(12, 10, 12, 10)
        for clave, valor in reserva.items():
            detalle_layout.addWidget(self._label(f"{str(clave).replace('_', ' ').capitalize()}: {valor}", 'datoReserva'))
        extra.hide()
        self_boton.toggled.connect(lambda marcado, rid=reserva_id,
                                  cont=extra, btn=self_boton:
            self._cambiar_detalles(rid, marcado, cont, btn))
        if reserva_id in self._detalles_abiertos:
            self_boton.setChecked(True)
        botones.addWidget(self_boton)
        botones.addStretch()
        if estado in ACTIVAS and reserva.get('id') is not None:
            boton_cancelar = QPushButton('Cancelar reserva')
            boton_cancelar.setObjectName('botonCancelarTarjeta')
            botones.addWidget(boton_cancelar)
        layout.addLayout(botones)
        layout.addWidget(extra)

        if estado in ACTIVAS and reserva.get('id') is not None:
            # Confirmación DENTRO de la tarjeta, nunca una ventana emergente.
            confirmacion = QFrame()
            confirmacion.setObjectName('confirmacionInline')
            conf_layout = QVBoxLayout(confirmacion)
            conf_layout.setContentsMargins(15, 13, 15, 13)
            conf_layout.setSpacing(10)
            aviso = self._label(
                f'¿Solicitar la cancelación de la reserva {reserva_id}?',
                'tituloConfirmacion')
            conf_layout.addWidget(aviso)
            conf_layout.addWidget(self._label(
                'Esta acción enviará una solicitud de cancelación. Su resultado lo gestiona la aplicación.',
                'datoReserva'))
            asociadas = ReservaController.asociadas(reserva, self.lista_reservas)
            if asociadas:
                nombres = {'SOMBRILLA': 'Sombrilla', 'APARCAMIENTO': 'Aparcamiento'}
                lineas = '\n'.join(
                    f"  • {nombres[r['tipo']]} {r.get('sombrilla_id') or r.get('plaza_id')} ({r['id']})"
                    for r in asociadas)
                conf_layout.addWidget(self._label(
                    'También se cancelarán estas reservas del mismo día:\n' + lineas,
                    'avisoCascada'))
            acciones = QHBoxLayout()
            no_cancelar = QPushButton('Conservar reserva')
            no_cancelar.setObjectName('botonConservar')
            aceptar = QPushButton('Sí, cancelar')
            aceptar.setObjectName('botonCancelarTarjeta')
            acciones.addWidget(no_cancelar)
            acciones.addWidget(aceptar)
            conf_layout.addLayout(acciones)
            mensaje_envio = self._label('', 'datoReserva')
            mensaje_envio.hide()
            conf_layout.addWidget(mensaje_envio)
            confirmacion.setVisible(reserva_id in self._confirmaciones_abiertas)
            boton_cancelar.clicked.connect(
                lambda checked=False, rid=reserva_id, zona=confirmacion:
                    self._alternar_confirmacion(rid, zona))
            no_cancelar.clicked.connect(
                lambda checked=False, rid=reserva_id, zona=confirmacion:
                    self._cerrar_confirmacion(rid, zona))
            def enviar_cancelacion(checked=False, rid=reserva_id, btn=aceptar,
                                   mensaje=mensaje_envio):
                if rid in self._solicitudes_enviadas:
                    return
                self._solicitudes_enviadas.add(rid)
                btn.setEnabled(False)
                mensaje.setText('↻ Solicitud enviada. Comprobando resultado...')
                mensaje.show()
                self._mostrar_aviso(
                    f'↻ Cancelación solicitada para {rid}. Pendiente de respuesta.')
                self.cancelar_solicitada.emit(rid)
            aceptar.clicked.connect(enviar_cancelacion)
            if reserva_id in self._solicitudes_enviadas:
                aceptar.setEnabled(False)
                mensaje_envio.setText('↻ Solicitud enviada. Pendiente de respuesta.')
                mensaje_envio.show()
                confirmacion.show()
            layout.addWidget(confirmacion)
        return tarjeta

    def _cambiar_detalles(self, rid, abierto, contenedor, boton):
        if abierto:
            self._detalles_abiertos.add(rid)
        else:
            self._detalles_abiertos.discard(rid)
        contenedor.setVisible(abierto)
        boton.setText('Ocultar detalles' if abierto else 'Ver detalles')

    def _alternar_confirmacion(self, rid, contenedor):
        abierto = rid not in self._confirmaciones_abiertas
        if abierto:
            self._confirmaciones_abiertas.add(rid)
        else:
            self._confirmaciones_abiertas.discard(rid)
        contenedor.setVisible(abierto)

    def _cerrar_confirmacion(self, rid, contenedor):
        self._confirmaciones_abiertas.discard(rid)
        contenedor.hide()

    def actualizar_tamano_panel(self):
        if not hasattr(self, 'fila_filtros'):
            return
        ancho = self.scroll.viewport().width()
        self.fila_estadisticas.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 570 else QBoxLayout.Direction.LeftToRight)
        self.fila_filtros.setDirection(
            QBoxLayout.Direction.TopToBottom if ancho < 760 else QBoxLayout.Direction.LeftToRight)
        self._organizar_tarjetas()
        margen = 14 if ancho < 570 else 28
        self.contenedor.layout().setContentsMargins(margen, 25, margen, 30)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.actualizar_tamano_panel()


ESTILOS = '''
QWidget#paginaReservas, QWidget#contenedorReservas, QWidget#contenedorTarjetas {background:#FBF8F1;}
QScrollArea#scrollReservas {background:#FBF8F1;border:none;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#descripcionPagina {color:#607D8B;font-size:14px;background:transparent;}
QFrame#tarjetaEstadistica, QFrame#panelFiltros, QFrame#tarjetaReserva {background:white;border:1px solid #DDE8E9;border-radius:16px;}
QLabel#etiquetaEstadistica {color:#607D8B;font-size:13px;background:transparent;}
QLabel#tituloTarjeta {color:#0B2A43;font-size:19px;font-weight:bold;background:transparent;}
QLabel#tipoReserva {color:#08769B;font-size:18px;font-weight:bold;background:transparent;}
QLabel#datoReserva {color:#34495E;font-size:14px;background:transparent;}
QComboBox, QLineEdit {background:white;color:#0B2A43;border:1px solid #C8DDE5;border-radius:9px;padding:9px;font-size:14px;}
QComboBox QAbstractItemView {background:white;color:#0B2A43;selection-background-color:#08769B;selection-color:white;}
QLineEdit:focus, QComboBox:focus {border:2px solid #087F80;}
QFrame#detalleOculto {background:#F0F7F9;border:1px solid #DBEAF0;border-radius:10px;}
QPushButton#botonDetalles {background:#E7F3F8;color:#08769B;border:1px solid #B8D9E8;border-radius:9px;padding:10px 15px;font-weight:bold;}
QPushButton#botonDetalles:hover {background:#D3EAF3;}
QPushButton#botonCancelarTarjeta {background:#C84C4C;color:white;border:none;border-radius:9px;padding:10px 18px;font-weight:bold;}
QPushButton#botonCancelarTarjeta:hover {background:#A93838;}
QPushButton#botonVolver {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px 20px;font-weight:bold;}
QPushButton#botonVolver:hover {background:#E7F3F8;}
QLabel#avisoGlobal {background:#E3F5ED;color:#237A57;border-radius:10px;padding:16px;font-weight:bold;}
QFrame#confirmacionInline {background:#FFF5EF;border:1px solid #EFC9BA;border-radius:11px;}
QLabel#tituloConfirmacion {color:#8A4235;font-size:14px;font-weight:bold;background:transparent;}
QLabel#avisoCascada {color:#8A4235;background:#FBEAE5;border-radius:8px;padding:8px 10px;font-size:13px;}
QPushButton#botonConservar {background:white;color:#0B2A43;border:1px solid #B8D9E8;border-radius:9px;padding:10px 14px;font-weight:bold;}
QPushButton#botonConservar:hover {background:#E7F3F8;}
QPushButton#botonCancelarTarjeta:disabled {background:#B9C9CE;}
QLabel#sinReservas {color:#607D8B;font-size:16px;background:white;border:1px dashed #C8DDE5;border-radius:12px;padding:30px;}
'''
