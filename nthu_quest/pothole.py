"""The one-time spill over a pothole that opens up under a ridden scooter."""
from random import Random

import pygame

from .achievements import POTHOLE


class PotholeSpill:
    RIDE = (500, 1500)  # Map units of brisk riding on asphalt before the hole.
    BRISK = 1.2  # In walking speeds; a slow wheel would just bump through.
    FRONT_WHEEL = 5
    CLEARANCE = 16  # Free road needed ahead, so nobody is thrown into a wall.
    SKID = 8  # The rider lands beside the line on which the scooter rolls on.
    SKID_ANGLE = 25
    SKID_SECONDS = .35
    SECONDS = 1.1

    def __init__(self, rental, rng=None):
        self.rental = rental
        self.rng = rng or Random()
        self.left = self.rng.uniform(*self.RIDE)
        self.hole = None  # Where the road broke; it stays there for this session.
        self.elapsed = self.SECONDS
        self.heading = pygame.Vector2(1, 0)

    @property
    def active(self):
        return self.elapsed < self.SECONDS

    def ride(self, player, travelled, progress):
        """Count one frame of riding. Returns True when it throws the rider off."""
        rental = self.rental
        if (POTHOLE.id in progress.achievements or rental.velocity.length() < self.BRISK
                or not rental.roads.on_asphalt(player.position)):
            return False
        self.left -= travelled
        heading = rental.velocity.normalize()
        if self.left > 0 or not rental.roads.can_move(
                player.position, player.position + heading * self.CLEARANCE, player.radius):
            return False
        self.hole = player.position + heading * self.FRONT_WHEEL
        self.heading = heading.rotate(self.rng.choice((-1, 1)) * self.SKID_ANGLE)
        self.elapsed = 0.0
        rental.throw_rider(player)
        progress.unlock_achievement(POTHOLE)
        return True

    def update(self, player, campus, dt):
        """Skid to a stop and sit there. Returns whether this takes the place of walking."""
        if not self.active:
            return False
        dt = max(0, min(dt, .1))
        start, end = (min(t / self.SKID_SECONDS, 1) for t in (self.elapsed, self.elapsed + dt))
        distance = self.SKID * ((1 - start) ** 2 - (1 - end) ** 2)
        if distance > 1e-6:
            player.move(self.heading, dt, campus, speed_scale=distance / (player.speed * dt))
        self.elapsed += dt
        return True
