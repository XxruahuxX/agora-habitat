import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from app.view.ventana_principal import VentanaPrincipal

from app.model.repositorio_json import RepositorioJSON

from app.controller.sombrilla_controller import (
    SombrillaController
)

from app.controller.farola_controller import (
    FarolaController
)

from app.controller.playa_controller import (
    PlayaController
)


def main():

    app = QApplication(sys.argv)

    repo = RepositorioJSON()

    sombrillas = SombrillaController(
        repo
    )

    farolas = FarolaController(
        repo
    )

    playa = PlayaController(
        repo,
        sombrillas,
        farolas
    )

    timer = QTimer()

    def actualizar_sensores():

        playa.evaluar_viento()

        playa.evaluar_luz()

        print(
            "Nuevas medidas generadas"
        )

    timer.timeout.connect(
        actualizar_sensores
    )

    timer.start(5000)

    ventana = VentanaPrincipal(playa,sombrillas)

    ventana.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()