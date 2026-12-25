"""The traffic lights in front of 小吃部, which turn red just as one walks up.

The real ones went on in September 2026 and kept walkers waiting for 75 seconds.
Nobody is held back here either: crossing on red only starts the wait again.
"""
import math

import pygame

from .achievements import RED_LIGHT_WAIT
from .settings import DEFAULT_RED_LIGHT_SECONDS
from .traffic_light_art import POSTS, signal_light


class TrafficLight:
    NEAR = 45  # World units from the middle of the junction, just short of the crossings.
    FAR = 60  # Going further than this is leaving; the next visit waits from the start.
    GREEN = 20  # Seconds that walkers get.
    YELLOW = 3  # Drivers see yellow for the last seconds of the walkers' red.

    def __init__(self, campus, red_seconds=DEFAULT_RED_LIGHT_SECONDS):
        self.posts = [shape for shape in campus.render_shapes if shape.kind == "圍欄障壁" and shape.name in POSTS]
        self.feet = [pygame.Vector2(post.lines[0][0][0]) for post in self.posts]
        self.centre = sum(self.feet, pygame.Vector2())/max(1, len(self.feet))
        self.red_seconds = red_seconds
        self.leave()

    def leave(self):
        """Nobody is here: walkers have green, without a countdown."""
        self.walkers = "green"
        self.left = None
        self.corner = None

    @property
    def waiting(self):
        """Whether the player is at the junction while walkers have red."""
        return self.walkers == "red"

    @property
    def cars(self):
        if self.walkers == "green":
            return "red"
        return "yellow" if self.left <= self.YELLOW else "green"

    @property
    def seconds(self):
        """The number on the sign, or None while it is dark."""
        return None if self.left is None else math.ceil(self.left)

    def update(self, dt, position, progress):
        """Run the lights for one frame while the player is outdoors."""
        distance = self.centre.distance_to(position) if self.feet else math.inf
        if distance > (self.NEAR if self.left is None else self.FAR):
            self.leave()
            return
        corner = min(range(len(self.feet)), key=lambda k: self.feet[k].distance_squared_to(position))
        if self.left is None or self.waiting and corner != self.corner:
            self.walkers, self.left = "red", self.red_seconds
        self.corner = corner
        self.left -= max(0, min(dt, .1))
        if self.left > 0:
            return
        if self.waiting:
            progress.unlock_achievement(RED_LIGHT_WAIT)
            self.walkers, self.left = "green", self.GREEN
        else:
            self.walkers, self.left = "red", self.red_seconds

    def lamps(self):
        """What to draw over the posts right now."""
        return [signal_light(post, self.cars, self.walkers, self.seconds) for post in self.posts]
