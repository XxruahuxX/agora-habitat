from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QDateEdit,
    QGroupBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
)


class PaginaHistorial(QWidget):
    def __init__(self, historial_controller, parent=None):
        super().__init__(parent)

        self.historial_controller = historial_controller

        layout_principal = QVBoxLayout(self)

        titulo = QLabel("Historial de medidas")
        titulo.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #172b4d;"
        )
        layout_principal.addWidget(titulo)

        # Selector de fecha
        layout_fecha = QHBoxLayout()

        etiqueta_fecha = QLabel("Seleccionar fecha:")
        layout_fecha.addWidget(etiqueta_fecha)

        self.selector_fecha = QDateEdit()
        self.selector_fecha.setCalendarPopup(True)
        self.selector_fecha.setDisplayFormat("yyyy-MM-dd")
        self.selector_fecha.dateChanged.connect(self.actualizar)
        layout_fecha.addWidget(self.selector_fecha)

        self.boton_actualizar = QPushButton("Actualizar")
        self.boton_actualizar.clicked.connect(self.actualizar)
        layout_fecha.addWidget(self.boton_actualizar)

        layout_fecha.addStretch()
        layout_principal.addLayout(layout_fecha)

        # Estadísticas
        grupo_estadisticas = QGroupBox("Estadísticas del día")
        layout_estadisticas = QFormLayout(grupo_estadisticas)

        self.total_medidas = QLabel("0")
        self.media_viento = QLabel("0")
        self.maximo_viento = QLabel("0")
        self.media_luz = QLabel("0")
        self.maximo_luz = QLabel("0")

        layout_estadisticas.addRow(
            "Total de medidas:",
            self.total_medidas
        )
        layout_estadisticas.addRow(
            "Media de viento:",
            self.media_viento
        )
        layout_estadisticas.addRow(
            "Máximo de viento:",
            self.maximo_viento
        )
        layout_estadisticas.addRow(
            "Media de luz:",
            self.media_luz
        )
        layout_estadisticas.addRow(
            "Máximo de luz:",
            self.maximo_luz
        )

        layout_principal.addWidget(grupo_estadisticas)

        # Tabla
        etiqueta_tabla = QLabel("Medidas registradas")
        etiqueta_tabla.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )
        layout_principal.addWidget(etiqueta_tabla)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels([
            "ID",
            "Sensor",
            "Valor",
            "Fecha",
        ])
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout_principal.addWidget(self.tabla)

        self._establecer_fecha_inicial()

    def _establecer_fecha_inicial(self):
        fechas = self.historial_controller.obtener_fechas_disponibles()

        if fechas:
            fecha = QDate.fromString(
                fechas[0],
                "yyyy-MM-dd"
            )

            if fecha.isValid():
                self.selector_fecha.setDate(fecha)
                self.actualizar()
                return

        self.selector_fecha.setDate(QDate.currentDate())
        self.actualizar()

    def actualizar(self):
        fecha = self.selector_fecha.date().toString("yyyy-MM-dd")

        medidas = (
            self.historial_controller.obtener_medidas_por_dia(fecha)
        )

        estadisticas = (
            self.historial_controller.obtener_estadisticas_dia(fecha)
        )

        self.total_medidas.setText(
            str(estadisticas["total_medidas"])
        )
        self.media_viento.setText(
            f'{estadisticas["media_viento"]} km/h'
        )
        self.maximo_viento.setText(
            f'{estadisticas["maximo_viento"]} km/h'
        )
        self.media_luz.setText(
            f'{estadisticas["media_luz"]} lux'
        )
        self.maximo_luz.setText(
            f'{estadisticas["maximo_luz"]} lux'
        )

        self.tabla.setRowCount(len(medidas))

        for fila, medida in enumerate(medidas):
            valores = [
                medida.get("id", ""),
                medida.get("sensor_id", ""),
                medida.get("valor", ""),
                medida.get("fecha", ""),
            ]

            for columna, valor in enumerate(valores):
                self.tabla.setItem(
                    fila,
                    columna,
                    QTableWidgetItem(str(valor))
                )