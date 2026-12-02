import tkinter as tk
from tkinter import messagebox

from app.model.repositorio_json import RepositorioJSON

from app.controller.usuario_controller import UsuarioController
from app.controller.sombrilla_controller import SombrillaController
from app.controller.farola_controller import FarolaController
from app.controller.playa_controller import PlayaController
from app.controller.reserva_controller import ReservaController
from app.controller.historial_controller import HistorialController
# Inicialización

repo = RepositorioJSON()

usuario_controller = UsuarioController()

sombrilla_controller = SombrillaController(repo)

farola_controller = FarolaController(repo)

reserva_controller = ReservaController(repo)

historial_controller = HistorialController(repo)

playa_controller = PlayaController( repo,  sombrilla_controller,farola_controller)




# Funciones
def iniciar_proyecto():

    global simulacion_activa

    if simulacion_activa:
        return

    simulacion_activa = True

    actualizar_datos()

    messagebox.showinfo(
        "Ágora Habitat",
        "Simulación iniciada"
    )


def iniciar_sesion():

    ventana_login = tk.Toplevel(ventana)
    ventana_login.title("Iniciar sesión")
    ventana_login.geometry("350x250")

    tk.Label( ventana_login,text="Correo o DNI").pack(pady=5)

    entrada_usuario = tk.Entry( ventana_login)
    entrada_usuario.pack()

    tk.Label( ventana_login, text="Contraseña").pack(pady=5)
    entrada_contrasena = tk.Entry(ventana_login,show="*")
    entrada_contrasena.pack()


    def validar():
        identificador = entrada_usuario.get()
        contrasena = entrada_contrasena.get()

        resultado = usuario_controller.login(identificador, contrasena)

        if isinstance(resultado, dict):
            historial_controller.registrar_evento(
                "LOGIN",
                resultado["correo"]
            )
            messagebox.showinfo(  "Bienvenido",  f"Usuario: {resultado['nombre']}\n"  f"Rol: {resultado['rol']}"  )

        elif resultado == "BLOQUEADO":

            messagebox.showerror( "Error",  "Usuario bloqueado" )

        elif resultado == "CONTRASENA_INCORRECTA":
            messagebox.showerror(  "Error",   "Contraseña incorrecta" )
        else:
            messagebox.showerror("Error", "Usuario no encontrado" )

    tk.Button(ventana_login,text="Acceder", command=validar).pack(pady=15)

def registrarse():

    ventana_registro = tk.Toplevel(ventana)

    ventana_registro.title("Registro")

    ventana_registro.geometry("400x450")

    tk.Label(ventana_registro, text="Nombre").pack()
    nombre = tk.Entry(ventana_registro)
    nombre.pack()

    tk.Label(ventana_registro, text="Apellidos").pack()
    apellidos = tk.Entry(ventana_registro)
    apellidos.pack()

    tk.Label(ventana_registro, text="DNI").pack()
    dni = tk.Entry(ventana_registro)
    dni.pack()

    tk.Label(ventana_registro, text="Teléfono").pack()
    telefono = tk.Entry(ventana_registro)
    telefono.pack()

    tk.Label(ventana_registro, text="Correo").pack()
    correo = tk.Entry(ventana_registro)
    correo.pack()

    tk.Label(ventana_registro, text="Contraseña").pack()
    contrasena = tk.Entry(
        ventana_registro,
        show="*"
    )
    contrasena.pack()

    tk.Label(
        ventana_registro,
        text="Matrícula (opcional)"
    ).pack()

    matricula = tk.Entry(
        ventana_registro
    )
    matricula.pack()

    def guardar():

        resultado = usuario_controller.registrar_usuario(
            nombre.get(),
            apellidos.get(),
            dni.get(),
            telefono.get(),
            correo.get(),
            contrasena.get(),
            "USUARIO_REGISTRADO",
            matricula.get() if matricula.get() else None
        )

        if resultado is True:
            historial_controller.registrar_evento(
                    "REGISTRO",
                    correo.get()
                )

            messagebox.showinfo(
                "Registro",
                "Usuario registrado correctamente"
            )

            ventana_registro.destroy()

        elif resultado == "DNI_INVALIDO":

            messagebox.showerror(
                "Error",
                "DNI inválido"
            )

        elif resultado == "TELEFONO_INVALIDO":

            messagebox.showerror(
                "Error",
                "Teléfono inválido"
            )

        else:

            messagebox.showerror(
                "Error",
                "Ya existe un usuario con ese correo"
            )

    tk.Button(
        ventana_registro,
        text="Registrar",
        command=guardar
    ).pack(pady=15)

def actualizar_datos():

    global simulacion_activa

    if not simulacion_activa:
        return

    luz = playa_controller.evaluar_luz()
    viento = playa_controller.evaluar_viento()

    farolas = repo.cargar("farolas")

    encendidas = sum(
        1
        for f in farolas
        if f["encendida"]
    )

    label_luz.config(
        text=f"Luz: {luz} lux"
    )

    label_viento.config(
        text=f"Viento: {viento} km/h"
    )

    label_farolas.config(
        text=f"Farolas encendidas: {encendidas}"
    )

    sombrillas = repo.cargar("sombrillas")

    libres = sum(
        1
        for s in sombrillas
        if s["estado"] == "LIBRE"
    )

    reservadas = sum(
        1
        for s in sombrillas
        if s["estado"] == "RESERVADA"
    )

    cerradas = sum(
        1
        for s in sombrillas
        if s["estado"] == "CERRADA"
    )

    label_sombrillas.config(
        text=f"Libres: {libres} | Reservadas: {reservadas} | Cerradas: {cerradas}"
    )

    ventana.after(
        5000,
        actualizar_datos
    )

def mostrar_historico():

    mensaje = (
        f"Usuarios registrados: {historial_controller.usuarios_registrados()}\n\n"
        f"Reservas totales: {historial_controller.reservas_totales()}\n\n"
        f"Logins registrados: {historial_controller.total_logins()}\n\n"
        f"Cuentas creadas: {historial_controller.total_registros()}\n\n"
        f"Media viento: {historial_controller.media_viento()} km/h\n\n"
        f"Máximo viento: {historial_controller.maximo_viento()} km/h\n\n"
        f"Media luz: {historial_controller.media_luz()} lux\n\n"
        f"Aforo actual: {historial_controller.aforo_maximo()}"
    )

    messagebox.showinfo(
        "Histórico",
        mensaje
    )
    
# Ventana principal
simulacion_activa = False

label_luz = None
label_viento = None
label_farolas = None
label_sombrillas = None

ventana = tk.Tk()
ventana.title("Ágora Habitat")
ventana.geometry("550x350")

tk.Label( ventana,text="Ágora Habitat",font=("Arial", 18, "bold")).pack(pady=20)

label_luz = tk.Label(
    ventana,
    text="Luz: -- lux"
)
label_luz.pack()

label_viento = tk.Label(
    ventana,
    text="Viento: -- km/h"
)
label_viento.pack()

label_farolas = tk.Label(
    ventana,
    text="Farolas encendidas: --"
)
label_farolas.pack()
label_sombrillas = tk.Label(
    ventana,
    text="Libres: -- | Reservadas: -- | Cerradas: --"
)
label_sombrillas.pack()

tk.Button( ventana,text="Iniciar Proyecto", width=20, command=iniciar_proyecto).pack(pady=10)

tk.Button(ventana, text="Iniciar Sesión",  width=20,command=iniciar_sesion).pack(pady=10)

tk.Button(ventana,text="Crear Cuenta",width=20,command=registrarse).pack(pady=10)

tk.Button(
    ventana,
    text="Histórico",
    width=20,
    command=mostrar_historico
).pack(pady=10)

tk.Button(ventana, text="Salir",width=20,command=ventana.destroy).pack(pady=10)

ventana.mainloop()