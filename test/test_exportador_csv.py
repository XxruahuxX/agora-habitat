import csv
import tempfile
import unittest
from pathlib import Path
from app.controller.exportador_csv import ExportadorCSV, SEPARADOR, CODIFICACION


class TestExportadorCSV(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.exportador = ExportadorCSV()

    def tearDown(self):
        self.tmp.cleanup()

    def test_exportar_medidas_traduce_sensores_y_anade_extension(self):
        ruta = Path(self.tmp.name) / "medidas_prueba"
        medidas = [
            {"id": "m001", "sensor_id": "se01", "valor": 12.5, "fecha": "2026-12-01T10:00:00"},
            {"id": "m002", "sensor_id": "se04", "valor": 300, "fecha": "2026-12-01T10:00:00"},
        ]

        total = self.exportador.exportar_medidas(ruta, medidas)

        self.assertEqual(total, 2)
        fichero = ruta.with_suffix(".csv")
        self.assertTrue(fichero.exists())
        with fichero.open("r", encoding=CODIFICACION) as f:
            filas = list(csv.DictReader(f, delimiter=SEPARADOR))
        self.assertEqual(filas[0]["sensor_id"], "Viento (km/h)")
        self.assertEqual(filas[1]["sensor_id"], "Luz (lux)")

    def test_exportar_reservas_escribe_columnas_y_reemplaza_none(self):
        ruta = Path(self.tmp.name) / "reservas.csv"
        reservas = [{
            "id": "r001", "tipo": "ACCESO", "usuario_id": "u001",
            "dia": "2026-12-10", "estado": "CONFIRMADA",
            "fecha_creacion": "2026-12-01T09:00:00",
            "personas": 3, "hora_prevista": "11:00",
            "sombrilla_id": None, "plaza_id": None, "matricula": None,
        }]

        total = self.exportador.exportar_reservas(ruta, reservas)

        self.assertEqual(total, 1)
        with ruta.open("r", encoding=CODIFICACION) as f:
            filas = list(csv.DictReader(f, delimiter=SEPARADOR))
        self.assertEqual(filas[0]["personas"], "3")
        self.assertEqual(filas[0]["sombrilla_id"], "")


if __name__ == "__main__":
    unittest.main()