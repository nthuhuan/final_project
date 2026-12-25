"""Shared drawing for the staff houses and flats of the west yard (西院).

These buildings are old and much repaired: flat roofs coated in patches of
different ages, steel water tanks, stairheads, and walls with rain marks. A
``YardHouse`` cuts one such block out of its traced outline and stands a wall
on every edge that faces the viewer; each building chooses the walls.
"""
import pygame

from .art_types import ART_SCALE
from .block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, facing_edges, tiles
from .plan_canvas import tone


STREAK = "#84827a"
WORN = ("#8f8c84", "#a19d93", "#7d7a73")
DARK_FLECKS = ("#696b6d", "#55575a", "#74736e", "#4c4e51")
RIM = "#f1efe8"
INNER = "#a19e96"
STEEL = ("#c9cfcf", "#eef2f1", "#8a9395")
LEAVES = ("#4d8043", "#719f50", "#35603a", "#97bd63")

VOID = "#34383a"
PANES = ("#56656b", "#6b7a7e", "#495659", "#8a9694")
GLINT = "#b4c6ca"
CURTAIN = "#c4c3b4"
UNIT_SHADOW = "#6d6b66"


# -- Elevations -------------------------------------------------------------

def plaster(width, height, rng, colors, coping, foot, chips=12, marks=9):
    """A weathered wall: small tiles or cement, a coping, rain marks and a dark foot."""
    wall = tiles(width, height, rng, colors, chips)
    streaks(wall, 0, 1, width, marks, rng, tone(colors[3], .94))
    wall.fill(coping, (0, 0, width, 1))
    wall.fill(tone(colors[3], .9), (0, 1, width, 1))
    wall.fill(foot, (0, height-2, width, 2))
    return wall


def streaks(wall, x, y, w, rows, rng, color=STREAK):
    """Rain marks below a coping or a sill."""
    for _ in range(max(1, w//4)):
        wall.fill(tone(color, rng.uniform(1, 1.12)), (x+rng.randrange(max(1, w)), y, 1, rng.randint(2, max(2, rows))))


def window(wall, x, y, w, h, rng, frame, sill=None, leaf=3):
    """Sliding leaves of glass and curtain in a thin frame."""
    wall.fill(frame, (x, y, w, h))
    for left in range(x+1, x+w-1, leaf+1):
        columns = min(leaf, x+w-1-left)
        wall.fill(CURTAIN if rng.random() < .16 else rng.choice(PANES), (left, y+1, columns, h-2))
        if rng.random() < .35:
            wall.fill(GLINT, (left, y+1, 1, 1))
    if sill:
        wall.fill(sill, (x-1, y+h, w+2, 1))


def bars(wall, x, y, w, h, color, step=2):
    """An iron grille over a window."""
    for column in range(x+1, x+w-1, step):
        wall.fill(color, (column, y, 1, h))
    wall.fill(color, (x, y+h//2, w, 1))


def cooler(wall, x, y):
    """An outdoor unit on brackets, with its shadow."""
    wall.fill(UNIT_SHADOW, (x+1, y+1, 4, 3))
    wall.fill(AC, (x, y, 4, 3))
    wall.fill(AC_SHADE, (x+3, y, 1, 3))
    wall.fill(AC_FAN, (x+1, y+1, 1, 1))


def pipe(wall, x, color="#e9e8e0", top=2):
    """A rainwater pipe with its shaded side."""
    wall.fill(color, (x, top, 1, wall.get_height()-top-1))
    wall.fill(tone(color, .68), (x+1, top, 1, wall.get_height()-top-1))


# -- Buildings --------------------------------------------------------------

class YardHouse(BlockBuilding):
    """One flat-roofed block of height ``TOP`` on a traced ``OUTLINE``."""
    OUTLINE = ()
    TOP = 0
    ROOM = 12             # Artwork that may stand on the roof.
    SEAL = STREAK
    STEEP = .84           # Light on the walls that turn to the lower left.
    REACH = .6            # How far a wall runs past both its corners.

    def __init__(self, shape, mask, left, right, depth):
        super().__init__(shape, mask, left, right, depth, self.TOP+self.ROOM)
        self.roofs = {"roof": mask}
        self.ring = [(pygame.Vector2(p)-shape.bounds.topleft)*ART_SCALE for p in shape.polygons[0]]

    def heights(self):
        return [(roof, self.TOP) for roof in self.roofs.values()]

    def index(self, corner):
        """The outline index of a traced corner."""
        return min(range(len(self.OUTLINE)), key=lambda i: corner.distance_to(self.OUTLINE[i]))

    def spot(self, x, y, z=None):
        """Canvas pixel of a footprint position, on the roof unless ``z`` is given."""
        return self.canvas.point(*self.plan((x, y)), self.TOP if z is None else z)

    def quad(self, color, *places, z=None):
        pygame.draw.polygon(self.canvas.ink, color, [self.spot(*p, z) for p in places])

    def patch(self, places, color, flecks, share=12):
        """One waterproofed area, with worn spots of its own."""
        zone = self.zone(*(self.plan(p) for p in places))
        self.canvas.stamp(zone, self.TOP, color)
        if zone.count():
            self.scatter(zone, self.TOP, flecks, share)

    def wear(self, x, y, spread, count, colors=WORN):
        for _ in range(count):
            u, v = self.spot(self.rng.gauss(x, spread), self.rng.gauss(y, spread*.6))
            self.canvas.ink.fill(self.rng.choice(colors), (u, v, self.rng.randint(1, 3), 1))

    def kerb(self, a, b, rim=RIM, inner=INNER):
        ink, (u, v), (p, q) = self.canvas.ink, self.spot(*a), self.spot(*b)
        pygame.draw.line(ink, inner, (u, v+1), (p, q+1))
        pygame.draw.line(ink, rim, (u, v), (p, q))

    def tank(self, x, y, radius=4, tall=5, z=None):
        """A round steel tank, lit from the left."""
        ink, (u, v) = self.canvas.ink, self.spot(x, y, z)
        base, light, dark = STEEL
        for k in range(tall):
            pygame.draw.ellipse(ink, dark, (u-radius, v-2-k, 2*radius, 5))
            ink.fill(base, (u-radius+1, v-k, radius, 1))
        pygame.draw.ellipse(ink, base, (u-radius, v-2-tall, 2*radius, 5))
        ink.fill(light, (u-2, v-1-tall, 3, 1))
        self.emit(self.canvas.flush_object, *self.plan((x, y)), "building-roof")

    def head(self, x, y, w, d, tall, front, top, shadow=DARK_FLECKS[1]):
        """A stairhead or low box whose sides follow the house."""
        a, b = self.plan((x, y))
        self.box(a, a+w, b, b+d, self.TOP, tall, top, front, shadow)
        self.emit(self.canvas.flush_object, a, b, "building-roof")

    def bush(self, x, y, size):
        self.shrub(*self.plan((x, y)), size, 0, LEAVES)
        self.emit(self.canvas.flush_object, *self.plan((x, y)))

    def wall(self, index, a, b):
        """The elevation of the edge whose left corner is ``OUTLINE[index]``."""
        raise NotImplementedError

    def height(self, index, a, b):
        return self.TOP

    def walls(self):
        for a, b in facing_edges(self.ring):
            index, slope = self.index(a), (b-a).normalize().y
            self.stand(self.plan(a-(self.REACH, 0)), self.plan(b+(self.REACH, 0)), self.wall(index, a, b), self.height(index, a, b),
                       self.STEEP if slope > .3 else 1.0)

    def finish(self, rim=RIM, inner=INNER, width=1):
        self.canvas.clip(self.mask, self.TOP)
        self.roofline(self.mask, self.TOP, rim, inner, width=width)
        self.emit(self.canvas.flush_roof, self.TOP)
        self.walls()
        self.seal(self.heights(), self.SEAL)
        return self.canvas.props
