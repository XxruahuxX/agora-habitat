import sys

from PyQt6.QtCore import QDate, QTimer

from PyQt6.QtWidgets import QScrollArea

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
    QMessageBox
)

from app.view.pagina_inicio import PaginaInicio
from app.view.pagina_login import PaginaLogin
from app.view.pagina_registro import PaginaRegistro
from app.view.pagina_admin import PaginaAdmin
from app.view.pagina_socorrista import PaginaSocorrista
from app.view.pagina_control_sombrillas import PaginaControlSombrillas
from app.view.pagina_alertas import PaginaAlertas
from app.view.pagina_usuario import PaginaUsuario
from app.view.pagina_perfil import PaginaPerfil
from app.view.pagina_reservas import PaginaReservas
from app.view.pagina_notificaciones import PaginaNotificaciones
from app.view.pagina_reserva_acceso import PaginaReservaAcceso
from app.view.pagina_reserva_sombrilla import PaginaReservaSombrilla
from app.view.pagina_reserva_aparcamiento import PaginaReservaAparcamiento
from app.view.pagina_gestion_admin import PaginaGestionAdmin
from app.view.barra_lateral import BarraLateral
from app.view.notificacion_emergente import NotificacionEmergente
from app.view.pagina_historial import PaginaHistorial
from app.view.pagina_recursos import PaginaRecursosAdmin
from app.view.pagina_recuperar_contrasena import PaginaRecuperarContrasena


from app.controller.usuario_controller import UsuarioController
from app.controller.historial_controller import HistorialController
from app.controller.reserva_controller import ReservaController

from app.model.repositorio_json import RepositorioJSON


class VentanaPrincipal(QWidget):

    def __init__(self, playa_controller, sombrilla_controller):

        super().__init__()

        # CONTROLADORES

        self.playa_controller = playa_controller
        self.sombrilla_controller = sombrilla_controller

        self.usuario_controller = UsuarioController()
        self.repo = RepositorioJSON()
        self.historial_controller = HistorialController(self.repo)
        self.reserva_controller = ReservaController(self.repo)

        self.usuario_actual = None

        # TEMPORIZADORES

        self.timer_refresco = QTimer(self)
        self.timer_refresco.timeout.connect(self.refrescar_dashboard)
        self.timer_refresco.start(5000)

        self.timer_admin = QTimer(self)
        self.timer_admin.timeout.connect(self.refrescar_admin)
        self.timer_admin.start(4000)

        # CONTROL DEL CAMBIO DE DÍA

        self.ultimo_dia_comprobado = QDate.currentDate()

        self.timer_cambio_dia = QTimer(self)
        self.timer_cambio_dia.timeout.connect(
            self.comprobar_cambio_dia
        )
        self.timer_cambio_dia.start(60000)

        # VENTANA

        self.setWindowTitle("Ágora Hábitat")
        self.resize(900, 700)

        self.setStyleSheet("""
            QWidget#VentanaPrincipal {
                background-color: #FBF8F1;
            }

            QStackedWidget {
                background-color: #FBF8F1;
            }
        """)

        self.setObjectName("VentanaPrincipal")

        # LAYOUT PRINCIPAL

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # BARRA LATERAL

        self.barra_lateral = None

        # PAGINAS

        self.paginas = QStackedWidget()

        self.inicio = PaginaInicio()
        self.login = PaginaLogin()
        self.recuperacion = PaginaRecuperarContrasena()
        self.registro = PaginaRegistro()
        self.control_sombrillas = PaginaControlSombrillas()
        self.alertas_socorrista = PaginaAlertas()
        self.admin = PaginaAdmin()
        self.socorrista = PaginaSocorrista()
        self.usuario = PaginaUsuario()

        self.gestion_admin = PaginaGestionAdmin()

        # GESTIÓN DE RECURSOS DEL ADMINISTRADOR

        self.recursos_admin = PaginaRecursosAdmin()

        # HISTORIAL DEL ADMINISTRADOR
        self.historial = PaginaHistorial(
            self.historial_controller,
            self.reserva_controller
        )

        self.perfil = PaginaPerfil()
        self.reservas = PaginaReservas()
        self.reserva_acceso = PaginaReservaAcceso()
        self.reserva_sombrilla = PaginaReservaSombrilla()
        self.reserva_aparcamiento = PaginaReservaAparcamiento()
        self.notificaciones = PaginaNotificaciones()

        # AÑADIR PAGINAS

        self.paginas.addWidget(self.inicio)
        self.paginas.addWidget(self.login)
        self.paginas.addWidget(self.recuperacion)
        self.paginas.addWidget(self.registro)

        self.paginas.addWidget(self.admin)
        
        self.paginas.addWidget(self.gestion_admin)
        self.paginas.addWidget(self.recursos_admin)
        self.paginas.addWidget(self.historial)

        self.paginas.addWidget(self.socorrista)
        self.paginas.addWidget(self.control_sombrillas)
        self.paginas.addWidget(self.alertas_socorrista)
        self.paginas.addWidget(self.usuario)

        self.paginas.addWidget(self.perfil)
        self.paginas.addWidget(self.reservas)
        self.paginas.addWidget(self.reserva_acceso)
        self.paginas.addWidget(self.reserva_sombrilla)
        self.paginas.addWidget(self.reserva_aparcamiento)
        self.paginas.addWidget(self.notificaciones)

        layout.addWidget(self.paginas, 1)

        # NAVEGACION INICIAL

        self.inicio.boton_login.clicked.connect(self.ir_login)
        self.inicio.boton_registro.clicked.connect(self.ir_registro)

        self.login.boton_volver.clicked.connect(self.ir_inicio)
        self.registro.boton_volver.clicked.connect(self.ir_inicio)

        self.login.boton_entrar.clicked.connect(
            self.validar_login
        )

        # ABRIR RECUPERACIÓN
        self.login.boton_recuperar.clicked.connect(
            self.ir_recuperacion
        )

        # VOLVER AL LOGIN
        self.recuperacion.volver_login.connect(
            self.ir_login
        )

        # RECUPERACIÓN COMPLETADA
        self.recuperacion.recuperacion_completada.connect(
            lambda: self.mostrar_exito(
                "Tu contraseña se ha actualizado correctamente."
            )
        )

        self.registro.boton_registrar.clicked.connect(
            self.registrar_usuario
        )

        # NAVEGACION USUARIO

        self.usuario.boton_perfil.clicked.connect(self.ir_perfil)
        # EDITAR PERFIL
        self.perfil.boton_guardar.clicked.connect(self.guardar_cambios_perfil)
    
        self.perfil.boton_guardar_contrasena.clicked.connect(self.guardar_nueva_contrasena)
        self.perfil.boton_volver.clicked.connect(
            self.volver_dashboard_usuario
        )

        self.usuario.boton_reservas.clicked.connect(self.ir_reservas)
        self.reservas.boton_volver.clicked.connect(
            self.volver_dashboard
        )

        self.usuario.boton_notificaciones.clicked.connect(
            self.ir_notificaciones
        )
        # NAVEGACIÓN DEL MAPA INTERACTIVO

        self.usuario.mapa_playa.zona_seleccionada.connect(
            self.navegar_desde_mapa
        )
        self.socorrista.mapa_playa.zona_seleccionada.connect(
            self.navegar_desde_mapa
        )
        self.admin.mapa_playa.zona_seleccionada.connect(
            self.navegar_desde_mapa
        )


        self.notificaciones.boton_volver.clicked.connect(
            self.volver_dashboard_usuario
        )
        # GESTIÓN DE NOTIFICACIONES

        self.notificaciones.marcar_leida_solicitada.connect(
            self.marcar_notificacion_leida
        )

        self.notificaciones.eliminar_solicitada.connect(
            self.eliminar_notificacion
        )

        self.notificaciones.marcar_todas_solicitada.connect(
            self.marcar_todas_notificaciones
        )

        self.reservas.cancelar_solicitada.connect(
            self.cancelar_reserva_usuario
        )

        # RESERVA ACCESO

        self.usuario.boton_acceso.clicked.connect(
            self.ir_reserva_acceso
        )

        self.reserva_acceso.boton_volver.clicked.connect(
            self.volver_dashboard_usuario
        )

        self.reserva_acceso.boton_reservar.clicked.connect(
            self.confirmar_reserva_acceso
        )

        # RESERVA SOMBRILLA

        self.usuario.boton_sombrilla.clicked.connect(
            self.ir_reserva_sombrilla
        )

        self.reserva_sombrilla.boton_volver.clicked.connect(
            self.volver_dashboard_usuario
        )

        self.reserva_sombrilla.boton_reservar.clicked.connect(
            self.confirmar_reserva_sombrilla
        )

        self.reserva_sombrilla.fecha.dateChanged.connect(
            self.actualizar_sombrillas_disponibles
        )

        # RESERVA APARCAMIENTO (usuario y socorrista)

        self.reserva_aparcamiento.boton_volver.clicked.connect(
            self.volver_dashboard
        )

        self.reserva_aparcamiento.boton_reservar.clicked.connect(
            self.confirmar_reserva_aparcamiento
        )

        self.reserva_aparcamiento.fecha.dateChanged.connect(
            self.actualizar_plazas_disponibles
        )

        # SOCORRISTA

        self.alertas_socorrista.boton_generar_alerta.clicked.connect(
            self.generar_alerta_socorrista
        )
        self.alertas_socorrista.boton_bandera_automatica.clicked.connect(
            self.activar_bandera_automatica
        )

        self.control_sombrillas.boton_forzar_cierre.clicked.connect(
            lambda: self.forzar_sombrillas("CERRAR")
        )

        self.control_sombrillas.boton_forzar_apertura.clicked.connect(
            lambda: self.forzar_sombrillas("ABRIR")
        )

        self.control_sombrillas.boton_automatico.clicked.connect(
            lambda: self.cambiar_modo_sombrillas("AUTOMATICO")
        )

        self.control_sombrillas.boton_manual.clicked.connect(
            lambda: self.cambiar_modo_sombrillas("MANUAL")
        )

        # ADMINISTRADOR

        self.gestion_admin.boton_crear.clicked.connect(
            self.crear_personal
        )

        self.gestion_admin.boton_bloquear.clicked.connect(
            self.bloquear_usuario
        )

        self.gestion_admin.boton_desbloquear.clicked.connect(
            self.desbloquear_usuario
        )
        # VOLVER DESDE GESTIÓN DE RECURSOS
 
        self.recursos_admin.boton_volver.clicked.connect(
            self.volver_dashboard_admin
        )

        # ACCESOS RÁPIDOS DEL DASHBOARD

        self.admin.boton_acceso_gestion.clicked.connect(
            self.ir_gestion_admin
        )

        self.admin.boton_acceso_historial.clicked.connect(
            self.ir_historial
        )
        # HISTORIAL

        self.historial.boton_volver.clicked.connect(
            self.volver_dashboard_admin
        )

        self.admin.boton_historico.clicked.connect(
            self.ir_historial
        )

        # PAGINA INICIAL

        self.paginas.setCurrentWidget(self.inicio)

        # REAJUSTAR DISEÑO AL CAMBIAR DE PÁGINA

        self.paginas.currentChanged.connect(
            self.reajustar_pagina_actual
        )

        # NOTIFICACIONES VISUALES

        self.notificacion_visual = NotificacionEmergente(self)


        # HISTORIAL DE MEDIDAS

    # NAVEGACIÓN A RECUPERACIÓN DE CONTRASEÑA

    def ir_recuperacion(self):

        self.paginas.setCurrentWidget(
            self.recuperacion
        )


    def ir_historial(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        # ACTUALIZAR DATOS REALES

        self.historial.actualizar()

        # MOSTRAR HISTORIAL

        self.paginas.setCurrentWidget(
            self.historial
        )

        self.marcar_menu("historial")
    # COMPROBAR CAMBIO DE DÍA

    def comprobar_cambio_dia(self):

        hoy = QDate.currentDate()

        if hoy == self.ultimo_dia_comprobado:
            return

        self.ultimo_dia_comprobado = hoy

        # ACTUALIZAR RESERVAS FINALIZADAS

        self.reserva_controller.finalizar_reservas()

        # SINCRONIZAR PLAZAS DEL NUEVO DÍA

        self.reserva_controller.sincronizar_plazas_hoy()

        # ACTUALIZAR DASHBOARD SEGÚN EL ROL

        if self.usuario_actual is None:
            return

        rol = self.usuario_actual["rol"]

        if rol == "ADMINISTRADOR":

            self.refrescar_admin()

        elif rol == "SOCORRISTA":

            self.refrescar_socorrista()

        elif rol == "USUARIO_REGISTRADO":

            self.refrescar_dashboard()

    # CAMBIO DE TAMAÑO DE LA VENTANA

    def resizeEvent(self, event):

        super().resizeEvent(event)

        # RECOLOCAR NOTIFICACIONES EMERGENTES

        if hasattr(self, "notificacion_visual"):

            if self.notificacion_visual.isVisible():
                self.notificacion_visual.recolocar()

        # REAJUSTAR PÁGINA ACTUAL

        if hasattr(self, "paginas"):

            self.reajustar_pagina_actual()

     # NOTIFICACIONES DE EXITO

    def mostrar_exito(self, mensaje):

        self.notificacion_visual.mostrar(
            mensaje,
            "exito"
        )

    # NOTIFICACIONES DE ERROR

    def mostrar_error(self, mensaje):

        self.notificacion_visual.mostrar(
            mensaje,
            "error"
        )

    # NOTIFICACIONES DE ADVERTENCIA

    def mostrar_advertencia(self, mensaje):

        self.notificacion_visual.mostrar(
            mensaje,
            "advertencia"
        )

    # CONFIRMACIÓN SÍ/NO

    def confirmar(self, titulo, mensaje):
        """Pregunta Sí/No. Por defecto queda marcado «No» para evitar errores."""
        respuesta = QMessageBox.question(
            self,
            titulo,
            mensaje,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return respuesta == QMessageBox.StandardButton.Yes

    # BARRA LATERAL

    def crear_barra_lateral(self, rol):

        # ELIMINAR BARRA ANTERIOR

        if self.barra_lateral is not None:

            self.layout().removeWidget(self.barra_lateral)
            self.barra_lateral.hide()
            self.barra_lateral.deleteLater()
            self.barra_lateral = None

        # CREAR BARRA SEGUN EL ROL

        self.barra_lateral = BarraLateral(rol)

        self.layout().insertWidget(
            0,
            self.barra_lateral
        )

        botones = self.barra_lateral.botones

        # OPCIONES USUARIO

        if rol == "USUARIO_REGISTRADO":

            botones["inicio"].clicked.connect(
                self.volver_dashboard_usuario
            )

            botones["acceso"].clicked.connect(
                self.ir_reserva_acceso
            )

            botones["sombrilla"].clicked.connect(
                self.ir_reserva_sombrilla
            )

            botones["reservas"].clicked.connect(
                self.ir_reservas
            )

            botones["notificaciones"].clicked.connect(
                self.ir_notificaciones
            )

            botones["perfil"].clicked.connect(
                self.ir_perfil
            )

            botones["aparcamiento"].clicked.connect(
                self.ir_reserva_aparcamiento
            )

        # OPCIONES ADMINISTRADOR

        # OPCIONES ADMINISTRADOR

        elif rol == "ADMINISTRADOR":

            botones["inicio"].clicked.connect(
                self.volver_dashboard_admin
            )

            botones["gestion"].clicked.connect(
                self.ir_gestion_admin
            )

            botones["recursos"].clicked.connect(
                self.ir_recursos_admin
            )

            botones["historial"].clicked.connect(
                self.ir_historial
            )

        # OPCIONES SOCORRISTA

        elif rol == "SOCORRISTA":

            botones["estado_playa"].clicked.connect(
                self.ir_estado_playa_socorrista
            )

            botones["sombrillas"].clicked.connect(
                self.ir_control_sombrillas
            )

            botones["alertas"].clicked.connect(
                self.ir_alertas_socorrista
            )

            botones["aparcamiento"].clicked.connect(
                self.ir_reserva_aparcamiento
            )

            botones["reservas"].clicked.connect(
                self.ir_reservas
            )

        # CERRAR SESION

        self.barra_lateral.boton_cerrar_sesion.clicked.connect(
            self.cerrar_sesion
        )

        if rol == "SOCORRISTA":
            self.marcar_menu("estado_playa")
        else:
            self.marcar_menu("inicio")


    def ir_recursos_admin(self, tipo="SOMBRILLA"):

        # COMPROBAR SESIÓN

        if self.usuario_actual is None:
            return

        # COMPROBAR ROL

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        # OBTENER RECURSOS REALES

        sombrillas = self.repo.cargar("sombrillas") or []

        plazas = self.repo.cargar("plazas") or []

        farolas = self.repo.cargar("farolas") or []

        # ACTUALIZAR LA VISTA

        self.recursos_admin.actualizar_recursos(
            sombrillas,
            plazas,
            farolas
        )

        # ELEGIR CATEGORÍA

        if tipo not in (
            "SOMBRILLA",
            "APARCAMIENTO",
            "FAROLA"
        ):
            tipo = "SOMBRILLA"

        self.recursos_admin.mostrar_seccion(tipo)

        # MOSTRAR PÁGINA

        self.paginas.setCurrentWidget(
            self.recursos_admin
        )

        # MARCAR MENÚ

        self.marcar_menu("recursos")
    def ir_gestion_admin(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        usuarios = self.usuario_controller.obtener_usuarios(
            self.usuario_actual["id"]
        )

        if usuarios == "SIN_PERMISOS":
            self.mostrar_error(
                "No tienes permisos para consultar usuarios."
            )
            return

        self.gestion_admin.actualizar_usuarios(usuarios)
        self.gestion_admin.actualizar_roles(
            self.repo.cargar("roles")
        )

        self.paginas.setCurrentWidget(self.gestion_admin)
        self.marcar_menu("gestion")
    def marcar_menu(self, opcion):

        if self.barra_lateral is not None:

            self.barra_lateral.marcar_activo(opcion)

    # CERRAR SESION

    def cerrar_sesion(self):

        self.usuario_actual = None

        self.login.usuario.clear()
        self.login.contrasena.clear()

        if self.barra_lateral is not None:

            self.layout().removeWidget(self.barra_lateral)

            self.barra_lateral.hide()
            self.barra_lateral.deleteLater()

            self.barra_lateral = None

        self.paginas.setCurrentWidget(self.inicio)

    # NAVEGACION GENERAL

    def ir_inicio(self):

        self.paginas.setCurrentWidget(self.inicio)

    def ir_login(self):

        self.paginas.setCurrentWidget(self.login)

    def ir_registro(self):

        self.paginas.setCurrentWidget(self.registro)

    # VOLVER AL INICIO SEGUN EL ROL

    def volver_dashboard(self):

        if (
            self.usuario_actual is not None
            and self.usuario_actual["rol"] == "SOCORRISTA"
        ):
            self.volver_dashboard_socorrista()

        else:
            self.volver_dashboard_usuario()

    # NAVEGACION USUARIO

    def volver_dashboard_usuario(self):

        self.paginas.setCurrentWidget(self.usuario)
        self.marcar_menu("inicio")

    def ir_estado_playa_usuario(self):

        # DE MOMENTO EL ESTADO SE MUESTRA EN EL DASHBOARD

        self.paginas.setCurrentWidget(self.usuario)
        self.marcar_menu("estado_playa")

    def ir_perfil(self):

        if self.usuario_actual is None:
            return

        self.perfil.actualizar_usuario(self.usuario_actual)

        self.paginas.setCurrentWidget(self.perfil)
        self.marcar_menu("perfil")

     # REAJUSTAR PÁGINA ACTUAL

    def reajustar_pagina_actual(self, indice=None):

        QTimer.singleShot(
            0,
            self.aplicar_diseno_pagina_actual
        )

    # APLICAR DISEÑO ADAPTABLE

    def aplicar_diseno_pagina_actual(self):

        if not hasattr(self, "paginas"):
            return

        pagina = self.paginas.currentWidget()

        if pagina is None:
            return

        # ACTUALIZAR LAYOUT PRINCIPAL

        if pagina.layout() is not None:
            pagina.layout().activate()

        # ACTUALIZAR ÁREAS DE SCROLL

        for scroll in pagina.findChildren(QScrollArea):

            if scroll.widget() is not None:

                contenido = scroll.widget()

                if contenido.layout() is not None:
                    contenido.layout().activate()

        # DASHBOARD DE USUARIO

        if pagina == self.usuario:

            ancho = pagina.width()
            columnas = 2 if ancho < 980 else 4

            if columnas != pagina._columnas_metricas:

                pagina._columnas_metricas = columnas
                pagina._organizar_metricas(columnas)

            pagina.zona_hexagono.setVisible(
                ancho >= 850
            )

            pagina.grid_paneles.setColumnStretch(0, 1)
            pagina.grid_paneles.setColumnStretch(
                1,
                1 if ancho >= 850 else 0
            )

        # PÁGINA DE RESERVAS

        elif pagina == self.reservas:

            pagina.actualizar_tamano_panel()

          # HISTORIAL DEL ADMINISTRADOR

        elif pagina == self.historial:

            pagina.actualizar_tamano_panel()


        # GESTIÓN DE RECURSOS DEL ADMINISTRADOR

        elif pagina == self.recursos_admin:

            pagina.actualizar_tamano_panel()

        # RESERVA DE SOMBRILLA

        elif pagina == self.reserva_sombrilla:

            pagina.actualizar_tamano_panel()

        # PERFIL

        elif pagina == self.perfil:

            pagina.actualizar_tamano_panel()

        # NOTIFICACIONES

        elif pagina == self.notificaciones:

            pagina.actualizar_tamano_panel()

        # ACTUALIZAR LA GEOMETRÍA

        if pagina.layout() is not None:
            pagina.layout().activate()

        pagina.update()

    # GUARDAR CAMBIOS DEL PERFIL
    def guardar_cambios_perfil(self):

        if self.usuario_actual is None:
            return

        resultado = self.usuario_controller.actualizar_perfil(
            self.usuario_actual["id"],
            self.perfil.nombre.text(),
            self.perfil.apellidos.text(),
            self.perfil.correo.text(),
            self.perfil.telefono.text(),
            self.perfil.matricula.text()
        )

        # CAMBIOS GUARDADOS

        if isinstance(resultado, dict):

            # ACTUALIZAR USUARIO EN SESION

            self.usuario_actual = resultado

            # ACTUALIZAR DATOS DEL PERFIL

            self.perfil.actualizar_usuario(resultado)

            # ACTUALIZAR BIENVENIDA DEL DASHBOARD

            self.usuario.actualizar_usuario(resultado)

            # NOTIFICACION

            self.mostrar_exito(
                "Los datos de tu perfil se han actualizado correctamente."
            )

        elif resultado == "DATOS_INCOMPLETOS":

            self.mostrar_advertencia(
                "Completa los campos obligatorios."
            )

        elif resultado == "TELEFONO_INVALIDO":

            self.mostrar_error(
                "El teléfono debe contener 9 números."
            )

        elif resultado == "CORREO_INVALIDO":

            self.mostrar_error(
                "Introduce un correo electrónico válido."
            )

        elif resultado == "CORREO_EXISTENTE":

            self.mostrar_error(
                "Ya existe otra cuenta con ese correo electrónico."
            )

        elif resultado == "USUARIO_BLOQUEADO":

            self.mostrar_error(
                "Tu cuenta está bloqueada y no puedes modificarla."
            )

        elif resultado == "USUARIO_NO_EXISTE":

            self.mostrar_error(
                "No se ha encontrado tu cuenta."
            )

        else:

            self.mostrar_error(
                "No se han podido guardar los cambios."
            )

    # NAVEGACIÓN DESDE EL MAPA

    def navegar_desde_mapa(self, zona):

        if self.usuario_actual is None:
            return

        rol = self.usuario_actual["rol"]

        if rol == "USUARIO_REGISTRADO":

            if zona == "sombrillas":
                self.ir_reserva_sombrilla()

            elif zona == "aparcamiento":
                self.ir_reserva_aparcamiento()

            elif zona == "playa":
                self.ir_reserva_acceso()

        elif rol == "SOCORRISTA":

            if zona == "sombrillas":
                self.ir_control_sombrillas()

            elif zona == "aparcamiento":
                self.ir_reserva_aparcamiento()

            elif zona in ("bandera", "torres"):
                self.ir_alertas_socorrista()

        # NAVEGACIÓN DEL ADMINISTRADOR

        elif rol == "ADMINISTRADOR":

            # SOMBRILLAS

            if zona == "sombrillas":

                self.ir_recursos_admin("SOMBRILLA")

            # APARCAMIENTO

            elif zona == "aparcamiento":

                self.ir_recursos_admin("APARCAMIENTO")

            # FAROLAS

            elif zona == "farolas":

                self.ir_recursos_admin("FAROLA")

            # TORRES DE SOCORRISMO

            elif zona == "torres":

                self.ir_gestion_admin()

            # BANDERA

            elif zona == "bandera":

                self.ir_historial()

            # ACCESO A LA PLAYA

            elif zona == "playa":

                self.volver_dashboard_admin()

    # ACTUALIZAR ESTADO DEL MAPA

    def actualizar_mapa_playa(self):

        if self.usuario_actual is None:
            return

        rol = self.usuario_actual["rol"]

        if rol not in ("USUARIO_REGISTRADO", "SOCORRISTA"):
            return

        # OBTENER ESTADOS REALES

        datos = self.reserva_controller.estados_mapa()

        playa = self.repo.cargar_objeto("playa")
        farolas = self.repo.cargar("farolas") or []

        bandera = playa["estado"]["bandera"]

        estado_farolas = (
            "ENCENDIDAS"
            if any(f.get("encendida", False) for f in farolas)
            else "APAGADAS"
        )

        # SELECCIONAR MAPA SEGÚN EL ROL

        if rol == "USUARIO_REGISTRADO":
            mapa = self.usuario.mapa_playa

        else:
            mapa = self.socorrista.mapa_playa

        # ACTUALIZAR MAPA

        mapa.actualizar_datos(
            sombrillas=datos["sombrillas"],
            plazas=datos["plazas"],
            bandera=bandera,
            farolas=estado_farolas
        )

    # CAMBIAR CONTRASEÑA
    def guardar_nueva_contrasena(self):

        if self.usuario_actual is None:
            return

        resultado = self.usuario_controller.cambiar_contrasena(
            self.usuario_actual["id"],
            self.perfil.contrasena_actual.text(),
            self.perfil.nueva_contrasena.text(),
            self.perfil.repetir_contrasena.text()
        )

        # CONTRASEÑA ACTUALIZADA

        if resultado is True:

            # CERRAR FORMULARIO Y LIMPIAR CONTRASEÑAS

            self.perfil.ocultar_cambio_contrasena()

            # NOTIFICACION

            self.mostrar_exito(
                "Tu contraseña se ha actualizado correctamente."
            )

        elif resultado == "CONTRASENA_INCORRECTA":

            self.mostrar_error(
                "La contraseña actual es incorrecta."
            )

        elif resultado == "CONTRASENA_CORTA":

            self.mostrar_advertencia(
                "La nueva contraseña debe tener al menos 8 caracteres."
            )

        elif resultado == "CONTRASENAS_NO_COINCIDEN":

            self.mostrar_error(
                "Las nuevas contraseñas no coinciden."
            )

        elif resultado == "MISMA_CONTRASENA":

            self.mostrar_advertencia(
                "La nueva contraseña debe ser diferente de la actual."
            )

        elif resultado == "USUARIO_BLOQUEADO":

            self.mostrar_error(
                "Tu cuenta está bloqueada."
            )

        elif resultado == "USUARIO_NO_EXISTE":

            self.mostrar_error(
                "No se ha encontrado tu cuenta."
            )

        else:

            self.mostrar_error(
                "No se ha podido actualizar la contraseña."
            )
    def ir_reservas(self):

        if self.usuario_actual is None:
            return

        reservas = self.reserva_controller.reservas_usuario(
            self.usuario_actual["id"]
        )

        self.reservas.actualizar_reservas(reservas)

        self.paginas.setCurrentWidget(self.reservas)
        self.marcar_menu("reservas")

    def ir_notificaciones(self):

        if self.usuario_actual is None:
            return

        self.actualizar_centro_notificaciones()

        self.paginas.setCurrentWidget(self.notificaciones)
        self.marcar_menu("notificaciones")

    def actualizar_centro_notificaciones(self):

        if self.usuario_actual is None:
            return

        usuario_id = self.usuario_actual["id"]
        notificaciones = self.repo.cargar("notificaciones") or []

        notificaciones_usuario = []

        for indice, notificacion in enumerate(notificaciones):

            if notificacion.get("usuario_id") == usuario_id:

                datos = notificacion.copy()
                datos["_indice_repo"] = indice
                notificaciones_usuario.append(datos)

        self.notificaciones.actualizar_notificaciones(
            notificaciones_usuario
        )

        sin_leer = sum(
            not n.get("leida", False)
            for n in notificaciones_usuario
        )

        self.usuario.actualizar_notificaciones(sin_leer)

        if self.barra_lateral is not None:
            self.barra_lateral.actualizar_notificaciones(sin_leer)

    def marcar_notificacion_leida(self, indice):

        if self.usuario_actual is None:
            return

        notificaciones = self.repo.cargar("notificaciones") or []

        if not 0 <= indice < len(notificaciones):
            return

        if notificaciones[indice].get("usuario_id") != self.usuario_actual["id"]:
            return

        if notificaciones[indice].get("leida", False):
            return

        notificaciones[indice]["leida"] = True

        self.repo.guardar("notificaciones", notificaciones)

        self.actualizar_centro_notificaciones()

    def marcar_todas_notificaciones(self):

        if self.usuario_actual is None:
            return

        notificaciones = self.repo.cargar("notificaciones") or []
        modificadas = False

        for notificacion in notificaciones:

            if (
                notificacion.get("usuario_id") == self.usuario_actual["id"]
                and not notificacion.get("leida", False)
            ):
                notificacion["leida"] = True
                modificadas = True

        if modificadas:

            self.repo.guardar("notificaciones", notificaciones)

            self.mostrar_exito(
                "Todas las notificaciones se han marcado como leídas."
            )

        self.actualizar_centro_notificaciones()

    def eliminar_notificacion(self, indice):

        if self.usuario_actual is None:
            return

        notificaciones = self.repo.cargar("notificaciones") or []

        if not 0 <= indice < len(notificaciones):
            return

        if notificaciones[indice].get("usuario_id") != self.usuario_actual["id"]:
            return

        respuesta = QMessageBox.question(
            self,
            "Eliminar notificación",
            "¿Quieres eliminar esta notificación?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        del notificaciones[indice]

        self.repo.guardar("notificaciones", notificaciones)

        self.actualizar_centro_notificaciones()

        self.mostrar_exito(
            "La notificación se ha eliminado correctamente."
        )

    # NAVEGACION SOCORRISTA

    def volver_dashboard_socorrista(self):

        self.paginas.setCurrentWidget(self.socorrista)
        self.marcar_menu("inicio")

    def ir_estado_playa_socorrista(self):

        self.paginas.setCurrentWidget(self.socorrista)
        self.marcar_menu("estado_playa")
    def ir_control_sombrillas(self):
        self.refrescar_socorrista()
        self.paginas.setCurrentWidget(self.control_sombrillas)
        self.marcar_menu("sombrillas")

    def ir_alertas_socorrista(self):
        self.refrescar_socorrista()
        self.paginas.setCurrentWidget(self.alertas_socorrista)
        self.marcar_menu("alertas")

    def validar_login(self):

        identificador = self.login.usuario.text()
        contrasena = self.login.contrasena.text()

        resultado = self.usuario_controller.login(
            identificador,
            contrasena
        )

        if isinstance(resultado, dict):

            self.usuario_actual = resultado

            # COMPROBAR RESERVAS PENDIENTES

            self.reserva_controller.finalizar_reservas()

            rol = resultado["rol"]

            # CREAR BARRA LATERAL

            self.crear_barra_lateral(rol)

            # ADMINISTRADOR

            if rol == "ADMINISTRADOR":

                self.admin.actualizar_usuario(resultado)

                farolas = self.repo.cargar("farolas")

                estado_farolas = "APAGADAS"

                if any(f["encendida"] for f in farolas):
                    estado_farolas = "ENCENDIDAS"

                self.admin.actualizar_estadisticas(

                    self.historial_controller.usuarios_registrados(),
                    self.historial_controller.reservas_totales(),
                    self.historial_controller.total_alertas(),
                    self.historial_controller.maximo_viento(),
                    self.historial_controller.media_viento(),
                    self.historial_controller.media_luz(),
                    estado_farolas
                )

                self.refrescar_admin()
                self.paginas.setCurrentWidget(self.admin)

            # SOCORRISTA
            

            elif rol == "SOCORRISTA":

                self.socorrista.actualizar_usuario(resultado)

                self.refrescar_socorrista()

                self.paginas.setCurrentWidget(self.socorrista)

            # USUARIO REGISTRADO

            else:

                self.usuario.actualizar_usuario(resultado)

                self.refrescar_dashboard()

                reservas = self.reserva_controller.reservas_usuario(
                    resultado["id"]
                )

                self.usuario.actualizar_reservas(reservas)

                self.paginas.setCurrentWidget(self.usuario)
        
        elif resultado == "BLOQUEADO":

            self.mostrar_error(
                "Tu cuenta está bloqueada.\n\n"
                "Contacta con un administrador para solicitar su reactivación."
            )

        elif isinstance(resultado, str) and resultado.startswith(
            "BLOQUEO_TEMPORAL:"
        ):

            segundos = int(resultado.split(":")[1])

            minutos = max(1, (segundos + 59) // 60)

            self.mostrar_error(
                "Has alcanzado el límite de intentos.\n\n"
                "Tu cuenta está bloqueada temporalmente.\n\n"
                f"Tiempo restante aproximado: {minutos} minuto(s)."
            )

        elif isinstance(resultado, str) and resultado.startswith(
            "INTENTOS_RESTANTES:"
        ):

            restantes = int(resultado.split(":")[1])

            self.mostrar_advertencia(
                "Las credenciales introducidas no son correctas.\n\n"
                f"Te quedan {restantes} intento(s) antes "
                "del bloqueo temporal."
            )

        else:

            self.mostrar_error(
                "No se ha podido iniciar sesión.\n"
                "Comprueba tus credenciales."
            )

    # REGISTRO

    def registrar_usuario(self):

        # COMPROBAR CONTRASEÑAS

        if self.registro.contrasena.text() != (
            self.registro.repetir_contrasena.text()
        ):

            self.mostrar_error(
                "Las contraseñas no coinciden."
            )

            return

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

            self.ir_inicio()

            self.mostrar_exito(
                "Usuario registrado correctamente. Ya puedes iniciar sesión."
            )

        elif resultado == "DNI_INVALIDO":

            self.mostrar_error(
                "El DNI introducido no es válido."
            )

        elif resultado == "TELEFONO_INVALIDO":

            self.mostrar_error(
                "El teléfono debe tener 9 números."
            )

        else:

            self.mostrar_error(
                "Ya existe un usuario con ese correo electrónico."
            )

    # REFRESCAR DASHBOARD USUARIO

     # REFRESCAR DASHBOARD USUARIO

    def refrescar_dashboard(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] == "SOCORRISTA":
            self.refrescar_socorrista()
            return

        if self.usuario_actual["rol"] != "USUARIO_REGISTRADO":
            return

        # ESTADO DE LA PLAYA

        playa = self.repo.cargar_objeto("playa")
        medidas = self.repo.cargar("medidas")

        viento = 0
        luz = 0

        medidas_viento = [
            m for m in medidas
            if m["sensor_id"] == "se01"
        ]

        if medidas_viento:
            viento = medidas_viento[-1]["valor"]

        medidas_luz = [
            m for m in medidas
            if m["sensor_id"] == "se04"
        ]

        if medidas_luz:
            luz = medidas_luz[-1]["valor"]

        self.usuario.actualizar_estado_playa(
            playa["estado"]["bandera"],
            playa["estado"]["aforo_actual"],
            viento,
            luz
        )

        # SOMBRILLAS

        sombrillas = self.repo.cargar("sombrillas")

        libres = len([
            s for s in sombrillas
            if s["estado"] == "LIBRE"
        ])

        reservadas = len([
            s for s in sombrillas
            if s["estado"] == "RESERVADA"
        ])

        cerradas = len([
            s for s in sombrillas
            if s["estado"] == "CERRADA"
        ])

        self.usuario.actualizar_sombrillas(
            libres,
            reservadas,
            cerradas
        )

        # APARCAMIENTO

        plazas = self.repo.cargar("plazas")

        plazas_libres = len([
            p for p in plazas
            if p["estado"] == "LIBRE"
        ])

        plazas_ocupadas = len([
            p for p in plazas
            if p["estado"] == "OCUPADA"
        ])

        plazas_reservadas = len([
            p for p in plazas
            if p["estado"] == "RESERVADA"
        ])

        self.usuario.actualizar_plazas(
            plazas_libres,
            plazas_ocupadas,
            plazas_reservadas
        )

        # FAROLAS

        farolas = self.repo.cargar("farolas")

        estado_farolas = "APAGADAS"

        if any(f["encendida"] for f in farolas):
            estado_farolas = "ENCENDIDAS"

        self.usuario.actualizar_farolas(
            estado_farolas
        )

        # NOTIFICACIONES

        notificaciones = self.repo.cargar("notificaciones") or []

        sin_leer = 0

        for notificacion in notificaciones:

            if (
                notificacion.get("usuario_id") == self.usuario_actual["id"]
                and not notificacion.get("leida", False)
            ):
                sin_leer += 1

        self.usuario.actualizar_notificaciones(
            sin_leer
        )

        # ACTUALIZAR CONTADOR EN LA BARRA LATERAL

        if self.barra_lateral is not None:

            self.barra_lateral.actualizar_notificaciones(
                sin_leer
            )

        # ACTUALIZAR PÁGINA DE NOTIFICACIONES

        if self.paginas.currentWidget() == self.notificaciones:

            self.actualizar_centro_notificaciones()

        # ACTUALIZAR RESERVAS DEL USUARIO

        reservas = self.reserva_controller.reservas_usuario(
            self.usuario_actual["id"]
        )
         # ACTUALIZAR MAPA ISOMÉTRICO

        self.actualizar_mapa_playa()

        self.usuario.actualizar_reservas(reservas)

        # ACTUALIZAR PÁGINA MIS RESERVAS

        if self.paginas.currentWidget() == self.reservas:

            self.reservas.actualizar_reservas(reservas)

    # REFRESCAR ADMINISTRADOR

    def refrescar_admin(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        # OBTENER DATOS

        playa = self.repo.cargar_objeto("playa")
        configuracion = self.repo.cargar_objeto("configuracion")

        sombrillas = self.repo.cargar("sombrillas") or []
        plazas = self.repo.cargar("plazas") or []
        reservas = self.repo.cargar("reservas") or []
        alertas = self.repo.cargar("alertas") or []
        farolas = self.repo.cargar("farolas") or []

        # ACTUALIZAR GESTIÓN DE RECURSOS

        if self.paginas.currentWidget() == self.recursos_admin:

            self.recursos_admin.actualizar_recursos(
                sombrillas,
                plazas,
                farolas
            )

        estado_farolas = (
            "ENCENDIDAS"
            if any(f.get("encendida", False) for f in farolas)
            else "APAGADAS"
        )

        # ESTADÍSTICAS GENERALES

        self.admin.actualizar_estadisticas(
            self.historial_controller.usuarios_registrados(),
            self.historial_controller.reservas_totales(),
            self.historial_controller.total_alertas(),
            self.historial_controller.maximo_viento(),
            self.historial_controller.media_viento(),
            self.historial_controller.media_luz(),
            estado_farolas
        )

        # RESUMEN DE SUPERVISIÓN

        self.admin.actualizar_resumen(
            playa,
            configuracion,
            sombrillas,
            plazas,
            reservas,
            alertas
        )

        # ESTADOS REALES DEL MAPA

        datos_mapa = self.reserva_controller.estados_mapa()

        self.admin.mapa_playa.actualizar_datos(
            sombrillas=datos_mapa["sombrillas"],
            plazas=datos_mapa["plazas"],
            bandera=playa["estado"]["bandera"],
            farolas=estado_farolas
        )

    # REFRESCAR SOCORRISTA

    def refrescar_socorrista(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "SOCORRISTA":
            return

        playa = self.repo.cargar_objeto("playa")
        medidas = self.repo.cargar("medidas")
        alertas = self.repo.cargar("alertas")
        sombrillas = self.repo.cargar("sombrillas")

        viento = 0
        luz = 0

        # SENSORES

        medidas_viento = [
            m for m in medidas
            if m["sensor_id"] == "se01"
        ]

        if medidas_viento:
            viento = medidas_viento[-1]["valor"]

        medidas_luz = [
            m for m in medidas
            if m["sensor_id"] == "se04"
        ]

        if medidas_luz:
            luz = medidas_luz[-1]["valor"]

        # ESTADO DE LA PLAYA

        self.socorrista.actualizar_estado(
            playa["estado"]["bandera"],
            self.reserva_controller.aforo_hoy(),
            viento,
            luz
        )

        # SOMBRILLAS

        libres = len([
            s for s in sombrillas
            if s["estado"] == "LIBRE"
        ])

        reservadas = len([
            s for s in sombrillas
            if s["estado"] == "RESERVADA"
        ])

        cerradas = len([
            s for s in sombrillas
            if s["estado"] == "CERRADA"
        ])

        self.socorrista.actualizar_sombrillas(
            libres,
            reservadas,
            cerradas
        )

        # ALERTAS DEL DASHBOARD

        ultima = "-"

        if alertas:
            ultima = alertas[-1]["descripcion"]

        self.socorrista.actualizar_alertas(
            len(alertas),
            ultima
        )

        # FAROLAS

        farolas = self.repo.cargar("farolas")

        estado_farolas = "APAGADAS"

        if any(f["encendida"] for f in farolas):
            estado_farolas = "ENCENDIDAS"

        self.socorrista.actualizar_farolas(
            estado_farolas
        )

        # CONTROL DE SOMBRILLAS

        conf = self.repo.cargar_objeto("configuracion")

        viento_hoy = [
            m["valor"] for m in self.playa_controller.viento_hoy()
        ]

        self.control_sombrillas.actualizar_sombrillas(sombrillas)

        self.control_sombrillas.actualizar_modo(
            playa["configuracion"]["modo_sombrillas"]
        )

        self.control_sombrillas.grafica.actualizar(
            viento_hoy[-200:],
            conf["umbral_viento_kmh"]
        )

        # ALERTAS Y BANDERAS

        self.alertas_socorrista.actualizar_bandera(
            playa["estado"]["bandera"]
        )

        control = self.playa_controller.obtener_control_bandera()

        self.alertas_socorrista.actualizar_modo_bandera(
            control["modo_bandera"],
            control["bandera_manual"]
        )

        self.alertas_socorrista.actualizar_alertas(
            self.playa_controller.alertas_hoy()
        )

        # BANDERA RECOMENDADA SEGÚN EL VIENTO

        if medidas_viento:

            bandera_recomendada = (
                self.playa_controller._bandera_recomendada(viento)
            )

            self.alertas_socorrista.actualizar_recomendacion(
                bandera_recomendada,
                viento
            )
        # ACTUALIZAR MAPA DEL SOCORRISTA

        self.actualizar_mapa_playa()

    # CONTROL SOCORRISTA

    def generar_alerta_socorrista(self):

        if self.usuario_actual is None:
            return

        bandera = self.alertas_socorrista.bandera_seleccionada
        motivo = self.alertas_socorrista.motivo.text().strip()

        if bandera is None:
            self.mostrar_advertencia("Elige una bandera.")
            return

        if not motivo:
            self.mostrar_advertencia("Escribe el motivo de la alerta.")
            return

        self.playa_controller.cambiar_bandera(
            bandera,
            motivo,
            self.usuario_actual["id"]
        )

        self.alertas_socorrista.limpiar()
        self.mostrar_exito("Alerta generada correctamente.")
        self.refrescar_socorrista()


    def activar_bandera_automatica(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "SOCORRISTA":
            return

        bandera = self.playa_controller.activar_control_automatico(
            self.usuario_actual["id"]
        )

        self.mostrar_exito(
            f"Control automático activado. Bandera actual: {bandera}"
        )

        self.refrescar_socorrista()
    

    def forzar_sombrillas(self, accion):

        if self.usuario_actual is None:
            return

        ambito = self.control_sombrillas.ambito()

        if ambito == []:
            self.mostrar_advertencia("Selecciona al menos una sombrilla.")
            return

        # CONFIRMAR SOLO EL CIERRE: AVISA A LOS USUARIOS CON RESERVA

        if accion == "CERRAR":

            if ambito == "TODAS":
                texto = "todas las sombrillas"
            elif isinstance(ambito, str) and ambito.startswith("FILA_"):
                texto = f"las sombrillas de la fila {ambito.split('_')[1]}"
            else:
                texto = f"{len(ambito)} sombrilla(s): {', '.join(ambito)}"

            if not self.confirmar(
                "Cerrar sombrillas",
                f"¿Quieres cerrar {texto}?\n\n"
                "Se avisará a los usuarios con reserva y se generará una alerta."
            ):
                return

        try:
            self.sombrilla_controller.forzar(
                accion,
                ambito,
                self.usuario_actual["id"]
            )
        except (PermissionError, ValueError) as error:
            self.mostrar_error(str(error))
            return

        self.refrescar_socorrista()

    def cambiar_modo_sombrillas(self, modo):

        if self.usuario_actual is None:
            return

        self.sombrilla_controller.cambiar_modo(
            modo,
            self.usuario_actual["id"]
        )

        self.refrescar_socorrista()

    # CANCELAR RESERVA

    def cancelar_reserva_usuario(self, reserva_id):

        if self.usuario_actual is None:
            return

        if not reserva_id:

            self.mostrar_advertencia(
                "No se ha seleccionado ninguna reserva."
            )

            return

        # CANCELAR RESERVA

        resultado = self.reserva_controller.cancelar_reserva(
            reserva_id,
            self.usuario_actual["id"]
        )

        if resultado:

            # ACTUALIZAR LISTADO

            reservas = self.reserva_controller.reservas_usuario(
                self.usuario_actual["id"]
            )

            self.reservas.actualizar_reservas(reservas)

            # ACTUALIZAR DASHBOARD

            self.usuario.actualizar_reservas(reservas)

            # NOTIFICACION

            self.mostrar_exito(
                "La reserva se ha cancelado correctamente."
            )

        else:

            self.mostrar_error(
                "No se ha podido cancelar la reserva."
            )

    # RESERVAR ACCESO

    def ir_reserva_acceso(self):

        if self.usuario_actual is None:
            return

        self.reserva_acceso.fecha.setMinimumDate(
            QDate.currentDate()
        )

        self.reserva_acceso.fecha.setDate(
            QDate.currentDate()
        )

        self.paginas.setCurrentWidget(self.reserva_acceso)

        self.marcar_menu("acceso")

    def confirmar_reserva_acceso(self):

        if self.usuario_actual is None:
            return

        usuario_id = self.usuario_actual["id"]

        dia = self.reserva_acceso.fecha.date().toString(
            "yyyy-MM-dd"
        )

        personas = self.reserva_acceso.personas.value()

        hora_prevista = self.reserva_acceso.hora.time().toString(
            "HH:mm"
        )

        resultado = self.reserva_controller.reservar_acceso(
            usuario_id,
            dia,
            personas,
            hora_prevista
        )

        if resultado is True:

            reservas = self.reserva_controller.reservas_usuario(
                usuario_id
            )

            self.reservas.actualizar_reservas(reservas)
            self.usuario.actualizar_reservas(reservas)

            self.volver_dashboard_usuario()

            self.notificacion_visual.mostrar(
                "La reserva de acceso se ha realizado correctamente.",
                "exito"
            )

        elif resultado == "RESERVA_DUPLICADA":

            self.notificacion_visual.mostrar(
                "Ya tienes una reserva de acceso para ese día.",
                "advertencia"
            )

        elif resultado == "AFORO_COMPLETO":

            self.notificacion_visual.mostrar(
                "No hay suficientes plazas disponibles para ese día.",
                "advertencia"
            )

        elif resultado == "FECHA_INVALIDA":

            self.notificacion_visual.mostrar(
                "No puedes reservar acceso para una fecha anterior.",
                "error"
            )

        elif resultado == "PERSONAS_INVALIDAS":

            self.notificacion_visual.mostrar(
                "El número de personas debe ser mayor que cero.",
                "error"
            )

        else:

            self.notificacion_visual.mostrar(
                "No se ha podido realizar la reserva. Comprueba los datos.",
                "error"
            )

    # RESERVAR SOMBRILLA

    def ir_reserva_sombrilla(self):

        if self.usuario_actual is None:
            return

        self.reserva_sombrilla.fecha.setMinimumDate(
            QDate.currentDate()
        )

        self.reserva_sombrilla.fecha.setDate(
            QDate.currentDate()
        )

        self.actualizar_sombrillas_disponibles()

        self.paginas.setCurrentWidget(
            self.reserva_sombrilla
        )

        self.marcar_menu("sombrilla")

    def actualizar_sombrillas_disponibles(self):

        dia = self.reserva_sombrilla.fecha.date().toString(
            "yyyy-MM-dd"
        )

        sombrillas = self.repo.cargar("sombrillas")

        sombrillas_mapa = []

        for sombrilla in sombrillas:

            disponible = self.reserva_controller.disponible(
                sombrilla["id"],
                dia
            )

            cerrada_hoy = (
                dia == QDate.currentDate().toString("yyyy-MM-dd")
                and sombrilla["estado"] == "CERRADA"
            )

            if cerrada_hoy:

                estado_visual = "CERRADA"

            elif not disponible:

                estado_visual = "RESERVADA"

            else:

                estado_visual = "LIBRE"

            datos = sombrilla.copy()
            datos["estado_visual"] = estado_visual

            sombrillas_mapa.append(datos)

        self.reserva_sombrilla.actualizar_sombrillas(
            sombrillas_mapa
        )

    def confirmar_reserva_sombrilla(self):

        if self.usuario_actual is None:
            return

        sombrilla_id = (
            self.reserva_sombrilla.obtener_sombrilla_seleccionada()
        )

        if sombrilla_id is None:

            self.mostrar_advertencia(
                "Selecciona una sombrilla disponible."
            )

            return

        dia = self.reserva_sombrilla.fecha.date().toString(
            "yyyy-MM-dd"
        )

        resultado = self.reserva_controller.reservar_sombrilla(
            self.usuario_actual["id"],
            sombrilla_id,
            dia
        )

        if resultado:

            reservas = self.reserva_controller.reservas_usuario(
                self.usuario_actual["id"]
            )

            self.usuario.actualizar_reservas(reservas)
            self.reservas.actualizar_reservas(reservas)

            self.volver_dashboard_usuario()

            self.mostrar_exito(
                f"La sombrilla {sombrilla_id.upper()} "
                "se ha reservado correctamente."
            )

        else:

            self.mostrar_error(
                "La sombrilla ya no está disponible "
                "para la fecha seleccionada."
            )

            self.actualizar_sombrillas_disponibles()

    # RESERVAR APARCAMIENTO

    def ir_reserva_aparcamiento(self):

        if self.usuario_actual is None:
            return

        self.reserva_aparcamiento.fecha.setMinimumDate(
            QDate.currentDate()
        )

        self.reserva_aparcamiento.fecha.setDate(
            QDate.currentDate()
        )

        self.reserva_aparcamiento.matricula.setText(
            self.usuario_actual.get("matricula") or ""
        )

        self.actualizar_plazas_disponibles()

        self.paginas.setCurrentWidget(
            self.reserva_aparcamiento
        )

        self.marcar_menu("aparcamiento")

    def actualizar_plazas_disponibles(self):

        dia = self.reserva_aparcamiento.fecha.date().toString(
            "yyyy-MM-dd"
        )

        self.reserva_aparcamiento.actualizar_plazas(
            self.reserva_controller.plazas_disponibles(dia)
        )

    def confirmar_reserva_aparcamiento(self):

        if self.usuario_actual is None:
            return

        plaza_id = self.reserva_aparcamiento.plaza.currentData()

        if plaza_id is None:

            self.notificacion_visual.mostrar(
                "No hay plazas disponibles para la fecha seleccionada.",
                "advertencia"
            )

            return

        dia = self.reserva_aparcamiento.fecha.date().toString(
            "yyyy-MM-dd"
        )

        resultado = self.reserva_controller.reservar_aparcamiento(
            self.usuario_actual["id"],
            plaza_id,
            self.reserva_aparcamiento.matricula.text(),
            dia
        )

        if resultado is True:

            reservas = self.reserva_controller.reservas_usuario(
                self.usuario_actual["id"]
            )

            self.reservas.actualizar_reservas(reservas)
            self.usuario.actualizar_reservas(reservas)

            self.refrescar_dashboard()

            self.volver_dashboard()

            self.notificacion_visual.mostrar(
                "La plaza de aparcamiento se ha reservado correctamente.",
                "exito"
            )

        elif resultado == "MATRICULA_INVALIDA":

            self.notificacion_visual.mostrar(
                "La matrícula no es válida. Usa el formato 1234ABC.",
                "advertencia"
            )

        elif resultado == "RESERVA_DUPLICADA":

            self.notificacion_visual.mostrar(
                "Ya tienes una reserva de aparcamiento para ese día.",
                "advertencia"
            )

        elif resultado == "PLAZA_NO_DISPONIBLE":

            self.notificacion_visual.mostrar(
                "La plaza ya no está disponible para ese día.",
                "error"
            )

            self.actualizar_plazas_disponibles()

        elif resultado == "FECHA_INVALIDA":

            self.notificacion_visual.mostrar(
                "No puedes reservar aparcamiento para una fecha anterior.",
                "error"
            )

        else:

            self.notificacion_visual.mostrar(
                "No se ha podido realizar la reserva. Comprueba los datos.",
                "error"
            )

    # NAVEGACION ADMINISTRADOR

    def volver_dashboard_admin(self):

        self.paginas.setCurrentWidget(self.admin)
        self.marcar_menu("inicio")

    def ir_gestion_personal(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        self.paginas.setCurrentWidget(
            self.gestion_admin
        )

        self.marcar_menu("personal")

    def ir_gestion_usuarios(self):
        self.ir_gestion_admin()

    # CREAR PERSONAL

    def crear_personal(self):

        if self.usuario_actual is None:
            return

        if self.usuario_actual["rol"] != "ADMINISTRADOR":
            return

        administrador_id = self.usuario_actual["id"]

        nombre = self.gestion_admin.nombre.text()
        apellidos = self.gestion_admin.apellidos.text()
        dni = self.gestion_admin.dni.text()
        telefono = self.gestion_admin.telefono.text()
        correo = self.gestion_admin.correo.text()
        contrasena = self.gestion_admin.contrasena.text()

        rol = self.gestion_admin.rol.currentData()
        torre = self.gestion_admin.torre.currentText()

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

            self.gestion_admin.limpiar_campos()

            self.volver_dashboard_admin()

            self.mostrar_exito(
                "El nuevo usuario se ha registrado correctamente."
            )

        elif resultado == "SIN_PERMISOS":

            self.mostrar_error(
                "No tienes permisos para crear personal."
            )

        elif resultado == "DNI_INVALIDO":

            self.mostrar_error(
                "El DNI introducido no es válido."
            )

        elif resultado == "TELEFONO_INVALIDO":

            self.mostrar_error(
                "El teléfono debe tener 9 números."
            )

        elif resultado == "CORREO_EXISTENTE":

            self.mostrar_error(
                "Ya existe un usuario con ese correo electrónico."
            )

        elif resultado == "DNI_EXISTENTE":

            self.mostrar_error(
                "Ya existe un usuario con ese DNI."
            )

        elif resultado == "ROL_NO_PERMITIDO":

            self.mostrar_error(
                "El rol seleccionado no está permitido."
            )

        else:

            self.mostrar_error(
                "Comprueba que todos los datos estén completos."
            )
         
    # BLOQUEAR Y DESBLOQUEAR USUARIOS

    def bloquear_usuario(self):

        self.cambiar_estado_usuario("BLOQUEADO")

    def desbloquear_usuario(self):

        self.cambiar_estado_usuario("ACTIVO")

    def cambiar_estado_usuario(self, nuevo_estado):

        if self.usuario_actual is None:
            return

        usuario_id = (
            self.gestion_admin.obtener_usuario_seleccionado()
        )

        if usuario_id is None:

            self.mostrar_advertencia(
                "Selecciona un usuario de la tabla."
            )

            return

        # CONFIRMACION DE LA OPERACION

        respuesta = QMessageBox.question(
            self,
            "Confirmar operación",
            f"¿Quieres cambiar el estado de {usuario_id} a {nuevo_estado}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        # CAMBIAR ESTADO

        resultado = self.usuario_controller.cambiar_estado_usuario(
            self.usuario_actual["id"],
            usuario_id,
            nuevo_estado
        )

        if resultado is True:

            usuarios = self.usuario_controller.obtener_usuarios(
                self.usuario_actual["id"]
            )

            self.gestion_admin.actualizar_usuarios(
                usuarios
            )

            if nuevo_estado == "BLOQUEADO":

                self.mostrar_exito(
                    "El usuario se ha bloqueado correctamente."
                )

            else:

                self.mostrar_exito(
                    "El usuario se ha desbloqueado correctamente."
                )

        elif resultado == "MISMO_USUARIO":

            self.mostrar_error(
                "No puedes modificar el estado de tu propia cuenta."
            )

        elif resultado == "MISMO_ESTADO":

            self.mostrar_advertencia(
                "El usuario ya tiene ese estado."
            )

        elif resultado == "SIN_PERMISOS":

            self.mostrar_error(
                "No tienes permisos para realizar esta operación."
            )

        elif resultado == "USUARIO_NO_EXISTE":

            self.mostrar_error(
                "El usuario seleccionado no existe."
            )

        else:

            self.mostrar_error(
                "No se ha podido modificar el estado del usuario."
            )

    def calcular_aforo_estimado(self):

        from datetime import date

        # Obtener las reservas del JSON
        reservas = self.repo.cargar("reservas") or []

        # Obtener fecha actual
        hoy = date.today().isoformat()

        # Contador de personas
        aforo = 0

        # Recorrer las reservas
        for reserva in reservas:

            # Solo contar reservas de acceso
            if reserva.get("tipo") != "ACCESO":
                continue

            # Solo contar las reservas de hoy
            if reserva.get("dia") != hoy:
                continue

            # Solo contar reservas activas
            if reserva.get("estado") not in (
                "CONFIRMADA",
                "PENDIENTE"
            ):
                continue

            # Obtener número de personas
            try:

                personas = int(
                    reserva.get("personas", 0) or 0
                )

                if personas > 0:
                    aforo += personas

            except (ValueError, TypeError):
                pass

        return aforo