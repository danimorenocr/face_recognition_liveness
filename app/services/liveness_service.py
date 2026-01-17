# # FUNCIÓN validate_liveness(landmarks_por_frame):

# #     blink = detectar_parpadeo(landmarks)
# #     motion = detectar_movimiento(landmarks)
# #     stability = validar_estabilidad(landmarks)

# #     RETURN {
# #         "blink": blink,
# #         "motion": motion,
# #         "stability": stability
# #     }
# FUNCIÓN detectar_parpadeo(frames):
#     PARA cada frame:
#         calcular distancia vertical ojo

#     SI patrón:
#         abierto → cerrado → abierto
#         RETURN true
#     ELSE
#         RETURN false
# FUNCIÓN detectar_movimiento(frames):
#     PARA cada frame:
#         obtener punto nariz

#     calcular desplazamiento entre frames
#     SI desplazamiento > umbral_min
#         RETURN true
#     ELSE
#         RETURN false
from app.utils.landmarks_utils import eye_aspect_ratio, nose_position

EAR_THRESHOLD = 0.20
MOVE_THRESHOLD = 0.01

def detect_blink(frames):
    ears = []
    for lm in frames:
        ear_left = eye_aspect_ratio(lm, [33,159,158,133])
        ear_right = eye_aspect_ratio(lm, [362,386,385,263])
        ears.append((ear_left + ear_right) / 2)

    return min(ears) < EAR_THRESHOLD

def detect_motion(frames):
    positions = [nose_position(lm) for lm in frames]
    for i in range(len(positions)-1):
        if ((positions[i] - positions[i+1])**2).sum() > MOVE_THRESHOLD:
            return True
    return False

import math

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def distance(p1, p2):
    return math.sqrt(
        (p1["x"] - p2["x"]) ** 2 +
        (p1["y"] - p2["y"]) ** 2
    )


def eye_aspect_ratio(landmarks, eye_points):
    p1 = landmarks[eye_points[0]]
    p2 = landmarks[eye_points[1]]
    p3 = landmarks[eye_points[2]]
    p4 = landmarks[eye_points[3]]
    p5 = landmarks[eye_points[4]]
    p6 = landmarks[eye_points[5]]

    vertical1 = distance(p2, p6)
    vertical2 = distance(p3, p5)
    horizontal = distance(p1, p4)

    return (vertical1 + vertical2) / (2.0 * horizontal)


def calculate_ear(landmarks):
    left_ear = eye_aspect_ratio(landmarks, LEFT_EYE)
    right_ear = eye_aspect_ratio(landmarks, RIGHT_EYE)
    return (left_ear + right_ear) / 2
class BlinkDetector:
    def __init__(self):
        self.blinked = False
        self.eye_closed = False

    def update(self, ear):
        # Umbral MUY flexible: 0.25 para cerrado, 0.28 para abierto
        if ear < 0.25:
            self.eye_closed = True

        if ear > 0.28 and self.eye_closed:
            self.blinked = True

        return self.blinked
