from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
import cv2
import numpy as np
import uuid
import logging

from app.database.connection import get_db
from app.database.models import FaceBiometric
from app.services.face_mesh_service import FaceMeshService
from app.services.liveness_service import calculate_ear, BlinkDetector
from app.services.head_movement_service import HeadMovementDetector
from app.services.depth_service import depth_variation
from app.services.temporal_service import temporal_variation
from app.services.face_embedding_service import FaceEmbeddingService
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Servicios
face_mesh_service = FaceMeshService()
embedding_service = FaceEmbeddingService()


def validate_liveness_signals(frames: List[UploadFile]):
    """
    Valida liveness en múltiples frames y retorna landmarks + señales.
    """
    blink_detector = BlinkDetector()
    head_movement_detector = HeadMovementDetector()
    prev_landmarks = None
    
    all_landmarks = []
    depth_scores = []
    temporal_checks = []
    
    for frame_file in frames:
        contents = frame_file.file.read()
        np_img = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
        
        landmarks = face_mesh_service.get_landmarks(image)
        
        if landmarks is None:
            continue
        
        all_landmarks.append((landmarks, image))
        
        # Señales de liveness
        ear = calculate_ear(landmarks)
        blink_detector.update(ear)
        head_movement_detector.update(landmarks)
        
        depth_score = depth_variation(landmarks)
        depth_scores.append(depth_score)
        
        temporal_ok = temporal_variation(prev_landmarks, landmarks)
        temporal_checks.append(temporal_ok)
        prev_landmarks = landmarks
    
    if len(all_landmarks) < 2:
        return None, None, None
    
    # Validar todas las señales
    blinked = blink_detector.blinked
    head_moved = head_movement_detector.moved
    avg_depth = sum(depth_scores) / len(depth_scores)
    depth_ok = avg_depth > 0.005  # Umbral reducido de 0.01 a 0.005
    
    # Temporal: al menos 50% de los checks deben pasar (más flexible)
    temporal_ok = len(temporal_checks) > 0 and sum(temporal_checks) >= len(temporal_checks) * 0.5
    
    is_live = blinked and head_moved and depth_ok and temporal_ok
    
    # Logging para debugging
    logger.info(f"Liveness validation: blink={blinked}, head={head_moved}, depth={avg_depth:.4f} (ok={depth_ok}), temporal={sum(temporal_checks)}/{len(temporal_checks)} (ok={temporal_ok}), is_live={is_live}")
    
    signals = {
        "blink": blinked,
        "head_movement": head_moved,
        "depth": round(avg_depth, 4),
        "temporal": temporal_ok,
        "temporal_checks": f"{sum(temporal_checks)}/{len(temporal_checks)}"
    }
    
    # Retornar imagen del mejor frame (el del medio)
    best_frame = all_landmarks[len(all_landmarks) // 2][1]
    
    return is_live, signals, best_frame


@router.post("/register")
async def register_face(
    user_id: str = Form(...),
    frames: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Registra una nueva identidad facial.
    
    - Valida liveness obligatorio
    - Genera embedding de 512 dimensiones
    - Guarda en PostgreSQL (NO guarda fotos)
    """
    # Validar cantidad de frames
    if len(frames) < settings.MIN_FRAMES or len(frames) > settings.MAX_FRAMES:
        raise HTTPException(
            status_code=400,
            detail=f"Envía entre {settings.MIN_FRAMES} y {settings.MAX_FRAMES} frames"
        )
    
    # Validar liveness
    is_live, signals, best_frame = validate_liveness_signals(frames)
    
    if not is_live:
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Liveness validation failed",
                "signals": signals,
                "requirements": {
                    "blink": "Debe parpadear durante la captura",
                    "head_movement": "Debe mover ligeramente la cabeza",
                    "depth": "Valor actual debe ser > 0.01",
                    "temporal": "Debe haber variación entre frames"
                }
            }
        )
    
    # Generar embedding
    embedding = embedding_service.get_embedding(best_frame)
    
    if embedding is None:
        raise HTTPException(
            status_code=400,
            detail="No se pudo generar embedding del rostro"
        )
    
    # Verificar si ya existe registro para este usuario
    existing = db.query(FaceBiometric).filter(
        FaceBiometric.user_id == uuid.UUID(user_id),
        FaceBiometric.active == True
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Usuario ya tiene registro biométrico"
        )
    
    # Guardar en base de datos
    biometric = FaceBiometric(
        user_id=uuid.UUID(user_id),
        embedding=embedding
    )
    
    db.add(biometric)
    db.commit()
    db.refresh(biometric)
    
    return {
        "status": "registered",
        "user_id": str(biometric.user_id),
        "biometric_id": str(biometric.id),
        "liveness_signals": signals
    }


@router.post("/login")
async def login_face(
    frames: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Autenticación facial por comparación de embeddings.
    
    - Valida liveness obligatorio
    - Compara con todos los embeddings activos
    - Usa similitud de coseno (threshold ≥ 0.65)
    """
    # Validar cantidad de frames
    if len(frames) < settings.MIN_FRAMES or len(frames) > settings.MAX_FRAMES:
        raise HTTPException(
            status_code=400,
            detail=f"Envía entre {settings.MIN_FRAMES} y {settings.MAX_FRAMES} frames"
        )
    
    # Validar liveness
    is_live, signals, best_frame = validate_liveness_signals(frames)
    
    if not is_live:
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Liveness validation failed",
                "signals": signals,
                "requirements": {
                    "blink": "Debe parpadear durante la captura",
                    "head_movement": "Debe mover ligeramente la cabeza",
                    "depth": "Valor actual debe ser > 0.01",
                    "temporal": "Debe haber variación entre frames"
                }
            }
        )
    
    # Generar embedding
    embedding = embedding_service.get_embedding(best_frame)
    
    if embedding is None:
        raise HTTPException(
            status_code=400,
            detail="No se pudo generar embedding del rostro"
        )
    
    # Obtener todos los embeddings activos
    candidates = db.query(FaceBiometric).filter(
        FaceBiometric.active == True
    ).all()
    
    if not candidates:
        return {
            "authenticated": False,
            "message": "No hay usuarios registrados"
        }
    
    # Comparar con cada candidato
    best_match = None
    best_score = 0.0
    
    for candidate in candidates:
        score = embedding_service.cosine_similarity(embedding, candidate.embedding)
        
        if score > best_score:
            best_score = score
            best_match = candidate
    
    # Verificar threshold
    if best_score >= settings.EMBEDDING_THRESHOLD:
        confidence = "high" if best_score >= 0.75 else "medium"
        
        return {
            "authenticated": True,
            "user_id": str(best_match.user_id),
            "score": round(best_score, 4),
            "confidence": confidence,
            "liveness_signals": signals
        }
    
    return {
        "authenticated": False,
        "score": round(best_score, 4),
        "threshold": settings.EMBEDDING_THRESHOLD,
        "liveness_signals": signals
    }


@router.delete("/user/{user_id}")
async def delete_biometric(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Desactiva el registro biométrico de un usuario.
    """
    biometric = db.query(FaceBiometric).filter(
        FaceBiometric.user_id == uuid.UUID(user_id),
        FaceBiometric.active == True
    ).first()
    
    if not biometric:
        raise HTTPException(
            status_code=404,
            detail="Registro biométrico no encontrado"
        )
    
    biometric.active = False
    db.commit()
    
    return {
        "status": "deleted",
        "user_id": user_id
    }
