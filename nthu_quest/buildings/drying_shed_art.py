"""義齋曬衣場: a long shed of brown slats where washing hangs in the draught.

References:
- Google Street View from the lane beside 義齋, at about 24.7909 N, 120.9940 E:
  slatted walls on steel posts, laundry behind them, orange boards that lean in
  the open end and a notice on the slats.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roof: cream
  sheets, then pale green ones with open joints over the right quarter.

map.svg turns the campus so that real north-east faces the viewer. The open end
is on the left and 義齋 stands behind the viewer's right.
"""
import pygame

from ..block_art import BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = (93.7, .2), (109.2, 17.5), (14.5, 94.2), (.7, 76.2)
LEFT, RIGHT, DEPTH = OUTLINE[2], OUTLINE[1], 22.7

EAVE = 14
RISE = 5
BAY = 15              # From one steel post to the next.
JOINTS = .70, .815, .905       # Open joints between the last sheets, as shares of the length.

CREAM = "#dcd6bd"
CREAM_FLECKS = ("#e6e1cb", "#d0c9ae", "#c3bb9f")
GREEN = "#c6d3a4"
GREEN_FLECKS = ("#d3deb5", "#b7c592", "#aebc8a")
RIB = "#c2bb9f"
GREEN_RIB = "#aab889"
RIDGE = "#f0ecdb"
GUTTER = "#8f8f84"
GAP = "#494338"

SLATS = ("#7a4636", "#8a5341", "#6b3c30", "#955d47")
INSIDE = "#2e2724"
POST = "#8e9491"
POST_LIGHT = "#b9bfba"
WASHING = ("#e8e6de", "#5c7fa8", "#c4565a", "#e5c65f", "#7fa38a", "#3f4a63", "#d99bb0")
BOARD = ("#d98a4b", "#b96f3a", "#e6a465")
NOTICE = "#f1efe6"
FOOT = "#a7a397"


def drying_shed_props(shape, rings, mask):
    """Build the shed on its traced outline; [] for any other outline."""
    return _Shed(shape, mask).build() if same_outline(rings, OUTLINE) else []


def _slats(width, rng):
    """Level boards with gaps, washing behind them and posts in front."""
    wall = pygame.Surface((width, EAVE), pygame.SRCALPHA)
    wall.fill(INSIDE)
    x = 3
    while x < width-4:                                 # Shirts and towels on one line.
        w, h = rng.randint(2, 4), rng.randint(5, 8)
        if rng.random() < .72:
            color = rng.choice(WASHING)
            wall.fill(color, (x, 3, w, h))
            wall.fill(tone(color, .78), (x+w-1, 3, 1, h))
        x += w+rng.randint(1, 3)
    for y in range(2, EAVE-1, 3):
        wall.fill(SLATS[y//3 % 2], (0, y+1, width, 2 if y > 6 else 1))
        for _ in range(width//9):
            wall.fill(rng.choice(SLATS[2:]), (rng.randrange(width), y+1, rng.randint(2, 6), 1))
    for x in range(0, width, round(BAY*width/122) or 1):
        wall.fill(POST, (x, 0, 2, EAVE))
        wall.fill(POST_LIGHT, (x, 0, 1, EAVE))
    wall.fill(tone(SLATS[2], .7), (0, 0, width, 2))
    wall.fill(FOOT, (0, EAVE-1, width, 1))
    if width > 40:
        wall.fill(NOTICE, (width//3, 5, 4, 4))
        wall.fill(SLATS[2], (width//3+1, 6, 2, 1))
    return wall


def _open_end(width, rng):
    """The end that stands open, with boards leaning beside the way in."""
    wall = pygame.Surface((width, EAVE), pygame.SRCALPHA)
    wall.fill(INSIDE)
    wall.fill(WASHING[0], (width//2, 4, 2, 5))
    wall.fill(WASHING[1], (width//2+3, 4, 2, 6))
    for k, color in enumerate(BOARD):
        wall.fill(color, (2+k, 5-k, 1, EAVE-5+k))
    for x in (0, width-1):
        wall.fill(POST_LIGHT, (x, 0, 1, EAVE))
    wall.fill(tone(SLATS[2], .7), (0, 0, width, 2))
    wall.fill(FOOT, (0, EAVE-1, width, 1))
    return wall


class _Shed(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, LEFT, RIGHT, DEPTH, EAVE+RISE+6)
        self.roofs = {"roof": mask}

    def heights(self):
        return [(self.mask, EAVE)]

    def build(self):
        c, w = self.canvas, self.width
        self.roof()
        c.face(tone(SLATS[0], .8), (0, DEPTH, EAVE), (0, 0, EAVE), (0, DEPTH/2, EAVE+RISE-1))
        c.line(RIDGE, (0, DEPTH, EAVE), (0, DEPTH/2, EAVE+RISE))
        c.line(RIDGE, (0, DEPTH/2, EAVE+RISE), (0, 0, EAVE))
        self.emit(c.flush_wall, (0, DEPTH), (0, 0))
        self.stand((0, 0), (w, 0), _slats, EAVE)
        self.stand((0, DEPTH), (0, 0), _open_end, EAVE, .88)
        self.seal(self.heights(), SLATS[2])
        return c.props

    def roof(self):
        c, w = self.canvas, self.width
        c.face(GAP, (-1, -1, EAVE), (w+1, -1, EAVE), (w+1, DEPTH/2, EAVE+RISE), (w+1, DEPTH+1, EAVE),
               (-1, DEPTH+1, EAVE), (-1, DEPTH/2, EAVE+RISE))
        ends = [-1, *(w*t for t in JOINTS), w+1]
        for k, (a, b) in enumerate(zip(ends, ends[1:])):
            color, ribs, flecks = (GREEN, GREEN_RIB, GREEN_FLECKS) if k else (CREAM, RIB, CREAM_FLECKS)
            self.gable(a+(1.5 if k else 0), b, -1, DEPTH+1, EAVE, RISE, color, ribs, RIDGE, flecks=flecks, share=22)
        c.line(GUTTER, (-1, -1.6, EAVE), (w+1, -1.6, EAVE))
        self.emit(c.flush_roof, EAVE)
