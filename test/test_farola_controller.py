import unittest

from app.controller.farola_controller import FarolaController
from app.model.farola import Farola
from tests._base import BaseTest

class TestModeloFarola(unittest.TestCase):

    def test_crear_farola_apagada(self):
        farola = Farola('f01', False)

        self.assertEqual(farola.id, 'f01')
        self.assertFalse(farola.encendida)

    def test_encender_farola_apagada(self):
        farola = Farola('f01', False)

        resultado = farola.encender()

        self.assertTrue(resultado)
        self.assertTrue(farola.encendida)

    def test_no_encender_farola_ya_encendida(self):
        farola = Farola('f01', True)

        resultado = farola.encender()

        self.assertFalse(resultado)
        self.assertTrue(farola.encendida)

    def test_apagar_farola_encendida(self):
        farola = Farola('f01', True)

        resultado = farola.apagar()

        self.assertTrue(resultado)
        self.assertFalse(farola.encendida)

    def test_no_apagar_farola_ya_apagada(self):
        farola = Farola('f01', False)

        resultado = farola.apagar()

        self.assertFalse(resultado)
        self.assertFalse(farola.encendida)

    def test_convertir_a_diccionario(self):
        farola = Farola('f01', True)

        datos = farola.to_dict()

        self.assertEqual(datos, {'id': 'f01', 'encendida': True})

    def test_recuperar_farola_desde_diccionario(self):
        farola = Farola.from_dict({'id': 'f02', 'encendida': False})

        self.assertEqual(farola.id, 'f02')
        self.assertFalse(farola.encendida)

    def test_serializacion_y_recuperacion(self):
        original = Farola('f03', True)

        recuperada = Farola.from_dict(original.to_dict())

        self.assertEqual(recuperada.to_dict(), original.to_dict())

class TestFarolas(BaseTest):

    def setUp(self):
        super().setUp()
        self.ctrl = FarolaController(self.repo)

    def test_listar_devuelve_farolas(self):
        farolas = self.ctrl.listar()

        self.assertEqual(len(farolas), 2)
        self.assertTrue(all(isinstance(f, Farola) for f in farolas))

    def test_listar_devuelve_los_ids_correctos(self):
        ids = [f.id for f in self.ctrl.listar()]

        self.assertEqual(ids, ['f01', 'f02'])

    def test_listar_devuelve_farolas_apagadas_inicialmente(self):
        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))

    def test_luz_por_debajo_del_umbral_enciende(self):
        self.ctrl.encendido_automatico(20)

        self.assertTrue(all(f.encendida for f in self.ctrl.listar()))

    def test_luz_por_debajo_del_umbral_guarda_los_cambios(self):
        self.ctrl.encendido_automatico(20)
        guardadas = self.repo.cargar('farolas')

        self.assertTrue(all(f['encendida'] for f in guardadas))

    def test_luz_por_encima_del_umbral_apaga(self):
        self.repo.guardar('farolas', [
            {'id': 'f01', 'encendida': True},
            {'id': 'f02', 'encendida': True}
        ])

        self.ctrl.encendido_automatico(80)

        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))

    def test_luz_por_encima_del_umbral_guarda_los_cambios(self):
        self.repo.guardar('farolas', [
            {'id': 'f01', 'encendida': True},
            {'id': 'f02', 'encendida': True}
        ])

        self.ctrl.encendido_automatico(80)
        guardadas = self.repo.cargar('farolas')

        self.assertTrue(all(not f['encendida'] for f in guardadas))

    def test_igual_al_umbral_apaga(self):
        self.repo.guardar('farolas', [{'id': 'f01', 'encendida': True}])

        self.ctrl.encendido_automatico(50)

        self.assertFalse(self.ctrl.listar()[0].encendida)

    def test_luz_cero_enciende_todas(self):
        self.ctrl.encendido_automatico(0)

        self.assertTrue(all(f.encendida for f in self.ctrl.listar()))

    def test_luz_muy_alta_apaga_todas(self):
        self.repo.guardar('farolas', [
            {'id': 'f01', 'encendida': True},
            {'id': 'f02', 'encendida': True}
        ])

        self.ctrl.encendido_automatico(1000)

        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))

    def test_no_cambia_farolas_que_ya_estan_encendidas(self):
        self.repo.guardar('farolas', [
            {'id': 'f01', 'encendida': True},
            {'id': 'f02', 'encendida': True}
        ])

        self.ctrl.encendido_automatico(20)

        self.assertTrue(all(f.encendida for f in self.ctrl.listar()))

    def test_no_cambia_farolas_que_ya_estan_apagadas(self):
        self.ctrl.encendido_automatico(80)

        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))

    def test_encendido_automatico_no_modifica_otros_datos(self):
        usuarios_antes = self.repo.cargar('usuarios')
        sombrillas_antes = self.repo.cargar('sombrillas')

        self.ctrl.encendido_automatico(20)

        self.assertEqual(self.repo.cargar('usuarios'), usuarios_antes)
        self.assertEqual(self.repo.cargar('sombrillas'), sombrillas_antes)

    def test_encender_y_apagar_consecutivamente(self):
        self.ctrl.encendido_automatico(20)
        self.ctrl.encendido_automatico(80)

        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))


if __name__ == '__main__':
    unittest.main()
