# INICIALIZAR FaceMesh (max_faces=1, refine=true)

# FUNCIÓN get_landmarks(imagen):
#     PROCESAR imagen con FaceMesh
#     SI no se detecta rostro:
#         RETURN null
#     EXTRAER 468 landmarks
#     NORMALIZAR coordenadas
#     RETURN landmarks
import cv2
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import mediapipe as mp


class FaceMeshService:
    def __init__(self):
        model_path = "app/models/face_landmarker.task"

        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False
        )

        self.detector = vision.FaceLandmarker.create_from_options(options)

    def get_landmarks(self, image_bgr):
        # OpenCV → RGB
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=image_rgb
        )

        result = self.detector.detect(mp_image)

        if not result.face_landmarks:
            return None

        landmarks = []
        for lm in result.face_landmarks[0]:
            landmarks.append({
                "x": lm.x,
                "y": lm.y,
                "z": lm.z
            })

        return landmarks
