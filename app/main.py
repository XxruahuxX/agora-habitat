import sys
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from app.view.ventana_principal import VentanaPrincipal
from app.controller.reserva_controller import ReservaController
from app.model.repositorio_json import RepositorioJSON
from app.controller.sombrilla_controller import SombrillaController
from app.controller.farola_controller import FarolaController
from app.controller.playa_controller import PlayaController


def main():
    app = QApplication(sys.argv)
    repo = RepositorioJSON()
    sombrillas = SombrillaController(repo)
    farolas = FarolaController(repo)
    # Inicializamos el simulador con la última lectura antes de archivar.
    playa = PlayaController(repo, sombrillas, farolas)
    # Archivamos después para conservar el punto de partida del simulador.
    try:
        archivadas = repo.archivar_medidas_anteriores()
        if archivadas:
            print(f'Medidas archivadas: {archivadas}')
    except Exception:
        print('No se ha podido completar el archivado; medidas.json permanece disponible.')
        traceback.print_exc()
    reservas = ReservaController(repo)
    timer = QTimer()

    def actualizar_sensores():
        try:
            # Antes de nuevas lecturas: archivar las de días anteriores.
            repo.archivar_medidas_anteriores()
            playa.evaluar_viento()
            playa.evaluar_luz()
            reservas.finalizar_reservas()
            print('Sensores y reservas actualizados')
        except PermissionError as error:
            print('ERROR: Windows ha bloqueado temporalmente un archivo JSON.')
            print(error)
        except Exception:
            print('ERROR durante la actualización automática:')
            traceback.print_exc()

    timer.timeout.connect(actualizar_sensores)
    timer.start(5000)
    ventana = VentanaPrincipal(playa, sombrillas)
    ventana.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
