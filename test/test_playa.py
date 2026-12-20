from unittest.mock import patch
from app.controller.playa_controller import PlayaController
from app.controller.sombrilla_controller import SombrillaController
from app.controller.farola_controller import FarolaController
from test._base import BaseTest

class test_playa(BaseTest):
    def setUp(self):
        super().setUp()
        self.sombrillas = SombrillaController(self.repo)
        self.farolas = FarolaController(self.repo)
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
    def test_viento_hoy_filtra_por_fecha(self):
        from datetime import date
        self.repo.guardar('medidas', [
            {'id':'m001','sensor_id':'se01','valor':10,'fecha':date.today().isoformat()+'T10:00:00'},
            {'id':'m002','sensor_id':'se01','valor':20,'fecha':'2020-01-01T10:00:00'},
            {'id':'m003','sensor_id':'se04','valor':30,'fecha':date.today().isoformat()+'T10:00:00'}
        ])
        self.assertEqual(len(self.ctrl.viento_hoy()), 1)
        self.assertEqual(self.ctrl.viento_hoy()[0]['valor'], 10)
    def test_obtener_estado_playa(self):
        self.assertEqual(self.ctrl.obtener_estado_playa()['bandera'], 'VERDE')
