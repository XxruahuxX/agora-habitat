from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView
)


class PaginaGestionUsuarios(QWidget):

    def __init__(self):

        super().__init__()

        layout_principal = QVBoxLayout()

        self.titulo = QLabel("Gestión de Usuarios")

        grupo_usuarios = QGroupBox("Usuarios registrados")

        layout_usuarios = QVBoxLayout()

        self.tabla_usuarios = QTableWidget()

        self.tabla_usuarios.setColumnCount(5)

        self.tabla_usuarios.setHorizontalHeaderLabels([
            "ID",
            "Nombre",
            "Correo",
            "Rol",
            "Estado"
        ])

        self.tabla_usuarios.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        self.tabla_usuarios.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self.tabla_usuarios.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.tabla_usuarios.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout_usuarios.addWidget(self.tabla_usuarios)

        grupo_usuarios.setLayout(layout_usuarios)

        self.boton_bloquear = QPushButton("Bloquear Usuario")

        self.boton_desbloquear = QPushButton("Desbloquear Usuario")

        self.boton_volver = QPushButton("Volver")

        layout_botones = QHBoxLayout()

        layout_botones.addWidget(self.boton_bloquear)

        layout_botones.addWidget(self.boton_desbloquear)

        layout_principal.addWidget(self.titulo)

        layout_principal.addWidget(grupo_usuarios)

        layout_principal.addLayout(layout_botones)

        layout_principal.addWidget(self.boton_volver)

        self.setLayout(layout_principal)


    def actualizar_usuarios(self, usuarios):

        self.tabla_usuarios.setRowCount(len(usuarios))

        for fila, usuario in enumerate(usuarios):

            datos = [
                usuario["id"],
                usuario["nombre"],
                usuario["correo"],
                usuario["rol"],
                usuario["estado"]
            ]

            for columna, dato in enumerate(datos):

                item = QTableWidgetItem(str(dato))

                self.tabla_usuarios.setItem(fila,columna,item)

    def obtener_usuario_seleccionado(self):

        fila = self.tabla_usuarios.currentRow()

        if fila < 0:
            return None

        item = self.tabla_usuarios.item(fila,0)

        if item is None:
            return None

        return item.text()