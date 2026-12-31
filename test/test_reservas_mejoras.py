import unittest
from datetime import date, timedelta

from app.controller.reserva_controller import ReservaController
from test._base import BaseTest


class TestReservasAsociadas(BaseTest):

    def setUp(self):
        super().setUp()
        self.ctrl = ReservaController(self.repo)
        self.manana = (date.today() + timedelta(days=1)).isoformat()
        self.repo.guardar('plazas', [{'id': 'p01', 'estado': 'LIBRE'}])
        self.ctrl.reservar_acceso('u001', self.manana, 2, '10:00')
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.manana)
        self.acceso = next(r for r in self.ctrl.listar() if r['tipo'] == 'ACCESO')

    def test_acceso_devuelve_sombrilla_y_aparcamiento(self):
        tipos = sorted(r['tipo'] for r in ReservaController.asociadas(self.acceso, self.ctrl.listar()))
        self.assertEqual(tipos, ['APARCAMIENTO', 'SOMBRILLA'])

    def test_sombrilla_no_arrastra_nada(self):
        sombrilla = next(r for r in self.ctrl.listar() if r['tipo'] == 'SOMBRILLA')
        self.assertEqual(ReservaController.asociadas(sombrilla, self.ctrl.listar()), [])

    def test_no_mezcla_reservas_de_otro_usuario(self):
        ajena = dict(self.acceso, usuario_id='u002')
        self.assertEqual(ReservaController.asociadas(ajena, self.ctrl.listar()), [])

    def test_coincide_con_lo_que_cancela(self):
        asociadas = {r['id'] for r in ReservaController.asociadas(self.acceso, self.ctrl.listar())}
        self.ctrl.cancelar_reserva(self.acceso['id'], 'u001')
        canceladas = {r['id'] for r in self.ctrl.listar()
                      if r['estado'] == 'CANCELADA' and r['id'] != self.acceso['id']}
        self.assertEqual(asociadas, canceladas)

    def test_aforo_hoy_suma_solo_accesos_activos_de_hoy(self):
        hoy = date.today().isoformat()
        self.ctrl.reservar_acceso('u001', hoy, 3, '10:00')
        self.ctrl.reservar_acceso('u002', hoy, 4, '11:00')
        r = next(r for r in self.ctrl.listar() if r['usuario_id'] == 'u002' and r['dia'] == hoy)
        self.ctrl.cancelar_reserva(r['id'])
        self.assertEqual(self.ctrl.aforo_hoy(), 3)

    def test_sin_reserva_principal(self):
        self.assertEqual(ReservaController.asociadas(None, self.ctrl.listar()), [])


if __name__ == '__main__':
    unittest.main()
