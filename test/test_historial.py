from datetime import date
from app.controller.historial_controller import HistorialController
from test._base import BaseTest

class test_historial(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = HistorialController(self.repo)
        self.repo.guardar('logs', [
            {'fecha':'2026-12-01','tipo':'LOGIN','descripcion':'a'},
            {'fecha':'2026-12-01','tipo':'LOGIN','descripcion':'b'},
            {'fecha':'2026-12-01','tipo':'REGISTRO','descripcion':'c'},
            {'fecha':'2026-12-01','tipo':'RESERVA','descripcion':'d'},
            {'fecha':'2026-12-01','tipo':'ALERTA','descripcion':'e'}
        ])
        self.repo.guardar('medidas',[{'sensor_id':'se01','valor':10},{'sensor_id':'se01','valor':20},{'sensor_id':'se04','valor':100},{'sensor_id':'se04','valor':200}])
    def test_registrar_evento(self):
        self.ctrl.registrar_evento('LOGIN','prueba')
        log = self.ctrl.obtener_logs()[-1]
        self.assertEqual(log['tipo'], 'LOGIN')
        self.assertEqual(log['descripcion'], 'prueba')
        self.assertEqual(log['fecha'], date.today().isoformat())
    def test_totales_por_tipo(self):
        self.assertEqual(self.ctrl.total_logins(), 2)
        self.assertEqual(self.ctrl.total_registros(), 1)
        self.assertEqual(self.ctrl.total_reservas(), 1)
        self.assertEqual(self.ctrl.total_alertas(), 1)
    def test_estadisticas_viento_y_luz(self):
        self.assertEqual(self.ctrl.maximo_viento(), 20)
        self.assertEqual(self.ctrl.media_viento(), 15)
        self.assertEqual(self.ctrl.media_luz(), 150)
    def test_usuarios_y_reservas_totales(self):
        self.assertEqual(self.ctrl.usuarios_registrados(), 2)
        self.assertEqual(self.ctrl.reservas_totales(), 0)
    def test_aforo_maximo(self):
        self.assertEqual(self.ctrl.aforo_maximo(), 10)
    def test_sin_medidas_devuelve_cero(self):
        self.repo.guardar('medidas', [])
        self.assertEqual(self.ctrl.maximo_viento(), 0)
        self.assertEqual(self.ctrl.media_viento(), 0)
        self.assertEqual(self.ctrl.media_luz(), 0)
