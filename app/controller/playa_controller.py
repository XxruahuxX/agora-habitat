"""Control del estado de playa, sensores y prioridad de bandera del socorrista."""
from __future__ import annotations
from datetime import date, datetime
from app.controller.sombrilla_controller import SombrillaController
from app.model.repositorio_json import RepositorioJSON
from app.model.sensor_viento import SensorViento
from app.controller.farola_controller import FarolaController
from app.model.sensor_luz import SensorLuz
from app.simulacion.simulador_viento import SimuladorViento
from app.simulacion.simulador_luz import SimuladorLuz


class PlayaController:
    SENSOR_VIENTO_ID = 'se01'
    SENSOR_LUZ_ID = 'se04'
    ORDEN_BANDERAS = {'VERDE': 0, 'AMARILLA': 1, 'ROJA': 2}

    def __init__(self, repositorio: RepositorioJSON,
                 sombrilla_controller: SombrillaController,
                 farola_controller: FarolaController,
                 sensor: SensorViento | None = None) -> None:
        self.repo = repositorio
        self.sombrillas = sombrilla_controller
        self.farolas = farola_controller
        self.sensor = sensor if sensor is not None else SensorViento(self.SENSOR_VIENTO_ID)
        self.sensor_luz = SensorLuz(self.SENSOR_LUZ_ID)
        previas = self._medidas_viento()
        ultimo_viento = previas[-1]['valor'] if previas else 15.0
        self.simulador_viento = SimuladorViento(ultimo_viento)
        self.simulador_luz = SimuladorLuz()

    def evaluar_viento(self) -> float:
        viento = self.simulador_viento.leer()
        self._guardar_medida(viento)
        self.sombrillas.cierre_automatico(viento)
        self.bandera_por_viento(viento)
        return viento

    def viento_hoy(self) -> list[dict]:
        hoy = date.today().isoformat()
        return [m for m in self._medidas_viento() if m['fecha'].startswith(hoy)]

    def _medidas_viento(self) -> list[dict]:
        return [m for m in self.repo.cargar('medidas') if m['sensor_id'] == self.SENSOR_VIENTO_ID]

    def _guardar_medida(self, valor: float) -> None:
        ahora = datetime.now().isoformat(timespec='seconds')
        medidas = self.repo.cargar('medidas')
        medidas.append({'id': self.repo.siguiente_id('m'),
                        'sensor_id': self.SENSOR_VIENTO_ID,
                        'valor': valor, 'fecha': ahora})
        self.repo.guardar('medidas', medidas)
        sensores = self.repo.cargar('sensores')
        for s in sensores:
            if s['id'] == self.SENSOR_VIENTO_ID:
                s['ultima_lectura'] = ahora
        self.repo.guardar('sensores', sensores)

    def evaluar_luz(self) -> float:
        luz = self.simulador_luz.leer()
        self._guardar_medida_luz(luz)
        self.farolas.encendido_automatico(luz)
        return luz

    def _guardar_medida_luz(self, valor: float) -> None:
        ahora = datetime.now().isoformat(timespec='seconds')
        medidas = self.repo.cargar('medidas')
        medidas.append({'id': self.repo.siguiente_id('m'),
                        'sensor_id': self.SENSOR_LUZ_ID,
                        'valor': valor, 'fecha': ahora})
        self.repo.guardar('medidas', medidas)
        sensores = self.repo.cargar('sensores')
        for s in sensores:
            if s['id'] == self.SENSOR_LUZ_ID:
                s['ultima_lectura'] = ahora
        self.repo.guardar('sensores', sensores)

    def obtener_estado_playa(self):
        return self.repo.cargar_objeto('playa')['estado']

    def obtener_control_bandera(self):
        config = self.repo.cargar_objeto('playa').get('configuracion', {})
        modo = config.get('modo_bandera', 'AUTOMATICO')
        return {'modo_bandera': modo,
                'bandera_manual': config.get('bandera_manual') if modo == 'MANUAL' else None}

    def _guardar_bandera_efectiva(self, playa, bandera, motivo=None,
                                 origen='REGLA_AUTOMATICA', autor_id=None):
        anterior = playa['estado']['bandera']
        if anterior == bandera:
            return False
        playa['estado']['bandera'] = bandera
        playa['ultima_actualizacion'] = datetime.now().isoformat(timespec='seconds')
        self.repo.guardar_objeto('playa', playa)
        if motivo:
            self.generar_alerta(motivo, bandera, origen, autor_id)
        return True

    def cambiar_bandera(self, nueva_bandera, motivo=None, autor_id=None,
                        origen='SOCORRISTA_MANUAL'):
        nueva_bandera = str(nueva_bandera).upper()
        if nueva_bandera not in self.ORDEN_BANDERAS:
            raise ValueError(f'Bandera no válida: {nueva_bandera!r}')
        playa = self.repo.cargar_objeto('playa')
        config = playa.setdefault('configuracion', {})
        if origen == 'SOCORRISTA_MANUAL':
            config['modo_bandera'] = 'MANUAL'
            config['bandera_manual'] = nueva_bandera
            # La decisión se registra aunque la bandera visible no cambie.
            self.repo.guardar_objeto('playa', playa)
            if motivo:
                self.generar_alerta(motivo, nueva_bandera, origen, autor_id)
            # No rebajar una restricción automática todavía vigente.
            viento = self._ultimo_viento()
            sugerida = self._bandera_recomendada(viento) if viento is not None else nueva_bandera
            efectiva = max((nueva_bandera, sugerida), key=self.ORDEN_BANDERAS.get)
            self._guardar_bandera_efectiva(playa, efectiva)
        else:
            self._guardar_bandera_efectiva(playa, nueva_bandera, motivo, origen, autor_id)

    def _ultimo_viento(self):
        medidas = self._medidas_viento()
        return float(medidas[-1]['valor']) if medidas else None

    def _bandera_recomendada(self, viento):
        conf = self.repo.cargar_objeto('configuracion')
        umbral = float(conf['umbral_viento_kmh'])
        if umbral <= 0:
            raise ValueError('El umbral de viento debe ser mayor que cero')
        pct = float(viento) / umbral * 100
        if pct >= float(conf['pct_roja']):
            return 'ROJA'
        if pct >= float(conf['pct_amarilla']):
            return 'AMARILLA'
        return 'VERDE'

    def bandera_por_viento(self, viento):
        conf = self.repo.cargar_objeto('configuracion')
        umbral = float(conf['umbral_viento_kmh'])
        if umbral <= 0:
            raise ValueError('El umbral de viento debe ser mayor que cero')
        pct = float(viento) / umbral * 100
        sugerida = self._bandera_recomendada(viento)
        playa = self.repo.cargar_objeto('playa')
        config = playa.setdefault('configuracion', {})
        if config.get('modo_bandera', 'AUTOMATICO') == 'MANUAL':
            manual = config.get('bandera_manual')
            if manual not in self.ORDEN_BANDERAS:
                # Si el dato manual falta, no inventar una decisión humana.
                manual = playa['estado']['bandera']
                config['bandera_manual'] = manual
                self.repo.guardar_objeto('playa', playa)
            efectiva = max((manual, sugerida), key=self.ORDEN_BANDERAS.get)
        else:
            efectiva = sugerida
        self._guardar_bandera_efectiva(
            playa, efectiva, f'Cambio automático por viento: {viento:.1f} km/h',
            origen='REGLA_AUTOMATICA'
        )
        return pct

    def activar_control_automatico(self, autor_id=None):
        playa = self.repo.cargar_objeto('playa')
        config = playa.setdefault('configuracion', {})
        config['modo_bandera'] = 'AUTOMATICO'
        config['bandera_manual'] = None
        self.repo.guardar_objeto('playa', playa)
        viento = self._ultimo_viento()
        if viento is not None:
            self.bandera_por_viento(viento)
        return self.obtener_estado_playa()['bandera']

    def generar_alerta(self, descripcion, nivel, origen, autor_id=None):
        alertas = self.repo.cargar('alertas')
        alertas.append({'id': self.repo.siguiente_id('a'),
                        'hora': datetime.now().isoformat(timespec='seconds'),
                        'descripcion': descripcion, 'nivel': nivel,
                        'origen': origen, 'autor_id': autor_id})
        self.repo.guardar('alertas', alertas)

    def alertas_hoy(self):
        hoy = date.today().isoformat()
        return [a for a in self.repo.cargar('alertas') if a['hora'].startswith(hoy)]
