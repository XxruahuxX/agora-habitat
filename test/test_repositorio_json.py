import json
from pathlib import Path
from test._base import BaseTest

class test_repositorio_json(BaseTest):
    def test_cargar_entidad_inexistente_devuelve_lista_vacia(self):
        self.assertEqual(self.repo.cargar('nueva_entidad'), [])
    def test_guardar_y_cargar_lista(self):
        datos = [{'id':'x01'}]
        self.repo.guardar('pruebas', datos)
        self.assertEqual(self.repo.cargar('pruebas'), datos)
    def test_guardar_y_cargar_objeto(self):
        datos = {'umbral': 20}
        self.repo.guardar_objeto('ajustes', datos)
        self.assertEqual(self.repo.cargar_objeto('ajustes'), datos)
    def test_siguiente_id(self):
        self.assertEqual(self.repo.siguiente_id('u'), 'u003')
    def test_prefijo_incorrecto(self):
        with self.assertRaises(ValueError):
            self.repo.siguiente_id('x')
    def test_nombre_entidad_invalido(self):
        with self.assertRaises(ValueError):
            self.repo.cargar('../usuarios')
    def test_json_invalido(self):
        (Path(self.tmp.name) / 'roto.json').write_text('{mal json', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.repo.cargar('roto')
