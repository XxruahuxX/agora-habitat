from app.controller.farola_controller import FarolaController
from test._base import BaseTest

class test_farola_controller(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = FarolaController(self.repo)
    def test_luz_por_debajo_del_umbral_enciende(self):
        self.ctrl.encendido_automatico(20)
        self.assertTrue(all(f.encendida for f in self.ctrl.listar()))
    def test_luz_por_encima_del_umbral_apaga(self):
        self.repo.guardar('farolas',[{'id':'f01','encendida':True},{'id':'f02','encendida':True}])
        self.ctrl.encendido_automatico(80)
        self.assertTrue(all(not f.encendida for f in self.ctrl.listar()))
    def test_igual_al_umbral_apaga(self):
        self.repo.guardar('farolas',[{'id':'f01','encendida':True}])
        self.ctrl.encendido_automatico(50)
        self.assertFalse(self.ctrl.listar()[0].encendida)
    def test_listar_devuelve_farolas(self):
        self.assertEqual(len(self.ctrl.listar()), 2)
