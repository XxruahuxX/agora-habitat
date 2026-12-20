import unittest
from datetime import date, timedelta

from app.controller.reserva_controller import ReservaController
from tests._base import BaseTest

class TestReservas(BaseTest):

    def setUp(self):
        super().setUp()
        self.ctrl = ReservaController(self.repo)
        self.hoy = date.today().isoformat()
        self.manana = (date.today() + timedelta(days=1)).isoformat()
        self.futuro = (date.today() + timedelta(days=30)).isoformat()
        self.repo.guardar('plazas', [
            {'id': 'p01', 'estado': 'LIBRE'},
            {'id': 'p02', 'estado': 'OCUPADA'},
            {'id': 'p03', 'estado': 'LIBRE'}
        ])

    # LISTADO Y CONSULTAS

    def test_listar_sin_reservas_devuelve_lista_vacia(self):
        self.assertEqual(self.ctrl.listar(), [])

    def test_reservas_usuario_sin_reservas_devuelve_lista_vacia(self):
        self.assertEqual(self.ctrl.reservas_usuario('u001'), [])

    def test_reservas_usuario_filtra_por_usuario(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        self.ctrl.reservar_sombrilla('u002', 's02', self.manana)
        reservas = self.ctrl.reservas_usuario('u001')
        self.assertEqual(len(reservas), 1)
        self.assertEqual(reservas[0]['usuario_id'], 'u001')

    def test_reservar_sombrilla_guarda_reserva(self):
        self.assertTrue(self.ctrl.reservar_sombrilla('u001', 's01', self.manana))
        reserva = self.ctrl.listar()[0]
        self.assertEqual(reserva['tipo'], 'SOMBRILLA')
        self.assertEqual(reserva['sombrilla_id'], 's01')
        self.assertEqual(reserva['estado'], 'CONFIRMADA')

    def test_reservar_sombrilla_no_cambia_estado_fisico(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        sombrillas = self.repo.cargar('sombrillas')
        self.assertEqual(sombrillas[0]['estado'], 'LIBRE')

    def test_no_reservar_dos_veces_misma_sombrilla_y_dia(self):
        self.assertTrue(self.ctrl.reservar_sombrilla('u001', 's01', self.manana))
        self.assertFalse(self.ctrl.reservar_sombrilla('u002', 's01', self.manana))

    def test_permite_reservar_misma_sombrilla_otro_dia(self):
        self.assertTrue(self.ctrl.reservar_sombrilla('u001', 's01', self.manana))
        self.assertTrue(self.ctrl.reservar_sombrilla('u002', 's01', self.futuro))

    def test_usuario_inexistente_lanza_error(self):
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u999', 's01', self.manana)

    def test_sombrilla_inexistente_lanza_error(self):
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u001', 's99', self.manana)

    def test_fecha_invalida_no_reserva(self):
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's01', 'fecha-mal'))
        self.assertEqual(self.ctrl.listar(), [])

    def test_fecha_pasada_no_reserva(self):
        ayer = (date.today() - timedelta(days=1)).isoformat()
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's01', ayer))

    def test_sombrilla_cerrada_no_se_reserva_hoy(self):
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's03', self.hoy))

    def test_sombrilla_cerrada_se_puede_reservar_otro_dia(self):
        self.assertTrue(self.ctrl.reservar_sombrilla('u001', 's03', self.manana))

    def test_disponible_sombrilla_existente(self):
        self.assertTrue(self.ctrl.disponible('s01', self.manana))

    def test_disponible_sombrilla_inexistente(self):
        self.assertFalse(self.ctrl.disponible('s99', self.manana))

    def test_disponible_falso_despues_de_reserva(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        self.assertFalse(self.ctrl.disponible('s01', self.manana))

    def test_cancelar_reserva_cambia_estado(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        reserva_id = self.ctrl.listar()[0]['id']
        self.assertTrue(self.ctrl.cancelar_reserva(reserva_id))
        self.assertEqual(self.ctrl.listar()[0]['estado'], 'CANCELADA')

    def test_cancelar_reserva_inexistente(self):
        self.assertFalse(self.ctrl.cancelar_reserva('r999'))

    def test_no_cancelar_reserva_dos_veces(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        reserva_id = self.ctrl.listar()[0]['id']
        self.assertTrue(self.ctrl.cancelar_reserva(reserva_id))
        self.assertFalse(self.ctrl.cancelar_reserva(reserva_id))

    def test_cancelar_reserva_rechaza_otro_usuario(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        reserva_id = self.ctrl.listar()[0]['id']
        self.assertFalse(self.ctrl.cancelar_reserva(reserva_id, 'u002'))
        self.assertEqual(self.ctrl.listar()[0]['estado'], 'CONFIRMADA')

    def test_reservar_acceso_correctamente(self):
        resultado = self.ctrl.reservar_acceso('u001', self.manana, 4, '11:30')
        self.assertTrue(resultado)
        reserva = self.ctrl.listar()[0]
        self.assertEqual(reserva['tipo'], 'ACCESO')
        self.assertEqual(reserva['personas'], 4)
        self.assertEqual(reserva['hora_prevista'], '11:30')

    def test_reservar_acceso_usuario_inexistente(self):
        self.assertEqual(self.ctrl.reservar_acceso('u999', self.manana, 2, '10:00'), 'USUARIO_NO_EXISTE')

    def test_reservar_acceso_fecha_invalida(self):
        self.assertEqual(self.ctrl.reservar_acceso('u001', 'mal', 2, '10:00'), 'DATOS_INVALIDOS')

    def test_reservar_acceso_hora_invalida(self):
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 2, '25:90'), 'DATOS_INVALIDOS')

    def test_reservar_acceso_fecha_pasada(self):
        ayer = (date.today() - timedelta(days=1)).isoformat()
        self.assertEqual(self.ctrl.reservar_acceso('u001', ayer, 2, '10:00'), 'FECHA_INVALIDA')

    def test_reservar_acceso_personas_cero(self):
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 0, '10:00'), 'PERSONAS_INVALIDAS')

    def test_reservar_acceso_personas_negativas(self):
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, -1, '10:00'), 'PERSONAS_INVALIDAS')

    def test_reservar_acceso_no_acepta_booleano_como_personas(self):
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, True, '10:00'), 'PERSONAS_INVALIDAS')

    def test_reservar_acceso_no_duplica_usuario_y_dia(self):
        self.assertTrue(self.ctrl.reservar_acceso('u001', self.manana, 2, '10:00'))
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 1, '12:00'), 'RESERVA_DUPLICADA')

    def test_reservar_acceso_respeta_aforo_maximo(self):
        self.repo.guardar('configuracion', {'aforo_maximo': 5})
        self.assertTrue(self.ctrl.reservar_acceso('u001', self.manana, 3, '10:00'))
        self.assertEqual(self.ctrl.reservar_acceso('u002', self.manana, 3, '11:00'), 'AFORO_COMPLETO')

    def test_reservar_acceso_permite_llegar_al_aforo_exacto(self):
        self.repo.guardar('configuracion', {'aforo_maximo': 5})
        self.assertTrue(self.ctrl.reservar_acceso('u001', self.manana, 3, '10:00'))
        self.assertTrue(self.ctrl.reservar_acceso('u002', self.manana, 2, '11:00'))

    def test_reservar_aparcamiento_correctamente(self):
        resultado = self.ctrl.reservar_aparcamiento('u001', 'p01', '1234 ABC', self.manana, '10:30')
        self.assertTrue(resultado)
        reserva = self.ctrl.listar()[0]
        self.assertEqual(reserva['tipo'], 'APARCAMIENTO')
        self.assertEqual(reserva['matricula'], '1234ABC')

    def test_reservar_aparcamiento_normaliza_matricula(self):
        self.assertTrue(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234-abc', self.manana))
        self.assertEqual(self.ctrl.listar()[0]['matricula'], '1234ABC')

    def test_reservar_aparcamiento_usuario_inexistente(self):
        self.assertEqual(self.ctrl.reservar_aparcamiento('u999', 'p01', '1234ABC', self.manana), 'USUARIO_NO_EXISTE')

    def test_reservar_aparcamiento_fecha_invalida(self):
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', 'mal'), 'DATOS_INVALIDOS')

    def test_reservar_aparcamiento_fecha_pasada(self):
        ayer = (date.today() - timedelta(days=1)).isoformat()
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', ayer), 'FECHA_INVALIDA')

    def test_reservar_aparcamiento_matricula_invalida(self):
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', 'ABC123', self.manana), 'MATRICULA_INVALIDA')

    def test_reservar_aparcamiento_plaza_inexistente(self):
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p99', '1234ABC', self.manana), 'PLAZA_NO_EXISTE')

    def test_reservar_aparcamiento_no_duplica_usuario_y_dia(self):
        self.assertTrue(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.manana))
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p03', '5678DEF', self.manana), 'RESERVA_DUPLICADA')

    def test_reservar_aparcamiento_no_permite_plaza_ocupada_hoy(self):
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p02', '1234ABC', self.hoy), 'PLAZA_NO_DISPONIBLE')

    def test_reservar_aparcamiento_hoy_actualiza_estado_de_plaza(self):
        self.assertTrue(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.hoy))
        plazas = self.repo.cargar('plazas')
        self.assertEqual(plazas[0]['estado'], 'RESERVADA')

    def test_plaza_disponible_inexistente(self):
        self.assertFalse(self.ctrl.plaza_disponible('p99', self.manana))

    def test_plaza_disponible_futura_libre(self):
        self.assertTrue(self.ctrl.plaza_disponible('p01', self.manana))

    def test_plaza_no_disponible_si_ya_tiene_reserva(self):
        self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.manana)
        self.assertFalse(self.ctrl.plaza_disponible('p01', self.manana))

    def test_plazas_disponibles_filtra_plazas(self):
        self.assertEqual([p['id'] for p in self.ctrl.plazas_disponibles(self.hoy)], ['p01', 'p03'])

    def test_cancelar_reserva_aparcamiento_libera_plaza(self):
        self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.hoy)
        reserva_id = self.ctrl.listar()[0]['id']
        self.assertTrue(self.ctrl.cancelar_reserva(reserva_id))
        self.assertEqual(self.repo.cargar('plazas')[0]['estado'], 'LIBRE')

    def test_cancelar_reserva_acceso_cancela_reservas_asociadas(self):
        self.ctrl.reservar_acceso('u001', self.manana, 2, '10:00')
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        reservas = self.ctrl.listar()
        acceso_id = next(r['id'] for r in reservas if r['tipo'] == 'ACCESO')
        self.assertTrue(self.ctrl.cancelar_reserva(acceso_id))
        self.assertTrue(all(r['estado'] == 'CANCELADA' for r in self.ctrl.listar()))

    def test_estados_mapa_muestra_sombrilla_reservada_sin_modificar_modelo(self):
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        mapa = self.ctrl.estados_mapa(self.manana)
        sombrilla = next(s for s in mapa['sombrillas'] if s['id'] == 's01')
        self.assertEqual(sombrilla['estado_visual'], 'RESERVADA')
        self.assertEqual(self.repo.cargar('sombrillas')[0]['estado'], 'LIBRE')

    def test_estados_mapa_muestra_sombrilla_cerrada_hoy(self):
        mapa = self.ctrl.estados_mapa(self.hoy)
        sombrilla = next(s for s in mapa['sombrillas'] if s['id'] == 's03')
        self.assertEqual(sombrilla['estado_visual'], 'CERRADA')

    def test_estados_mapa_muestra_plaza_reservada(self):
        self.ctrl.reservar_aparcamiento('u001', 'p03', '1234ABC', self.manana)
        mapa = self.ctrl.estados_mapa(self.manana)
        plaza = next(p for p in mapa['plazas'] if p['id'] == 'p03')
        self.assertEqual(plaza['estado_visual'], 'RESERVADA')

    def test_finalizar_reservas_guarda_cambios(self):
        self.repo.guardar('reservas', [{
            'id': 'r001', 'tipo': 'SOMBRILLA', 'usuario_id': 'u001',
            'dia': (date.today() - timedelta(days=1)).isoformat(),
            'estado': 'CONFIRMADA', 'hasta': '20:00', 'sombrilla_id': 's01'
        }])
        self.ctrl.finalizar_reservas()
        self.assertEqual(self.ctrl.listar()[0]['estado'], 'FINALIZADA')


if __name__ == '__main__':
    unittest.main()
