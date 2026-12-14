"""Estado de la playa. De momento solo la lectura del viento (HU05)."""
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
    SENSOR_VIENTO_ID = "se01"
    SENSOR_LUZ_ID = "se04"      #añadido por hector para el sensor de luz 

    def __init__( self,  repositorio: RepositorioJSON, sombrilla_controller: SombrillaController, farola_controller: FarolaController,sensor: SensorViento | None = None  ) -> None:
        
        self.repo = repositorio
        self.sombrillas = sombrilla_controller
        self.farolas = farola_controller
        self.sensor = SensorViento(self.SENSOR_VIENTO_ID )
        self.sensor_luz = SensorLuz(self.SENSOR_LUZ_ID)

        previas = self._medidas_viento()
        ultimo_viento = (
            previas[-1]["valor"]
            if previas
            else 15.0
        )

        self.simulador_viento = SimuladorViento(ultimo_viento)
        self.simulador_luz = SimuladorLuz()
        
    def evaluar_viento(self) -> float:
        """Lee el sensor, guarda la medida y aplica el cierre automático."""
        viento = self.simulador_viento.leer()
        self._guardar_medida(viento)
        self.sombrillas.cierre_automatico(viento)
        self.bandera_por_viento(viento)

        return viento


    def viento_hoy(self) -> list[dict]:
        """Medidas de viento de hoy, para la gráfica de la vista del socorrista."""
        hoy = date.today().isoformat()

        return [m for m in self._medidas_viento() if m["fecha"].startswith(hoy)]

    def _medidas_viento(self) -> list[dict]:
        
        return [m for m in self.repo.cargar("medidas") if m["sensor_id"] == self.SENSOR_VIENTO_ID]

    def _guardar_medida(self, valor: float) -> None:
        ahora = datetime.now().isoformat(timespec="seconds")
        medidas = self.repo.cargar("medidas")
        medidas.append({
            "id": self.repo.siguiente_id("m"),
            "sensor_id": self.SENSOR_VIENTO_ID,
            "valor": valor,
            "fecha": ahora,
        })
        self.repo.guardar("medidas", medidas)
        sensores = self.repo.cargar("sensores")

        for s in sensores:

            if s["id"] == self.SENSOR_VIENTO_ID:
                s["ultima_lectura"] = ahora

        self.repo.guardar("sensores", sensores)

    def evaluar_luz(self) -> float:

        luz = self.simulador_luz.leer()
        self._guardar_medida_luz(luz)
        self.farolas.encendido_automatico(luz)

        return luz
    
    def _guardar_medida_luz(self, valor: float) -> None:
        ahora = datetime.now().isoformat(timespec="seconds")
        medidas = self.repo.cargar("medidas")
        medidas.append({
            "id": self.repo.siguiente_id("m"),
            "sensor_id": self.SENSOR_LUZ_ID,
            "valor": valor,
            "fecha": ahora,
        })
        self.repo.guardar("medidas", medidas)
        sensores = self.repo.cargar("sensores")
        for s in sensores:

            if s["id"] == self.SENSOR_LUZ_ID:
                s["ultima_lectura"] = ahora

        self.repo.guardar("sensores", sensores)

    def obtener_estado_playa(self):
        playa = self.repo.cargar_objeto("playa")
        return playa["estado"]


    def cambiar_bandera(self, nueva_bandera, motivo=None, autor_id=None, origen="SOCORRISTA_MANUAL"):
        if nueva_bandera not in ("VERDE", "AMARILLA", "ROJA"):
            raise ValueError(f"Bandera no válida: {nueva_bandera!r}")
        playa = self.repo.cargar_objeto("playa")
        playa["estado"]["bandera"] = nueva_bandera
        self.repo.guardar_objeto("playa", playa)
        if motivo:
            self.generar_alerta(motivo, nueva_bandera, origen, autor_id)

    def generar_alerta(self, descripcion, nivel, origen, autor_id=None):
        alertas = self.repo.cargar("alertas")
        alertas.append({
            "id": self.repo.siguiente_id("a"),
            "hora": datetime.now().isoformat(timespec="seconds"),
            "descripcion": descripcion,
            "nivel": nivel,
            "origen": origen,
            "autor_id": autor_id,
        })
        self.repo.guardar("alertas", alertas)

    def alertas_hoy(self):
        hoy = date.today().isoformat()
        return [a for a in self.repo.cargar("alertas") if a["hora"].startswith(hoy)]

    def bandera_por_viento(self, viento):
        """Roja automática al 100 % del umbral (HU09). Devuelve el % del umbral."""
        conf = self.repo.cargar_objeto("configuracion")
        pct = viento / conf["umbral_viento_kmh"] * 100
        if pct >= conf["pct_roja_auto"] and self.obtener_estado_playa()["bandera"] != "ROJA":
            self.cambiar_bandera("ROJA", f"Viento al {pct:.0f} % del umbral", origen="REGLA_AUTOMATICA")
        return pct