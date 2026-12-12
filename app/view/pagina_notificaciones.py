from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QFrame
)


class PaginaNotificaciones(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaNotificaciones")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        # TITULO

        self.titulo = QLabel("Mis notificaciones")
        self.titulo.setObjectName("tituloPagina")

        descripcion = QLabel(
            "Consulta las alertas y avisos relacionados "
            "con la playa y tus reservas."
        )
        descripcion.setObjectName("descripcionPagina")
        descripcion.setWordWrap(True)

        layout.addWidget(self.titulo)
        layout.addWidget(descripcion)

        # PANEL

        panel = QFrame()
        panel.setObjectName("panelNotificaciones")

        layout_panel = QVBoxLayout(panel)
        layout_panel.setContentsMargins(25, 25, 25, 25)
        layout_panel.setSpacing(15)

        titulo_panel = QLabel("Centro de notificaciones")
        titulo_panel.setObjectName("tituloPanel")

        layout_panel.addWidget(titulo_panel)

        self.notificaciones = QTextEdit()
        self.notificaciones.setObjectName("textoNotificaciones")
        self.notificaciones.setReadOnly(True)

        layout_panel.addWidget(self.notificaciones)

        # BOTON VOLVER

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_volver = QPushButton("Volver")
        self.boton_volver.setObjectName("botonSecundario")

        botones.addWidget(self.boton_volver)

        layout_panel.addLayout(botones)

        layout.addWidget(panel)

        self.setStyleSheet("""
            QWidget#paginaNotificaciones {
                background-color: #FBF8F1;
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

            QFrame#panelNotificaciones {
                background-color: white;
                border: 1px solid #E5DDD0;
                border-radius: 16px;
            }

            QLabel#tituloPanel {
                color: #0B2A43;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }

            QTextEdit#textoNotificaciones {
                background-color: #F8FAFC;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 10px;
                padding: 15px;
                font-size: 14px;
            }

            QPushButton#botonSecundario {
                background-color: white;
                color: #08769B;
                border: 1px solid #08769B;
                border-radius: 10px;
                padding: 12px 20px;
            }

            QPushButton#botonSecundario:hover {
                background-color: #E7F3F8;
            }
        """)

    def actualizar_notificaciones(self, notificaciones):

        if not notificaciones:

            self.notificaciones.setText(
                "No tienes notificaciones."
            )
            return

        texto = ""

        for notificacion in notificaciones:

            texto += f"ID: {notificacion['id']}\n"
            texto += f"Fecha: {notificacion['fecha']}\n"
            texto += f"Mensaje: {notificacion['mensaje']}\n"
            texto += "\n------------------\n\n"

        self.notificaciones.setText(texto)