import math
import pygame


class Player:
    SPEED = 135
    RADIUS = 5

    def __init__(self, position):
        self.position = pygame.Vector2(position)

    def move(self, direction, dt, campus, sprint=False):
        direction = pygame.Vector2(direction)
        if not direction.length_squared():
            return
        delta = direction.normalize() * self.SPEED * (1.65 if sprint else 1) * min(max(dt, 0), 0.1)
        # Small steps prevent tunneling through thin geometry. Separate axes slide along walls.
        steps = max(1, math.ceil(delta.length() / 2))
        delta /= steps
        for _ in range(steps):
            for offset in ((delta.x, 0), (0, delta.y)):
                candidate = self.position + offset
                if campus.can_stand(candidate, self.RADIUS):
                    self.position = candidate
