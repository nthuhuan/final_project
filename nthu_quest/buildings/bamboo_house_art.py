"""原住民族科學發展中心（竹屋）: bamboo houses joined by a roofed corridor.

References:
- A visitor's photo sphere on Google Maps in the forecourt, at about 24.79648 N,
  120.99433 E: the main house with its skirt roof of split bamboo, the dark arched
  roof and clerestory above it, bamboo walls over a white base, brown doors, dark
  steel posts, and the fire extinguishers by the walls.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roofs of the
  second house, the link and the corridor.

map.svg turns the campus so that real north-east faces the viewer: the main house
is in front, the corridor runs up the left side and the second house lies across
the far end. The photographed front, with its door, is drawn towards the viewer.
"""
import math

import pygame

from ..block_art import BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = (
    (90.2, 1.1), (92.6, 21.6), (79.9, 23.0), (80.3, 36.1), (48.8, 37.9), (48.4, 56.2), (39.9, 62.6), (39.9, 66.1),
    (23.3, 72.2), (23.0, 80.6), (97.2, 81.4), (97.9, 106.8), (90.9, 117.8), (100.8, 117.8), (102.5, 136.2),
    (23.0, 138.3), (22.3, 164.4), (4.9, 165.5), (.7, 4.3),
)
LEFT, RIGHT, DEPTH = (1, 165), (103, 165), 164

# Heights in art pixels.
EAVE = 13             # The skirt roof of the main house,
SKIRT = 18            # ... where it meets the clerestory,
CROWN = 26            # ... and the ends of the arched roof.
ARCH = 5
FAR_EAVE, FAR_RISE = 14, 6
LINK = 11
WALK, WALK_RISE = 12, 3

# The clerestory in plan stations: x, x, d, d.
UPPER = 38, 86, 46, 70

BAMBOO = "#c1894a"
BAMBOO_RIB = "#9a6735"
BAMBOO_FLECKS = ("#d09a58", "#b27b40", "#dcae6c", "#8f6034")
AGED = "#8d5b45"      # The older roofs have turned brown.
AGED_RIB = "#744836"
AGED_FLECKS = ("#9b6850", "#7f5140", "#a9775b", "#6b4334")
RIDGE = "#d9b27a"
AGED_RIDGE = "#b58768"
GUTTER = "#3b2f2b"

ARCH_ROOF = "#5b4640"
ARCH_RIB = "#4b3934"
ARCH_LIGHT = "#806259"
FASCIA = "#2c2829"

STRIPS = ("#c48a45", "#b67c3b", "#d39a54", "#a86f34")
STRIP_GAP = "#7e5229"
NODE = "#94622f"
POST = "#2b2725"
POST_LIGHT = "#51484a"
BASE = "#d9d8d1"
BASE_SHADE = "#b3b1a9"
DOOR = "#6b3524"
DOOR_LIGHT = "#874633"
FRAME = "#262a2c"
GLASS = "#3d4b4c"
GLASS_LIGHT = "#86a09a"
DEEP = "#1f1b1a"
EXTINGUISHER = "#c23a2e"
FLOOR = "#77787a"


def bamboo_house_props(shape, rings, mask):
    """Build the houses on their traced outline; [] for any other outline."""
    return _BambooHouse(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _strips(wall, x, y, w, h, rng):
    """Upright split bamboo: one pole per two columns, with a node here and there."""
    for i in range(w):
        wall.fill(rng.choice(STRIPS) if i % 2 == 0 else STRIP_GAP, (x+i, y, 1, h))
    for _ in range(w*h//14):
        wall.fill(NODE, (x+rng.randrange(0, w, 2), y+rng.randrange(h), 1, 1))


def _window(wall, x, y, w, h):
    wall.fill(FRAME, (x, y, w, h))
    wall.fill(GLASS, (x+1, y+1, w-2, h-2))
    wall.fill(GLASS_LIGHT, (x+1, y+1, max(1, (w-2)//2), 1))


def _house_wall(tall, door=None, windows=(), posts=(), red=()):
    """Bamboo over a white base; places are shares of the width."""
    def texture(width, rng):
        wall = pygame.Surface((width, tall), pygame.SRCALPHA)
        _strips(wall, 0, 0, width, tall-5, rng)
        wall.fill(BASE, (0, tall-5, width, 5))
        wall.fill(BASE_SHADE, (0, tall-5, width, 1))
        for share in windows:
            _window(wall, round(share*width)-3, 3, 7, tall-8)
        if door is not None:
            x = round(door*width)-5
            wall.fill(FRAME, (x, 3, 10, tall-3))
            wall.fill(DOOR, (x+1, 4, 8, tall-4))
            wall.fill(DOOR_LIGHT, (x+1, 4, 1, tall-4))
            wall.fill(FRAME, (x+5, 4, 1, tall-4))
            wall.set_at((x+6, tall-5), pygame.Color(RIDGE))
        for share in red:
            wall.fill(EXTINGUISHER, (round(share*width), tall-4, 2, 3))
        for y, light in ((0, .45), (1, .6), (2, .8)):  # Deep shade under the eaves.
            for x in range(width):
                wall.set_at((x, y), tone(wall.get_at((x, y)), light))
        for share in posts:
            x = min(width-2, round(share*width))
            wall.fill(POST, (x, 0, 2, tall))
            wall.fill(POST_LIGHT, (x, 2, 1, tall-2))
        wall.fill(FLOOR, (0, tall-1, width, 1))
        return wall
    return texture


def _clerestory(width, rng):
    """A band of dark glass between two panels of bamboo."""
    tall = CROWN-SKIRT
    wall = pygame.Surface((width, tall), pygame.SRCALPHA)
    _strips(wall, 0, 0, width, tall, rng)
    a, b = 7, width-14
    wall.fill(FRAME, (a, 0, b-a, tall))
    for x in range(a+1, b-1, 7):
        wall.fill(GLASS, (x, 2, min(6, b-1-x), tall-3))
        wall.fill(GLASS_LIGHT, (x+1, tall-3, 3, 1))
        wall.fill("#5f7f5c", (x+3, 3, 2, 1))           # Trees mirrored in the glass.
    wall.fill(FASCIA, (0, 0, width, 1))
    return wall


def _open_walk(width, rng):
    """The corridor's end: posts, and shade between them."""
    wall = pygame.Surface((width, WALK), pygame.SRCALPHA)
    wall.fill(DEEP)
    wall.fill(FLOOR, (0, WALK-3, width, 3))
    wall.fill(tone(FLOOR, .7), (0, WALK-4, width, 1))
    for x in (0, width-2):
        wall.fill(POST, (x, 0, 2, WALK))
        wall.fill(POST_LIGHT, (x, 1, 1, WALK-1))
    wall.fill(GUTTER, (0, 0, width, 1))
    return wall


# -- The houses -------------------------------------------------------------

class _BambooHouse(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, LEFT, RIGHT, DEPTH, CROWN+ARCH+10)
        self.roofs = self.share(
            walk=((-9, -9), (21.5, -9), (21.5, 128), (-9, 128)),
            main=((21.5, 20), (120, 20), (120, 85.5), (21.5, 85.5)),
            link=((21.5, 85.5), (52, 85.5), (52, 128), (21.5, 128)),
            far=())

    def heights(self):
        tops = {"walk": WALK, "main": EAVE, "link": LINK, "far": FAR_EAVE}
        return [(roof, tops[name]) for name, roof in self.roofs.items()]

    def between(self, i, j, texture, height, light=1.0):
        """A wall between two traced corners, with a spare column at each end."""
        (a, d), (b, e) = self.plan(OUTLINE[i]), self.plan(OUTLINE[j])
        self.stand((a-1, d), (b+1, e), texture, height, light)

    def build(self):
        self.main_house()
        self.corridor()
        self.link()
        self.far_house()
        self.seal(self.heights(), STRIP_GAP)
        return self.canvas.props

    def main_house(self):
        c = self.canvas
        x0, x1, d0, d1 = UPPER
        self.arched_roof()
        self.stand((x0, d0), (x1, d0), _clerestory, CROWN, 1.0, SKIRT)
        # Four faces of split bamboo fall from the clerestory to the eaves.
        low = (20.5, 25.5), (102.5, 25.5), (102.5, 85), (20.5, 85)
        high = (x0, d0), (x1, d0), (x1, d1), (x0, d1)
        for k, light in ((3, 1.04), (1, .84), (2, .88), (0, 1.0)):
            n = (k+1) % 4
            self.pitch(((*low[k], EAVE), (*low[n], EAVE)), ((*high[k], SKIRT), (*high[n], SKIRT)),
                       tone(BAMBOO, light), tone(BAMBOO_RIB, light), 2.5, BAMBOO_FLECKS, 9)
        for k in (0, 1, 3):
            c.line(RIDGE, (*low[k], EAVE), (*high[k], SKIRT))
        c.line(GUTTER, (20.5, 25, EAVE), (102.5, 25, EAVE))
        c.line(tone(BAMBOO_RIB, .7), (x0, d0-1, SKIRT), (x1, d0-1, SKIRT))
        self.emit(c.flush_roof, EAVE)
        self.between(15, 14, _house_wall(EAVE, .5, (.2, .8), (0, .06, .27, .7, .92, 1), (.09, .36, .66)), EAVE)

    def arched_roof(self):
        """A shallow vault from left to right with a deep dark edge."""
        c, (x0, x1, d0, d1) = self.canvas, UPPER
        a, b = x0-4, x1+4
        for x in range(a, b+1):
            z = CROWN+round(ARCH*math.sin(math.pi*(x-a)/(b-a)))
            color = ARCH_LIGHT if x < a+12 and x % 3 else ARCH_RIB if x % 3 == 0 else ARCH_ROOF
            (u, v), (_, far) = c.point(x, d0-4, z), c.point(x, d1+3, z)
            c.ink.fill(color, (u, far, 1, v-far))
            c.ink.fill(ARCH_LIGHT, (u, far, 1, 1))
            c.ink.fill(BAMBOO, (u, v-1, 1, 1))
            c.ink.fill(FASCIA, (u, v, 1, 2))
        self.emit(c.flush_roof, CROWN)

    def corridor(self):
        c = self.canvas
        self.gable(-1, 22, -1, 128.5, WALK, WALK_RISE, BAMBOO, BAMBOO_RIB, RIDGE, True,
                   flecks=BAMBOO_FLECKS, share=12, step=3)
        self.emit(c.flush_roof, WALK)
        (a, d), (b, _) = self.plan(OUTLINE[17]), self.plan(OUTLINE[16])
        c.face(GUTTER, (a, d, WALK-1), (b, d, WALK-1), ((a+b)/2, d, WALK+WALK_RISE-1))
        self.emit(c.flush_wall, (a, d), (b, d))
        self.between(17, 16, _open_walk, WALK)

    def link(self):
        """The low piece between the corridor and the second house."""
        roof = self.roofs["link"]
        self.deck(roof, LINK, AGED, AGED_FLECKS, 7)
        for d in range(90, 130, 3):
            self.canvas.line(AGED_RIB, (21, d, LINK), (50, d, LINK))
        self.roofline(roof, LINK, AGED_RIDGE, AGED_RIB, self.roofs["walk"], self.roofs["far"], width=1)
        self.emit(self.canvas.flush_roof, LINK)
        self.between(8, 7, _house_wall(LINK, None, (.5,), (0, 1)), LINK)
        self.between(6, 5, _house_wall(LINK), LINK, .92)

    def far_house(self):
        c = self.canvas
        wood = dict(flecks=AGED_FLECKS, share=10, step=3)
        self.gable(-1, 80.5, 126, 162.5, FAR_EAVE, FAR_RISE, AGED, AGED_RIB, AGED_RIDGE, **wood)
        self.gable(80.5, 93, 141, 164.5, FAR_EAVE, FAR_RISE-2, AGED, AGED_RIB, AGED_RIDGE, **wood)
        c.line(GUTTER, (47, 125.5, FAR_EAVE), (80.5, 125.5, FAR_EAVE))
        self.emit(c.flush_roof, FAR_EAVE)
        self.between(4, 3, _house_wall(FAR_EAVE, .72, (.3,), (0, .5, 1), (.55,)), FAR_EAVE)
        self.between(2, 1, _house_wall(FAR_EAVE, None, (.5,), (1,)), FAR_EAVE, .94)
