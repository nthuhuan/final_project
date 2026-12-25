"""創新育成中心（新）: a salmon brick slab behind a low hall of leaning black glass.

Photographs by the architects (九典聯合建築師事務所, 2011-2016) and the university:
https://www.bioarch.com.tw/en/work/nthu-innovation-incubation-center/
https://attractions.site.nthu.edu.tw/p/16-1515-187054.php?Lang=en
The roofs follow the NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2) at 24.78614 N,
120.98897 E, whose outline matches the traced footprint almost exactly.

map.svg turns the campus so that real north faces the viewer, which leaves the
side towards the wetland in view:
- In front, three storeys. Black glass leans out over a balcony towards a deep
  metal eave, above a pale ribbon of windows. The ground floor is a row of white
  blinds and a cafe, then an open undercroft on granite piers at the corner.
  Garden beds and a winding timber deck cover the roof.
- To the left, the white canopy and finned glass hall shared with 清華實驗室.
- Behind, the nine-storey slab: one great glass wall in a brick frame across the
  top two floors, three ribbons of windows, and a recessed fourth floor.
- Between them, a court that opens to the left. Its inner end is roofed by a
  steel lattice and a sheet of dark glass.
The coloured fins wrap the two sides that face away from the viewer, so only
the ones at the corner show.

Plan x runs west along the front and d runs south into the building.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, rim, shade, tone


LOW = 42              # The roof garden, over three storeys.
HEIGHT = 100          # The nine-storey slab, level with 台積館 next door.
LAP = 2               # Spare rows of wall that tuck under a roof's edge.
CROWN = 8
SUNK = 3              # The slab's roof lies this far below its parapet.
SLAB = 132.3          # The plan line of the slab's front wall.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (284.0, 1.0), (1.5, 22.5), (10.0, 128.5), (26.0, 127.5), (34.0, 139.0),
    (65.5, 136.5), (65.0, 127.0), (141.5, 124.5), (147.0, 175.5), (38.5, 181.5),
    (42.0, 219.5), (17.6, 221.5), (20.5, 260.6), (301.0, 239.0),
)
# Stations along the front wall.
LINK = 47             # The shared glass hall ends at the leaning white edge.
CAFE = (180, 214)
UNDERCROFT = (221, 281)
# Rows of the low front, counted down from its roof.
EAVE, SOFFIT, GLASS_TOP, BALCONY, SLAB_EDGE, GROUND = 0, 5, 8, 22, 28, 31
# Rows of the slab's front: the great window, then three ribbons, then the gap.
GREAT = (6, 20)
RIBBONS = (24, 32, 40)
RECESS = 49

BRICK = "#c4907b"
BRICK_JOINT = "#b98672"
BRICK_LIGHT = "#d9a78f"
BRICK_DARK = "#a3705d"
BRICK_DEEP = "#6d483d"
COPING = "#ecc8b5"
LEDGE = "#f0d8c8"
GRANITE = "#62676b"
GRANITE_LIGHT = "#7d8387"
GRANITE_DARK = "#484c50"
LINE = "#34363a"      # Granite strips above and below each ribbon.

GLASS = "#47647c"
GLASS_DARK = "#324658"
GLASS_SKY = "#7a9fb8"
GLASS_PALE = "#b3cad3"
GLASS_LIT = "#dfe3d6"
SASH = "#2c3a47"
MULLION = "#262a2f"
BLACK = "#1c1d20"

BRONZE = "#7b6a5a"
BRONZE_DARK = "#4c433b"
LEAN = "#22302f"      # The black glass that leans out, green against the light.
LEAN_PANE = "#2c3e3d"
LEAN_SKY = "#48605f"
LEAN_CLOUD = "#7f979a"
STRIP = "#c5d0cd"
STRIP_LIGHT = "#e3e8e2"
STRIP_DARK = "#8ba1a6"
METAL = "#8c8179"
METAL_LIGHT = "#b3a89d"
METAL_DARK = "#5c534d"
EAVE_TOP = "#a39e98"
UNDERSIDE = "#1d1a1b"
BLIND = "#dbe2df"
BLIND_SHADE = "#b6c4c3"
ROOM = "#3a4344"
ROOM_LIGHT = "#e6bd74"
WOOD = "#94633c"
PAVING = "#a5a39d"
PAVING_DARK = "#7e7f80"
SIGN = "#3f98a1"
SIGN_RED = "#c8423d"
FINS = ("#e3e7e4", "#4f9d74", "#e6da6c")   # White, green, yellow.

WHITE = "#edebe4"
WHITE_SHADE = "#c8c6be"
HALL_GLASS = "#54737a"
HALL_DARK = "#33484e"
HALL_FIN = "#bfd2d0"
STONE = "#7a665d"
STEEL = "#dde1df"

EAVE_ROOF = "#5f636b"
EAVE_SEAM = "#50545c"
EAVE_LIGHT = "#8b9098"
KERB = "#d3d4cf"
RAIL = "#37312f"
BALUSTER = "#544a47"
DECK = "#8d6e6a"
DECK_SEAM = "#7d605d"
DECK_LIGHT = "#9c7d77"
BED = "#87964a"
BED_EDGE = "#59693a"
BED_LEAVES = ("#9dac58", "#76863f", "#b0bb66", "#687a3c")
BENCH = "#b0775f"
LAMP = "#f5e2a6"
TERRACE = "#9b948a"
TERRACE_BAND = "#86807a"
CANOPY = "#b9bfba"
CANOPY_DARK = "#a5aca8"
TILES = "#cd927b"
ATRIUM = "#4b596a"
ATRIUM_SEAM = "#37434f"
ATRIUM_SKY = "#6c8093"
LATTICE = "#c6c0ac"
LATTICE_DARK = "#4a4743"
COURT_GLASS = "#27333b"
COURT_PANE = "#394b57"
COURT_GROUND = "#77736d"

TAR = "#6d6d70"
TAR_DARK = "#5d5d61"
TAR_LIGHT = "#7b7b7c"
ROOF_WALL = "#d9d8d1"
ROOF_WALL_SHADE = "#a8a7a2"
PIPE = "#6ea3c9"
PIPE_DARK = "#497398"
TANK = "#a0977d"
MACHINE = "#cdd0cd"
MACHINE_SHADE = "#8b9190"
FAN = "#363c40"
FAN_BLADE = "#697276"

HEDGE = ("#93a349", "#a6b457", "#7a8b3d")
HEDGE_DARK = "#5b6a33"
LEAVES = ("#86a04c", "#9fb75c", "#678340")
TRUNK = "#7c6954"
BOARD = "#1b1d1f"
BOARD_TEXT = "#e8e6dc"

# Beds on the roof garden: centre, half-width and half-depth in plan.
BEDS = ((84, 40, 23, 16), (145, 35, 32, 15), (221, 41, 28, 22))
CORNER_BED = ((219, 119), (266, 119), (267, 76), (247, 77), (236, 87), (228, 104))
PENTHOUSE = ((164, 176), (212, 175), (212, 154), (256, 156), (256, 228), (164, 227))
CHILLERS = ((38, 84, 179, 196), (111, 153, 182, 206))

# 創新育成大樓 on the name board: only the weight of each character at this size.
NAME = (("##", "#.", "##"), ("##", ".#", "##"), ("#.", "##", "##"),
        (".#", "##", "#."), ("#.", "##", "##"), ("##", "##", "#."))


def incubation_props(shape, rings, mask):
    """Build the hall on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = []
    for corner in OUTLINE:
        point = min(rings[0], key=lambda p: p.distance_to(corner))
        if point.distance_to(corner) > 1.5:
            return []
        corners.append(point)
    return _Hall(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _brick(wall, rect, rng):
    """Long salmon tiles in faint courses."""
    x0, y0, width, height = rect
    wall.fill(BRICK, rect)
    for y in range(y0+1, y0+height, 2):
        wall.fill(BRICK_JOINT, (x0, y, width, 1))
    for _ in range(width*height//22):
        wall.fill(rng.choice((BRICK_LIGHT, BRICK_JOINT, BRICK_LIGHT, BRICK_DARK)),
                  (x0+rng.randrange(width), y0+rng.randrange(height), 2, 1))


def _granite(wall, rect, rng):
    x0, y0, width, height = rect
    wall.fill(GRANITE, rect)
    for _ in range(width*height//6):
        wall.fill(rng.choice((GRANITE_LIGHT, GRANITE_DARK)),
                  (x0+rng.randrange(width), y0+rng.randrange(height), 1, 1))


def _slab_front(width, rng):
    """Floors four to nine, as they rise behind the roof garden."""
    wall = pygame.Surface((max(1, width), HEIGHT-LOW), pygame.SRCALPHA)
    _brick(wall, (0, 0, width, RECESS), rng)
    wall.fill(COPING, (0, 0, width, 1))
    left, right = 13, width-5
    span = right-left
    # Two storeys of sky-blue glass, deep inside a black frame.
    top, sill = GREAT
    wall.fill(BRICK_DARK, (left, top-2, span, 1))
    wall.fill(BLACK, (left, top-1, span, sill-top+1))
    wall.fill(SASH, (left+1, top, span-2, sill-top))
    cloud = .5
    for x in range(left+2, right-2, 5):
        cloud = max(0, min(1, cloud+rng.uniform(-.4, .4)))
        wide = min(4, right-2-x)
        for y, rows in ((top, 4), (top+5, 5), (top+11, 3)):
            pane = GLASS_SKY if cloud > .35+.25*(y > top) else GLASS if y < top+11 else GLASS_DARK
            wall.fill(pane, (x, y, wide, rows))
            if pane == GLASS_SKY and cloud > .75:
                wall.fill(GLASS_PALE, (x, y, wide, 1 if y > top else 2))
            elif rng.random() < .2:
                wall.fill(SASH, (x, y+rows//2, wide, 1))
    wall.fill(MULLION, (left, sill-4, span, 1))     # The rail along the balcony.
    for x in range(left+1, right, 3):
        wall.fill(MULLION, (x, sill-3, 1, 3))
    wall.fill(LEDGE, (0, sill, width, 1))
    wall.fill(BRICK_LIGHT, (0, sill+1, width, 2))
    wall.fill(BRICK_DARK, (left, sill+3, span, 1))
    # Three ribbons of windows between lines of dark granite.
    for top in RIBBONS:
        wall.fill(LINE, (left, top, span, 5))
        for x in range(left, right, 4):
            pane = rng.choice((GLASS, GLASS, GLASS_SKY, GLASS_DARK))
            if rng.random() < .035:
                pane = GLASS_LIT
            wall.fill(SASH, (x, top+1, 1, 3))
            wall.fill(pane, (x+1, top+1, min(3, right-x-1), 3))
            if x//4 % 3 == 0 and x+4 < right:
                wall.fill(SASH, (x+1, top+2, 3, 1))
    # The brick frame stands proud at both ends, with a slot near the left one.
    for x in (0, 6, right):
        wall.fill(BRICK_LIGHT, (x, 1, 1, RECESS-1))
    wall.fill(BRICK_DEEP, (4, 5, 2, RECESS-5))
    wall.fill(BRICK_DARK, (left-1, 5, 1, RECESS-5))
    # Below its brick edge the slab floats over a recessed floor of dark glass.
    wall.fill(COPING, (0, RECESS-1, width, 1))
    wall.fill(BLACK, (0, RECESS, width, HEIGHT-LOW-RECESS))
    foot = HEIGHT-LOW-2
    for x in range(1, width-1, 5):
        pane = rng.choice((GLASS_DARK, GLASS_DARK, GLASS, COURT_PANE))
        if rng.random() < .16:
            pane = STRIP
        wall.fill(pane, (x, RECESS+3, 4, foot-RECESS-3))
    for x in range(14, width-8, 25):
        wall.fill(WHITE_SHADE, (x, RECESS+2, 2, foot-RECESS-2))
    _granite(wall, (0, foot, width, 2), rng)
    return wall


def _court_wall(width, rng):
    """Dark curtain glass under a granite beam, around the court."""
    wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
    wall.fill(COURT_GLASS)
    for x in range(0, width, 4):
        for y, rows in ((5, 6), (12, 6), (19, 7)):
            if rng.random() < .45:
                wall.fill(COURT_PANE, (x+1, y, 3, rows))
            if rng.random() < .18:
                wall.fill(GLASS, (x+1, y+rng.randrange(3), 3, 2))
        wall.fill(MULLION, (x, 4, 1, 22))
    for y in (11, 18):
        wall.fill(MULLION, (0, y, width, 1))
    _granite(wall, (0, 0, width, 4), rng)
    wall.fill(GRANITE_LIGHT, (0, 0, width, 1))
    wall.fill(METAL_DARK, (0, 26, width, 2))
    wall.fill(BLACK, (0, 28, width, LOW-28))
    for x in range(1, width, 5):
        wall.fill(rng.choice((ROOM, ROOM, COURT_PANE, BLIND_SHADE)), (x, 30, 4, LOW-31))
    for x in range(8, width-3, 19):
        _granite(wall, (x, 28, 4, LOW-28), rng)
    return wall


def _low_front(width, rng):
    """The whole three-storey front, from the shared hall to the undercroft."""
    wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
    wall.fill(UNDERSIDE)
    _leaning_glass(wall, width, rng)
    _shared_hall(wall, rng)
    _ground_floor(wall, width, rng)
    return wall


def _edge(y):
    """Where the hall's leaning white edge stands on one row of the front."""
    return LINK-1+(y-4)*9//24


def _leaning_glass(wall, width, rng):
    # The fins of the west side stand beyond the corner of the glass.
    for x, color, top in zip((width-6, width-4, width-2), FINS, (SOFFIT+4, SOFFIT+1, SOFFIT+1)):
        wall.fill(color, (x, top, 1, SLAB_EDGE-top))
    cloud = 0.0
    for x in range(LINK, width-4, 6):
        cloud = max(0, min(1, cloud+rng.uniform(-.4, .4)))
        split = x//6 % 2
        for k in range(6):
            for y in range(GLASS_TOP, BALCONY):
                # The wall leans out, so it is wider at the eave than at the sill.
                drop = (y-GLASS_TOP)/(BALCONY-GLASS_TOP)
                if not _edge(y)+2 <= x+k <= width-7-5*drop:
                    continue
                color = LEAN if y < GLASS_TOP+3 else LEAN_PANE
                if k == 0:
                    color = BRONZE if y > GLASS_TOP+1 else BRONZE_DARK
                elif y == BALCONY-4 or (split and y == GLASS_TOP+4):
                    color = BRONZE_DARK
                elif y > BALCONY-4:
                    color = LEAN
                elif cloud > .35 and (y+k//2+round(cloud*6)) % 9 < 3:
                    color = LEAN_CLOUD if cloud > .8 and k in (2, 3) else LEAN_SKY
                wall.set_at((x+k, y), pygame.Color(color))
    # A faint grid on the underside of the eave.
    for x in range(LINK+6, width-3, 12):
        wall.fill(BRONZE_DARK, (x, SOFFIT+1, 1, 2))
    # The pale ribbon below the glass, behind its railing.
    for x in range(LINK+9, width-11, 6):
        pane = rng.choice((STRIP, STRIP, STRIP_LIGHT, STRIP_DARK))
        wall.fill(pane, (x, BALCONY, 6, SLAB_EDGE-BALCONY))
        wall.fill(BRONZE, (x, BALCONY, 1, SLAB_EDGE-BALCONY))
    for x in range(LINK+9, width, 2):
        wall.fill(tone(wall.get_at((x, BALCONY+3)), .72), (x, BALCONY+3, 1, 3))
    wall.fill(BRONZE_DARK, (LINK+9, BALCONY+2, width-LINK-9, 1))
    # The eave and the balcony's edge, in folded metal.
    for top, colors in ((EAVE, (EAVE_TOP, METAL, METAL_DARK, METAL_DARK, BRONZE_DARK)),
                        (SLAB_EDGE, (METAL_LIGHT, METAL, METAL_DARK))):
        for row, color in enumerate(colors):
            wall.fill(color, (LINK, top+row, width-LINK, 1))
        for x in range(LINK+16, width, 24):
            wall.fill(tone(METAL_DARK, .9), (x, top+1, 1, len(colors)-1))


def _shared_hall(wall, rng):
    """Pale glass fins under a white canopy, beside 清華實驗室."""
    for y in range(4, SLAB_EDGE):
        wall.fill(HALL_DARK if y < 9 or y in (14, 21) else HALL_GLASS, (0, y, _edge(y), 1))
    for x in range(2, LINK+2, 5):
        wall.fill(HALL_FIN, (x, 6 if x < LINK-10 else 9, 1, SLAB_EDGE-6))
        if rng.random() < .6:
            wall.fill(STRIP_DARK, (x+1, rng.randrange(10, 22), 3, 2))
    # The canopy's white underside folds down towards the leaning edge.
    for y, start in enumerate((20, 26, 32, 38)):
        wall.fill(WHITE_SHADE, (start, 4+y, LINK-start, 1))
    wall.fill(WHITE, (0, 0, LINK+2, 3))
    wall.fill(WHITE_SHADE, (0, 3, LINK+2, 1))
    for y in range(4, SLAB_EDGE):
        wall.fill(WHITE, (_edge(y), y, 2, 1))
        wall.fill(WHITE_SHADE, (_edge(y)-1, y, 1, 1))
    wall.fill(WHITE_SHADE, (0, SLAB_EDGE, LINK+9, 2))
    wall.fill(METAL, (LINK-1, SLAB_EDGE, 10, 2))


def _ground_floor(wall, width, rng):
    foot = LOW-3
    wall.fill(BLACK, (0, GROUND, width, foot-GROUND))
    for x in range(0, width, 5):
        wall.fill(rng.choice((PAVING, PAVING, PAVING_DARK)), (x, foot, 5, 3))
    wall.fill(PAVING_DARK, (0, foot, width, 1))
    # The shared entrance: dark doors between stone piers.
    for x in range(8, LINK-6, 6):
        wall.fill(ROOM, (x, GROUND+2, 5, foot-GROUND-2))
    wall.fill(ROOM_LIGHT, (19, GROUND+2, 10, 1))
    wall.fill(STRIP_DARK, (21, GROUND+4, 2, foot-GROUND-4))
    wall.fill(STRIP_DARK, (25, GROUND+4, 2, foot-GROUND-4))
    for x in (3, LINK-7):
        for y in range(GROUND, foot):
            wall.fill(STONE if y % 2 else BRICK_DEEP, (x, y, 4, 1))
    # White blinds in bronze frames, then the bright cafe.
    start, (cafe, end) = LINK+5, CAFE
    for x in range(start, end, 4):
        bright = x >= cafe
        for y, rows in ((GROUND+1, 2), (GROUND+4, foot-GROUND-4)):
            pane = rng.choice((ROOM, ROOM, HALL_DARK)) if bright or rng.random() < .3 else \
                rng.choice((BLIND, BLIND, BLIND_SHADE))
            wall.fill(pane, (x+1, y, 3, rows))
        if bright and rng.random() < .75:
            wall.fill(ROOM_LIGHT, (x+1+rng.randrange(2), GROUND+5, 2, 1))
            wall.fill(WOOD, (x+1, foot-1, 3, 1))
        wall.fill(BRONZE_DARK, (x, GROUND+1, 1, foot-GROUND-1))
    wall.fill(METAL, (start, GROUND+3, end-start, 1))
    wall.fill(WOOD, (end-9, GROUND+4, 3, foot-GROUND-4))
    wall.fill(WOOD, (end-4, GROUND+4, 3, foot-GROUND-4))
    # The undercroft runs back into the dark behind its granite piers.
    left, right = UNDERCROFT
    for x in range(left, right, 2):
        wall.fill("#242325", (x, GROUND, 1, foot-GROUND))
    for row, y in enumerate(range(foot-2, LOW)):
        wall.fill(tone(PAVING, .62+.1*row), (left, y, right-left, 1))
        for x in range(left+rng.randrange(6), right-3, 9):
            wall.fill(tone(PAVING_DARK, .6+.1*row), (x, y, 4, 1))
    wall.fill(HALL_DARK, (left+23, GROUND+3, 12, foot-GROUND-5))
    wall.fill(STRIP_DARK, (left+28, GROUND+3, 1, foot-GROUND-5))
    wall.fill(SIGN, (left+22, GROUND+1, 14, 2))
    wall.fill(SIGN_RED, (left+27, GROUND+1, 4, 1))
    _granite(wall, (left-8, GROUND, 8, foot-GROUND+1), rng)
    _granite(wall, (right-18, GROUND, 6, LOW-GROUND-1), rng)
    wall.fill(GRANITE_LIGHT, (right-18, GROUND, 1, LOW-GROUND-1))
    _granite(wall, (right-7, GROUND, 3, foot-GROUND-2), rng)


def _end_wall(width, rng):
    """The slab's far end, seen almost edge on: brick with one slot."""
    wall = pygame.Surface((max(1, width), HEIGHT), pygame.SRCALPHA)
    _brick(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(COPING, (0, 0, width, 1))
    middle = width//2
    wall.fill(LINE, (middle, 3, 1, HEIGHT-LOW))
    wall.fill(WHITE_SHADE, (middle+1, 3, 1, HEIGHT-LOW))
    _granite(wall, (0, HEIGHT-LOW, width, LOW), rng)
    return wall


def _plain(color, light):
    """A narrow end of the low hall under a lighter edge."""
    def texture(width, _rng):
        wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
        wall.fill(color)
        wall.fill(light, (0, 0, width, 4))
        wall.fill(tone(light, .8), (0, 4, width, 1))
        return wall
    return texture


def _lapped(wall):
    """Repeat the first and last rows so no gap opens at the roof or the ground."""
    width, height = wall.get_size()
    image = pygame.Surface((width, height+2*LAP), pygame.SRCALPHA)
    image.blit(pygame.transform.scale(wall.subsurface((0, 0, width, 1)), (width, LAP)), (0, 0))
    image.blit(wall, (0, LAP))
    image.blit(pygame.transform.scale(wall.subsurface((0, height-1, width, 1)), (width, LAP)),
               (0, LAP+height))
    return image


def _young_tree(image, x, foot, rng):
    """A thin street tree on its tripod; the glass shows between its leaves."""
    image.fill(TRUNK, (x, foot-17, 1, 17))
    for k in (1, 2):
        image.fill(tone(TRUNK, 1.25), (x-k, foot-6+2*k, 1, 2))
        image.fill(tone(TRUNK, 1.25), (x+k, foot-6+2*k, 1, 2))
    for dx, dy, size in ((-4, -15, 5), (3, -17, 6), (-1, -21, 6), (5, -13, 4)):
        for _ in range(size*3):
            u, v = rng.gauss(dx, size*.38), rng.gauss(dy, size*.28)
            image.fill(rng.choice(LEAVES), (round(x+u), round(foot+v), 2, 1))


# -- The building -----------------------------------------------------------

class _Hall:
    def __init__(self, shape, corners, mask):
        self.rng = Random(seed_for((shape.id, "incubation")))
        near, west = corners[12], corners[13]
        along = (west-near).normalize()
        inward = pygame.Vector2(along.y, -along.x)
        depth = max((p-near).dot(inward) for p in corners)
        self.canvas = PlanCanvas(shape, (near, west, west+inward*depth, near+inward*depth),
                                 headroom=HEIGHT+CROWN)
        self.corner = [pygame.Vector2((p-near).dot(along), (p-near).dot(inward)) for p in corners]
        # The slab keeps everything behind its front line; the rest stays low.
        behind = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        a, b = near-along*60+inward*SLAB, west+along*60+inward*SLAB
        pygame.draw.polygon(behind, "white", (a, b, b+inward*300, a+inward*300))
        self.slab = mask.overlap_mask(pygame.mask.from_surface(behind), (0, 0))
        self.low = mask.copy()
        self.low.erase(self.slab, (0, 0))
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        for part, z in ((self.low, LOW), (self.slab, HEIGHT)):
            self.cover.draw(part, self.raised(z))

    def raised(self, z):
        return round(self.canvas.offset.x), round(self.canvas.offset.y)-z

    def build(self):
        self.walls()
        self.garden()
        self.slab_roof()
        return self.canvas.props

    # -- Walls --------------------------------------------------------------

    def settle(self, *path):
        """Trim the ink by everything nearer, then stand it on ``path``."""
        c = self.canvas
        self.cover.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(pygame.mask.from_surface(c.ink), (0, 0))
        c.flush_wall(*path)

    def stand(self, a, b, texture, top=LOW, light=1.0):
        """``texture`` is called with the wall's width in screen columns."""
        wall = _lapped(texture(self.canvas.span(a, b), self.rng))
        self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, top+LAP)

    def walls(self):
        """Draw every wall once, from the nearest to the farthest."""
        v = self.corner
        self.stand(v[12], v[13], _low_front)
        self.forecourt()
        self.settle(v[12], v[13])
        edge = v[0].lerp(v[13], 1-SLAB/v[0].y)
        # Narrow ends come first, then the court: an open end under a beam and
        # glass along the slab's foot. The slab rises behind all of them.
        for a, b, texture, top, light in (
                (v[11], v[12], _plain(HALL_GLASS, WHITE), LOW, .92),
                (v[9], v[10], _plain(COURT_GLASS, WHITE_SHADE), LOW, .9),
                (v[7], v[8], _plain(BLACK, GRANITE_LIGHT), LOW, 1),
                (v[4], v[5], _court_wall, LOW, 1),
                (v[3], v[4], _court_wall, LOW, .82),
                (v[6], v[7], _court_wall, LOW, 1),
                (v[2], v[3], _court_wall, LOW, 1),
                ((v[2].x, SLAB), (edge.x, SLAB), _slab_front, HEIGHT, 1),
                (v[1], v[2], _end_wall, HEIGHT, .84)):
            self.stand(a, b, texture, top, light)
            self.settle(a, b)

    def forecourt(self):
        """Hedges, a ramp, young trees and the name board before the front."""
        c, rng = self.canvas, self.rng
        x0, x1 = LINK+7, CAFE[1]-9
        left, right = c.point(x0, -4)[0], c.point(x1, -4)[0]
        for u in range(left, right):
            _, v = c.point(x0+(x1-x0)*(u-left)/(right-left), -5)
            c.ink.fill(GRANITE_LIGHT, (u, v, 1, 1))
            c.ink.fill(HEDGE_DARK, (u, v-1, 1, 1))
            c.ink.fill(rng.choice(HEDGE), (u, v-3, 1, 2))
            c.ink.fill(rng.choice(HEDGE), (u, v-4+rng.randrange(2), 1, 1))
        # Steel rails beside the steps of the shared entrance.
        for z, color in ((5, STEEL), (3, MACHINE_SHADE)):
            c.line(color, (1, -4, z), (17, -4, z))
            c.line(color, (31, -4, z), (LINK+3, -4, z))
        for x in (1, 6, 11, 17, 31, 36, 41, 46, LINK+3):
            c.line(RAIL, (x, -4, 0), (x, -4, 5))
        for d in (-3, -1):
            c.line(PAVING_DARK if d == -3 else KERB, (18, d), (30, d))
        for x in (74, 118, 163, 231):
            _young_tree(c.ink, *c.point(x, -5), rng)
        # 創新育成大樓 on its black board: too small to read, but in place.
        u, w = c.point(257, -6)
        c.ink.fill(BOARD, (u+1, w-4, 1, 5))
        c.ink.fill(BOARD, (u+19, w-4, 1, 5))
        c.ink.fill(BOARD, (u, w-11, 21, 8))
        c.ink.fill(GRANITE_LIGHT, (u, w-11, 21, 1))
        for k in range(6):
            for row, bits in enumerate(NAME[k]):
                for column, dot in enumerate(bits):
                    if dot == "#":
                        c.ink.fill(BOARD_TEXT, (u+2+3*k+column, w-9+row, 1, 1))
        c.ink.fill(WHITE_SHADE, (u+4, w-5, 13, 1))

    # -- Roofs --------------------------------------------------------------

    def patch(self, color, x0, x1, d0, d1, z):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def rail(self, a, b, z, step=2, height=5):
        """A railing of thin dark bars on its pale kerb."""
        c = self.canvas
        a, b = pygame.Vector2(a), pygame.Vector2(b)
        c.line(KERB, (*a, z), (*b, z))
        for k in range(round(a.distance_to(b)/step)+1):
            foot = a.lerp(b, min(1, k*step/a.distance_to(b)))
            c.line(BALUSTER, (*foot, z+1), (*foot, z+height-1))
        c.line(RAIL, (*a, z+height), (*b, z+height))

    def garden(self):
        c, rng = self.canvas, self.rng
        z = LOW
        c.stamp(self.low, z, EAVE_ROOF)
        # The timber deck, inside the metal eave.
        west, front = 270, 12
        self.patch(DECK, 52, west, front, SLAB+2, z)
        for x in range(56, west, 4):
            c.line(DECK_SEAM, (x, front, z), (x, SLAB, z))
        for _ in range(520):
            x, d = rng.uniform(53, west-2), rng.uniform(front, SLAB)
            u, w = c.point(x, d, z)
            c.ink.fill(rng.choice((DECK_LIGHT, DECK_LIGHT, DECK_SEAM)), (u, w, 1, rng.choice((1, 2, 3))))
        for x in range(64, 282, 12):
            c.line(EAVE_SEAM, (x, 0, z), (x, front, z))
        for d in range(8, round(SLAB), 12):
            c.line(EAVE_SEAM, (west, d, z), (286, d, z))
        c.line(EAVE_LIGHT, (52, 5, z), (282, 5, z))
        c.line(EAVE_LIGHT, (276, 5, z), (284, SLAB, z))
        self.beds(z)
        self.court_roof(z)
        self.link_roof(z)
        self.furniture(z)
        # A shadow lies along the slab's foot and the court wall's granite beam.
        self.patch(tone(DECK, .72), 208, west, SLAB-3, SLAB+2, z)
        self.patch(GRANITE, -2, 135, 117, SLAB+2, z)
        self.patch(GRANITE, 130, 210, 127, SLAB+2, z)
        c.line(GRANITE_LIGHT, (54, 128, z), (210, 128, z))
        self.rail((west, front), (west+4, SLAB), z, step=5, height=4)
        self.rail((52, front), (west, front), z)
        c.clip(self.low, z)
        edge = rim(self.low.copy(), 0, 1)
        edge.erase(self.slab, (0, 1))
        edge.erase(self.slab, (0, 2))
        c.stamp(edge, z, EAVE_LIGHT)
        # The shared hall's canopy keeps a white edge of its own.
        left, top = round(OUTLINE[11][0]), round(OUTLINE[8][1])
        hall = pygame.Mask(edge.get_size())
        hall.draw(pygame.Mask((LINK+3, edge.get_size()[1]-top), fill=True), (left, top))
        c.stamp(edge.overlap_mask(hall, (0, 0)), z, WHITE)
        c.clip(self.low, z)
        c.flush_roof(z)

    def beds(self, z):
        """Creeping plants in rounded islands between the winding paths."""
        c, rng = self.canvas, self.rng
        outlines = [CORNER_BED]
        for x, d, half_x, half_d in BEDS:
            phase = rng.random()*math.tau
            outlines.append([(x+half_x*r*math.cos(t), d+half_d*r*math.sin(t))
                             for t in (i*math.tau/28 for i in range(28))
                             for r in (1+.07*math.sin(3*t+phase),)])
        leaves = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        for outline in outlines:
            points = [c.point(*p, z) for p in outline]
            pygame.draw.polygon(leaves, BED, points)
        bed = pygame.mask.from_surface(leaves)
        for box in bed.get_bounding_rects():
            for _ in range(box.w*box.h//5):
                u, w = box.x+rng.randrange(box.w), box.y+rng.randrange(box.h)
                leaves.fill(rng.choice(BED_LEAVES), (u, w, rng.choice((1, 2)), 1))
        bed.to_surface(leaves, setcolor=None, unsetcolor=(0, 0, 0, 0))
        # The leaves stand a little above the deck and shade its near edge.
        c.ink.blit(bed.to_surface(setcolor=pygame.Color(BED_EDGE), unsetcolor=(0, 0, 0, 0)), (0, 1))
        c.ink.blit(leaves, (0, -1))

    def court_roof(self, z):
        """The steel lattice over the court, and dark glass beside it."""
        c, v = self.canvas, self.corner
        x0, x1, x2, near, far = 137, 169, 208, 68, 127
        # Through the lattice lie the court's far wall and a strip of its floor.
        self.patch(COURT_GROUND, x0, x1, near, far, z)
        self.patch(tone(COURT_GROUND, .8), x0, x1, near+8, far-LOW+6, z)
        a, b = (x0, far), (x1, far)
        c.sheet(shade(_court_wall(c.span(a, b), self.rng), .8), a, b, z)
        for color, shift in ((LATTICE_DARK, 1), (LATTICE, 0)):
            cells = 3
            for k in range(cells):
                d0, d1 = near+(far-near)*k/cells, near+(far-near)*(k+1)/cells
                c.line(color, (x0, d0, z-shift), (x1, d1, z-shift))
                c.line(color, (x0, d1, z-shift), (x1, d0, z-shift))
                c.line(color, (x0, d1, z-shift), (x1, d1, z-shift))
            for x in (x0, (x0+x1)/2, x1):
                c.line(color, (x+shift, near, z), (x+shift, far, z), 2 if x in (x0, x1) else 1)
        self.patch(ATRIUM, x1+2, x2, near, far, z)
        for d in range(near+9, far, 9):
            c.line(ATRIUM_SEAM, (x1+2, d, z), (x2, d, z))
        for k, x in enumerate(range(x1+2, x2+1, 6)):
            c.line(ATRIUM_SEAM, (x, near, z), (x, far, z))
            if k < 6:
                for d in (near+3+5*k, near+30+3*k):
                    c.line(ATRIUM_SKY, (x+2, d, z), (x+4, min(120, d+2), z))
        c.line(EAVE_LIGHT, (x1+2, far, z), (x2, far, z))
        self.rail((x2+1, near), (x2+1, far), z, step=5, height=4)
        # The coping of the court's near side runs on along the glass.
        self.patch(GRANITE, 22, x0, near+3, v[9].y+2, z)
        self.patch(GRANITE, v[8].x-4, x0, near, far+2, z)
        c.line(LATTICE, (x0, near, z), (x0, far, z), 2)
        self.patch(GRANITE, x0, x2, near-3, near, z)
        self.rail((52, near+1), (x0, near+1), z)
        self.rail((x0, near-4), (x2+1, near-4), z)

    def link_roof(self, z):
        """White canopies and a brick terrace over the shared hall."""
        c = self.canvas
        # A paved terrace beside the court.
        self.patch(TERRACE, 20, 42, 36, 79, z)
        for d in range(-10, 80, 7):
            c.line(TERRACE_BAND, (20, d+22, z), (42, d, z), 2)
        c.line(GRANITE, (25, 37, z), (25, 79, z), 2)
        self.patch(CANOPY, -2, 52, -2, 38, z)
        self.patch(CANOPY_DARK, -2, 52, 33, 36, z)
        self.patch(TILES, -2, 41, 11, 19, z)
        for x in range(3, 41, 5):
            c.line(BRICK, (x, 11, z), (x, 19, z))
        self.patch(tone(DECK, .72), 41, 52, 11, 19, z)
        for d in (20, 10):
            c.line(WHITE, (-2, d, z), (52, d, z), 2)
            c.line(WHITE_SHADE, (-2, d-1, z), (52, d-1, z))
        # The white wall that ends the garden, and a stair down behind it.
        self.patch(WHITE, 42, 51, 20, 76, z)
        self.patch(CANOPY, 43, 50, 22, 75, z)
        self.patch(tone(EAVE_ROOF, 1.25), 53, 66, 19, 39, z)
        for d in range(22, 38, 3):
            c.line(EAVE_SEAM, (54, d, z), (64, d, z))
        self.patch(tone(EAVE_ROOF, 1.1), 53, 60, 40, 57, z)
        for a, b in (((66, 19), (66, 39)), ((52, 18), (66, 18)), ((60, 40), (60, 57)), ((52, 39), (66, 39))):
            c.line(WHITE, (*a, z), (*b, z))
        c.line(WHITE, (51, -2, z), (51, 19, z), 2)

    def furniture(self, z):
        c = self.canvas
        for x in (112, 124, 188, 200):        # Benches along the railing.
            a, b = c.point(x, 20, z), c.point(x+8, 20, z)
            pygame.draw.line(c.ink, RAIL, (a[0], a[1]+1), (b[0], b[1]+1))
            pygame.draw.line(c.ink, BENCH, a, b)
        for x, d in ((110, 44), (178, 56), (184, 22), (196, 62), (214, 72), (62, 62), (108, 24)):
            u, w = c.point(x, d, z)           # Bollard lamps beside the paths.
            c.ink.fill(RAIL, (u, w-3, 1, 4))
            c.ink.fill(LAMP, (u, w-3, 1, 2))
        for x in (76, 85, 94):                # Black tubs with shrubs.
            u, w = c.point(x, 62, z)
            c.ink.fill(BLACK, (u-3, w-1, 6, 3))
            c.ink.fill(BED_EDGE, (u-3, w-4, 6, 3))
            c.ink.fill(BED_LEAVES[0], (u-2, w-4, 2, 1))
            c.ink.fill(BED_LEAVES[1], (u+1, w-3, 2, 1))

    def box(self, outline, z, rise, top, face):
        """A low block: its near faces, then its lid."""
        c = self.canvas
        for a, b in zip(outline, outline[1:]+outline[:1]):
            c.face(face, (*a, z), (*b, z), (*b, z+rise), (*a, z+rise))
        c.face(top, *((*p, z+rise) for p in outline))

    def slab_roof(self):
        c, v, rng = self.canvas, self.corner, self.rng
        z, depth = HEIGHT, v[1].y
        deck = z-SUNK
        c.stamp(self.slab, z, BRICK_LIGHT)
        self.patch(TAR, 4, 279, SLAB+2, depth-4, deck)
        # The far parapet shows its inner face, the near one only its coping.
        c.face(BRICK_DARK, (4, depth-4, deck), (279, depth-4, deck), (279, depth-4, z), (4, depth-4, z))
        for _ in range(900):
            x, d = rng.uniform(5, 277), rng.uniform(SLAB+6, depth-5)
            u, w = c.point(x, d, deck)
            c.ink.fill(rng.choice((TAR_DARK, TAR_LIGHT, TAR)), (u, w, rng.randint(1, 4), 1))
        for x in range(30, 270, 34):
            c.line(TAR_DARK, (x, SLAB+4, deck), (x, 172, deck))
        self.plant_yard(deck)
        # The stair tower's raised lid, an L of dark felt inside a white kerb.
        top = deck+5
        self.box(list(PENTHOUSE), deck, 5, ROOF_WALL, ROOF_WALL_SHADE)
        lid = [(166, 178), (214, 177), (214, 157), (254, 158), (254, 226), (166, 225)]
        c.face(TAR, *((*p, top) for p in lid))
        c.line(TAR_DARK, (166, 225, top), (254, 226, top))
        for _ in range(170):
            x, d = rng.uniform(216, 252), rng.uniform(161, 222)
            x = x if rng.random() < .5 else rng.uniform(168, 252)
            d = d if x > 216 else rng.uniform(180, 222)
            u, w = c.point(x, d, top)
            c.ink.fill(rng.choice((TAR_DARK, TAR_LIGHT)), (u, w, rng.randint(1, 3), 1))
        for x in (222, 233, 244):              # Louvres on its near face.
            c.line(MACHINE_SHADE, (x, 155.5, deck+2), (x+6, 155.5, deck+2), 2)
        self.dome(200, 195, top, 5)
        c.clip(self.slab, z)
        c.stamp(rim(self.slab.copy(), 0, 4), z, BRICK)
        band = rim(self.slab.copy(), 1, 2)
        c.stamp(band, z, BRICK_LIGHT)
        c.stamp(rim(self.slab.copy(), 0, 1), z, COPING)
        c.stamp(rim(inset(self.slab, 3), 0, 1), z, BRICK_DARK)
        c.clip(self.slab, z)
        c.flush_roof(z)

    def dome(self, x, d, z, radius):
        c = self.canvas
        u, w = c.point(x, d, z)
        pygame.draw.circle(c.ink, TAR_DARK, (u+1, w+1), radius)
        pygame.draw.circle(c.ink, MACHINE, (u, w-1), radius)
        pygame.draw.circle(c.ink, "#f2f3ee", (u-1, w-2), max(1, radius-2))

    def plant_yard(self, z):
        """Chillers, pipes and a tank behind a white kerb."""
        c, rng = self.canvas, self.rng
        self.patch(TAR_DARK, 6, 164, 173, 233, z)
        for _ in range(160):
            u, w = c.point(rng.uniform(7, 162), rng.uniform(176, 230), z)
            c.ink.fill(rng.choice((TAR, TAR_LIGHT, MACHINE_SHADE)), (u, w, rng.randint(1, 3), 1))
        loops = (((21, 218), (133, 220)), ((21, 218), (22, 201)), ((22, 201), (50, 201)),
                 ((105, 219), (105, 206)), ((133, 220), (160, 218)))
        for color, shift in ((PIPE_DARK, 0), (PIPE, 2)):
            for a, b in loops:
                c.line(color, (*a, z+shift), (*b, z+shift))
        self.box([(29, 206), (85, 206), (85, 214), (29, 214)], z, 3, TANK, tone(TANK, .7))
        c.line(tone(TANK, 1.2), (30, 212, z+3), (84, 212, z+3))
        for x0, x1, d0, d1 in CHILLERS:
            self.box([(x0, d0), (x1, d0), (x1, d1), (x0, d1)], z, 5, MACHINE, MACHINE_SHADE)
            for x in range(x0+2, x1-1, 3):
                c.line(GRANITE, (x, d0, z+1), (x, d0, z+3))
            for k in range(3):
                u, w = c.point(x0+(x1-x0)*(k+.5)/3, (d0+d1)/2, z+5)
                pygame.draw.circle(c.ink, FAN, (u, w), 5)
                for blade in range(5):
                    tip = pygame.Vector2(4, 0).rotate(72*blade+25*k)
                    pygame.draw.line(c.ink, FAN_BLADE, (u, w), (round(u+tip.x), round(w+tip.y)))
                c.ink.fill(MACHINE, (u, w, 1, 1))
        for x, d in ((8, 218), (5, 202), (10, 194), (98, 212), (99, 200)):
            u, w = c.point(x, d, z)
            c.ink.fill(ROOF_WALL, (u, w-2, 3, 3))
            c.ink.fill(ROOF_WALL_SHADE, (u, w+1, 3, 1))
        self.box([(26, 171), (164, 174), (164, 176), (26, 173)], z, 4, ROOF_WALL, ROOF_WALL_SHADE)
        self.box([(5, 148), (10, 148), (10, 170), (5, 170)], z, 3, "#b9b29f", "#8d8778")
        for x in (36, 51):                     # Two steel tanks by the kerb.
            self.dome(x, 159, z+3, 4)
