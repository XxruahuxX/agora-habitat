from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QTextEdit,
    QScrollArea,
    QSizePolicy,
    QLayout
)

from PyQt6.QtCore import Qt
from datetime import date


class PaginaUsuario(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaUsuario")

        # ESTILOS GENERALES

        self.setStyleSheet("""
            QWidget#paginaUsuario {
                background-color: #FBF8F1;
            }

            QScrollArea#scrollUsuario {
                background-color: #FBF8F1;
                border: none;
            }

            QWidget#contenedorUsuario {
                background-color: #FBF8F1;
            }

            QLabel#tituloUsuario {
                color: #08769B;
                font-size: 30px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#subtituloUsuario {
                color: #607D8B;
                font-size: 15px;
                background: transparent;
            }

            QLabel#tituloSeccion {
                color: #0B2A43;
                font-size: 19px;
                font-weight: bold;
                background: transparent;
            }

            QFrame#tarjeta {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 15px;
            }

            QLabel#tituloTarjeta {
                color: #08769B;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#datoTarjeta {
                color: #34495E;
                font-size: 15px;
                background: transparent;
            }

            QLabel#estadoTiempoReal {
                background-color: #E3F5ED;
                color: #237A57;
                border-radius: 10px;
                padding: 8px 15px;
                font-size: 13px;
                font-weight: bold;
            }

            QTextEdit#listaReservas {
                background-color: #FFFFFF;
                color: #34495E;
                border: none;
                font-size: 14px;
                padding: 5px;
            }
            QWidget#contenedorProximasReservas {
                background-color: transparent;
            }

            QFrame#tarjetaProximaReserva {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 14px;
            }

            QLabel#tipoProximaReserva {
                color: #08769B;
                font-size: 17px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#datoProximaReserva {
                color: #34495E;
                font-size: 14px;
                background: transparent;
            }

            QLabel#estadoProximaReserva {
                font-size: 12px;
                font-weight: bold;
                border-radius: 8px;
                padding: 7px 10px;
            }

            QLabel#sinProximasReservas {
                background-color: #FFFFFF;
                color: #607D8B;
                border: 1px solid #E5DDD0;
                border-radius: 14px;
                padding: 25px;
                font-size: 15px;
            }
        """)

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # SCROLL

        scroll = QScrollArea()
        scroll.setObjectName("scrollUsuario")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # CONTENEDOR

        contenedor = QWidget()
        contenedor.setObjectName("contenedorUsuario")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 35)
        layout.setSpacing(25)

        # CABECERA

        cabecera = QHBoxLayout()
        cabecera.setSpacing(15)

        textos_cabecera = QVBoxLayout()
        textos_cabecera.setSpacing(8)

        self.titulo = QLabel("Bienvenido")
        self.titulo.setObjectName("tituloUsuario")

        self.subtitulo = QLabel(
            "Consulta el estado de la playa y gestiona tus reservas"
        )

        self.subtitulo.setObjectName("subtituloUsuario")
        self.subtitulo.setWordWrap(True)

        textos_cabecera.addWidget(self.titulo)
        textos_cabecera.addWidget(self.subtitulo)

        cabecera.addLayout(textos_cabecera)
        cabecera.addStretch()

        # INDICADOR DE TIEMPO REAL

        self.indicador = QLabel("● Datos en tiempo real")
        self.indicador.setObjectName("estadoTiempoReal")

        cabecera.addWidget(
            self.indicador,
            alignment=Qt.AlignmentFlag.AlignTop
        )

        layout.addLayout(cabecera)

        # TITULO DE SECCION

        titulo_estado = QLabel("Resumen de la playa")
        titulo_estado.setObjectName("tituloSeccion")

        layout.addWidget(titulo_estado)

        # CUADRICULA DE TARJETAS

        self.grid_tarjetas = QGridLayout()
        self.grid_tarjetas.setSpacing(20)

        self.grid_tarjetas.setColumnStretch(0, 1)
        self.grid_tarjetas.setColumnStretch(1, 1)

        # TARJETA ESTADO DE LA PLAYA

        tarjeta_playa = QFrame()
        tarjeta_playa.setObjectName("tarjeta")

        layout_playa = QVBoxLayout(tarjeta_playa)
        layout_playa.setContentsMargins(25, 22, 25, 22)
        layout_playa.setSpacing(14)

        titulo_playa = QLabel("Estado de la playa")
        titulo_playa.setObjectName("tituloTarjeta")

        self.bandera = QLabel("Bandera: -")
        self.aforo = QLabel("Aforo: -")
        self.viento = QLabel("Viento: -")
        self.luz = QLabel("Luz: -")

        layout_playa.addWidget(titulo_playa)

        for dato in [
            self.bandera,
            self.aforo,
            self.viento,
            self.luz
        ]:
            dato.setObjectName("datoTarjeta")
            layout_playa.addWidget(dato)

        layout_playa.addStretch()

        # TARJETA SOMBRILLAS

        tarjeta_sombrillas = QFrame()
        tarjeta_sombrillas.setObjectName("tarjeta")

        layout_sombrillas = QVBoxLayout(tarjeta_sombrillas)
        layout_sombrillas.setContentsMargins(25, 22, 25, 22)
        layout_sombrillas.setSpacing(14)

        titulo_sombrillas = QLabel("Sombrillas")
        titulo_sombrillas.setObjectName("tituloTarjeta")

        self.libres = QLabel("Sombrillas libres: 0")
        self.reservadas = QLabel("Sombrillas reservadas: 0")
        self.cerradas = QLabel("Sombrillas cerradas: 0")

        layout_sombrillas.addWidget(titulo_sombrillas)

        for dato in [
            self.libres,
            self.reservadas,
            self.cerradas
        ]:
            dato.setObjectName("datoTarjeta")
            layout_sombrillas.addWidget(dato)

        layout_sombrillas.addStretch()

        # TARJETA APARCAMIENTO

        tarjeta_aparcamiento = QFrame()
        tarjeta_aparcamiento.setObjectName("tarjeta")

        layout_aparcamiento = QVBoxLayout(tarjeta_aparcamiento)
        layout_aparcamiento.setContentsMargins(25, 22, 25, 22)
        layout_aparcamiento.setSpacing(14)

        titulo_aparcamiento = QLabel("Aparcamiento")
        titulo_aparcamiento.setObjectName("tituloTarjeta")

        self.plazas_libres = QLabel("Plazas libres: 0")
        self.plazas_ocupadas = QLabel("Plazas ocupadas: 0")
        self.plazas_reservadas = QLabel("Plazas reservadas: 0")

        layout_aparcamiento.addWidget(titulo_aparcamiento)

        for dato in [
            self.plazas_libres,
            self.plazas_ocupadas,
            self.plazas_reservadas
        ]:
            dato.setObjectName("datoTarjeta")
            layout_aparcamiento.addWidget(dato)

        layout_aparcamiento.addStretch()

        # TARJETA FAROLAS

        tarjeta_farolas = QFrame()
        tarjeta_farolas.setObjectName("tarjeta")

        layout_farolas = QVBoxLayout(tarjeta_farolas)
        layout_farolas.setContentsMargins(25, 22, 25, 22)
        layout_farolas.setSpacing(14)

        titulo_farolas = QLabel("Iluminación de la playa")
        titulo_farolas.setObjectName("tituloTarjeta")

        self.estado_farolas = QLabel("Estado: APAGADAS")
        self.estado_farolas.setObjectName("datoTarjeta")

        descripcion_farolas = QLabel(
            "Estado actual de las farolas inteligentes"
        )

        descripcion_farolas.setObjectName("datoTarjeta")
        descripcion_farolas.setWordWrap(True)

        layout_farolas.addWidget(titulo_farolas)
        layout_farolas.addWidget(self.estado_farolas)
        layout_farolas.addWidget(descripcion_farolas)
        layout_farolas.addStretch()

        # AÑADIR TARJETAS A LA CUADRICULA

        self.grid_tarjetas.addWidget(
            tarjeta_playa, 0, 0
        )

        self.grid_tarjetas.addWidget(
            tarjeta_sombrillas, 0, 1
        )

        self.grid_tarjetas.addWidget(
            tarjeta_aparcamiento, 1, 0
        )

        self.grid_tarjetas.addWidget(
            tarjeta_farolas, 1, 1
        )

        layout.addLayout(self.grid_tarjetas)


        # MIS PROXIMAS RESERVAS

        cabecera_reservas = QHBoxLayout()

        titulo_reservas = QLabel("Mis próximas reservas")
        titulo_reservas.setObjectName("tituloSeccion")

        cabecera_reservas.addWidget(titulo_reservas)
        cabecera_reservas.addStretch()

        # CONTENEDOR DE TARJETAS

        self.contenedor_reservas = QWidget()
        self.contenedor_reservas.setObjectName(
            "contenedorProximasReservas"
        )

        self.layout_reservas = QGridLayout(
            self.contenedor_reservas
             )

        self.layout_reservas.setContentsMargins(0, 0, 0, 0)
        self.layout_reservas.setSpacing(15)

        layout.addLayout(cabecera_reservas)
        layout.addWidget(self.contenedor_reservas)

        # GUARDAR RESERVAS PARA REORGANIZARLAS
        self.proximas_reservas = []
        self.disposicion_reservas = "horizontal"

        layout.addStretch()


        self.boton_reservas = QPushButton("Mis Reservas")
        self.boton_acceso = QPushButton("Reservar Acceso a la Playa")
        self.boton_sombrilla = QPushButton("Reservar Sombrilla")
        self.boton_aparcamiento = QPushButton("Reservar Aparcamiento")
        self.boton_estado_playa = QPushButton("Estado Playa")
        self.boton_perfil = QPushButton("Perfil")
        self.boton_notificaciones = QPushButton("Mis Notificaciones")

        self.botones_ocultos = [
            self.boton_reservas,
            self.boton_acceso,
            self.boton_sombrilla,
            self.boton_aparcamiento,
            self.boton_estado_playa,
            self.boton_perfil,
            self.boton_notificaciones
        ]

        for boton in self.botones_ocultos:
            boton.setParent(self)
            boton.hide()

        # FINALIZAR

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

    # ACTUALIZAR USUARIO


    def actualizar_usuario(self, usuario):

        self.titulo.setText(
            f"Bienvenido, {usuario['nombre']}"
        )


    # ACTUALIZAR ESTADO PLAYA

    def actualizar_estado_playa(
        self,
        bandera,
        aforo,
        viento,
        luz
    ):

        self.bandera.setText(
            f"Bandera: {bandera}"
        )

        self.aforo.setText(
            f"Aforo: {aforo}"
        )

        self.viento.setText(
            f"Viento: {viento} km/h"
        )

        self.luz.setText(
            f"Luz: {luz} lux"
        )

    # ACTUALIZAR SOMBRILLAS

    def actualizar_sombrillas(
        self,
        libres,
        reservadas,
        cerradas
    ):

        self.libres.setText(
            f"Sombrillas libres: {libres}"
        )

        self.reservadas.setText(
            f"Sombrillas reservadas: {reservadas}"
        )

        self.cerradas.setText(
            f"Sombrillas cerradas: {cerradas}"
        )

    # ACTUALIZAR APARCAMIENTO

    def actualizar_plazas(
        self,
        libres,
        ocupadas,
        reservadas
    ):

        self.plazas_libres.setText(
            f"Plazas libres: {libres}"
        )

        self.plazas_ocupadas.setText(
            f"Plazas ocupadas: {ocupadas}"
        )

        self.plazas_reservadas.setText(
            f"Plazas reservadas: {reservadas}"
        )

    # ACTUALIZAR FAROLAS

    def actualizar_farolas(self, estado):

        self.estado_farolas.setText(
            f"Estado: {estado}"
        )

    # ACTUALIZAR RESERVAS

    # ==================================================
    # ACTUALIZAR PROXIMAS RESERVAS
    # ==================================================

    def actualizar_reservas(self, reservas):

        hoy = date.today()

        proximas = []

        for reserva in reservas:

            estado = str(
                reserva.get("estado", "")
            ).upper()

            if estado not in ("CONFIRMADA", "PENDIENTE"):
                continue

            try:
                fecha = date.fromisoformat(
                    reserva["dia"]
                )

            except (ValueError, TypeError, KeyError):
                continue

            if fecha < hoy:
                continue

            proximas.append(reserva)

        # ORDENAR POR FECHA

        proximas.sort(
            key=lambda r: r["dia"]
        )

        # MOSTRAR MAXIMO 3

        self.proximas_reservas = proximas[:3]

        self.mostrar_tarjetas_reservas()

    # CREAR TARJETA INDIVIDUAL

    def crear_tarjeta_reserva(self, reserva):

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaProximaReserva")

        tarjeta.setMinimumHeight(150)

        layout = QVBoxLayout(tarjeta)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        tipo = reserva.get("tipo", "")
        fecha = reserva.get("dia", "-")
        estado = reserva.get("estado", "")

        # TITULO

        nombres = {
            "ACCESO": "Acceso a la playa",
            "SOMBRILLA": "Reserva de sombrilla",
            "APARCAMIENTO": "Reserva de aparcamiento"
        }

        titulo = QLabel(
            nombres.get(tipo, tipo.replace("_", " ").title())
        )

        titulo.setObjectName("tipoProximaReserva")
        titulo.setWordWrap(True)

        layout.addWidget(titulo)

        # FECHA

        fecha_texto = fecha

        try:
            fecha_objeto = date.fromisoformat(fecha)
            fecha_texto = fecha_objeto.strftime("%d/%m/%Y")
        except (ValueError, TypeError):
            pass

        label_fecha = QLabel(f"Fecha: {fecha_texto}")
        label_fecha.setObjectName("datoProximaReserva")

        layout.addWidget(label_fecha)

        # INFORMACION ESPECIFICA

        if tipo == "SOMBRILLA":

            detalle = QLabel(
                f"Sombrilla: {reserva.get('sombrilla_id', '-')}"
            )

            detalle.setObjectName("datoProximaReserva")
            layout.addWidget(detalle)

        elif tipo == "APARCAMIENTO":

            detalle = QLabel(
                f"Plaza: {reserva.get('plaza_id', '-')}"
            )

            detalle.setObjectName("datoProximaReserva")
            layout.addWidget(detalle)

        elif tipo == "ACCESO":

            detalle = QLabel(
                f"Personas: {reserva.get('personas', '-')}"
            )

            detalle.setObjectName("datoProximaReserva")
            layout.addWidget(detalle)

        layout.addStretch()

        # ESTADO

        label_estado = QLabel(estado)
        label_estado.setObjectName("estadoProximaReserva")

        if estado == "CONFIRMADA":

            fondo = "#E3F5ED"
            texto = "#237A57"

        else:

            fondo = "#FFF4DD"
            texto = "#8A5A12"

        label_estado.setStyleSheet(f"""
            background-color: {fondo};
            color: {texto};
            border-radius: 8px;
            padding: 7px 10px;
            font-size: 12px;
            font-weight: bold;
        """)

        layout.addWidget(
            label_estado,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        return tarjeta

    # MOSTRAR TARJETAS
    def mostrar_tarjetas_reservas(self):

        while self.layout_reservas.count():

            elemento = self.layout_reservas.takeAt(0)

            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        if not self.proximas_reservas:

            mensaje = QLabel("No tienes próximas reservas.")
            mensaje.setObjectName("sinProximasReservas")
            mensaje.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.layout_reservas.addWidget(mensaje, 0, 0)
            return

        columnas = 1 if self.width() < 850 else 3

        for indice, reserva in enumerate(self.proximas_reservas):

            tarjeta = self.crear_tarjeta_reserva(reserva)

            fila = indice // columnas
            columna = indice % columnas

            self.layout_reservas.addWidget(
                tarjeta,
                fila,
                columna
            )

        for columna in range(columnas):
            self.layout_reservas.setColumnStretch(columna, 1)

    def resizeEvent(self, event):

        super().resizeEvent(event)

        nueva_disposicion = (
            "vertical" if self.width() < 850 else "horizontal"
        )

        if nueva_disposicion != self.disposicion_reservas:

            self.disposicion_reservas = nueva_disposicion
            self.mostrar_tarjetas_reservas()
            
    # ACTUALIZAR NOTIFICACIONES

    def actualizar_notificaciones(self, cantidad):

        if cantidad > 0:

            self.boton_notificaciones.setText(
                f"Mis Notificaciones ({cantidad} sin leer)"
            )

        else:

            self.boton_notificaciones.setText(
                "Mis Notificaciones"
            )