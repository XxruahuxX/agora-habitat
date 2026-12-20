import hashlib
from app.controller.usuario_controller import UsuarioController
from tests._base import BaseTest

class TestUsuarios(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = UsuarioController()
        self.ctrl.repositorio = self.repo
    def test_validar_dni_correcto(self):
        self.assertTrue(self.ctrl.validar_dni('12345678Z'))
    def test_rechazar_dni_incorrecto(self):
        self.assertFalse(self.ctrl.validar_dni('1234ABCDZ'))
        self.assertFalse(self.ctrl.validar_dni('1234567'))
    def test_validar_telefono_correcto(self):
        self.assertTrue(self.ctrl.validar_telefono('612345678'))
    def test_rechazar_telefono_incorrecto(self):
        self.assertFalse(self.ctrl.validar_telefono('61234'))
        self.assertFalse(self.ctrl.validar_telefono('61234567A'))
    def test_login_con_correo(self):
        self.assertEqual(self.ctrl.login('ana@test.com', '1234')['id'], 'u001')
    def test_login_con_dni(self):
        self.assertEqual(self.ctrl.login('12345678Z', '1234')['id'], 'u001')
    def test_login_con_contrasena_incorrecta(self):
        self.assertEqual(self.ctrl.login('ana@test.com', 'mal'), 'CONTRASENA_INCORRECTA')
    def test_login_usuario_bloqueado(self):
        self.assertEqual(self.ctrl.login('luis@test.com', '1234'), 'BLOQUEADO')
    def test_login_usuario_inexistente(self):
        self.assertEqual(self.ctrl.login('no@test.com', '1234'), 'USUARIO_NO_ENCONTRADO')
    def test_registrar_usuario(self):
        resultado = self.ctrl.registrar_usuario('Mario','Prueba','11111111H','611111111','mario@test.com','abc','USUARIO_REGISTRADO')
        self.assertTrue(resultado)
        usuario = self.repo.cargar('usuarios')[-1]
        self.assertEqual(usuario['id'], 'u003')
        self.assertEqual(usuario['contrasena_hash'], hashlib.sha256(b'abc').hexdigest())
    def test_registro_rechaza_dni_invalido(self):
        self.assertEqual(self.ctrl.registrar_usuario('A','B','123','611111111','a@b.com','x','USUARIO_REGISTRADO'), 'DNI_INVALIDO')
    def test_registro_rechaza_telefono_invalido(self):
        self.assertEqual(self.ctrl.registrar_usuario('A','B','11111111H','123','a@b.com','x','USUARIO_REGISTRADO'), 'TELEFONO_INVALIDO')
    def test_registro_rechaza_correo_duplicado(self):
        self.assertFalse(self.ctrl.registrar_usuario('A','B','11111111H','611111111','ana@test.com','x','USUARIO_REGISTRADO'))
