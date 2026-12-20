from datetime import date
from unittest.mock import patch

from app.controller.playa_controller import PlayaController
from app.controller.sombrilla_controller import SombrillaController
from app.controller.farola_controller import FarolaController
from tests._base import BaseTest

class TestPlaya(BaseTest):
    def setUp(self):
        super().setUp()
        self.sombrillas = SombrillaController(self.repo)
        self.farolas = FarolaController(self.repo)
        self.repo.guardar('configuracion', {
            'umbral_luz_lux': 50,
            'umbral_viento_kmh': 50,
            'aforo_maximo': 300,
            'pct_amarilla': 50,
            'pct_roja': 80
        })
        self.ctrl = PlayaController(self.repo, self.sombrillas, self.farolas)

    @patch('app.simulacion.simulador_viento.SimuladorViento.leer', return_value=55.0)

    def test_evaluar_viento_guarda_medida(self, lectura):
        valor = self.ctrl.evaluar_viento()
        self.assertEqual(valor, 55.0)
        medidas = self.repo.cargar('medidas')
        self.assertEqual(len(medidas), 1)
        self.assertEqual(medidas[0]['sensor_id'], 'se01')
        self.assertEqual(medidas[0]['valor'], 55.0)
        self.assertTrue(all(s.estado.value == 'CERRADA' for s in self.sombrillas.listar()))

    @patch('app.simulacion.simulador_luz.SimuladorLuz.leer', return_value=20.0)
    def test_evaluar_luz_guarda_medida_y_enciende_farolas(self, lectura):
        valor = self.ctrl.evaluar_luz()
        self.assertEqual(valor, 20.0)
        self.assertEqual(self.repo.cargar('medidas')[0]['sensor_id'], 'se04')
        self.assertTrue(all(f.encendida for f in self.farolas.listar()))

    def test_viento_hoy_filtra_por_fecha_y_sensor(self):
        self.repo.guardar('medidas', [
            {'id': 'm001', 'sensor_id': 'se01', 'valor': 10, 'fecha': date.today().isoformat() + 'T10:00:00'},
            {'id': 'm002', 'sensor_id': 'se01', 'valor': 20, 'fecha': '2020-01-01T10:00:00'},
            {'id': 'm003', 'sensor_id': 'se04', 'valor': 30, 'fecha': date.today().isoformat() + 'T10:00:00'}
        ])
        medidas = self.ctrl.viento_hoy()
        self.assertEqual(len(medidas), 1)
        self.assertEqual(medidas[0]['valor'], 10)

    def test_viento_hoy_sin_medidas_devuelve_lista_vacia(self):
        self.assertEqual(self.ctrl.viento_hoy(), [])

    def test_medidas_viento_no_incluye_luz(self):
        self.repo.guardar('medidas', [
            {'sensor_id': 'se01', 'valor': 12, 'fecha': '2026-01-01'},
            {'sensor_id': 'se04', 'valor': 90, 'fecha': '2026-01-01'}
        ])
        self.assertEqual([m['valor'] for m in self.ctrl._medidas_viento()], [12])

    def test_evaluar_viento_actualiza_ultima_lectura_del_sensor(self):
        with patch.object(self.ctrl.simulador_viento, 'leer', return_value=12.5):
            self.ctrl.evaluar_viento()
        sensor = next(s for s in self.repo.cargar('sensores') if s['id'] == 'se01')
        self.assertIsNotNone(sensor['ultima_lectura'])

    def test_evaluar_luz_actualiza_ultima_lectura_del_sensor(self):
        with patch.object(self.ctrl.simulador_luz, 'leer', return_value=12.5):
            self.ctrl.evaluar_luz()
        sensor = next(s for s in self.repo.cargar('sensores') if s['id'] == 'se04')
        self.assertIsNotNone(sensor['ultima_lectura'])

    def test_evaluar_viento_no_modifica_medidas_de_luz(self):
        original = [{'id': 'm1', 'sensor_id': 'se04', 'valor': 80, 'fecha': '2026-01-01'}]
        self.repo.guardar('medidas', original)
        with patch.object(self.ctrl.simulador_viento, 'leer', return_value=10):
            self.ctrl.evaluar_viento()
        medidas_luz = [m for m in self.repo.cargar('medidas') if m['sensor_id'] == 'se04']
        self.assertEqual(medidas_luz, original)

    def test_evaluar_luz_no_modifica_medidas_de_viento(self):
        original = [{'id': 'm1', 'sensor_id': 'se01', 'valor': 8, 'fecha': '2026-01-01'}]
        self.repo.guardar('medidas', original)
        with patch.object(self.ctrl.simulador_luz, 'leer', return_value=80):
            self.ctrl.evaluar_luz()
        medidas_viento = [m for m in self.repo.cargar('medidas') if m['sensor_id'] == 'se01']
        self.assertEqual(medidas_viento, original)

    def test_obtener_estado_playa(self):
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'VERDE')

    def test_obtener_control_bandera_por_defecto_es_automatico(self):
        self.assertEqual(self.ctrl.obtener_control_bandera(), {
            'modo_bandera': 'AUTOMATICO', 'bandera_manual': None
        })

    def test_cambiar_bandera_manual_guarda_modo_y_bandera(self):
        self.ctrl.cambiar_bandera('amarilla')
        control = self.ctrl.obtener_control_bandera()
        self.assertEqual(control['modo_bandera'], 'MANUAL')
        self.assertEqual(control['bandera_manual'], 'AMARILLA')

    def test_cambiar_bandera_invalida_lanza_error(self):
        with self.assertRaises(ValueError):
            self.ctrl.cambiar_bandera('AZUL')

    def test_cambiar_bandera_acepta_minusculas(self):
        self.ctrl.cambiar_bandera('roja')
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'ROJA')

    def test_cambiar_bandera_manual_no_rebaja_restriccion_por_viento(self):
        self.repo.guardar('medidas', [
            {'id': 'm1', 'sensor_id': 'se01', 'valor': 45, 'fecha': '2026-01-01'}
        ])
        self.ctrl.cambiar_bandera('VERDE')
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'ROJA')

    def test_bandera_por_viento_devuelve_porcentaje(self):
        porcentaje = self.ctrl.bandera_por_viento(25)
        self.assertEqual(porcentaje, 50)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'AMARILLA')

    def test_bandera_por_viento_activa_roja_al_superar_umbral(self):
        self.ctrl.bandera_por_viento(40)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'ROJA')

    def test_bandera_por_viento_activa_verde_con_viento_bajo(self):
        self.ctrl.bandera_por_viento(10)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'VERDE')

    def test_bandera_por_viento_respeta_modo_manual(self):
        self.ctrl.cambiar_bandera('VERDE')
        self.ctrl.bandera_por_viento(10)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'VERDE')
        self.assertEqual(self.ctrl.obtener_control_bandera()['modo_bandera'], 'MANUAL')

    def test_bandera_por_viento_no_rebaja_manual_si_hay_riesgo(self):
        self.ctrl.cambiar_bandera('VERDE')
        self.ctrl.bandera_por_viento(45)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'ROJA')

    def test_umbral_viento_cero_lanza_error(self):
        self.repo.guardar('configuracion', {
            'umbral_viento_kmh': 0,
            'pct_amarilla': 50,
            'pct_roja': 80
        })
        with self.assertRaises(ValueError):
            self.ctrl.bandera_por_viento(10)

    def test_activar_control_automatico_limpia_configuracion_manual(self):
        self.ctrl.cambiar_bandera('AMARILLA')
        resultado = self.ctrl.activar_control_automatico()
        control = self.ctrl.obtener_control_bandera()
        self.assertEqual(control['modo_bandera'], 'AUTOMATICO')
        self.assertIsNone(control['bandera_manual'])
        self.assertEqual(resultado, 'AMARILLA')

    def test_activar_control_automatico_sin_medidas_no_falla(self):
        self.assertEqual(self.ctrl.activar_control_automatico(), 'VERDE')

    def test_generar_alerta_guarda_datos(self):
        self.ctrl.generar_alerta('Aviso de prueba', 'ROJA', 'TEST', 'u001')
        alerta = self.repo.cargar('alertas')[0]
        self.assertEqual(alerta['descripcion'], 'Aviso de prueba')
        self.assertEqual(alerta['nivel'], 'ROJA')
        self.assertEqual(alerta['origen'], 'TEST')
        self.assertEqual(alerta['autor_id'], 'u001')
        self.assertTrue(alerta['hora'])

    def test_alertas_hoy_filtra_por_fecha(self):
        hoy = date.today().isoformat()
        self.repo.guardar('alertas', [
            {'id': 'a1', 'hora': hoy + 'T10:00:00'},
            {'id': 'a2', 'hora': '2020-01-01T10:00:00'}
        ])
        self.assertEqual([a['id'] for a in self.ctrl.alertas_hoy()], ['a1'])

    def test_guardar_bandera_efectiva_no_guarda_si_no_cambia(self):
        playa = self.repo.cargar_objeto('playa')
        resultado = self.ctrl._guardar_bandera_efectiva(playa, 'VERDE')
        self.assertFalse(resultado)
        self.assertEqual(self.repo.cargar_objeto('playa')['estado']['bandera'], 'VERDE')

    def test_guardar_bandera_efectiva_guarda_cambio(self):
        playa = self.repo.cargar_objeto('playa')
        resultado = self.ctrl._guardar_bandera_efectiva(playa, 'AMARILLA')
        self.assertTrue(resultado)
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'AMARILLA')


if __name__ == '__main__':
    import unittest
    unittest.main()
