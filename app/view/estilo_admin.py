from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt

# ESTILOS COMUNES DE LAS PAGINAS DEL ADMINISTRADOR
# (misma paleta que pagina_alertas.py y pagina_control_sombrillas.py)

ESTILO_ADMIN = """
    QWidget#paginaAdmin, QWidget#contenedorAdmin { background-color: #FBF8F1; }
    QLabel { color: #0B2A43; font-size: 14px; }
    QLabel#tituloPagina { color: #08769B; font-size: 30px; font-weight: bold; }
    QLabel#subtituloPagina, QLabel#notaPie { color: #607D8B; font-size: 14px; }
    QFrame#tarjeta { background-color: #FFFFFF; border: 1px solid #E5DDD0; border-radius: 15px; }
    QFrame#tarjeta QLabel { border: none; background: transparent; }
    QLabel#tituloTarjeta { color: #0B2A43; font-size: 18px; font-weight: bold; }
    QLabel#etiquetaKpi { color: #607D8B; font-size: 14px; }
    QLabel#valorKpi { color: #0B2A43; font-size: 32px; font-weight: bold; }
    QLabel#detalleKpi { color: #607D8B; font-size: 14px; }
    QLabel#textoFila { color: #0B2A43; font-size: 15px; }
    QLabel#valorFila { color: #0B2A43; font-size: 15px; font-weight: bold; }
    QLabel#horaFila { color: #607D8B; font-size: 14px; }
    QLabel#etiquetaCampo { color: #0B2A43; font-size: 14px; font-weight: bold; }
    QFrame#separador { background-color: #EFE8DC; border: none; max-height: 1px; }

    QLabel#pastilla { border-radius: 10px; padding: 3px 10px; font-size: 13px; font-weight: bold; }
    QLabel#pastilla[tono="azul"] { background-color: #DDEBF2; color: #0B6E99; }
    QLabel#pastilla[tono="verde"] { background-color: #DFF3E7; color: #1E8E5A; }
    QLabel#pastilla[tono="rojo"] { background-color: #FBE1DC; color: #C2381F; }
    QLabel#pastilla[tono="ambar"] { background-color: #FCF0D4; color: #A86F00; }
    QLabel#pastilla[tono="gris"] { background-color: #ECEEF0; color: #5F6B73; }

    QLineEdit, QComboBox { background-color: #FFFFFF; border: 1px solid #E5DDD0; border-radius: 8px;
        padding: 8px; font-size: 14px; color: #0B2A43; min-height: 24px; }
    QLineEdit:focus, QComboBox:focus { border-color: #0B6E99; }
    QComboBox::drop-down { border: none; width: 28px; }
    QComboBox QAbstractItemView { background-color: #FFFFFF; color: #0B2A43;
        selection-background-color: #DDEBF2; selection-color: #0B2A43; }

    QPushButton#botonPrincipal { background-color: #0B6E99; color: #FFFFFF; border: none;
        border-radius: 18px; padding: 10px 24px; font-size: 15px; font-weight: bold; }
    QPushButton#botonPrincipal:hover { background-color: #095A7D; }
    QPushButton#botonSecundario { background-color: #FFFFFF; color: #0B6E99; border: 1px solid #0B6E99;
        border-radius: 18px; padding: 10px 24px; font-size: 15px; }
    QPushButton#botonSecundario:hover { background-color: #EAF3F7; }
    QPushButton#botonPeligro { background-color: #FFFFFF; color: #C2381F; border: 1px solid #C2381F;
        border-radius: 18px; padding: 10px 24px; font-size: 15px; font-weight: bold; }
    QPushButton#botonPeligro:hover { background-color: #FBE1DC; }
    QPushButton#botonExito { background-color: #FFFFFF; color: #1E8E5A; border: 1px solid #1E8E5A;
        border-radius: 18px; padding: 10px 24px; font-size: 15px; font-weight: bold; }
    QPushButton#botonExito:hover { background-color: #DFF3E7; }
    QPushButton:disabled { color: #B0B8BE; border-color: #D5D9DC; background-color: #F5F5F5; }

    QPushButton#botonFiltro { background-color: #FFFFFF; color: #0B6E99; border: 1px solid #0B6E99;
        border-radius: 14px; padding: 6px 16px; font-size: 14px; }
    QPushButton#botonFiltro:checked { background-color: #0B6E99; color: #FFFFFF; }

    QTableWidget { background-color: #FFFFFF; border: none; gridline-color: transparent;
        font-size: 14px; color: #0B2A43; selection-background-color: #EAF3F7; selection-color: #0B2A43; }
    QTableWidget::item { border-bottom: 1px solid #EFE8DC; padding: 6px; }
    QHeaderView::section { background-color: #FFFFFF; color: #607D8B; border: none;
        border-bottom: 1px solid #E5DDD0; padding: 8px 6px; font-size: 12px; font-weight: bold; }
"""

NOMBRES_ROL = {
    "USUARIO_REGISTRADO": "Usuario registrado",
    "SOCORRISTA": "Socorrista",
    "ADMINISTRADOR": "Administrador",
}

TONO_ROL = {
    "USUARIO_REGISTRADO": "verde",
    "SOCORRISTA": "rojo",
    "ADMINISTRADOR": "azul",
}

TONO_ESTADO = {
    "ACTIVO": "verde",
    "BLOQUEADO": "rojo",
}

COLOR_BANDERA = {
    "VERDE": "#1E8E5A",
    "AMARILLA": "#E3A21A",
    "ROJA": "#D9442B",
}


def crear_tarjeta(titulo=None, margen=22):
    """Devuelve (tarjeta, layout) con el estilo de tarjeta blanca."""
    tarjeta = QFrame()
    tarjeta.setObjectName("tarjeta")
    layout = QVBoxLayout(tarjeta)
    layout.setContentsMargins(margen + 3, margen, margen + 3, margen)
    layout.setSpacing(12)
    if titulo:
        etiqueta = QLabel(titulo)
        etiqueta.setObjectName("tituloTarjeta")
        layout.addWidget(etiqueta)
    return tarjeta, layout


def crear_pastilla(texto, tono):
    """Etiqueta redondeada de color para roles y estados."""
    pastilla = QLabel(texto)
    pastilla.setObjectName("pastilla")
    pastilla.setProperty("tono", tono)
    pastilla.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return pastilla


def cambiar_tono(pastilla, texto, tono):
    pastilla.setText(texto)
    pastilla.setProperty("tono", tono)
    pastilla.style().unpolish(pastilla)
    pastilla.style().polish(pastilla)


def crear_separador():
    linea = QFrame()
    linea.setObjectName("separador")
    linea.setFixedHeight(1)
    return linea


def fila_clave_valor(texto, valor="0"):
    """Fila 'texto ........ valor'. Devuelve (layout, etiqueta_valor)."""
    fila = QHBoxLayout()
    etiqueta = QLabel(texto)
    etiqueta.setObjectName("textoFila")
    etiqueta_valor = QLabel(valor)
    etiqueta_valor.setObjectName("valorFila")
    fila.addWidget(etiqueta)
    fila.addStretch()
    fila.addWidget(etiqueta_valor)
    return fila, etiqueta_valor
