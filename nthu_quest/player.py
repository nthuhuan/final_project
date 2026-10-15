import math
import pygame


class Player:
    SPEED = 135
    RADIUS = 5

    def __init__(self, position, radius=RADIUS):
        self.position = pygame.Vector2(position)
        self.radius = radius
        self.slide_side = 1

    def move(self, direction, dt, campus, sprint=False):
        direction = pygame.Vector2(direction)
        if not direction.length_squared():
            return
        delta = direction.normalize() * self.SPEED * (1.65 if sprint else 1) * min(max(dt, 0), 0.1)
        # Small steps prevent tunneling. Rotate blocked steps toward a free tangent
        # instead of separating x/y, which sticks on oblique SVG boundaries.
        steps = max(1, math.ceil(delta.length() / 2))
        delta /= steps
        for _ in range(steps):
            if campus.can_stand(self.position + delta, self.radius):
                self.position += delta
                continue
            slid = False
            for angle in range(15, 91, 15):
                for side in (self.slide_side, -self.slide_side):
                    offset = delta.rotate(angle * side)
                    if campus.can_stand(self.position + offset, self.radius):
                        self.position += offset
                        self.slide_side = side
                        slid = True
                        break
                if slid:
                    break
