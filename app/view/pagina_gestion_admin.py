from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QGridLayout,QFrame,
 QScrollArea,QLineEdit,QComboBox,QTableWidget,QTableWidgetItem,QHeaderView,QAbstractItemView,QStackedWidget)

ROLES={'USUARIO_REGISTRADO':'Usuario','SOCORRISTA':'Socorrista','ADMINISTRADOR':'Administrador'}
PERMISOS={'CONSULTAR_ESTADO_PLAYA':'Consultar estado de la playa','CONSULTAR_ALERTAS_SENSORES':'Consultar alertas',
 'ACTIVAR_BANDERAS':'Gestionar banderas','GENERAR_ALERTAS':'Generar alertas',
 'ABRIR_CERRAR_SOMBRILLAS':'Controlar sombrillas','GESTIONAR_RESERVAS':'Gestionar reservas',
 'GESTIONAR_USUARIOS':'Gestionar usuarios','CONFIGURAR_UMBRALES':'Configurar umbrales'}

class PaginaGestionAdmin(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName('gestionAdmin')
        self.usuarios=[]; self.roles=[]
        self.setStyleSheet('''
        QWidget#gestionAdmin,QWidget#contenidoAdmin{background:#FBF8F1;}
        QScrollArea{border:0;background:#FBF8F1;}
        QLabel{color:#0B2A43;background:transparent;}
        QFrame#tarjeta{background:white;border:1px solid #DDE8EB;border-radius:15px;}
        QLabel#titulo{font-size:26px;font-weight:800;}
        QLabel#seccion{font-size:18px;font-weight:700;}
        QLabel#numero{font-size:27px;font-weight:800;color:#087F80;}
        QLabel#muted{color:#607D8B;font-size:13px;}
        QLineEdit,QComboBox{background:white;color:#0B2A43;border:1px solid #CFDFE3;border-radius:8px;padding:9px;min-height:22px;}
        QComboBox QAbstractItemView{background:white;color:#0B2A43;selection-background-color:#D6F1EF;selection-color:#0B2A43;}
        QPushButton{background:#087F80;color:white;border:0;border-radius:8px;padding:10px 14px;font-weight:700;}
        QPushButton:hover{background:#086C70;}
        QPushButton:disabled{background:#DAE4E7;color:#748995;}
        QPushButton#secundario{background:#E7F3F8;color:#0B2A43;}
        QPushButton#peligro{background:#FCE8E6;color:#B3261E;}
        QTableWidget{background:white;color:#0B2A43;border:0;alternate-background-color:#F1F7F8;selection-background-color:#D6F1EF;selection-color:#0B2A43;}
        QHeaderView::section{background:#E7F3F8;color:#0B2A43;padding:10px;border:0;font-weight:bold;}
        ''')
        principal=QVBoxLayout(self);principal.setContentsMargins(0,0,0,0)
        scroll=QScrollArea();scroll.setWidgetResizable(True)
        contenido=QWidget();contenido.setObjectName('contenidoAdmin')
        raiz=QVBoxLayout(contenido);raiz.setContentsMargins(24,24,24,30);raiz.setSpacing(16)
        cab=QHBoxLayout();titulo=QVBoxLayout()
        t=QLabel('Gestión de usuarios y personal');t.setObjectName('titulo');titulo.addWidget(t)
        self.subtitulo=QLabel('Consulta cuentas y gestiona el personal');self.subtitulo.setObjectName('muted');titulo.addWidget(self.subtitulo)
        cab.addLayout(titulo,1)
        self.boton_nuevo=QPushButton('+ Nuevo personal');cab.addWidget(self.boton_nuevo)
        raiz.addLayout(cab)
        estadisticas=QGridLayout();estadisticas.setSpacing(12)
        self.contadores={}
        for i,(clave,nombre) in enumerate([('todos','Usuarios totales'),('socorristas','Socorristas'),('admins','Administradores'),('bloqueados','Bloqueados')]):
            tarjeta,box=self._tarjeta();et=QLabel(nombre);et.setObjectName('muted');box.addWidget(et)
            numero=QLabel('0');numero.setObjectName('numero');box.addWidget(numero)
            self.contadores[clave]=numero;estadisticas.addWidget(tarjeta,0,i)
        raiz.addLayout(estadisticas)
        self.paginas=QStackedWidget();raiz.addWidget(self.paginas)
        pagina_lista=QWidget();lista=QVBoxLayout(pagina_lista);lista.setContentsMargins(0,0,0,0);lista.setSpacing(14)
        filtros=QHBoxLayout()
        self.buscador=QLineEdit();self.buscador.setPlaceholderText('Buscar nombre, DNI o correo');filtros.addWidget(self.buscador,2)
        self.filtro_rol=QComboBox();self.filtro_rol.addItem('Todos los roles','TODOS')
        for clave,nombre in ROLES.items():self.filtro_rol.addItem(nombre,clave)
        filtros.addWidget(self.filtro_rol,1)
        self.filtro_estado=QComboBox()
        for texto,valor in [('Todos los estados','TODOS'),('Activos','ACTIVO'),('Bloqueados','BLOQUEADO')]:self.filtro_estado.addItem(texto,valor)
        filtros.addWidget(self.filtro_estado,1);lista.addLayout(filtros)
        cuerpo=QHBoxLayout();cuerpo.setSpacing(15)
        tarjeta,box=self._tarjeta()
        self.tabla=QTableWidget(0,7)
        self.tabla.setHorizontalHeaderLabels(['ID','Nombre','DNI','Correo','Rol','Estado','Torre'])
        self.tabla.setColumnHidden(0,True)
        self.tabla.setAlternatingRowColors(True);self.tabla.verticalHeader().hide()
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setMinimumHeight(410);box.addWidget(self.tabla)
        cuerpo.addWidget(tarjeta,3)
        detalle,db=self._tarjeta();d=QLabel('Usuario seleccionado');d.setObjectName('seccion');db.addWidget(d)
        self.detalle=QLabel('Selecciona una fila para ver sus datos.');self.detalle.setWordWrap(True);db.addWidget(self.detalle)
        self.lista_permisos=QLabel('');self.lista_permisos.setWordWrap(True);db.addWidget(self.lista_permisos)
        db.addStretch()
        self.boton_bloquear=QPushButton('Bloquear usuario');self.boton_bloquear.setObjectName('peligro');db.addWidget(self.boton_bloquear)
        self.boton_desbloquear=QPushButton('Desbloquear usuario');db.addWidget(self.boton_desbloquear)
        cuerpo.addWidget(detalle,1);lista.addLayout(cuerpo)
        self.paginas.addWidget(pagina_lista)
        pagina_form=QWidget();form=QVBoxLayout(pagina_form);form.setContentsMargins(0,0,0,0)
        tarjeta,box=self._tarjeta();titulo_form=QLabel('Alta de personal');titulo_form.setObjectName('seccion');box.addWidget(titulo_form)
        grid=QGridLayout();grid.setSpacing(12)
        self.rol=QComboBox();self.rol.addItem('Administrador','ADMINISTRADOR');self.rol.addItem('Socorrista','SOCORRISTA')
        self.torre=QComboBox()
        for n in range(1,4):self.torre.addItem(f'Torre {n}')
        self.nombre=QLineEdit();self.apellidos=QLineEdit();self.dni=QLineEdit();self.telefono=QLineEdit()
        self.correo=QLineEdit();self.contrasena=QLineEdit();self.contrasena.setEchoMode(QLineEdit.EchoMode.Password)
        campos=[('Rol',self.rol),('Torre asignada',self.torre),('Nombre',self.nombre),('Apellidos',self.apellidos),
                ('DNI',self.dni),('Teléfono',self.telefono),('Correo',self.correo),('Contraseña',self.contrasena)]
        for i,(texto,campo) in enumerate(campos):
            grupo=QVBoxLayout();et=QLabel(texto);grupo.addWidget(et);grupo.addWidget(campo);grid.addLayout(grupo,i//2,i%2)
            if campo is self.torre:self.etiqueta_torre=et
        box.addLayout(grid)
        aviso=QLabel('Completa todos los datos. La torre solo se asigna a socorristas.');aviso.setObjectName('muted');box.addWidget(aviso)
        acciones=QHBoxLayout();acciones.addStretch()
        self.boton_volver=QPushButton('Cancelar');self.boton_volver.setObjectName('secundario')
        self.boton_crear=QPushButton('Crear personal')
        acciones.addWidget(self.boton_volver);acciones.addWidget(self.boton_crear);box.addLayout(acciones)
        form.addWidget(tarjeta);form.addStretch();self.paginas.addWidget(pagina_form)
        scroll.setWidget(contenido);principal.addWidget(scroll)
        self.boton_nuevo.clicked.connect(lambda:self.paginas.setCurrentIndex(1))
        self.boton_volver.clicked.connect(lambda:self.paginas.setCurrentIndex(0))
        self.rol.currentIndexChanged.connect(self.actualizar_campos)
        self.buscador.textChanged.connect(self.pintar_tabla)
        self.filtro_rol.currentIndexChanged.connect(self.pintar_tabla)
        self.filtro_estado.currentIndexChanged.connect(self.pintar_tabla)
        self.tabla.itemSelectionChanged.connect(self.actualizar_seleccion)
        self.actualizar_campos();self.actualizar_seleccion()

    def _tarjeta(self):
        frame=QFrame();frame.setObjectName('tarjeta')
        box=QVBoxLayout(frame);box.setContentsMargins(16,16,16,16);box.setSpacing(12)
        return frame,box

    def actualizar_campos(self):
        visible=self.rol.currentData()=='SOCORRISTA'
        self.torre.setVisible(visible);self.etiqueta_torre.setVisible(visible)

    def limpiar_campos(self):
        for campo in (self.nombre,self.apellidos,self.dni,self.telefono,self.correo,self.contrasena):campo.clear()
        self.rol.setCurrentIndex(0);self.torre.setCurrentIndex(0)
        self.paginas.setCurrentIndex(0)

    def actualizar_usuarios(self,usuarios):
        self.usuarios=list(usuarios) if isinstance(usuarios,list) else []
        self.contadores['todos'].setText(str(len(self.usuarios)))
        self.contadores['socorristas'].setText(str(sum(u.get('rol')=='SOCORRISTA' for u in self.usuarios)))
        self.contadores['admins'].setText(str(sum(u.get('rol')=='ADMINISTRADOR' for u in self.usuarios)))
        self.contadores['bloqueados'].setText(str(sum(u.get('estado')=='BLOQUEADO' for u in self.usuarios)))
        self.subtitulo.setText(f'{len(self.usuarios)} cuentas registradas')
        self.pintar_tabla()

    def actualizar_roles(self,roles):
        self.roles=list(roles) if isinstance(roles,list) else []
        self.actualizar_seleccion()

    def actualizar_personal(self,usuarios):
        self.actualizar_usuarios(usuarios)

    def obtener_usuario_seleccionado(self):
        fila=self.tabla.currentRow()
        if fila<0 or not self.tabla.selectionModel().hasSelection():return None
        item=self.tabla.item(fila,0)
        return item.text() if item else None

    def pintar_tabla(self,*args):
        anterior=self.obtener_usuario_seleccionado()
        texto=self.buscador.text().strip().casefold()
        rol=self.filtro_rol.currentData();estado=self.filtro_estado.currentData()
        visibles=[]
        for u in self.usuarios:
            if rol!='TODOS' and u.get('rol')!=rol:continue
            if estado!='TODOS' and u.get('estado')!=estado:continue
            cadena=' '.join(str(u.get(k,'')) for k in ('nombre','apellidos','dni','correo')).casefold()
            if texto not in cadena:continue
            visibles.append(u)
        self.tabla.blockSignals(True)
        self.tabla.setRowCount(len(visibles));seleccion=-1
        for i,u in enumerate(visibles):
            datos=[u.get('id',''),f"{u.get('nombre','')} {u.get('apellidos','')}".strip(),u.get('dni',''),u.get('correo',''),
                   ROLES.get(u.get('rol'),u.get('rol','')),u.get('estado',''),u.get('torre') or '-']
            for j,valor in enumerate(datos):self.tabla.setItem(i,j,QTableWidgetItem(str(valor)))
            if str(u.get('id'))==str(anterior):seleccion=i
        self.tabla.clearSelection()
        if seleccion>=0:self.tabla.selectRow(seleccion)
        self.tabla.blockSignals(False)
        self.actualizar_seleccion()

    def actualizar_seleccion(self):
        uid=self.obtener_usuario_seleccionado()
        usuario=next((u for u in self.usuarios if str(u.get('id'))==str(uid)),None) if uid is not None else None
        if not usuario:
            self.detalle.setText('Selecciona una fila para ver sus datos.')
            self.lista_permisos.clear();self.boton_bloquear.setEnabled(False);self.boton_desbloquear.setEnabled(False)
            return
        rol=usuario.get('rol','')
        self.detalle.setText(f"{usuario.get('nombre','')} {usuario.get('apellidos','')}\n{ROLES.get(rol,rol)} · {usuario.get('estado','')}\n{usuario.get('correo','')}\n{usuario.get('torre') or ''}")
        permisos=next((r.get('permisos',[]) for r in self.roles if r.get('nombre')==rol),[])
        self.lista_permisos.setText('Permisos del rol:\n'+'\n'.join('✓ '+PERMISOS.get(p,p) for p in permisos) if permisos else 'Permisos no cargados')
        bloqueado=usuario.get('estado')=='BLOQUEADO'
        self.boton_bloquear.setEnabled(not bloqueado);self.boton_desbloquear.setEnabled(bloqueado)
