"""棒球場休息區與打擊練習場: the dugout by the infield and the long batting shed.

References:
- Google Street View, 2017, from the field at about 24.7963 N, 120.9907 E: the
  dugout's thin metal roof, brown inside, low brick piers and silver railing, and
  the green steel frame and netting of the batting cage behind it.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024: two white panels
  over the dugout, and the navy roof the batting shed has now.

map.svg turns the campus so that real north-east faces the viewer. The infield is
beyond the dugout, so its back and one end show here.
"""
import pygame

from ..block_art import BlockBuilding, assemble, tiles
from ..plan_canvas import tone


# Traced corners of each part, from its own top left corner.
DUGOUT = (24.9, .1), (1.6, 21.3), (31.6, 52.4), (55.0, 30.5)
CAGE = (78.5, 1.2), (.1, 77.6), (22.3, 97.8), (101.9, 21.8)

DUGOUT_TOP = 14
CAGE_EAVE = 18
CAGE_RISE = 5
PANELS = (0, .5), (.54, .86)   # White roof panels, as shares of the way from the field.

WHITE = "#e9e7e0"
WHITE_FLECKS = ("#f3f2ec", "#dcd9d0", "#d0ccc2")
WHITE_RIB = "#d3d0c6"
EDGE = "#f8f7f2"
EDGE_SHADE = "#9d9b93"
GRAVEL = "#6d6b67"
GRAVEL_FLECKS = ("#7b7974", "#5e5c59", "#8a867d")

BRICK = ("#9a5a48", "#8c4f40", "#ad6b56", "#7a4337")
INSIDE = "#4b2620"
BENCH = "#7a4a35"
RAIL = "#d3d8d8"
RAIL_SHADE = "#8f9798"

NAVY = "#39455c"
NAVY_FLECKS = ("#435069", "#313c51", "#4b5870")
NAVY_RIB = "#2f394d"
NAVY_LIGHT = "#6b7a94"
GUTTER = "#a5adb5"
FRAME = "#2f7a5c"
FRAME_LIGHT = "#56a583"
NET_DARK = "#23352f"
NET = "#5a7d6e"
MAT = "#3d8a5f"
FOOT = "#a09b8f"


def ballpark_props(shape, rings, mask):
    """Draw the dugout and the batting shed; [] if either outline has changed."""
    return assemble(shape, ((DUGOUT, _Dugout), (CAGE, _Cage)))


def _dugout_end(width, rng):
    """The end of the dugout: a low pier, the railing and the dark inside."""
    wall = pygame.Surface((width, DUGOUT_TOP), pygame.SRCALPHA)
    wall.fill(INSIDE)
    wall.fill(BENCH, (3, 9, width-8, 1))
    wall.fill(tone(BENCH, .7), (3, 10, width-8, 1))
    for a, b in ((0, 4), (width-9, width)):
        wall.blit(tiles(b-a, DUGOUT_TOP, rng, BRICK, 7), (a, 0))
    for y in (6, 9):
        wall.fill(RAIL, (4, y, width-13, 1))
    for x in range(6, width-9, 4):
        wall.fill(RAIL_SHADE, (x, 6, 1, DUGOUT_TOP-6))
    wall.fill(EDGE, (0, 0, width, 2))
    wall.fill(EDGE_SHADE, (0, 2, width, 1))
    wall.fill(FOOT, (0, DUGOUT_TOP-1, width, 1))
    return wall


def _dugout_back(width, rng):
    wall = tiles(width, DUGOUT_TOP, rng, BRICK, 7)
    for x in (width//5, width*3//5):                   # Two slots for air under the roof.
        wall.fill(INSIDE, (x, 4, 4, 2))
    wall.fill(EDGE, (0, 0, width, 2))
    wall.fill(EDGE_SHADE, (0, 2, width, 1))
    wall.fill(FOOT, (0, DUGOUT_TOP-1, width, 1))
    return wall


class _Dugout(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, DUGOUT[1], DUGOUT[2], 32, DUGOUT_TOP+6)
        self.roofs = {"roof": mask}

    def heights(self):
        return [(self.mask, DUGOUT_TOP)]

    def build(self):
        c, z, w, d = self.canvas, DUGOUT_TOP, self.width, 32
        self.deck(self.mask, z, GRAVEL, GRAVEL_FLECKS, 8)
        for a, b in PANELS:
            self.slab(WHITE, w*a, w*b, 0, d, z)
            for y in range(4, d, 4):
                c.line(WHITE_RIB, (w*a, y, z), (w*b, y, z))
            c.line(EDGE_SHADE, (w*b, 0, z), (w*b, d, z))
        c.clip(self.mask, z)
        self.scatter(self.mask, z, WHITE_FLECKS[1:2], 60)
        self.roofline(self.mask, z, EDGE, EDGE_SHADE, width=1)
        self.emit(c.flush_roof, z)
        self.stand((0, 0), (w, 0), _dugout_end, z)
        self.stand((w, 0), (w, d), _dugout_back, z, .84)
        self.seal(self.heights(), BRICK[1])
        return c.props


def _netting(bays):
    """Green steel frames with a fine net in every bay."""
    def texture(width, rng):
        wall = pygame.Surface((width, CAGE_EAVE), pygame.SRCALPHA)
        wall.fill(NET_DARK)
        wall.fill(MAT, (0, CAGE_EAVE-3, width, 2))
        for y in range(3, CAGE_EAVE-3):
            for x in range(y % 2, width, 2):
                wall.set_at((x, y), pygame.Color(NET if (x+y) % 4 else tone(NET, .8)))
        for _ in range(width//16):                     # A few balls lie on the mat.
            wall.fill("#f0efe6", (rng.randrange(width), CAGE_EAVE-3, 1, 1))
        for k in range(bays+1):
            x = round(k*(width-2)/bays)
            wall.fill(FRAME, (x, 0, 2, CAGE_EAVE))
            wall.fill(FRAME_LIGHT, (x, 0, 1, CAGE_EAVE))
        wall.fill(FRAME, (0, CAGE_EAVE//2, width, 1))
        wall.fill(tone(NAVY, .8), (0, 0, width, 2))
        wall.fill(FOOT, (0, CAGE_EAVE-1, width, 1))
        return wall
    return texture


class _Cage(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, CAGE[2], CAGE[3], 30, CAGE_EAVE+CAGE_RISE+6)
        self.roofs = {"roof": mask}

    def heights(self):
        return [(self.mask, CAGE_EAVE)]

    def build(self):
        c, z, w, d = self.canvas, CAGE_EAVE, self.width, 30
        self.gable(-1, w+1, -1, d+1, z, CAGE_RISE, NAVY, NAVY_RIB, NAVY_LIGHT, flecks=NAVY_FLECKS, share=26)
        c.line(GUTTER, (-1, -1.6, z), (w+1, -1.6, z))
        self.emit(c.flush_roof, z)
        c.face(tone(NAVY, .8), (0, d, z), (0, 0, z), (0, d/2, z+CAGE_RISE-1))
        c.line(NAVY_LIGHT, (0, d, z), (0, d/2, z+CAGE_RISE))
        c.line(NAVY_LIGHT, (0, d/2, z+CAGE_RISE), (0, 0, z))
        self.emit(c.flush_wall, (0, d), (0, 0))
        self.stand((0, 0), (w, 0), _netting(7), z)
        self.stand((0, d), (0, 0), _netting(2), z, .86)
        self.seal(self.heights(), NET_DARK)
        return c.props
