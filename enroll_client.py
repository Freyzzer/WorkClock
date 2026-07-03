import os
import cv2
import requests
from env_utils import cargar_env

cargar_env()

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
NUM_FOTOS = 3


def capturar_fotos(nombre_empleado: str) -> list:
    cam = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    fotos = []

    print(f"\nVamos a capturar {NUM_FOTOS} fotos de '{nombre_empleado}'.")
    print("Cuando veas el cuadro VERDE sobre tu rostro, presiona ESPACIO para capturar.")
    print("Presiona ESC para cancelar.\n")

    while len(fotos) < NUM_FOTOS:
        ret, frame = cam.read()
        if not ret:
            print("No se pudo acceder a la cámara.")
            break

        gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rostros = detector.detectMultiScale(gris, scaleFactor=1.3, minNeighbors=5)

        hay_rostro = len(rostros) > 0
        for (x, y, w, h) in rostros:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        estado = "Rostro detectado - listo para capturar" if hay_rostro else "Buscando rostro..."
        color_estado = (0, 255, 0) if hay_rostro else (0, 0, 255)
        cv2.putText(frame, estado, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color_estado, 2)

        texto = f"Foto {len(fotos) + 1}/{NUM_FOTOS} - ESPACIO para capturar"
        cv2.putText(frame, texto, (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.imshow("Enrolamiento de empleado", frame)

        key = cv2.waitKey(1)
        if key == 32:  # tecla ESPACIO
            if not hay_rostro:
                print("⚠ No se detecta un rostro claro, ajusta tu posición antes de capturar.")
                continue
            ok, buffer = cv2.imencode(".jpg", frame)
            fotos.append(buffer.tobytes())
            print(f"✔ Foto {len(fotos)} capturada")
        elif key == 27:  # tecla ESC
            print("Cancelado por el usuario.")
            break

    cam.release()
    cv2.destroyAllWindows()
    return fotos


def enviar_al_backend(nombre_empleado: str, fotos: list):
    archivos = [
        ("fotos", (f"foto_{i}.jpg", contenido, "image/jpeg"))
        for i, contenido in enumerate(fotos)
    ]
    data = {"nombre": nombre_empleado}

    print("\nEnviando fotos al backend...")
    try:
        response = requests.post(f"{BACKEND_URL}/empleados/enrolar", data=data, files=archivos)
        if response.status_code != 200:
            print(f"\n❌ Error {response.status_code}: {response.text}")
            return
        resultado = response.json()
        print("\n✅ Resultado:", resultado["mensaje"])
        print(f"   Fotos usadas: {resultado['fotos_usadas']} | Rechazadas: {resultado['fotos_rechazadas']}")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error al conectar con el backend: {e}")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")


if __name__ == "__main__":
    nombre = input("Nombre completo del empleado a registrar: ").strip()

    if not nombre:
        print("El nombre no puede estar vacío.")
    else:
        fotos = capturar_fotos(nombre)
        if fotos:
            enviar_al_backend(nombre, fotos)
        else:
            print("No se capturó ninguna foto, enrolamiento cancelado.")