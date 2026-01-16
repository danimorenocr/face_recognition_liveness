# ENDPOINT POST /validate-face
#     INICIAR TIMER

#     VALIDAR:
#         frames <= 5
#         frames >= 3
#         tipo imagen correcto

#     PARA cada frame:
#         decodificar imagen
#         preprocesar imagen
#         obtener landmarks con FaceMesh
#         si no hay rostro:
#             descartar frame
#         guardar landmarks

#     SI frames_validos < 2:
#         RESPONDER isHuman = false

#     EJECUTAR liveness_service con landmarks
#     EJECUTAR scoring_service

#     CALCULAR tiempo total
#     DEVOLVER:
#         isHuman
#         confidence
#         landmarks
#         tiempo
from fastapi import APIRouter, Request
from app.utils.image_utils import decode_image
from app.services.liveness_service import detect_blink, detect_motion
from app.services.scoring_service import calculate_score
import time

router = APIRouter()

@router.post("/validate-face")
async def validate_face(request: Request):
    start = time.time()
    data = await request.json()
    frames_b64 = data.get("frames", [])

    if len(frames_b64) < 3 or len(frames_b64) > 5:
        return {"isHuman": False, "confidence": 0}

    landmarks_frames = []
    for frame in frames_b64:
        img = decode_image(frame)
        landmarks = request.app.state.face_mesh.get_landmarks(img)
        if landmarks:
            landmarks_frames.append(landmarks)

    if len(landmarks_frames) < 2:
        return {"isHuman": False, "confidence": 0}

    blink = detect_blink(landmarks_frames)
    motion = detect_motion(landmarks_frames)

    is_human, confidence = calculate_score(blink, motion)

    return {
        "isHuman": is_human,
        "confidence": confidence,
        "processingTimeMs": int((time.time() - start) * 1000),
        "landmarks": landmarks_frames[-1]
    }
