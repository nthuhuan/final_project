"""生物科技館: a white laboratory slab whose flat roof is full of ductwork.

References:
- The university's campus map photograph of the north front (March 2009):
  https://campusmap.cc.nthu.edu.tw (marker 69, 生物科技館).
- Google Street View from the car park on the north side (August 2017), at
  24.79006 N, 120.99120 E and 24.79004 N, 120.99134 E, and from the car park on
  the south side at 24.78958 N, 120.99125 E for the blank east end.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roof. It
  lies on the traced outline at about 0.21 m to an art pixel.

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left, which leaves two sides in view:
- The north front. A deep white eave shades three rows of aluminium windows.
  Twin fins with a slot between them alternate with single piers that carry the
  drainpipes. One pair bears 生物醫學科技研發中心 in upright gilt characters.
  At the east end the lowest windows sit half below ground, behind a low wall of
  studded stone and under a band of grey pebbledash.
- The east end, a blank wall.

The block in front of the old entrance is newer than the Street View pictures,
so only its roof is documented: a crisp white rim around a dark deck. Its plain
walls are an assumption. They borrow the main front's windows and the canopy,
plaque and porch that the photographs show on the spot it now covers. The side
door in the east wall is likewise inferred from the red canopy on the orthophoto.

Plan x runs west along the north front and d runs south into the building.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (53.5, 221.0), (1.0, 158.5), (197.5, .5), (214.5, 20.5), (207.0, 27.0),
    (242.0, 70.5), (151.0, 142.0), (180.5, 177.5), (140.5, 212.5), (111.5, 176.5),
)
QUAD = OUTLINE[0], OUTLINE[5], (189.5, 8.0), OUTLINE[1]
WIDTH, DEPTH = 241, 82        # The main slab in plan pixels.

EAVE = 3                      # The walls sit back under the roof slab.
FASCIA = 5
STOREY = 12
BASE = 6                      # From the ground to the lowest sill.
WALL = BASE+3*STOREY+2        # Three rows of windows, then shade below the eave.
HEIGHT = WALL+2               # The roof deck, in native art pixels.
ANNEX = HEIGHT+3              # The newer block's rim.
CANOPY = 16
PLANTER = 7
LAP = 2                       # Spare rows that tuck under a roof's edge.

WHITE = "#e6e8e4"
WHITE_LIGHT = "#f4f5f1"
WHITE_SHADE = "#b4bab9"
FIN = "#e3e8e9"
FIN_LIGHT = "#f3f6f6"
FIN_SIDE = "#a3adb0"
SLOT = "#c3cbcd"
PANEL = "#dcd8c9"
PANEL_LIGHT = "#e7e4d7"
PANEL_JOINT = "#cbc7b7"
STAIN = "#bdb9aa"
SILL = "#eeeee6"
SOFFIT = "#7d8588"
PEBBLE = "#8f9692"
PEBBLES = ("#a3aaa5", "#7c8481", "#989f9a", "#6f7775")
PIPE = "#82786a"
GOLD = "#b9853a"
GOLD_LIGHT = "#d7a654"

WINDOW = "#2f373b"
PANES = ("#3c474c", "#48565b", "#344046")
CURTAIN = ("#8f8c80", "#a8a293", "#6d6c66")
SKY = "#7d959e"
FRAME = "#949b9a"
GRILLE = "#b9bdb8"
AC = "#e4e4dd"
AC_SHADE = "#a5a7a1"
AC_FAN = "#53595c"
DOORWAY = "#24272a"
DOOR = "#7c6a4e"
PLAQUE = "#5b5f60"
RED = "#b5463c"
RED_LIGHT = "#cf6253"
RED_DARK = "#82302b"

STONE = "#cfcfc7"
STONE_JOINT = "#a9aaa2"
STONE_STUD = "#e6e6df"
MOULD = ("#5e5c52", "#6f6c60", "#4f4e47")
SOIL = "#736b52"
APRON = "#a5a39a"
LEAVES = ("#4c6b40", "#6b854c", "#344b31", "#8ea25c")

DECK = "#a39c90"
DECK_FLECKS = ("#b0a89a", "#958f85", "#ab9d87", "#9b958b", "#b59f80")
DAMP = "#857f77"
SHADOW = "#79746d"
DUCT = "#f2e8d2"
DUCT_SIDE = "#cdbf9f"
DUCT_SEAM = "#ddd0b4"
METAL = "#c2c2c0"
METAL_SIDE = "#8e9092"
METAL_SEAM = "#a7a9a9"
LOUVRE = "#565c60"
BLUE = "#4d6f9d"
BLUE_SIDE = "#34507a"
BLUE_PALE = "#93aabb"
CAP = "#f5f4ee"
CREAM = "#ead9c4"
CREAM_SIDE = "#c3ad94"
SLATE = "#4d545f"
SLATE_FLECKS = ("#565e69", "#454c56", "#505862")
RAIL = "#d5d9d6"

# Roof plant measured on the orthophoto: x from, x to, d from, d to.
DUCTS_ALONG = (               # These cross above the others.
    (120, 224, 10, 14), (121, 209, 4, 8), (129, 154, 14, 20), (38, 92, 16, 20),
    (49, 86, 3, 7), (8, 37, 31, 34), (8, 33, 3, 6), (140, 213, 63, 66),
    (138, 193, 68, 71), (127, 161, 59, 63), (80, 109, 64, 66),
)
DUCTS_ACROSS = (
    (195, 198, 13, 80), (159, 163, 4, 69), (138, 143, 15, 70), (93, 97, 4, 60),
    (35, 39, 2, 33), (17, 21, 2, 38), (79, 82, 66, 79), (164, 168, 68, 80),
)
AIR_HANDLERS = (
    (24, 31, 9, 29), (8, 13, 11, 29), (21, 28, 40, 69), (7, 12, 40, 69),
    (121, 125, 26, 48),
)
COOLERS = ((179, 188, 72, 79), (170, 177, 72, 79), (143, 152, 72, 79), (127, 136, 72, 79))
BLOWERS = ((165, 182, 22, 27), (165, 182, 35, 40), (167, 188, 48, 55))
CONDENSERS = ((71, 86, 31, 43), (36, 57, 35, 45), (41, 56, 23, 30))
BOXES = ((100, 106, 44, 50), (109, 114, 51, 55), (58, 66, 48, 53), (182, 188, 17, 21),
         (204, 210, 49, 55), (148, 154, 42, 50))
CAPS = ((63, 61), (53, 61), (44, 61))


def biotechnology_props(shape, rings, mask):
    """Build the hall on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    if any(min(p.distance_to(corner) for p in rings[0]) > 1.5 for corner in OUTLINE):
        return []
    return _Hall(shape, mask).build()


# -- Elevations -------------------------------------------------------------

def _sash(wall, x, y, w, rng, *, grille=False):
    """Aluminium sliding windows below a narrow fanlight."""
    wall.fill(WINDOW, (x, y, w, 6))
    middle = x+w//2
    for left, right in ((x, middle), (middle+1, x+w)):
        span = right-left
        if span < 1:
            continue
        wall.fill(rng.choice(PANES), (left, y+1, span, 1))
        wall.fill(rng.choice(PANES), (left, y+3, span, 3))
        if rng.random() < .4:
            tall = rng.choice((2, 3))
            wall.fill(rng.choice(CURTAIN), (left, y+3, span, tall))
        elif rng.random() < .45:
            wall.fill(SKY, (left, y+3, min(2, span), 1))
    wall.fill(FRAME, (x, y+2, w, 1))
    wall.fill(FRAME, (middle, y+1, 1, 5))
    if grille:
        for k in range(x, x+w, 2):
            wall.fill(GRILLE, (k, y+1, 1, 5))
        wall.fill(GRILLE, (x, y+5, w, 1))


def _unit(wall, x, y):
    """An air conditioner on its bracket, with a rust streak below."""
    wall.fill(AC, (x, y, 5, 3))
    wall.fill(AC_FAN, (x+1, y, 2, 2))
    wall.fill(AC_SHADE, (x+4, y, 1, 3))
    wall.fill(tone(PANEL, .72), (x, y+3, 5, 1))


def _row(z):
    """The texture row of a height above the ground."""
    return WALL-z


def _fins(wall, x, rng):
    """A pair of fins with a sunken slot between them, seven columns wide."""
    top = 2
    wall.fill(FIN_SIDE, (x, top, 1, WALL-top))
    wall.fill(FIN, (x+1, top, 2, WALL-top))
    wall.fill(FIN_LIGHT, (x+1, top, 1, WALL-top))
    wall.fill(SLOT, (x+3, top, 2, WALL-top))
    wall.fill(FIN_SIDE, (x+3, top, 2, 1))
    wall.fill(FIN, (x+5, top, 2, WALL-top))
    for _ in range(2):
        column = x+rng.choice((1, 2, 5, 6))
        wall.fill(SLOT, (column, WALL-rng.randrange(6, 20), 1, rng.randrange(3, 6)))


def _pier(wall, x):
    """A single pier with the drainpipe that runs down beside it."""
    wall.fill(PIPE, (x, 2, 1, WALL-2))
    wall.fill(FIN_LIGHT, (x+1, 2, 1, WALL-2))
    wall.fill(FIN, (x+2, 2, 1, WALL-2))


def _characters(wall, x, top):
    """生物醫學科技研發中心 in gilt, one character every two rows."""
    glyphs = ("101 111", "110 011", "111 101", "011 111", "110 101",
              "101 011", "111 110", "011 101", "010 111", "101 110")
    wall.fill(FIN, (x, top-1, 3, 22))
    for k, glyph in enumerate(glyphs):
        for row, bits in enumerate(glyph.split()):
            for column, bit in enumerate(bits):
                if bit == "1":
                    wall.fill(GOLD_LIGHT if row == 0 else GOLD, (x+column, top+2*k+row, 1, 1))


def _front(width, rng):
    """The whole north front: a half bay, then six pairs between twin fins."""
    wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
    wall.fill(PANEL)
    for _ in range(width*WALL//40):
        wall.fill(rng.choice((PANEL_LIGHT, PANEL_JOINT)),
                  (rng.randrange(width), rng.randrange(WALL), rng.randint(1, 3), 1))
    first = 13                                     # The corner pier and one window.
    pitch = (width-first-2)/6
    starts = [round(first+k*pitch) for k in range(7)]
    bays = [(3, first-3)]
    for start, stop in zip(starts, starts[1:]):
        single = (start+7+stop-3)//2
        bays += [(start+7, single-start-7), (single+3, stop-single-3)]
    pebbled = starts[2]+7                          # The half-sunken part ends here.
    for index, (left, w) in enumerate(bays):
        for floor in range(3):
            sill = BASE+floor*STOREY
            y = _row(sill)
            _sash(wall, left, y-6, w, rng, grille=floor == 1 and index < 3)
            wall.fill(SILL, (left, y, w, 1))
            wall.fill(STAIN, (left, y+1, w, 1))
            if floor and rng.random() < .55:
                wall.fill(STAIN, (left+rng.randrange(w), y+1, 1, rng.randrange(2, 5)))
            if floor == 1 and index in (0, 2, 4, 9, 12) or floor == 2 and index in (6, 11):
                _unit(wall, left+(w-5 if index % 2 == 0 else 0), y+(0 if index < 3 else 1))
        if left < pebbled:
            wall.fill(PEBBLE, (left, _row(BASE+STOREY-1), w, 4))
            for _ in range(w*2):
                wall.fill(rng.choice(PEBBLES), (left+rng.randrange(w), _row(BASE+STOREY-1)+rng.randrange(4), 1, 1))
            wall.fill(WHITE_SHADE, (left, _row(BASE+STOREY-1), w, 1))
    for k, start in enumerate(starts[:-1]):
        _fins(wall, start, rng)
        _pier(wall, (start+7+starts[k+1]-3)//2)
    wall.fill(FIN, (0, 0, 3, WALL))
    wall.fill(FIN_LIGHT, (0, 0, 1, WALL))
    wall.fill(FIN, (starts[-1], 0, width-starts[-1], WALL))
    _characters(wall, starts[1]+2, 4)
    # One thick white vent pipe climbs the fins near the west end.
    wall.fill(WHITE_LIGHT, (starts[4]+3, 14, 2, WALL-14))
    wall.fill(WHITE_SHADE, (starts[4]+5, 15, 1, WALL-15))
    wall.fill(WHITE_LIGHT, (starts[4]+3, 13, 5, 2))
    wall.fill(tone(PANEL, .8), (0, WALL-1, width, 1))
    _shade_top(wall)
    return wall


def _shade_top(wall, rows=4):
    """The eave's shadow, deepest right under the slab."""
    for y in range(rows):
        value = (150, 165, 190, 225)[min(3, y)]
        wall.fill((value, value, min(255, value+6), 255), (0, y, wall.get_width(), 1),
                  special_flags=pygame.BLEND_RGBA_MULT)


def _gable(width, rng, door):
    """The blank east wall: cream render above a white base."""
    wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
    wall.fill(PANEL_LIGHT)
    for _ in range(width*WALL//30):
        wall.fill(rng.choice((PANEL, PANEL, PANEL_JOINT)),
                  (rng.randrange(width), rng.randrange(WALL), rng.randint(1, 4), 1))
    for floor in (1, 2):
        wall.fill(PANEL_JOINT, (0, _row(BASE+floor*STOREY-4), width, 1))
    for _ in range(width//6):                      # Rain runs down from the eave.
        wall.fill(STAIN, (rng.randrange(width), 2, 1, rng.randrange(5, 18)))
    wall.fill(WHITE, (0, _row(5), width, 5))
    wall.fill(WHITE_SHADE, (0, _row(5), width, 1))
    wall.fill(DOORWAY, (door, _row(11), 7, 11))
    wall.fill(WHITE_SHADE, (door-1, _row(12), 1, 12))
    wall.fill(WHITE_SHADE, (door, _row(12), 8, 1))
    wall.fill(tone(DOOR, .9), (door+1, _row(10), 2, 10))
    wall.fill(DOOR, (door+4, _row(10), 2, 10))
    wall.fill(FIN, (width-3, 0, 3, WALL))          # The corner pier.
    wall.fill(WHITE_SHADE, (width-4, 0, 1, WALL))
    wall.fill(PIPE, (2, 0, 1, WALL))
    wall.fill(tone(WHITE, .8), (0, WALL-1, width, 1))
    _shade_top(wall)
    return wall


def _fascia(width, rng):
    """The edge of the roof slab, streaked by rain."""
    band = pygame.Surface((width, FASCIA), pygame.SRCALPHA)
    band.fill(WHITE)
    band.fill(WHITE_LIGHT, (0, 0, width, 1))
    for _ in range(width//5):
        x = rng.randrange(width)
        band.fill(rng.choice((STAIN, WHITE_SHADE, "#d2d4cf")), (x, 1, rng.randint(1, 2), rng.randrange(1, FASCIA-1)))
    band.fill(WHITE_SHADE, (0, FASCIA-1, width, 1))
    return band


def _annex_wall(width, rng):
    wall = pygame.Surface((width, ANNEX), pygame.SRCALPHA)
    wall.fill(WHITE)
    for _ in range(width*ANNEX//45):
        wall.fill(rng.choice((WHITE_LIGHT, "#dadcd7")),
                  (rng.randrange(width), rng.randrange(ANNEX), rng.randint(1, 3), 1))
    for z in (BASE+STOREY-3, BASE+2*STOREY-3, BASE+3*STOREY-2):
        wall.fill("#cfd2cd", (0, ANNEX-z, width, 1))
    wall.fill("#c9cdca", (0, 0, width, 1))         # A reveal below the bright rim.
    wall.fill(WHITE_SHADE, (0, 1, width, 1))
    wall.fill(tone(WHITE, .78), (0, ANNEX-1, width, 1))
    return wall


def _annex_side(width, rng):
    """The annex's east side: one column of stair windows."""
    wall = _annex_wall(width, rng)
    left = width//2-4
    for floor in range(3):
        y = ANNEX-(BASE+floor*STOREY)
        _sash(wall, left, y-6, 9, rng)
        wall.fill(WHITE_SHADE, (left-1, y-7, 11, 1))
        wall.fill(WHITE_LIGHT, (left-1, y, 11, 1))
    wall.fill(FIN_LIGHT, (width-1, 0, 1, ANNEX))
    return wall


def _annex_end(width, rng):
    """The annex's front: the porch with its plaque, and two bays above."""
    wall = _annex_wall(width, rng)
    bays = (4, width//2-5), (width//2+3, width//2-6)
    for left, w in bays:
        for floor in (1, 2):
            y = ANNEX-(BASE+floor*STOREY)
            _sash(wall, left, y-6, w, rng)
            wall.fill(WHITE_SHADE, (left-1, y-7, w+2, 1))
            wall.fill(WHITE_LIGHT, (left-1, y, w+2, 1))
    left, w = bays[1]
    y = ANNEX-BASE
    _sash(wall, left+3, y-6, w-3, rng)
    wall.fill(WHITE_LIGHT, (left+2, y, w-1, 1))
    ground = ANNEX-CANOPY
    wall.fill(DOORWAY, (3, ground, width//2+1, CANOPY-1))
    wall.fill(tone(WHITE, .84), (3, ground+2, 8, CANOPY-3))   # The porch's side wall.
    wall.fill(PLAQUE, (6, ground+6, 4, 3))
    wall.fill(GRILLE, (7, ground+7, 2, 1))
    wall.fill("#171a1c", (11, ground+2, 10, CANOPY-3))
    wall.fill(DOOR, (13, ground+5, 2, CANOPY-6))
    wall.fill(tone(DOOR, 1.2), (17, ground+5, 2, CANOPY-6))
    wall.fill("#cdb98a", (14, ground+3, 4, 1))
    wall.fill(APRON, (3, ANNEX-2, width//2+1, 2))
    return wall


def _studs(width, rng):
    """The retaining wall: rows of knobbly stones, half painted white."""
    wall = pygame.Surface((width, PLANTER), pygame.SRCALPHA)
    wall.fill(STONE)
    for y in range(2, PLANTER):
        for x in range(y % 2, width, 2):
            wall.fill(STONE_STUD if rng.random() < .6 else STONE_JOINT, (x, y, 1, 1))
    for left in range(5, width-5, 17):             # Mould where the paint has gone.
        span = rng.randrange(8, 13)
        for x in range(left, min(width-1, left+span)):
            for y in range(2+abs(x-left-span//2)//2, PLANTER-1):
                wall.fill(MOULD[(x+2*y) % 3] if rng.random() < .85 else STONE_JOINT, (x, y, 1, 1))
    wall.fill(WHITE_LIGHT, (0, 0, width, 1))
    wall.fill(WHITE_SHADE, (0, 1, width, 1))
    wall.fill("#8c8b82", (0, PLANTER-1, width, 1))
    return wall


def _lapped(wall):
    """Repeat the top row, so that no gap opens under the roof's edge."""
    width, height = wall.get_size()
    tall = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        tall.blit(wall, (0, y), (0, 0, width, 1))
    tall.blit(wall, (0, LAP))
    return tall


# -- The building -----------------------------------------------------------

class _Hall:
    def __init__(self, shape, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "biotechnology")))
        self.canvas = PlanCanvas(shape, QUAD, headroom=ANNEX+16)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        corners = [pygame.Vector2(p) for p in OUTLINE]
        image = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", corners[6:])
        self.main = mask.copy()
        self.main.erase(pygame.mask.from_surface(image), (0, 0))
        self.main = self.main.connected_component()   # Stray edge pixels go to the annex.
        self.annex = mask.copy()
        self.annex.erase(self.main, (0, 0))
        tip = math.floor(OUTLINE[7][0])-1          # Square off the traced corner's last columns.
        self.annex.erase(pygame.Mask((8, mask.get_size()[1]), fill=True), (tip, 0))
        self.a, self.b, self.c, self.d = (self.plan(p) for p in (corners[9], corners[8], corners[7], corners[6]))
        self.notch = self.plan(corners[4]), self.plan(corners[3])

    def plan(self, point):
        """Plan x and d of a traced corner."""
        origin, right, _, far = (pygame.Vector2(p) for p in QUAD)
        along, inward = (right-origin)/self.canvas.width, (far-origin)/self.canvas.length
        offset, area = pygame.Vector2(point)-origin, along.cross(inward)
        return offset.cross(inward)/area, along.cross(offset)/area

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.annex_porch()
        self.annex_roof()
        self.stand(self.b, self.c, _annex_end, ANNEX, .9, lap=True)
        self.stand(self.a, self.b, _annex_side, ANNEX, .97, lap=True)
        self.planter()
        self.side_door()
        self.roof()
        self.eaves()
        self.walls()
        return self.canvas.props

    # -- Shared drawing

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def stand(self, a, b, texture, height, light=1.0, *, lap=False):
        """``texture(width, rng)`` draws the wall in screen columns."""
        width = self.canvas.span(a, b)
        if width > 0:
            wall = texture(width, self.rng)
            if lap:
                wall, height = _lapped(wall), height+LAP
            self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, height)
            self.emit(self.canvas.flush_wall, a, b)

    def box(self, rect, z, up, top, side, *, seams=None, pitch=7, shadow=True):
        """A level box on the roof; ``seams`` rules joints across its length."""
        c = self.canvas
        x0, x1, d0, d1 = rect
        near_left, near_right, far_right, far_left = (x0, d0), (x1, d0), (x1, d1), (x0, d1)
        if shadow:
            c.face(SHADOW, *[(x+1.5, d-2.5, z) for x, d in (near_left, near_right, far_right, far_left)])
        low, high = z, z+up
        c.face(side, (*near_left, low), (*near_right, low), (*near_right, high), (*near_left, high))
        c.face(tone(side, 1.1), (*far_left, low), (*near_left, low), (*near_left, high), (*far_left, high))
        c.face(top, *[(*p, high) for p in (near_left, near_right, far_right, far_left)])
        if seams:
            if x1-x0 > d1-d0:
                for x in range(round(x0)+pitch, round(x1)-1, pitch):
                    c.line(seams, (x, d0, high), (x, d1, high))
            else:
                for d in range(round(d0)+pitch, round(d1)-1, pitch):
                    c.line(seams, (x0, d, high), (x1, d, high))

    def shrub(self, x, d, size, z=0):
        ink, rng = self.canvas.ink, self.rng
        u, v = self.canvas.point(x, d, z)
        pygame.draw.ellipse(ink, LEAVES[2], (u-size//2, v-size//2-1, size+1, size//2+2))
        pygame.draw.ellipse(ink, LEAVES[0], (u-size//2, v-size//2-2, size, size//2+1))
        for _ in range(size):
            ink.fill(rng.choice((LEAVES[1], LEAVES[1], LEAVES[3])),
                     (u-size//2+rng.randrange(1, size), v-size//2-1+rng.randrange(max(1, size//2)), 1, 1))

    def scatter(self, region, z, flecks, share):
        c, rng = self.canvas, self.rng
        rects = region.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(region.count()//share):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if region.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    # -- The newer block over the old entrance

    def annex_porch(self):
        """A flat canopy over the doors, and the ramp's low kerb."""
        c = self.canvas
        (x0, d0), (x1, d1) = self.b, self.c
        left, right = x0+2, x0+(x1-x0)*.56
        reach = 4
        edge = lambda x: d0+(d1-d0)*(x-x0)/(x1-x0)
        near = [(left, edge(left)-reach), (right, edge(right)-reach)]
        far = [(right, edge(right)), (left, edge(left))]
        for (a, b), color in ((near, WHITE), ((far[1], near[0]), WHITE_LIGHT)):
            c.face(color, (*a, CANOPY-1), (*b, CANOPY-1), (*b, CANOPY+2), (*a, CANOPY+2))
            c.line(WHITE_SHADE, (*a, CANOPY-1), (*b, CANOPY-1))
        c.face(WHITE_LIGHT, *[(*p, CANOPY+2) for p in near+far])
        c.line("#d3d6d1", (*far[1], CANOPY+2), (*far[0], CANOPY+2))
        self.emit(c.flush_wall, self.b, self.c)

    def annex_roof(self):
        c, z = self.canvas, ANNEX
        c.stamp(self.annex, z, SLATE)
        self.scatter(self.annex, z, SLATE_FLECKS, 14)
        # The white rim runs around the three free sides only: measured on the
        # whole footprint, it stops where the deck meets the main roof.
        for outer, inner, color in ((4, 6, "#343a43"), (3, 4, WHITE_SHADE), (0, 3, "#fbfbf8")):
            band = inset(self.mask.copy(), outer)
            band.erase(inset(self.mask, inner), (0, 0))
            c.stamp(band.overlap_mask(self.annex, (0, 0)), z, color)
        x, d = (self.a[0]+self.d[0])/2+6, (self.a[1]+self.b[1])/2+4
        self.box((x, x+6, d, d+5), z, 3, METAL, METAL_SIDE, seams=METAL_SEAM, pitch=2, shadow=False)
        c.clip(self._raised(self.annex, 6), z)
        self.emit(c.flush_roof, z)

    @staticmethod
    def _raised(region, up):
        """A roof and the space just above it, for trimming what stands there."""
        tall = region.copy()
        for k in range(1, up+1):
            tall.draw(region, (0, -k))
        return tall

    # -- Beside the walls

    def planter(self):
        """The studded stone wall in front of the half-sunken windows."""
        c, rng = self.canvas, self.rng
        left, right, near = 5, 69, -4
        c.face(SOIL, (left, near, PLANTER), (right, near, PLANTER),
               (right, EAVE, PLANTER), (left, EAVE, PLANTER))
        for _ in range(230):                       # Weeds have taken over the bed.
            c.ink.fill(rng.choice((tone(SOIL, .8), LEAVES[0], LEAVES[0], LEAVES[1], LEAVES[2])),
                       (*c.point(rng.uniform(left+1, right-3), rng.uniform(near+1, EAVE-1), PLANTER), 2, 1))
        for x in (9, 24, 29, 47, 63):
            self.shrub(x, -.5, rng.choice((4, 5)), PLANTER)
        self.emit(c.flush_wall, (left, near), (right, near))
        self.stand((left, near), (right, near), _studs, PLANTER, .95)
        self.stand((left, EAVE), (left, near), _studs, PLANTER)
        # Weeds along the foot of the western half.
        for x in (153, 176, 182, 205, 226):
            self.shrub(x, -1, rng.choice((4, 5, 6)))
        self.emit(c.flush_wall, (130, -1), (235, -1))

    def side_door(self):
        """The red canopy in the east wall."""
        z, d0, d1 = 13, 43, 55
        self.box((-5, EAVE, d0, d1), z, 2, RED_LIGHT, RED, shadow=False)
        self.canvas.line(RED_DARK, (-5, d1, z), (-5, d0, z))
        self.emit(self.canvas.flush_wall, (-1, d1), (-1, d0))

    # -- The roof

    def roof(self):
        c, rng, z = self.canvas, self.rng, HEIGHT
        c.stamp(self.main, z, DECK)
        self.scatter(self.main, z, DECK_FLECKS, 12)
        for _ in range(90):                        # Damp gathers below the plant.
            x, d = rng.choice(((30, 40), (110, 40), (150, 45), (180, 35), (75, 70)))
            c.ink.fill(DAMP, (*c.point(rng.gauss(x, 16), rng.gauss(d, 11), z), rng.randint(3, 8), 1))
        c.clip(self.main, z)
        self.parapet(z)
        self.plant(z)
        self.rails(z)
        c.clip(self._raised(self.main, 11), z)
        self.emit(c.flush_roof, z)

    def parapet(self, z):
        """The slab's pale lip, with the gutter's shade inside it."""
        c = self.canvas
        for outer, inner, color in ((4, 5, SHADOW), (2, 4, "#c9c8c0"), (0, 2, WHITE_LIGHT)):
            band = inset(self.mask.copy(), outer)
            band.erase(inset(self.mask, inner), (0, 0))
            c.stamp(band.overlap_mask(self.main, (0, 0)), z, color)

    def plant(self, z):
        """Fume ducts, air handlers and chillers, as on the orthophoto."""
        c = self.canvas
        pieces = []

        def add(rect, draw):
            pieces.append((c.at(rect[0], rect[2]).y, len(pieces), rect, draw))
        for rect in AIR_HANDLERS:
            add(rect, lambda r: self.box(r, z, 5, METAL, METAL_SIDE, seams=METAL_SEAM, pitch=5))
        for rect in COOLERS:
            add(rect, lambda r: self.box(r, z, 5, "#dddcd5", "#a3a39d", seams=METAL_SIDE, pitch=2))
        for rect in BOXES:
            add(rect, lambda r: self.box(r, z, 4, "#cdcac1", "#938f86", seams=METAL_SIDE, pitch=3))
        for rect in BLOWERS:
            add(rect, lambda r: self.blower(r, z))
        for rect in CONDENSERS:
            add(rect, lambda r: self.condenser(r, z))
        for rect in DUCTS_ACROSS:
            add(rect, lambda r: self.box(r, z+1, 4, DUCT, DUCT_SIDE, seams=DUCT_SEAM))
        add((215, 220, 20, 80), lambda r: self.box(r, z, 2, BLUE, BLUE_SIDE, seams=tone(BLUE, .85), pitch=11))
        add((5, 40, 73, 79), lambda r: self.box(r, z, 7, CREAM, CREAM_SIDE, seams=tone(CREAM, .93), pitch=9))
        for x, d in CAPS:
            add((x-2, x+2, d-2, d+2), lambda r: self.drum((r[0]+r[1])/2, (r[2]+r[3])/2, 6, z, 3))
        for _, _, rect, draw in sorted(pieces, key=lambda piece: piece[:2]):
            draw(rect)
        for k in range(3):                         # Slim chilled-water lines.
            for shift, color in ((0, SHADOW), (2, BLUE_PALE)):
                c.line(color, (70+k*3, 47, z+shift), (70+k*3, 70, z+shift))
        for rect in sorted(DUCTS_ALONG, key=lambda r: c.at(r[0], r[2]).y):
            self.box(rect, z+4, 3, DUCT, DUCT_SIDE, seams=DUCT_SEAM)
        self.plenum(z)
        self.stack(z)

    def blower(self, rect, z):
        """A fan on its frame below a swept white duct."""
        x0, x1, d0, d1 = rect
        self.box((x0, x1, d0, d1), z, 3, LOUVRE, tone(LOUVRE, .75))
        c, middle = self.canvas, (d0+d1)/2
        for shift, color, width in ((4, METAL_SIDE, 4), (6, CAP, 3)):
            c.line(color, (x0+1, middle, z+shift), (x1-5, middle+1, z+shift), width)
        self.drum(x1-3, middle, 6, z+2, 3)

    def condenser(self, rect, z):
        """A grey frame around dark louvres and two fans."""
        x0, x1, d0, d1 = rect
        self.box(rect, z, 6, METAL, METAL_SIDE)
        c, top = self.canvas, z+6
        c.face(LOUVRE, *[(x, d, top) for x, d in ((x0+2, d0+2), (x1-2, d0+2), (x1-2, d1-2), (x0+2, d1-2))])
        for x in range(round(x0)+4, round(x1)-2, 3):
            c.line(METAL_SEAM, (x, d0+2, top), (x, d1-2, top))

    def drum(self, x, d, size, z, up):
        u, v = self.canvas.point(x, d, z)
        tall = max(3, round(size*.7))
        ink = self.canvas.ink
        pygame.draw.ellipse(ink, SHADOW, (u-size//2+1, v-tall//2+1, size+1, tall))
        for k in range(up):
            pygame.draw.ellipse(ink, METAL_SIDE, (u-size//2, v-tall//2-k, size, tall))
        pygame.draw.ellipse(ink, CAP, (u-size//2, v-tall//2-up, size, tall))

    def plenum(self, z):
        """The fan-shaped cream hood in the middle of the ducts."""
        c, top = self.canvas, z+8
        flare = [(128, 14), (155, 14), (152, 24), (146, 32), (138, 32), (131, 24)]
        c.face(DUCT_SIDE, *[(x, d, top-3) for x, d in flare])
        c.face(DUCT, *[(x, d, top) for x, d in flare])
        for x, d in flare[1:]:
            c.line(DUCT_SEAM, (141, 14, top), (x, d, top))
        # A grey flexible duct winds from the front towards the old entrance.
        path = [(116, 6), (112, 12), (107, 22), (106, 33)]
        for shift, color, width in ((0, SHADOW, 5), (3, METAL_SIDE, 5), (5, CAP, 4)):
            for a, b in zip(path, path[1:]):
                c.line(color, (*a, z+shift), (*b, z+shift), width)
        for a, b in zip(path, path[1:]):
            middle = (a[0]+b[0])/2, (a[1]+b[1])/2
            c.line(METAL_SEAM, (middle[0]-1.5, middle[1]-1, z+5), (middle[0]+1.5, middle[1]+1, z+5))

    def stack(self, z):
        """The white exhaust fan and its forked duct, near the west end."""
        c, fan = self.canvas, (226, 39)
        for end in ((199, 31), (199, 48)):
            for shift, color, width in ((1, SHADOW, 4), (4, METAL_SIDE, 4), (6, CAP, 3)):
                c.line(color, (218, 39, z+shift), (*end, z+shift), width)
        c.line(METAL_SIDE, (fan[0]-3, fan[1], z+4), (214, fan[1], z+4), 4)
        c.line(CAP, (fan[0]-3, fan[1], z+6), (214, fan[1], z+6), 3)
        self.drum(*fan, 10, z, 7)
        u, v = c.point(*fan, z+7)
        pygame.draw.ellipse(c.ink, LOUVRE, (u-3, v-2, 6, 4))
        pygame.draw.ellipse(c.ink, METAL_SIDE, (u-3, v-2, 6, 4), 1)

    def rails(self, z):
        """The thin pipe rail along the two visible edges."""
        c, up = self.canvas, 4
        a, d = self.a[0], self.d[0]
        for start, stop in (((2, 80), (2, 2)), ((2, 2), (a-2, 2)), ((d+2, 2), (WIDTH-3, 2))):
            start, stop = pygame.Vector2(start), pygame.Vector2(stop)
            count = max(1, round(start.distance_to(stop)/10))
            for k in range(count+1):
                foot = start.lerp(stop, k/count)
                c.line(METAL_SIDE, (*foot, z+1), (*foot, z+up-1))
            c.line(RAIL, (*start, z+up), (*stop, z+up))

    # -- The main walls

    def eaves(self):
        rng = self.rng
        for a, b, light in (((0, 0), (WIDTH, 0), .94), ((0, DEPTH), (0, 0), 1), (*self.notch, .94)):
            width = self.canvas.span(a, b)
            self.canvas.sheet(shade(_lapped(_fascia(width, rng)), light), a, b, HEIGHT+LAP)
            self.trim()
            self.emit(self.canvas.flush_wall, a, b)

    def trim(self):
        """Drop spare rows that stick out beyond the roof instead of hiding."""
        ink = self.canvas.ink
        below = pygame.Mask(ink.get_size())
        x, y = round(self.canvas.offset.x), round(self.canvas.offset.y)-HEIGHT
        for k in range(FASCIA+1):
            below.draw(self.mask, (x, y+k))
        below.invert()
        below.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def walls(self):
        c = self.canvas
        (nx, nd), (fx, fd) = self.notch
        self.ground((0, 0), (WIDTH, 0), (WIDTH, EAVE), (0, EAVE))
        self.stand((EAVE, EAVE), (WIDTH-EAVE, EAVE), _front, WALL, .94)
        self.ground((0, DEPTH), (0, 0), (EAVE, 0), (EAVE, DEPTH))
        near, far = (EAVE, EAVE), (EAVE, DEPTH-EAVE)
        door = round(c.span(far, (EAVE, 52)))
        self.stand(far, near, lambda w, rng: _gable(w, rng, door), WALL)
        # A stub of the rear block shows past the west end.
        self.stand((nx, nd+EAVE), (fx-EAVE, fd+EAVE), lambda w, rng: self.stub(w), WALL, .9)

    def ground(self, a, b, *inner):
        """A strip of concrete under the eave."""
        self.canvas.face(APRON, *[(*p, 0) for p in (a, b, *inner)])
        self.emit(self.canvas.flush_wall, a, b)

    @staticmethod
    def stub(width):
        wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
        wall.fill(PANEL)
        _shade_top(wall)
        return wall
