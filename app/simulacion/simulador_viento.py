import math
import random


class SimuladorViento:

    VALOR_MIN = 1.0
    VALOR_MAX = 10.0

    DURACION_CICLO = 24

    def __init__(self, ultimo_valor=15.0):

        self.ultimo_valor = max(
            self.VALOR_MIN,
            min(float(ultimo_valor), self.VALOR_MAX)
        )

        self.paso = 0

    def leer(self):

        # Avanzar en el ciclo de simulación
        self.paso += 1

        # Calcular la fase del ciclo
        fase = (
            2 * math.pi
            * self.paso
            / self.DURACION_CICLO
        )

        # Calcular centro y amplitud
        centro = (
            self.VALOR_MIN + self.VALOR_MAX
        ) / 2

        amplitud = (
            self.VALOR_MAX - self.VALOR_MIN
        ) / 2

        # El viento comienza suave,
        # aumenta progresivamente y vuelve a bajar
        viento = centro - amplitud * math.cos(fase)

        # Añadir pequeñas variaciones naturales
        viento += random.uniform(-0.2, 0.2)

        # Mantener el viento dentro de los límites
        viento = max(
            self.VALOR_MIN,
            min(viento, self.VALOR_MAX)
        )

        # Guardar el último valor
        self.ultimo_valor = round(viento, 1)

        return self.ultimo_valor