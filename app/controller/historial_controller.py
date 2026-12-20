from datetime import date
from app.model.repositorio_json import RepositorioJSON


class HistorialController:
    def __init__(self, repo: RepositorioJSON):
        self.repo = repo
        self._medidas_cache = None
        self._firma_medidas = None

    def registrar_evento(self, tipo, descripcion):
        logs = self.repo.cargar('logs')
        logs.append({'fecha': date.today().isoformat(), 'tipo': tipo,
                     'descripcion': descripcion})
        self.repo.guardar('logs', logs)

    def obtener_logs(self):
        return self.repo.cargar('logs')

    def total_logins(self):
        return sum(l.get('tipo') == 'LOGIN' for l in self.repo.cargar('logs'))

    def total_registros(self):
        return sum(l.get('tipo') == 'REGISTRO' for l in self.repo.cargar('logs'))

    def total_reservas(self):
        return sum(l.get('tipo') == 'RESERVA' for l in self.repo.cargar('logs'))

    def total_alertas(self):
        return sum(l.get('tipo') == 'ALERTA' for l in self.repo.cargar('logs'))

    def _estadisticas_medidas(self):
        """Calcula viento y luz con una lectura por versión de medidas.json."""
        fichero = self.repo.ruta / 'medidas.json'
        if fichero.exists():
            info = fichero.stat()
            firma = (info.st_mtime_ns, info.st_size)
        else:
            firma = None
        if self._firma_medidas == firma and self._medidas_cache is not None:
            return self._medidas_cache

        medidas = self.repo.cargar('medidas')
        viento = [float(m['valor']) for m in medidas
                  if m.get('sensor_id') == 'se01' and m.get('valor') is not None]
        luz = [float(m['valor']) for m in medidas
               if m.get('sensor_id') == 'se04' and m.get('valor') is not None]
        resultado = {
            'max_viento': max(viento) if viento else 0,
            'media_viento': round(sum(viento) / len(viento), 2) if viento else 0,
            'media_luz': round(sum(luz) / len(luz), 2) if luz else 0,
        }
        self._medidas_cache = resultado
        self._firma_medidas = firma
        return resultado

    def maximo_viento(self):
        return self._estadisticas_medidas()['max_viento']

    def media_viento(self):
        return self._estadisticas_medidas()['media_viento']

    def media_luz(self):
        return self._estadisticas_medidas()['media_luz']

    def usuarios_registrados(self):
        return len(self.repo.cargar('usuarios'))

    def reservas_totales(self):
        return len(self.repo.cargar('reservas'))

    def aforo_maximo(self):
        # Se conserva el comportamiento actual para no alterar dependencias.
        playa = self.repo.cargar_objeto('playa')
        return playa['estado'].get('aforo_actual', 0)
