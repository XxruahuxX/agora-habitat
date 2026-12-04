from datetime import date

from app.model.repositorio_json import RepositorioJSON


class HistorialController:

    def __init__(self, repo: RepositorioJSON):
        self.repo = repo

    def registrar_evento(
        self,
        tipo,
        descripcion
    ):

        logs = self.repo.cargar("logs")

        logs.append({
            "fecha": date.today().isoformat(),
            "tipo": tipo,
            "descripcion": descripcion
        })

        self.repo.guardar(
            "logs",
            logs
        )

    def obtener_logs(self):

        return self.repo.cargar("logs")

    def total_logins(self):

        return len([
            l
            for l in self.repo.cargar("logs")
            if l["tipo"] == "LOGIN"
        ])

    def total_registros(self):

        return len([
            l
            for l in self.repo.cargar("logs")
            if l["tipo"] == "REGISTRO"
        ])

    def total_reservas(self):

        return len([
            l
            for l in self.repo.cargar("logs")
            if l["tipo"] == "RESERVA"
        ])

    def total_alertas(self):

        return len([
            l
            for l in self.repo.cargar("logs")
            if l["tipo"] == "ALERTA"
        ])

    def maximo_viento(self):

        medidas = self.repo.cargar("medidas")

        viento = [
            m["valor"]
            for m in medidas
            if m["sensor_id"] == "se01"
        ]

        return max(viento) if viento else 0

    def media_viento(self):

        medidas = self.repo.cargar("medidas")

        viento = [
            m["valor"]
            for m in medidas
            if m["sensor_id"] == "se01"
        ]

        return round(
            sum(viento) / len(viento),
            2
        ) if viento else 0

    def media_luz(self):

        medidas = self.repo.cargar("medidas")

        luz = [
            m["valor"]
            for m in medidas
            if m["sensor_id"] == "se04"
        ]

        return round(
            sum(luz) / len(luz),
            2
        ) if luz else 0

    def usuarios_registrados(self):

        return len(
            self.repo.cargar("usuarios")
        )

    def reservas_totales(self):

        return len(
            self.repo.cargar("reservas")
        )

    def aforo_maximo(self):

        playa = self.repo.cargar_objeto(
            "playa"
        )

        return playa["estado"].get(
            "aforo_actual",
            0
        )