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
        self._contact_normal = None
        self._contact_map = None
        self.elevation = "ground"

    def _wall_normal(self, contact, campus, direction=None):
        """Estimate the local collision boundary, including oblique SVG edges.

        Probe the player-center free space, so the character radius is already
        included. Refine the free/blocked transitions to avoid quantizing the
        wall direction to the sampling angles.
        """
        if hasattr(campus, "wall_normal"):
            normal = campus.wall_normal(contact, self.radius, direction=direction)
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
        if normal.length_squared() <= 1e-12:
            return None
        normal = normal.normalize()
        if direction is not None and normal.dot(direction) <= 1e-10:
            return None
        return normal

    def move(self, direction, dt, campus, sprint=False):
        self.elevation = getattr(campus, "elevation", "ground")
        direction = pygame.Vector2(direction)
        if not direction.length_squared():
            return
        delta = direction.normalize() * self.speed * (1.65 if sprint else 1) * min(max(dt, 0), 0.1)
        # Small steps prevent tunneling. Project the remaining movement onto the
        # local wall tangent; do not redirect the entire speed along the wall.
        steps = max(1, math.ceil(delta.length() / 2))
        delta /= steps

        def commit_position(candidate):
            previous = self.position.copy()
            self.position.update(candidate)
            if hasattr(campus, "update_elevation"):
                old_level = self.elevation
                self.elevation = campus.update_elevation(previous, self.position)
                if old_level != self.elevation:
                    self._contact_normal = None

        def can_move_to(candidate, start=None):
            if hasattr(campus, "can_move"):
                return campus.can_move(self.position if start is None else start, candidate, self.radius)
            return campus.can_stand(candidate, self.radius)

        def slide_along(remaining, normal):
            slide = remaining - normal * remaining.dot(normal)
            # sin(angle from the normal) is the fraction of tangential speed.
            if slide.length() <= remaining.length() * math.sin(math.radians(self.HEAD_ON_DEAD_ZONE)):
                return True
            if can_move_to(self.position + slide):
                commit_position(self.position + slide)
                return True
            # Clear a raster stair step outward first, then slide. Both legs
            # remain swept collision checks, so a diagonal correction cannot
            # cut a fence, a terrain hole, or a finite-radius corner.
            for skin in (0.0001, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
                outside = self.position - normal * skin
                candidate = outside + slide
                if can_move_to(outside) and can_move_to(candidate, start=outside):
                    commit_position(candidate)
                    return True
            return False

        for _ in range(steps):
            # A continuing contact constrains the input before it advances.
            # Re-entering the raster edge every frame would alternate an
            # inward move and an outward correction, visibly shaking the camera.
            if self._contact_map is campus and self._contact_normal is not None:
                previous = self._contact_normal
                normal = (campus.wall_normal(self.position, self.radius, direction=delta)
                          if hasattr(campus, "wall_normal") else None)
                self._contact_normal = None
                if normal is not None and normal.dot(previous) > .25:
                    self._contact_normal = normal
                    if slide_along(delta, normal):
                        continue
            if can_move_to(self.position + delta):
                commit_position(self.position + delta)
                self._contact_normal = None
                continue
            low, high = 0.0, 1.0
            for _ in range(10):
                middle = (low + high) / 2
                if can_move_to(self.position + delta * middle):
                    low = middle
                else:
                    high = middle
            commit_position(self.position + delta * low)
            remaining = delta * (1 - low)
            normal = self._wall_normal(self.position, campus, delta)
            if normal is None:
                self._contact_normal = None
                break
            self._contact_map, self._contact_normal = campus, normal
            slide_along(remaining, normal)
