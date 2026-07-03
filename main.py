from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from typing import List, Optional
from datetime import datetime, date
import numpy as np
import cv2

from db import supabase
from face_utils import obtener_embedding, promediar_embeddings

app = FastAPI(title="Sistema de Asistencia - Reconocimiento Facial")

# Distancia euclidiana máxima para considerar una coincidencia válida.
# Con Facenet, valores típicos: <8 es buena coincidencia, >12 casi seguro
# es otra persona. Ajusta este número según pruebas reales con tu cámara.
UMBRAL_DISTANCIA = 10.0


def bytes_a_imagen(contenido: bytes) -> np.ndarray:
    np_arr = np.frombuffer(contenido, np.uint8)
    imagen = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if imagen is None:
        raise HTTPException(400, "El archivo enviado no es una imagen válida")
    return imagen


@app.post("/empleados/enrolar")
async def enrolar_empleado(
    nombre: str = Form(...),
    fotos: List[UploadFile] = File(...),
):

    if len(fotos) < 1:
        raise HTTPException(400, "Debes enviar al menos una foto")

    embeddings = []
    fotos_rechazadas = 0

    for foto in fotos:
        contenido = await foto.read()
        imagen = bytes_a_imagen(contenido)
        try:
            emb = obtener_embedding(imagen)
            embeddings.append(emb)
        except Exception as e:
            # La foto no tenía un rostro detectable con suficiente confianza
            print(f"⚠ Foto rechazada por DeepFace: {e}")
            fotos_rechazadas += 1
            continue

    if not embeddings:
        raise HTTPException(
            400,
            "No se detectó ningún rostro válido en las fotos enviadas. "
            "Intenta con mejor iluminación y el rostro de frente.",
        )

    vector_final = promediar_embeddings(embeddings)

    resultado = supabase.table("empleados").insert({
        "nombre": nombre,
        "vector_facial": vector_final,
    }).execute()

    return {
        "status": "ok",
        "mensaje": f"Empleado '{nombre}' enrolado correctamente",
        "fotos_usadas": len(embeddings),
        "fotos_rechazadas": fotos_rechazadas,
        "empleado": resultado.data,
    }



@app.post("/asistencia/validar")
async def validar_asistencia(
    foto: UploadFile = File(...),
    tipo: Optional[str] = Form(None),
):
    """
    El parámetro `tipo` es opcional:
    - Si se envía ("entrada" o "salida"), se usa ese valor directamente
      (por ejemplo, cuando el empleado elige el modo en la pantalla).
    - Si no se envía, el sistema decide automáticamente según el último
      registro del empleado en el día.
    """
    if tipo is not None and tipo not in ("entrada", "salida"):
        raise HTTPException(400, "El campo 'tipo' debe ser 'entrada' o 'salida'")

    contenido = await foto.read()
    imagen = bytes_a_imagen(contenido)

    try:
        embedding = obtener_embedding(imagen)
    except Exception:
        return {"status": "no_rostro", "mensaje": "No se detectó ningún rostro en la imagen"}

    match = supabase.rpc("match_empleado", {"query_embedding": embedding}).execute()

    if not match.data:
        return {"status": "no_reconocido", "mensaje": "No hay empleados registrados"}

    mejor = match.data[0]

    if mejor["distancia"] > UMBRAL_DISTANCIA:
        return {
            "status": "no_reconocido",
            "mensaje": "El rostro no coincide con ningún empleado registrado",
            "distancia": mejor["distancia"],
        }

    empleado_id = mejor["id"]
    nombre = mejor["nombre"]
    tipo_evento = tipo if tipo is not None else _determinar_tipo_evento(empleado_id)

    supabase.table("asistencia").insert({
        "empleado_id": empleado_id,
        "tipo": tipo_evento,
    }).execute()

    return {
        "status": "ok",
        "empleado": nombre,
        "evento": tipo_evento,
        "hora": datetime.now().strftime("%H:%M:%S"),
        "distancia": round(mejor["distancia"], 3),
    }


def _determinar_tipo_evento(empleado_id: int) -> str:

    hoy = date.today().isoformat()
    registros = (
        supabase.table("asistencia")
        .select("tipo, timestamp")
        .eq("empleado_id", empleado_id)
        .gte("timestamp", hoy)
        .order("timestamp", desc=True)
        .limit(1)
        .execute()
    )

    if not registros.data:
        return "entrada"

    ultimo_tipo = registros.data[0]["tipo"]
    return "salida" if ultimo_tipo == "entrada" else "entrada"


@app.get("/asistencia")
async def listar_asistencia():
    registros = (
        supabase.table("asistencia")
        .select("*, empleados(nombre)")
        .order("timestamp", desc=True)
        .limit(50)
        .execute()
    )
    return registros.data


@app.get("/empleados")
async def listar_empleados():
    registros = supabase.table("empleados").select("id, nombre, fecha_registro").execute()
    return registros.data


@app.get("/")
async def root():
    return {"status": "Sistema de asistencia corriendo correctamente"}