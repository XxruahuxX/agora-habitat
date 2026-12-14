from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QDateEdit,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt, QDate


class PaginaReservaSombrilla(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaReservaSombrilla")

        self.sombrilla_seleccionada = None
        self.datos_sombrilla_seleccionada = None

        self.botones_sombrillas = {}

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # AREA DESPLAZABLE

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorSombrilla")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 30, 25, 30)
        layout.setSpacing(20)

        # CABECERA

        self.titulo = QLabel("Reservar sombrilla")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Selecciona una fecha y elige una sombrilla "
            "disponible en el mapa."
        )

        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # SELECTOR DE FECHA

        panel_fecha = QFrame()
        panel_fecha.setObjectName("tarjeta")

        layout_fecha = QVBoxLayout(panel_fecha)
        layout_fecha.setContentsMargins(25, 22, 25, 22)
        layout_fecha.setSpacing(15)

        # TITULO

        titulo_fecha = QLabel("¿Cuándo quieres reservar?")
        titulo_fecha.setObjectName("tituloTarjeta")

        descripcion_fecha = QLabel(
            "Selecciona el día para consultar "
            "las sombrillas disponibles."
        )
        descripcion_fecha.setObjectName("descripcionPagina")
        descripcion_fecha.setWordWrap(True)

        layout_fecha.addWidget(titulo_fecha)
        layout_fecha.addWidget(descripcion_fecha)

        # FILA DE SELECCION

        fila_fecha = QHBoxLayout()
        fila_fecha.setSpacing(12)

        self.fecha = QDateEdit()
        self.fecha.setObjectName("selectorFecha")
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("dd MMMM yyyy")
        self.fecha.setMinimumDate(QDate.currentDate())
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMinimumHeight(48)
        self.fecha.setMinimumWidth(180)

        # BOTON HOY

        self.boton_hoy = QPushButton("Hoy")
        self.boton_hoy.setObjectName("botonFecha")
        self.boton_hoy.setMinimumHeight(48)

        self.boton_hoy.clicked.connect(
            lambda: self.fecha.setDate(QDate.currentDate())
        )

        # BOTON MAÑANA

        self.boton_manana = QPushButton("Mañana")
        self.boton_manana.setObjectName("botonFecha")
        self.boton_manana.setMinimumHeight(48)

        self.boton_manana.clicked.connect(
            lambda: self.fecha.setDate(
                QDate.currentDate().addDays(1)
            )
        )

        fila_fecha.addWidget(self.fecha, 1)
        fila_fecha.addWidget(self.boton_hoy)
        fila_fecha.addWidget(self.boton_manana)

        layout_fecha.addLayout(fila_fecha)

        layout.addWidget(panel_fecha)

        # CONTENIDO ADAPTABLE

        self.zona_contenido = QHBoxLayout()
        self.zona_contenido.setSpacing(20)

        # PANEL MAPA

        self.panel_mapa = QFrame()
        self.panel_mapa.setObjectName("tarjeta")

        layout_mapa = QVBoxLayout(self.panel_mapa)
        layout_mapa.setContentsMargins(25, 22, 25, 22)
        layout_mapa.setSpacing(15)

        titulo_mapa = QLabel("Elige tu sombrilla")
        titulo_mapa.setObjectName("tituloTarjeta")

        layout_mapa.addWidget(titulo_mapa)

        orilla = QLabel("Orilla")
        orilla.setObjectName("orilla")
        orilla.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout_mapa.addWidget(orilla)

        linea_mar = QFrame()
        linea_mar.setObjectName("lineaMar")
        linea_mar.setFixedHeight(12)

        layout_mapa.addWidget(linea_mar)

        # ZONA ARENA

        arena = QFrame()
        arena.setObjectName("zonaArena")

        layout_arena = QVBoxLayout(arena)
        layout_arena.setContentsMargins(15, 20, 15, 20)

        self.grid_sombrillas = QGridLayout()
        self.grid_sombrillas.setSpacing(12)

        layout_arena.addLayout(self.grid_sombrillas)

        layout_mapa.addWidget(arena)

        # LEYENDA

        leyenda = QHBoxLayout()

        libre = QLabel("● Libre")
        libre.setObjectName("leyendaLibre")

        reservada = QLabel("● Reservada")
        reservada.setObjectName("leyendaReservada")

        cerrada = QLabel("● Cerrada")
        cerrada.setObjectName("leyendaCerrada")

        leyenda.addWidget(libre)
        leyenda.addWidget(reservada)
        leyenda.addWidget(cerrada)

        layout_mapa.addLayout(leyenda)
        layout_mapa.addStretch()

        # PANEL SELECCION

        self.panel_seleccion = QFrame()
        self.panel_seleccion.setObjectName("tarjeta")

        layout_seleccion = QVBoxLayout(self.panel_seleccion)
        layout_seleccion.setContentsMargins(25, 22, 25, 22)
        layout_seleccion.setSpacing(18)

        titulo_seleccion = QLabel("Tu selección")
        titulo_seleccion.setObjectName("tituloTarjeta")

        layout_seleccion.addWidget(titulo_seleccion)

        self.label_seleccion = QLabel(
            "Selecciona una sombrilla disponible"
        )

        self.label_seleccion.setObjectName("textoSeleccion")
        self.label_seleccion.setWordWrap(True)

        layout_seleccion.addWidget(self.label_seleccion)

        self.label_fecha_seleccion = QLabel("")
        self.label_fecha_seleccion.setObjectName("detalleSeleccion")

        layout_seleccion.addWidget(self.label_fecha_seleccion)

        aviso = QLabel(
            "Si el viento supera el umbral de seguridad, "
            "las sombrillas pueden cerrarse automáticamente."
        )

        aviso.setObjectName("avisoViento")
        aviso.setWordWrap(True)

        layout_seleccion.addWidget(aviso)

        layout_seleccion.addStretch()

        self.boton_reservar = QPushButton("Confirmar reserva")
        self.boton_reservar.setObjectName("botonPrincipal")
        self.boton_reservar.setMinimumHeight(48)
        self.boton_reservar.setEnabled(False)

        layout_seleccion.addWidget(self.boton_reservar)

        # AÑADIR PANELES

        self.zona_contenido.addWidget(self.panel_mapa, 3)
        self.zona_contenido.addWidget(self.panel_seleccion, 2)

        layout.addLayout(self.zona_contenido)

        # VOLVER

        self.boton_volver = QPushButton("Volver al inicio")
        self.boton_volver.setObjectName("botonSecundario")

        layout.addWidget(
            self.boton_volver,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        layout.addStretch()

        self.scroll.setWidget(self.contenedor)
        layout_principal.addWidget(self.scroll)

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaReservaSombrilla,
            QWidget#contenedorSombrilla {
                background-color: #FBF8F1;
            }

            QScrollArea {
                background-color: #FBF8F1;
                border: none;
            }

            QFrame#tarjeta {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 15px;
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

            QLabel#tituloTarjeta {
                color: #0B2A43;
                font-size: 19px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#labelCampo {
                color: #0B2A43;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }

            QDateEdit {
                background-color: #FFFFFF;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 8px;
                padding: 8px;
            }

            QFrame#lineaMar {
                background-color: #08769B;
                border: none;
                border-radius: 5px;
            }

            QLabel#orilla {
                color: #08769B;
                background: transparent;
            }

            QFrame#zonaArena {
                background-color: #F1E2C5;
                border: none;
                border-radius: 12px;
            }

            QPushButton#botonSombrilla {
                background-color: #DFF3E7;
                color: #1E8E5A;
                border: 2px solid #1E8E5A;
                border-radius: 10px;
                min-height: 65px;
                min-width: 65px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#botonSombrilla[estado="RESERVADA"] {
                background-color: #DDEBF2;
                color: #0B6E99;
                border-color: #0B6E99;
            }

            QPushButton#botonSombrilla[estado="CERRADA"] {
                background-color: #ECEEF0;
                color: #8A97A0;
                border-color: #8A97A0;
            }

            QPushButton#botonSombrilla[seleccionada="true"] {
                background-color: #0B6E99;
                color: #FFFFFF;
                border-color: #0B6E99;
            }

            QLabel#leyendaLibre {
                color: #1E8E5A;
                background: transparent;
            }

            QLabel#leyendaReservada {
                color: #0B6E99;
                background: transparent;
            }

            QLabel#leyendaCerrada {
                color: #8A97A0;
                background: transparent;
            }

            QLabel#textoSeleccion {
                color: #0B2A43;
                font-size: 17px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#detalleSeleccion {
                color: #607D8B;
                font-size: 14px;
                background: transparent;
            }

            QLabel#avisoViento {
                background-color: #FFF1E9;
                color: #A45A3A;
                border-radius: 9px;
                padding: 12px;
            }

            QPushButton#botonPrincipal {
                background-color: #08769B;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton#botonPrincipal:disabled {
                background-color: #B8C9D0;
            }

            QPushButton#botonSecundario {
                background-color: white;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
            }
            QDateEdit#selectorFecha {
            background-color: #F8FAFC;
            color: #0B2A43;
            border: 1px solid #D8D2C7;
            border-radius: 10px;
            padding: 10px 14px;
            font-size: 15px;
            font-weight: bold;
            }

            QDateEdit#selectorFecha:focus {
                border: 2px solid #2FB8B0;
                background-color: #FFFFFF;
            }

            QDateEdit#selectorFecha::drop-down {
                background-color: #E7F3F8;
                border: none;
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
                width: 35px;
            }

            QPushButton#botonFecha {
                background-color: #E7F3F8;
                color: #08769B;
                border: 1px solid #B8D9E8;
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#botonFecha:hover {
                background-color: #D3EAF3;
            }

            QPushButton#botonFecha:pressed {
                background-color: #2FB8B0;
                color: #FFFFFF;
            }

            QCalendarWidget QWidget {
                background-color: #FFFFFF;
                color: #0B2A43;
            }

            QCalendarWidget QAbstractItemView {
                background-color: #FFFFFF;
                color: #0B2A43;
                selection-background-color: #08769B;
                selection-color: #FFFFFF;
            }

        """)

    # ACTUALIZAR SOMBRILLAS

    def actualizar_sombrillas(self, sombrillas):

        self.sombrilla_seleccionada = None

        self.label_seleccion.setText(
            "Selecciona una sombrilla disponible"
        )

        self.label_fecha_seleccion.clear()
        self.boton_reservar.setEnabled(False)

        self.botones_sombrillas.clear()

        # LIMPIAR MAPA

        while self.grid_sombrillas.count():

            elemento = self.grid_sombrillas.takeAt(0)

            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        # ORGANIZAR POR FILAS

        filas = sorted(set(
            s["fila"] for s in sombrillas
        ))

        for indice_fila, fila in enumerate(filas):

            sombrillas_fila = [
                s for s in sombrillas
                if s["fila"] == fila
            ]

            for columna, sombrilla in enumerate(sombrillas_fila):

                boton = QPushButton(
                    f"☂\n{sombrilla['id'].upper()}"
                )

                boton.setObjectName("botonSombrilla")

                estado = sombrilla["estado_visual"]

                boton.setProperty("estado", estado)
                boton.setProperty("seleccionada", "false")

                if estado != "LIBRE":

                    boton.setEnabled(False)

                else:

                    boton.clicked.connect(
                        lambda checked=False, s=sombrilla:
                        self.seleccionar_sombrilla(s)
                    )

                self.grid_sombrillas.addWidget(
                    boton,
                    indice_fila,
                    columna
                )

                self.botones_sombrillas[
                    sombrilla["id"]
                ] = boton

                boton.style().unpolish(boton)
                boton.style().polish(boton)

        # DISTRIBUIR COLUMNAS

        if filas:

            max_columnas = max(
                len([s for s in sombrillas if s["fila"] == fila])
                for fila in filas
            )

            for columna in range(max_columnas):

                self.grid_sombrillas.setColumnStretch(
                    columna, 1
                )

    # SELECCIONAR SOMBRILLA

    def seleccionar_sombrilla(self, sombrilla):

        self.sombrilla_seleccionada = sombrilla["id"]

        self.label_seleccion.setText(
            f"☂ Sombrilla {sombrilla['id'].upper()}"
        )

        fecha = self.fecha.date().toString("dd/MM/yyyy")

        self.label_fecha_seleccion.setText(
            f"Fila {sombrilla['fila']} · {fecha}"
        )

        self.boton_reservar.setEnabled(True)

        # ACTUALIZAR SELECCION

        for id_sombrilla, boton in self.botones_sombrillas.items():

            seleccionada = (
                id_sombrilla == sombrilla["id"]
            )

            boton.setProperty(
                "seleccionada",
                "true" if seleccionada else "false"
            )

            boton.style().unpolish(boton)
            boton.style().polish(boton)

    # OBTENER SOMBRILLA

    def obtener_sombrilla_seleccionada(self):

        return self.sombrilla_seleccionada