class HeadMovementDetector:
    def __init__(self):
        self.last_position = None
        self.moved = False

    def update(self, landmarks):
        nose = landmarks[1]

        current = (nose["x"], nose["y"])

        if self.last_position:
            dx = abs(current[0] - self.last_position[0])
            dy = abs(current[1] - self.last_position[1])

            # Umbral reducido para mayor sensibilidad: 0.0015
            if dx > 0.0015 or dy > 0.0015:
                self.moved = True

        self.last_position = current
        return self.moved
