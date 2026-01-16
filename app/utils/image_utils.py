# FUNCIÓN preprocess_image(frame):
#     convertir a RGB
#     resize 640x480
#     normalizar
#     RETURN imagen
import cv2
import numpy as np
import base64

def decode_image(base64_str):
    img_bytes = base64.b64decode(base64_str)
    img_np = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (640, 480))
    return img
