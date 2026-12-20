import math

from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import (
    QColor, QPainter, QPainterPath, QPen, QLinearGradient
)
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QLineEdit, QVBoxLayout,
    QHBoxLayout, QBoxLayout, QGridLayout, QFrame,
    QScrollArea, QGraphicsDropShadowEffect, QSizePolicy
)


ESTILOS = '''
QWidget#paginaPerfil, QWidget#contenedorPerfil {background:#FBF8F1;}
QScrollArea#scrollPerfil {background:#FBF8F1;border:none;}
QFrame#tarjetaPerfil {background:white;border:1px solid #DDE8E9;border-radius:18px;}
QFrame#avatar {background:#E7F3F8;border:2px solid #B8D9E8;border-radius:40px;}
QLabel#iniciales {color:#08769B;font-size:27px;font-weight:bold;background:transparent;}
QLabel#etiquetaSuperior {color:#087F80;font-size:12px;font-weight:bold;background:transparent;}
QLabel#tituloPagina {color:#0B2A43;font-size:30px;font-weight:bold;background:transparent;}
QLabel#tituloTarjeta {color:#0B2A43;font-size:20px;font-weight:bold;background:transparent;}
QLabel#nombreUsuario {color:#0B2A43;font-size:24px;font-weight:bold;background:transparent;}
QLabel#correoUsuario {color:#607D8B;font-size:14px;background:transparent;}
QLabel#descripcionPagina {color:#607D8B;font-size:14px;background:transparent;}
QLabel#labelCampo {color:#34495E;font-size:13px;font-weight:bold;background:transparent;}
QLabel#estadoCuenta {background:#E3F5ED;color:#237A57;border-radius:9px;padding:8px 13px;font-weight:bold;}
QLabel#avisoEdicion {background:#E7F3F8;color:#08769B;border-radius:9px;padding:12px;font-size:13px;}
QLabel#avisoSeguridad {background:#F0F7F9;color:#34495E;border-radius:9px;padding:12px;font-size:13px;}
QWidget#grupoCampo, QWidget#panelContrasena {background:transparent;}
QLineEdit {background:white;color:#0B2A43;border:1px solid #C8DDE5;border-radius:9px;padding:10px;font-size:14px;}
QLineEdit:read-only {background:#F5F8F9;color:#34495E;border:1px solid #E0E8EB;}
QLineEdit:focus {border:2px solid #087F80;}
QPushButton#botonPrincipal {background:#087F80;color:white;border:none;border-radius:10px;padding:12px 18px;font-weight:bold;}
QPushButton#botonPrincipal:hover {background:#066A6B;}
QPushButton#botonSecundario {background:white;color:#08769B;border:1px solid #08769B;border-radius:10px;padding:12px 18px;font-weight:bold;}
QPushButton#botonSecundario:hover {background:#E7F3F8;}
QPushButton#botonMostrar {background:#E7F3F8;color:#08769B;border:1px solid #B8D9E8;border-radius:9px;padding:10px;font-weight:bold;}
QPushButton#botonMostrar:hover {background:#D3EAF3;}
QPushButton:disabled {background:#B8C9D0;color:white;}
'''


# PAISAJE MARINO ANIMADO

class PaisajeMarino(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName('paisajeMarino')
        self.setFixedHeight(190)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.fase = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animar)
        self.timer.start(40)

    def animar(self):
        if self.isVisible():
            self.fase += 0.025
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        ancho = self.width()
        alto = self.height()

        if ancho <= 0 or alto <= 0:
            p.end()
            return

        # ESQUINAS REDONDEADAS

        recorte = QPainterPath()
        recorte.addRoundedRect(
            QRectF(0, 0, ancho, alto), 18, 18
        )
        p.setClipPath(recorte)

        # CIELO

        cielo = QLinearGradient(0, 0, 0, alto)
        cielo.setColorAt(0, QColor('#EAF8FA'))
        cielo.setColorAt(1, QColor('#C9EDF0'))

        p.fillRect(
            QRectF(0, 0, ancho, alto), cielo
        )

        # SOL ANIMADO

        movimiento = math.sin(self.fase * 0.5) * 3

        sol_x = ancho * 0.83
        sol_y = 48 + movimiento

        p.setPen(Qt.PenStyle.NoPen)

        p.setBrush(QColor(255, 218, 145, 55))
        p.drawEllipse(
            QRectF(sol_x - 43, sol_y - 43, 86, 86)
        )

        p.setBrush(QColor('#FFD88E'))
        p.drawEllipse(
            QRectF(sol_x - 25, sol_y - 25, 50, 50)
        )

        # OLAS ANIMADAS

        olas = [
            (98, '#B1E3E8', 0.6, 7),
            (116, '#79CCD6', 0.9, 9),
            (139, '#36A9BC', 1.2, 8),
            (160, '#087F80', 1.5, 6)
        ]

        for base, color, velocidad, amplitud in olas:
            ruta = QPainterPath()

            inicio = base + amplitud * math.sin(
                self.fase * velocidad
            )
            ruta.moveTo(0, inicio)

            for x in range(0, ancho + 5, 5):
                y = base + amplitud * math.sin(
                    x / 65 + self.fase * velocidad
                )
                ruta.lineTo(x, y)

            ruta.lineTo(ancho, alto)
            ruta.lineTo(0, alto)
            ruta.closeSubpath()

            p.setBrush(QColor(color))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawPath(ruta)

        # ESPUMA

        p.setPen(QPen(QColor(255, 255, 255, 120), 2))

        for i in range(9):
            x = (i * 170 + 35) % max(ancho, 1)
            y = 148 + (i % 3) * 12 + math.sin(
                self.fase + i
            ) * 3

            p.drawLine(
                int(x), int(y),
                int(min(x + 28, ancho)), int(y)
            )

        # TEXTO

        p.setPen(QColor('#0B2A43'))

        fuente = p.font()
        fuente.setPointSize(17 if ancho >= 550 else 12)
        fuente.setBold(True)
        p.setFont(fuente)

        p.drawText(
            QRectF(25, 22, ancho * 0.68, 42),
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignVCenter,
            'Un espacio para disfrutar'
        )

        fuente.setPointSize(10 if ancho >= 550 else 8)
        fuente.setBold(False)
        p.setFont(fuente)
        p.setPen(QColor('#477786'))

        p.drawText(
            QRectF(25, 64, ancho * 0.68, 34),
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignVCenter |
            Qt.TextFlag.TextWordWrap,
            'Ágora Hábitat · Tu espacio junto al mar'
        )

        p.end()


# PÁGINA PERFIL

class PaginaPerfil(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName('paginaPerfil')
        self.datos_usuario = {}
        self._disposicion = None
        self._columnas_campos = None
        self._grupos_campos = []

        # LAYOUT PRINCIPAL

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setObjectName('scrollPerfil')
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName('contenedorPerfil')

        contenido = QVBoxLayout(self.contenedor)
        contenido.setContentsMargins(28, 25, 28, 30)
        contenido.setSpacing(18)

        # CABECERA

        contenido.addWidget(
            self._label(
                'ÁGORA HÁBITAT / MI CUENTA',
                'etiquetaSuperior'
            )
        )

        self.titulo = self._label(
            'Mi perfil', 'tituloPagina'
        )
        contenido.addWidget(self.titulo)

        contenido.addWidget(self._label(
            'Consulta y administra tu información personal y la seguridad de tu cuenta.',
            'descripcionPagina'
        ))

        # TARJETA DE IDENTIDAD

        tarjeta_identidad, identidad = self._tarjeta()

        self.fila_identidad = QBoxLayout(
            QBoxLayout.Direction.LeftToRight
        )
        self.fila_identidad.setSpacing(20)

        self.avatar = QFrame()
        self.avatar.setObjectName('avatar')
        self.avatar.setFixedSize(80, 80)

        avatar_layout = QVBoxLayout(self.avatar)
        avatar_layout.setContentsMargins(0, 0, 0, 0)

        self.iniciales = self._label('US', 'iniciales')
        self.iniciales.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar_layout.addWidget(self.iniciales)

        self.fila_identidad.addWidget(self.avatar)

        datos_identidad = QVBoxLayout()
        datos_identidad.setSpacing(5)

        self.nombre_usuario = self._label(
            'Usuario', 'nombreUsuario'
        )
        self.correo_usuario = self._label(
            '', 'correoUsuario'
        )
        self.estado_cuenta = self._label(
            '', 'estadoCuenta'
        )
        self.estado_cuenta.hide()

        datos_identidad.addWidget(self.nombre_usuario)
        datos_identidad.addWidget(self.correo_usuario)
        datos_identidad.addWidget(
            self.estado_cuenta,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        self.fila_identidad.addLayout(datos_identidad, 1)
        identidad.addLayout(self.fila_identidad)
        contenido.addWidget(tarjeta_identidad)

        # ZONA PRINCIPAL

        self.zona_contenido = QBoxLayout(
            QBoxLayout.Direction.LeftToRight
        )
        self.zona_contenido.setSpacing(18)

        # INFORMACIÓN PERSONAL

        self.panel_datos, datos = self._tarjeta()

        datos.addWidget(self._label(
            'Información personal', 'tituloTarjeta'
        ))

        datos.addWidget(self._label(
            'Estos son los datos asociados a tu cuenta de Ágora Hábitat.',
            'descripcionPagina'
        ))

        self.aviso_edicion = self._label(
            'Estás editando tu perfil. Revisa los datos antes de guardar.',
            'avisoEdicion'
        )
        self.aviso_edicion.hide()
        datos.addWidget(self.aviso_edicion)

        # CAMPOS DEL FORMULARIO

        self.nombre = self._campo('Nombre')
        self.apellidos = self._campo('Apellidos')
        self.dni = self._campo('DNI')
        self.correo = self._campo('Correo electrónico')
        self.telefono = self._campo('Teléfono')
        self.matricula = self._campo('Matrícula')

        self.matricula.setPlaceholderText(
            'Sin matrícula registrada'
        )

        self.campos_perfil = [
            self.nombre, self.apellidos, self.correo,
            self.telefono, self.matricula
        ]

        for campo in self.campos_perfil:
            campo.setReadOnly(True)

        self.dni.setReadOnly(True)

        self.campos = [
            ('Nombre', self.nombre),
            ('Apellidos', self.apellidos),
            ('DNI', self.dni),
            ('Correo electrónico', self.correo),
            ('Teléfono', self.telefono),
            ('Matrícula', self.matricula)
        ]

        self.grid_datos = QGridLayout()
        self.grid_datos.setHorizontalSpacing(14)
        self.grid_datos.setVerticalSpacing(16)
        self.grid_datos.setContentsMargins(0, 0, 0, 0)

        # CREAR GRUPOS UNA SOLA VEZ

        for titulo, campo in self.campos:
            grupo = QWidget()
            grupo.setObjectName('grupoCampo')

            grupo_layout = QVBoxLayout(grupo)
            grupo_layout.setContentsMargins(0, 0, 0, 0)
            grupo_layout.setSpacing(7)

            grupo_layout.addWidget(
                self._label(titulo, 'labelCampo')
            )
            grupo_layout.addWidget(campo)

            self._grupos_campos.append(grupo)

        datos.addLayout(self.grid_datos)

        # BOTONES DE EDICIÓN

        botones_edicion = QHBoxLayout()
        botones_edicion.setSpacing(10)
        botones_edicion.addStretch()

        self.boton_editar = QPushButton('Editar perfil')
        self.boton_editar.setObjectName('botonPrincipal')

        self.boton_guardar = QPushButton('Guardar cambios')
        self.boton_guardar.setObjectName('botonPrincipal')

        self.boton_cancelar = QPushButton('Cancelar')
        self.boton_cancelar.setObjectName('botonSecundario')

        self.boton_guardar.hide()
        self.boton_cancelar.hide()

        botones_edicion.addWidget(self.boton_cancelar)
        botones_edicion.addWidget(self.boton_editar)
        botones_edicion.addWidget(self.boton_guardar)

        datos.addLayout(botones_edicion)
        datos.addStretch()

        # SEGURIDAD DE LA CUENTA

        self.panel_seguridad, seguridad = self._tarjeta()

        seguridad.addWidget(self._label(
            'Seguridad de la cuenta',
            'tituloTarjeta'
        ))

        seguridad.addWidget(self._label(
            'Protege tu cuenta manteniendo una contraseña segura y actualizada.',
            'descripcionPagina'
        ))

        seguridad.addWidget(self._label(
            'Tu contraseña es privada. Nunca la compartas con otras personas.',
            'avisoSeguridad'
        ))

        self.boton_cambiar_contrasena = QPushButton(
            'Cambiar contraseña'
        )
        self.boton_cambiar_contrasena.setObjectName(
            'botonSecundario'
        )

        seguridad.addWidget(
            self.boton_cambiar_contrasena,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        # FORMULARIO DE CONTRASEÑA

        self.panel_contrasena = QWidget()
        self.panel_contrasena.setObjectName('panelContrasena')

        formulario_contrasena = QVBoxLayout(
            self.panel_contrasena
        )
        formulario_contrasena.setContentsMargins(0, 12, 0, 0)
        formulario_contrasena.setSpacing(12)

        self.contrasena_actual = self._campo(
            'Contraseña actual', True
        )
        self.nueva_contrasena = self._campo(
            'Nueva contraseña', True
        )
        self.repetir_contrasena = self._campo(
            'Repetir contraseña', True
        )

        self.campos_contrasena = [
            ('Contraseña actual', self.contrasena_actual),
            ('Nueva contraseña', self.nueva_contrasena),
            ('Confirmar contraseña', self.repetir_contrasena)
        ]

        self.botones_mostrar = []

        for titulo, campo in self.campos_contrasena:
            formulario_contrasena.addWidget(
                self._label(titulo, 'labelCampo')
            )

            fila = QHBoxLayout()
            fila.setSpacing(8)
            fila.addWidget(campo, 1)

            boton_mostrar = QPushButton('Mostrar')
            boton_mostrar.setObjectName('botonMostrar')
            boton_mostrar.setCheckable(True)

            boton_mostrar.toggled.connect(
                lambda marcado, c=campo, b=boton_mostrar:
                self._mostrar_contrasena(c, b, marcado)
            )

            self.botones_mostrar.append(boton_mostrar)
            fila.addWidget(boton_mostrar)
            formulario_contrasena.addLayout(fila)

        # BOTONES DE CONTRASEÑA

        botones_contrasena = QHBoxLayout()
        botones_contrasena.setSpacing(10)
        botones_contrasena.addStretch()

        self.boton_cancelar_contrasena = QPushButton(
            'Cancelar'
        )
        self.boton_cancelar_contrasena.setObjectName(
            'botonSecundario'
        )

        self.boton_guardar_contrasena = QPushButton(
            'Actualizar contraseña'
        )
        self.boton_guardar_contrasena.setObjectName(
            'botonPrincipal'
        )

        botones_contrasena.addWidget(
            self.boton_cancelar_contrasena
        )
        botones_contrasena.addWidget(
            self.boton_guardar_contrasena
        )

        formulario_contrasena.addLayout(botones_contrasena)

        self.panel_contrasena.hide()
        seguridad.addWidget(self.panel_contrasena)
        seguridad.addStretch()

        # AÑADIR PANELES

        self.zona_contenido.addWidget(self.panel_datos, 3)
        self.zona_contenido.addWidget(self.panel_seguridad, 2)
        contenido.addLayout(self.zona_contenido)

        # PAISAJE MARINO ANIMADO

        self.banner_marino = PaisajeMarino()

        sombra_marina = QGraphicsDropShadowEffect(
            self.banner_marino
        )
        sombra_marina.setBlurRadius(20)
        sombra_marina.setOffset(0, 4)
        sombra_marina.setColor(QColor(11, 42, 67, 18))

        self.banner_marino.setGraphicsEffect(sombra_marina)
        contenido.addWidget(self.banner_marino)

        # VOLVER AL INICIO

        self.boton_volver = QPushButton(
            'Volver al inicio'
        )
        self.boton_volver.setObjectName('botonSecundario')

        contenido.addWidget(
            self.boton_volver,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        contenido.addStretch()

        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)

        self.setStyleSheet(ESTILOS)

        # CONEXIONES

        self.boton_editar.clicked.connect(
            self.activar_edicion
        )
        self.boton_cancelar.clicked.connect(
            self.cancelar_edicion
        )
        self.boton_cambiar_contrasena.clicked.connect(
            self.mostrar_cambio_contrasena
        )
        self.boton_cancelar_contrasena.clicked.connect(
            self.ocultar_cambio_contrasena
        )

        self._organizar_campos()
        QTimer.singleShot(0, self.actualizar_tamano_panel)

    # ELEMENTOS REUTILIZABLES

    def _label(self, texto, nombre):
        etiqueta = QLabel(str(texto))
        etiqueta.setObjectName(nombre)
        etiqueta.setWordWrap(True)
        return etiqueta

    def _campo(self, placeholder, contrasena=False):
        campo = QLineEdit()
        campo.setPlaceholderText(placeholder)
        campo.setMinimumHeight(46)

        if contrasena:
            campo.setEchoMode(QLineEdit.EchoMode.Password)

        return campo

    def _tarjeta(self):
        frame = QFrame()
        frame.setObjectName('tarjetaPerfil')

        sombra = QGraphicsDropShadowEffect(frame)
        sombra.setBlurRadius(22)
        sombra.setOffset(0, 5)
        sombra.setColor(QColor(11, 42, 67, 18))
        frame.setGraphicsEffect(sombra)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(15)

        return frame, layout

    # ACTUALIZAR USUARIO

    def actualizar_usuario(self, usuario):
        self.datos_usuario = usuario.copy()

        self.nombre.setText(str(usuario.get('nombre') or ''))
        self.apellidos.setText(str(usuario.get('apellidos') or ''))
        self.dni.setText(str(usuario.get('dni') or ''))
        self.correo.setText(str(usuario.get('correo') or ''))
        self.telefono.setText(str(usuario.get('telefono') or ''))
        self.matricula.setText(str(usuario.get('matricula') or ''))

        nombre = str(usuario.get('nombre') or '').strip()
        apellidos = str(usuario.get('apellidos') or '').strip()

        self.nombre_usuario.setText(
            f'{nombre} {apellidos}'.strip() or 'Usuario'
        )
        self.correo_usuario.setText(
            str(usuario.get('correo') or '')
        )

        iniciales = (nombre[:1] + apellidos[:1]).upper() or 'US'
        self.iniciales.setText(iniciales)

        estado = str(usuario.get('estado') or '').upper()

        if estado == 'ACTIVO':
            self.estado_cuenta.setText('✓ Cuenta activa')
            self.estado_cuenta.show()
        else:
            self.estado_cuenta.hide()

        self.cancelar_edicion()
        self.ocultar_cambio_contrasena()

    # EDICIÓN DEL PERFIL

    def activar_edicion(self):
        for campo in self.campos_perfil:
            campo.setReadOnly(False)

        self.boton_editar.hide()
        self.boton_guardar.show()
        self.boton_cancelar.show()
        self.aviso_edicion.show()
        self.nombre.setFocus()

    def cancelar_edicion(self):
        usuario = self.datos_usuario

        self.nombre.setText(str(usuario.get('nombre') or ''))
        self.apellidos.setText(str(usuario.get('apellidos') or ''))
        self.correo.setText(str(usuario.get('correo') or ''))
        self.telefono.setText(str(usuario.get('telefono') or ''))
        self.matricula.setText(str(usuario.get('matricula') or ''))

        for campo in self.campos_perfil:
            campo.setReadOnly(True)

        self.boton_guardar.hide()
        self.boton_cancelar.hide()
        self.boton_editar.show()
        self.aviso_edicion.hide()

    # CAMBIO DE CONTRASEÑA

    def mostrar_cambio_contrasena(self):
        self.panel_contrasena.show()
        self.boton_cambiar_contrasena.hide()
        self.contrasena_actual.setFocus()

    def ocultar_cambio_contrasena(self):
        for boton in self.botones_mostrar:
            boton.setChecked(False)

        for _, campo in self.campos_contrasena:
            campo.clear()
            campo.setEchoMode(QLineEdit.EchoMode.Password)

        self.panel_contrasena.hide()
        self.boton_cambiar_contrasena.show()

    def _mostrar_contrasena(self, campo, boton, marcado):
        campo.setEchoMode(
            QLineEdit.EchoMode.Normal
            if marcado else QLineEdit.EchoMode.Password
        )
        boton.setText('Ocultar' if marcado else 'Mostrar')

    # ORGANIZAR CAMPOS

    def _organizar_campos(self):
        if not hasattr(self, 'grid_datos'):
            return

        ancho = self.scroll.viewport().width()
        columnas = 2 if ancho >= 1050 else 1

        if columnas == self._columnas_campos:
            return

        self._columnas_campos = columnas

        while self.grid_datos.count():
            item = self.grid_datos.takeAt(0)
            if item.widget():
                item.widget().hide()

        for indice, grupo in enumerate(self._grupos_campos):
            self.grid_datos.addWidget(
                grupo,
                indice // columnas,
                indice % columnas
            )
            grupo.show()

        self.grid_datos.setColumnStretch(0, 1)
        self.grid_datos.setColumnStretch(
            1, 1 if columnas == 2 else 0
        )

    # DISEÑO ADAPTABLE

    def actualizar_tamano_panel(self):
        if not hasattr(self, 'zona_contenido'):
            return

        ancho = self.scroll.viewport().width()
        nueva_disposicion = (
            'vertical' if ancho < 1050 else 'horizontal'
        )

        if nueva_disposicion != self._disposicion:
            self.zona_contenido.setDirection(
                QBoxLayout.Direction.TopToBottom
                if nueva_disposicion == 'vertical'
                else QBoxLayout.Direction.LeftToRight
            )
            self._disposicion = nueva_disposicion

        self._organizar_campos()

        self.fila_identidad.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 490 else QBoxLayout.Direction.LeftToRight
        )

        margen = 14 if ancho < 570 else 28
        self.contenedor.layout().setContentsMargins(
            margen, 25, margen, 30
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, 'zona_contenido'):
            self.actualizar_tamano_panel()