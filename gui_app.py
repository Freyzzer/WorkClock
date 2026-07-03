import tkinter as tk
from tkinter import messagebox, simpledialog

from env_utils import cargar_env

cargar_env()

from enroll_client import capturar_fotos, enviar_al_backend
from capture_client import main as abrir_validacion


def accion_registrar():
    nombre = simpledialog.askstring(
        "Registrar empleado",
        "Nombre completo del empleado:",
    )
    if not nombre or not nombre.strip():
        return

    nombre = nombre.strip()
    fotos = capturar_fotos(nombre)

    if not fotos:
        messagebox.showwarning("Registro cancelado", "No se capturó ninguna foto.")
        return

    enviar_al_backend(nombre, fotos)
    messagebox.showinfo(
        "Registro enviado",
        f"Se envió el registro de '{nombre}' al backend.\n"
        f"Revisa la consola para ver si fue exitoso.",
    )


def accion_validar():
    # Abre la ventana de cámara con selector de modo (entrada/salida)
    abrir_validacion()


def main():
    root = tk.Tk()
    root.title("Sistema de Asistencia - Reconocimiento Facial")
    root.geometry("420x280")
    root.resizable(False, False)

    titulo = tk.Label(
        root, text="Sistema de Asistencia", font=("Segoe UI", 16, "bold")
    )
    titulo.pack(pady=(25, 5))

    subtitulo = tk.Label(
        root, text="Reconocimiento facial", font=("Segoe UI", 10), fg="#666"
    )
    subtitulo.pack(pady=(0, 20))

    btn_registrar = tk.Button(
        root,
        text="📷  Registrar Empleado",
        font=("Segoe UI", 12),
        width=28,
        height=2,
        bg="#2e7d32",
        fg="white",
        activebackground="#1b5e20",
        activeforeground="white",
        relief="flat",
        command=accion_registrar,
    )
    btn_registrar.pack(pady=8)

    btn_validar = tk.Button(
        root,
        text="✅  Validar Entrada / Salida",
        font=("Segoe UI", 12),
        width=28,
        height=2,
        bg="#1565c0",
        fg="white",
        activebackground="#0d47a1",
        activeforeground="white",
        relief="flat",
        command=accion_validar,
    )
    btn_validar.pack(pady=8)

    pie = tk.Label(
        root,
        text="Asegúrate de tener el backend corriendo antes de continuar.",
        font=("Segoe UI", 8),
        fg="#999",
    )
    pie.pack(pady=(20, 0))

    root.mainloop()


if __name__ == "__main__":
    main()