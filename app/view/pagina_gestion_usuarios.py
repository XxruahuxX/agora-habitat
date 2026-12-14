from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QScrollArea,
    QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QButtonGroup
)
from PyQt6.QtCore import Qt

from app.view.estilo_admin import (
    ESTILO_ADMIN, NOMBRES_ROL, TONO_ROL, TONO_ESTADO, crear_tarjeta, crear_pastilla
)

FILTROS = [
    ("TODOS", "Todos"),
    ("USUARIO_REGISTRADO", "Usuarios"),
    ("SOCORRISTA", "Socorristas"),
    ("ADMINISTRADOR", "Admin."),
]

NOMBRES_PERMISO = {
    "CONSULTAR_ESTADO_PLAYA": "Consultar el estado de la playa",
    "CONSULTAR_ALERTAS_SENSORES": "Consultar alertas de los sensores",
    "ACTIVAR_BANDERAS": "Activar o desactivar banderas",
    "GENERAR_ALERTAS": "Generar alertas de seguridad",
    "ABRIR_CERRAR_SOMBRILLAS": "Abrir o cerrar sombrillas",
    "GESTIONAR_RESERVAS": "Gestionar reservas",
    "GESTIONAR_USUARIOS": "Gestionar usuarios",
    "CONFIGURAR_UMBRALES": "Configurar umbrales",
}

COLUMNAS = ["ID", "Nombre", "DNI", "Correo", "Rol", "Estado"]


class PaginaGestionUsuarios(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaAdmin")
        self.setStyleSheet(ESTILO_ADMIN)

        self.usuarios = []
        self.roles = []
        self.filtro = "TODOS"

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

        self.titulo = QLabel("Usuarios, roles y permisos")
        self.titulo.setObjectName("tituloPagina")

        self.subtitulo = QLabel("0 usuarios")
        self.subtitulo.setObjectName("subtituloPagina")

        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)

        self.boton_volver = QPushButton("← Volver al panel")
        self.boton_volver.setObjectName("botonSecundario")
        self.boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        cabecera.addLayout(textos)
        cabecera.addStretch()
        cabecera.addWidget(self.boton_volver)
        layout.addLayout(cabecera)

        # BUSCADOR + FILTROS

        barra = QHBoxLayout()
        barra.setSpacing(12)

        self.buscador = QLineEdit()
        self.buscador.setPlaceholderText("Buscar por nombre, DNI o correo")
        self.buscador.setClearButtonEnabled(True)
        self.buscador.setMinimumWidth(320)
        self.buscador.textChanged.connect(self.pintar_tabla)

        barra.addWidget(self.buscador)
        barra.addSpacing(10)

        self.grupo_filtros = QButtonGroup(self)
        self.grupo_filtros.setExclusive(True)

        for clave, texto in FILTROS:
            boton = QPushButton(texto)
            boton.setObjectName("botonFiltro")
            boton.setCheckable(True)
            boton.setChecked(clave == "TODOS")
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.clicked.connect(lambda _, c=clave: self.cambiar_filtro(c))
            self.grupo_filtros.addButton(boton)
            barra.addWidget(boton)

        barra.addStretch()
        layout.addLayout(barra)

        # TABLA + PANEL LATERAL

        fila = QHBoxLayout()
        fila.setSpacing(18)

        tarjeta_tabla, layout_tabla = crear_tarjeta(margen=12)

        self.tabla_usuarios = QTableWidget(0, len(COLUMNAS))
        self.tabla_usuarios.setHorizontalHeaderLabels([c.upper() for c in COLUMNAS])
        self.tabla_usuarios.setColumnHidden(0, True)
        self.tabla_usuarios.verticalHeader().setVisible(False)
        self.tabla_usuarios.verticalHeader().setDefaultSectionSize(48)
        self.tabla_usuarios.setShowGrid(False)
        self.tabla_usuarios.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tabla_usuarios.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla_usuarios.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla_usuarios.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_usuarios.setMinimumHeight(420)

        cabecera_tabla = self.tabla_usuarios.horizontalHeader()
        cabecera_tabla.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        cabecera_tabla.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cabecera_tabla.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        for columna, ancho in ((4, 175), (5, 115)):
            cabecera_tabla.setSectionResizeMode(columna, QHeaderView.ResizeMode.Fixed)
            self.tabla_usuarios.setColumnWidth(columna, ancho)

        self.tabla_usuarios.itemSelectionChanged.connect(self.actualizar_seleccion)

        layout_tabla.addWidget(self.tabla_usuarios)

        # Panel del usuario seleccionado

        tarjeta_detalle, layout_detalle = crear_tarjeta("Usuario seleccionado")
        tarjeta_detalle.setFixedWidth(340)

        self.detalle_nombre = QLabel("Selecciona un usuario de la tabla.")
        self.detalle_nombre.setObjectName("subtituloPagina")
        self.detalle_nombre.setWordWrap(True)
        layout_detalle.addWidget(self.detalle_nombre)

        self.titulo_permisos = QLabel("")
        self.titulo_permisos.setObjectName("etiquetaCampo")
        layout_detalle.addWidget(self.titulo_permisos)

        self.lista_permisos = QLabel("")
        self.lista_permisos.setObjectName("textoFila")
        self.lista_permisos.setWordWrap(True)
        self.lista_permisos.setTextFormat(Qt.TextFormat.RichText)
        layout_detalle.addWidget(self.lista_permisos)

        layout_detalle.addStretch()

        self.boton_bloquear = QPushButton("Bloquear usuario")
        self.boton_bloquear.setObjectName("botonPeligro")
        self.boton_bloquear.setCursor(Qt.CursorShape.PointingHandCursor)

        self.boton_desbloquear = QPushButton("Desbloquear usuario")
        self.boton_desbloquear.setObjectName("botonExito")
        self.boton_desbloquear.setCursor(Qt.CursorShape.PointingHandCursor)

        layout_detalle.addWidget(self.boton_bloquear)
        layout_detalle.addWidget(self.boton_desbloquear)

        fila.addWidget(tarjeta_tabla, 1)
        fila.addWidget(tarjeta_detalle)

        layout.addLayout(fila)
        layout.addStretch()

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

        self.actualizar_seleccion()

    # DATOS

    def actualizar_usuarios(self, usuarios):
        self.usuarios = usuarios

        bloqueados = len([u for u in usuarios if u["estado"] == "BLOQUEADO"])
        self.subtitulo.setText(
            f"{len(usuarios)} usuarios · {bloqueados} bloqueados · 3 roles"
        )

        self.pintar_tabla()

    def actualizar_roles(self, roles):
        self.roles = roles

    # FILTRO Y BUSQUEDA

    def cambiar_filtro(self, clave):
        self.filtro = clave
        self.pintar_tabla()

    def usuarios_visibles(self):
        texto = self.buscador.text().strip().lower()
        visibles = []

        for usuario in self.usuarios:
            if self.filtro != "TODOS" and usuario["rol"] != self.filtro:
                continue

            nombre = f"{usuario['nombre']} {usuario.get('apellidos', '')}".lower()
            if texto and texto not in nombre \
                    and texto not in usuario.get("dni", "").lower() \
                    and texto not in usuario["correo"].lower():
                continue

            visibles.append(usuario)

        return visibles

    def pintar_tabla(self):
        seleccionado = self.obtener_usuario_seleccionado()
        visibles = self.usuarios_visibles()

        self.tabla_usuarios.clearSelection()
        self.tabla_usuarios.setRowCount(len(visibles))

        for fila, usuario in enumerate(visibles):
            nombre = f"{usuario['nombre']} {usuario.get('apellidos', '')}".strip()

            textos = [usuario["id"], nombre, usuario.get("dni", "-"), usuario["correo"]]
            for columna, texto in enumerate(textos):
                self.tabla_usuarios.setItem(fila, columna, QTableWidgetItem(str(texto)))

            negrita = self.tabla_usuarios.item(fila, 1).font()
            negrita.setBold(True)
            self.tabla_usuarios.item(fila, 1).setFont(negrita)

            rol = usuario["rol"]
            self.poner_pastilla(fila, 4, NOMBRES_ROL.get(rol, rol), TONO_ROL.get(rol, "gris"))

            estado = usuario["estado"]
            self.poner_pastilla(fila, 5, estado.capitalize(), TONO_ESTADO.get(estado, "gris"))

            if usuario["id"] == seleccionado:
                self.tabla_usuarios.selectRow(fila)

        self.actualizar_seleccion()

    def poner_pastilla(self, fila, columna, texto, tono):
        # El item vacio permite seleccionar la fila al pulsar sobre la pastilla
        self.tabla_usuarios.setItem(fila, columna, QTableWidgetItem(""))

        celda = QWidget()
        layout = QHBoxLayout(celda)
        layout.setContentsMargins(4, 0, 10, 0)
        layout.addWidget(crear_pastilla(texto, tono))
        layout.addStretch()
        self.tabla_usuarios.setCellWidget(fila, columna, celda)

    # SELECCION

    def buscar_usuario(self, usuario_id):
        for usuario in self.usuarios:
            if usuario["id"] == usuario_id:
                return usuario
        return None

    def actualizar_seleccion(self):
        usuario = self.buscar_usuario(self.obtener_usuario_seleccionado())

        if usuario is None:
            self.detalle_nombre.setText("Selecciona un usuario de la tabla.")
            self.titulo_permisos.setText("")
            self.lista_permisos.setText("")
            self.boton_bloquear.setEnabled(False)
            self.boton_desbloquear.setEnabled(False)
            return

        nombre = f"{usuario['nombre']} {usuario.get('apellidos', '')}".strip()
        rol = NOMBRES_ROL.get(usuario["rol"], usuario["rol"])
        extra = f" · {usuario['torre']}" if usuario.get("torre") else ""
        self.detalle_nombre.setText(f"{nombre}\n{rol}{extra} · {usuario['estado'].capitalize()}")

        permisos = []
        for datos_rol in self.roles:
            if datos_rol["nombre"] == usuario["rol"]:
                permisos = datos_rol.get("permisos", [])

        self.titulo_permisos.setText(f"Permisos del rol · {rol}" if permisos else "")
        self.lista_permisos.setText(
            "<br>".join(f"<span style='color:#1E8E5A'>✓</span> {NOMBRES_PERMISO.get(p, p)}"
                        for p in permisos)
        )

        bloqueado = usuario["estado"] == "BLOQUEADO"
        self.boton_bloquear.setEnabled(not bloqueado)
        self.boton_desbloquear.setEnabled(bloqueado)

    def obtener_usuario_seleccionado(self):
        fila = self.tabla_usuarios.currentRow()

        if fila < 0 or not self.tabla_usuarios.selectionModel().hasSelection():
            return None

        item = self.tabla_usuarios.item(fila, 0)

        if item is None:
            return None

        return item.text()
