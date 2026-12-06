import random

class SimuladorViento:

    VARIACION_MIN = -5.0
    VARIACION_MAX = 5.0
    VALOR_MAX = 90.0

    def __init__(self, ultimo_valor=15.0):
        self.ultimo_valor = ultimo_valor

    def leer(self):

        nuevo = (
            self.ultimo_valor
            + random.uniform(
                self.VARIACION_MIN,
                self.VARIACION_MAX
            )
        )

        self.ultimo_valor = round(
            max(0.0, min(nuevo, self.VALOR_MAX)),
            1
        )

        return self.ultimo_valor