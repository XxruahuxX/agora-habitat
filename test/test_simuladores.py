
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

    