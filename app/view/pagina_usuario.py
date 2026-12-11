from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox,
    QTextEdit
)


class PaginaUsuario(QWidget):

    def __init__(self):
        super().__init__()

        layout_principal = QVBoxLayout()

        self.titulo = QLabel("Bienvenido")

        # ESTADO DE LA PLAYA
      
        grupo_playa = QGroupBox("Estado de la Playa")

        layout_playa = QVBoxLayout()

        self.bandera = QLabel("Bandera: -")
        self.aforo = QLabel("Aforo: -")
        self.viento = QLabel("Viento: -")
        self.luz = QLabel("Luz: -")

        layout_playa.addWidget(self.bandera)
        layout_playa.addWidget(self.aforo)
        layout_playa.addWidget(self.viento)
        layout_playa.addWidget(self.luz)

        grupo_playa.setLayout(layout_playa)

     
        # SOMBRILLAS
    
        grupo_sombrillas = QGroupBox("Sombrillas")
        layout_sombrillas = QVBoxLayout()
        self.libres = QLabel("Sombrillas libres: 0")
        self.reservadas = QLabel("Sombrillas reservadas: 0")
        self.cerradas = QLabel("Sombrillas cerradas: 0")

        layout_sombrillas.addWidget(self.libres)
        layout_sombrillas.addWidget(self.reservadas)
        layout_sombrillas.addWidget(self.cerradas)

        grupo_sombrillas.setLayout(layout_sombrillas)

        # APARCAMIENTO

        grupo_plazas = QGroupBox("Aparcamiento")

        layout_plazas = QVBoxLayout()

        self.plazas_libres = QLabel("Plazas libres: 0")
        self.plazas_ocupadas = QLabel("Plazas ocupadas: 0")
        self.plazas_reservadas = QLabel("Plazas reservadas: 0")

        layout_plazas.addWidget(self.plazas_libres)
        layout_plazas.addWidget(self.plazas_ocupadas)
        layout_plazas.addWidget(self.plazas_reservadas)

        grupo_plazas.setLayout(layout_plazas)

        # FAROLAS

        grupo_farolas = QGroupBox("Farolas")

        layout_farolas = QVBoxLayout()

        self.estado_farolas = QLabel("Estado: APAGADAS")

        layout_farolas.addWidget(self.estado_farolas)

        grupo_farolas.setLayout(layout_farolas)

        # RESERVAS
   
        grupo_reservas = QGroupBox("Mis Reservas")
        layout_reservas = QVBoxLayout()

        self.lista_reservas = QTextEdit()
        self.lista_reservas.setReadOnly(True)

        layout_reservas.addWidget( self.lista_reservas)
        grupo_reservas.setLayout(layout_reservas)

        # BOTONES
     
        self.boton_reservas = QPushButton("Mis Reservas")
        self.boton_acceso = QPushButton("Reservar Acceso a la Playa")
        self.boton_sombrilla = QPushButton("Reservar Sombrilla")
        self.boton_aparcamiento = QPushButton("Reservar Aparcamiento")
        self.boton_estado_playa = QPushButton("Estado Playa")
        self.boton_perfil = QPushButton("Perfil")
        self.boton_notificaciones = QPushButton("Mis Notificaciones")

        # LAYOUT
        layout_principal.addWidget(self.titulo)
        layout_principal.addWidget(grupo_playa)
        layout_principal.addWidget(grupo_sombrillas)
        layout_principal.addWidget(grupo_plazas)
        layout_principal.addWidget(grupo_farolas)
        layout_principal.addWidget(grupo_reservas)
        layout_principal.addStretch()
        layout_principal.addWidget(self.boton_reservas)
        layout_principal.addWidget(self.boton_acceso)
        layout_principal.addWidget(self.boton_sombrilla)
        layout_principal.addWidget(self.boton_aparcamiento)
        layout_principal.addWidget(self.boton_estado_playa)
        layout_principal.addWidget(self.boton_perfil)
        layout_principal.addWidget(self.boton_notificaciones)

        self.setLayout(layout_principal)

    def actualizar_usuario( self,usuario):
        
        self.titulo.setText(f"Bienvenido {usuario['nombre']}")

    def actualizar_estado_playa(self,bandera, aforo,viento,luz):

        self.bandera.setText(f"Bandera: {bandera}")

        self.aforo.setText(f"Aforo: {aforo}")

        self.viento.setText(f"Viento: {viento} km/h")

        self.luz.setText( f"Luz: {luz} lux")

    def actualizar_sombrillas(self,libres,reservadas,cerradas):

        self.libres.setText(f"Sombrillas libres: {libres}")

        self.reservadas.setText( f"Sombrillas reservadas: {reservadas}")

        self.cerradas.setText(f"Sombrillas cerradas: {cerradas}")

    def actualizar_plazas(self,libres,ocupadas,reservadas):

        self.plazas_libres.setText(f"Plazas libres: {libres}")

        self.plazas_ocupadas.setText(f"Plazas ocupadas: {ocupadas}")

        self.plazas_reservadas.setText( f"Plazas reservadas: {reservadas}")

    def actualizar_reservas(self,reservas):

        if not reservas:
            self.lista_reservas.setText("No tienes reservas.")

            return

        texto = ""

        for reserva in reservas:

            texto += (f"ID: {reserva['id']}\n")

            texto += (f"Tipo: {reserva['tipo']}\n")

            texto += (f"Estado: {reserva['estado']}\n")

            texto += (f"Fecha: {reserva['dia']}\n\n")

        self.lista_reservas.setText(texto)

    def actualizar_notificaciones(self, cantidad):
        if cantidad > 0:
            self.boton_notificaciones.setText(f"Mis Notificaciones ({cantidad} sin leer)")

        else:

            self.boton_notificaciones.setText(
                "Mis Notificaciones"
            )
    def actualizar_farolas(
        self,
        estado
    ):

        self.estado_farolas.setText(
            f"Estado: {estado}"
        )