import sys

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QMessageBox
)

from app.view.pagina_inicio import PaginaInicio
from app.view.pagina_login import PaginaLogin
from app.view.pagina_registro import PaginaRegistro
from app.view.pagina_admin import PaginaAdmin
from app.view.pagina_socorrista import PaginaSocorrista
from app.view.pagina_usuario import PaginaUsuario

from app.controller.usuario_controller import UsuarioController
from app.controller.historial_controller import HistorialController

from app.model.repositorio_json import RepositorioJSON

from PyQt6.QtCore import QTimer

class VentanaPrincipal(QWidget):

    def __init__(self):

        super().__init__()

        self.usuario_controller = UsuarioController()
        self.repo = RepositorioJSON()
        self.historial_controller = HistorialController(self.repo)
        self.usuario_actual = None

        self.timer_refresco = QTimer()

        self.timer_refresco.timeout.connect(self.refrescar_dashboard)

        self.timer_refresco.start(5000)   #el dashboard del usuario se refresca cada 5 segundos

        self.timer_admin = QTimer()

        self.timer_admin.timeout.connect(self.refrescar_admin)

        self.timer_admin.start(60000)   #el dashboard del admin se refresca cada minuto

        self.setWindowTitle("Ágora Habitat")

        self.resize(900,700)

        layout = QVBoxLayout()

        self.paginas = QStackedWidget()

        self.inicio = PaginaInicio()
        self.login = PaginaLogin()
        self.registro = PaginaRegistro()

        self.admin = PaginaAdmin()
        self.socorrista = PaginaSocorrista()
        self.usuario = PaginaUsuario()

        self.paginas.addWidget(self.inicio)
        self.paginas.addWidget(self.login)
        self.paginas.addWidget(self.registro)
        self.paginas.addWidget(self.admin)
        self.paginas.addWidget(self.socorrista)
        self.paginas.addWidget(self.usuario)

        layout.addWidget(self.paginas)

        self.setLayout(layout)

        # Navegación

        self.inicio.boton_login.clicked.connect(self.ir_login)

        self.inicio.boton_registro.clicked.connect(self.ir_registro)

        self.login.boton_volver.clicked.connect(self.ir_inicio)

        self.registro.boton_volver.clicked.connect(self.ir_inicio)

        self.login.boton_entrar.clicked.connect(self.validar_login)

        self.registro.boton_registrar.clicked.connect( self.registrar_usuario)

    def ir_inicio(self):
        self.paginas.setCurrentWidget(self.inicio)

    def ir_login(self):
        self.paginas.setCurrentWidget(self.login)

    def ir_registro(self):
        self.paginas.setCurrentWidget(self.registro )

    def validar_login(self):

        identificador =(self.login.usuario.text())

        contrasena = (self.login.contrasena.text())

        resultado = self.usuario_controller.login(identificador,contrasena)

        if isinstance(resultado, dict):

            self.usuario_actual = resultado

            rol = resultado["rol"]

            if rol == "ADMINISTRADOR":

                self.admin.actualizar_usuario(resultado)

                self.admin.actualizar_estadisticas(

                    self.historial_controller
                    .usuarios_registrados(),

                    self.historial_controller
                    .reservas_totales(),

                    self.historial_controller
                    .total_alertas(),

                    self.historial_controller
                    .maximo_viento(),

                    self.historial_controller
                    .media_viento(),

                    self.historial_controller
                    .media_luz()
                )

                self.paginas.setCurrentWidget(self.admin)

            elif rol == "SOCORRISTA":

                self.socorrista.actualizar_usuario( resultado)

                playa = self.repo.cargar_objeto("playa")

                medidas = self.repo.cargar("medidas")

                alertas = self.repo.cargar("alertas")

                sombrillas = self.repo.cargar( "sombrillas")

                viento = 0
                luz = 0

                medidas_viento = [ m for m in medidas if m["sensor_id"] == "se01"]

                if medidas_viento:
                    viento = medidas_viento[-1]["valor"]

                medidas_luz = [  m for m in medidas if m["sensor_id"] == "se04"]

                if medidas_luz:
                    luz = medidas_luz[-1]["valor"]

                self.socorrista.actualizar_estado(  playa["estado"]["bandera"], playa["estado"]["aforo_actual"], viento,luz)

                libres = len([ s for s in sombrillas if s["estado"] == "LIBRE"])

                reservadas = len([  s for s in sombrillas if s["estado"] == "RESERVADA"])

                cerradas = len([ s for s in sombrillas if s["estado"] == "CERRADA"])

                self.socorrista.actualizar_sombrillas(libres, reservadas, cerradas)

                ultima = "-"

                if alertas:
                    ultima = alertas[-1]["descripcion" ]

                self.socorrista.actualizar_alertas(len(alertas),ultima)

                self.paginas.setCurrentWidget(self.socorrista)

            else:
                self.usuario.actualizar_usuario(resultado)

                # ESTADO PLAYA
                playa = self.repo.cargar_objeto("playa")

                medidas = self.repo.cargar("medidas")

                viento = 0
                luz = 0

                medidas_viento = [ m for m in medidas if m["sensor_id"] == "se01"]

                if medidas_viento:
                    viento = medidas_viento[-1]["valor"]

                medidas_luz = [m for m in medidas if m["sensor_id"] == "se04"]

                if medidas_luz:
                    luz = medidas_luz[-1]["valor"]

                self.usuario.actualizar_estado_playa(playa["estado"]["bandera"],playa["estado"]["aforo_actual"],viento,luz)

                # SOMBRILLAS
                sombrillas = self.repo.cargar("sombrillas")

                libres = len([s for s in sombrillas if s["estado"] == "LIBRE"])

                reservadas = len([ s for s in sombrillas if s["estado"] == "RESERVADA"])

                cerradas = len([ s for s in sombrillas if s["estado"] == "CERRADA"])

                self.usuario.actualizar_sombrillas(libres, reservadas,cerradas)

                # PLAZAS

                plazas = self.repo.cargar("plazas")

                plazas_libres = len([ p for p in plazas if p["estado"] == "LIBRE"])

                plazas_ocupadas = len([ p for p in plazas if p["estado"] == "OCUPADA"])

                plazas_reservadas = len([ p for p in plazas if p["estado"] == "RESERVADA"])

                self.usuario.actualizar_plazas( plazas_libres,plazas_ocupadas,plazas_reservadas)

                self.paginas.setCurrentWidget(self.usuario)

        elif resultado == "BLOQUEADO":

            QMessageBox.warning(self,"Error","Usuario bloqueado")

        elif resultado == "CONTRASENA_INCORRECTA":
            QMessageBox.warning(self, "Error","Contraseña incorrecta" )

        else:
            QMessageBox.warning(self,"Error","Usuario no encontrado")
            
    def registrar_usuario(self):

        resultado = self.usuario_controller.registrar_usuario(

            self.registro.nombre.text(),
            self.registro.apellidos.text(),
            self.registro.dni.text(),
            self.registro.telefono.text(),
            self.registro.correo.text(),
            self.registro.contrasena.text(),

            "USUARIO_REGISTRADO",

            self.registro.matricula.text()
        )

        if resultado is True:
            QMessageBox.information(self,"Registro","Usuario registrado correctamente")
            self.ir_inicio()

        elif resultado == "DNI_INVALIDO":
            QMessageBox.warning(self,"Error","DNI inválido")

        elif resultado == "TELEFONO_INVALIDO":
            QMessageBox.warning(self,"Error","Teléfono inválido")

        else:
            QMessageBox.warning(self,"Error","Ya existe un usuario con ese correo")

    def refrescar_dashboard(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] == "SOCORRISTA":
            self.refrescar_socorrista()
            return

        if self.usuario_actual["rol"] != "USUARIO_REGISTRADO":
            return

        playa = self.repo.cargar_objeto("playa")

        medidas = self.repo.cargar("medidas")

        viento = 0
        luz = 0

        medidas_viento = [ m for m in medidas if m["sensor_id"] == "se01"]

        if medidas_viento:
            viento = medidas_viento[-1][ "valor"]

        medidas_luz = [ m for m in medidas if m["sensor_id"] == "se04"]

        if medidas_luz:
            luz = medidas_luz[-1][ "valor"]

        self.usuario.actualizar_estado_playa( playa["estado"]["bandera"],playa["estado"]["aforo_actual"],viento,luz)

        sombrillas = self.repo.cargar("sombrillas")

        libres = len([ s for s in sombrillas if s["estado"] == "LIBRE"])

        reservadas = len([ s for s in sombrillas if s["estado"] == "RESERVADA"])

        cerradas = len([s for s in sombrillas if s["estado"] == "CERRADA"])

        self.usuario.actualizar_sombrillas(libres, reservadas,cerradas)

        plazas = self.repo.cargar("plazas")

        plazas_libres = len([ p for p in plazas if p["estado"] == "LIBRE"])

        plazas_ocupadas = len([ p for p in plazas if p["estado"] == "OCUPADA"])

        plazas_reservadas = len([p for p in plazas if p["estado"] == "RESERVADA"])

        self.usuario.actualizar_plazas(plazas_libres,plazas_ocupadas,plazas_reservadas)

    def refrescar_admin(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        self.admin.actualizar_estadisticas(

            self.historial_controller
            .usuarios_registrados(),

            self.historial_controller
            .reservas_totales(),

            self.historial_controller
            .total_alertas(),

            self.historial_controller
            .maximo_viento(),

            self.historial_controller
            .media_viento(),

            self.historial_controller
            .media_luz()
        )

    def refrescar_socorrista(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "SOCORRISTA":
            return

        playa = self.repo.cargar_objeto("playa" )

        medidas = self.repo.cargar( "medidas")

        alertas = self.repo.cargar("alertas")

        sombrillas = self.repo.cargar("sombrillas")

        viento = 0
        luz = 0

        medidas_viento = [ m for m in medidas if m["sensor_id"] == "se01"]

        if medidas_viento:
            viento = medidas_viento[-1]["valor"]

        medidas_luz = [m for m in medidas if m["sensor_id"] == "se04"]

        if medidas_luz:
            luz = medidas_luz[-1]["valor"]

        self.socorrista.actualizar_estado(playa["estado"]["bandera"],playa["estado"]["aforo_actual"],viento,luz)
        libres = len([s for s in sombrillas if s["estado"] == "LIBRE"])

        reservadas = len([s for s in sombrillas if s["estado"] == "RESERVADA"])

        cerradas = len([s for s in sombrillas if s["estado"] == "CERRADA"])

        self.socorrista.actualizar_sombrillas(libres,reservadas,cerradas)

        ultima = "-"

        if alertas:
            ultima = alertas[-1]["descripcion"]
        self.socorrista.actualizar_alertas(len(alertas), ultima)