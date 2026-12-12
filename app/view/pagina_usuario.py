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
    QSizePolicy
)

from PyQt6.QtCore import Qt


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

        # ==================================================
        # TARJETA ESTADO DE LA PLAYA
        # ==================================================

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

        # ==================================================
        # TARJETA SOMBRILLAS
        # ==================================================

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

        # ==================================================
        # TARJETA APARCAMIENTO
        # ==================================================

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

        # ==================================================
        # TARJETA FAROLAS
        # ==================================================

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

        # ==================================================
        # SECCION MIS RESERVAS
        # ==================================================

        titulo_reservas = QLabel("Mis próximas reservas")
        titulo_reservas.setObjectName("tituloSeccion")

        layout.addWidget(titulo_reservas)

        tarjeta_reservas = QFrame()
        tarjeta_reservas.setObjectName("tarjeta")

        layout_reservas = QVBoxLayout(tarjeta_reservas)
        layout_reservas.setContentsMargins(20, 15, 20, 15)

        self.lista_reservas = QTextEdit()
        self.lista_reservas.setObjectName("listaReservas")
        self.lista_reservas.setReadOnly(True)

        self.lista_reservas.setPlaceholderText(
            "Todavía no tienes reservas."
        )

        self.lista_reservas.setMinimumHeight(140)

        layout_reservas.addWidget(self.lista_reservas)

        layout.addWidget(tarjeta_reservas)

        layout.addStretch()

        # ==================================================
        # BOTONES ANTIGUOS OCULTOS
        # ==================================================

        # Se conservan porque VentanaPrincipal
        # sigue utilizando sus conexiones.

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

    # ==================================================
    # ACTUALIZAR USUARIO
    # ==================================================

    def actualizar_usuario(self, usuario):

        self.titulo.setText(
            f"Bienvenido, {usuario['nombre']}"
        )

    # ==================================================
    # ACTUALIZAR ESTADO PLAYA
    # ==================================================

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

    # ==================================================
    # ACTUALIZAR SOMBRILLAS
    # ==================================================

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

    # ==================================================
    # ACTUALIZAR APARCAMIENTO
    # ==================================================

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

    # ==================================================
    # ACTUALIZAR FAROLAS
    # ==================================================

    def actualizar_farolas(self, estado):

        self.estado_farolas.setText(
            f"Estado: {estado}"
        )

    # ==================================================
    # ACTUALIZAR RESERVAS
    # ==================================================

    def actualizar_reservas(self, reservas):

        if not reservas:

            self.lista_reservas.setText(
                "No tienes reservas."
            )

            return

        texto = ""

        for reserva in reservas:

            texto += f"ID: {reserva['id']}\n"
            texto += f"Tipo: {reserva['tipo']}\n"
            texto += f"Estado: {reserva['estado']}\n"
            texto += f"Fecha: {reserva['dia']}\n\n"

        self.lista_reservas.setText(texto)

    # ==================================================
    # ACTUALIZAR NOTIFICACIONES
    # ==================================================

    def actualizar_notificaciones(self, cantidad):

        if cantidad > 0:

            self.boton_notificaciones.setText(
                f"Mis Notificaciones ({cantidad} sin leer)"
            )

        else:

            self.boton_notificaciones.setText(
                "Mis Notificaciones"
            )