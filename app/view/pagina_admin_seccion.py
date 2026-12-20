import json

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHeaderView,
)


class PaginaAdminSeccion(QWidget):
    def __init__(self, titulo, repo, entidad, es_objeto=False, parent=None):
        super().__init__(parent)

        self.repo = repo
        self.entidad = entidad
        self.es_objeto = es_objeto

        layout = QVBoxLayout(self)

        self.titulo = QLabel(titulo)
        self.titulo.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #172b4d;"
        )
        layout.addWidget(self.titulo)

        self.tabla = QTableWidget()
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        layout.addWidget(self.tabla)

        self.boton_actualizar = QPushButton("Actualizar")
        self.boton_actualizar.clicked.connect(self.actualizar)
        layout.addWidget(self.boton_actualizar)

        self.actualizar()

    def actualizar(self):
        try:
            if self.es_objeto:
                datos = self.repo.cargar_objeto(self.entidad)

                registros = [
                    {
                        "Parámetro": clave,
                        "Valor": self._convertir_valor(valor),
                    }
                    for clave, valor in datos.items()
                ]
            else:
                datos = self.repo.cargar(self.entidad)

                if isinstance(datos, list):
                    registros = datos
                elif isinstance(datos, dict):
                    registros = [
                        {
                            "Campo": clave,
                            "Valor": self._convertir_valor(valor),
                        }
                        for clave, valor in datos.items()
                    ]
                else:
                    registros = []

            self._mostrar_registros(registros)

        except Exception as error:
            self._mostrar_error(error)

    def _convertir_valor(self, valor):
        if isinstance(valor, (dict, list)):
            return json.dumps(
                valor,
                ensure_ascii=False
            )

        return str(valor)

    def _mostrar_registros(self, registros):
        if not registros:
            self.tabla.clear()
            self.tabla.setRowCount(0)
            self.tabla.setColumnCount(1)
            self.tabla.setHorizontalHeaderLabels(["Información"])
            return

        columnas = []

        for registro in registros:
            if isinstance(registro, dict):
                for clave in registro:
                    if clave not in columnas:
                        columnas.append(clave)

        self.tabla.clear()
        self.tabla.setRowCount(len(registros))
        self.tabla.setColumnCount(len(columnas))
        self.tabla.setHorizontalHeaderLabels(columnas)

        for fila, registro in enumerate(registros):
            if not isinstance(registro, dict):
                registro = {"Valor": registro}

            for columna, clave in enumerate(columnas):
                valor = registro.get(clave, "")
                texto = self._convertir_valor(valor)

                item = QTableWidgetItem(texto)
                self.tabla.setItem(fila, columna, item)

    def _mostrar_error(self, error):
        self.tabla.clear()
        self.tabla.setRowCount(1)
        self.tabla.setColumnCount(1)
        self.tabla.setHorizontalHeaderLabels(["Error"])

        item = QTableWidgetItem(str(error))
        self.tabla.setItem(0, 0, item)