from datetime import date, timedelta
from app.controller.reserva_controller import ReservaController
from test._base import BaseTest

class test_reservas(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = ReservaController(self.repo)
        self.hoy = date.today().isoformat()
        self.manana = (date.today() + timedelta(days=1)).isoformat()
        self.ayer = (date.today() - timedelta(days=1)).isoformat()

        # Aseguramos datos base en plazas y configuracion para cubrir todos los métodos
        self.repo.guardar_objeto('configuracion', {'aforo_maximo': 5})
        self.repo.guardar('plazas', [
            {'id': 'p01', 'estado': 'LIBRE'},
            {'id': 'p02', 'estado': 'OCUPADA'}
        ])

    # --- LISTAR Y CONSULTAS ---
    def test_listar_y_reservas_usuario(self):
        self.assertEqual(self.ctrl.listar(), [])
        self.ctrl.reservar_sombrilla('u001', 's01', self.manana)
        self.assertEqual(len(self.ctrl.listar()), 1)
        self.assertEqual(len(self.ctrl.reservas_usuario('u001')), 1)
        self.assertEqual(len(self.ctrl.reservas_usuario('u002')), 0)

    # --- RESERVAR ACCESO ---
    def test_reservar_acceso_exito_y_errores(self):
        self.assertEqual(self.ctrl.reservar_acceso('u999', self.manana, 2, '11:00'), 'USUARIO_NO_EXISTE')
        self.assertEqual(self.ctrl.reservar_acceso('u001', 'fecha-mal', 2, '11:00'), 'DATOS_INVALIDOS')
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 2, '99:99'), 'DATOS_INVALIDOS')
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.ayer, 2, '11:00'), 'FECHA_INVALIDA')
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 0, '11:00'), 'PERSONAS_INVALIDAS')
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 'dos', '11:00'), 'PERSONAS_INVALIDAS')

        # Reserva válida
        self.assertTrue(self.ctrl.reservar_acceso('u001', self.manana, 3, '11:00'))
        # Duplicada mismo usuario y día
        self.assertEqual(self.ctrl.reservar_acceso('u001', self.manana, 1, '12:00'), 'RESERVA_DUPLICADA')
        # Aforo completo (3 + 3 > 5)
        self.assertEqual(self.ctrl.reservar_acceso('u002', self.manana, 3, '12:00'), 'AFORO_COMPLETO')

    # --- RESERVAR SOMBRILLA Y DISPONIBILIDAD ---
    def test_reservar_sombrilla_y_disponibilidad(self):
        self.assertTrue(self.ctrl.disponible('s01', self.manana))
        self.assertFalse(self.ctrl.disponible('s99', self.manana))

        # Reserva válida (sin día usa hoy por defecto)
        self.assertTrue(self.ctrl.reservar_sombrilla('u001', 's01'))
        self.assertEqual(self.repo.cargar('reservas')[0]['sombrilla_id'], 's01')
        self.assertEqual(self.repo.cargar('reservas')[0]['estado'], 'CONFIRMADA')
        self.assertFalse(self.ctrl.disponible('s01'))

        # No permite repetir misma sombrilla y día, pero sí otro día
        self.assertFalse(self.ctrl.reservar_sombrilla('u002', 's01', self.hoy))
        self.assertTrue(self.ctrl.reservar_sombrilla('u002', 's01', self.manana))

        # Fechas inválidas o pasadas
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's01', 'no-es-fecha'))
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's01', self.ayer))

        # Sombrilla cerrada hoy
        sombrillas = self.repo.cargar('sombrillas')
        sombrillas[0]['estado'] = 'CERRADA'
        self.repo.guardar('sombrillas', sombrillas)
        self.assertFalse(self.ctrl.reservar_sombrilla('u001', 's01', self.hoy))

    def test_reservar_sombrilla_excepciones(self):
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u999', 's01', self.manana)
        with self.assertRaises(ValueError):
            self.ctrl.reservar_sombrilla('u001', 's99', self.manana)

    # --- APARCAMIENTO ---
    def test_plazas_disponibles_y_reservar_aparcamiento(self):
        self.assertFalse(self.ctrl.plaza_disponible('p99'))
        self.assertFalse(self.ctrl.plaza_disponible('p02', self.hoy))  # OCUPADA hoy
        self.assertEqual(len(self.ctrl.plazas_disponibles(self.hoy)), 1)

        # Validaciones de error
        self.assertEqual(self.ctrl.reservar_aparcamiento('u999', 'p01', '1234ABC', self.hoy), 'USUARIO_NO_EXISTE')
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', 'mal-fecha'), 'DATOS_INVALIDOS')
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.ayer), 'FECHA_INVALIDA')
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', 'MATRICULA_MAL', self.hoy), 'MATRICULA_INVALIDA')
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p99', '1234ABC', self.hoy), 'PLAZA_NO_EXISTE')

        # Reserva válida hoy (cambia estado de la plaza a RESERVADA)
        self.assertTrue(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234-abc', self.hoy, '10:30'))
        self.assertEqual(self.repo.cargar('plazas')[0]['estado'], 'RESERVADA')
        self.assertFalse(self.ctrl.plaza_disponible('p01', self.hoy))

        # Duplicada y plaza no disponible
        self.assertEqual(self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.hoy), 'RESERVA_DUPLICADA')
        self.assertEqual(self.ctrl.reservar_aparcamiento('u002', 'p01', '5678DEF', self.hoy), 'PLAZA_NO_DISPONIBLE')

    # --- CANCELAR Y FINALIZAR RESERVAS ---
    def test_cancelar_reservas_y_cascada_acceso(self):
        self.assertFalse(self.ctrl.cancelar_reserva('r999'))

        # Creamos acceso + sombrilla + aparcamiento para el mismo usuario y día
        self.ctrl.reservar_acceso('u001', self.hoy, 2, '10:00')
        self.ctrl.reservar_sombrilla('u001', 's01', self.hoy)
        self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.hoy)

        reservas = self.repo.cargar('reservas')
        id_acceso = reservas[0]['id']

        # Otro usuario no puede cancelarla
        self.assertFalse(self.ctrl.cancelar_reserva(id_acceso, usuario_id='u002'))

        # Al cancelar el acceso, se cancelan todas las del día y se libera la plaza
        self.assertTrue(self.ctrl.cancelar_reserva(id_acceso, usuario_id='u001'))
        self.assertTrue(all(r['estado'] == 'CANCELADA' for r in self.repo.cargar('reservas')))
        self.assertEqual(self.repo.cargar('plazas')[0]['estado'], 'LIBRE')

        # Volver a cancelar una ya cancelada devuelve False
        self.assertFalse(self.ctrl.cancelar_reserva(id_acceso))

    def test_cancelar_aparcamiento_individual_y_error_liberar(self):
        self.ctrl.reservar_aparcamiento('u001', 'p01', '1234ABC', self.hoy)
        id_aparc = self.repo.cargar('reservas')[0]['id']
        self.assertTrue(self.ctrl.cancelar_reserva(id_aparc))
        self.assertEqual(self.repo.cargar('plazas')[0]['estado'], 'LIBRE')

        with self.assertRaises(ValueError):
            self.ctrl._liberar_plaza('p999')

    def test_finalizar_reservas(self):
        # Insertamos reservas pasadas/con salida para probar el cierre automático
        self.repo.guardar('reservas', [
            {'id': 'r01', 'tipo': 'SOMBRILLA', 'estado': 'CONFIRMADA', 'dia': self.ayer, 'hasta': '20:00'},
            {'id': 'r02', 'tipo': 'ACCESO', 'estado': 'CONFIRMADA', 'dia': self.ayer},
            {'id': 'r03', 'tipo': 'APARCAMIENTO', 'estado': 'CONFIRMADA', 'dia': self.hoy, 'hora_salida': '18:00'}
        ])
        self.ctrl.finalizar_reservas()
        reservas = self.repo.cargar('reservas')
        self.assertTrue(all(r['estado'] == 'FINALIZADA' for r in reservas))
