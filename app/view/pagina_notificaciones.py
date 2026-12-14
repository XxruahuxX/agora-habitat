from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea
)

from PyQt6.QtCore import Qt
from datetime import datetime


class PaginaNotificaciones(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaNotificaciones")

        # LAYOUT PRINCIPAL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # SCROLL

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorNotificaciones")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        # CABECERA

        self.titulo = QLabel("Mis notificaciones")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta los avisos y novedades relacionados "
            "con la playa y tus reservas."
        )

        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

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

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

        # ESTILOS

        self.setStyleSheet("""

            QWidget#paginaNotificaciones,
            QWidget#contenedorNotificaciones,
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

            QFrame#tarjetaNotificacion {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 14px;
            }

            QLabel#mensajeNotificacion {
                color: #0B2A43;
                font-size: 15px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#fechaNotificacion {
                color: #78909C;
                font-size: 13px;
                background: transparent;
            }

            QLabel#estadoNotificacion {
                color: #237A57;
                background-color: #E3F5ED;
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#sinNotificaciones {
                background-color: #FFFFFF;
                color: #607D8B;
                border: 1px solid #E5DDD0;
                border-radius: 14px;
                padding: 30px;
                font-size: 15px;
            }

            QPushButton#botonVolver {
                background-color: #FFFFFF;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton#botonVolver:hover {
                background-color: #E7F3F8;
            }

        """)

    # ==================================================
    # ACTUALIZAR NOTIFICACIONES
    # ==================================================

    def actualizar_notificaciones(self, notificaciones):

        # LIMPIAR TARJETAS ANTERIORES

        while self.layout_tarjetas.count():

            elemento = self.layout_tarjetas.takeAt(0)

            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        # SIN NOTIFICACIONES

        if not notificaciones:

            mensaje = QLabel(
                "No tienes notificaciones por el momento."
            )

            mensaje.setObjectName("sinNotificaciones")
            mensaje.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.layout_tarjetas.addWidget(mensaje)

            return

        # MOSTRAR MAS RECIENTES PRIMERO

        notificaciones_ordenadas = sorted(
            notificaciones,
            key=lambda n: n.get("fecha", ""),
            reverse=True
        )

        # CREAR TARJETAS

        for notificacion in notificaciones_ordenadas:

            tarjeta = self.crear_tarjeta(notificacion)

            self.layout_tarjetas.addWidget(tarjeta)

    # ==================================================
    # CREAR TARJETA
    # ==================================================

    def crear_tarjeta(self, notificacion):

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaNotificacion")

        layout = QVBoxLayout(tarjeta)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(12)

        # MENSAJE

        mensaje = QLabel(
            notificacion.get("mensaje", "")
        )

        mensaje.setObjectName("mensajeNotificacion")
        mensaje.setWordWrap(True)

        layout.addWidget(mensaje)

        # FECHA

        fecha_original = notificacion.get("fecha", "")
        fecha_texto = fecha_original

        try:

            fecha_objeto = datetime.fromisoformat(
                fecha_original
            )

            fecha_texto = fecha_objeto.strftime(
                "%d/%m/%Y · %H:%M"
            )

        except (ValueError, TypeError):
            pass

        fecha = QLabel(f"Fecha: {fecha_texto}")
        fecha.setObjectName("fechaNotificacion")

        layout.addWidget(fecha)

        # ESTADO

        leida = notificacion.get("leida", False)

        estado = QLabel(
            "Leída" if leida else "Sin leer"
        )

        estado.setObjectName("estadoNotificacion")

        if not leida:

            estado.setStyleSheet("""
                background-color: #E7F3F8;
                color: #08769B;
                border-radius: 8px;
                padding: 6px 10px;
                font-weight: bold;
            """)

        layout.addWidget(
            estado,
            alignment=Qt.AlignmentFlag.AlignLeft
        )

        return tarjeta