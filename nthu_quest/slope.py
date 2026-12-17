"""The one-time slip down the curved stairs beside Hua Dorm."""
import pygame

from .achievements import TWO_ONE_SLOPE


class SlopeSlide:
    REACH = 7  # The steps themselves extend about four units from the centre.

    def __init__(self, campus):
        self.campus = campus
        stairs = next((s for s in campus.render_shapes if s.kind == "階梯" and s.id == "path230"), None)
        self.bounds = stairs.bounds.inflate(self.REACH * 2, self.REACH * 2) if stairs else pygame.Rect(0, 0, 0, 0)
        self.path = [pygame.Vector2(p) for p in stairs.lines[0][0]] if stairs else []
        # The SVG runs uphill from the Shui Mu end.
        if self.path and self.path[0].y > self.path[-1].y:
            self.path.reverse()
        self.targets = []

    @property
    def active(self):
        return bool(self.targets)

    def _start(self, player):
        pos = player.position
        if not self.bounds.collidepoint(pos) or self.campus.elevation != "ground":
            return False
        # Join at the closest point, including when entering halfway down.
        best = self.REACH ** 2
        targets = []
        for i, (a, b) in enumerate(zip(self.path, self.path[1:])):
            edge = b - a
            t = max(0, min(1, (pos - a).dot(edge) / edge.length_squared()))
            entry = a.lerp(b, t)
            distance = pos.distance_squared_to(entry)
            if distance <= best:
                best = distance
                targets = [entry, *self.path[i + 1:]]
        # Walking past the foot of the stairs should not pull anyone uphill.
        if not targets or targets[0].distance_to(self.path[-1]) < 12:
            return False
        if not all(self.campus.can_move(a, b, player.radius)
                   for a, b in zip([pos, *targets], targets)):
            return False
        player.cancel_sidestep()
        player._contact_normal = None
        self.targets = targets
        self.speed = 55.0
        return True

    def update(self, player, progress, dt):
        """Return whether the slide takes the place of normal movement this frame."""
        if TWO_ONE_SLOPE.id in progress.achievements or (not self.active and not self._start(player)):
            return False
        dt = max(0, min(dt, 0.1))
        self.speed = min(170, self.speed + 165 * dt)
        remaining = self.speed * dt
        while self.targets:
            target = self.targets[0]
            distance = player.position.distance_to(target)
            if distance > remaining:
                player.position.move_towards_ip(target, remaining)
                break
            player.position.update(self.targets.pop(0))
            remaining -= distance
        if not self.active:
            progress.unlock_achievement(TWO_ONE_SLOPE)
        return True
