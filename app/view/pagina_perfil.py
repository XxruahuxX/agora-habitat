from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QFrame,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt


class PaginaPerfil(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaPerfil")

        # GUARDAR DATOS ORIGINALES

        self.datos_usuario = {}

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # SCROLL

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorPerfil")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 30, 25, 30)
        layout.setSpacing(20)

        # CABECERA

        self.titulo = QLabel("Mi perfil")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta y administra la información de tu cuenta."
        )
        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # PANEL PRINCIPAL

        self.panel = QFrame()
        self.panel.setObjectName("panelPerfil")

        self.panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        layout_panel = QVBoxLayout(self.panel)
        layout_panel.setContentsMargins(30, 30, 30, 30)
        layout_panel.setSpacing(18)

        titulo_datos = QLabel("Información personal")
        titulo_datos.setObjectName("tituloPanel")

        layout_panel.addWidget(titulo_datos)

        # FORMULARIO

        formulario = QFormLayout()
        formulario.setSpacing(15)

        self.nombre = QLineEdit()
        self.apellidos = QLineEdit()
        self.dni = QLineEdit()
        self.correo = QLineEdit()
        self.telefono = QLineEdit()
        self.matricula = QLineEdit()
        # TEXTO CUANDO NO HAY MATRICULA
        self.matricula.setPlaceholderText("Sin matrícula registrada")

        self.dni.setReadOnly(True)

        self.campos_perfil = [
            self.nombre,
            self.apellidos,
            self.correo,
            self.telefono,
            self.matricula
        ]

        for campo in self.campos_perfil:
            campo.setMinimumHeight(45)
            campo.setReadOnly(True)

        self.dni.setMinimumHeight(45)

        # ETIQUETAS DEL FORMULARIO

        etiquetas = [
            ("Nombre:", self.nombre),
            ("Apellidos:", self.apellidos),
            ("DNI:", self.dni),
            ("Correo electrónico:", self.correo),
            ("Teléfono:", self.telefono),
            ("Matrícula:", self.matricula)
        ]

        for texto, campo in etiquetas:

            etiqueta = QLabel(texto)
            etiqueta.setObjectName("labelCampo")

            formulario.addRow(etiqueta, campo)

        layout_panel.addLayout(formulario)

        # BOTONES DE EDICION

        botones_edicion = QHBoxLayout()
        botones_edicion.addStretch()

        self.boton_editar = QPushButton("Editar perfil")
        self.boton_editar.setObjectName("botonPrincipal")

        self.boton_guardar = QPushButton("Guardar cambios")
        self.boton_guardar.setObjectName("botonPrincipal")

        self.boton_cancelar = QPushButton("Cancelar")
        self.boton_cancelar.setObjectName("botonSecundario")

        self.boton_guardar.hide()
        self.boton_cancelar.hide()

        botones_edicion.addWidget(self.boton_cancelar)
        botones_edicion.addWidget(self.boton_editar)
        botones_edicion.addWidget(self.boton_guardar)

        layout_panel.addLayout(botones_edicion)

        # SEPARADOR

        separador = QFrame()
        separador.setFrameShape(QFrame.Shape.HLine)
        separador.setObjectName("separador")

        layout_panel.addWidget(separador)

        # SEGURIDAD

        titulo_seguridad = QLabel("Seguridad de la cuenta")
        titulo_seguridad.setObjectName("tituloPanel")

        layout_panel.addWidget(titulo_seguridad)

        descripcion_seguridad = QLabel(
            "Actualiza tu contraseña para mantener "
            "tu cuenta protegida."
        )

        descripcion_seguridad.setObjectName("descripcionPagina")
        descripcion_seguridad.setWordWrap(True)

        layout_panel.addWidget(descripcion_seguridad)

        self.boton_cambiar_contrasena = QPushButton(
            "Cambiar contraseña"
        )

        self.boton_cambiar_contrasena.setObjectName(
            "botonSecundario"
        )

        layout_panel.addWidget(
            self.boton_cambiar_contrasena,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        # FORMULARIO CONTRASEÑA

        self.panel_contrasena = QWidget()

        layout_contrasena = QVBoxLayout(
            self.panel_contrasena
        )

        layout_contrasena.setContentsMargins(0, 10, 0, 0)
        layout_contrasena.setSpacing(12)

        self.contrasena_actual = QLineEdit()
        self.nueva_contrasena = QLineEdit()
        self.repetir_contrasena = QLineEdit()

        for campo in [
            self.contrasena_actual,
            self.nueva_contrasena,
            self.repetir_contrasena
        ]:

            campo.setEchoMode(
                QLineEdit.EchoMode.Password
            )

            campo.setMinimumHeight(45)

        self.contrasena_actual.setPlaceholderText(
            "Contraseña actual"
        )

        self.nueva_contrasena.setPlaceholderText(
            "Nueva contraseña"
        )

        self.repetir_contrasena.setPlaceholderText(
            "Repite la nueva contraseña"
        )

        layout_contrasena.addWidget(self.contrasena_actual)
        layout_contrasena.addWidget(self.nueva_contrasena)
        layout_contrasena.addWidget(self.repetir_contrasena)

        botones_contrasena = QHBoxLayout()
        botones_contrasena.addStretch()

        self.boton_cancelar_contrasena = QPushButton(
            "Cancelar"
        )

        self.boton_cancelar_contrasena.setObjectName(
            "botonSecundario"
        )

        self.boton_guardar_contrasena = QPushButton(
            "Actualizar contraseña"
        )

        self.boton_guardar_contrasena.setObjectName(
            "botonPrincipal"
        )

        botones_contrasena.addWidget(
            self.boton_cancelar_contrasena
        )

        botones_contrasena.addWidget(
            self.boton_guardar_contrasena
        )

        layout_contrasena.addLayout(botones_contrasena)

        self.panel_contrasena.hide()

        layout_panel.addWidget(self.panel_contrasena)

        # VOLVER

        botones_finales = QHBoxLayout()
        botones_finales.addStretch()

        self.boton_volver = QPushButton("Volver al inicio")
        self.boton_volver.setObjectName("botonSecundario")

        botones_finales.addWidget(self.boton_volver)

        layout_panel.addLayout(botones_finales)

        # AÑADIR PANEL

        layout.addWidget(
            self.panel,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        layout.addStretch()

        self.scroll.setWidget(self.contenedor)
        layout_principal.addWidget(self.scroll)

        # CONEXIONES VISUALES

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

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaPerfil,
            QWidget#contenedorPerfil {
                background-color: #FBF8F1;
            }

            QScrollArea {
                background-color: #FBF8F1;
                border: none;
            }

            QFrame#panelPerfil {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
            }

            QLabel#tituloPagina {
                color: #08769B;
                font-size: 28px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionPagina {
                color: #607D8B;
                font-size: 15px;
                background: transparent;
            }

            QLabel#tituloPanel {
                color: #0B2A43;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }

            QLineEdit {
                background-color: #FFFFFF;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }

            QLineEdit:read-only {
                background-color: #F5F7F8;
                color: #34495E;
            }

            QLineEdit:focus {
                border: 2px solid #2FB8B0;
            }

            QFrame#separador {
                background-color: #E5DDD0;
                border: none;
                max-height: 1px;
            }

            QPushButton#botonPrincipal {
                background-color: #08769B;
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton#botonPrincipal:hover {
                background-color: #065F7D;
            }

            QPushButton#botonSecundario {
                background-color: #FFFFFF;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
            }

            QPushButton#botonSecundario:hover {
                background-color: #E7F3F8;
            }
            QLabel#labelCampo {
                color: #0B2A43;
                font-size: 14px;
                font-weight: bold;
                background-color: transparent;
                border: none;
            }

        """)

        self.actualizar_tamano_panel()

    # ADAPTAR TAMAÑO

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.actualizar_tamano_panel()

    def actualizar_tamano_panel(self):

        ancho = self.scroll.viewport().width()

        if ancho >= 1400:
            nuevo_ancho = int(ancho * 0.75)

        elif ancho >= 900:
            nuevo_ancho = int(ancho * 0.85)

        else:
            nuevo_ancho = ancho - 70

        self.panel.setFixedWidth(
            max(1, nuevo_ancho)
        )

    # ACTUALIZAR USUARIO

    def actualizar_usuario(self, usuario):

        self.datos_usuario = usuario.copy()

        self.nombre.setText(usuario.get("nombre", ""))
        self.apellidos.setText(usuario.get("apellidos", ""))
        self.dni.setText(usuario.get("dni", ""))
        self.correo.setText(usuario.get("correo", ""))
        self.telefono.setText(usuario.get("telefono", ""))
        self.matricula.setText(
            usuario.get("matricula") or ""
        )

        self.cancelar_edicion()
        self.ocultar_cambio_contrasena()

    # EDITAR PERFIL


    def activar_edicion(self):

        for campo in self.campos_perfil:
            campo.setReadOnly(False)

        self.boton_editar.hide()
        self.boton_guardar.show()
        self.boton_cancelar.show()

    def cancelar_edicion(self):

        usuario = self.datos_usuario

        self.nombre.setText(usuario.get("nombre", ""))
        self.apellidos.setText(usuario.get("apellidos", ""))
        self.correo.setText(usuario.get("correo", ""))
        self.telefono.setText(usuario.get("telefono", ""))
        self.matricula.setText(
            usuario.get("matricula") or ""
        )

        for campo in self.campos_perfil:
            campo.setReadOnly(True)

        self.boton_guardar.hide()
        self.boton_cancelar.hide()
        self.boton_editar.show()

    # CONTRASEÑA
    def mostrar_cambio_contrasena(self):

        self.panel_contrasena.show()
        self.boton_cambiar_contrasena.hide()

    def ocultar_cambio_contrasena(self):

        self.contrasena_actual.clear()
        self.nueva_contrasena.clear()
        self.repetir_contrasena.clear()

        self.panel_contrasena.hide()
        self.boton_cambiar_contrasena.show()