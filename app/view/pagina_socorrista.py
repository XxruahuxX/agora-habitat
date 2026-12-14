from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QGroupBox
)

class PaginaSocorrista(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout()

        self.titulo = QLabel("Dashboard Socorrista")

        # ESTADO PLAYA

        grupo_playa = QGroupBox("Estado Playa")

        layout_playa = QVBoxLayout()

        self.bandera = QLabel("Bandera: -")

        self.aforo = QLabel("Aforo: -")

        self.viento = QLabel("Viento: -")

        self.luz = QLabel( "Luz: -")

        self.boton_verde = QPushButton("Bandera Verde")

        self.boton_amarilla = QPushButton("Bandera Amarilla")

        self.boton_roja = QPushButton("Bandera Roja")

        layout_playa.addWidget(self.bandera)

        layout_playa.addWidget( self.aforo)

        layout_playa.addWidget(self.viento)

        layout_playa.addWidget(self.luz)

        layout_playa.addWidget(self.boton_verde)

        layout_playa.addWidget(self.boton_amarilla)

        layout_playa.addWidget(self.boton_roja)

        grupo_playa.setLayout(layout_playa)

        # SOMBRILLAS
       
        grupo_sombrillas = QGroupBox("Sombrillas")

        layout_sombrillas = QVBoxLayout()

        self.libres = QLabel("Libres: 0")

        self.reservadas = QLabel("Reservadas: 0")

        self.cerradas = QLabel("Cerradas: 0")

        self.boton_cerrar_todas = QPushButton("Cerrar todas")

        self.boton_abrir_todas = QPushButton("Abrir todas")


        layout_sombrillas.addWidget(self.libres)

        layout_sombrillas.addWidget(self.reservadas)

        layout_sombrillas.addWidget(self.cerradas)

        layout_sombrillas.addWidget(self.boton_cerrar_todas)

        layout_sombrillas.addWidget(self.boton_abrir_todas)

        grupo_sombrillas.setLayout(layout_sombrillas)
     
        # ALERTAS
       
        grupo_alertas = QGroupBox("Alertas")

        layout_alertas = QVBoxLayout()

        self.total_alertas = QLabel("Alertas: 0")

        self.ultima_alerta = QLabel("Última alerta: -")

        layout_alertas.addWidget(self.total_alertas)

        layout_alertas.addWidget(self.ultima_alerta)

        grupo_alertas.setLayout(layout_alertas)

        grupo_farolas = QGroupBox("Farolas")

        layout_farolas = QVBoxLayout()

        self.estado_farolas = QLabel("Estado: APAGADAS")

        layout_farolas.addWidget(self.estado_farolas)

        grupo_farolas.setLayout(layout_farolas)

        layout.addWidget(self.titulo)

        layout.addWidget(grupo_playa)

        layout.addWidget(grupo_sombrillas)

        layout.addWidget(grupo_alertas)

        layout.addWidget(grupo_farolas)

        layout.addStretch()

        self.setLayout(layout)

    def actualizar_usuario(
        self,
        usuario
    ):

        self.titulo.setText(
            f"Bienvenido {usuario['nombre']}"
        )

    def actualizar_estado(
        self,
        bandera,
        aforo,
        viento,
        luz
    ):

        self.bandera.setText(f"Bandera: {bandera}")

        self.aforo.setText(f"Aforo: {aforo}")

        self.viento.setText(f"Viento: {viento} km/h")

        self.luz.setText(f"Luz: {luz} lux")

    def actualizar_sombrillas(
        self,
        libres,
        reservadas,
        cerradas
    ):

        self.libres.setText(f"Libres: {libres}")

        self.reservadas.setText(f"Reservadas: {reservadas}")

        self.cerradas.setText(f"Cerradas: {cerradas}")

    def actualizar_alertas(
        self,
        total,
        ultima
    ):

        self.total_alertas.setText(f"Alertas: {total}")

        self.ultima_alerta.setText(f"Última alerta: {ultima}")

    def actualizar_farolas(
        self,
        estado
    ):

        self.estado_farolas.setText(
            f"Estado: {estado}"
        )
    def cambiar_bandera(self, nueva_bandera, motivo=None, autor_id=None, origen="SOCORRISTA_MANUAL"):
        if nueva_bandera not in ("VERDE", "AMARILLA", "ROJA"):
            raise ValueError(f"Bandera no válida: {nueva_bandera!r}")
        playa = self.repo.cargar_objeto("playa")
        playa["estado"]["bandera"] = nueva_bandera
        self.repo.guardar_objeto("playa", playa)
        if motivo:
            self.generar_alerta(motivo, nueva_bandera, origen, autor_id)

    def generar_alerta(self, descripcion, nivel, origen, autor_id=None):
        alertas = self.repo.cargar("alertas")
        alertas.append({
            "id": self.repo.siguiente_id("a"),
            "hora": datetime.now().isoformat(timespec="seconds"),
            "descripcion": descripcion,
            "nivel": nivel,
            "origen": origen,
            "autor_id": autor_id,
        })
        self.repo.guardar("alertas", alertas)

    def alertas_hoy(self):
        hoy = date.today().isoformat()
        return [a for a in self.repo.cargar("alertas") if a["hora"].startswith(hoy)]

    def bandera_por_viento(self, viento):
        """Roja automática al 100 % del umbral (HU09). Devuelve el % del umbral."""
        conf = self.repo.cargar_objeto("configuracion")
        pct = viento / conf["umbral_viento_kmh"] * 100
        if pct >= conf["pct_roja_auto"] and self.obtener_estado_playa()["bandera"] != "ROJA":
            self.cambiar_bandera("ROJA", f"Viento al {pct:.0f} % del umbral", origen="REGLA_AUTOMATICA")
        return pct