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

            if dx > 0.002 or dy > 0.002:
                self.moved = True

        self.last_position = current
        return self.moved
