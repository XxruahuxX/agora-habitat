import sys
from PyQt6.QtCore import QDate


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
from app.view.pagina_perfil import PaginaPerfil
from app.view.pagina_reservas import PaginaReservas
from app.view.pagina_notificaciones import PaginaNotificaciones
from app.view.pagina_reserva_acceso import PaginaReservaAcceso
from app.view.pagina_reserva_sombrilla import PaginaReservaSombrilla
from app.view.pagina_gestion_personal import PaginaGestionPersonal
from app.view.pagina_gestion_usuarios import PaginaGestionUsuarios


from app.controller.usuario_controller import UsuarioController
from app.controller.historial_controller import HistorialController
from app.controller.reserva_controller import ReservaController

from app.model.repositorio_json import RepositorioJSON

from PyQt6.QtCore import QTimer

class VentanaPrincipal(QWidget):

    def __init__(self , playa_controller,sombrilla_controller):

        super().__init__()

        self.playa_controller = (playa_controller)
        self.sombrilla_controller = (sombrilla_controller)

        self.usuario_controller = UsuarioController()
        self.repo = RepositorioJSON()
        self.historial_controller = HistorialController(self.repo)
        self.reserva_controller = ReservaController(self.repo)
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
        self.gestion_personal = PaginaGestionPersonal()
        self.gestion_usuarios = PaginaGestionUsuarios()
        self.perfil = PaginaPerfil()
        self.reservas = PaginaReservas()
        self.reserva_acceso = PaginaReservaAcceso()
        self.reserva_sombrilla = PaginaReservaSombrilla()
        self.notificaciones = PaginaNotificaciones()

        self.paginas.addWidget(self.inicio)
        self.paginas.addWidget(self.login)
        self.paginas.addWidget(self.registro)
        self.paginas.addWidget(self.admin)
        self.paginas.addWidget(self.gestion_personal)
        self.paginas.addWidget(self.gestion_usuarios)
        self.paginas.addWidget(self.socorrista)
        self.paginas.addWidget(self.usuario)
        self.paginas.addWidget(self.perfil)
        self.paginas.addWidget(self.reservas)
        self.paginas.addWidget(self.reserva_acceso)
        self.paginas.addWidget(self.reserva_sombrilla)
        self.paginas.addWidget(self.notificaciones)

        layout.addWidget(self.paginas)

        self.setLayout(layout)

        # Navegación conexiones

        self.inicio.boton_login.clicked.connect(self.ir_login)
        self.inicio.boton_registro.clicked.connect(self.ir_registro)
        self.login.boton_volver.clicked.connect(self.ir_inicio)
        self.registro.boton_volver.clicked.connect(self.ir_inicio)
        self.login.boton_entrar.clicked.connect(self.validar_login)
        self.registro.boton_registrar.clicked.connect( self.registrar_usuario)
        self.usuario.boton_perfil.clicked.connect(self.ir_perfil)
        self.perfil.boton_volver.clicked.connect(self.volver_dashboard_usuario)
        self.usuario.boton_reservas.clicked.connect(self.ir_reservas)
        self.reservas.boton_volver.clicked.connect(self.volver_dashboard_usuario)
        self.usuario.boton_notificaciones.clicked.connect(self.ir_notificaciones)
        self.notificaciones.boton_volver.clicked.connect(self.volver_dashboard_usuario)
        self.reservas.boton_cancelar.clicked.connect(self.cancelar_reserva_usuario)
        self.socorrista.boton_verde.clicked.connect(self.bandera_verde)
        self.socorrista.boton_amarilla.clicked.connect(self.bandera_amarilla)
        self.socorrista.boton_roja.clicked.connect(self.bandera_roja)
        self.socorrista.boton_cerrar_todas.clicked.connect(self.cerrar_todas_sombrillas)
        self.socorrista.boton_abrir_todas.clicked.connect(self.abrir_todas_sombrillas)
        self.usuario.boton_acceso.clicked.connect(self.ir_reserva_acceso)
        self.reserva_acceso.boton_volver.clicked.connect(self.volver_dashboard_usuario)
        self.reserva_acceso.boton_reservar.clicked.connect(self.confirmar_reserva_acceso)
        self.usuario.boton_sombrilla.clicked.connect(self.ir_reserva_sombrilla)
        self.reserva_sombrilla.boton_volver.clicked.connect(self.volver_dashboard_usuario)
        self.reserva_sombrilla.boton_reservar.clicked.connect(self.confirmar_reserva_sombrilla)
        self.admin.boton_gestion_personal.clicked.connect(self.ir_gestion_personal)
        self.gestion_personal.boton_volver.clicked.connect( self.volver_dashboard_admin)
        self.gestion_personal.boton_crear.clicked.connect(self.crear_personal)
        self.admin.boton_gestion_usuarios.clicked.connect(self.ir_gestion_usuarios)
        self.gestion_usuarios.boton_volver.clicked.connect(self.volver_dashboard_admin)
        self.gestion_usuarios.boton_bloquear.clicked.connect(self.bloquear_usuario)
        self.gestion_usuarios.boton_desbloquear.clicked.connect(self.desbloquear_usuario)

        self.reserva_sombrilla.fecha.dateChanged.connect(self.actualizar_sombrillas_disponibles)
        


    def ir_inicio(self):
        self.paginas.setCurrentWidget(self.inicio)

    def ir_login(self):
        self.paginas.setCurrentWidget(self.login)

    def ir_registro(self):
        self.paginas.setCurrentWidget(self.registro )

    def ir_perfil(self):
        if self.usuario_actual is None:
            return
        self.perfil.actualizar_usuario(self.usuario_actual)
        self.paginas.setCurrentWidget(self.perfil)

    def ir_reservas(self):

        if self.usuario_actual is None:
            return

        reservas = (self.reserva_controller.reservas_usuario(self.usuario_actual["id"]))

        self.reservas.actualizar_reservas(reservas)
        self.paginas.setCurrentWidget( self.reservas)

    def volver_dashboard_usuario(self):

        self.paginas.setCurrentWidget(self.usuario)

    def ir_notificaciones(self):

        if self.usuario_actual is None:
            return

        notificaciones = self.repo.cargar("notificaciones")

        for notificacion in notificaciones:

            if notificacion["usuario_id"] == self.usuario_actual["id"]:
                notificacion["leida"] = True

        self.repo.guardar("notificaciones",notificaciones)

        notificaciones_usuario = [n for n in notificaciones if n["usuario_id"] == self.usuario_actual["id"]]

        self.notificaciones.actualizar_notificaciones(notificaciones_usuario)

        self.usuario.actualizar_notificaciones(0)

        self.paginas.setCurrentWidget(self.notificaciones)

    def validar_login(self):

        identificador =(self.login.usuario.text())

        contrasena = (self.login.contrasena.text())

        resultado = self.usuario_controller.login(identificador,contrasena)

        if isinstance(resultado, dict):

            self.usuario_actual = resultado

            rol = resultado["rol"]

            if rol == "ADMINISTRADOR":

                self.admin.actualizar_usuario(resultado)

                farolas = self.repo.cargar("farolas")

                estado_farolas = "APAGADAS"

                if any(f["encendida"]for f in farolas):
                    estado_farolas = "ENCENDIDAS"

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
                    .media_luz(),

                    estado_farolas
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

                farolas = self.repo.cargar("farolas")

                estado_farolas = "APAGADAS"

                if any(f["encendida"]for f in farolas):
                    estado_farolas = "ENCENDIDAS"

                self.socorrista.actualizar_farolas(estado_farolas)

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

                farolas = self.repo.cargar("farolas")

                estado_farolas = "APAGADAS"

                if any(f["encendida"]
                    for f in farolas):
                    estado_farolas = "ENCENDIDAS"

                self.usuario.actualizar_farolas(estado_farolas)

                # Actualizamos las notificaciones al iniciar sesion

                notificaciones = self.repo.cargar("notificaciones")

                sin_leer = 0

                for notificacion in notificaciones:

                    if (notificacion["usuario_id"] == resultado["id"] and not notificacion["leida"]):
                        sin_leer += 1

                self.usuario.actualizar_notificaciones(sin_leer)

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

        farolas = self.repo.cargar("farolas")

        estado_farolas = "APAGADAS"

        if any(f["encendida"]for f in farolas):
            estado_farolas = "ENCENDIDAS"

        self.usuario.actualizar_farolas(estado_farolas)

        # NOTIFICACIONES

        notificaciones = self.repo.cargar("notificaciones")

        sin_leer = 0

        for notificacion in notificaciones:

            if (notificacion["usuario_id"] == self.usuario_actual["id"] and not notificacion["leida"]):
                sin_leer += 1

        self.usuario.actualizar_notificaciones(sin_leer)

    def refrescar_admin(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        farolas = self.repo.cargar("farolas")

        estado_farolas = "APAGADAS"

        if any(f["encendida"]for f in farolas):
            estado_farolas = "ENCENDIDAS"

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
            .media_luz(),

            estado_farolas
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

        farolas = self.repo.cargar("farolas")

        estado_farolas = "APAGADAS"

        if any(f["encendida"]for f in farolas):
            estado_farolas = "ENCENDIDAS"

        self.socorrista.actualizar_farolas(estado_farolas)

    def bandera_verde(self):

        self.playa_controller.cambiar_bandera("VERDE")
        self.refrescar_socorrista()

    def bandera_amarilla(self):

        self.playa_controller.cambiar_bandera("AMARILLA")
        self.refrescar_socorrista()

    def bandera_roja(self):

        self.playa_controller.cambiar_bandera("ROJA") 
        self.refrescar_socorrista()

    def cerrar_todas_sombrillas(self):

        self.sombrilla_controller.forzar("CERRAR","TODAS",self.usuario_actual["id"])
        self.refrescar_socorrista()

    def abrir_todas_sombrillas(self):

        self.sombrilla_controller.forzar("ABRIR","TODAS",self.usuario_actual["id"])
        self.refrescar_socorrista()

    def cancelar_reserva_usuario(self):

        reserva_id = (self.reservas.id_reserva.text())

        if not reserva_id:
            return

        resultado = self.reserva_controller.cancelar_reserva(reserva_id,self.usuario_actual["id"])

        if resultado:
            reservas = (self.reserva_controller.reservas_usuario(self.usuario_actual["id"]))
            self.reservas.actualizar_reservas(reservas)
            self.reservas.id_reserva.clear()

        else:
            QMessageBox.warning(self,"Error","Reserva no encontrada")

    def ir_reserva_acceso(self):

        if self.usuario_actual is None:
            return
        self.reserva_acceso.fecha.setMinimumDate(QDate.currentDate())
        self.reserva_acceso.fecha.setDate(QDate.currentDate())
        self.paginas.setCurrentWidget(self.reserva_acceso)

    def confirmar_reserva_acceso(self):

        if self.usuario_actual is None:
            return

        usuario_id = self.usuario_actual["id"]

        dia = self.reserva_acceso.fecha.date().toString("yyyy-MM-dd")

        personas = self.reserva_acceso.personas.value()

        hora_prevista = self.reserva_acceso.hora.time().toString("HH:mm")

        resultado = self.reserva_controller.reservar_acceso(usuario_id,dia,personas,hora_prevista)

    

        if resultado is True:
            QMessageBox.information(self,"Reserva realizada","La reserva de acceso se ha realizado correctamente.")

            reservas = self.reserva_controller.reservas_usuario(usuario_id)

            self.reservas.actualizar_reservas(reservas)

            self.usuario.actualizar_reservas(reservas)

            self.volver_dashboard_usuario()

        elif resultado == "RESERVA_DUPLICADA":
            QMessageBox.warning(self, "Reserva duplicada","Ya tienes una reserva de acceso para ese día.")

        elif resultado == "AFORO_COMPLETO":
            QMessageBox.warning(self,"Aforo completo","No hay suficientes plazas disponibles para ese día.")

        elif resultado == "FECHA_INVALIDA":
            QMessageBox.warning(self,"Fecha incorrecta","No puedes reservar acceso para una fecha anterior.")

        elif resultado == "PERSONAS_INVALIDAS":
            QMessageBox.warning( self,"Datos incorrectos","El número de personas debe ser mayor que cero.")

        else:
            QMessageBox.warning(self,"Error","No se ha podido realizar la reserva. Comprueba los datos.")

    def ir_reserva_sombrilla(self):
        if self.usuario_actual is None:
            return

        self.reserva_sombrilla.fecha.setMinimumDate(QDate.currentDate())

        self.reserva_sombrilla.fecha.setDate(QDate.currentDate())

        self.actualizar_sombrillas_disponibles()

        self.paginas.setCurrentWidget(self.reserva_sombrilla)


    def actualizar_sombrillas_disponibles(self):

        dia = self.reserva_sombrilla.fecha.date().toString("yyyy-MM-dd")

        sombrillas = self.repo.cargar("sombrillas")

        disponibles = []

        for sombrilla in sombrillas:

            disponible = self.reserva_controller.disponible(sombrilla["id"],dia)

            if dia == QDate.currentDate().toString("yyyy-MM-dd"):

                if sombrilla["estado"] == "CERRADA":
                    disponible = False

            if disponible:

                disponibles.append(sombrilla)

        self.reserva_sombrilla.actualizar_sombrillas(disponibles)
        
    def confirmar_reserva_sombrilla(self):
        if self.usuario_actual is None:
            return

        sombrilla_id = self.reserva_sombrilla.sombrilla.currentData()

        if sombrilla_id is None:

            QMessageBox.warning(
                self,
                "Sin disponibilidad",
                "No hay sombrillas disponibles."
            )

            return

        dia = self.reserva_sombrilla.fecha.date().toString("yyyy-MM-dd")

        resultado = self.reserva_controller.reservar_sombrilla(
            self.usuario_actual["id"],
            sombrilla_id,
            dia
        )

        if resultado:

            QMessageBox.information(
                self,
                "Reserva realizada",
                "La sombrilla se ha reservado correctamente."
            )

            reservas = self.reserva_controller.reservas_usuario(self.usuario_actual["id"])
            self.usuario.actualizar_reservas(reservas)
            self.volver_dashboard_usuario()

        else:
            QMessageBox.warning(
                self,
                "Sombrilla no disponible",
                "La sombrilla ya está reservada para ese día."
            )

            self.actualizar_sombrillas_disponibles()

    def ir_gestion_personal(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        self.paginas.setCurrentWidget(self.gestion_personal)

    def volver_dashboard_admin(self):

        self.paginas.setCurrentWidget(self.admin)

    def crear_personal(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        administrador_id = self.usuario_actual["id"]

        nombre = self.gestion_personal.nombre.text()

        apellidos = self.gestion_personal.apellidos.text()

        dni = self.gestion_personal.dni.text()

        telefono = self.gestion_personal.telefono.text()

        correo = self.gestion_personal.correo.text()

        contrasena = self.gestion_personal.contrasena.text()

        rol = self.gestion_personal.rol.currentData()

        torre = self.gestion_personal.torre.currentText()

        resultado = self.usuario_controller.crear_personal(
            administrador_id,
            nombre,
            apellidos,
            dni,
            telefono,
            correo,
            contrasena,
            rol,
            torre
        )
        if resultado is True:
            QMessageBox.information(
                self,
                "Usuario creado",
                "El nuevo usuario se ha registrado correctamente."
            )

            self.gestion_personal.limpiar_campos()

            self.volver_dashboard_admin()

        elif resultado == "SIN_PERMISOS":
            QMessageBox.warning(
                self,
                "Error",
                "No tienes permisos para crear personal."
            )

        elif resultado == "DNI_INVALIDO":
            QMessageBox.warning(
                self,
                "Error",
                "El DNI introducido no es válido."
            )

        elif resultado == "TELEFONO_INVALIDO":
            QMessageBox.warning(
                self,
                "Error",
                "El teléfono debe tener 9 números."
            )

        elif resultado == "CORREO_EXISTENTE":
            QMessageBox.warning(
                self,
                "Error",
                "Ya existe un usuario con ese correo."
            )

        elif resultado == "DNI_EXISTENTE":
            QMessageBox.warning(
                self,
                "Error",
                "Ya existe un usuario con ese DNI."
            )

        elif resultado == "ROL_NO_PERMITIDO":
            QMessageBox.warning(
                self,
                "Error",
                "El rol seleccionado no está permitido."
            )

        else:
            QMessageBox.warning(
                self,
                "Error",
                "Comprueba que todos los datos estén completos."
            )

    def ir_gestion_usuarios(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        usuarios = self.usuario_controller.obtener_usuarios(self.usuario_actual["id"])

        if usuarios == "SIN_PERMISOS":

            QMessageBox.warning(
                self,
                "Error",
                "No tienes permisos para consultar usuarios."
            )

            return

        self.gestion_usuarios.actualizar_usuarios(usuarios)

        self.paginas.setCurrentWidget(self.gestion_usuarios)

    def bloquear_usuario(self):

        self.cambiar_estado_usuario("BLOQUEADO")

    def desbloquear_usuario(self):

        self.cambiar_estado_usuario("ACTIVO")

    def cambiar_estado_usuario(self, nuevo_estado):

        if self.usuario_actual is None:
            return

        usuario_id = (self.gestion_usuarios.obtener_usuario_seleccionado())

        if usuario_id is None:
            QMessageBox.warning(
                self,
                "Error",
                "Selecciona un usuario de la tabla."
            )

            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar operación",
            f"¿Quieres cambiar el estado de {usuario_id} a {nuevo_estado}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        resultado = self.usuario_controller.cambiar_estado_usuario(
            self.usuario_actual["id"],
            usuario_id,
            nuevo_estado
        )

        if resultado is True:
            QMessageBox.information(
                self,
                "Operación realizada",
                "El estado del usuario se ha actualizado correctamente."
            )

            usuarios = self.usuario_controller.obtener_usuarios(self.usuario_actual["id"])

            self.gestion_usuarios.actualizar_usuarios(usuarios)

        elif resultado == "MISMO_USUARIO":
            QMessageBox.warning(
                self,
                "Error",
                "No puedes modificar el estado de tu propia cuenta."
            )

        elif resultado == "MISMO_ESTADO":
            QMessageBox.information(
                self,
                "Información",
                "El usuario ya tiene ese estado."
            )

        elif resultado == "SIN_PERMISOS":
            QMessageBox.warning(
                self,
                "Error",
                "No tienes permisos para realizar esta operación."
            )

        elif resultado == "USUARIO_NO_EXISTE":
            QMessageBox.warning(
                self,
                "Error",
                "El usuario seleccionado no existe."
            )

        else:
            QMessageBox.warning(
                self,
                "Error",
                "No se ha podido modificar el estado del usuario."
            )
