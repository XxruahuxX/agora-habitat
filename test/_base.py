import tempfile
import unittest
from app.model.repositorio_json import RepositorioJSON

class BaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = RepositorioJSON(self.tmp.name)
        self.repo.guardar('usuarios', [
            {'id':'u001','nombre':'Ana','apellidos':'Test','dni':'12345678Z','telefono':'600000001','correo':'ana@test.com','contrasena_hash':'03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4','estado':'ACTIVO','rol':'SOCORRISTA'},
            {'id':'u002','nombre':'Luis','apellidos':'Test','dni':'87654321X','telefono':'600000002','correo':'luis@test.com','contrasena_hash':'03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4','estado':'BLOQUEADO','rol':'USUARIO_REGISTRADO'}
        ])
        self.repo.guardar('sombrillas', [
            {'id':'s01','fila':1,'estado':'LIBRE'},
            {'id':'s02','fila':1,'estado':'LIBRE'},
            {'id':'s03','fila':2,'estado':'CERRADA'}
        ])
        self.repo.guardar('reservas', [])
        self.repo.guardar('farolas', [{'id':'f01','encendida':False},{'id':'f02','encendida':False}])
        self.repo.guardar('configuracion', {'umbral_luz_lux':50,'umbral_viento_kmh':50,'aforo_maximo':300})
        self.repo.guardar_objeto('playa', {'id':'playa01','estado':{'bandera':'VERDE','aforo_actual':10},'configuracion':{'modo_sombrillas':'AUTOMATICO'}})
        self.repo.guardar('roles', [{'nombre':'SOCORRISTA','permisos':['ABRIR_CERRAR_SOMBRILLAS']},{'nombre':'USUARIO_REGISTRADO','permisos':[]}])
        self.repo.guardar('alertas', [])
        self.repo.guardar('notificaciones', [])
        self.repo.guardar('medidas', [])
        self.repo.guardar('sensores', [{'id':'se01','tipo':'VIENTO','ultima_lectura':None},{'id':'se04','tipo':'LUZ','ultima_lectura':None}])
        self.repo.guardar('logs', [])
    def tearDown(self):
        self.tmp.cleanup()
