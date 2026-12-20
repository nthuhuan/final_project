"""Short random gusts and repeatable jet departures/returns over the campus."""
import math
from random import Random

import pygame

from .achievements import HAWAII_JET, STRONG_WIND
from .audio import loop_sfx, stop_sfx
from .settings import DEFAULT_PLANE_END, DEFAULT_PLANE_SCALE, DEFAULT_PLANE_SPEED, DEFAULT_PLANE_START
from .sky_art import jet_sprite


class WindGust:
    STRENGTH = 0.70
    WAIT = (12.0, 26.0)  # Seconds of active outdoor play between gusts.
    DURATION = (4.0, 7.0)

    def __init__(self, rng=None):
        self.rng = rng or Random()
        self.wait = self.rng.uniform(*self.WAIT)
        self.remaining = 0.0
        self.duration = 0.0
        self.direction = pygame.Vector2()
        self.elapsed = 0.0
        self._canvas = None

    @property
    def active(self):
        return self.remaining > 0

    def update(self, dt, *, enabled=True):
        if not enabled:
            return
        dt = min(max(dt, 0.0), 0.1)
        if self.active:
            self.elapsed += dt
            self.remaining = max(0.0, self.remaining - dt)
            if not self.active:
                self.wait = self.rng.uniform(*self.WAIT)
        else:
            self.wait -= dt
            if self.wait <= 0:
                # Pick a different direction each time, including diagonal gusts.
                choices = [pygame.Vector2(1, 0).rotate(a) for a in range(0, 360, 45)]
                choices = [v for v in choices if v.distance_squared_to(self.direction) > 0.01]
                self.direction = self.rng.choice(choices)
                self.duration = self.remaining = self.rng.uniform(*self.DURATION)
                self.elapsed = 0.0

    def apply(self, player, campus, progress, dt, direction=(0, 0), *, speed_scale=1.0, drift=None):
        """Combine wind and input before collisions; walls cannot cause alternating pushes."""
        before = player.position.copy()
        if drift is None:
            drift = self.direction * player.speed * self.STRENGTH if self.active else pygame.Vector2()
        if player.sidestepping:
            player.update_sidestep(dt, campus, drift=drift)
        else:
            player.move(direction, dt, campus, drift=drift, speed_scale=speed_scale)
        # A wind entirely blocked by a wall does not count, even if the player
        # walks along that wall. Moving against the wind also counts as being blown.
        if self.active and abs((player.position - before).dot(self.direction)) > 1e-7:
            progress.unlock_achievement(STRONG_WIND)

    def sync_audio(self, *, audible):
        if self.active and audible:
            # Fade the sound at either end; physical force stays exactly 70%.
            gain = min(1.0, self.elapsed / 0.6, self.remaining / 0.7)
            loop_sfx("wind", gain=gain, pan=self.direction.x * 0.3)
        else:
            stop_sfx("wind")

    def draw(self, screen, viewport):
        if not self.active:
            return
        pixel = 3
        size = (math.ceil(viewport.w / pixel), math.ceil(viewport.h / pixel))
        if self._canvas is None or self._canvas.get_size() != size:
            self._canvas = pygame.Surface(size, pygame.SRCALPHA)
        canvas = self._canvas
        canvas.fill((0, 0, 0, 0))
        fade = min(1.0, (self.elapsed + 0.12) / 0.45, self.remaining / 0.5)
        direction = self.direction
        side = direction.rotate(90)
        # Stable scattered seeds; rendering consumes no gameplay randomness.
        for i in range(32):
            x = ((i * 0.618033989) % 1) * (size[0] + 64)
            y = ((i * 0.414213562 + 0.17) % 1) * (size[1] + 64)
            point = pygame.Vector2((x + direction.x * self.elapsed * 92) % (size[0] + 64) - 32,
                                   (y + direction.y * self.elapsed * 92) % (size[1] + 64) - 32)
            end = point + direction * (8 + i % 12)
            colour = (219, 235, 224, round((70 + i % 4 * 18) * fade))
            pygame.draw.line(canvas, colour, point, end)
            if i % 4 == 0:
                # A short stepped curl at the trailing end of a wisp.
                pygame.draw.lines(canvas, colour, False,
                                  [point, point - direction * 2 + side * 2,
                                   point - direction * 5 + side * 2])
            if i % 5 == 0:
                leaf = point + side * (4 * math.sin(self.elapsed * 5 + i))
                colour = ((170, 155, 87, round(185 * fade)) if i % 2 else
                          (131, 165, 105, round(185 * fade)))
                pygame.draw.polygon(canvas, colour, [leaf - direction * 2, leaf + side,
                                                     leaf + direction * 2, leaf - side])
        screen.blit(pygame.transform.scale(canvas, viewport.size), viewport.topleft)


class CampusPlane:
    FIRST_WAIT = (16.0, 32.0)
    WAIT = (24.0, 52.0)
    BASE_WIDTH = 158

    def __init__(self, rng=None, *, speed=DEFAULT_PLANE_SPEED, scale=DEFAULT_PLANE_SCALE,
                 start=DEFAULT_PLANE_START, end=DEFAULT_PLANE_END):
        self.rng = rng or Random()
        self.speed = speed
        self.width = round(self.BASE_WIDTH * scale)
        self.start, self.end = start, end
        self.wait = self.rng.uniform(*self.FIRST_WAIT)
        self.fraction = 0.0
        self.outbound = True
        self.active = False

    def _path(self, viewport):
        # At an edge, allow the whole sprite to enter/leave the screen.
        margin = self.width / 2 + 24

        def point(p, other):
            x, y = p
            pos = pygame.Vector2(viewport.left + viewport.w * x, viewport.top + viewport.h * y)
            if x != other[0] and x in (0, 1):
                pos.x += margin if x else -margin
            if y != other[1] and y in (0, 1):
                pos.y += margin if y else -margin
            return pos

        return point(self.start, self.end), point(self.end, self.start)

    def summon(self, viewport):
        """Skip the offscreen approach, including on vertical and diagonal routes."""
        self.active = self.outbound = True
        start, end = self._path(viewport)
        self.fraction = 0.0
        for a, b, edge, far in ((start.x, end.x, viewport.left, viewport.right),
                                (start.y, end.y, viewport.top, viewport.bottom)):
            if a < edge or a > far:
                inset = self.width / 2 + 12
                target = edge + inset if a < edge else far - inset
                self.fraction = max(self.fraction, min(0.5, (target - a) / (b - a)))

    def update(self, dt, viewport, *, enabled=True):
        if not enabled:
            return
        # No collision substeps here. Count the full frame even on slow map redraws.
        dt = max(dt, 0.0)
        if not self.active:
            self.wait -= dt
            if self.wait > 0:
                return
            dt = -self.wait
            self.active = True
            self.fraction = 0.0
        start, end = self._path(viewport)
        distance = start.distance_to(end)
        self.fraction = self.fraction + self.speed * dt / distance if distance else 1.0
        if self.fraction >= 1.0:
            self.fraction = 1.0
            self.active = False
            self.outbound = not self.outbound
            self.wait = self.rng.uniform(*self.WAIT)

    def frame(self, viewport):
        start, end = self._path(viewport)
        if not self.outbound:
            start, end = end, start
        direction = end - start
        facing_left = direction.x < 0
        angle = math.degrees(math.atan2(direction.y, abs(direction.x)))
        sprite = jet_sprite(facing_left, self.width, round(angle if facing_left else -angle))
        center = start.lerp(end, self.fraction)
        return sprite, sprite.get_rect(center=(round(center[0]), round(center[1])))

    def sync_audio(self, viewport, *, audible):
        if self.active and audible:
            _, rect = self.frame(viewport)
            pan = (rect.centerx - viewport.centerx) / max(1, viewport.w / 2)
            gain = math.sin(math.pi * self.fraction) ** 1.5
            loop_sfx("plane", gain=gain, pan=pan * 0.8)
        else:
            stop_sfx("plane")

    def draw(self, screen, viewport, progress=None):
        if not self.active:
            return False
        sprite, rect = self.frame(viewport)
        visible = rect.clip(viewport)
        if not visible.w or not visible.h:
            return False
        # Count actual opaque jet pixels, not the transparent sprite corners.
        seen = bool(sprite.subsurface(visible.move(-rect.x, -rect.y)).get_bounding_rect().w)
        old_clip = screen.get_clip()
        screen.set_clip(viewport)
        screen.blit(sprite, rect)
        screen.set_clip(old_clip)
        if seen and self.outbound and progress is not None:
            progress.unlock_achievement(HAWAII_JET)
        return seen
