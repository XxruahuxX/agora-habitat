from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt

from app.view.estilo_admin import (
    ESTILO_ADMIN, COLOR_BANDERA, crear_tarjeta, crear_pastilla, cambiar_tono,
    crear_separador, fila_clave_valor
)

ORIGENES = {
    "SENSOR": "sensor",
    "REGLA_AUTOMATICA": "regla automática",
    "SOCORRISTA_MANUAL": "socorrista (manual)",
}

NOMBRES_RESERVA = [
    ("ACCESO", "Acceso"),
    ("SOMBRILLA", "Sombrillas"),
    ("APARCAMIENTO", "Aparcamiento"),
]


class TarjetaKpi(QFrame):
    """Tarjeta pequeña con etiqueta, valor grande y detalle."""

    def __init__(self, etiqueta):
        super().__init__()
        self.setObjectName("tarjeta")
        self.setMinimumHeight(115)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 16, 22, 16)
        layout.setSpacing(4)

        cabecera = QHBoxLayout()
        texto = QLabel(etiqueta)
        texto.setObjectName("etiquetaKpi")
        cabecera.addWidget(texto)
        cabecera.addStretch()
        self.pastilla = crear_pastilla("", "ambar")
        self.pastilla.hide()
        cabecera.addWidget(self.pastilla)
        layout.addLayout(cabecera)

        fila = QHBoxLayout()
        fila.setSpacing(8)
        self.valor = QLabel("0")
        self.valor.setObjectName("valorKpi")
        self.detalle = QLabel("")
        self.detalle.setObjectName("detalleKpi")
        fila.addWidget(self.valor)
        fila.addWidget(self.detalle, 0, Qt.AlignmentFlag.AlignBottom)
        fila.addStretch()
        layout.addLayout(fila)

    def poner(self, valor, detalle=""):
        self.valor.setText(str(valor))
        self.detalle.setText(detalle)

    def poner_pastilla(self, texto, tono):
        cambiar_tono(self.pastilla, texto, tono)
        self.pastilla.show()


class PaginaAdmin(QWidget):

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
        layout.setSpacing(22)

        # CABECERA

        cabecera = QHBoxLayout()
        textos = QVBoxLayout()
        textos.setSpacing(2)

        self.titulo = QLabel("Panel de administración")
        self.titulo.setObjectName("tituloPagina")

        self.subtitulo = QLabel("Tiempo real")
        self.subtitulo.setObjectName("subtituloPagina")

        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)

        self.boton_gestion_personal = QPushButton("+ Nuevo personal")
        self.boton_gestion_personal.setObjectName("botonPrincipal")
        self.boton_gestion_personal.setCursor(Qt.CursorShape.PointingHandCursor)

        self.boton_gestion_usuarios = QPushButton("Gestionar usuarios")
        self.boton_gestion_usuarios.setObjectName("botonSecundario")
        self.boton_gestion_usuarios.setCursor(Qt.CursorShape.PointingHandCursor)

        cabecera.addLayout(textos)
        cabecera.addStretch()
        cabecera.addWidget(self.boton_gestion_usuarios)
        cabecera.addWidget(self.boton_gestion_personal)
        layout.addLayout(cabecera)

        # FILA DE INDICADORES

        fila_kpi = QHBoxLayout()
        fila_kpi.setSpacing(18)

        self.kpi_ocupacion = TarjetaKpi("Ocupación playa")
        self.kpi_bandera = TarjetaKpi("Bandera")
        self.kpi_sombrillas = TarjetaKpi("Sombrillas")
        self.kpi_aparcamiento = TarjetaKpi("Aparcamiento")
        self.kpi_usuarios = TarjetaKpi("Usuarios")

        for tarjeta in (self.kpi_ocupacion, self.kpi_bandera, self.kpi_sombrillas,
                        self.kpi_aparcamiento, self.kpi_usuarios):
            fila_kpi.addWidget(tarjeta, 1)

        layout.addLayout(fila_kpi)

        # FILA DE DETALLE

        fila_detalle = QHBoxLayout()
        fila_detalle.setSpacing(18)

        # Sensores

        tarjeta_sensores, layout_sensores = crear_tarjeta("Sensores y farolas")

        fila, self.max_viento = fila_clave_valor("Viento máximo", "0 km/h")
        layout_sensores.addLayout(fila)
        fila, self.media_viento = fila_clave_valor("Viento medio", "0 km/h")
        layout_sensores.addLayout(fila)
        fila, self.umbral_viento = fila_clave_valor("Umbral de viento", "-")
        layout_sensores.addLayout(fila)
        layout_sensores.addWidget(crear_separador())
        fila, self.media_luz = fila_clave_valor("Luz media", "0 lux")
        layout_sensores.addLayout(fila)

        fila_farolas = QHBoxLayout()
        texto_farolas = QLabel("Farolas")
        texto_farolas.setObjectName("textoFila")
        self.estado_farolas = crear_pastilla("Apagadas", "gris")
        fila_farolas.addWidget(texto_farolas)
        fila_farolas.addStretch()
        fila_farolas.addWidget(self.estado_farolas)
        layout_sensores.addLayout(fila_farolas)

        layout_sensores.addStretch()

        # Ultimas alertas

        tarjeta_alertas, layout_alertas = crear_tarjeta("Últimas banderas y alertas")

        self.lista_alertas = QVBoxLayout()
        self.lista_alertas.setSpacing(10)
        layout_alertas.addLayout(self.lista_alertas)
        layout_alertas.addStretch()

        self.alertas = QLabel("0 alertas registradas")
        self.alertas.setObjectName("notaPie")
        layout_alertas.addWidget(self.alertas)

        # Reservas

        tarjeta_reservas, layout_reservas = crear_tarjeta("Reservas activas")

        self.valores_reserva = {}
        for clave, texto in NOMBRES_RESERVA:
            fila, valor = fila_clave_valor(texto)
            layout_reservas.addLayout(fila)
            self.valores_reserva[clave] = valor

        layout_reservas.addWidget(crear_separador())
        fila, self.reservas = fila_clave_valor("Reservas totales")
        layout_reservas.addLayout(fila)

        nota_reservas = QLabel("Activas = pendientes o confirmadas.")
        nota_reservas.setObjectName("notaPie")
        layout_reservas.addStretch()
        layout_reservas.addWidget(nota_reservas)

        fila_detalle.addWidget(tarjeta_sensores, 3)
        fila_detalle.addWidget(tarjeta_alertas, 4)
        fila_detalle.addWidget(tarjeta_reservas, 3)

        layout.addLayout(fila_detalle)
        layout.addStretch()

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

    # DATOS DEL ADMINISTRADOR

    def actualizar_usuario(self, usuario):
        self.titulo.setText(f"Hola, {usuario['nombre']}")

    # ESTADISTICAS DEL HISTORIAL

    def actualizar_estadisticas(self, usuarios, reservas, alertas, max_viento,
                                media_viento, media_luz, estado_farolas):

        self.kpi_usuarios.poner(usuarios, "registrados")
        self.reservas.setText(str(reservas))
        self.max_viento.setText(f"{max_viento} km/h")
        self.media_viento.setText(f"{media_viento} km/h")
        self.media_luz.setText(f"{media_luz} lux")

        if estado_farolas == "ENCENDIDAS":
            cambiar_tono(self.estado_farolas, "Encendidas", "ambar")
        else:
            cambiar_tono(self.estado_farolas, "Apagadas", "gris")

        self.subtitulo.setText(
            f"Tiempo real · actualizado a las {datetime.now().strftime('%H:%M')}"
        )

    # ESTADO DE LA PLAYA, SOMBRILLAS, PLAZAS, RESERVAS Y ALERTAS

    def actualizar_resumen(self, playa, configuracion, sombrillas, plazas, reservas, alertas):

        # Ocupacion

        aforo = playa["estado"].get("aforo_actual", 0)
        maximo = configuracion.get("aforo_maximo", 0)
        self.kpi_ocupacion.poner(aforo, f"de {maximo} personas")

        if maximo:
            porcentaje = round(aforo / maximo * 100)
            tono = "verde" if porcentaje < 60 else "ambar" if porcentaje < 90 else "rojo"
            self.kpi_ocupacion.poner_pastilla(f"{porcentaje} %", tono)

        # Bandera

        bandera = playa["estado"].get("bandera", "VERDE")
        color = COLOR_BANDERA.get(bandera, "#0B2A43")
        self.kpi_bandera.valor.setStyleSheet(f"color: {color};")
        self.kpi_bandera.poner(f"⚑ {bandera.capitalize()}")

        # Sombrillas y aparcamiento

        abiertas = len([s for s in sombrillas if s["estado"] != "CERRADA"])
        self.kpi_sombrillas.poner(abiertas, f"abiertas de {len(sombrillas)}")

        ocupadas = len([p for p in plazas if p["estado"] != "LIBRE"])
        self.kpi_aparcamiento.poner(ocupadas, f"de {len(plazas)} ocupadas")

        # Umbral de viento

        self.umbral_viento.setText(f"{configuracion.get('umbral_viento_kmh', '-')} km/h")

        # Reservas activas por tipo

        activas = [r for r in reservas if r["estado"] in ("PENDIENTE", "CONFIRMADA")]
        for clave, etiqueta in self.valores_reserva.items():
            etiqueta.setText(str(len([r for r in activas if r["tipo"] == clave])))

        # Ultimas alertas (las 5 mas recientes)

        self.vaciar_lista_alertas()

        self.alertas.setText(f"{len(alertas)} alertas registradas")

        recientes = sorted(alertas, key=lambda a: a["hora"], reverse=True)[:5]

        if not recientes:
            vacio = QLabel("Sin alertas registradas.")
            vacio.setObjectName("horaFila")
            self.lista_alertas.addWidget(vacio)

        for alerta in recientes:
            self.lista_alertas.addLayout(self.crear_fila_alerta(alerta))

    def crear_fila_alerta(self, alerta):
        fila = QHBoxLayout()
        fila.setSpacing(10)

        color = COLOR_BANDERA.get(alerta["nivel"], "#607D8B")
        icono = QLabel("⚑")
        icono.setStyleSheet(f"color: {color}; font-size: 18px; border: none;")
        icono.setFixedWidth(18)

        origen = ORIGENES.get(alerta["origen"], alerta["origen"].lower())
        texto = QLabel(f"{alerta['descripcion']} · {origen}")
        texto.setObjectName("textoFila")
        texto.setWordWrap(True)

        hora = QLabel(f"{alerta['hora'][8:10]}/{alerta['hora'][5:7]} {alerta['hora'][11:16]}")
        hora.setObjectName("horaFila")

        fila.addWidget(icono, 0, Qt.AlignmentFlag.AlignTop)
        fila.addWidget(texto, 1)
        fila.addWidget(hora, 0, Qt.AlignmentFlag.AlignTop)
        return fila

    def vaciar_lista_alertas(self):
        while self.lista_alertas.count():
            elemento = self.lista_alertas.takeAt(0)
            if elemento.widget():
                elemento.widget().deleteLater()
            elif elemento.layout():
                hijo = elemento.layout()
                while hijo.count():
                    sub = hijo.takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()
                hijo.deleteLater()
