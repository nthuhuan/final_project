"""The traffic lights in front of 小吃部, which turn red just as one walks up.

The real ones went on in September 2026 and first kept walkers waiting for 75
seconds. The wait is shorter here, but nobody gets across before it is over.
"""
import math

import pygame

from .achievements import RED_LIGHT_WAIT
from .settings import DEFAULT_RED_LIGHT_SECONDS
from .traffic_light_art import POSTS, signal_light

CROSSING = "斑馬線"


class TrafficLight:
    NEAR = 45  # World units from the middle of the junction, just short of the crossings.
    FAR = 60  # Going further than this is leaving; the next visit waits from the start.
    GREEN = 20  # Seconds that walkers get.
    YELLOW = 3  # Drivers see yellow for the last seconds of the walkers' red.
    STRIPES = 6  # The stripes reach about this far to either side of a crossing's middle line.
    SPECK = 40  # Smaller patches beside the asphalt are seams of the map, nowhere to stand.

    def __init__(self, campus, red_seconds=DEFAULT_RED_LIGHT_SECONDS):
        self.campus = campus
        self.posts = [shape for shape in campus.render_shapes if shape.kind == "圍欄障壁" and shape.name in POSTS]
        self.feet = [pygame.Vector2(post.lines[0][0][0]) for post in self.posts]
        self.centre = sum(self.feet, pygame.Vector2())/max(1, len(self.feet))
        self.red_seconds = red_seconds
        self.area = pygame.Rect(0, 0, 2*self.FAR+1, 2*self.FAR+1)
        self.area.center = round(self.centre.x), round(self.centre.y)
        self.junction = self._junction() if self.posts else pygame.Mask(self.area.size)
        self.kerbs = self._kerbs() if self.posts else pygame.Mask(self.area.size)
        self.leave()

    def _junction(self):
        """The crossings with everything between them: closed while walkers have red."""
        ends = [pygame.Vector2(point) for shape in self.campus.render_shapes if shape.name == CROSSING
                for line, _ in shape.lines for point in line if self.centre.distance_to(point) < self.NEAR]
        ring = [point-self.area.topleft
                for point in sorted(ends, key=lambda end: math.atan2(*(end-self.centre).yx))]
        picture = pygame.Surface(self.area.size, pygame.SRCALPHA)
        if len(ring) > 2:
            pygame.draw.polygon(picture, "white", ring)
            pygame.draw.lines(picture, "white", True, ring, 2*self.STRIPES+1)
            for corner in ring:
                pygame.draw.circle(picture, "white", corner, self.STRIPES)
        return pygame.mask.from_surface(picture)

    def _kerbs(self):
        """Ground around the junction where one can stand without being on the road."""
        ground, kerbs = pygame.Mask(self.area.size), pygame.Mask(self.area.size)
        ground.draw(self.campus.walkable, (-self.area.x, -self.area.y))
        for shape in self.campus.render_shapes:
            if shape.kind == "road":
                ground.erase(shape.mask, (shape.bounds.x-self.area.x, shape.bounds.y-self.area.y))
        for patch in ground.connected_components(self.SPECK):
            kerbs.draw(patch, (0, 0))
        return kerbs

    def _on(self, mask, position):
        x, y = round(position[0])-self.area.x, round(position[1])-self.area.y
        return 0 <= x < self.area.w and 0 <= y < self.area.h and bool(mask.get_at((x, y)))

    def crossing(self, position):
        """Whether somebody at this place is between the lights."""
        return self._on(self.junction, position)

    def stops(self, start, end):
        """Whether this step would run the red light.

        That is entering the junction, or stepping off the kerb right beside it.
        Whoever was on the way across when the light changed may still finish."""
        if not self.waiting or self.crossing(start):
            return False
        return self.crossing(end) or (self._on(self.kerbs, start) and self.area.collidepoint(end)
                                      and not self._on(self.kerbs, end))

    def hold(self, player, before):
        """Take back what this frame's move does against the red light. Returns whether it did anything."""
        goal = player.position.copy()
        if not self.stops(before, goal):
            return False
        self.held = True
        low, high = 0.0, 1.0
        for _ in range(8):
            middle = (low+high)/2
            place = before.lerp(goal, middle)
            # The move itself may have gone round a corner that the straight line cuts.
            if self.stops(before, place) or not self.campus.can_stand(place, player.radius):
                high = middle
            else:
                low = middle
        reached = before.lerp(goal, low)
        # Keys pressed at an angle still lead along the edge.
        for side in (pygame.Vector2(goal.x, reached.y), pygame.Vector2(reached.x, goal.y)):
            if side != reached and not self.stops(reached, side) and self.campus.can_move(reached, side, player.radius):
                reached = side
                break
        player.position.update(reached)
        return True

    def leave(self):
        """Nobody is here: walkers have green, without a countdown."""
        self.walkers = "green"
        self.left = None
        self.held = False  # Whether the red light already stopped the player.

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
        if self.left is None:
            self.walkers, self.left = "red", self.red_seconds
        self.left -= max(0, min(dt, .1))
        if self.left > 0:
            return
        self.held = False
        if self.waiting:
            progress.unlock_achievement(RED_LIGHT_WAIT)
            self.walkers, self.left = "green", self.GREEN
        else:
            self.walkers, self.left = "red", self.red_seconds

    def lamps(self):
        """What to draw over the posts right now."""
        return [signal_light(post, self.cars, self.walkers, self.seconds) for post in self.posts]
