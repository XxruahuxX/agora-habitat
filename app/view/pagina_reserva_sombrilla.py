from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QComboBox,
    QDateEdit,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt, QDate


class PaginaReservaSombrilla(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaReservaSombrilla")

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

        # CONTENEDOR

        self.contenedor = QWidget()
        self.contenedor.setObjectName("contenedorSombrilla")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 30, 25, 30)
        layout.setSpacing(20)

        # TITULO

        self.titulo = QLabel("Reservar sombrilla")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Selecciona una fecha y elige una "
            "de las sombrillas disponibles."
        )

        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # PANEL CENTRAL

        self.panel = QFrame()
        self.panel.setObjectName("panelFormulario")

        self.panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        formulario = QVBoxLayout(self.panel)
        formulario.setContentsMargins(30, 30, 30, 30)
        formulario.setSpacing(15)

        # TITULO PANEL

        titulo_formulario = QLabel("Datos de la reserva")
        titulo_formulario.setObjectName("tituloPanel")

        formulario.addWidget(titulo_formulario)

        # FECHA

        label_fecha = QLabel("Fecha de reserva")
        label_fecha.setObjectName("labelCampo")

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("dd/MM/yyyy")

        self.fecha.setMinimumDate(
            QDate.currentDate()
        )

        self.fecha.setDate(
            QDate.currentDate()
        )

        self.fecha.setMinimumHeight(45)

        formulario.addWidget(label_fecha)
        formulario.addWidget(self.fecha)

        # SOMBRILLA

        label_sombrilla = QLabel("Sombrilla disponible")
        label_sombrilla.setObjectName("labelCampo")

        self.sombrilla = QComboBox()
        self.sombrilla.setMinimumHeight(45)

        formulario.addWidget(label_sombrilla)
        formulario.addWidget(self.sombrilla)

        # INFORMACION

        informacion = QLabel(
            "Solo aparecerán las sombrillas disponibles "
            "para la fecha seleccionada."
        )

        informacion.setObjectName("informacion")
        informacion.setWordWrap(True)

        formulario.addWidget(informacion)

        # BOTONES

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_volver = QPushButton("Volver")
        self.boton_volver.setObjectName("botonSecundario")
        self.boton_volver.setMinimumHeight(45)

        self.boton_reservar = QPushButton("Confirmar reserva")
        self.boton_reservar.setObjectName("botonPrincipal")
        self.boton_reservar.setMinimumHeight(45)

        botones.addWidget(self.boton_volver)
        botones.addWidget(self.boton_reservar)

        formulario.addLayout(botones)

        # AÑADIR PANEL

        layout.addWidget(
            self.panel,
            alignment=Qt.AlignmentFlag.AlignHCenter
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

            QFrame#panelFormulario {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
            }

            QLabel#tituloPanel {
                color: #0B2A43;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#labelCampo {
                color: #0B2A43;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }

            QDateEdit, QComboBox {
                background-color: #FFFFFF;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #0B2A43;
                selection-background-color: #08769B;
                selection-color: #FFFFFF;
            }

            QComboBox::drop-down,
            QDateEdit::drop-down {
                background-color: #E7F3F8;
                border: none;
                width: 25px;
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

            QLabel#informacion {
                background-color: #E7F3F8;
                color: #31566A;
                border-radius: 8px;
                padding: 12px;
                font-size: 13px;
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

        """)

        self.actualizar_tamano_panel()

    # ADAPTAR PANEL A LA VENTANA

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

        nuevo_ancho = max(1, nuevo_ancho)

        self.panel.setFixedWidth(nuevo_ancho)

    # ACTUALIZAR SOMBRILLAS DISPONIBLES

    def actualizar_sombrillas(self, sombrillas):

        self.sombrilla.clear()

        for sombrilla in sombrillas:

            self.sombrilla.addItem(
                f"Sombrilla {sombrilla['id']} - Fila {sombrilla['fila']}",
                sombrilla["id"]
            )