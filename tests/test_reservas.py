from app.controller.reserva_controller import ReservaController
from tests._base import BaseTest

class TestReservas(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = ReservaController(self.repo)
    def test_reservar_sombrilla(self):
        self.assertTrue(self.ctrl.reservar_sombrilla('u001','s01','2026-12-20'))
        self.assertEqual(self.repo.cargar('reservas')[0]['sombrilla_id'], 's01')
        self.assertEqual(self.repo.cargar('sombrillas')[0]['estado'], 'RESERVADA')
    def test_no_reservar_dos_veces_misma_sombrilla_y_dia(self):
        self.ctrl.reservar_sombrilla('u001','s01','2026-12-20')
        self.assertFalse(self.ctrl.reservar_sombrilla('u002','s01','2026-12-20'))
    def test_permite_reservar_otro_dia(self):
        self.ctrl.reservar_sombrilla('u001','s01','2026-12-20')
        self.assertTrue(self.ctrl.reservar_sombrilla('u002','s01','2026-12-21'))
    def test_usuario_inexistente(self):
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u999','s01','2026-12-20')
    def test_sombrilla_inexistente(self):
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u001','s99','2026-12-20')
    def test_cancelar_reserva_libera_sombrilla(self):
        self.ctrl.reservar_sombrilla('u001','s01','2026-12-20')
        reserva_id = self.repo.cargar('reservas')[0]['id']
        self.assertTrue(self.ctrl.cancelar_reserva(reserva_id))
        self.assertEqual(self.repo.cargar('sombrillas')[0]['estado'], 'LIBRE')
        self.assertEqual(self.repo.cargar('reservas')[0]['estado'], 'CANCELADA')
    def test_cancelar_reserva_inexistente(self):
        self.assertFalse(self.ctrl.cancelar_reserva('r999'))
    def test_disponibilidad(self):
        self.assertTrue(self.ctrl.disponible('s01','2026-12-20'))
        self.ctrl.reservar_sombrilla('u001','s01','2026-12-20')
        self.assertFalse(self.ctrl.disponible('s01','2026-12-20'))
    def test_reservas_usuario(self):
        self.ctrl.reservar_sombrilla('u001','s01','2026-12-20')
        self.assertEqual(len(self.ctrl.reservas_usuario('u001')), 1)
