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

- Gestión de usuarios:
    - Inicio de sesión mediante correo electrónico o DNI.
    - Registro de nuevos usuarios.
    - Gestión de roles.
    - Control de estados de usuario (activo o bloqueado).
    - Almacenamiento seguro de contraseñas mediante SHA-256.

- Reservas:
    - Reserva de sombrillas.
    - Reserva de plazas de aparcamiento.
    - Consulta de reservas activas.
    - Cancelación de reservas.
    - Control de disponibilidad.


- Estado de la playa:
    - Gestión de bandera de playa.
    - Control de aforo.
    - Seguimiento de condiciones meteorológicas.
    - Supervisión del estado de sombrillas y aparcamientos.

- Simulación de sensores:
    - El sistema incorpora simuladores para representar el funcionamiento de sensores reales:

            - Sensor de viento:
                - Generación automática de medidas.
                - Almacenamiento histórico.

            - Sensor de iluminación:
                - Generación automática de niveles de luminosidad.
                - Encendido y apagado automático de farolas.

    Las medidas se generan periódicamente y se almacenan en el sistema para su posterior consulta.

- Gestión de sombrillas:
    - Apertura y cierre automático por condiciones meteorológicas.
    - Control manual por parte del socorrista.
    - Sistema de alertas.
    - Notificaciones a usuarios afectados.


## Dashboards por rol:

- Usuario Registrado:
    Visualización en tiempo real de:

    - Estado de la playa.
    - Velocidad del viento.
    - Nivel de iluminación.
    - Estado de sombrillas.
    - Estado del aparcamiento.
    - Reservas asociadas al usuario.

- Socorrista:
    Panel de supervisión con:

    - Estado actual de la playa.
    - Alertas activas.
    - Estado de sombrillas.
    - Información meteorológica en tiempo real.

- Administrador:
    Panel de estadísticas del sistema:

    - Usuarios registrados.
    - Reservas realizadas.
    - Alertas generadas.
    - Velocidad máxima del viento.
    - Media de viento.
    - Media de iluminación.

## Estructura del proyecto

```text
agora-habitat/
│
├── app/
│   ├── controller/
│   │   ├── usuario_controller.py
│   │   ├── reserva_controller.py
│   │   ├── playa_controller.py
│   │   ├── sombrilla_controller.py
│   │   ├── farola_controller.py
│   │   └── historial_controller.py
│   │
│   ├── model/
│   │   ├── usuario.py
│   │   ├── sombrilla.py
│   │   ├── farola.py
│   │   ├── sensor_viento.py
│   │   ├── sensor_luz.py
│   │   └── repositorio_json.py
│   │
│   ├── simulacion/
│   │   ├── simulador_viento.py
│   │   └── simulador_luz.py
│   │
│   ├── view/
│   │   ├── ventana_principal.py
│   │   ├── pagina_inicio.py
│   │   ├── pagina_login.py
│   │   ├── pagina_registro.py
│   │   ├── pagina_usuario.py
│   │   ├── pagina_socorrista.py
│   │   └── pagina_admin.py
│   │
│   └── main.py
│
├── data/
│   ├── usuarios.json
│   ├── reservas.json
│   ├── sombrillas.json
│   ├── plazas.json
│   ├── sensores.json
│   ├── medidas.json
│   ├── alertas.json
│   ├── notificaciones.json
│   ├── configuracion.json
│   ├── roles.json
│   ├── logs.json
│   └── playa.json
│
├── docs/
│
├── tests/
│   ├── __init__.py
│   └── test_sombrillas.py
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

###  Vistas (`app/view`)

Contienen toda la interfaz gráfica de la aplicación, desarrollada utilizando **PyQt6**.

Incluyen:

- Página de inicio.
- Inicio de sesión.
- Registro de usuarios.
- Panel de usuario registrado.
- Panel de socorrista.
- Panel de administrador.
- Ventana principal de navegación.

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

###  Pruebas (`tests`)

Incluye las pruebas unitarias destinadas a verificar el correcto funcionamiento de las funcionalidades críticas del sistema, especialmente aquellas relacionadas con la gestión automática de sombrillas y las reglas de negocio asociadas.


## Ejecución

- Instalación:

pip install PyQt6(desde la terminal)

Ejecución de la aplicación, hay dos opciones:

python -m app.main(desde la terminal)

Fn F5 (desde Visual Studio)


## Estado actual del proyecto

Actualmente se encuentran implementadas las funcionalidades principales del sistema, incluyendo autenticación, gestión de usuarios, reservas, simulación de sensores y paneles específicos para cada rol.

Las mejoras relacionadas con el diseño visual definitivo y la interfaz basada en elementos hexagonales se encuentran planificadas para el Sprint 4 del proyecto ya que son requisitos funcionales pedidos recientemente por el cliente.


## Futuras mejoras

- Integración con sensores físicos IoT.
- Sistema de notificaciones push.
- Base de datos relacional en sustitución de JSON.
- Exportación de informes.
- Diseño visual definitivo basado en estructura hexagonal.
- Despliegue multiplataforma.