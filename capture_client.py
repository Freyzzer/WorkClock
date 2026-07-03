import os
import cv2
import requests
import time
from env_utils import cargar_env

cargar_env()

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")


def enviar_validacion(frame, tipo: str) -> dict:
    ok, buffer = cv2.imencode(".jpg", frame)
    archivos = {"foto": ("captura.jpg", buffer.tobytes(), "image/jpeg")}
    data = {"tipo": tipo}
    try:
        response = requests.post(
            f"{BACKEND_URL}/asistencia/validar", files=archivos, data=data, timeout=20
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"status": "error", "mensaje": f"Error de conexión: {e}"}


def main():
    cam = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    modo = "entrada"
    mensaje_resultado = ""
    color_resultado = (255, 255, 255)
    tiempo_mensaje = 0.0

    print("Sistema de validación de asistencia iniciado.")
    print("Teclas: [E] modo ENTRADA | [S] modo SALIDA | [ESPACIO] validar | [ESC] salir\n")

    while True:
        ret, frame = cam.read()
        if not ret:
            print("No se pudo acceder a la cámara.")
            break

        gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rostros = detector.detectMultiScale(gris, scaleFactor=1.3, minNeighbors=5)
        hay_rostro = len(rostros) > 0

        vista = frame.copy()
        for (x, y, w, h) in rostros:
            cv2.rectangle(vista, (x, y), (x + w, y + h), (0, 255, 0), 2)

        color_modo = (0, 200, 255) if modo == "entrada" else (255, 130, 0)
        cv2.putText(vista, f"Modo actual: {modo.upper()}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_modo, 2)
        cv2.putText(vista, "[E] Entrada  [S] Salida  [ESPACIO] Validar  [ESC] Salir",
                    (10, 465), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        if mensaje_resultado and (time.time() - tiempo_mensaje) < 4:
            cv2.putText(vista, mensaje_resultado, (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_resultado, 2)

        cv2.imshow("Validacion de asistencia", vista)
        key = cv2.waitKey(1) & 0xFF

        if key in (ord('e'), ord('E')):
            modo = "entrada"
        elif key in (ord('s'), ord('S')):
            modo = "salida"
        elif key == 27:  # ESC
            break
        elif key == 32:  # ESPACIO -> validar
            if not hay_rostro:
                mensaje_resultado = "No se detecta un rostro, ajusta tu posición"
                color_resultado = (0, 0, 255)
                tiempo_mensaje = time.time()
                continue

            # Aviso visual de "validando" ANTES de mandar el request (que bloquea
            # unos segundos por el procesamiento de RetinaFace en el backend)
            aviso = frame.copy()
            cv2.putText(aviso, "Validando identidad, espera un momento...",
                        (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow("Validacion de asistencia", aviso)
            cv2.waitKey(1)  # fuerza a repintar la ventana antes de bloquear

            resultado = enviar_validacion(frame, modo)
            print(resultado)

            status = resultado.get("status")
            if status == "ok":
                mensaje_resultado = f"{resultado['empleado']} - {resultado['evento'].upper()} registrada"
                color_resultado = (0, 255, 0)
            elif status == "no_reconocido":
                mensaje_resultado = "No reconocido, intenta de nuevo"
                color_resultado = (0, 0, 255)
            elif status == "no_rostro":
                mensaje_resultado = "No se detectó rostro en la foto enviada"
                color_resultado = (0, 0, 255)
            else:
                mensaje_resultado = resultado.get("mensaje", "Error desconocido")
                color_resultado = (0, 0, 255)

            tiempo_mensaje = time.time()

    cam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()