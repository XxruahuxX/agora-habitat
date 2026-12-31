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
- SMTP (`smtplib`) para recuperación de contraseñas por correo electrónico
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

### Gestión de usuarios y seguridad

- Inicio de sesión mediante correo electrónico o DNI.
- Bloqueo temporal progresivo ante intentos fallidos consecutivos (5, 10 y 15 minutos).
- Recuperación de contraseña en 3 pasos mediante código de verificación temporal enviado por correo electrónico (SMTP).
- Registro de nuevos usuarios con validación de DNI, teléfono y correo.
- Gestión de roles: usuario registrado, socorrista y administrador.
- Control de estados de usuario (activo o bloqueado).
- Almacenamiento de contraseñas mediante hash SHA-256.
- Gestión y edición de perfiles personales y cambio de contraseña.
- Administración de cuentas de usuarios y alta de personal (socorristas con torre asignada y administradores).

### Sistema de reservas

La aplicación permite realizar y gestionar diferentes tipos de reservas:

**Reserva de acceso a la playa:**
- Selección de fecha y hora prevista de llegada.
- Indicación del número de personas y validación frente al aforo máximo.
- Consulta de disponibilidad.

**Reserva de sombrillas:**
- Selección de fecha.
- Selección visual de sombrillas libres por fila en el mapa de arena.
- Consulta de disponibilidad diaria.

**Reserva de aparcamiento (disponible para usuarios y socorristas):**
- Selección de fecha.
- Selección visual de plaza disponible.
- Validación y normalización de matrícula (`1234ABC`).
- Sincronización automática del estado de las plazas del día actual.

**Gestión de reservas:**
- Consulta de reservas activas e historial.
- Cancelación en cascada (al cancelar una reserva de acceso se cancelan automáticamente las reservas de sombrilla y aparcamiento asociadas ese mismo día).
- Finalización automática de reservas vencidas.

### Estado de la playa

- Gestión automática y manual de la bandera de playa (verde, amarilla y roja) con regla de prioridad de seguridad (el modo manual no puede rebajar una restricción vigente por viento).
- Estimación del aforo diario a partir de las reservas de acceso activas.
- Seguimiento de condiciones meteorológicas en tiempo real.
- Supervisión del estado de sombrillas, farolas y aparcamientos.
- Consulta de alertas y notificaciones.

### Simulación de sensores y archivado

El sistema incorpora simuladores que se actualizan periódicamente en segundo plano:

**Sensor de viento (`se01`):**
- Generación cíclica de medidas con variación natural.
- Supervisión de umbrales de bandera amarilla, bandera roja y cierre de sombrillas.
- Generación automática de alertas.

**Sensor de iluminación (`se04`):**
- Generación automática de niveles de luminosidad (lux).
- Encendido y apagado automático de farolas según el umbral configurado.

**Persistencia y archivado:**
- Almacenamiento atómico en ficheros JSON para evitar corrupción de datos.
- Archivado automático diario de medidas de días anteriores en `data/historico/`.
- Exportación de medidas filtradas y reservas a ficheros CSV compatibles con Excel.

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

### Alertas y notificaciones

- Generación de alertas automáticas (por sensores/reglas) y manuales (por el socorrista).
- Filtrado de alertas por origen y gráfica de distribución diaria.
- Centro de notificaciones para usuarios con contador de mensajes sin leer, marcado individual/masivo como leídas y eliminación.
- Avisos visuales emergentes en pantalla.

### Mapa hexagonal interactivo

Se ha implementado un mapa hexagonal isométrico y animado de la playa con zonas interactivas adaptadas a los permisos de cada rol:

- Mar animado según el estado de la bandera y arena detallada.
- Pasarela y cartel de acceso a la playa.
- Sombrillas con tumbonas e indicador de estado.
- Aparcamiento con estado de plazas en tiempo real.
- Paseo marítimo con farolas iluminables.
- Torres de socorrismo y bandera ondeante.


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
│   │   ├── exportador_csv.py
│   │   ├── farola_controller.py
│   │   ├── historial_controller.py
│   │   ├── playa_controller.py
│   │   ├── recuperacion_controller.py
│   │   ├── reserva_controller.py
│   │   ├── sombrilla_controller.py
│   │   └── usuario_controller.py
│   │
│   ├── model/
│   │   ├── farola.py
│   │   ├── repositorio_json.py
│   │   ├── sensor_luz.py
│   │   ├── sensor_viento.py
│   │   └── sombrilla.py
│   │  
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
│   │   ├── pagina_recuperar_contrasena.py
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
│   ├── test_exportador_csv.py
│   ├── test_farola_controller.py
│   ├── test_historial.py
│   ├── test_playa.py
│   ├── test_repositorio_json.py
│   ├── test_reservas.py
│   ├── test_reservas_mejoras.py
│   ├── test_simuladores.py
│   ├── test_sombrillas.py
│   ├── test_usuarios.py
│   └── test_ventana_principal.py
│
├── tests/
│   ├── _base.py
│   ├── test_farolas.py
│   ├── test_historial.py
│   ├── test_playa.py
│   ├── test_repositorio_json.py
│   ├── test_reservas.py
│   ├── test_simuladores.py
│   ├── test_sombrillas.py
│   └── test_usuarios.py
│
└── README.md
```


### Controladores (`app/controller`)

- **UsuarioController**: gestiona el registro, inicio de sesión con bloqueo progresivo, validación de datos, gestión de personal y edición de perfil.
- **RecuperacionController**: gestiona la generación, envío por SMTP y verificación de códigos temporales para restablecer contraseñas.
- **ReservaController**: administra la creación, consulta, finalización automática y cancelación en cascada de reservas, así como el estado visual del mapa.
- **PlayaController**: supervisa los sensores de viento y luz, la prioridad de bandera (manual vs. automática) y el registro de alertas.
- **SombrillaController**: controla la apertura y el cierre automático o manual de las sombrillas y notifica a los usuarios afectados.
- **FarolaController**: gestiona el encendido y apagado automático de las farolas según el umbral de luz.
- **HistorialController**: calcula estadísticas globales y diarias y consulta tanto las medidas activas como las archivadas.
- **ExportadorCSV**: exporta listas de medidas y reservas a ficheros CSV con codificación UTF-8 BOM.

### Modelos (`app/model`)

- **RepositorioJSON**: capa de persistencia atómica en JSON, generación secuencial de identificadores y archivado diario de medidas.
- **Usuario**: entidad de usuario del sistema.
- **Sombrilla / EstadoSombrilla**: entidad y estados (`LIBRE`, `RESERVADA`, `CERRADA`) con memoria de estado previo.
- **Farola**: entidad de farola y control de encendido/apagado.
- **SensorViento / SensorLuz**: representación de los sensores de la playa.

### Simulación (`app/simulacion`)

- **SimuladorViento**: genera lecturas cíclicas de velocidad del viento con pequeñas variaciones aleatorias.
- **SimuladorLuz**: genera lecturas progresivas de luminosidad ambiental.

### Vistas (`app/view`)

- **Autenticación**: `pagina_inicio.py`, `pagina_login.py`, `pagina_registro.py` y `pagina_recuperar_contrasena.py`.
- **Usuario**: `pagina_usuario.py`, `pagina_reservas.py`, `pagina_reserva_acceso.py`, `pagina_reserva_sombrilla.py`, `pagina_reserva_aparcamiento.py`, `pagina_notificaciones.py` y `pagina_perfil.py`.
- **Socorrista**: `pagina_socorrista.py`, `pagina_control_sombrillas.py` y `pagina_alertas.py`.
- **Administrador**: `pagina_admin.py`, `pagina_gestion_admin.py`, `pagina_recursos.py` y `pagina_historial.py`.
- **Componentes generales**: `ventana_principal.py`, `barra_lateral.py`, `mapa_playa`.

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
funcionalidades del sistema, incluyendo entre muchas otras:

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
