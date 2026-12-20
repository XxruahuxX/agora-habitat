import hashlib
from app.controller.usuario_controller import UsuarioController
from test._base import BaseTest

class test_usuarios(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = UsuarioController()
        self.ctrl.repositorio = self.repo
        # Añadimos un administrador activo (u099) para las pruebas de gestión
        usuarios = self.repo.cargar('usuarios')
        usuarios.append({
            'id': 'u099',
            'nombre': 'Admin',
            'apellidos': 'Sistema',
            'dni': '99999999R',
            'telefono': '699999999',
            'correo': 'admin@test.com',
            'contrasena_hash': hashlib.sha256(b'admin1234').hexdigest(),
            'rol': 'ADMINISTRADOR',
            'estado': 'ACTIVO'
        })
        self.repo.guardar('usuarios', usuarios)

    # --- VALIDACIONES BÁSICAS ---
    def test_validar_dni(self):
        self.assertTrue(self.ctrl.validar_dni('12345678Z'))
        self.assertFalse(self.ctrl.validar_dni('1234567'))
        self.assertFalse(self.ctrl.validar_dni('1234ABCDZ'))
        self.assertFalse(self.ctrl.validar_dni('123456789'))

    def test_validar_telefono(self):
        self.assertTrue(self.ctrl.validar_telefono('612345678'))
        self.assertFalse(self.ctrl.validar_telefono('61234'))
        self.assertFalse(self.ctrl.validar_telefono('61234567A'))

    # --- LOGIN ---
    def test_login(self):
        self.assertEqual(self.ctrl.login('ana@test.com', '1234')['id'], 'u001')
        self.assertEqual(self.ctrl.login('12345678Z', '1234')['id'], 'u001')
        self.assertEqual(self.ctrl.login('ana@test.com', 'mal'), 'CONTRASENA_INCORRECTA')
        self.assertEqual(self.ctrl.login('luis@test.com', '1234'), 'BLOQUEADO')
        self.assertEqual(self.ctrl.login('no@test.com', '1234'), 'USUARIO_NO_ENCONTRADO')

    # --- REGISTRO DE USUARIO ---
    def test_registrar_usuario_exito_y_errores(self):
        res = self.ctrl.registrar_usuario('Mario', 'Prueba', '11111111H', '611111111', 'mario@test.com', 'abc')
        self.assertTrue(res)
        self.assertEqual(self.ctrl.registrar_usuario('A', 'B', '11111111H', '611111111', 'x@y.com', 'abc', 'SOCORRISTA'), 'ROL_NO_PERMITIDO')
        self.assertEqual(self.ctrl.registrar_usuario('A', 'B', '123', '611111111', 'x@y.com', 'abc'), 'DNI_INVALIDO')
        self.assertEqual(self.ctrl.registrar_usuario('A', 'B', '22222222J', '123', 'x@y.com', 'abc'), 'TELEFONO_INVALIDO')
        self.assertEqual(self.ctrl.registrar_usuario('A', 'B', '22222222J', '611111111', 'ana@test.com', 'abc'), 'CORREO_EXISTENTE')
        self.assertEqual(self.ctrl.registrar_usuario('A', 'B', '12345678Z', '611111111', 'otro@test.com', 'abc'), 'DNI_EXISTENTE')

    # --- CREAR PERSONAL (ADMIN) ---
    def test_crear_personal(self):
        # Éxito creando socorrista con torre y otro admin
        self.assertTrue(self.ctrl.crear_personal('u099', 'Soco', 'Uno', '22222222J', '622222222', 'soco@test.com', 'pass1234', 'SOCORRISTA', 'T1'))
        self.assertTrue(self.ctrl.crear_personal('u099', 'Admin', 'Dos', '33333333P', '633333333', 'admin2@test.com', 'pass1234', 'ADMINISTRADOR'))

        # Errores de permisos
        self.assertEqual(self.ctrl.crear_personal('no_existe', 'A', 'B', '44444444A', '644444444', 'a@a.com', '123', 'SOCORRISTA'), 'SIN_PERMISOS')
        self.assertEqual(self.ctrl.crear_personal('u001', 'A', 'B', '44444444A', '644444444', 'a@a.com', '123', 'SOCORRISTA'), 'SIN_PERMISOS')

        # Errores de validación
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '44444444A', '644444444', 'a@a.com', '123', 'INVITADO'), 'ROL_NO_PERMITIDO')
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '123', '644444444', 'a@a.com', '123', 'SOCORRISTA'), 'DNI_INVALIDO')
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '44444444A', '123', 'a@a.com', '123', 'SOCORRISTA'), 'TELEFONO_INVALIDO')
        self.assertEqual(self.ctrl.crear_personal('u099', '', 'B', '44444444A', '644444444', 'a@a.com', '123', 'SOCORRISTA'), 'DATOS_INCOMPLETOS')
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '44444444A', '644444444', '', '123', 'SOCORRISTA'), 'DATOS_INCOMPLETOS')
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '44444444A', '644444444', 'ana@test.com', '123', 'SOCORRISTA'), 'CORREO_EXISTENTE')
        self.assertEqual(self.ctrl.crear_personal('u099', 'A', 'B', '12345678Z', '644444444', 'nuevo@test.com', '123', 'SOCORRISTA'), 'DNI_EXISTENTE')

    # --- OBTENER USUARIOS (ADMIN) ---
    def test_obtener_usuarios(self):
        self.assertEqual(self.ctrl.obtener_usuarios('no_existe'), 'SIN_PERMISOS')
        self.assertEqual(self.ctrl.obtener_usuarios('u001'), 'SIN_PERMISOS')
        lista = self.ctrl.obtener_usuarios('u099')
        self.assertIsInstance(lista, list)
        self.assertGreaterEqual(len(lista), 3)

    # --- CAMBIAR ESTADO USUARIO (ADMIN) ---
    def test_cambiar_estado_usuario(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('no_existe', 'u001', 'BLOQUEADO'), 'SIN_PERMISOS')
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u001', 'u002', 'BLOQUEADO'), 'SIN_PERMISOS')
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u099', 'u001', 'OTRO'), 'ESTADO_INVALIDO')
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u099', 'u099', 'BLOQUEADO'), 'MISMO_USUARIO')
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u099', 'u001', 'ACTIVO'), 'MISMO_ESTADO')
        self.assertTrue(self.ctrl.cambiar_estado_usuario('u099', 'u001', 'BLOQUEADO'))
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u099', 'no_existe', 'ACTIVO'), 'USUARIO_NO_EXISTE')

    # --- ACTUALIZAR PERFIL ---
    def test_actualizar_perfil(self):
        self.assertEqual(self.ctrl.actualizar_perfil('no_existe', 'Ana', 'G', 'ana@test.com', '611111111', ''), 'USUARIO_NO_EXISTE')
        self.assertEqual(self.ctrl.actualizar_perfil('u002', 'Luis', 'P', 'luis@test.com', '611111111', ''), 'USUARIO_BLOQUEADO')
        self.assertEqual(self.ctrl.actualizar_perfil('u001', '', 'G', 'ana@test.com', '611111111', ''), 'DATOS_INCOMPLETOS')
        self.assertEqual(self.ctrl.actualizar_perfil('u001', 'Ana', 'G', 'ana@test.com', '123', ''), 'TELEFONO_INVALIDO')
        self.assertEqual(self.ctrl.actualizar_perfil('u001', 'Ana', 'G', 'correo_mal', '611111111', ''), 'CORREO_INVALIDO')
        self.assertEqual(self.ctrl.actualizar_perfil('u001', 'Ana', 'G', 'luis@test.com', '611111111', ''), 'CORREO_EXISTENTE')

        actualizado = self.ctrl.actualizar_perfil('u001', 'Ana Nueva', 'García', 'ana.nueva@test.com', '655555555', '1234abc')
        self.assertEqual(actualizado['nombre'], 'Ana Nueva')
        self.assertEqual(actualizado['matricula'], '1234ABC')

    # --- CAMBIAR CONTRASEÑA ---
    def test_cambiar_contrasena(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('no_existe', '1234', 'nueva1234', 'nueva1234'), 'USUARIO_NO_EXISTE')
        self.assertEqual(self.ctrl.cambiar_contrasena('u002', '1234', 'nueva1234', 'nueva1234'), 'USUARIO_BLOQUEADO')
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', 'mal', 'nueva1234', 'nueva1234'), 'CONTRASENA_INCORRECTA')
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', '1234', 'corta', 'corta'), 'CONTRASENA_CORTA')
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', '1234', 'nueva1234', 'distinta12'), 'CONTRASENAS_NO_COINCIDEN')
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', '1234', '1234', '1234'), 'MISMA_CONTRASENA')
        self.assertTrue(self.ctrl.cambiar_contrasena('u001', '1234', 'nueva1234', 'nueva1234'))
