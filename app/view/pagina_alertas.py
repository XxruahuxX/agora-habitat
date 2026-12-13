from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame,
    QLineEdit, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt

ORIGENES = {
    "SENSOR": "Sensor",
    "REGLA_AUTOMATICA": "Regla automática",
    "SOCORRISTA_MANUAL": "Socorrista (manual)",
}


class PaginaAlertas(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaAlertas")
        self.bandera_seleccionada = None

        # ESTILOS GENERALES (misma paleta que pagina_usuario.py)

        self.setStyleSheet("""
            QWidget#paginaAlertas, QWidget#contenedorAlertas { background-color: #FBF8F1; }
            QLabel#tituloPagina { color: #08769B; font-size: 30px; font-weight: bold; }
            QLabel#subtituloPagina, QLabel#notaPie { color: #607D8B; font-size: 14px; }
            QFrame#tarjeta { background-color: #FFFFFF; border: 1px solid #E5DDD0; border-radius: 15px; }
            QLabel#tituloTarjeta { color: #0B2A43; font-size: 18px; font-weight: bold; border: none; }
            QPushButton#botonBandera { background-color: #FFFFFF; border: 2px solid #E5DDD0;
                border-radius: 12px; min-height: 90px; font-size: 16px; font-weight: bold; color: #0B2A43; }
            QPushButton#botonBandera:checked { background-color: #FCF0D4; border-color: #E3A21A; }
            QLineEdit { border: 1px solid #E5DDD0; border-radius: 8px; padding: 8px; font-size: 14px; }
            QPushButton#botonAlerta { background-color: #F0664A; color: #FFFFFF; border: none;
                border-radius: 22px; min-height: 45px; font-size: 15px; font-weight: bold; }
        """)

        # LAYOUT PRINCIPAL + SCROLL

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorAlertas")

        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(35, 30, 35, 35)
        layout.setSpacing(25)

        # CABECERA

        self.titulo = QLabel("Alertas y banderas")
        self.titulo.setObjectName("tituloPagina")

        self.subtitulo = QLabel("Hoy · 0 alertas")
        self.subtitulo.setObjectName("subtituloPagina")

        layout.addWidget(self.titulo)
        layout.addWidget(self.subtitulo)

        fila = QHBoxLayout()
        fila.setSpacing(20)

        # TARJETA CAMBIAR BANDERA

        tarjeta_bandera = QFrame()
        tarjeta_bandera.setObjectName("tarjeta")

        layout_bandera = QVBoxLayout(tarjeta_bandera)
        layout_bandera.setContentsMargins(25, 22, 25, 22)
        layout_bandera.setSpacing(14)

        titulo_bandera = QLabel("Cambiar bandera manualmente")
        titulo_bandera.setObjectName("tituloTarjeta")
        layout_bandera.addWidget(titulo_bandera)

        botones = QHBoxLayout()
        self.botones_bandera = {}

        for clave, texto in [("VERDE", "Verde"), ("AMARILLA", "Amarilla"), ("ROJA", "Roja")]:
            boton = QPushButton(texto)
            boton.setObjectName("botonBandera")
            boton.setCheckable(True)
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.clicked.connect(lambda _, c=clave: self.seleccionar_bandera(c))
            botones.addWidget(boton)
            self.botones_bandera[clave] = boton

        layout_bandera.addLayout(botones)

        layout_bandera.addWidget(QLabel("Motivo"))

        self.motivo = QLineEdit()
        self.motivo.setPlaceholderText("Ej.: corrientes en la zona de la escollera")
        self.motivo.setMinimumHeight(45)
        layout_bandera.addWidget(self.motivo)

        self.boton_generar_alerta = QPushButton("Generar alerta de seguridad")
        self.boton_generar_alerta.setObjectName("botonAlerta")
        layout_bandera.addWidget(self.boton_generar_alerta)

        nota = QLabel("La bandera roja se activa sola si el viento llega al 100 % del umbral.")
        nota.setObjectName("notaPie")
        nota.setWordWrap(True)
        layout_bandera.addWidget(nota)

        # TARJETA ALERTAS DE HOY

        tarjeta_tabla = QFrame()
        tarjeta_tabla.setObjectName("tarjeta")

        layout_tabla = QVBoxLayout(tarjeta_tabla)
        layout_tabla.setContentsMargins(25, 22, 25, 22)

        titulo_tabla = QLabel("Alertas de hoy")
        titulo_tabla.setObjectName("tituloTarjeta")
        layout_tabla.addWidget(titulo_tabla)

        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(["Hora", "Alerta", "Nivel", "Origen"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout_tabla.addWidget(self.tabla)

        fila.addWidget(tarjeta_bandera, 2)
        fila.addWidget(tarjeta_tabla, 3)

        layout.addLayout(fila)
        layout.addStretch()

        scroll.setWidget(contenedor)
        layout_principal.addWidget(scroll)

    # SELECCION DE BANDERA (no la pisa el refresco de 5 s)

    def seleccionar_bandera(self, clave):
        self.bandera_seleccionada = clave
        for nombre, boton in self.botones_bandera.items():
            boton.setChecked(nombre == clave)

    def actualizar_bandera(self, bandera):
        for nombre, boton in self.botones_bandera.items():
            texto = nombre.capitalize()
            boton.setText(f"{texto}\nActiva" if nombre == bandera else texto)

    def actualizar_alertas(self, alertas):
        self.subtitulo.setText(f"Hoy · {len(alertas)} alertas")
        self.tabla.setRowCount(len(alertas))
        for fila, alerta in enumerate(reversed(alertas)):
            datos = [
                alerta["hora"][11:16],
                alerta["descripcion"],
                alerta["nivel"].capitalize(),
                ORIGENES.get(alerta["origen"], alerta["origen"]),
            ]
            for columna, texto in enumerate(datos):
                self.tabla.setItem(fila, columna, QTableWidgetItem(texto))

    def limpiar(self):
        self.motivo.clear()
        self.bandera_seleccionada = None
        for boton in self.botones_bandera.values():
            boton.setChecked(False)