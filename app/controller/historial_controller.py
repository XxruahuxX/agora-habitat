import json

from pathlib import Path
from datetime import date

class HistorialController:

    def __init__(self, repo):
        self.repo = repo

    def registrar_evento(self, tipo, descripcion):
        logs = self.repo.cargar("logs")

        logs.append({
            "tipo": tipo,
            "descripcion": descripcion
        })

        self.repo.guardar("logs", logs)

    def obtener_logs(self):
        return self.repo.cargar("logs")

    def total_logins(self):
        logs = self.obtener_logs()
        return sum(
            1 for log in logs
            if log.get("tipo") == "login"
        )

    def total_registros(self):
        usuarios = self.repo.cargar("usuarios")
        return len(usuarios)

    def total_reservas(self):
        reservas = self.repo.cargar("reservas")
        return len(reservas)

    def total_alertas(self):
        alertas = self.repo.cargar("alertas")
        return len(alertas)

    def maximo_viento(self):
        medidas = self.repo.cargar("medidas")

        valores = []

        for medida in medidas:
            if medida.get("sensor_id") == "se01":
                try:
                    valores.append(float(medida.get("valor", 0)))
                except (TypeError, ValueError):
                    continue

        return max(valores) if valores else 0

    def media_viento(self):
        medidas = self.repo.cargar("medidas")

        valores = []

        for medida in medidas:
            if medida.get("sensor_id") == "se01":
                try:
                    valores.append(float(medida.get("valor", 0)))
                except (TypeError, ValueError):
                    continue

        return round(sum(valores) / len(valores), 2) if valores else 0

    def media_luz(self):
        medidas = self.repo.cargar("medidas")

        valores = []

        for medida in medidas:
            if medida.get("sensor_id") == "se04":
                try:
                    valores.append(float(medida.get("valor", 0)))
                except (TypeError, ValueError):
                    continue

        return round(sum(valores) / len(valores), 2) if valores else 0

    def usuarios_registrados(self):
        return len(self.repo.cargar("usuarios"))

    def reservas_totales(self):
        return len(self.repo.cargar("reservas"))

    # ==========================================
    # HISTORIAL DE MEDIDAS POR DÍA
    # ==========================================

    def _ruta_historico(self):

        # RUTA ABSOLUTA DEL PROYECTO

        raiz = Path(__file__).resolve().parents[2]

        return raiz / "data" / "historico"


    # OBTENER MEDICIONES DE UNA FECHA

    def obtener_medidas_por_dia(self, fecha):

        try:
            fecha = date.fromisoformat(fecha).isoformat()
        except (TypeError, ValueError):
            return []

        hoy = date.today().isoformat()

        # MEDICIONES DEL DÍA ACTUAL

        if fecha == hoy:

            medidas = self.repo.cargar("medidas") or []

            return [
                m for m in medidas
                if isinstance(m, dict)
                and str(m.get("fecha", "")).startswith(fecha)
            ]

        # MEDICIONES HISTÓRICAS

        archivo = (
            self._ruta_historico()
            / f"medidas_{fecha}.json"
        )

        if archivo.is_file():

            try:

                with archivo.open(
                    "r",
                    encoding="utf-8"
                ) as fichero:

                    datos = json.load(fichero)

                # ADMITIR LISTA DE MEDICIONES

                if isinstance(datos, list):
                    medidas = datos

                # ADMITIR OBJETO CON LISTA DE MEDICIONES

                elif isinstance(datos, dict):
                    medidas = datos.get("medidas", [])

                else:
                    medidas = []

                if not isinstance(medidas, list):
                    return []

                return [
                    m for m in medidas
                    if isinstance(m, dict)
                ]

            except (OSError, ValueError) as error:

                print(
                    f"Error leyendo el histórico {fecha}: {error}"
                )

                return []

        # RESPALDO PARA MEDICIONES NO ARCHIVADAS

        medidas = self.repo.cargar("medidas") or []

        return [
            m for m in medidas
            if isinstance(m, dict)
            and str(m.get("fecha", "")).startswith(fecha)
        ]


    # OBTENER TODAS LAS FECHAS DISPONIBLES

    def obtener_fechas_disponibles(self):

        fechas = set()

        # FECHAS DE MEDIDAS ACTUALES

        medidas = self.repo.cargar("medidas") or []

        for medida in medidas:

            if not isinstance(medida, dict):
                continue

            fecha = str(
                medida.get("fecha", "")
            )[:10]

            try:
                date.fromisoformat(fecha)
                fechas.add(fecha)
            except ValueError:
                continue

        # FECHAS DE ARCHIVOS HISTÓRICOS

        carpeta = self._ruta_historico()

        if carpeta.is_dir():

            for archivo in carpeta.glob(
                "medidas_????-??-??.json"
            ):

                fecha = archivo.stem.replace(
                    "medidas_", "", 1
                )

                try:
                    date.fromisoformat(fecha)
                    fechas.add(fecha)
                except ValueError:
                    continue

        return sorted(
            fechas,
            reverse=True
        )


    # ESTADÍSTICAS DE UN DÍA

    def obtener_estadisticas_dia(self, fecha):

        medidas = self.obtener_medidas_por_dia(fecha)

        viento = []
        luz = []

        for medida in medidas:

            try:
                valor = float(
                    medida.get("valor")
                )

                # EVITAR VALORES NO FINITOS

                if not (
                    float("-inf") < valor < float("inf")
                ):
                    continue

            except (TypeError, ValueError):
                continue

            sensor_id = medida.get("sensor_id")

            if sensor_id == "se01":
                viento.append(valor)

            elif sensor_id == "se04":
                luz.append(valor)

        return {

            "total_medidas": len(medidas),

            "media_viento": (
                round(sum(viento) / len(viento), 2)
                if viento else 0
            ),

            "maximo_viento": (
                max(viento)
                if viento else 0
            ),

            "media_luz": (
                round(sum(luz) / len(luz), 2)
                if luz else 0
            ),

            "maximo_luz": (
                max(luz)
                if luz else 0
            ),

            "medidas_viento": len(viento),

            "medidas_luz": len(luz)
        }