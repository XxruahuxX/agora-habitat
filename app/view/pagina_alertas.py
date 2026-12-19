from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame,
    QLineEdit, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView,
    QSizePolicy
)
from PyQt6.QtCore import Qt

ORIGENES = {
    'SENSOR': 'Sensor',
    'REGLA_AUTOMATICA': 'Regla automática',
    'SOCORRISTA_MANUAL': 'Socorrista (manual)',
}


class PaginaAlertas(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName('paginaAlertas')
        self.bandera_seleccionada = None
        self.setStyleSheet('''
            QWidget#paginaAlertas, QWidget#contenedorAlertas {background:#FBF8F1;}
            QScrollArea#scrollAlertas {background:#FBF8F1;border:none;}
            QLabel#tituloPagina {color:#08769B;font-size:30px;font-weight:bold;background:transparent;}
            QLabel#subtituloPagina, QLabel#notaPie {color:#607D8B;font-size:14px;background:transparent;}
            QFrame#tarjeta {background:#FFFFFF;border:1px solid #DDE8E9;border-radius:15px;}
            QLabel#tituloTarjeta {color:#0B2A43;font-size:18px;font-weight:bold;background:transparent;}
            QLabel#tituloCampo {color:#0B2A43;font-weight:bold;background:transparent;}
            QLabel#modoBandera {background:#E7F3F8;color:#08769B;border-radius:10px;
                padding:12px;font-size:14px;font-weight:bold;}
            QLabel#detalleModo {color:#607D8B;font-size:13px;background:transparent;}
            QPushButton#botonBandera {background:#FFFFFF;border:2px solid #DDE8E9;
                border-radius:12px;min-height:80px;font-size:15px;font-weight:bold;color:#0B2A43;}
            QPushButton#botonBandera:checked {background:#E7F3F8;border-color:#087F80;}
            QLineEdit {background:white;color:#0B2A43;border:1px solid #D5E5EC;
                border-radius:8px;padding:8px;font-size:14px;}
            QPushButton#botonAlerta {background:#F0664A;color:white;border:none;
                border-radius:12px;min-height:45px;font-size:15px;font-weight:bold;}
            QPushButton#botonAutomatico {background:#087F80;color:white;border:none;
                border-radius:12px;min-height:45px;font-size:14px;font-weight:bold;}
            QPushButton#botonAutomatico:disabled {background:#D9E9E9;color:#607D8B;}
            QTableWidget {background:white;color:#0B2A43;border:1px solid #E0E9E9;
                gridline-color:#E0E9E9;selection-background-color:#E7F3F8;
                selection-color:#0B2A43;}
            QHeaderView::section {background:#E7F3F8;color:#0B2A43;
                padding:8px;border:none;font-weight:bold;}
        ''')

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setObjectName('scrollAlertas')
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        contenedor = QWidget()
        contenedor.setObjectName('contenedorAlertas')
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(30, 25, 30, 30)
        layout.setSpacing(20)

        self.titulo = QLabel('Alertas y banderas')
        self.titulo.setObjectName('tituloPagina')
        self.subtitulo = QLabel('Hoy · 0 alertas')
        self.subtitulo.setObjectName('subtituloPagina')
        layout.addWidget(self.titulo)
        layout.addWidget(self.subtitulo)

        self.fila_tarjetas = QHBoxLayout()
        self.fila_tarjetas.setSpacing(16)
        tarjeta_bandera = QFrame()
        tarjeta_bandera.setObjectName('tarjeta')
        lb = QVBoxLayout(tarjeta_bandera)
        lb.setContentsMargins(22, 20, 22, 22)
        lb.setSpacing(13)
        titulo = QLabel('Control de la bandera')
        titulo.setObjectName('tituloTarjeta')
        lb.addWidget(titulo)

        self.indicador_modo_bandera = QLabel('🤖 Modo AUTOMÁTICO')
        self.indicador_modo_bandera.setObjectName('modoBandera')
        self.indicador_modo_bandera.setWordWrap(True)
        lb.addWidget(self.indicador_modo_bandera)
        self.detalle_modo_bandera = QLabel('El viento determina la bandera.')
        self.detalle_modo_bandera.setObjectName('detalleModo')
        self.detalle_modo_bandera.setWordWrap(True)
        lb.addWidget(self.detalle_modo_bandera)

        titulo_manual = QLabel('Cambiar bandera manualmente')
        titulo_manual.setObjectName('tituloCampo')
        lb.addWidget(titulo_manual)
        botones = QHBoxLayout()
        botones.setSpacing(8)
        self.botones_bandera = {}
        for clave, texto in [('VERDE', 'Verde'), ('AMARILLA', 'Amarilla'), ('ROJA', 'Roja')]:
            boton = QPushButton(texto)
            boton.setObjectName('botonBandera')
            boton.setCheckable(True)
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.clicked.connect(lambda _, c=clave: self.seleccionar_bandera(c))
            botones.addWidget(boton)
            self.botones_bandera[clave] = boton
        lb.addLayout(botones)
        etiqueta_motivo = QLabel('Motivo')
        etiqueta_motivo.setObjectName('tituloCampo')
        lb.addWidget(etiqueta_motivo)
        self.motivo = QLineEdit()
        self.motivo.setPlaceholderText('Ej.: corrientes en la zona de la escollera')
        self.motivo.setMinimumHeight(45)
        lb.addWidget(self.motivo)
        self.boton_generar_alerta = QPushButton('Generar alerta de seguridad')
        self.boton_generar_alerta.setObjectName('botonAlerta')
        lb.addWidget(self.boton_generar_alerta)
        self.boton_bandera_automatica = QPushButton('Activar control automático')
        self.boton_bandera_automatica.setObjectName('botonAutomatico')
        self.boton_bandera_automatica.setCursor(Qt.CursorShape.PointingHandCursor)
        lb.addWidget(self.boton_bandera_automatica)
        nota = QLabel('En automático, el viento determina la bandera. En manual, '
                      'se respeta la decisión del socorrista salvo que el viento '
                      'exija una bandera más restrictiva.')
        nota.setObjectName('notaPie')
        nota.setWordWrap(True)
        lb.addWidget(nota)
        lb.addStretch()

        tarjeta_tabla = QFrame()
        tarjeta_tabla.setObjectName('tarjeta')
        lt = QVBoxLayout(tarjeta_tabla)
        lt.setContentsMargins(22, 20, 22, 22)
        titulo_tabla = QLabel('Alertas de hoy')
        titulo_tabla.setObjectName('tituloTarjeta')
        lt.addWidget(titulo_tabla)
        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(['Hora', 'Alerta', 'Nivel', 'Origen'])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setMinimumHeight(280)
        lt.addWidget(self.tabla)

        self.tarjeta_bandera = tarjeta_bandera
        self.tarjeta_tabla = tarjeta_tabla
        self.fila_tarjetas.addWidget(tarjeta_bandera, 2)
        self.fila_tarjetas.addWidget(tarjeta_tabla, 3)
        layout.addLayout(self.fila_tarjetas)
        layout.addStretch()
        scroll.setWidget(contenedor)
        principal.addWidget(scroll)
        self.actualizar_modo_bandera('AUTOMATICO', None)

    def seleccionar_bandera(self, clave):
        self.bandera_seleccionada = clave
        for nombre, boton in self.botones_bandera.items():
            boton.setChecked(nombre == clave)

    def actualizar_bandera(self, bandera):
        for nombre, boton in self.botones_bandera.items():
            texto = nombre.capitalize()
            boton.setText(f'{texto}\nActiva' if nombre == bandera else texto)

    def actualizar_modo_bandera(self, modo, bandera_manual=None):
        manual = str(modo).upper() == 'MANUAL'
        if manual:
            self.indicador_modo_bandera.setText('👨‍🚒 Modo MANUAL')
            self.indicador_modo_bandera.setStyleSheet(
                'background:#FFF4DD;color:#8A5A12;border-radius:10px;'
                'padding:12px;font-size:14px;font-weight:bold;')
            self.detalle_modo_bandera.setText(
                f'Bandera elegida por el socorrista: {bandera_manual or "-"}. '
                'El sistema solo puede elevar el nivel de peligro.')
        else:
            self.indicador_modo_bandera.setText('🤖 Modo AUTOMÁTICO')
            self.indicador_modo_bandera.setStyleSheet(
                'background:#E3F5ED;color:#237A57;border-radius:10px;'
                'padding:12px;font-size:14px;font-weight:bold;')
            self.detalle_modo_bandera.setText('La bandera se determina según el viento.')
        self.boton_bandera_automatica.setEnabled(manual)

    def actualizar_alertas(self, alertas):
        self.subtitulo.setText(f'Hoy · {len(alertas)} alertas')
        self.tabla.setRowCount(len(alertas))
        for fila, alerta in enumerate(reversed(alertas)):
            datos = [
                str(alerta.get('hora', ''))[11:16],
                str(alerta.get('descripcion', '')),
                str(alerta.get('nivel', '')).capitalize(),
                ORIGENES.get(alerta.get('origen'), str(alerta.get('origen', '')))
            ]
            for columna, texto in enumerate(datos):
                self.tabla.setItem(fila, columna, QTableWidgetItem(texto))

    def limpiar(self):
        self.motivo.clear()
        self.bandera_seleccionada = None
        for boton in self.botones_bandera.values():
            boton.setChecked(False)
