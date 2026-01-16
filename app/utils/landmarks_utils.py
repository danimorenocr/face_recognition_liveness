# FUNCIÓN get_eye_landmarks(landmarks):
#     RETURN puntos del ojo

# FUNCIÓN get_nose_landmark(landmarks):
#     RETURN punto nariz

# FUNCIÓN distancia(p1, p2):
#     RETURN euclidiana
import numpy as np

LEFT_EYE = [33, 159, 158, 133]
RIGHT_EYE = [362, 386, 385, 263]
NOSE = 1

def eye_aspect_ratio(landmarks, eye_points):
    p = [np.array(landmarks[i][:2]) for i in eye_points]
    vertical = np.linalg.norm(p[1] - p[2])
    horizontal = np.linalg.norm(p[0] - p[3])
    return vertical / horizontal

def nose_position(landmarks):
    return np.array(landmarks[NOSE][:2])
