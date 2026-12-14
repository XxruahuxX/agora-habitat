from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QComboBox,
    QDateEdit,
    QLineEdit,
    QScrollArea,
    QSizePolicy
)

from PyQt6.QtCore import Qt, QDate


class PaginaReservaAparcamiento(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaReservaAparcamiento")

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
        self.contenedor.setObjectName("contenedorAparcamiento")

        layout = QVBoxLayout(self.contenedor)
        layout.setContentsMargins(25, 30, 25, 30)
        layout.setSpacing(20)

        # TITULO

        self.titulo = QLabel("Reservar aparcamiento")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Selecciona una fecha, elige una plaza "
            "disponible e indica la matrícula del vehículo."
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

        # PLAZA

        label_plaza = QLabel("Plaza disponible")
        label_plaza.setObjectName("labelCampo")

        self.plaza = QComboBox()
        self.plaza.setMinimumHeight(45)

        formulario.addWidget(label_plaza)
        formulario.addWidget(self.plaza)

        # MATRICULA

        label_matricula = QLabel("Matrícula del vehículo")
        label_matricula.setObjectName("labelCampo")

        self.matricula = QLineEdit()
        self.matricula.setPlaceholderText("Ejemplo: 1234ABC")
        self.matricula.setMaxLength(10)
        self.matricula.setMinimumHeight(45)

        formulario.addWidget(label_matricula)
        formulario.addWidget(self.matricula)

        # INFORMACION

        informacion = QLabel(
            "Solo aparecerán las plazas disponibles "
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

            QWidget#paginaReservaAparcamiento,
            QWidget#contenedorAparcamiento {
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

            QDateEdit, QComboBox, QLineEdit {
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

    # ACTUALIZAR PLAZAS DISPONIBLES

    def actualizar_plazas(self, plazas):

        self.plaza.clear()

        for plaza in plazas:

            self.plaza.addItem(
                f"Plaza {plaza['id']}",
                plaza["id"]
            )