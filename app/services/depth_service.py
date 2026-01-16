def depth_variation(landmarks):
    """
    Calcula la variación de profundidad entre la nariz y los ojos.
    
    Una cara real tiene profundidad (nariz sobresale).
    Una foto tiene Z casi plano.
    
    Returns:
        float: Diferencia de profundidad. >0.01 = real, <0.005 = foto
    """
    nose_z = landmarks[1]["z"]
    left_eye_z = landmarks[33]["z"]
    right_eye_z = landmarks[263]["z"]

    eye_avg_z = (left_eye_z + right_eye_z) / 2

    return abs(nose_z - eye_avg_z)
