from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox,
    QLineEdit,
    QComboBox
)


class PaginaGestionPersonal(QWidget):

    def __init__(self):

        super().__init__()

        layout_principal = QVBoxLayout()

        self.titulo = QLabel("Gestión de Personal")

        grupo_datos = QGroupBox("Registrar personal")

        layout_datos = QVBoxLayout()

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre")

        self.apellidos = QLineEdit()
        self.apellidos.setPlaceholderText("Apellidos")

        self.dni = QLineEdit()
        self.dni.setPlaceholderText("DNI")

        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText("Teléfono")

        self.correo = QLineEdit()
        self.correo.setPlaceholderText("Correo electrónico")

        self.contrasena = QLineEdit()
        self.contrasena.setPlaceholderText("Contraseña")

        self.contrasena.setEchoMode(QLineEdit.EchoMode.Password)

        self.rol = QComboBox()

        self.rol.addItem("Administrador","ADMINISTRADOR")

        self.rol.addItem("Socorrista","SOCORRISTA")

        self.torre = QComboBox()

        self.torre.addItem("Torre 1")
        self.torre.addItem("Torre 2")
        self.torre.addItem("Torre 3")

        layout_datos.addWidget(QLabel("Nombre:"))

        layout_datos.addWidget(self.nombre)

        layout_datos.addWidget( QLabel("Apellidos:"))

        layout_datos.addWidget(self.apellidos)

        layout_datos.addWidget(QLabel("DNI:"))

        layout_datos.addWidget(self.dni)

        layout_datos.addWidget(QLabel("Teléfono:"))

        layout_datos.addWidget(self.telefono)

        layout_datos.addWidget(QLabel("Correo:"))

        layout_datos.addWidget(self.correo)

        layout_datos.addWidget(QLabel("Contraseña:"))

        layout_datos.addWidget(self.contrasena)

        layout_datos.addWidget( QLabel("Rol:"))

        layout_datos.addWidget(self.rol)

        layout_datos.addWidget(self.torre)

        grupo_datos.setLayout(layout_datos)

        self.boton_crear = QPushButton( "Crear Usuario")

        self.boton_volver = QPushButton("Volver")

        layout_principal.addWidget(self.titulo)

        layout_principal.addWidget(grupo_datos)

        layout_principal.addStretch()

        layout_principal.addWidget(self.boton_crear)

        layout_principal.addWidget( self.boton_volver)

        self.setLayout(layout_principal)

        self.rol.currentIndexChanged.connect(self.actualizar_campos)

        self.actualizar_campos()

    def actualizar_campos(self):

        if self.rol.currentData() == "SOCORRISTA":

            self.torre.show()

        else:

            self.torre.hide()

    def limpiar_campos(self):

        self.nombre.clear()
        self.apellidos.clear()
        self.dni.clear()
        self.telefono.clear()
        self.correo.clear()
        self.contrasena.clear()
        self.torre.setCurrentIndex(0)

        self.rol.setCurrentIndex(0)