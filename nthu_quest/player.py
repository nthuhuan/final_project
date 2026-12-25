import math
import pygame

from .settings import DEFAULT_SPRINT_MULTIPLIER


class Player:
    SPEED = 135 * 0.65
    RADIUS = 5
    HEAD_ON_DEAD_ZONE = 3  # Degrees away from the inward wall normal.
    SIDESTEP_DURATION = 0.24
    SIDESTEP_DISTANCE_SECONDS = 0.34

    def __init__(self, position, radius=RADIUS, speed=SPEED, sprint_multiplier=DEFAULT_SPRINT_MULTIPLIER):
        self.position = pygame.Vector2(position)
        self.radius = radius
        self.speed = float(speed)
        self.sprint_multiplier = float(sprint_multiplier)
        if not math.isfinite(self.speed) or self.speed <= 0:
            raise ValueError("移動速度必須是大於 0 的有限數字。")
        self._contact_normal = None
        self._contact_map = None
        self.elevation = "ground"
        self._sidestep_dir = pygame.Vector2()
        self._sidestep_elapsed = 0.0
        self._sidestep_duration = 0.0
        self._sidestep_stationary = False
        self._next_sidestep_side = -1

    @property
    def sidestepping(self):
        return self._sidestep_duration > 0.0 and self._sidestep_elapsed < self._sidestep_duration

    def start_sidestep(self, direction=(0, 0)):
        """Start or immediately re-trigger a sidestep (moving dir, or alternating left/right)."""
        vec = pygame.Vector2(direction)
        if vec.length_squared() > 0:
            self._sidestep_dir = vec.normalize()
            self._sidestep_stationary = False
        else:
            side = self._next_sidestep_side
            self._next_sidestep_side = -side
            self._sidestep_dir = pygame.Vector2(side, 0)
            self._sidestep_stationary = True
        self._sidestep_elapsed = 0.0
        self._sidestep_duration = self.SIDESTEP_DURATION
        return self._sidestep_dir.copy(), self._sidestep_stationary

    def cancel_sidestep(self):
        self._sidestep_dir.update(0, 0)
        self._sidestep_elapsed = 0.0
        self._sidestep_duration = 0.0
        self._sidestep_stationary = False

    def update_sidestep(self, dt, campus, sprint=False, *, speed_scale=1.0, drift=(0, 0)):
        """Advance an active sidestep with ease-out speed through the collision solver."""
        if not self.sidestepping:
            return False
        self.elevation = getattr(campus, "elevation", "ground")
        step_dt = min(max(float(dt), 0.0), 0.1)
        u0 = min(1.0, self._sidestep_elapsed / self._sidestep_duration)
        self._sidestep_elapsed += step_dt
        u1 = min(1.0, self._sidestep_elapsed / self._sidestep_duration)
        ease0 = 1.0 - (1.0 - u0) ** 3
        ease1 = 1.0 - (1.0 - u1) ** 3
        # Scaled like running, or a dash would be slower than the run it interrupts.
        distance = (self.speed * max(0.05, float(speed_scale)) * (self.sprint_multiplier if sprint else 1)
                    * self.SIDESTEP_DISTANCE_SECONDS * (ease1 - ease0))
        self._move_delta(self._sidestep_dir * distance + pygame.Vector2(drift) * step_dt, campus)
        if self._sidestep_elapsed >= self._sidestep_duration:
            self._sidestep_elapsed = 0.0
            self._sidestep_duration = 0.0
            self._sidestep_dir.update(0, 0)
            self._sidestep_stationary = False
        return True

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

    def move(self, direction, dt, campus, sprint=False, *, speed_scale=1.0, drift=(0, 0)):
        self.elevation = getattr(campus, "elevation", "ground")
        direction = pygame.Vector2(direction)
        velocity = pygame.Vector2(drift)
        if direction.length_squared():
            velocity += (direction.normalize() * self.speed * max(0.05, float(speed_scale))
                         * (self.sprint_multiplier if sprint else 1))
        # Resolve input and external forces together, so opposite forces cannot
        # pull the character away from a wall after the input has hit it.
        self._move_delta(velocity * min(max(dt, 0), 0.1), campus)

    def _move_delta(self, delta, campus):
        delta = pygame.Vector2(delta)
        if not delta.length_squared():
            return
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
                # Moving away from a slanted wall can still hit the next
                # pixel before clearing the current row. Keep the unblocked
                # component, still checking the whole path to it.
                if remaining.x and remaining.y:
                    for axis in (0, 1):
                        via = self.position.copy()
                        via[axis] += remaining[axis]
                        if can_move_to(via):
                            commit_position(via)
                            break
                self._contact_normal = None
                break
            self._contact_map, self._contact_normal = campus, normal
            slide_along(remaining, normal)
