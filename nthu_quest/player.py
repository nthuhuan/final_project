import math
import pygame


class Player:
    SPEED = 135 * 0.65
    RADIUS = 5
    HEAD_ON_DEAD_ZONE = 3  # Degrees away from the inward wall normal.

    def __init__(self, position, radius=RADIUS, speed=SPEED):
        self.position = pygame.Vector2(position)
        self.radius = radius
        self.speed = float(speed)
        if not math.isfinite(self.speed) or self.speed <= 0:
            raise ValueError("移動速度必須是大於 0 的有限數字。")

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
            return
        delta = direction.normalize() * self.speed * (1.65 if sprint else 1) * min(max(dt, 0), 0.1)
        # Small steps prevent tunneling. Project the remaining movement onto the
        # local wall tangent; do not redirect the entire speed along the wall.
        steps = max(1, math.ceil(delta.length() / 2))
        delta /= steps

        def can_move_to(candidate, start=None):
            if hasattr(campus, "can_move"):
                return campus.can_move(self.position if start is None else start, candidate, self.radius)
            return campus.can_stand(candidate, self.radius)

        for _ in range(steps):
            if can_move_to(self.position + delta):
                self.position += delta
                continue
            low, high = 0.0, 1.0
            for _ in range(10):
                middle = (low + high) / 2
                if can_move_to(self.position + delta * middle):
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
            if can_move_to(self.position + slide):
                self.position += slide
            else:
                # Clear a raster stair step outward first, then slide. A single
                # diagonal shortcut can cut across the stair even if its end is
                # free, so check both legs of this bounded correction.
                for skin in (0.0001, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
                    outside = self.position - normal * skin
                    candidate = outside + slide
                    if can_move_to(outside) and can_move_to(candidate, start=outside):
                        self.position = candidate
                        break
