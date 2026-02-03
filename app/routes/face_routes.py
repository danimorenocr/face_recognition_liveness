from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import cv2
import numpy as np
from app.services.face_mesh_service import FaceMeshService
from app.services.liveness_service import calculate_ear, BlinkDetector
from app.services.head_movement_service import HeadMovementDetector
from app.services.depth_service import depth_variation
from app.services.temporal_service import temporal_variation

router = APIRouter()
face_service = FaceMeshService()


@router.post("/detect")
async def detect_face(file: UploadFile = File(...)):
    """
    Detecta landmarks faciales en una sola imagen.
    Útil para visualización en tiempo real.
    """
    import time
    start_time = time.time()
    
    try:
        contents = await file.read()
        np_img = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="No se pudo decodificar la imagen")
        
        landmarks = face_service.get_landmarks(image)
        
        if landmarks is None:
            raise HTTPException(status_code=400, detail="No se detectó rostro")
        
        # Retornar TODOS los landmarks (468 puntos) para visualización completa
        ear = calculate_ear(landmarks)
        
        elapsed = time.time() - start_time
        print(f"[Face Detection] Processed in {elapsed:.3f}s")
        
        return {
            "landmarks": landmarks,  # Todos los 468 puntos
            "ear": round(ear, 3),
            "total_landmarks": len(landmarks)
        }
    except HTTPException:
        raise
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"[Face Detection] Error after {elapsed:.3f}s: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error al procesar imagen: {str(e)}")


@router.post("/validate-liveness")
async def validate_liveness(frames: List[UploadFile] = File(...)):
    """
    Recibe múltiples frames de video y valida liveness.
    Frontend debe enviar 3-5 frames capturados de la cámara.
    """
    if len(frames) < 3 or len(frames) > 10:
        return {
            "is_live": False,
            "error": "Envía entre 3 y 10 frames",
            "signals": {
                "blink": False,
                "head_movement": False,
                "depth": 0.0,
                "temporal": False
            }
        }
    
    # Crear detectores para esta sesión
    blink_detector = BlinkDetector()
    head_movement_detector = HeadMovementDetector()
    prev_landmarks = None
    
    all_landmarks = []
    depth_scores = []
    temporal_checks = []
    ear_values = []
    
    # Procesar cada frame
    for frame_file in frames:
        contents = await frame_file.read()
        np_img = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
        
        landmarks = face_service.get_landmarks(image)
        
        if landmarks is None:
            continue  # Saltar frames sin rostro
        
        all_landmarks.append(landmarks)
        
        # Calcular señales
        ear = calculate_ear(landmarks)
        ear_values.append(ear)
        blink_detector.update(ear)
        
        head_movement_detector.update(landmarks)
        
        depth_score = depth_variation(landmarks)
        depth_scores.append(depth_score)
        
        temporal_ok = temporal_variation(prev_landmarks, landmarks)
        temporal_checks.append(temporal_ok)
        prev_landmarks = landmarks
    
    # Validar que tengamos suficientes frames válidos
    if len(all_landmarks) < 2:
        return {
            "is_live": False,
            "error": "No se detectó rostro en suficientes frames",
            "signals": {
                "blink": False,
                "head_movement": False,
                "depth": 0.0,
                "temporal": False
            }
        }
    
    # Calcular resultados finales
    blinked = blink_detector.blinked
    head_moved = head_movement_detector.moved
    avg_depth = sum(depth_scores) / len(depth_scores)
    depth_ok = avg_depth > 0.005  # Consistente con auth_routes: 0.005
    # Temporal: al menos 50% de checks deben pasar
    temporal_ok = len(temporal_checks) > 0 and sum(temporal_checks) >= len(temporal_checks) * 0.5
    
    # Decisión final
    is_live = (
        blinked
        and head_moved
        and depth_ok
        and temporal_ok
    )
    
    return {
        "is_live": is_live,
        "frames_processed": len(all_landmarks),
        "signals": {
            "blink": blinked,
            "head_movement": head_moved,
            "depth": round(avg_depth, 4),
            "temporal": temporal_ok,
            "avg_ear": round(sum(ear_values) / len(ear_values), 3) if ear_values else 0.0
        }
    }
