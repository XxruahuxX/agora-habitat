from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QComboBox,
    QLineEdit
)

from PyQt6.QtCore import Qt, pyqtSignal


class PaginaReservas(QWidget):

    # Señal que enviará el ID de la reserva seleccionada
    cancelar_solicitada = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaReservas")

        self.lista_reservas = []
        self.filtro_actual = "Todas"

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # SCROLL

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorReservas")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        # CABECERA

        self.titulo = QLabel("Mis reservas")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta y gestiona tus reservas de Ágora Hábitat"
        )
        descripcion.setObjectName("descripcionPagina")

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # FILTROS

        zona_filtros = QHBoxLayout()

        etiqueta_filtro = QLabel("Mostrar:")
        etiqueta_filtro.setObjectName("labelFiltro")

        self.filtro = QComboBox()
        self.filtro.addItems([
            "Todas",
            "Activas",
            "Historial"
        ])

        self.filtro.setMinimumHeight(40)
        self.filtro.setMaximumWidth(200)

        zona_filtros.addWidget(etiqueta_filtro)
        zona_filtros.addWidget(self.filtro)
        zona_filtros.addStretch()

        layout.addLayout(zona_filtros)

        # CONTENEDOR DE TARJETAS

        self.contenedor_tarjetas = QWidget()
        self.contenedor_tarjetas.setObjectName(
            "contenedorTarjetas"
        )

        self.layout_tarjetas = QVBoxLayout(
            self.contenedor_tarjetas
        )

        self.layout_tarjetas.setContentsMargins(0, 0, 0, 0)
        self.layout_tarjetas.setSpacing(15)

        layout.addWidget(self.contenedor_tarjetas)

        layout.addStretch()

        # BOTON VOLVER

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_volver = QPushButton("Volver al inicio")
        self.boton_volver.setObjectName("botonVolver")

        botones.addWidget(self.boton_volver)

        layout.addLayout(botones)

        # COMPATIBILIDAD CON VENTANAPRINCIPAL

        # Estos componentes se mantienen ocultos
        # para no romper las conexiones antiguas.

        self.id_reserva = QLineEdit(self)
        self.id_reserva.hide()

        self.boton_cancelar = QPushButton(self)
        self.boton_cancelar.hide()

        # CONEXION FILTRO

        self.filtro.currentTextChanged.connect(
            self.cambiar_filtro
        )

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaReservas,
            QWidget#contenedorReservas,
            QWidget#contenedorTarjetas {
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

            QLabel#labelFiltro {
                color: #0B2A43;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }

            QComboBox {
                background-color: white;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #0B2A43;
                selection-background-color: #08769B;
                selection-color: white;
            }

            QFrame#tarjetaReserva {
                background-color: white;
                border: 1px solid #E5DDD0;
                border-radius: 14px;
            }

            QLabel#tipoReserva {
                color: #08769B;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#datoReserva {
                color: #34495E;
                font-size: 14px;
                background: transparent;
            }

            QLabel#estadoReserva {
                font-size: 13px;
                font-weight: bold;
                border-radius: 8px;
                padding: 7px 12px;
            }

            QPushButton#botonCancelarTarjeta {
                background-color: #C84C4C;
                color: white;
                border: none;
                border-radius: 9px;
                padding: 10px 18px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton#botonCancelarTarjeta:hover {
                background-color: #A93838;
            }

            QPushButton#botonVolver {
                background-color: white;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton#botonVolver:hover {
                background-color: #E7F3F8;
            }

            QLabel#sinReservas {
                color: #607D8B;
                font-size: 16px;
                background: transparent;
                padding: 30px;
            }

        """)

    # ACTUALIZAR RESERVAS

    def actualizar_reservas(self, reservas):

        self.lista_reservas = list(reservas or [])

        self.mostrar_reservas()

    # CAMBIAR FILTRO

    def cambiar_filtro(self, filtro):

        self.filtro_actual = filtro

        self.mostrar_reservas()

    # MOSTRAR TARJETAS

    def mostrar_reservas(self):

        # ELIMINAR TARJETAS ANTERIORES

        while self.layout_tarjetas.count():

            elemento = self.layout_tarjetas.takeAt(0)

            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        # FILTRAR RESERVAS

        reservas_filtradas = []

        for reserva in self.lista_reservas:

            estado = str(
                reserva.get("estado", "")
            ).upper()

            if self.filtro_actual == "Activas":

                if estado in [
                    "PENDIENTE",
                    "CONFIRMADA",
                    "ACTIVA"
                ]:
                    reservas_filtradas.append(reserva)

            elif self.filtro_actual == "Historial":

                if estado in [
                    "CANCELADA",
                    "FINALIZADA",
                    "COMPLETADA"
                ]:
                    reservas_filtradas.append(reserva)

            else:

                reservas_filtradas.append(reserva)

        # SIN RESERVAS

        if not reservas_filtradas:

            mensaje = QLabel(
                "No hay reservas para mostrar."
            )

            mensaje.setObjectName("sinReservas")
            mensaje.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.layout_tarjetas.addWidget(mensaje)

            return

        # CREAR TARJETAS

        for reserva in reservas_filtradas:

            tarjeta = self.crear_tarjeta(reserva)

            self.layout_tarjetas.addWidget(tarjeta)

    # CREAR TARJETA

    def crear_tarjeta(self, reserva):

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaReserva")

        layout = QVBoxLayout(tarjeta)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(12)

        # DATOS

        reserva_id = str(reserva.get("id", "-"))
        tipo = str(reserva.get("tipo", "-"))
        fecha = str(reserva.get("dia", "-"))
        estado = str(reserva.get("estado", "-")).upper()

        # TITULO

        titulo = QLabel(tipo.replace("_", " ").title())
        titulo.setObjectName("tipoReserva")

        layout.addWidget(titulo)

        # INFORMACION

        label_id = QLabel(f"Identificador: {reserva_id}")
        label_fecha = QLabel(f"Fecha: {fecha}")

        etiquetas = [label_id, label_fecha]

        if tipo == "APARCAMIENTO":

            etiquetas.append(
                QLabel(f"Plaza: {reserva.get('plaza_id', '-')}")
            )

            etiquetas.append(
                QLabel(f"Matrícula: {reserva.get('matricula', '-')}")
            )

        for etiqueta in etiquetas:

            etiqueta.setObjectName("datoReserva")
            etiqueta.setWordWrap(True)

            layout.addWidget(etiqueta)

        # ESTADO

        label_estado = QLabel(estado)
        label_estado.setObjectName("estadoReserva")

        if estado == "CONFIRMADA":

            fondo = "#E3F5ED"
            texto = "#237A57"

        elif estado == "PENDIENTE":

            fondo = "#FFF4DD"
            texto = "#8A5A12"

        elif estado == "CANCELADA":

            fondo = "#FCE8E6"
            texto = "#A93838"

        else:

            fondo = "#EEF1F4"
            texto = "#607D8B"

        label_estado.setStyleSheet(f"""
            background-color: {fondo};
            color: {texto};
            border-radius: 8px;
            padding: 7px 12px;
            font-weight: bold;
        """)

        layout.addWidget(
            label_estado,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        # BOTON CANCELAR

        if estado in ["PENDIENTE", "CONFIRMADA", "ACTIVA"]:

            botones = QHBoxLayout()
            botones.addStretch()

            boton_cancelar = QPushButton(
                "Cancelar reserva"
            )

            boton_cancelar.setObjectName(
                "botonCancelarTarjeta"
            )

            boton_cancelar.clicked.connect(
                lambda checked=False, rid=reserva_id:
                self.cancelar_solicitada.emit(rid)
            )

            botones.addWidget(boton_cancelar)

            layout.addLayout(botones)

        return tarjeta