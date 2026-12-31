"""Exportación de medidas y reservas a ficheros CSV."""
from __future__ import annotations

import csv
from pathlib import Path

# Excel en español espera ';' como separador y BOM para leer bien las tildes.
SEPARADOR = ";"
CODIFICACION = "utf-8-sig"

COLUMNAS_MEDIDAS = ["id", "sensor_id", "valor", "fecha"]
COLUMNAS_RESERVAS = [
    "id", "tipo", "usuario_id", "dia", "estado", "fecha_creacion",
    "personas", "hora_prevista", "sombrilla_id", "plaza_id", "matricula",
]
NOMBRES_SENSOR = {"se01": "Viento (km/h)", "se04": "Luz (lux)"}


class ExportadorCSV:

    def exportar_medidas(self, ruta: str | Path, medidas: list[dict]) -> int:
        filas = []
        for medida in medidas:
            fila = {c: medida.get(c, "") for c in COLUMNAS_MEDIDAS}
            fila["sensor_id"] = NOMBRES_SENSOR.get(fila["sensor_id"], fila["sensor_id"])
            filas.append(fila)
        return self._escribir(ruta, COLUMNAS_MEDIDAS, filas)

    def exportar_reservas(self, ruta: str | Path, reservas: list[dict]) -> int:
        filas = [{c: reserva.get(c) or "" for c in COLUMNAS_RESERVAS} for reserva in reservas]
        return self._escribir(ruta, COLUMNAS_RESERVAS, filas)

    @staticmethod
    def _escribir(ruta: str | Path, columnas: list[str], filas: list[dict]) -> int:
        ruta = Path(ruta)
        if ruta.suffix.lower() != ".csv":
            ruta = ruta.with_suffix(".csv")
        with ruta.open("w", newline="", encoding=CODIFICACION) as fichero:
            escritor = csv.DictWriter(fichero, fieldnames=columnas, delimiter=SEPARADOR)
            escritor.writeheader()
            escritor.writerows(filas)
        return len(filas)
