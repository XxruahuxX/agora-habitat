from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame,
    QScrollArea, QLineEdit, QComboBox
)
from PyQt6.QtCore import Qt

from app.view.estilo_admin import (
    ESTILO_ADMIN, NOMBRES_ROL, TONO_ROL, crear_tarjeta, crear_pastilla, crear_separador
)


class PaginaGestionPersonal(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaAdmin")
        self.setStyleSheet(ESTILO_ADMIN)

        # LAYOUT PRINCIPAL + SCROLL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorAdmin")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 35)
        layout.setSpacing(20)

        # CABECERA

        cabecera = QHBoxLayout()
        textos = QVBoxLayout()
        textos.setSpacing(2)

        self.titulo = QLabel("Gestión de personal")
        self.titulo.setObjectName("tituloPagina")

        subtitulo = QLabel("Da de alta socorristas y administradores")
        subtitulo.setObjectName("subtituloPagina")

        textos.addWidget(self.titulo)
        textos.addWidget(subtitulo)

        cabecera.addLayout(textos)
        cabecera.addStretch()
        layout.addLayout(cabecera)

        fila = QHBoxLayout()
        fila.setSpacing(18)

        # FORMULARIO

        tarjeta_form, layout_form = crear_tarjeta("Nuevo miembro del personal")

        # Rol primero: decide si se pide la torre

        self.rol = QComboBox()
        self.rol.addItem("Administrador", "ADMINISTRADOR")
        self.rol.addItem("Socorrista", "SOCORRISTA")

        self.torre = QComboBox()
        self.torre.addItem("Torre 1")
        self.torre.addItem("Torre 2")
        self.torre.addItem("Torre 3")

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre")

        self.apellidos = QLineEdit()
        self.apellidos.setPlaceholderText("Apellidos")

        self.dni = QLineEdit()
        self.dni.setPlaceholderText("12345678Z")

        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText("9 cifras")

        self.correo = QLineEdit()
        self.correo.setPlaceholderText("nombre@correo.com")

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText("Contraseña")
        self.contrasena.setEchoMode(QLineEdit.EchoMode.Password)

        rejilla = QGridLayout()
        rejilla.setHorizontalSpacing(18)
        rejilla.setVerticalSpacing(6)

        campos = [
            ("Rol", self.rol), ("Torre asignada", self.torre),
            ("Nombre", self.nombre), ("Apellidos", self.apellidos),
            ("DNI", self.dni), ("Teléfono", self.telefono),
            ("Correo electrónico", self.correo), ("Contraseña", self.contrasena),
        ]

        self.etiqueta_torre = None

        for indice, (texto, campo) in enumerate(campos):
            fila_rejilla = (indice // 2) * 2
            columna = indice % 2
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiquetaCampo")
            rejilla.addWidget(etiqueta, fila_rejilla, columna)
            rejilla.addWidget(campo, fila_rejilla + 1, columna)
            if campo is self.torre:
                self.etiqueta_torre = etiqueta

        layout_form.addLayout(rejilla)

        nota = QLabel("Todos los campos son obligatorios. La torre solo se pide a los socorristas.")
        nota.setObjectName("notaPie")
        nota.setWordWrap(True)
        layout_form.addWidget(nota)

        layout_form.addStretch()

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_volver = QPushButton("Cancelar")
        self.boton_volver.setObjectName("botonSecundario")
        self.boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        self.boton_crear = QPushButton("Crear usuario")
        self.boton_crear.setObjectName("botonPrincipal")
        self.boton_crear.setCursor(Qt.CursorShape.PointingHandCursor)

        botones.addWidget(self.boton_volver)
        botones.addWidget(self.boton_crear)
        layout_form.addLayout(botones)

        # PERSONAL ACTUAL

        tarjeta_personal, layout_personal = crear_tarjeta("Personal actual")
        tarjeta_personal.setFixedWidth(340)

        self.lista_personal = QVBoxLayout()
        self.lista_personal.setSpacing(8)
        layout_personal.addLayout(self.lista_personal)
        layout_personal.addStretch()

        fila.addWidget(tarjeta_form, 1)
        fila.addWidget(tarjeta_personal)

        layout.addLayout(fila)
        layout.addStretch()

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

        self.rol.currentIndexChanged.connect(self.actualizar_campos)
        self.actualizar_campos()

    def actualizar_campos(self):
        es_socorrista = self.rol.currentData() == "SOCORRISTA"
        self.torre.setVisible(es_socorrista)
        self.etiqueta_torre.setVisible(es_socorrista)

    def limpiar_campos(self):
        self.nombre.clear()
        self.apellidos.clear()
        self.dni.clear()
        self.telefono.clear()
        self.correo.clear()
        self.contrasena.clear()
        self.torre.setCurrentIndex(0)
        self.rol.setCurrentIndex(0)

    # LISTA DE ADMINISTRADORES Y SOCORRISTAS

    def actualizar_personal(self, usuarios):
        while self.lista_personal.count():
            elemento = self.lista_personal.takeAt(0)
            if elemento.widget():
                elemento.widget().deleteLater()

        personal = [u for u in usuarios if u["rol"] in ("ADMINISTRADOR", "SOCORRISTA")]
        personal.sort(key=lambda u: (u["rol"], u["nombre"]))

        if not personal:
            vacio = QLabel("Todavía no hay personal registrado.")
            vacio.setObjectName("notaPie")
            self.lista_personal.addWidget(vacio)
            return

        for indice, usuario in enumerate(personal):
            if indice:
                self.lista_personal.addWidget(crear_separador())

            fila = QWidget()
            layout = QHBoxLayout(fila)
            layout.setContentsMargins(0, 2, 0, 2)

            nombre = f"{usuario['nombre']} {usuario.get('apellidos', '')}".strip()
            if usuario.get("torre"):
                nombre += f"\n{usuario['torre']}"
            texto = QLabel(nombre)
            texto.setObjectName("textoFila")

            rol = usuario["rol"]
            layout.addWidget(texto, 1)
            layout.addWidget(crear_pastilla(NOMBRES_ROL[rol], TONO_ROL[rol]))
            self.lista_personal.addWidget(fila)
