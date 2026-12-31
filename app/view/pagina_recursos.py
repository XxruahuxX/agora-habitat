from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QBoxLayout,
    QGridLayout, QFrame, QScrollArea,
    QComboBox, QSizePolicy
)


COLORES_ESTADOS = {
    "LIBRE": "#28A66F",
    "RESERVADA": "#D84D4D",
    "OCUPADA": "#A63838",
    "CERRADA": "#8999A1",
    "ENCENDIDA": "#28A66F",
    "APAGADA": "#8999A1"
}


class PaginaRecursosAdmin(QWidget):

    # Señal para futuras operaciones con controladores.
    recurso_seleccionado = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaRecursosAdmin")

        self.sombrillas = []
        self.plazas = []
        self.farolas = []

        self.tipo_actual = "SOMBRILLA"
        self.recurso_actual = None

        self.botones_recursos = {}
        self._columnas_actuales = None

        # LAYOUT PRINCIPAL

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorRecursos")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(28, 28, 28, 35)
        layout.setSpacing(20)

        # CABECERA

        etiqueta = QLabel("ÁGORA HÁBITAT / ADMINISTRACIÓN")
        etiqueta.setObjectName("etiquetaSuperior")

        self.titulo = QLabel("Gestión de recursos")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta el estado de las instalaciones "
            "y selecciona los recursos de la playa."
        )
        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(etiqueta)
        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # ESTADÍSTICAS

        self.fila_estadisticas = QBoxLayout(
            QBoxLayout.Direction.LeftToRight
        )
        self.fila_estadisticas.setSpacing(12)

        self.kpis = {}

        estadisticas = [
            ("sombrillas", "SOMBRILLAS"),
            ("plazas", "PLAZAS DE APARCAMIENTO"),
            ("farolas", "FAROLAS"),
            ("disponibles", "RECURSOS LIBRES")
        ]

        for clave, titulo in estadisticas:

            tarjeta = QFrame()
            tarjeta.setObjectName("tarjeta")

            interior = QVBoxLayout(tarjeta)
            interior.setContentsMargins(18, 17, 18, 17)

            nombre = QLabel(titulo)
            nombre.setObjectName("etiquetaKpi")
            nombre.setWordWrap(True)

            valor = QLabel("0")
            valor.setObjectName("valorKpi")

            interior.addWidget(nombre)
            interior.addWidget(valor)

            self.kpis[clave] = valor

            self.fila_estadisticas.addWidget(tarjeta, 1)

        layout.addLayout(self.fila_estadisticas)

        # SELECTOR DE RECURSOS

        panel_selector = QFrame()
        panel_selector.setObjectName("tarjeta")

        selector_layout = QVBoxLayout(panel_selector)
        selector_layout.setContentsMargins(22, 20, 22, 20)
        selector_layout.setSpacing(12)

        titulo_selector = QLabel("¿Qué quieres consultar?")
        titulo_selector.setObjectName("tituloTarjeta")

        selector_layout.addWidget(titulo_selector)

        self.fila_botones = QBoxLayout(
            QBoxLayout.Direction.LeftToRight
        )
        self.fila_botones.setSpacing(12)

        self.boton_sombrillas = QPushButton("☂ Sombrillas")
        self.boton_aparcamiento = QPushButton("🚗 Aparcamiento")
        self.boton_farolas = QPushButton("Farolas")

        for boton in (
            self.boton_sombrillas,
            self.boton_aparcamiento,
            self.boton_farolas
        ):
            boton.setObjectName("botonCategoria")
            boton.setMinimumHeight(48)

            self.fila_botones.addWidget(boton, 1)

        selector_layout.addLayout(self.fila_botones)

        self.boton_sombrillas.clicked.connect(
            lambda: self.mostrar_seccion("SOMBRILLA")
        )

        self.boton_aparcamiento.clicked.connect(
            lambda: self.mostrar_seccion("APARCAMIENTO")
        )

        self.boton_farolas.clicked.connect(
            lambda: self.mostrar_seccion("FAROLA")
        )

        layout.addWidget(panel_selector)

        # PANEL DE RECURSOS Y DETALLES

        self.fila_paneles = QBoxLayout(
            QBoxLayout.Direction.LeftToRight
        )
        self.fila_paneles.setSpacing(18)

        # PANEL IZQUIERDO

        self.panel_recursos = QFrame()
        self.panel_recursos.setObjectName("tarjeta")

        recursos_layout = QVBoxLayout(self.panel_recursos)
        recursos_layout.setContentsMargins(22, 20, 22, 20)
        recursos_layout.setSpacing(15)

        self.titulo_recursos = QLabel("Sombrillas")
        self.titulo_recursos.setObjectName("tituloTarjeta")

        recursos_layout.addWidget(self.titulo_recursos)

        # FILTRO

        self.filtro_estado = QComboBox()
        self.filtro_estado.setMinimumHeight(43)

        self.filtro_estado.addItem(
            "Todos los estados",
            "TODOS"
        )

        self.filtro_estado.addItem("Libres", "LIBRE")
        self.filtro_estado.addItem("Reservados", "RESERVADA")
        self.filtro_estado.addItem("Cerrados", "CERRADA")

        self.filtro_estado.currentIndexChanged.connect(
            self.mostrar_recursos
        )

        recursos_layout.addWidget(self.filtro_estado)

        # MAPA VISUAL

        self.zona_recursos = QFrame()
        self.zona_recursos.setObjectName("zonaRecursos")

        interior_zona = QVBoxLayout(self.zona_recursos)
        interior_zona.setContentsMargins(12, 15, 12, 15)

        self.grid_recursos = QGridLayout()
        self.grid_recursos.setSpacing(12)

        interior_zona.addLayout(self.grid_recursos)

        recursos_layout.addWidget(self.zona_recursos)

        self.contador_recursos = QLabel("")
        self.contador_recursos.setObjectName("descripcionPagina")

        recursos_layout.addWidget(self.contador_recursos)
        recursos_layout.addStretch()

        # PANEL DERECHO

        self.panel_detalles = QFrame()
        self.panel_detalles.setObjectName("tarjeta")

        detalles_layout = QVBoxLayout(self.panel_detalles)
        detalles_layout.setContentsMargins(22, 20, 22, 20)
        detalles_layout.setSpacing(15)

        titulo_detalles = QLabel("Información del recurso")
        titulo_detalles.setObjectName("tituloTarjeta")

        detalles_layout.addWidget(titulo_detalles)

        self.estado_seleccion = QLabel(
            "Selecciona un recurso para consultar sus datos."
        )
        self.estado_seleccion.setObjectName("estadoSeleccion")
        self.estado_seleccion.setWordWrap(True)

        detalles_layout.addWidget(self.estado_seleccion)

        self.detalle_id = self._crear_detalle(
            detalles_layout,
            "IDENTIFICADOR"
        )

        self.detalle_tipo = self._crear_detalle(
            detalles_layout,
            "TIPO"
        )

        self.detalle_estado = self._crear_detalle(
            detalles_layout,
            "ESTADO"
        )

        self.detalle_extra = self._crear_detalle(
            detalles_layout,
            "INFORMACIÓN ADICIONAL"
        )

        detalles_layout.addStretch()

        informacion = QLabel(
            "Esta sección permite consultar las instalaciones. "
            "Las operaciones que modifiquen su estado deberán "
            "realizarse mediante los controladores autorizados."
        )
        informacion.setObjectName("informacion")
        informacion.setWordWrap(True)

        detalles_layout.addWidget(informacion)

        self.fila_paneles.addWidget(
            self.panel_recursos,
            3
        )

        self.fila_paneles.addWidget(
            self.panel_detalles,
            2
        )

        layout.addLayout(self.fila_paneles)

        # BOTÓN VOLVER

        self.boton_volver = QPushButton(
            "Volver al administrador"
        )
        self.boton_volver.setObjectName("botonVolver")

        layout.addWidget(
            self.boton_volver,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        layout.addStretch()

        self.scroll.setWidget(self.contenedor)
        principal.addWidget(self.scroll)

        self._aplicar_estilos()

        self.mostrar_seccion("SOMBRILLA")

        QTimer.singleShot(
            0,
            self.actualizar_tamano_panel
        )

    # CREAR BLOQUE INFORMATIVO

    def _crear_detalle(self, layout, nombre):

        bloque = QFrame()
        bloque.setObjectName("bloqueDetalle")

        interior = QVBoxLayout(bloque)
        interior.setContentsMargins(15, 12, 15, 12)
        interior.setSpacing(6)

        etiqueta = QLabel(nombre)
        etiqueta.setObjectName("etiquetaDetalle")

        valor = QLabel("-")
        valor.setObjectName("valorDetalle")
        valor.setWordWrap(True)

        interior.addWidget(etiqueta)
        interior.addWidget(valor)

        layout.addWidget(bloque)

        return valor

    # RECIBIR DATOS REALES

    def actualizar_recursos(
        self,
        sombrillas,
        plazas,
        farolas
    ):

        self.sombrillas = list(sombrillas or [])
        self.plazas = list(plazas or [])
        self.farolas = list(farolas or [])

        # ESTADÍSTICAS

        self.kpis["sombrillas"].setText(
            str(len(self.sombrillas))
        )

        self.kpis["plazas"].setText(
            str(len(self.plazas))
        )

        self.kpis["farolas"].setText(
            str(len(self.farolas))
        )

        disponibles = sum(
            str(s.get("estado", "")).upper() == "LIBRE"
            for s in self.sombrillas
        )

        disponibles += sum(
            str(p.get("estado", "")).upper() == "LIBRE"
            for p in self.plazas
        )

        self.kpis["disponibles"].setText(
            str(disponibles)
        )

        self.mostrar_recursos()

    # CAMBIAR SECCIÓN

    def mostrar_seccion(self, tipo):

        self.tipo_actual = tipo
        self.recurso_actual = None

        nombres = {
            "SOMBRILLA": "Sombrillas",
            "APARCAMIENTO": "Aparcamiento",
            "FAROLA": "Farolas"
        }

        self.titulo_recursos.setText(
            nombres.get(tipo, "Recursos")
        )

        # ACTUALIZAR FILTROS DISPONIBLES

        self.filtro_estado.blockSignals(True)
        self.filtro_estado.clear()

        self.filtro_estado.addItem(
            "Todos los estados",
            "TODOS"
        )

        if tipo == "SOMBRILLA":

            estados = [
                ("Libres", "LIBRE"),
                ("Reservadas", "RESERVADA"),
                ("Cerradas", "CERRADA")
            ]

        elif tipo == "APARCAMIENTO":

            estados = [
                ("Libres", "LIBRE"),
                ("Reservadas", "RESERVADA"),
                ("Ocupadas", "OCUPADA")
            ]

        else:

            estados = [
                ("Encendidas", "ENCENDIDA"),
                ("Apagadas", "APAGADA")
            ]

        for texto, valor in estados:
            self.filtro_estado.addItem(texto, valor)

        self.filtro_estado.blockSignals(False)

        # MARCAR CATEGORÍA SELECCIONADA

        categorias = {
            "SOMBRILLA": self.boton_sombrillas,
            "APARCAMIENTO": self.boton_aparcamiento,
            "FAROLA": self.boton_farolas
        }

        for nombre, boton in categorias.items():

            boton.setProperty(
                "activo",
                "true" if nombre == tipo else "false"
            )

            boton.style().unpolish(boton)
            boton.style().polish(boton)

        self.limpiar_detalles()
        self.mostrar_recursos()

    # OBTENER LISTA ACTUAL

    def obtener_lista_actual(self):

        if self.tipo_actual == "SOMBRILLA":
            return self.sombrillas

        if self.tipo_actual == "APARCAMIENTO":
            return self.plazas

        return self.farolas

    # OBTENER ESTADO DE UN RECURSO

    def obtener_estado(self, recurso):

        if self.tipo_actual == "FAROLA":

            encendida = recurso.get(
                "encendida",
                False
            )

            return (
                "ENCENDIDA"
                if encendida
                else "APAGADA"
            )

        return str(
            recurso.get("estado", "SIN DATOS")
        ).upper()

    # MOSTRAR RECURSOS

    def mostrar_recursos(self, *args):

        while self.grid_recursos.count():

            elemento = self.grid_recursos.takeAt(0)
            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        self.botones_recursos.clear()

        filtro = self.filtro_estado.currentData()

        recursos = []

        for recurso in self.obtener_lista_actual():

            estado = self.obtener_estado(recurso)

            if filtro != "TODOS" and estado != filtro:
                continue

            recursos.append(recurso)

        self.contador_recursos.setText(
            f"{len(recursos)} recursos encontrados"
        )

        if not recursos:

            mensaje = QLabel(
                "No hay recursos con este estado."
            )

            mensaje.setObjectName("descripcionPagina")
            mensaje.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.grid_recursos.addWidget(
                mensaje, 0, 0
            )

            return

        self._recursos_visibles = recursos

        self._redistribuir_recursos()

    # REDISTRIBUIR BOTONES

    def _redistribuir_recursos(self):

        if not hasattr(self, "_recursos_visibles"):
            return

        ancho = self.scroll.viewport().width()

        if ancho < 850:
            columnas = 2 if ancho >= 430 else 1
        else:
            columnas = 3

        while self.grid_recursos.count():

            elemento = self.grid_recursos.takeAt(0)

            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        self.botones_recursos.clear()

        for indice, recurso in enumerate(
            self._recursos_visibles
        ):

            recurso_id = str(
                recurso.get("id", "-")
            )

            estado = self.obtener_estado(recurso)

            iconos = {
                "SOMBRILLA": "☂",
                "APARCAMIENTO": "🚗",
                "FAROLA": "●"
            }

            icono = iconos.get(
                self.tipo_actual,
                "●"
            )

            boton = QPushButton(
                f"{icono}\n{recurso_id}"
            )

            boton.setObjectName("botonRecurso")
            boton.setMinimumHeight(78)

            boton.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred
            )

            color = COLORES_ESTADOS.get(
                estado,
                "#8999A1"
            )

            boton.setStyleSheet(f"""
                QPushButton {{
                    background-color: #FFFFFF;
                    color: {color};
                    border: 2px solid {color};
                    border-radius: 11px;
                    font-size: 15px;
                    font-weight: bold;
                }}

                QPushButton:hover {{
                    background-color: #E7F3F8;
                }}
            """)

            boton.clicked.connect(
                lambda checked=False, r=recurso:
                self.seleccionar_recurso(r)
            )

            self.grid_recursos.addWidget(
                boton,
                indice // columnas,
                indice % columnas
            )

            self.botones_recursos[recurso_id] = boton

        for columna in range(3):

            self.grid_recursos.setColumnStretch(
                columna,
                1 if columna < columnas else 0
            )

    # SELECCIONAR RECURSO

    def seleccionar_recurso(self, recurso):

        self.recurso_actual = recurso

        recurso_id = str(
            recurso.get("id", "-")
        )

        estado = self.obtener_estado(recurso)

        self.detalle_id.setText(
            recurso_id
        )

        self.detalle_tipo.setText(
            self.tipo_actual.capitalize()
        )

        self.detalle_estado.setText(
            estado
        )

        if self.tipo_actual == "SOMBRILLA":

            extra = (
                f"Fila: {recurso.get('fila', '-')}"
            )

        elif self.tipo_actual == "APARCAMIENTO":

            extra = (
                f"Plaza: {recurso_id}"
            )

        else:

            extra = (
                "Sistema de iluminación"
            )

        self.detalle_extra.setText(
            extra
        )

        self.estado_seleccion.setText(
            f"Recurso {recurso_id} seleccionado"
        )

        # RESALTAR SELECCIÓN

        for identificador, boton in (
            self.botones_recursos.items()
        ):

            if identificador == recurso_id:

                boton.setStyleSheet("""
                    QPushButton {
                        background-color: #087F80;
                        color: white;
                        border: 2px solid #065F60;
                        border-radius: 11px;
                        font-size: 15px;
                        font-weight: bold;
                    }
                """)

        self.recurso_seleccionado.emit(
            self.tipo_actual,
            recurso_id
        )

    # LIMPIAR DETALLES

    def limpiar_detalles(self):

        self.detalle_id.setText("-")
        self.detalle_tipo.setText("-")
        self.detalle_estado.setText("-")
        self.detalle_extra.setText("-")

        self.estado_seleccion.setText(
            "Selecciona un recurso para consultar sus datos."
        )

    # RESPONSIVE

    def actualizar_tamano_panel(self):

        ancho = self.scroll.viewport().width()

        self.fila_estadisticas.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 650
            else QBoxLayout.Direction.LeftToRight
        )

        self.fila_paneles.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 850
            else QBoxLayout.Direction.LeftToRight
        )

        self.fila_botones.setDirection(
            QBoxLayout.Direction.TopToBottom
            if ancho < 550
            else QBoxLayout.Direction.LeftToRight
        )

        if hasattr(self, "_recursos_visibles"):
            self._redistribuir_recursos()

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.actualizar_tamano_panel()

    # ESTILOS

    def _aplicar_estilos(self):

        self.setStyleSheet("""

            QWidget#paginaRecursosAdmin,
            QWidget#contenedorRecursos {
                background-color: #FBF8F1;
            }

            QScrollArea {
                background: #FBF8F1;
                border: none;
            }

            QFrame#tarjeta {
                background: white;
                border: 1px solid #DDE8E9;
                border-radius: 17px;
            }

            QLabel#etiquetaSuperior {
                color: #087F80;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#tituloPagina {
                color: #0B2A43;
                font-size: 30px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionPagina {
                color: #607D8B;
                font-size: 13px;
                background: transparent;
            }

            QLabel#tituloTarjeta {
                color: #0B2A43;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#etiquetaKpi,
            QLabel#etiquetaDetalle {
                color: #607D8B;
                font-size: 12px;
                background: transparent;
            }

            QLabel#valorKpi {
                color: #087F80;
                font-size: 29px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#valorDetalle {
                color: #0B2A43;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }

            QFrame#bloqueDetalle {
                background: #F0F7F9;
                border: 1px solid #DBEAF0;
                border-radius: 12px;
            }

            QFrame#zonaRecursos {
                background: #F1E2C5;
                border: none;
                border-radius: 12px;
            }

            QLabel#estadoSeleccion {
                background: #E3F5ED;
                color: #237A57;
                border-radius: 9px;
                padding: 12px;
                font-weight: bold;
            }

            QLabel#informacion {
                background: #E7F3F8;
                color: #31566A;
                border-radius: 10px;
                padding: 13px;
            }

            QComboBox {
                background: white;
                color: #0B2A43;
                border: 1px solid #C8DDE5;
                border-radius: 9px;
                padding: 10px;
            }

            QComboBox QAbstractItemView {
                background: white;
                color: #0B2A43;
                selection-background-color: #08769B;
            }

            QPushButton#botonCategoria {
                background: #E7F3F8;
                color: #08769B;
                border: 1px solid #B8D9E8;
                border-radius: 10px;
                font-weight: bold;
            }

            QPushButton#botonCategoria[activo="true"] {
                background: #087F80;
                color: white;
                border-color: #087F80;
            }

            QPushButton#botonVolver {
                background: white;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton#botonVolver:hover {
                background: #E7F3F8;
            }

        """)