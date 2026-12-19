import unittest
from app.model.sombrilla import Sombrilla, EstadoSombrilla
from app.controller.sombrilla_controller import SombrillaController
from tests._base import BaseTest

class TestModeloSombrilla(unittest.TestCase):
    def test_cerrar_y_abrir_recupera_estado(self):
        s = Sombrilla('s01', 1, EstadoSombrilla.RESERVADA)
        self.assertTrue(s.cerrar())
        self.assertEqual(s.estado, EstadoSombrilla.CERRADA)
        self.assertTrue(s.abrir())
        self.assertEqual(s.estado, EstadoSombrilla.RESERVADA)
        self.assertIsNone(s.estado_previo)
    def test_no_cierra_dos_veces(self):
        s = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)
        self.assertTrue(s.cerrar())
        self.assertFalse(s.cerrar())
    def test_serializacion(self):
        s = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)
        self.assertEqual(Sombrilla.from_dict(s.to_dict()).to_dict(), s.to_dict())

class TestControlSombrillas(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = SombrillaController(self.repo)
    def test_cierre_automatico_por_viento(self):
        cambiadas = self.ctrl.cierre_automatico(60)
        self.assertEqual(len(cambiadas), 2)
        self.assertTrue(all(s['estado'] == 'CERRADA' for s in self.repo.cargar('sombrillas')))
    def test_no_cierra_con_viento_bajo(self):
        self.assertEqual(self.ctrl.cierre_automatico(20), [])
    def test_reabre_por_debajo_del_margen(self):
        self.ctrl.cierre_automatico(60)
        self.ctrl.cierre_automatico(30)
        estados = {s['id']:s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'LIBRE')
        self.assertEqual(estados['s02'], 'LIBRE')
    def test_no_actua_en_modo_manual(self):
        playa = self.repo.cargar_objeto('playa')
        playa['configuracion']['modo_sombrillas'] = 'MANUAL'
        self.repo.guardar_objeto('playa', playa)
        self.assertEqual(self.ctrl.cierre_automatico(60), [])
    def test_cierre_manual_por_socorrista(self):
        cambiadas = self.ctrl.forzar('CERRAR', 'FILA_1', 'u001')
        self.assertEqual({s.id for s in cambiadas}, {'s01','s02'})
    def test_usuario_sin_permiso(self):
        with self.assertRaises(PermissionError):
            self.ctrl.forzar('CERRAR', 'TODAS', 'u002')
    def test_accion_invalida(self):
        with self.assertRaises(ValueError):
            self.ctrl.forzar('OTRA', 'TODAS', 'u001')
    def test_modo_invalido(self):
        with self.assertRaises(ValueError):
            self.ctrl.cambiar_modo('OTRO', 'u001')
