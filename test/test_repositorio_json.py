import json
from pathlib import Path

from tests._base import BaseTest
class TestRepositorioJSON(BaseTest):

    def test_cargar_entidad_inexistente_devuelve_lista_vacia(self):
        self.assertEqual(self.repo.cargar('nueva_entidad'), [])

    def test_cargar_objeto_inexistente_devuelve_diccionario_vacio(self):
        self.assertEqual(self.repo.cargar_objeto('nuevo_objeto'), {})

    def test_guardar_y_cargar_lista(self):
        datos = [{'id': 'x01'}]
        self.repo.guardar('pruebas', datos)
        self.assertEqual(self.repo.cargar('pruebas'), datos)

    def test_guardar_y_cargar_objeto(self):
        datos = {'umbral': 20}
        self.repo.guardar_objeto('ajustes', datos)
        self.assertEqual(self.repo.cargar_objeto('ajustes'), datos)

    def test_guardar_sobrescribe_datos_anteriores(self):
        self.repo.guardar('pruebas', [{'id': 'x01'}])
        self.repo.guardar('pruebas', [{'id': 'x02'}])
        self.assertEqual(self.repo.cargar('pruebas'), [{'id': 'x02'}])

    def test_guardar_lista_vacia(self):
        self.repo.guardar('pruebas', [{'id': 'x01'}])
        self.repo.guardar('pruebas', [])
        self.assertEqual(self.repo.cargar('pruebas'), [])

    def test_guardar_objeto_vacio(self):
        self.repo.guardar_objeto('ajustes', {'umbral': 20})
        self.repo.guardar_objeto('ajustes', {})
        self.assertEqual(self.repo.cargar_objeto('ajustes'), {})

    def test_datos_unicode_se_guardan_correctamente(self):
        datos = [{'nombre': 'José', 'descripcion': 'Iluminación de la playa'}]
        self.repo.guardar('unicode', datos)
        self.assertEqual(self.repo.cargar('unicode'), datos)

    def test_cargar_rechaza_un_json_que_no_es_una_lista(self):
        self.repo.guardar_objeto('incorrecto', {'dato': 1})
        with self.assertRaises(ValueError):
            self.repo.cargar('incorrecto')

    def test_cargar_objeto_rechaza_un_json_que_no_es_un_diccionario(self):
        self.repo.guardar('incorrecto', [{'dato': 1}])
        with self.assertRaises(ValueError):
            self.repo.cargar_objeto('incorrecto')

    def test_json_invalido_lanza_value_error(self):
        (Path(self.tmp.name) / 'roto.json').write_text('{mal json', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.repo.cargar('roto')

    def test_nombre_entidad_invalido(self):
        with self.assertRaises(ValueError):
            self.repo.cargar('../usuarios')

    def test_nombre_entidad_no_acepta_mayusculas(self):
        with self.assertRaises(ValueError):
            self.repo.cargar('Usuarios')

    def test_nombre_entidad_no_acepta_guiones(self):
        with self.assertRaises(ValueError):
            self.repo.cargar('mis-datos')

    def test_prefijo_incorrecto(self):
        with self.assertRaises(ValueError):
            self.repo.siguiente_id('x')

    def test_siguiente_id_usuarios(self):
        self.assertEqual(self.repo.siguiente_id('u'), 'u003')

    def test_siguiente_id_reservas(self):
        self.repo.guardar('reservas', [{'id': 'r001'}, {'id': 'r004'}])
        self.assertEqual(self.repo.siguiente_id('r'), 'r005')

    def test_siguiente_id_ignora_identificadores_mal_formados(self):
        self.repo.guardar('usuarios', [
            {'id': 'u001'}, {'id': 'uABC'}, {'id': 'otro003'}, {'id': 'u-20'}
        ])
        self.assertEqual(self.repo.siguiente_id('u'), 'u002')

    def test_siguiente_id_sombrillas_usa_dos_digitos(self):
        self.repo.guardar('sombrillas', [{'id': 's01'}, {'id': 's09'}])
        self.assertEqual(self.repo.siguiente_id('s'), 's10')

    def test_siguiente_id_medidas(self):
        self.repo.guardar('medidas', [{'id': 'm001'}, {'id': 'm004'}])
        self.assertEqual(self.repo.siguiente_id('m'), 'm005')

    def test_siguiente_id_medidas_considera_historico(self):
        carpeta = Path(self.tmp.name) / 'historico'
        carpeta.mkdir()
        (carpeta / 'medidas_2020-01-01.json').write_text(
            json.dumps([{'id': 'm012'}]), encoding='utf-8'
        )
        self.assertEqual(self.repo.siguiente_id('m'), 'm013')

    def test_siguiente_id_medidas_incrementa_contador(self):
        self.assertEqual(self.repo.siguiente_id('m'), 'm001')
        self.assertEqual(self.repo.siguiente_id('m'), 'm002')

    def test_siguiente_id_medidas_detecta_json_historico_invalido(self):
        carpeta = Path(self.tmp.name) / 'historico'
        carpeta.mkdir()
        (carpeta / 'medidas_2020-01-01.json').write_text('{mal', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.repo.siguiente_id('m')

    def test_archivar_medidas_anteriores_mueve_medidas_antiguas(self):
        self.repo.guardar('medidas', [
            {'id': 'm001', 'fecha': '2000-01-01', 'valor': 10},
            {'id': 'm002', 'fecha': '2000-01-02', 'valor': 20},
            {'id': 'm003', 'fecha': '2099-01-01', 'valor': 30}
        ])
        total = self.repo.archivar_medidas_anteriores()
        self.assertEqual(total, 2)
        self.assertEqual(self.repo.cargar('medidas'), [
            {'id': 'm003', 'fecha': '2099-01-01', 'valor': 30}
        ])
        self.assertEqual(
            json.loads((Path(self.tmp.name) / 'historico' / 'medidas_2000-01-01.json').read_text(encoding='utf-8')),
            [{'id': 'm001', 'fecha': '2000-01-01', 'valor': 10}]
        )

    def test_archivar_sin_medidas_anteriores_no_cambia_datos(self):
        medidas = [{'id': 'm001', 'fecha': '2099-01-01', 'valor': 10}]
        self.repo.guardar('medidas', medidas)
        self.assertEqual(self.repo.archivar_medidas_anteriores(), 0)
        self.assertEqual(self.repo.cargar('medidas'), medidas)

    def test_archivar_conserva_fechas_invalidas_en_activo(self):
        medidas = [
            {'id': 'm001', 'fecha': 'fecha-invalida'},
            {'id': 'm002', 'fecha': '2000-01-01'}
        ]
        self.repo.guardar('medidas', medidas)
        self.assertEqual(self.repo.archivar_medidas_anteriores(), 1)
        self.assertEqual(self.repo.cargar('medidas'), [medidas[0]])

    def test_archivar_es_idempotente_si_se_repite(self):
        self.repo.guardar('medidas', [{'id': 'm001', 'fecha': '2000-01-01'}])
        self.assertEqual(self.repo.archivar_medidas_anteriores(), 1)
        self.assertEqual(self.repo.archivar_medidas_anteriores(), 0)
        historico = Path(self.tmp.name) / 'historico' / 'medidas_2000-01-01.json'
        self.assertEqual(json.loads(historico.read_text(encoding='utf-8')), [
            {'id': 'm001', 'fecha': '2000-01-01'}
        ])

    def test_archivar_no_duplica_medidas_ya_existentes_en_historico(self):
        carpeta = Path(self.tmp.name) / 'historico'
        carpeta.mkdir()
        historico = carpeta / 'medidas_2000-01-01.json'
        historico.write_text(json.dumps([{'id': 'm001', 'fecha': '2000-01-01'}]), encoding='utf-8')
        self.repo.guardar('medidas', [{'id': 'm001', 'fecha': '2000-01-01'}])
        self.assertEqual(self.repo.archivar_medidas_anteriores(), 1)
        self.assertEqual(len(json.loads(historico.read_text(encoding='utf-8'))), 1)
        self.assertEqual(self.repo.cargar('medidas'), [])

    def test_archivar_rechaza_historico_que_no_es_lista(self):
        carpeta = Path(self.tmp.name) / 'historico'
        carpeta.mkdir()
        (carpeta / 'medidas_2000-01-01.json').write_text('{"dato": 1}', encoding='utf-8')
        self.repo.guardar('medidas', [{'id': 'm001', 'fecha': '2000-01-01'}])
        with self.assertRaises(ValueError):
            self.repo.archivar_medidas_anteriores()
        self.assertEqual(len(self.repo.cargar('medidas')), 1)


if __name__ == '__main__':
    import unittest
    unittest.main()
