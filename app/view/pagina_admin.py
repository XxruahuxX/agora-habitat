from datetime import datetime
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,
    QGridLayout,QFrame,QScrollArea,QProgressBar,QSizePolicy)
from app.view.mapa_playa import MapaPlaya
from app.view.bandera_animada import BanderaAnimada
from app.view.pagina_usuario import IconoFarola
from app.view.hexagono_admin import HexagonoAdmin

COLORES={'VERDE':'#16804A','AMARILLA':'#9A6700','ROJA':'#C62828'}

class TarjetaKpi(QFrame):
    def __init__(self,titulo):
        super().__init__();self.setObjectName('metrica')
        l=QVBoxLayout(self);l.setContentsMargins(18,13,18,13)
        e=QLabel(titulo);e.setObjectName('etiqueta');l.addWidget(e)
        self.valor=QLabel('0');self.valor.setObjectName('valor');l.addWidget(self.valor)
        self.detalle=QLabel('');self.detalle.setObjectName('nota');l.addWidget(self.detalle)
        self.pastilla=QLabel('');self.pastilla.hide();l.addWidget(self.pastilla)
    def poner(self,valor,detalle=''):
        self.valor.setText(str(valor));self.detalle.setText(detalle)
    def poner_pastilla(self,texto,tono):
        color={'verde':'#16804A','ambar':'#9A6700','rojo':'#C62828'}.get(tono,'#08769B')
        self.pastilla.setText(texto);self.pastilla.setStyleSheet(f'color:{color};font-weight:bold;');self.pastilla.show()

class PaginaAdmin(QWidget):
    def __init__(self):
        super().__init__();self.setObjectName('paginaAdmin')
        self.setStyleSheet('''
          QWidget#paginaAdmin,QWidget#contenedorAdmin{background:#FBF8F1;}
          QScrollArea{border:0;background:#FBF8F1;}
          QLabel{background:transparent;color:#0B2A43;}
          QLabel#titulo{color:#0B2A43;font-size:28px;font-weight:800;}
          QLabel#nota,QLabel#etiqueta{color:#607D8B;font-size:13px;}
          QLabel#valor{color:#0B2A43;font-size:25px;font-weight:bold;}
          QLabel#seccion{color:#0B2A43;font-size:19px;font-weight:bold;}
          QFrame#metrica,QFrame#panel{background:white;border:1px solid #E0E9E9;border-radius:16px;}
          QFrame#bloque{background:#F0F7F9;border:1px solid #D7E9EE;border-radius:11px;}
          QPushButton{background:#087F80;color:white;border:0;border-radius:10px;padding:10px;}
        ''')
        root=QVBoxLayout(self);root.setContentsMargins(0,0,0,0)
        scroll=QScrollArea();scroll.setWidgetResizable(True)
        body=QWidget();body.setObjectName('contenedorAdmin')
        l=QVBoxLayout(body);l.setContentsMargins(24,24,24,30);l.setSpacing(18)
        cab=QHBoxLayout();textos=QVBoxLayout()
        self.titulo=QLabel('Panel de administración');self.titulo.setObjectName('titulo')
        self.subtitulo=QLabel('Supervisión general de Ágora Hábitat');self.subtitulo.setObjectName('nota')
        textos.addWidget(self.titulo);textos.addWidget(self.subtitulo);cab.addLayout(textos);cab.addStretch()
        estado=QLabel('● Datos en tiempo real');estado.setStyleSheet('color:#237A57;background:#E3F5ED;border-radius:10px;padding:9px;')
        cab.addWidget(estado,alignment=Qt.AlignmentFlag.AlignTop);l.addLayout(cab)
        metricas=QGridLayout();metricas.setSpacing(12)
        self.kpi_ocupacion=TarjetaKpi('AFORO ACTUAL')
        self.kpi_bandera=TarjetaKpi('BANDERA')
        self.kpi_sombrillas=TarjetaKpi('SOMBRILLAS ABIERTAS')
        self.kpi_aparcamiento=TarjetaKpi('PLAZAS OCUPADAS')
        self.kpi_usuarios=TarjetaKpi('USUARIOS')
        for i,k in enumerate((self.kpi_ocupacion,self.kpi_bandera,self.kpi_sombrillas,self.kpi_aparcamiento,self.kpi_usuarios)):
            metricas.addWidget(k,i//5,i%5)
        l.addLayout(metricas)
        seccion=QLabel('Resumen de supervisión');seccion.setObjectName('seccion');l.addWidget(seccion)
        self.grid_paneles=QGridLayout()
        self.grid_paneles.setHorizontalSpacing(20)
        self.grid_paneles.setVerticalSpacing(15)
        self.grid_paneles.setColumnStretch(0,1)
        self.grid_paneles.setColumnStretch(1,1)
        izquierda=QVBoxLayout();izquierda.setSpacing(14)
        panel,lc=self._panel('Estado de la playa')
        self.bandera_visual = BanderaAnimada()
        lc.addWidget(self.bandera_visual, alignment=Qt.AlignmentFlag.AlignCenter)
        self.estado_resumen=QLabel('Esperando datos')
        self.estado_resumen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.estado_resumen.setStyleSheet('background:#E7F3F8;color:#0B2A43;border-radius:9px;padding:10px;font-weight:bold;')
        lc.addWidget(self.estado_resumen)

        self.barra_ocupacion=QProgressBar();self.barra_ocupacion.setRange(0,100)
        self.barra_ocupacion.setStyleSheet('QProgressBar{background:#E7F3F8;border:0;border-radius:7px;height:12px;}QProgressBar::chunk{background:#087F80;border-radius:7px;}')
        lc.addWidget(self.barra_ocupacion);izquierda.addWidget(panel)
        panel,ls=self._panel('Sensores y farolas')
        bloque_viento=QFrame();bloque_viento.setObjectName('bloque')
        lv=QVBoxLayout(bloque_viento);lv.setSpacing(7)
        titulo_viento=QLabel('VIENTO');titulo_viento.setStyleSheet('color:#087F80;font-size:12px;font-weight:bold;')
        lv.addWidget(titulo_viento)
        self.max_viento=QLabel('-');self.media_viento=QLabel('-');self.umbral_viento=QLabel('-')
        for titulo,valor in [('Máximo',self.max_viento),('Media',self.media_viento),('Umbral',self.umbral_viento)]:
            linea=QHBoxLayout();linea.addWidget(QLabel(titulo));linea.addStretch();linea.addWidget(valor);lv.addLayout(linea)
        self.barra_viento=QProgressBar();self.barra_viento.setRange(0,100)
        self.barra_viento.setTextVisible(False)
        self.barra_viento.setFixedHeight(10)
        self.barra_viento.setStyleSheet('QProgressBar{background:#DFEBEF;border:0;border-radius:5px;}QProgressBar::chunk{background:#087F80;border-radius:5px;}')
        lv.addWidget(self.barra_viento)
        ls.addWidget(bloque_viento)
        bloque_luz=QFrame();bloque_luz.setObjectName('bloque')
        ll=QHBoxLayout(bloque_luz)
        datos_luz=QVBoxLayout()
        titulo_luz=QLabel('ILUMINACIÓN');titulo_luz.setStyleSheet('color:#087F80;font-size:12px;font-weight:bold;')
        self.media_luz=QLabel('-');self.estado_farolas=QLabel('Estado: -')
        datos_luz.addWidget(titulo_luz);datos_luz.addWidget(self.media_luz);datos_luz.addWidget(self.estado_farolas)
        ll.addLayout(datos_luz,1)
        self.icono_farola=IconoFarola()
        ll.addWidget(self.icono_farola,alignment=Qt.AlignmentFlag.AlignCenter)
        ls.addWidget(bloque_luz)
        izquierda.addWidget(panel)
        panel,la=self._panel('Últimas alertas')
        self.lista_alertas=QVBoxLayout();la.addLayout(self.lista_alertas)
        self.alertas=QLabel('0 alertas')
        self.alertas.setObjectName('nota')
        la.addWidget(self.alertas)
        izquierda.addWidget(panel)

        panel,lr=self._panel('Reservas activas')
        self.valores_reserva={}
        for clave,texto in [('ACCESO','Acceso'),('SOMBRILLA','Sombrillas'),('APARCAMIENTO','Aparcamiento')]:
            linea=QHBoxLayout();linea.addWidget(QLabel(texto));linea.addStretch()
            valor=QLabel('0');self.valores_reserva[clave]=valor;linea.addWidget(valor);lr.addLayout(linea)
        self.reservas=QLabel('0 reservas totales')
        self.reservas.setObjectName('nota')
        lr.addWidget(self.reservas)
        izquierda.addWidget(panel)

        self.grid_paneles.addLayout(izquierda,0,0)
        self.zona_hexagono=QFrame()
        self.zona_hexagono.setObjectName('zonaHexagono')
        self.zona_hexagono.setMinimumWidth(0)
        layout_mapa=QVBoxLayout(self.zona_hexagono)
        layout_mapa.setContentsMargins(0,0,0,0)
        layout_mapa.setSpacing(10)
        self.mapa_playa=MapaPlaya('ADMINISTRADOR')
        layout_mapa.addWidget(self.mapa_playa)
        self.grid_paneles.addWidget(self.zona_hexagono,0,1)
        l.addLayout(self.grid_paneles)

        # Acceso rápido a las secciones del administrador (hexágono interactivo)
        titulo_acceso=QLabel('Acceso rápido a las secciones');titulo_acceso.setObjectName('seccion');l.addWidget(titulo_acceso)
        self.hexagono=HexagonoAdmin()
        l.addWidget(self.hexagono,alignment=Qt.AlignmentFlag.AlignCenter)

        l.addStretch()
        scroll.setWidget(body);root.addWidget(scroll)
        # Compatibilidad con las conexiones existentes; la navegación definitiva va en BarraLateral.
        self.boton_gestion_usuarios=QPushButton('Gestionar usuarios',self);self.boton_gestion_usuarios.hide()
        self.boton_gestion_personal=QPushButton('Nuevo personal',self);self.boton_gestion_personal.hide()
        self.boton_historico=QPushButton('Histórico',self);self.boton_historico.hide()

    def _panel(self,titulo):
        panel=QFrame();panel.setObjectName('panel');caja=QVBoxLayout(panel)
        e=QLabel(titulo);e.setObjectName('seccion');caja.addWidget(e)
        return panel,caja

    def actualizar_usuario(self,usuario):
        self.titulo.setText(f'Bienvenido, {usuario.get("nombre","Administrador")}')

    def actualizar_estadisticas(self,usuarios,reservas,alertas,max_viento,media_viento,media_luz,estado_farolas):
        self.kpi_usuarios.poner(usuarios,'registrados')
        self.reservas.setText(f'{reservas} reservas totales')
        self.max_viento.setText(f'{max_viento} km/h');self.media_viento.setText(f'{media_viento} km/h')
        self.media_luz.setText(f'{media_luz} lux')
        encendidas = str(estado_farolas).upper() == 'ENCENDIDAS'
        self.estado_farolas.setText('Estado: ENCENDIDAS' if encendidas else 'Estado: APAGADAS')
        self.estado_farolas.setStyleSheet('color:#16804A;font-weight:bold;' if encendidas else 'color:#607D8B;font-weight:bold;')
        self.icono_farola.cambiar_estado(encendidas)
        try:
            media=float(media_viento);umbral=float(self.umbral_viento.text().split()[0])
            self.barra_viento.setValue(min(100,max(0,round(media/umbral*100))) if umbral>0 else 0)
        except (ValueError,TypeError,ZeroDivisionError):
            self.barra_viento.setValue(0)

        self.mapa_playa.actualizar_datos(farolas=estado_farolas)
        self.subtitulo.setText(f'Supervisión general · actualizado a las {datetime.now():%H:%M}')

    def actualizar_resumen(self,playa,configuracion,sombrillas,plazas,reservas,alertas):
        estado=playa.get('estado',{})
        aforo=estado.get('aforo_actual',0);maximo=configuracion.get('aforo_maximo',0)
        bandera=estado.get('bandera','VERDE')
        self.kpi_ocupacion.poner(aforo,f'de {maximo} personas')
        self.kpi_bandera.poner(bandera.capitalize())
        self.kpi_bandera.valor.setStyleSheet(f'color:{COLORES.get(bandera,"#0B2A43")};')
        pct=round(100*aforo/maximo) if maximo else 0
        self.barra_ocupacion.setValue(max(0,min(100,pct)))
        self.bandera_visual.cambiar_estado(bandera)
        mensajes={'VERDE':'Baño permitido','AMARILLA':'Precaución durante el baño','ROJA':'Baño prohibido'}
        fondos={'VERDE':('#E3F5ED','#237A57'),'AMARILLA':('#FFF4DD','#8A5A12'),'ROJA':('#FCE8E6','#A93838')}
        fondo,color=fondos.get(bandera,('#E7F3F8','#0B2A43'))
        self.estado_resumen.setText(f'{mensajes.get(bandera,"Estado de la playa")} · Ocupación {pct}%')
        self.estado_resumen.setStyleSheet(f'background:{fondo};color:{color};border-radius:9px;padding:10px;font-weight:bold;')

        self.kpi_sombrillas.poner(sum(s.get('estado')!='CERRADA' for s in sombrillas),f'de {len(sombrillas)}')
        self.kpi_aparcamiento.poner(sum(p.get('estado')!='LIBRE' for p in plazas),f'de {len(plazas)}')
        self.umbral_viento.setText(f'{configuracion.get("umbral_viento_kmh","-")} km/h')
        try:
            umbral=float(configuracion['umbral_viento_kmh'])
            media=float(self.media_viento.text().split()[0])
            self.barra_viento.setValue(min(100,max(0,round(media/umbral*100))) if umbral>0 else 0)
        except (ValueError,TypeError,KeyError):
            self.barra_viento.setValue(0)

        self.mapa_playa.actualizar_datos(sombrillas=sombrillas,plazas=plazas,bandera=bandera)
        activas=[r for r in reservas if r.get('estado') in ('PENDIENTE','CONFIRMADA')]
        tonos={'ACCESO':('#E7F3F8','#08769B'),'SOMBRILLA':('#E3F5ED','#16804A'),'APARCAMIENTO':('#FFF4DD','#9A6700')}
        for clave,valor in self.valores_reserva.items():
            cantidad=sum(r.get('tipo')==clave for r in activas)
            valor.setText(str(cantidad))
            fondo,color=tonos[clave]
            valor.setStyleSheet(f'background:{fondo};color:{color};border-radius:9px;padding:7px 13px;font-weight:bold;font-size:16px;')

        self.vaciar_lista_alertas()
        self.alertas.setText(f'{len(alertas)} alertas registradas')
        for a in sorted(alertas,key=lambda x:x.get('hora',''),reverse=True)[:5]:
            self.lista_alertas.addLayout(self.crear_fila_alerta(a))
        if not alertas:self.lista_alertas.addWidget(QLabel('Sin alertas registradas'))

    def crear_fila_alerta(self, alerta):
        fila=QHBoxLayout()
        fila.setSpacing(9)
        nivel=str(alerta.get('nivel','')).upper()
        color=COLORES.get(nivel,'#607D8B')
        icono=QLabel('●')
        icono.setStyleSheet(f'color:{color};font-size:17px;')
        icono.setFixedWidth(18)
        texto=QLabel(str(alerta.get('descripcion','')))
        texto.setWordWrap(True)
        texto.setStyleSheet('color:#0B2A43;font-size:13px;')
        origen={'SENSOR':'Sensor','REGLA_AUTOMATICA':'Automática',
                'SOCORRISTA_MANUAL':'Manual'}.get(alerta.get('origen'),str(alerta.get('origen','')))
        pastilla=QLabel(origen)
        pastilla.setStyleSheet('background:#E7F3F8;color:#08769B;border-radius:8px;padding:5px;font-size:11px;')
        hora=QLabel(str(alerta.get('hora',''))[11:16])
        hora.setStyleSheet('color:#607D8B;font-size:12px;')
        fila.addWidget(icono,alignment=Qt.AlignmentFlag.AlignTop)
        fila.addWidget(texto,1)
        fila.addWidget(pastilla,alignment=Qt.AlignmentFlag.AlignTop)
        fila.addWidget(hora,alignment=Qt.AlignmentFlag.AlignTop)
        return fila

    def vaciar_lista_alertas(self):
        while self.lista_alertas.count():
            item=self.lista_alertas.takeAt(0)
            if item.widget():item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub=item.layout().takeAt(0)
                    if sub.widget():sub.widget().deleteLater()