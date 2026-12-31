
import math
import unittest
from unittest.mock import patch

from app.simulacion.simulador_luz import SimuladorLuz
from app.simulacion.simulador_viento import SimuladorViento

class TestSimuladorLuz(unittest.TestCase):

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=10)
    def test_aumenta_luz(self, aleatorio):
        self.assertEqual(SimuladorLuz(20).leer(), 30)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=-10)
    def test_disminuye_luz(self, aleatorio):
        self.assertEqual(SimuladorLuz(20).leer(), 10)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=-50)
    def test_luz_no_baja_de_cero(self, aleatorio):
        self.assertEqual(SimuladorLuz(10).leer(), 0)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=30)
    def test_aplica_variacion_maxima_positiva(self, aleatorio):
        self.assertEqual(SimuladorLuz(20).leer(), 50)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=-30)
    def test_aplica_variacion_maxima_negativa(self, aleatorio):
        self.assertEqual(SimuladorLuz(50).leer(), 20)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=0)
    def test_variacion_cero_mantiene_valor(self, aleatorio):
        self.assertEqual(SimuladorLuz(40).leer(), 40)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=5)
    def test_valor_se_actualiza(self, aleatorio):
        simulador = SimuladorLuz(40)
        self.assertEqual(simulador.leer(), 45)
        self.assertEqual(simulador.ultimo_valor, 45)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=5.56)
    def test_redondea_a_un_decimal(self, aleatorio):
        self.assertEqual(SimuladorLuz(10).leer(), 15.6)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=-30)
    def test_actualiza_ultimo_valor_al_llegar_a_cero(self, aleatorio):
        simulador = SimuladorLuz(10)
        simulador.leer()
        self.assertEqual(simulador.ultimo_valor, 0)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=30)
    def test_varias_lecturas_acumulan_variaciones(self, aleatorio):
        simulador = SimuladorLuz(10)
        self.assertEqual(simulador.leer(), 40)
        self.assertEqual(simulador.leer(), 70)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=0)
    def test_lectura_sin_variacion_repite_el_ultimo_valor(self, aleatorio):
        simulador = SimuladorLuz(73.5)
        self.assertEqual(simulador.leer(), 73.5)

    @patch('app.simulacion.simulador_luz.random.uniform', return_value=1)
    def test_variacion_aleatoria_recibe_los_limites_configurados(self, aleatorio):
        SimuladorLuz(10).leer()
        aleatorio.assert_called_once_with(-30, 30)

    def test_constantes_de_variacion_de_luz(self):
        self.assertEqual(SimuladorLuz.VARIACION_MIN, -30)
        self.assertEqual(SimuladorLuz.VARIACION_MAX, 30)

class TestSimuladorViento(unittest.TestCase):

    def test_valor_inicial_se_limita_al_maximo(self):
        self.assertEqual(SimuladorViento(20).ultimo_valor, 10.0)

    def test_valor_inicial_se_limita_al_minimo(self):
        self.assertEqual(SimuladorViento(0).ultimo_valor, 1.0)

    def test_valor_inicial_dentro_del_rango_se_conserva(self):
        self.assertEqual(SimuladorViento(5.5).ultimo_valor, 5.5)

    def test_valor_inicial_se_convierte_a_float(self):
        self.assertEqual(SimuladorViento(5).ultimo_valor, 5.0)

    def test_paso_comienza_en_cero(self):
        self.assertEqual(SimuladorViento().paso, 0)

    @patch('app.simulacion.simulador_viento.random.uniform', return_value=0)
    def test_primera_lectura_calcula_el_inicio_del_ciclo(self, aleatorio):
        simulador = SimuladorViento()
        esperado = round(5.5 - 4.5 * math.cos(2 * math.pi / 24), 1)
        self.assertEqual(simulador.leer(), esperado)

    @patch('app.simulacion.simulador_viento.random.uniform', return_value=0)
    def test_avanza_el_paso_en_cada_lectura(self, aleatorio):
        simulador = SimuladorViento()
        simulador.leer()
        simulador.leer()
        self.assertEqual(simulador.paso, 2)

    @patch('app.simulacion.simulador_viento.random.uniform', return_value=0)
    def test_maximo_del_ciclo_se_alcanza_en_el_paso_doce(self, aleatorio):
        simulador = SimuladorViento()
        for _ in range(12):
            valor = simulador.leer()
        self.assertEqual(valor, 10.0)

    @patch('app.simulacion.simulador_viento.random.uniform', return_value=0)
    def test_ciclo_completo_vuelve_al_minimo(self, aleatorio):
        simulador = SimuladorViento()
        for _ in range(24):
            valor = simulador.leer()
        self.assertEqual(valor, 1.0)

    @patch('app.simulacion.simulador_viento.random.uniform', return_value=0.2)
    def test_variacion_positiva_se_suma_al_viento(self, aleatorio):
        simulador = SimuladorViento()
        valor = simulador.leer()
        esperado = round(5.5 - 4.5 * math.cos(2 * math.pi / 24) + 0.2, 1)
        self.assertEqual(valor, esperado)

    def test_cambiar_contrasena_usuario_inexistente(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('u999', '1234', 'nueva1234', 'nueva1234'), 'USUARIO_NO_EXISTE')

    def test_cambiar_contrasena_usuario_bloqueado(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('u002', '1234', 'nueva1234', 'nueva1234'), 'USUARIO_BLOQUEADO')

    def test_cambiar_contrasena_actual_incorrecta(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', 'mal', 'nueva1234', 'nueva1234'), 'CONTRASENA_INCORRECTA')

    def test_cambiar_contrasena_nueva_demasiado_corta(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', '1234', 'corta', 'corta'), 'CONTRASENA_CORTA')

    def test_cambiar_contrasena_repeticion_no_coincide(self):
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', '1234', 'nueva1234', 'otra1234'), 'CONTRASENAS_NO_COINCIDEN')

    def test_obtener_usuarios_como_admin(self):
        self.assertEqual(len(self.ctrl.obtener_usuarios('u003')), 3)

    def test_obtener_usuarios_sin_permisos(self):
        self.assertEqual(self.ctrl.obtener_usuarios('u001'), 'SIN_PERMISOS')

    def test_obtener_usuarios_admin_inexistente(self):
        self.assertEqual(self.ctrl.obtener_usuarios('u999'), 'SIN_PERMISOS')

    def test_cambiar_estado_bloquea_usuario(self):
        self.assertTrue(self.ctrl.cambiar_estado_usuario('u003', 'u001', 'BLOQUEADO'))
        usuario = next(u for u in self.repo.cargar('usuarios') if u['id'] == 'u001')
        self.assertEqual(usuario['estado'], 'BLOQUEADO')

    def test_cambiar_estado_activa_usuario(self):
        self.assertTrue(self.ctrl.cambiar_estado_usuario('u003', 'u002', 'ACTIVO'))
        usuario = next(u for u in self.repo.cargar('usuarios') if u['id'] == 'u002')
        self.assertEqual(usuario['estado'], 'ACTIVO')

    def test_cambiar_estado_rechaza_estado_invalido(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u003', 'u001', 'OTRO'), 'ESTADO_INVALIDO')

    def test_cambiar_estado_no_permite_autobloqueo(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u003', 'u003', 'BLOQUEADO'), 'MISMO_USUARIO')

    def test_cambiar_estado_rechaza_mismo_estado(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u003', 'u001', 'ACTIVO'), 'MISMO_ESTADO')

    def test_cambiar_estado_usuario_inexistente(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u003', 'u999', 'BLOQUEADO'), 'USUARIO_NO_EXISTE')

    def test_cambiar_estado_sin_permisos(self):
        self.assertEqual(self.ctrl.cambiar_estado_usuario('u001', 'u002', 'ACTIVO'), 'SIN_PERMISOS')

    # ACTUALIZACIÓN DE PERFIL

    def test_actualizar_perfil_correctamente(self):
        resultado = self.ctrl.actualizar_perfil(
            'u001', ' Ana María ', ' Test ', 'NUEVO@TEST.COM',
            '611111111', '1234abc'
        )
        self.assertEqual(resultado['nombre'], 'Ana María')
        self.assertEqual(resultado['correo'], 'nuevo@test.com')
        self.assertEqual(resultado['matricula'], '1234ABC')

    def test_actualizar_perfil_usuario_inexistente(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u999', 'Ana', 'Test', 'a@test.com', '611111111', ''
        ), 'USUARIO_NO_EXISTE')

    def test_actualizar_perfil_usuario_bloqueado(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u002', 'Luis', 'Test', 'luis2@test.com', '611111111', ''
        ), 'USUARIO_BLOQUEADO')

    def test_actualizar_perfil_rechaza_datos_incompletos(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u001', ' ', 'Test', 'a@test.com', '611111111', ''
        ), 'DATOS_INCOMPLETOS')

    def test_actualizar_perfil_rechaza_telefono_invalido(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u001', 'Ana', 'Test', 'a@test.com', '123', ''
        ), 'TELEFONO_INVALIDO')

    def test_actualizar_perfil_rechaza_correo_invalido(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u001', 'Ana', 'Test', 'correo-mal', '611111111', ''
        ), 'CORREO_INVALIDO')

    def test_actualizar_perfil_rechaza_correo_duplicado(self):
        self.assertEqual(self.ctrl.actualizar_perfil(
            'u001', 'Ana', 'Test', 'luis@test.com', '611111111', ''
        ), 'CORREO_EXISTENTE')

    def test_actualizar_perfil_permite_conservar_su_correo(self):
        resultado = self.ctrl.actualizar_perfil(
            'u001', 'Ana', 'Test', 'ANA@TEST.COM', '611111111', ''
        )
        self.assertEqual(resultado['correo'], 'ana@test.com')

    # CAMBIO DE CONTRASEÑA

    def test_cambiar_contrasena_correctamente(self):
        self.assertTrue(self.ctrl.cambiar_contrasena('u001', '1234', 'nueva1234', 'nueva1234'))
        usuario = next(u for u in self.repo.cargar('usuarios') if u['id'] == 'u001')
        self.assertEqual(usuario['contrasena_hash'], hashlib.sha256(b'nueva1234').hexdigest())
    def test_cambiar_contrasena_no_permite_reutilizar_la_actual(self):
        usuarios = self.repo.cargar('usuarios')
        usuarios[0]['contrasena_hash'] = hashlib.sha256(b'password8').hexdigest()
        self.repo.guardar('usuarios', usuarios)
        self.assertEqual(self.ctrl.cambiar_contrasena('u001', 'password8', 'password8', 'password8'), 'MISMA_CONTRASENA')


if __name__ == '__main__':
    unittest.main()