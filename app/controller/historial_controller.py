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

    def obtener_medidas_por_dia(self, fecha):
        """
        Devuelve las medidas correspondientes a una fecha.
        Formato de fecha: YYYY-MM-DD.
        """

        medidas = self.repo.cargar("medidas")
        resultado = []

        for medida in medidas:
            fecha_medida = medida.get("fecha", "")

            if fecha_medida.startswith(fecha):
                resultado.append(medida)

        return resultado

    def obtener_fechas_disponibles(self):
        """
        Devuelve las fechas que contienen medidas registradas.
        Ordenadas de más reciente a más antigua.
        """

        medidas = self.repo.cargar("medidas")
        fechas = set()

        for medida in medidas:
            fecha_medida = medida.get("fecha", "")

            if fecha_medida:
                fechas.add(fecha_medida[:10])

        return sorted(fechas, reverse=True)

    def obtener_estadisticas_dia(self, fecha):
        """
        Calcula las estadísticas de las medidas de un día.

        se01 = sensor de viento.
        se04 = sensor de luz.
        """

        medidas = self.obtener_medidas_por_dia(fecha)

        viento = []
        luz = []

        for medida in medidas:

            try:
                valor = float(medida.get("valor", 0))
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