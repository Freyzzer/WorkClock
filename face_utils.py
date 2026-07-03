import numpy as np
from deepface import DeepFace

# Facenet genera vectores de 128 dimensiones (coincide con database.sql)
MODEL_NAME = "Facenet"
# "retinaface" es un detector basado en deep learning: más lento que "opencv"
# pero mucho más confiable con distintas condiciones de luz/ángulo.
DETECTOR_BACKEND = "retinaface"


def obtener_embedding(imagen: np.ndarray) -> list:
    resultado = DeepFace.represent(
        img_path=imagen,
        model_name=MODEL_NAME,
        detector_backend=DETECTOR_BACKEND,
        enforce_detection=True,
    )
    # Si hay varios rostros en la foto, tomamos el primero (el más prominente)
    return resultado[0]["embedding"]


def promediar_embeddings(embeddings: list) -> list:
    """
    Promedia varios vectores en uno solo. Se usa durante el enrolamiento,
    donde tomamos varias fotos del mismo empleado para tener un vector
    más representativo y robusto ante variaciones de ángulo/luz.
    """
    return np.mean(np.array(embeddings), axis=0).tolist()