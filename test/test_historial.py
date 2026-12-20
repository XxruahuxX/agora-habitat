from app.controller.historial_controller import HistorialController
from tests._base import BaseTest

class TestHistorial(BaseTest):
    def setUp(self):
        super().setUp()
        self.ctrl = HistorialController(self.repo)
        self.repo.guardar('logs', [
            {'tipo': 'login', 'descripcion': 'Ana ha iniciado sesión'},
            {'tipo': 'login', 'descripcion': 'Luis ha iniciado sesión'},
            {'tipo': 'REGISTRO', 'descripcion': 'Nuevo usuario'},
            {'tipo': 'RESERVA', 'descripcion': 'Nueva reserva'},
            {'tipo': 'ALERTA', 'descripcion': 'Alerta de viento'}
        ])
        self.repo.guardar('medidas', [
            {'fecha': '2026-12-01 10:00:00', 'sensor_id': 'se01', 'valor': 10},
            {'fecha': '2026-12-01 11:00:00', 'sensor_id': 'se01', 'valor': 20},
            {'fecha': '2026-12-01 10:00:00', 'sensor_id': 'se04', 'valor': 100},
            {'fecha': '2026-12-02 10:00:00', 'sensor_id': 'se04', 'valor': 200}
        ])

    def test_registrar_evento_guarda_tipo_y_descripcion(self):
        self.ctrl.registrar_evento('login', 'Prueba')
        log = self.ctrl.obtener_logs()[-1]
        self.assertEqual(log['tipo'], 'login')
        self.assertEqual(log['descripcion'], 'Prueba')

    def test_registrar_evento_no_elimina_logs_anteriores(self):
        anteriores = len(self.ctrl.obtener_logs())
        self.ctrl.registrar_evento('login', 'Prueba')
        self.assertEqual(len(self.ctrl.obtener_logs()), anteriores + 1)

    def test_obtener_logs_devuelve_todos_los_logs(self):
        self.assertEqual(len(self.ctrl.obtener_logs()), 5)

    def test_total_logins(self):
        self.assertEqual(self.ctrl.total_logins(), 2)
    def test_total_logins_sin_logs(self):
        self.repo.guardar('logs', [])
        self.assertEqual(self.ctrl.total_logins(), 0)

    def test_total_logins_ignora_mayusculas(self):
        self.repo.guardar('logs', [{'tipo': 'LOGIN'}])
        self.assertEqual(self.ctrl.total_logins(), 0)

    def test_total_registros(self):
        self.assertEqual(self.ctrl.total_registros(), 2)

    def test_total_reservas(self):
        self.repo.guardar('reservas', [{'id': 'r01'}, {'id': 'r02'}])
        self.assertEqual(self.ctrl.total_reservas(), 2)

    def test_total_alertas(self):
        self.repo.guardar('alertas', [{'id': 'a01'}, {'id': 'a02'}])
        self.assertEqual(self.ctrl.total_alertas(), 2)

    def test_maximo_viento(self):
        self.assertEqual(self.ctrl.maximo_viento(), 20)

    def test_media_viento(self):
        self.assertEqual(self.ctrl.media_viento(), 15)

    def test_media_luz(self):
        self.assertEqual(self.ctrl.media_luz(), 150)

    def test_usuarios_registrados(self):
        self.assertEqual(self.ctrl.usuarios_registrados(), 2)

    def test_reservas_totales_sin_reservas(self):
        self.assertEqual(self.ctrl.reservas_totales(), 0)

    def test_obtener_medidas_por_dia(self):
        medidas = self.ctrl.obtener_medidas_por_dia('2026-12-01')
        self.assertEqual(len(medidas), 3)

    def test_obtener_medidas_por_dia_sin_resultados(self):
        self.assertEqual(self.ctrl.obtener_medidas_por_dia('2026-12-30'), [])

    def test_obtener_fechas_disponibles_ordenadas(self):
        self.assertEqual(
            self.ctrl.obtener_fechas_disponibles(),
            ['2026-12-02', '2026-12-01']
        )

    def test_obtener_fechas_disponibles_sin_medidas(self):
        self.repo.guardar('medidas', [])
        self.assertEqual(self.ctrl.obtener_fechas_disponibles(), [])

    def test_estadisticas_de_un_dia(self):
        datos = self.ctrl.obtener_estadisticas_dia('2026-12-01')
        self.assertEqual(datos['total_medidas'], 3)
        self.assertEqual(datos['media_viento'], 15)
        self.assertEqual(datos['maximo_viento'], 20)
        self.assertEqual(datos['media_luz'], 100)
        self.assertEqual(datos['maximo_luz'], 100)
        self.assertEqual(datos['medidas_viento'], 2)
        self.assertEqual(datos['medidas_luz'], 1)

    def test_estadisticas_de_un_dia_sin_medidas(self):
        datos = self.ctrl.obtener_estadisticas_dia('2026-12-30')
        self.assertEqual(datos['total_medidas'], 0)
        self.assertEqual(datos['media_viento'], 0)
        self.assertEqual(datos['maximo_viento'], 0)
        self.assertEqual(datos['media_luz'], 0)
        self.assertEqual(datos['maximo_luz'], 0)

    def test_ignora_valores_no_numericos_en_estadisticas(self):
        self.repo.guardar('medidas', [
            {'fecha': '2026-12-01', 'sensor_id': 'se01', 'valor': 'mal'},
            {'fecha': '2026-12-01', 'sensor_id': 'se01', 'valor': 12}
        ])
        datos = self.ctrl.obtener_estadisticas_dia('2026-12-01')
        self.assertEqual(datos['media_viento'], 12)
        self.assertEqual(datos['maximo_viento'], 12)
        self.assertEqual(datos['medidas_viento'], 1)

    def test_medidas_de_otro_sensor_no_se_cuentan_como_viento(self):
        self.repo.guardar('medidas', [
            {'sensor_id': 'se04', 'valor': 999},
            {'sensor_id': 'se01', 'valor': 5}
        ])
        self.assertEqual(self.ctrl.maximo_viento(), 5)

    def test_medidas_sin_valores_validos_devuelven_cero(self):
        self.repo.guardar('medidas', [
            {'sensor_id': 'se01', 'valor': 'incorrecto'},
            {'sensor_id': 'se04', 'valor': None}
        ])
        self.assertEqual(self.ctrl.maximo_viento(), 0)
        self.assertEqual(self.ctrl.media_viento(), 0)
        self.assertEqual(self.ctrl.media_luz(), 0)


if __name__ == '__main__':
    import unittest
    unittest.main()
    