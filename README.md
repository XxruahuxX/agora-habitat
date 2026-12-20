# Ágora Hábitat Playa

Sistema de gestión inteligente de playas desarrollado en Python mediante arquitectura MVC. La aplicación permite la gestión de usuarios, reservas, sensores y servicios de playa mediante una interfaz gráfica basada en PyQt6 y persistencia de datos en ficheros JSON.

El sistema simula el comportamiento de una playa inteligente mediante sensores virtuales de viento e iluminación, permitiendo visualizar en tiempo real el estado de la playa y los distintos recursos disponibles.

*Vivir en comunidad, a pie de playa.*

## Equipo

- Héctor Muñoz Palmero(Product Owner , equipo técnico)
- Hugo Rojo Bodega(Scrum master , equipo técnico)
- Jesús Guinea Calleja(Equipo técnico)
- Pablo Molina Hernández(Equipo técnico)

## Tecnologías utilizadas

- Python
- PyQt6
- Arquitectura Modelo - Vista - Controlador (MVC)
- JSON para persistencia de datos
- Git y GitHub
- Scrum
- Trello

## ¿Cómo es nuestra metodología de trabajo?
Como bien pone en "Tecnologías utilizadas" el proyecto se desarrolla siguiendo la metodología Scrum.
La planificación se organiza mediante:

- Product Backlog
- Sprint Backlog
- Reuniones periódicas
- Actas de seguimiento
- Tablero Trello

## Funcionalidades principales

### Gestión de usuarios

- Inicio de sesión mediante correo electrónico o DNI.
- Registro de nuevos usuarios.
- Gestión de roles: usuario, socorrista y administrador.
- Control de estados de usuario (activo o bloqueado).
- Almacenamiento de contraseñas mediante SHA-256.
- Gestión de perfiles de usuario.
- Administración de usuarios y personal.
- Acceso a interfaces específicas según el rol.

### Sistema de reservas

La aplicación permite realizar y gestionar diferentes tipos de reservas:

**Reserva de acceso a la playa:**
- Selección de fecha y hora.
- Indicación del número de personas.
- Consulta de disponibilidad.

**Reserva de sombrillas:**
- Selección de fecha y horario.
- Selección visual de sombrillas.
- Consulta del estado de las sombrillas.

**Reserva de aparcamiento:**
- Selección de fecha.
- Selección de plaza.
- Registro de matrícula.
- Consulta de disponibilidad.

**Gestión de reservas:**
- Consulta de reservas activas.
- Consulta del historial de reservas.
- Cancelación de reservas.
- Actualización de disponibilidad.

### Estado de la playa

- Gestión de la bandera de playa.
- Estimación del aforo mediante las reservas de acceso.
- Seguimiento de condiciones meteorológicas.
- Supervisión del estado de sombrillas y aparcamientos.
- Consulta de alertas y notificaciones.

### Simulación de sensores

El sistema incorpora simuladores para representar el funcionamiento de sensores reales.

**Sensor de viento:**
- Generación automática de medidas.
- Almacenamiento histórico.
- Supervisión de umbrales.
- Generación de alertas.

**Sensor de iluminación:**
- Generación automática de niveles de luminosidad.
- Encendido y apagado automático de farolas.
- Supervisión del estado de iluminación.

Las medidas se generan periódicamente y se almacenan
en archivos JSON para su posterior consulta.

### Gestión de sombrillas

- Apertura y cierre automático según las condiciones meteorológicas.
- Control manual por parte del socorrista.
- Sistema de alertas.
- Notificaciones a usuarios afectados.
- Representación visual del estado de las sombrillas.

### Gestión de recursos

El administrador dispone de una interfaz para consultar
los recursos disponibles en la playa.

- Sombrillas.
- Plazas de aparcamiento.
- Farolas.
- Consulta de estados.
- Filtros y selección visual de recursos.

### Alertas y notificaciones

- Generación de alertas relacionadas con los sensores.
- Consulta de alertas registradas.
- Notificaciones a los usuarios.
- Visualización de avisos mediante elementos gráficos.

### Mapa hexagonal interactivo

Se ha implementado un mapa hexagonal de la playa siguiendo
los requisitos solicitados por el cliente.

El mapa representa diferentes zonas e instalaciones:

- Playa.
- Sombrillas.
- Aparcamiento.
- Torres de socorrismo.
- Bandera.

Permite interactuar con las distintas zonas y navegar
a diferentes apartados de la aplicación.


# Dashboards por rol

La aplicación dispone de tres paneles principales,
adaptados a las funcionalidades de cada rol.

### Usuario registrado

Permite consultar el estado de la playa y gestionar
los servicios disponibles.

- Estado de la bandera.
- Velocidad del viento.
- Nivel de iluminación.
- Estado de las sombrillas.
- Estado del aparcamiento.
- Reservas del usuario.
- Reserva de acceso a la playa.
- Reserva de sombrillas.
- Reserva de aparcamiento.
- Consulta de notificaciones.
- Gestión del perfil.
- Mapa interactivo de la playa.

### Socorrista

Panel destinado a supervisar las condiciones de seguridad
y los recursos de la playa.

- Estado de la bandera.
- Aforo estimado según las reservas.
- Velocidad del viento.
- Nivel de iluminación.
- Estado de las farolas.
- Supervisión de sombrillas.
- Control manual de sombrillas.
- Consulta de alertas.
- Mapa interactivo de la playa.

### Administrador

Panel de supervisión y administración general.

- Gestión de usuarios y personal.
- Consulta de estadísticas.
- Supervisión de reservas.
- Gestión de recursos.
- Estado de sombrillas y aparcamientos.
- Consulta del aforo estimado.
- Velocidad máxima del viento.
- Media de viento.
- Media de iluminación.
- Estado de las farolas.
- Historial de medidas.
- Supervisión de alertas.
- Mapa interactivo de la playa.

### Diseño de las interfaces

Todas las interfaces están desarrolladas utilizando PyQt6.

Durante el Sprint 4 se han rediseñado y mejorado
las vistas de los tres roles.

Las principales características son:

- Diseño adaptable a diferentes tamaños de pantalla.
- Barra lateral de navegación.
- Mapa hexagonal interactivo.
- Tarjetas de información.
- Indicadores visuales de estado.
- Animaciones.
- Barras de progreso.
- Formularios de reserva.
- Componentes gráficos personalizados.

## Estructura del proyecto


```text
agora-habitat/
│
├── .vscode/
│
├── app/
│   │
│   ├── controller/
│   │   ├── farola_controller.py
│   │   ├── historial_controller.py
│   │   ├── playa_controller.py
│   │   ├── reserva_controller.py
│   │   ├── sombrilla_controller.py
│   │   └── usuario_controller.py
│   │
│   ├── model/
│   │   ├── farola.py
│   │   ├── repositorio_json.py
│   │   ├── sensor_luz.py
│   │   ├── sensor_viento.py
│   │   ├── sombrilla.py
│   │   └── usuario.py
│   │
│   ├── simulacion/
│   │   ├── simulador_luz.py
│   │   └── simulador_viento.py
│   │
│   ├── view/
│   │   ├── bandera_animada.py
│   │   ├── barra_lateral.py
│   │   ├── mapa_playa.py
│   │   ├── notificacion_emergente.py
│   │   │
│   │   ├── pagina_admin.py
│   │   ├── pagina_alertas.py
│   │   ├── pagina_control_sombrillas.py
│   │   ├── pagina_gestion_admin.py
│   │   ├── pagina_historial.py
│   │   ├── pagina_inicio.py
│   │   ├── pagina_login.py
│   │   ├── pagina_notificaciones.py
│   │   ├── pagina_perfil.py
│   │   ├── pagina_recursos.py
│   │   ├── pagina_registro.py
│   │   ├── pagina_reserva_acceso.py
│   │   ├── pagina_reserva_aparcamiento.py
│   │   ├── pagina_reserva_sombrilla.py
│   │   ├── pagina_reservas.py
│   │   ├── pagina_socorrista.py
│   │   ├── pagina_usuario.py
│   │   └── ventana_principal.py
│   │
│   └── main.py
│
├── assets/
│   ├── logo.png
│   └── playa_fondo.jpg
│
├── build/
│
├── data/
│   │
│   ├── historico/
│   │   ├── medidas_2026-11-13.json
│   │   ├── medidas_2026-11-27.json
│   │   ├── medidas_2026-11-30.json
│   │   ├── medidas_2026-12-02.json
│   │   ├── medidas_2026-12-04.json
│   │   ├── medidas_2026-12-10.json
│   │   ├── medidas_2026-12-11.json
│   │   ├── medidas_2026-12-12.json
│   │   ├── medidas_2026-12-13.json
│   │   ├── medidas_2026-12-14.json
│   │   └── medidas_2026-12-19.json
│   │
│   ├── alertas.json
│   ├── configuracion.json
│   ├── farolas.json
│   ├── logs.json
│   ├── medidas.json
│   ├── notificaciones.json
│   ├── playa.json
│   ├── plazas.json
│   ├── registros_uso.json
│   ├── reservas.json
│   ├── roles.json
│   ├── sensores.json
│   ├── sombrillas.json
│   └── usuarios.json
│
├── docs/
│
├── test/
│   ├── __init__.py
│   ├── _base.py
│   ├── test_farola_controller.py
│   ├── test_historial.py
│   ├── test_playa.py
│   ├── test_repositorio_json.py
│   ├── test_reservas.py
│   ├── test_simuladores.py
│   ├── test_sombrillas.py
│   ├── test_usuarios.py
│   └── test_ventana_principal.py
│
│
└── README.md
```


###  Controladores (`app/controller`)

Son los encargados de implementar la lógica de negocio de la aplicación y coordinar la comunicación entre las vistas y los datos almacenados.

- **UsuarioController**: gestiona el registro, la autenticación y la validación de usuarios.
- **ReservaController**: administra la creación, consulta y cancelación de reservas.
- **PlayaController**: supervisa el estado general de la playa y la información procedente de los sensores.
- **SombrillaController**: controla la apertura y el cierre automático o manual de las sombrillas.
- **FarolaController**: gestiona el encendido y apagado automático de las farolas.
- **HistorialController**: genera estadísticas y permite consultar información histórica del sistema.

###  Modelos (`app/model`)

Representan las entidades principales del dominio y proporcionan acceso a la capa de persistencia.

Incluyen:

- Usuarios.
- Sombrillas.
- Farolas.
- Sensores.
- Repositorio de datos JSON.

###  Simulación (`app/simulacion`)

Incluye los módulos encargados de generar automáticamente datos simulados para representar el comportamiento de sensores reales durante el desarrollo y las demostraciones del sistema.

Incluye:

- Simulador de viento.
- Simulador de iluminación.

### Vistas (`app/view`)

Contienen toda la interfaz gráfica de la aplicación,
desarrollada utilizando **PyQt6**.

Las vistas se encuentran organizadas según su funcionalidad.

**Autenticación:**
- Página de inicio.
- Inicio de sesión.
- Registro de usuarios.

**Usuario:**
- Panel principal.
- Reservas.
- Reserva de acceso.
- Reserva de sombrillas.
- Reserva de aparcamiento.
- Notificaciones.
- Perfil personal.

**Socorrista:**
- Panel principal.
- Control de sombrillas.
- Consulta de alertas.

**Administrador:**
- Panel principal.
- Gestión de usuarios y personal.
- Gestión de recursos.
- Historial de medidas.

**Componentes generales:**
- Ventana principal.
- Barra lateral de navegación.
- Mapa interactivo de la playa.
- Bandera animada.
- Notificaciones emergentes.

Las interfaces incorporan diseños adaptables,
elementos visuales personalizados y navegación
entre las distintas funcionalidades.

###  Datos (`data`)

Contiene todos los ficheros JSON utilizados para el almacenamiento persistente de la información del sistema.

Entre ellos se encuentran:

- Usuarios.
- Reservas.
- Sombrillas.
- Plazas de aparcamiento.
- Sensores.
- Medidas registradas por los sensores.
- Alertas.
- Notificaciones.
- Roles y permisos.
- Configuración del sistema.
- Estado general de la playa.

### Pruebas (`test/`)

El proyecto cuenta con diferentes módulos de pruebas
para comprobar el funcionamiento de sus principales
componentes.

Las pruebas están organizadas por funcionalidades:

- Gestión de usuarios.
- Sistema de reservas.
- Control de sombrillas.
- Control de farolas.
- Estado de la playa.
- Simuladores de viento e iluminación.
- Persistencia de datos JSON.
- Consulta del historial.
- Funcionamiento de la ventana principal.


## Ejecución

- Instalación:

pip install PyQt6(desde la terminal)

Ejecución de la aplicación, hay dos opciones:

python -m app.main(desde la terminal)

Fn F5 (desde Visual Studio)


## Estado actual del proyecto

Actualmente se encuentran implementadas las principales
funcionalidades del sistema, incluyendo:

- Autenticación y registro de usuarios.
- Gestión de roles.
- Sistema de reservas.
- Gestión de sombrillas.
- Supervisión de aparcamiento.
- Simulación de sensores.
- Encendido automático de farolas.
- Sistema de alertas y notificaciones.
- Persistencia de datos mediante JSON.
- Consulta del historial de medidas.
- Paneles específicos para cada rol.
- Navegación mediante barra lateral.
- Mapa hexagonal interactivo.
- Cálculo del aforo estimado a partir de las reservas.
- Interfaces adaptables a diferentes tamaños de pantalla.

Durante el Sprint 4 se ha realizado una importante
mejora de la parte visual de la aplicación.

Se han desarrollado y rediseñado prácticamente todas
las interfaces correspondientes a los tres roles:
usuario, socorrista y administrador.

También se ha implementado el mapa hexagonal interactivo
solicitado por el cliente, permitiendo navegar a diferentes
secciones de la aplicación.

Además, se han realizado correcciones de errores
relacionadas con la lectura, escritura y actualización
de los archivos JSON, así como mejoras generales
en el funcionamiento de la aplicación.


## Futuras mejoras

- Integración con sensores físicos IoT.
- Base de datos relacional en sustitución de JSON.
- Exportación de informes.
- Despliegue multiplataforma.
