from unittest.mock import patch
from app.simulacion.simulador_luz import SimuladorLuz
from app.simulacion.simulador_viento import SimuladorViento
import unittest

class test_simuladores(unittest.TestCase):
    @patch('app.simulacion.simulador_luz.random.uniform', return_value=10)
    def test_aumenta_luz(self, aleatorio):
        s = SimuladorLuz(20)
        self.assertEqual(s.leer(), 30)
    @patch('app.simulacion.simulador_luz.random.uniform', return_value=-50)
    def test_luz_no_baja_de_cero(self, aleatorio):
        self.assertEqual(SimuladorLuz(10).leer(), 0)
    @patch('app.simulacion.simulador_luz.random.uniform', return_value=5)
    def test_valor_se_actualiza(self, aleatorio):
        s = SimuladorLuz(40)
        self.assertEqual(s.leer(), 45)
        self.assertEqual(s.ultimo_valor, 45)

class TestSimuladorViento(unittest.TestCase):
    @patch('app.simulacion.simulador_viento.random.uniform', return_value=3)
    def test_aumenta_viento(self, aleatorio):
        self.assertEqual(SimuladorViento(20).leer(), 23)
    @patch('app.simulacion.simulador_viento.random.uniform', return_value=-10)
    def test_viento_no_baja_de_cero(self, aleatorio):
        self.assertEqual(SimuladorViento(2).leer(), 0)
    @patch('app.simulacion.simulador_viento.random.uniform', return_value=10)
    def test_viento_no_supera_maximo(self, aleatorio):
        self.assertEqual(SimuladorViento(89).leer(), 90)
