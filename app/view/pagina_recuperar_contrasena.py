from pathlib import Path
from datetime import datetime, timedelta, timezone
import re
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QStackedWidget,
    QProgressBar,
    QSizePolicy,
    QGraphicsOpacityEffect
)

from PyQt6.QtCore import (
    Qt,
    QTimer,
    pyqtSignal,
    QPropertyAnimation,
    QEasingCurve,
    QEvent
)

from PyQt6.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QIntValidator
)

from app.controller.recuperacion_controller import (
    RecuperacionController
)


class PaginaRecuperarContrasena(QWidget):

    volver_login = pyqtSignal()
    recuperacion_completada = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.setObjectName("paginaRecuperacion")

        # CONTROLADOR
        self.controller = RecuperacionController()

        # DATOS DE RECUPERACIÓN
        self.correo_actual = ""
        self.fecha_caducidad = None

        # RECURSOS
        ruta_assets = (
            Path(__file__).resolve().parents[2]
            / "assets"
        )

        self.fondo = QPixmap(
            str(ruta_assets / "playa_fondo.jpg")
        )

        self.imagen_logo = QPixmap(
            str(ruta_assets / "logo.png")
        )

        # TEMPORIZADOR
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(
            self.actualizar_contador
        )

        # ANIMACIÓN
        self.animacion = None

        # INTERFAZ
        self.crear_interfaz()
        self.configurar_estilos()

        # AJUSTE INICIAL
        QTimer.singleShot(
            0,
            self.actualizar_tamano_panel
        )

    # ==================================================
    # INTERFAZ PRINCIPAL
    # ==================================================

    def crear_interfaz(self):

        layout_principal = QVBoxLayout(self)

        layout_principal.setContentsMargins(
            15, 15, 15, 15
        )

        layout_principal.setSpacing(0)

        # ÁREA DESPLAZABLE
        self.scroll = QScrollArea()

        self.scroll.setObjectName(
            "scrollRecuperacion"
        )

        self.scroll.setWidgetResizable(True)

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll.setAutoFillBackground(False)

        self.scroll.viewport().setAutoFillBackground(
            False
        )

        # CONTENEDOR
        self.contenedor = QWidget()

        self.contenedor.setObjectName(
            "contenedorRecuperacion"
        )

        self.contenedor.setAutoFillBackground(False)

        layout_contenedor = QVBoxLayout(
            self.contenedor
        )

        layout_contenedor.setContentsMargins(
            15, 20, 15, 20
        )

        layout_contenedor.setSpacing(0)

        layout_contenedor.addStretch(1)

        # PANEL CENTRAL
        self.panel = QFrame()

        self.panel.setObjectName(
            "panelRecuperacion"
        )

        self.panel.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.panel.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Maximum
        )

        layout_panel = QVBoxLayout(self.panel)

        layout_panel.setContentsMargins(
            35, 30, 35, 30
        )

        layout_panel.setSpacing(14)

        # LOGO
        self.logo = QLabel()

        self.logo.setObjectName(
            "logoRecuperacion"
        )

        self.logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.logo.setFixedHeight(75)

        if not self.imagen_logo.isNull():

            self.logo.setPixmap(
                self.imagen_logo.scaled(
                    70,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        layout_panel.addWidget(self.logo)

        # TÍTULO
        self.titulo = QLabel(
            "Recuperar contraseña"
        )

        self.titulo.setObjectName(
            "tituloRecuperacion"
        )

        self.titulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.titulo.setWordWrap(True)

        layout_panel.addWidget(self.titulo)

        # SUBTÍTULO
        self.subtitulo = QLabel(
            "Recupera el acceso a tu cuenta "
            "de Ágora Hábitat"
        )

        self.subtitulo.setObjectName(
            "subtituloRecuperacion"
        )

        self.subtitulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.subtitulo.setWordWrap(True)

        layout_panel.addWidget(self.subtitulo)

        layout_panel.addSpacing(8)

        # INDICADOR DE PASO
        self.label_paso = QLabel(
            "PASO 1 DE 3"
        )

        self.label_paso.setObjectName(
            "labelPasoRecuperacion"
        )

        layout_panel.addWidget(self.label_paso)

        # PROGRESO
        self.progreso = QProgressBar()

        self.progreso.setObjectName(
            "progresoRecuperacion"
        )

        self.progreso.setRange(0, 100)
        self.progreso.setValue(33)
        self.progreso.setTextVisible(False)
        self.progreso.setFixedHeight(9)

        self.progreso.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        layout_panel.addWidget(self.progreso)

        layout_panel.addSpacing(8)

        # PÁGINAS INTERNAS
        self.paginas = QStackedWidget()

        self.paginas.setObjectName(
            "paginasRecuperacion"
        )

        self.paginas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum
        )

        self.crear_pagina_correo()
        self.crear_pagina_codigo()
        self.crear_pagina_contrasena()

        layout_panel.addWidget(self.paginas)

        # MENSAJES
        self.estado = QLabel("")

        self.estado.setObjectName(
            "estadoRecuperacion"
        )

        self.estado.setWordWrap(True)

        self.estado.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.estado.hide()

        layout_panel.addWidget(self.estado)

        # VOLVER
        self.boton_volver = QPushButton(
            "← Volver al inicio de sesión"
        )

        self.boton_volver.setObjectName(
            "botonSecundarioRecuperacion"
        )

        self.boton_volver.setMinimumHeight(38)

        self.boton_volver.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.boton_volver.clicked.connect(
            self.volver
        )

        layout_panel.addWidget(
            self.boton_volver
        )

        # AÑADIR PANEL CENTRADO
        layout_contenedor.addWidget(
            self.panel,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        layout_contenedor.addStretch(1)

        self.scroll.setWidget(
            self.contenedor
        )

        layout_principal.addWidget(
            self.scroll
        )

        # Ajustar altura de la página activa
        self.ajustar_altura_formulario()

    # ==================================================
    # PASO 1: CORREO
    # ==================================================

    def crear_pagina_correo(self):

        pagina = QWidget()
        pagina.setObjectName("pasoRecuperacion")

        layout = QVBoxLayout(pagina)

        layout.setContentsMargins(
            0, 10, 0, 10
        )

        layout.setSpacing(15)

        descripcion = QLabel(
            "Introduce el correo electrónico asociado "
            "a tu cuenta. Te enviaremos un código "
            "para verificar tu identidad."
        )

        descripcion.setObjectName(
            "descripcionPaso"
        )

        descripcion.setWordWrap(True)

        layout.addWidget(descripcion)

        # CORREO
        self.correo = QLineEdit()

        self.correo.setObjectName(
            "campoRecuperacion"
        )

        self.correo.setPlaceholderText(
            "Correo electrónico"
        )

        self.correo.setMinimumHeight(48)

        layout.addWidget(self.correo)

        # ENVIAR
        self.boton_enviar = QPushButton(
            "Enviar código de verificación"
        )

        self.boton_enviar.setObjectName(
            "botonPrincipalRecuperacion"
        )

        self.boton_enviar.setMinimumHeight(48)

        self.boton_enviar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.boton_enviar.clicked.connect(
            self.solicitar_codigo
        )

        self.correo.returnPressed.connect(
            self.boton_enviar.click
        )

        layout.addWidget(self.boton_enviar)

        self.paginas.addWidget(pagina)

    # ==================================================
    # PASO 2: VERIFICACIÓN
    # ==================================================

    def crear_pagina_codigo(self):

        pagina = QWidget()
        pagina.setObjectName("pasoRecuperacion")

        layout = QVBoxLayout(pagina)

        layout.setContentsMargins(
            0, 10, 0, 10
        )

        layout.setSpacing(15)

        descripcion = QLabel(
            "Introduce el código de seis dígitos "
            "que hemos enviado a tu correo."
        )

        descripcion.setObjectName(
            "descripcionPaso"
        )

        descripcion.setWordWrap(True)

        descripcion.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(descripcion)

        # CASILLAS
        fila_codigo = QHBoxLayout()

        fila_codigo.setSpacing(8)

        self.casillas = []

        for i in range(6):

            campo = QLineEdit()

            campo.setObjectName(
                "casillaCodigo"
            )

            campo.setMaxLength(1)

            campo.setValidator(
                QIntValidator(0, 9, campo)
            )

            campo.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            campo.setMinimumHeight(50)

            campo.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )

            campo.textChanged.connect(
                lambda texto, indice=i:
                self.avanzar_codigo(
                    indice,
                    texto
                )
            )

            self.casillas.append(campo)

            fila_codigo.addWidget(campo)

        layout.addLayout(fila_codigo)

        # CUENTA ATRÁS
        self.label_tiempo = QLabel(
            "El código caduca en:"
        )

        self.label_tiempo.setObjectName(
            "descripcionPaso"
        )

        self.label_tiempo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.label_tiempo)

        self.contador = QLabel("10:00")

        self.contador.setObjectName(
            "contadorRecuperacion"
        )

        self.contador.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.contador)

        # VERIFICAR
        self.boton_verificar = QPushButton(
            "Verificar código"
        )

        self.boton_verificar.setObjectName(
            "botonPrincipalRecuperacion"
        )

        self.boton_verificar.setMinimumHeight(48)

        self.boton_verificar.clicked.connect(
            self.verificar_codigo
        )

        layout.addWidget(self.boton_verificar)

        # REENVIAR
        self.boton_reenviar = QPushButton(
            "Solicitar otro código"
        )

        self.boton_reenviar.setObjectName(
            "botonSecundarioRecuperacion"
        )

        self.boton_reenviar.clicked.connect(
            self.reenviar_codigo
        )

        layout.addWidget(self.boton_reenviar)

        self.paginas.addWidget(pagina)

    # ==================================================
    # PASO 3: NUEVA CONTRASEÑA
    # ==================================================

    def crear_pagina_contrasena(self):

        pagina = QWidget()
        pagina.setObjectName("pasoRecuperacion")

        layout = QVBoxLayout(pagina)

        layout.setContentsMargins(
            0, 10, 0, 10
        )

        layout.setSpacing(15)

        descripcion = QLabel(
            "Establece una nueva contraseña "
            "para recuperar tu cuenta."
        )

        descripcion.setObjectName(
            "descripcionPaso"
        )

        descripcion.setWordWrap(True)

        layout.addWidget(descripcion)

        # CONTRASEÑA
        self.nueva = QLineEdit()

        self.nueva.setObjectName(
            "campoRecuperacion"
        )

        self.nueva.setPlaceholderText(
            "Nueva contraseña"
        )

        self.nueva.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.nueva.setMinimumHeight(48)

        layout.addWidget(self.nueva)

        # CONFIRMAR
        self.repetir = QLineEdit()

        self.repetir.setObjectName(
            "campoRecuperacion"
        )

        self.repetir.setPlaceholderText(
            "Confirmar nueva contraseña"
        )

        self.repetir.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.repetir.setMinimumHeight(48)

        layout.addWidget(self.repetir)

        # SEGURIDAD
        self.seguridad = QLabel(
            "Introduce una contraseña"
        )

        self.seguridad.setObjectName(
            "seguridadRecuperacion"
        )

        layout.addWidget(self.seguridad)

        self.barra_seguridad = QProgressBar()

        self.barra_seguridad.setObjectName(
            "barraSeguridad"
        )

        self.barra_seguridad.setRange(0, 100)
        self.barra_seguridad.setValue(0)
        self.barra_seguridad.setTextVisible(False)
        self.barra_seguridad.setFixedHeight(8)

        layout.addWidget(self.barra_seguridad)

        self.nueva.textChanged.connect(
            self.actualizar_seguridad
        )

        # GUARDAR
        self.boton_guardar = QPushButton(
            "Restablecer contraseña"
        )

        self.boton_guardar.setObjectName(
            "botonPrincipalRecuperacion"
        )

        self.boton_guardar.setMinimumHeight(48)

        self.boton_guardar.clicked.connect(
            self.restablecer
        )

        layout.addWidget(self.boton_guardar)

        self.paginas.addWidget(pagina)

    # ==================================================
    # AJUSTAR ALTURA DEL FORMULARIO
    # ==================================================

    def ajustar_altura_formulario(self):

        pagina_actual = self.paginas.currentWidget()

        if pagina_actual is None:
            return

        pagina_actual.layout().activate()

        altura = pagina_actual.sizeHint().height()

        self.paginas.setFixedHeight(
            max(altura, 180)
        )

        self.panel.updateGeometry()

        self.contenedor.layout().activate()

    # ==================================================
    # SOLICITAR CÓDIGO
    # ==================================================

    def solicitar_codigo(self):

        correo = self.correo.text().strip()
        # COMPROBAR FORMATO DEL CORREO

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            correo
        ):

            self.mostrar_estado(
                "Introduce una dirección de correo electrónico válida.",
                False
            )

            return

        if not correo:

            self.mostrar_estado(
                "Introduce tu correo electrónico.",
                False
            )

            return

        self.boton_enviar.setEnabled(False)

        try:

            resultado = self.controller.solicitar_codigo(
                correo
            )

        finally:

            self.boton_enviar.setEnabled(True)

        if resultado == "CORREO_VACIO":

            self.mostrar_estado(
                "Introduce tu correo electrónico.",
                False
            )

            return

        if resultado == "ERROR_ENVIO":

            self.mostrar_estado(
                "No se ha podido enviar el código.",
                False
            )

            return

        self.correo_actual = correo

        # LIMPIAR CASILLAS
        for campo in self.casillas:
            campo.clear()

        # REINICIAR CUENTA ATRÁS
        self.fecha_caducidad = (
            datetime.now(timezone.utc)
            + timedelta(minutes=10)
        )

        self.timer.start()

        self.actualizar_contador()

        self.cambiar_paso(1)

        self.mostrar_estado(
            "Si el correo está registrado, "
            "recibirás un código de verificación.",
            True
        )

    # ==================================================
    # CASILLAS
    # ==================================================

    def avanzar_codigo(self, indice, texto):

        if texto and indice < 5:

            self.casillas[
                indice + 1
            ].setFocus()

    def obtener_codigo(self):

        return "".join(
            campo.text()
            for campo in self.casillas
        )

    # ==================================================
    # VERIFICAR CÓDIGO
    # ==================================================

    def verificar_codigo(self):

        codigo = self.obtener_codigo()

        if len(codigo) != 6:

            self.mostrar_estado(
                "Introduce los seis dígitos.",
                False
            )

            return

        if (
            self.fecha_caducidad is None
            or datetime.now(timezone.utc)
            >= self.fecha_caducidad
        ):

            self.mostrar_estado(
                "El código ha caducado. "
                "Solicita uno nuevo.",
                False
            )

            return

        # La validación definitiva se realiza
        # al restablecer la contraseña.
        self.cambiar_paso(2)

    # ==================================================
    # REENVIAR
    # ==================================================

    def reenviar_codigo(self):

        self.timer.stop()

        self.correo.setText(
            self.correo_actual
        )

        self.cambiar_paso(0)

        self.mostrar_estado(
            "Solicita un nuevo código.",
            True
        )

    # ==================================================
    # RESTABLECER CONTRASEÑA
    # ==================================================

    def restablecer(self):

        resultado = self.controller.cambiar_contrasena(
            self.correo_actual,
            self.obtener_codigo(),
            self.nueva.text(),
            self.repetir.text()
        )

        if resultado == "CONTRASENA_ACTUALIZADA":

            self.timer.stop()

            self.volver()

            self.recuperacion_completada.emit()

            return

        mensajes = {
            "CODIGO_INVALIDO":
                "El código introducido no es válido.",

            "CODIGO_CADUCADO":
                "El código ha caducado.",

            "MAX_INTENTOS":
                "Has superado los intentos permitidos.",

            "CONTRASENA_CORTA":
                "La contraseña debe tener al menos 8 caracteres.",

            "CONTRASENAS_NO_COINCIDEN":
                "Las contraseñas no coinciden."
        }

        self.mostrar_estado(
            mensajes.get(
                resultado,
                "No se ha podido cambiar la contraseña."
            ),
            False
        )

    # ==================================================
    # SEGURIDAD DE CONTRASEÑA
    # ==================================================

    def actualizar_seguridad(self, texto):

        if not texto:

            self.seguridad.setText(
                "Introduce una contraseña"
            )

            self.barra_seguridad.setValue(0)

            return

        puntos = 0

        if len(texto) >= 8:
            puntos += 25

        if len(texto) >= 12:
            puntos += 25

        if any(c.isupper() for c in texto):
            puntos += 15

        if any(c.isdigit() for c in texto):
            puntos += 15

        if any(not c.isalnum() for c in texto):
            puntos += 20

        self.barra_seguridad.setValue(puntos)

        if puntos < 40:

            self.seguridad.setText(
                "Seguridad: baja"
            )

            color = "#C84C4C"

        elif puntos < 75:

            self.seguridad.setText(
                "Seguridad: media"
            )

            color = "#E3A33D"

        else:

            self.seguridad.setText(
                "Seguridad: alta"
            )

            color = "#2FB8B0"

        self.barra_seguridad.setStyleSheet(f"""
            QProgressBar#barraSeguridad {{
                background-color: #E7F3F8;
                border: none;
                border-radius: 4px;
            }}

            QProgressBar#barraSeguridad::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)

    # ==================================================
    # CUENTA ATRÁS
    # ==================================================

    def actualizar_contador(self):

        if self.fecha_caducidad is None:
            return

        segundos = max(
            0,
            int(
                (
                    self.fecha_caducidad
                    - datetime.now(timezone.utc)
                ).total_seconds()
            )
        )

        minutos, resto = divmod(
            segundos, 60
        )

        self.contador.setText(
            f"{minutos:02d}:{resto:02d}"
        )

        if segundos == 0:

            self.timer.stop()

            self.boton_verificar.setEnabled(False)

            self.mostrar_estado(
                "El código ha caducado. "
                "Solicita uno nuevo.",
                False
            )

        else:

            self.boton_verificar.setEnabled(True)

    # ==================================================
    # CAMBIAR DE PASO
    # ==================================================

    def cambiar_paso(self, indice):

        self.paginas.setCurrentIndex(indice)

        self.label_paso.setText(
            f"PASO {indice + 1} DE 3"
        )

        self.progreso.setValue(
            [33, 66, 100][indice]
        )

        self.estado.clear()
        self.estado.hide()

        self.ajustar_altura_formulario()

        self.animar_paso()

        if indice == 1:
            self.casillas[0].setFocus()

        elif indice == 2:
            self.nueva.setFocus()

    # ==================================================
    # ANIMACIÓN SUAVE
    # ==================================================

    def animar_paso(self):

        pagina = self.paginas.currentWidget()

        if pagina is None:
            return

        efecto = QGraphicsOpacityEffect(pagina)

        pagina.setGraphicsEffect(efecto)

        self.animacion = QPropertyAnimation(
            efecto,
            b"opacity",
            self
        )

        self.animacion.setDuration(250)

        self.animacion.setStartValue(0.0)
        self.animacion.setEndValue(1.0)

        self.animacion.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

        self.animacion.start()

    # ==================================================
    # MENSAJES
    # ==================================================

    def mostrar_estado(self, mensaje, correcto):

        color = (
            "#237A57"
            if correcto
            else "#A93838"
        )

        fondo = (
            "#E3F5ED"
            if correcto
            else "#FCE8E6"
        )

        self.estado.setStyleSheet(f"""
            QLabel#estadoRecuperacion {{
                color: {color};
                background-color: {fondo};
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }}
        """)

        self.estado.setText(mensaje)
        self.estado.show()

        self.panel.updateGeometry()

    # ==================================================
    # VOLVER
    # ==================================================

    def volver(self):

        self.timer.stop()

        self.correo_actual = ""
        self.fecha_caducidad = None

        self.correo.clear()
        self.nueva.clear()
        self.repetir.clear()

        for campo in self.casillas:
            campo.clear()

        self.cambiar_paso(0)

        self.volver_login.emit()

    # ==================================================
    # RESPONSIVE
    # ==================================================

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.actualizar_tamano_panel()

    def actualizar_tamano_panel(self):

        if not hasattr(self, "scroll"):
            return

        ancho = self.scroll.viewport().width()

        if ancho <= 0:
            return

        # ANCHO MÁXIMO DE 650 PX
        nuevo_ancho = min(
            650,
            max(260, ancho - 40)
        )

        self.panel.setFixedWidth(nuevo_ancho)

        # MÁRGENES RESPONSIVE
        if ancho < 550:

            self.panel.layout().setContentsMargins(
                18, 25, 18, 25
            )

        else:

            self.panel.layout().setContentsMargins(
                35, 30, 35, 30
            )

        self.ajustar_altura_formulario()

    # ==================================================
    # FONDO DE PLAYA
    # ==================================================

    def paintEvent(self, event):

        painter = QPainter(self)

        if not self.fondo.isNull():

            imagen = self.fondo.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = (
                self.width() - imagen.width()
            ) // 2

            y = (
                self.height() - imagen.height()
            ) // 2

            painter.drawPixmap(
                x,
                y,
                imagen
            )

        else:

            painter.fillRect(
                self.rect(),
                QColor("#DCEEF2")
            )

        painter.end()

    # ==================================================
    # ESTILOS
    # ==================================================

    def configurar_estilos(self):

        self.setStyleSheet("""

            QWidget#paginaRecuperacion {
                background: transparent;
            }

            QScrollArea#scrollRecuperacion {
                background: transparent;
                border: none;
            }

            QWidget#contenedorRecuperacion {
                background: transparent;
            }

            QWidget#pasoRecuperacion {
                background: transparent;
            }

            QStackedWidget#paginasRecuperacion {
                background: transparent;
                border: none;
            }

            QFrame#panelRecuperacion {
                background-color: #FFFFFF;
                border: 1px solid #E5DDD0;
                border-radius: 24px;
            }

            QLabel#logoRecuperacion {
                background: transparent;
            }

            QLabel#tituloRecuperacion {
                color: #0B2A43;
                font-size: 26px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#subtituloRecuperacion {
                color: #607D8B;
                font-size: 13px;
                background: transparent;
            }

            QLabel#labelPasoRecuperacion {
                color: #08769B;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#descripcionPaso {
                color: #31566A;
                font-size: 14px;
                background: transparent;
            }

            QLabel#contadorRecuperacion {
                color: #08769B;
                font-size: 28px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#seguridadRecuperacion {
                color: #607D8B;
                font-size: 13px;
                background: transparent;
            }

            QLineEdit#campoRecuperacion {
                background-color: #FFFFFF;
                color: #0B2A43;
                border: 1px solid #D8D2C7;
                border-radius: 9px;
                padding: 10px 12px;
                font-size: 14px;
            }

            QLineEdit#campoRecuperacion:focus {
                border: 2px solid #08769B;
            }

            QLineEdit#casillaCodigo {
                background-color: #FFFFFF;
                color: #0B2A43;
                border: 1px solid #D7E2E8;
                border-radius: 9px;
                font-size: 21px;
                font-weight: bold;
                padding: 3px;
            }

            QLineEdit#casillaCodigo:focus {
                border: 2px solid #08769B;
            }

            QPushButton#botonPrincipalRecuperacion {
                background-color: #08769B;
                color: #FFFFFF;
                border: 1px solid #08769B;
                border-radius: 11px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#botonPrincipalRecuperacion:hover {
                background-color: #065F7D;
            }

            QPushButton#botonPrincipalRecuperacion:disabled {
                background-color: #AABDC5;
                border-color: #AABDC5;
            }

            QPushButton#botonSecundarioRecuperacion {
                background: transparent;
                color: #08769B;
                border: none;
                padding: 8px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton#botonSecundarioRecuperacion:hover {
                color: #065F7D;
                text-decoration: underline;
            }

            QProgressBar#progresoRecuperacion {
                background-color: #E7F3F8;
                border: none;
                border-radius: 4px;
            }

            QProgressBar#progresoRecuperacion::chunk {
                background-color: #2FB8B0;
                border-radius: 4px;
            }

            QProgressBar#barraSeguridad {
                background-color: #E7F3F8;
                border: none;
                border-radius: 4px;
            }

            QProgressBar#barraSeguridad::chunk {
                background-color: #2FB8B0;
                border-radius: 4px;
            }

        """)