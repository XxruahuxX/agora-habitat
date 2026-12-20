import os
import sys
import hashlib
from unittest.mock import MagicMock
from PyQt6.QtWidgets import QApplication
from app.view.ventana_principal import VentanaPrincipal
from app.controller.historial_controller import HistorialController
from app.controller.reserva_controller import ReservaController
from test._base import BaseTest

# Evita abrir ventanas reales en pantalla durante los tests
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_app = QApplication.instance() or QApplication(sys.argv)


class test_ventana_principal(BaseTest):
    def setUp(self):
        super().setUp()
        # Preparamos datos mínimos que consultan los dashboards
        self.repo.guardar_objeto('playa', {
            'estado': {'bandera': 'VERDE', 'aforo_actual': 2},
            'configuracion': {'modo_sombrillas': 'AUTOMATICO'}
        })
        self.repo.guardar_objeto('configuracion', {'aforo_maximo': 10, 'umbral_viento_kmh': 35})
        self.repo.guardar('medidas', [
            {'sensor_id': 'se01', 'valor': 12},
            {'sensor_id': 'se04', 'valor': 300}
        ])
        self.repo.guardar('plazas', [{'id': 'p01', 'estado': 'LIBRE'}])
        self.repo.guardar('farolas', [{'id': 'f01', 'encendida': True}])
        self.repo.guardar('alertas', [{'id': 'a01', 'descripcion': 'Viento moderado'}])
        self.repo.guardar('notificaciones', [
            {'id': 'n01', 'usuario_id': 'u001', 'mensaje': 'Hola', 'leida': False}
        ])

        # Añadimos un admin y un socorrista para probar los 3 roles
        usuarios = self.repo.cargar('usuarios')
        usuarios.extend([
            {
                'id': 'u010', 'nombre': 'Admin', 'apellidos': 'Uno',
                'dni': '99999999R', 'telefono': '699999999',
                'correo': 'admin@test.com',
                'contrasena_hash': hashlib.sha256(b'1234').hexdigest(),
                'rol': 'ADMINISTRADOR', 'estado': 'ACTIVO'
            },
            {
                'id': 'u020', 'nombre': 'Soco', 'apellidos': 'Uno',
                'dni': '88888888Y', 'telefono': '688888888',
                'correo': 'soco@test.com',
                'contrasena_hash': hashlib.sha256(b'1234').hexdigest(),
                'rol': 'SOCORRISTA', 'estado': 'ACTIVO'
            }
        ])
        self.repo.guardar('usuarios', usuarios)

        self.playa_ctrl = MagicMock()
        self.playa_ctrl.viento_hoy.return_value = [{'valor': 10}, {'valor': 15}]
        self.playa_ctrl.alertas_hoy.return_value = []
        self.sombrilla_ctrl = MagicMock()

        self.win = VentanaPrincipal(self.playa_ctrl, self.sombrilla_ctrl)
        # Redirigimos todo al repositorio temporal de BaseTest
        self.win.repo = self.repo
        self.win.usuario_controller.repositorio = self.repo
        self.win.historial_controller = HistorialController(self.repo)
        self.win.reserva_controller = ReservaController(self.repo)

    def tearDown(self):
        self.win.timer_refresco.stop()
        self.win.timer_admin.stop()
        self.win.close()
        super().tearDown()

    # --- NAVEGACIÓN INICIAL Y NOTIFICACIONES ---
    def test_navegacion_inicial_y_notificaciones(self):
        self.assertEqual(self.win.paginas.currentWidget(), self.win.inicio)
        self.win.ir_login()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.login)
        self.win.ir_registro()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.registro)
        self.win.ir_inicio()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.inicio)

        self.win.mostrar_exito("OK")
        self.win.mostrar_error("Error")
        self.win.mostrar_advertencia("Aviso")
        self.win.resize(1000, 800)

    # --- LOGIN POR ROLES Y CIERRE DE SESIÓN ---
    def test_login_errores_y_roles(self):
        # Errores de login
        self.win.login.usuario.setText('ana@test.com')
        self.win.login.contrasena.setText('incorrecta')
        self.win.validar_login()
        self.assertIsNone(self.win.usuario_actual)

        self.win.login.usuario.setText('luis@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()
        self.assertIsNone(self.win.usuario_actual)

        self.win.login.usuario.setText('no@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()
        self.assertIsNone(self.win.usuario_actual)

        # Login USUARIO_REGISTRADO
        self.win.login.usuario.setText('ana@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.usuario)
        self.assertIsNotNone(self.win.barra_lateral)

        # Cerrar sesión
        self.win.cerrar_sesion()
        self.assertIsNone(self.win.usuario_actual)
        self.assertEqual(self.win.paginas.currentWidget(), self.win.inicio)

        # Login ADMINISTRADOR
        self.win.login.usuario.setText('admin@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.admin)
        self.win.refrescar_admin()

        # Login SOCORRISTA
        self.win.login.usuario.setText('soco@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.socorrista)
        self.win.ir_control_sombrillas()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.control_sombrillas)
        self.win.ir_alertas_socorrista()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.alertas_socorrista)
        self.win.ir_estado_playa_socorrista()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.socorrista)
        self.win.volver_dashboard()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.socorrista)

    # --- REGISTRO DESDE LA VISTA ---
    def test_registrar_usuario_vista(self):
        # Contraseñas distintas
        self.win.registro.contrasena.setText('1234')
        self.win.registro.repetir_contrasena.setText('9999')
        self.win.registrar_usuario()

        # DNI inválido
        self.win.registro.nombre.setText('Carlos')
        self.win.registro.apellidos.setText('Ruiz')
        self.win.registro.dni.setText('123')
        self.win.registro.telefono.setText('611111111')
        self.win.registro.correo.setText('carlos@test.com')
        self.win.registro.contrasena.setText('1234')
        self.win.registro.repetir_contrasena.setText('1234')
        self.win.registrar_usuario()

        # Registro correcto
        self.win.registro.dni.setText('11111111H')
        self.win.registrar_usuario()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.inicio)

    # --- PERFIL, CONTRASEÑA, RESERVAS Y NOTIFICACIONES DE USUARIO ---
    def test_flujo_usuario_perfil_reservas_notificaciones(self):
        self.win.login.usuario.setText('ana@test.com')
        self.win.login.contrasena.setText('1234')
        self.win.validar_login()

        # Navegación y lectura de notificaciones
        self.win.ir_notificaciones()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.notificaciones)
        self.assertTrue(self.repo.cargar('notificaciones')[0]['leida'])

        # Navegación a reservas
        self.win.ir_reservas()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.reservas)
        self.win.refrescar_dashboard()

        # Perfil y edición
        self.win.ir_perfil()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.perfil)
        self.win.perfil.nombre.setText('Ana Editada')
        self.win.perfil.apellidos.setText('Gomez')
        self.win.perfil.correo.setText('ana@test.com')
        self.win.perfil.telefono.setText('612345678')
        self.win.perfil.matricula.setText('1234ABC')
        self.win.guardar_cambios_perfil()
        self.assertEqual(self.win.usuario_actual['nombre'], 'Ana Editada')

        # Cambio de contraseña (error y éxito)
        self.win.perfil.contrasena_actual.setText('mal')
        self.win.perfil.nueva_contrasena.setText('nueva1234')
        self.win.perfil.repetir_contrasena.setText('nueva1234')
        self.win.guardar_nueva_contrasena()

        self.win.perfil.contrasena_actual.setText('1234')
        self.win.guardar_nueva_contrasena()

        self.win.volver_dashboard()
        self.assertEqual(self.win.paginas.currentWidget(), self.win.usuario)