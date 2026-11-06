import math
import pygame


class Player:
    SPEED = 135 * 0.65
    RADIUS = 5
    HEAD_ON_DEAD_ZONE = 3  # Degrees away from the inward wall normal.

    def __init__(self, position, radius=RADIUS):
        self.position = pygame.Vector2(position)
        self.radius = radius
        self.facing = "down"
        self.stride = 0.0

    def _wall_normal(self, contact, campus):
        """Estimate the local collision boundary, including oblique SVG edges.

        Probe the player-center free space, so the character radius is already
        included. Refine the free/blocked transitions to avoid quantizing the
        wall direction to the sampling angles.
        """
        if hasattr(campus, "wall_normal"):
            normal = campus.wall_normal(contact, self.radius)
            if normal is not None:
                return normal

        def blocked(angle):
            offset = pygame.Vector2(8, 0).rotate(angle)
            return not campus.can_stand(contact + offset, self.radius)

        samples = [(angle, blocked(angle)) for angle in range(0, 360, 15)]
        inward = sum((pygame.Vector2(1, 0).rotate(a) for a, hit in samples if hit),
                     pygame.Vector2())
        crossings = []
        for index, (angle, hit) in enumerate(samples):
            if hit == samples[(index + 1) % len(samples)][1]:
                continue
            low, high = angle, angle + 15
            for _ in range(24):
                middle = (low + high) / 2
                if blocked(middle) == hit:
                    low = middle
                else:
                    high = middle
            crossings.append(pygame.Vector2(1, 0).rotate((low + high) / 2))
        if len(crossings) == 2:
            normal = (crossings[1] - crossings[0]).rotate(90)
            if normal.dot(inward) < 0:
                normal = -normal
        else:
            # At corners or raster irregularities use the average blocked side.
            normal = inward
        return normal.normalize() if normal.length_squared() > 1e-12 else None

    def move(self, direction, dt, campus, sprint=False):
        direction = pygame.Vector2(direction)
        if not direction.length_squared():
            self.stride = 0.0
            return
        if abs(direction.x) > abs(direction.y):
            self.facing = "right" if direction.x > 0 else "left"
        else:
            self.facing = "down" if direction.y > 0 else "up"
        start = self.position.copy()
        delta = direction.normalize() * self.SPEED * (1.65 if sprint else 1) * min(max(dt, 0), 0.1)
        # Small steps prevent tunneling. Project the remaining movement onto the
        # local wall tangent; do not redirect the entire speed along the wall.
        steps = max(1, math.ceil(delta.length() / 2))
        delta /= steps
        for _ in range(steps):
            if campus.can_stand(self.position + delta, self.radius):
                self.position += delta
                continue
            low, high = 0.0, 1.0
            for _ in range(10):
                middle = (low + high) / 2
                if campus.can_stand(self.position + delta * middle, self.radius):
                    low = middle
                else:
                    high = middle
            self.position += delta * low
            remaining = delta * (1 - low)
            normal = self._wall_normal(self.position, campus)
            if normal is None:
                break
            slide = remaining - normal * remaining.dot(normal)
            # sin(angle from the normal) is the fraction of tangential speed.
            if slide.length() <= remaining.length() * math.sin(math.radians(self.HEAD_ON_DEAD_ZONE)):
                break
            if campus.can_stand(self.position + slide, self.radius):
                self.position += slide
            else:
                # Rounded mask coordinates make oblique edges stair-step. A
                # bounded outward skin clears pixel rounding on both axes while
                # still checking the whole player against the collision mask.
                for skin in (0.0001, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
                    candidate = self.position + slide - normal * skin
                    if campus.can_stand(candidate, self.radius):
                        self.position = candidate
                        break
        distance = self.position.distance_to(start)
        self.stride = self.stride + distance if distance > 0.001 else 0.0
