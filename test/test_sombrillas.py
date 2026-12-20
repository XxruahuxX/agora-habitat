import unittest
from datetime import date

from app.model.sombrilla import Sombrilla, EstadoSombrilla
from app.controller.sombrilla_controller import SombrillaController
from tests._base import BaseTest

class TestModeloSombrilla(unittest.TestCase):

    def test_cerrar_y_abrir_recupera_estado_libre(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)

        self.assertTrue(sombrilla.cerrar())
        self.assertEqual(sombrilla.estado, EstadoSombrilla.CERRADA)
        self.assertEqual(sombrilla.estado_previo, EstadoSombrilla.LIBRE)

        self.assertTrue(sombrilla.abrir())
        self.assertEqual(sombrilla.estado, EstadoSombrilla.LIBRE)
        self.assertIsNone(sombrilla.estado_previo)
    
    def test_cerrar_y_abrir_recupera_estado_reservada(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.RESERVADA)

        self.assertTrue(sombrilla.cerrar())
        self.assertTrue(sombrilla.abrir())
        self.assertEqual(sombrilla.estado, EstadoSombrilla.RESERVADA)

    def test_no_cierra_dos_veces(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)

        self.assertTrue(sombrilla.cerrar())
        self.assertFalse(sombrilla.cerrar())    
    def test_no_abre_si_no_esta_cerrada(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)

        self.assertFalse(sombrilla.abrir())
        self.assertEqual(sombrilla.estado, EstadoSombrilla.LIBRE)

    def test_abrir_sin_estado_previo_deja_sombrilla_libre(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.CERRADA)

        self.assertTrue(sombrilla.abrir())
        self.assertEqual(sombrilla.estado, EstadoSombrilla.LIBRE)
        self.assertIsNone(sombrilla.estado_previo)
    def test_serializacion_sombrilla_libre(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.LIBRE)

        recuperada = Sombrilla.from_dict(sombrilla.to_dict())

        self.assertEqual(recuperada.to_dict(), sombrilla.to_dict())

    def test_serializacion_con_estado_previo(self):
        sombrilla = Sombrilla('s01', 1, EstadoSombrilla.RESERVADA)
        sombrilla.cerrar()

        recuperada = Sombrilla.from_dict(sombrilla.to_dict())

        self.assertEqual(recuperada.estado, EstadoSombrilla.CERRADA)
        self.assertEqual(recuperada.estado_previo, EstadoSombrilla.RESERVADA)

class TestControlSombrillas(BaseTest):

    def setUp(self):
        super().setUp()
        self.ctrl = SombrillaController(self.repo)

    def test_listar_devuelve_todas_las_sombrillas(self):
        sombrillas = self.ctrl.listar()

        self.assertEqual(len(sombrillas), 3)
        self.assertEqual({s.id for s in sombrillas}, {'s01', 's02', 's03'})

    def test_modo_por_defecto_es_automatico(self):
        self.assertEqual(self.ctrl.modo(), 'AUTOMATICO')

    def test_cierre_automatico_al_llegar_al_umbral(self):
        cambiadas = self.ctrl.cierre_automatico(50)

        self.assertEqual({s.id for s in cambiadas}, {'s01', 's02'})
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'CERRADA')
        self.assertEqual(estados['s02'], 'CERRADA')
        self.assertEqual(estados['s03'], 'CERRADA')

    def test_no_cierra_con_viento_inferior_al_umbral(self):
        cambiadas = self.ctrl.cierre_automatico(49.9)

        self.assertEqual(cambiadas, [])
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'LIBRE')
        self.assertEqual(estados['s02'], 'LIBRE')

    def test_no_vuelve_a_cerrar_sombrillas_ya_cerradas(self):
        self.ctrl.cierre_automatico(60)

        cambiadas = self.ctrl.cierre_automatico(60)

        self.assertEqual(cambiadas, [])

    def test_histeresis_no_reabre_justo_en_el_limite(self):
        self.ctrl.cierre_automatico(60)

        cambiadas = self.ctrl.cierre_automatico(40)

        self.assertEqual(cambiadas, [])
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'CERRADA')
        self.assertEqual(estados['s02'], 'CERRADA')

    def test_histeresis_reabre_por_debajo_del_limite(self):
        self.ctrl.cierre_automatico(60)

        cambiadas = self.ctrl.cierre_automatico(39.9)

        self.assertEqual({s.id for s in cambiadas}, {'s01', 's02'})
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'LIBRE')
        self.assertEqual(estados['s02'], 'LIBRE')

    def test_reabrir_recupera_el_estado_reservado(self):
        sombrillas = self.repo.cargar('sombrillas')
        sombrillas[0]['estado'] = 'RESERVADA'
        self.repo.guardar('sombrillas', sombrillas)

        self.ctrl.cierre_automatico(60)
        self.ctrl.cierre_automatico(30)

        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'RESERVADA')

    def test_modo_manual_no_hace_nada(self):
        playa = self.repo.cargar_objeto('playa')
        playa['configuracion']['modo_sombrillas'] = 'MANUAL'
        self.repo.guardar_objeto('playa', playa)

        cambiadas = self.ctrl.cierre_automatico(60)

        self.assertEqual(cambiadas, [])
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'LIBRE')
        self.assertEqual(estados['s02'], 'LIBRE')
        self.assertEqual(self.repo.cargar('alertas'), [])

    def test_cierre_automatico_crea_alerta(self):
        self.ctrl.cierre_automatico(60)

        alertas = self.repo.cargar('alertas')
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0]['origen'], 'REGLA_AUTOMATICA')
        self.assertEqual(alertas[0]['nivel'], 'ROJA')

    def test_cierre_manual_por_fila(self):
        cambiadas = self.ctrl.forzar('CERRAR', 'FILA_1', 'u001')

        self.assertEqual({s.id for s in cambiadas}, {'s01', 's02'})

    def test_cierre_manual_por_lista_de_ids(self):
        cambiadas = self.ctrl.forzar('CERRAR', ['s02'], 'u001')

        self.assertEqual({s.id for s in cambiadas}, {'s02'})
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s01'], 'LIBRE')
        self.assertEqual(estados['s02'], 'CERRADA')

    def test_cierre_manual_de_todas(self):
        cambiadas = self.ctrl.forzar('CERRAR', 'TODAS', 'u001')

        self.assertEqual({s.id for s in cambiadas}, {'s01', 's02'})

    def test_abrir_manual_reabre_sombrilla_cerrada(self):
        cambiadas = self.ctrl.forzar('ABRIR', 'TODAS', 'u001')

        self.assertEqual({s.id for s in cambiadas}, {'s03'})
        estados = {s['id']: s['estado'] for s in self.repo.cargar('sombrillas')}
        self.assertEqual(estados['s03'], 'LIBRE')

    def test_cerrar_manual_crea_alerta(self):
        self.ctrl.forzar('CERRAR', 'FILA_1', 'u001')

        alertas = self.repo.cargar('alertas')
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0]['origen'], 'SOCORRISTA_MANUAL')
        self.assertEqual(alertas[0]['autor_id'], 'u001')

    def test_usuario_sin_permiso_no_puede_cerrar(self):
        with self.assertRaises(PermissionError):
            self.ctrl.forzar('CERRAR', 'TODAS', 'u002')

    def test_usuario_inexistente_no_puede_cerrar(self):
        with self.assertRaises(PermissionError):
            self.ctrl.forzar('CERRAR', 'TODAS', 'u999')

    def test_usuario_sin_permiso_no_puede_cambiar_modo(self):
        with self.assertRaises(PermissionError):
            self.ctrl.cambiar_modo('MANUAL', 'u002')


    def test_cambiar_modo_a_automatico(self):
        self.ctrl.cambiar_modo('MANUAL', 'u001')
        self.ctrl.cambiar_modo('AUTOMATICO', 'u001')

        self.assertEqual(self.ctrl.modo(), 'AUTOMATICO')

    def test_modo_invalido(self):
        with self.assertRaises(ValueError):
            self.ctrl.cambiar_modo('OTRO', 'u001')

    def test_accion_invalida(self):
        with self.assertRaises(ValueError):
            self.ctrl.forzar('OTRA', 'TODAS', 'u001')

    def test_ambito_invalido(self):
        with self.assertRaises(ValueError):
            self.ctrl.forzar('CERRAR', 'FILA_X', 'u001')

    def test_avisar_usuarios_con_reserva_solo_una_vez_por_usuario(self):
        hoy = date.today().isoformat()
        self.repo.guardar('reservas', [
            {'id': 'r01', 'usuario_id': 'u001', 'tipo': 'SOMBRILLA', 'dia': hoy, 'estado': 'CONFIRMADA'},
            {'id': 'r02', 'usuario_id': 'u001', 'tipo': 'SOMBRILLA', 'dia': hoy, 'estado': 'PENDIENTE'},
            {'id': 'r03', 'usuario_id': 'u002', 'tipo': 'SOMBRILLA', 'dia': hoy, 'estado': 'CANCELADA'},
            {'id': 'r04', 'usuario_id': 'u002', 'tipo': 'ACCESO', 'dia': hoy, 'estado': 'CONFIRMADA'},
        ])

        total = self.ctrl.avisar_usuarios_con_reserva()

        self.assertEqual(total, 1)
        notificaciones = self.repo.cargar('notificaciones')
        self.assertEqual(len(notificaciones), 1)
        self.assertEqual(notificaciones[0]['usuario_id'], 'u001')

    def test_avisar_usuarios_no_notifica_reservas_de_otro_dia(self):
        self.repo.guardar('reservas', [
            {'id': 'r01', 'usuario_id': 'u001', 'tipo': 'SOMBRILLA', 'dia': '2000-01-01', 'estado': 'CONFIRMADA'}
        ])

        total = self.ctrl.avisar_usuarios_con_reserva()

        self.assertEqual(total, 0)
        self.assertEqual(self.repo.cargar('notificaciones'), [])


if __name__ == '__main__':
    unittest.main()

    

