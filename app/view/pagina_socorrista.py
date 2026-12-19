
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame
)
from PyQt6.QtCore import Qt


class PaginaSocorrista(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FA;
                color: #17324D;
                font-family: Arial;
            }
            QLabel {
                background-color: transparent;
            }

            QFrame#tarjeta {
                background-color: #F4F7FA;
                border: 1px solid #E1E8EF;
                border-radius: 14px;
            }

            QLabel#titulo {
                color: #17324D;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#subtitulo {
                color: #718096;
                font-size: 13px;
            }

            QLabel#seccion {
                color: #17324D;
                font-size: 17px;
                font-weight: bold;
            }

            QLabel#etiqueta {
                color: #718096;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#valor {
                color: #17324D;
                font-size: 25px;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 22, 25, 22)
        layout.setSpacing(14)

        # CABECERA

        self.titulo = QLabel("Estado de la playa")
        self.titulo.setObjectName("titulo")

        self.subtitulo = QLabel(
            "Panel de supervisión y control de las instalaciones"
        )
        self.subtitulo.setObjectName("subtitulo")

        layout.addWidget(self.titulo)
        layout.addWidget(self.subtitulo)

        # ESTADO DE LA PLAYA

        seccion = QLabel("Condiciones de la playa")
        seccion.setObjectName("seccion")
        layout.addWidget(seccion)

        grid = QGridLayout()
        grid.setSpacing(12)

        self.bandera = self.crear_tarjeta(
            grid, 0, 0, "BANDERA", "SIN DATOS"
        )

        self.aforo = self.crear_tarjeta(
            grid, 0, 1, "AFORO ACTUAL", "0"
        )

        self.viento = self.crear_tarjeta(
            grid, 1, 0, "VELOCIDAD DEL VIENTO", "0 km/h"
        )

        self.luz = self.crear_tarjeta(
            grid, 1, 1, "NIVEL DE LUZ", "0 lux"
        )

        layout.addLayout(grid)

        # SOMBRILLAS

        seccion_sombrillas = QLabel("Control de sombrillas")
        seccion_sombrillas.setObjectName("seccion")
        layout.addWidget(seccion_sombrillas)

        fila = QHBoxLayout()
        fila.setSpacing(12)

        self.libres = self.crear_tarjeta_horizontal(
            fila, "LIBRES", "0"
        )

        self.reservadas = self.crear_tarjeta_horizontal(
            fila, "RESERVADAS", "0"
        )

        self.cerradas = self.crear_tarjeta_horizontal(
            fila, "CERRADAS", "0"
        )

        layout.addLayout(fila)

        # ALERTAS Y FAROLAS

        fila_inferior = QHBoxLayout()
        fila_inferior.setSpacing(12)

        tarjeta_alertas = QFrame()
        tarjeta_alertas.setObjectName("tarjeta")

        contenido_alertas = QVBoxLayout(tarjeta_alertas)
        contenido_alertas.setContentsMargins(16, 14, 16, 14)

        titulo_alertas = QLabel("Alertas registradas")
        titulo_alertas.setObjectName("seccion")

        self.total_alertas = QLabel("0")
        self.total_alertas.setObjectName("valor")

        self.ultima_alerta = QLabel("Última alerta: -")
        self.ultima_alerta.setWordWrap(True)

        contenido_alertas.addWidget(titulo_alertas)
        contenido_alertas.addWidget(self.total_alertas)
        contenido_alertas.addWidget(self.ultima_alerta)

        tarjeta_farolas = QFrame()
        tarjeta_farolas.setObjectName("tarjeta")

        contenido_farolas = QVBoxLayout(tarjeta_farolas)
        contenido_farolas.setContentsMargins(16, 14, 16, 14)

        titulo_farolas = QLabel("Iluminación")
        titulo_farolas.setObjectName("seccion")

        self.estado_farolas = QLabel("APAGADAS")
        self.estado_farolas.setObjectName("valor")

        contenido_farolas.addWidget(titulo_farolas)
        contenido_farolas.addWidget(self.estado_farolas)

        fila_inferior.addWidget(tarjeta_alertas)
        fila_inferior.addWidget(tarjeta_farolas)

        layout.addLayout(fila_inferior)
        layout.addStretch()

    # CREAR TARJETAS

    def crear_tarjeta(self, grid, fila, columna, titulo, valor):

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjeta")
        tarjeta.setMinimumHeight(100)

        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(16, 12, 16, 12)
        contenido.setSpacing(8)

        etiqueta = QLabel(titulo)
        etiqueta.setObjectName("etiqueta")

        dato = QLabel(valor)
        dato.setObjectName("valor")
        dato.setWordWrap(True)

        contenido.addWidget(etiqueta)
        contenido.addWidget(dato)

        grid.addWidget(tarjeta, fila, columna)

        return dato

    def crear_tarjeta_horizontal(self, layout, titulo, valor):

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjeta")
        tarjeta.setMinimumHeight(85)

        contenido = QVBoxLayout(tarjeta)
        contenido.setContentsMargins(14, 12, 14, 12)
        contenido.setSpacing(7)

        etiqueta = QLabel(titulo)
        etiqueta.setObjectName("etiqueta")

        dato = QLabel(valor)
        dato.setObjectName("valor")

        contenido.addWidget(etiqueta)
        contenido.addWidget(dato)

        layout.addWidget(tarjeta)

        return dato

    # ACTUALIZAR DATOS

    def actualizar_usuario(self, usuario):
        self.titulo.setText(
            f"Bienvenido, {usuario['nombre']}"
        )

    def actualizar_estado(self, bandera, aforo, viento, luz):

        self.bandera.setText(str(bandera))
        self.aforo.setText(str(aforo))
        self.viento.setText(f"{viento} km/h")
        self.luz.setText(f"{luz} lux")

        colores = {
            "VERDE": "#23845B",
            "AMARILLA": "#D99A20",
            "ROJA": "#D94343"
        }

        color = colores.get(
            str(bandera).upper(),
            "#17324D"
        )

        self.bandera.setStyleSheet(
            f"color: {color}; font-size: 25px; font-weight: bold;"
        )

    def actualizar_sombrillas(self, libres, reservadas, cerradas):

        self.libres.setText(str(libres))
        self.reservadas.setText(str(reservadas))
        self.cerradas.setText(str(cerradas))

    def actualizar_alertas(self, total, ultima):

        self.total_alertas.setText(str(total))
        self.ultima_alerta.setText(
            f"Última alerta: {ultima}"
        )

    def actualizar_farolas(self, estado):

        self.estado_farolas.setText(str(estado))
