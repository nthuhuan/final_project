"""同位素館: a white tiled two-storey block behind a long cream bungalow.

References:
- The university's three photographs of the entrance court,
  https://attractions.site.nthu.edu.tw/p/404-1515-186497.php?Lang=en
  and an older one, https://campusmap.cc.nthu.edu.tw/tour/spring41.jpg
- Google Street View from the road (February and October 2026), around
  24.7893 N, 120.9926 E, for the bungalow's end and the blank annex wall.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2) for every roof. The traced
  outline lies on it one to one, at about 4.6 art pixels to the metre.

map.svg turns the campus so that real north points to the lower right. The
bungalow's road end and the entrance court therefore face the lower left.

The block wears small square white tiles with dark joints. A tiled porch with
gilt characters on its right-hand pier stands before dark glass doors, below
high windows with yellow-green curtains. Further on the wall steps down and
turns blank. The bungalow has cream piers under a deep concrete eave, and its
road end hides behind a round green awning and a timber pergola.

No photograph shows the side that adjoins the reactor: its plain windows and
metal siding are a guess. Plan x runs from the road along the bungalow's court
side, and d runs from that line away from the viewer, so the block has d < 0.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone
from ..vegetation_art import tree_prop


LOW = 20              # The bungalow's roof.
PORCH = 23
SHED = 24             # Two metal roofs against the reactor, the far one higher.
LOFT = 28
ANNEX = 34
MAIN = 40
TOWER = MAIN+10       # The stair tower in the middle of the block.
LAP = 2               # Spare rows of wall that tuck under a roof's edge.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (190.5, 1.3), (0.1, 158.9), (69.7, 244.1), (141.9, 182.7), (149.6, 193.0), (143.3, 197.7),
    (160.6, 220.9), (172.3, 211.9), (218.5, 272.6), (321.8, 192.1), (247.8, 95.4), (261.2, 84.1),
)

# Plan stations read off the orthophoto.
STEP = -74            # The annex begins here along the entrance side.
SHEDS = 152           # ... and the metal roofs behind it begin here.
SPLIT = -84
BACK = -61
STAIR = (152, 171, -36, 1)
GAP = (101, 231, 27)  # The dark gap between block and bungalow.

TILE = "#eef0ee"
TILE_LIGHT = "#f9faf7"
TILE_JOINT = "#d3d7d7"
TILE_MID = "#c6cbcb"
TILE_DARK = "#9ba2a4"
COPING = "#fafaf6"
COPING_SHADE = "#a9aeae"
STAIN = "#c9ccc6"

REVEAL = "#59605f"
GLASS = "#39434a"
PANES = ("#4b5960", "#5c6b70", "#414d55")
SKY = "#93aab4"
CURTAIN = "#a8c447"
CURTAIN_DARK = "#86a233"
DRAPE = ("#b9b7aa", "#9a9b92")
FRAME = "#c3c8c6"
DOORWAY = "#23282b"
DOOR = "#3d484c"
MAT = "#b9b4a8"
GILT = "#c08a2c"
GILT_LIGHT = "#e2b452"
NOTICE = "#e9ebe4"

AC = "#eceee8"
AC_SHADE = "#aab0ad"
AC_FAN = "#59625f"
PIPE = "#7f878b"
PIPE_LIGHT = "#a9b0b2"

CREAM = "#e9e0c3"
CREAM_LIGHT = "#f5eed6"
CREAM_SHADE = "#cdc2a1"
CREAM_DARK = "#a99f82"
GREEN_WALL = "#cbd895"
GREEN_SHADE = "#a9b974"
EAVE = "#9b948a"
EAVE_LIGHT = "#bdb6aa"
EAVE_DARK = "#6b655e"
EAVE_STAIN = "#7d766d"
SOFFIT = "#4a4641"

AWNING = "#3d8466"
AWNING_LIGHT = "#74b592"
AWNING_DARK = "#26594a"
SHEET = "#9fcda4"
SHEET_LIGHT = "#bfe0bd"
SHEET_DARK = "#78b48c"
IRON = "#3a3f40"
TIMBER = "#ad663c"
TIMBER_LIGHT = "#d08d58"
TIMBER_DARK = "#70402a"

DECK = "#615d60"
DECK_FLECKS = ("#6b676a", "#575356", "#676264", "#5d5a5e")
DECK_SEAM = "#4f4b4f"
DECK_LIGHT = "#767174"
METAL = "#b9c2c3"
METAL_RIB = "#a2acae"
METAL_DARK = "#7d878a"
SLATE = "#8d9599"
SLATE_FLECKS = ("#979fa2", "#838b90")
IVORY = "#e6e5d6"
IVORY_RIB = "#d2d1bf"
IVORY_DARK = "#aaa997"
PATIO = "#cdb79b"
PATIO_JOINT = "#b7a084"
TOWER_DECK = "#5c6663"
RED = "#b2564b"

EARTH = "#77664a"
KERB = "#a9a69d"
KERB_DARK = "#7d7a72"
LEAVES = ("#5c8a3c", "#7fab4c", "#3c6531", "#a3c763")
BUSHES = ("#416a3c", "#5d8745", "#2b4b2d", "#7fa356")


def isotope_props(shape, rings, mask):
    """Build 同位素館 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = [min(rings[0], key=lambda p: p.distance_to(corner)) for corner in OUTLINE]
    if any(p.distance_to(corner) > 1.5 for p, corner in zip(corners, OUTLINE)):
        return []
    return _Isotope(shape, corners, mask).build()


# -- White tile ---------------------------------------------------------------

def _tile(width, height, rng):
    """Square white tiles: a grid of joints that stays visible from afar."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(TILE)
    for y in range(3, height, 4):
        wall.fill(TILE_JOINT, (0, y, width, 1))
    for x in range(2, width, 4):
        wall.fill(TILE_JOINT, (x, 0, 1, height))
    for _ in range(width*height//45):
        wall.fill(rng.choice((TILE_LIGHT, TILE_LIGHT, STAIN)),
                  (rng.randrange(max(1, width)), rng.randrange(height), 2, 1))
    return wall


def _coped(wall):
    wall.fill(COPING, (0, 0, wall.get_width(), 2))
    wall.fill(TILE_MID, (0, 2, wall.get_width(), 1))
    return wall


def _window(wall, x, y, w, h, rng, *, curtain=None):
    """A low transom over taller panes, set into the tiles."""
    wall.fill(REVEAL, (x-1, y-1, w+2, h+1))
    wall.fill(rng.choice(PANES), (x, y, w, 2))
    wall.fill(FRAME, (x, y+2, w, 1))
    for left in range(x, x+w, 4):
        span = min(3, x+w-left)
        wall.fill(curtain or rng.choice(PANES+DRAPE), (left, y+3, span, h-3))
        if curtain:
            wall.fill(CURTAIN_DARK, (left, y+3, span, 1))
        elif rng.random() < .5:
            wall.fill(SKY, (left, y+3, min(2, span), 1))
        if left+3 < x+w:
            wall.fill(FRAME, (left+3, y, 1, h))
    wall.fill(TILE_LIGHT, (x-1, y+h, w+2, 1))


def _unit(wall, x, y):
    """An air conditioner on its bracket."""
    wall.fill(AC_SHADE, (x, y, 5, 4))
    wall.fill(AC, (x, y, 5, 1))
    wall.fill(AC, (x, y+1, 1, 3))
    wall.fill(AC_FAN, (x+1, y+1, 3, 2))
    wall.fill(AC_SHADE, (x+2, y+1, 1, 1))
    wall.fill(REVEAL, (x, y+4, 5, 1))


def _above_porch(width, rng):
    """The entrance side's upper windows, with their yellow-green curtains."""
    wall = _tile(width, MAIN, rng)
    _window(wall, 3, 9, 2, 8, rng, curtain=CURTAIN)
    _window(wall, 8, 9, 2, 8, rng, curtain=CURTAIN)
    _window(wall, 13, 9, 9, 8, rng, curtain=CURTAIN)
    _window(wall, 26, 9, 2, 8, rng)
    wall.fill(PIPE, (6, 5, 1, MAIN-5))
    wall.fill(PIPE_LIGHT, (6, 4, 2, 1))
    return _coped(wall)


def _entrance_side(width, rng):
    """Beyond the porch: two upper windows, air conditioners, ground floor."""
    wall = _tile(width, MAIN, rng)
    _window(wall, 2, 9, 3, 8, rng)
    _window(wall, 11, 9, 6, 8, rng)
    _window(wall, 2, 25, 4, 5, rng)
    _window(wall, 11, 24, 6, 10, rng)
    _unit(wall, 6, 16)
    _unit(wall, 13, 18)
    return _coped(wall)


def _blank(width, height, rng):
    """The annex: tiles, two joints and the tracks of rain."""
    wall = _tile(width, height, rng)
    for t in (.36, .7):
        wall.fill(TILE_MID, (round(width*t), 3, 1, height-3))
    for _ in range(width//6):
        wall.fill(STAIN, (rng.randrange(width), 3, 1, rng.randrange(4, 13)))
    return _coped(wall)


def _annex_side(width, rng):
    """The annex towards the reactor, with plain windows on two floors."""
    wall = _tile(width, ANNEX, rng)
    for x in range(5, width-8, 13):
        _window(wall, x, 7, 6, 7, rng)
        _window(wall, x, 21, 6, 8, rng)
        if rng.random() < .6:
            _unit(wall, x+6, 12)
    return _coped(wall)


def _porch(width, rng):
    """A tiled frame with a solid parapet around a dark glazed doorway."""
    wall = _tile(width, PORCH, rng)
    left, right = 3, width-4
    top = 8
    wall.fill(TILE_DARK, (left, top, right-left, 1))
    wall.fill(DOORWAY, (left, top+1, right-left, PORCH-top-1))
    wall.fill(DOOR, (left+1, top+4, right-left-1, PORCH-top-6))
    wall.fill(SKY, (left+1, top+3, right-left-1, 1))
    for x in range(left+1, right, 3):             # Aluminium frames.
        wall.fill(FRAME, (x, top+3, 1, PORCH-top-5))
    wall.fill(NOTICE, (left+3, top+8, 1, 1))
    wall.fill(NOTICE, (right-2, top+8, 1, 1))
    wall.fill(MAT, (left, PORCH-2, right-left, 2))
    for k, y in enumerate(range(3, PORCH-4, 2)):  # 原科中心同位素館, one mark each.
        wall.fill(GILT if k % 2 else GILT_LIGHT, (right+1, y, 2, 1))
        wall.fill(GILT, (right+1+k % 2, y+1, 1, 1))
    wall.fill(TILE_MID, (right, top, 1, PORCH-top))
    return _coped(wall)


def _siding(width, height, rng):
    """Ribbed metal sheets over a rendered base."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(METAL)
    for x in range(1, width, 3):
        wall.fill(METAL_RIB, (x, 0, 1, height))
    wall.fill(CREAM_SHADE, (0, height-6, width, 6))
    for x in range(7, width-9, 17):
        wall.fill(REVEAL, (x, 7, 8, 6))
        wall.fill(rng.choice(PANES), (x+1, 8, 3, 4))
        wall.fill(rng.choice(PANES), (x+5, 8, 2, 4))
    wall.fill(IVORY, (0, 0, width, 1))
    wall.fill(METAL_DARK, (0, 1, width, 1))
    return wall


# -- The bungalow's walls -----------------------------------------------------

def _eave(wall, rng):
    """Two concrete slabs, the upper one set back, over a deep shadow."""
    width = wall.get_width()
    wall.fill(EAVE_LIGHT, (0, 0, width, 1))
    wall.fill(EAVE, (0, 1, width, 3))
    for _ in range(width//3):
        wall.fill(rng.choice((EAVE_STAIN, EAVE_LIGHT, EAVE_STAIN)),
                  (rng.randrange(width), rng.randrange(1, 4), rng.randint(1, 3), 1))
    wall.fill(EAVE_DARK, (0, 4, width, 1))
    wall.fill(SOFFIT, (0, 5, width, 1))
    return wall


def _piers(width, rng):
    """The court side: cream piers, sunken bays, windows and pipes."""
    wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
    wall.fill(CREAM_SHADE)
    count = max(1, round(width/12))
    for k in range(count):
        left = round(k*width/count)
        w = round((k+1)*width/count)-left
        wall.fill(tone(CREAM_SHADE, .86), (left, 6, w, 2))
        if k == 1:                                # A grille over the service door.
            wall.fill(DOORWAY, (left+4, 8, 6, LOW-8))
            for x in range(left+4, left+10, 2):
                wall.fill("#7a5a48", (x, 8, 1, LOW-8))
        elif w > 8:
            wall.fill(CREAM_DARK, (left+4, 7, w-5, 6))
            wall.fill(rng.choice(PANES), (left+5, 8, max(1, (w-7)//2), 4))
            wall.fill(rng.choice(PANES), (left+5+(w-7)//2+1, 8, max(1, (w-7)//2), 4))
            wall.fill(SKY, (left+5, 8, 2, 1))
            if k % 2 == 0:
                _unit(wall, left+4, 13)
        wall.fill(CREAM_LIGHT, (left, 6, 3, LOW-6))
        wall.fill(CREAM, (left+1, 6, 2, LOW-6))
        wall.fill(CREAM_DARK, (left+3, 6, 1, LOW-6))
    wall.fill(PIPE, (15, 5, 1, LOW-5))
    wall.fill(PIPE_LIGHT, (14, 6, 1, LOW-6))
    wall.fill(CREAM_DARK, (0, LOW-1, width, 1))
    return _eave(wall, rng)


def _road_end(width, rng):
    """Pale green walls round a gate; cream bays behind the pergola."""
    wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
    wall.fill(CREAM)
    green = round(width*.62)
    wall.fill(GREEN_WALL, (0, 6, green, LOW-9))
    wall.fill(GREEN_SHADE, (0, 6, green, 3))
    wall.fill(CREAM_LIGHT, (0, LOW-4, green, 3))
    for x in (4, 11):
        wall.fill(CREAM_LIGHT, (x-1, 10, 5, 7))
        wall.fill(rng.choice(PANES), (x, 11, 3, 5))
        wall.fill(SKY, (x, 12, 1, 2))
    gate = round(width*.27)
    wall.fill(tone(GREEN_SHADE, .7), (gate, 7, 18, LOW-7))
    wall.fill(DOORWAY, (gate+5, 8, 7, LOW-8))
    for x in range(gate, gate+18, 2):
        wall.fill(IRON, (x, 10, 1, LOW-10))
    wall.fill(IRON, (gate, 10, 18, 1))
    wall.fill(IRON, (gate, 14, 18, 1))
    for x in range(green, width-3, 9):
        wall.fill(CREAM_LIGHT, (x, 6, 2, LOW-6))
        wall.fill(CREAM_DARK, (x+2, 6, 1, LOW-6))
        wall.fill(rng.choice(PANES), (x+4, 8, 4, 4))
        wall.fill(SKY, (x+4, 8, 1, 1))
    _unit(wall, green+3, 13)
    wall.fill(CREAM_DARK, (0, LOW-1, width, 1))
    return _eave(wall, rng)


def _gap_side(width, rng):
    """The bungalow across the dark gap: shaded bays, doors and condensers."""
    wall = pygame.Surface((max(1, width), LOW), pygame.SRCALPHA)
    wall.fill(CREAM_SHADE)
    for x in range(3, width-6, 11):
        wall.fill(rng.choice(PANES), (x, 5, 6, 4))
        wall.fill(CREAM_DARK, (x, 9, 6, 1))
    wall.fill(EAVE_LIGHT, (0, 0, width, 1))
    wall.fill(EAVE, (0, 1, width, 2))
    wall.fill(EAVE_DARK, (0, 3, width, 1))
    return wall


# -- The building -------------------------------------------------------------

class _Isotope:
    """Paints in footprint pixels; ``on`` turns a plan station into one."""

    def __init__(self, shape, corners, mask):
        self.ring = corners
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "isotope")))
        self.canvas = PlanCanvas(shape, ((0, 0), (100, 0), (100, 100), (0, 100)), headroom=TOWER+20)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        self.corner = corners[2]
        self.along = (corners[11]-corners[2]).normalize()
        self.inward = (corners[1]-corners[2]).normalize()

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.divide()
        self.flowerbed()
        self.court_hedge()
        self.pergola()
        self.awning()
        self.porch()
        self.annex()
        self.sheds()
        self.tower()
        self.block()
        self.bungalow()
        return self.canvas.props

    # -- Plan

    def on(self, x, d):
        return self.corner+self.along*x+self.inward*d

    def polygon(self, *points):
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", points)
        return pygame.mask.from_surface(image)

    def region(self, *points):
        return self.mask.overlap_mask(self.polygon(*points), (0, 0))

    def divide(self):
        """Share every footprint pixel out between the roofs."""
        ring, on = self.ring, self.on
        self.low = self.region(ring[3], ring[10], on(270, -2), on(270, 130), on(-20, 130), on(-20, -2))
        x0, x1, d = GAP
        self.gap = self.low.overlap_mask(
            self.polygon(on(x0, -3), on(x1, -3), on(x1, d), on(x0, d)), (0, 0))
        block = self.mask.copy()
        block.erase(self.low, (0, 0))
        # Single pixels of the stepped mask beyond the line belong to the bungalow.
        crumbs = block.copy()
        block = block.connected_component()
        crumbs.erase(block, (0, 0))
        self.low.draw(crumbs, (0, 0))
        self.low.erase(self.gap, (0, 0))
        self.front = block.overlap_mask(
            self.polygon(ring[3], ring[7], ring[6]+(4, 12), ring[5]+(-12, 8)), (0, 0))
        self.blank = block.overlap_mask(
            self.polygon(on(60, STEP), on(SHEDS, STEP), on(SHEDS, -140), on(60, -140)), (0, 0))
        self.blank.erase(self.front, (0, 0))
        metal = block.overlap_mask(
            self.polygon(on(SHEDS, BACK), on(260, BACK), on(260, -140), on(SHEDS, -140)), (0, 0))
        metal.erase(self.blank, (0, 0))
        self.loft = metal.overlap_mask(
            self.polygon(on(SHEDS-9, SPLIT), on(260, SPLIT), on(260, -40), on(SHEDS-9, -40)), (0, 0))
        self.shed = metal
        self.shed.erase(self.loft, (0, 0))
        self.top = block
        for part in (self.front, self.blank, self.shed, self.loft):
            self.top.erase(part, (0, 0))
        crumbs = self.top.copy()
        self.top = self.top.connected_component()
        crumbs.erase(self.top, (0, 0))
        self.blank.draw(crumbs, (0, 0))

    # -- Drawing

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def stand(self, a, b, texture, height, light=1.0, coping=COPING):
        """``texture`` is called with the wall's width in screen columns."""
        c = self.canvas
        width = c.span(a, b)
        if width <= 0:
            return
        # A steep wall drops several rows from column to column: carry its
        # coping on below the roof, but never past the roof's edge.
        lap = 2*LAP+math.ceil(abs(b[1]-a[1])/width)
        strip = pygame.Surface((width, lap), pygame.SRCALPHA)
        strip.fill(tone(coping, light))
        c.sheet(strip, a, b, height+lap)
        below = pygame.Mask(c.ink.get_size())
        x, y = round(c.offset.x), round(c.offset.y)-height
        for k in range(0, lap, 2):
            below.draw(self.mask, (x, y+k))
        below.invert()
        below.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        wall = pygame.Surface((width, height+1), pygame.SRCALPHA)
        face = texture(width)
        wall.blit(face, (0, 1))                   # The lowest row closes a steep wall's foot.
        wall.blit(face, (0, 0))
        c.sheet(shade(wall, light) if light != 1 else wall, a, b, height)
        self.emit(c.flush_wall, a, b)

    def deck(self, roof, z, color=DECK, flecks=DECK_FLECKS):
        c, rng = self.canvas, self.rng
        c.stamp(roof, z, color)
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//24):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def roofline(self, roof, z, rim, inner, width=2):
        """A level parapet; the far one also shows its shaded inner face."""
        c = self.canvas
        c.clip(roof, z)
        core = inset(roof.copy(), width)
        face = core.copy()
        face.erase(core, (0, 2))
        c.stamp(face, z, inner)
        edge = roof.copy()
        edge.erase(core, (0, 0))
        c.stamp(edge, z, rim)

    def quad(self, x0, x1, d0, d1):
        """Near-left, near-right, far-right and far-left corners of a box."""
        return self.on(x0, d0), self.on(x1, d0), self.on(x1, d1), self.on(x0, d1)

    def slab(self, color, x0, x1, d0, d1, z):
        self.canvas.face(color, *[(*p, z) for p in self.quad(x0, x1, d0, d1)])

    def line(self, color, a, b, z, width=1):
        self.canvas.line(color, (*self.on(*a), z), (*self.on(*b), z), width)

    def box(self, x0, x1, d0, d1, z, up, top, side, ribs=None, shadow=DECK_SEAM):
        """A raised block: its road end and court side face the viewer."""
        c = self.canvas
        near_left, near_right, far_right, far_left = corners = self.quad(x0, x1, d0, d1)
        if shadow:
            c.face(shadow, *[(p.x+1, p.y+2, z) for p in corners])
        for a, b, light in ((far_left, near_left, .86), (near_left, near_right, 1)):
            c.face(tone(side, light), (*a, z), (*b, z), (*b, z+up), (*a, z+up))
        c.face(top, *[(*p, z+up) for p in corners])
        if ribs:
            steps = max(2, round((x1-x0)/4))
            for k in range(1, steps):
                x = x0+(x1-x0)*k/steps
                self.line(ribs, (x, d0), (x, d1), z+up)

    def vent(self, x, d, z, color=AC):
        """A small capped pipe or fan on a roof."""
        u, v = self.canvas.point(*self.on(x, d), z)
        ink = self.canvas.ink
        ink.fill(DECK_SEAM, (u-1, v+1, 5, 1))
        ink.fill(AC_SHADE, (u-1, v-1, 4, 2))
        ink.fill(color, (u-1, v-3, 4, 2))
        ink.fill(AC_FAN, (u, v-1, 2, 1))

    # -- In front of the walls

    def foliage(self, spot, size, colors, z=0):
        """A round bush with light on its upper left."""
        ink, rng = self.canvas.ink, self.rng
        u, v = self.canvas.point(*spot, z)
        tall = max(3, size*3//4)
        pygame.draw.ellipse(ink, colors[2], (u-size//2, v-tall, size, tall+1))
        pygame.draw.ellipse(ink, colors[0], (u-size//2, v-tall, size-1, tall-1))
        for _ in range(size*tall//7):
            x, y = rng.gauss(-.6, size/5), rng.gauss(-tall*.6, tall/6)
            if abs(x) < size/2-1 and -tall < y < -1:
                ink.fill(rng.choice((colors[1], colors[1], colors[3])), (round(u+x), round(v+y), 1, 1))

    def flowerbed(self):
        """A low tiled bed between the porch and the annex, then bare shrubs."""
        c, ring = self.canvas, self.ring
        start, stop = ring[7], ring[7].lerp(ring[8], .44)
        out = -self.along*8
        a, b = start+out, stop+out
        c.face(EARTH, (*a, 3), (*b, 3), (*stop, 3), (*start, 3))
        self.foliage(start.lerp(stop, .4)+out*.45, 10, BUSHES, 3)
        for t in (.62, .78, .94):
            self.foliage(start.lerp(stop, t)+out*.55, 6, LEAVES, 2)
        c.face(TILE, (*a, 0), (*b, 0), (*b, 4), (*a, 4))
        c.line(COPING, (*a, 4), (*b, 4))
        c.line(TILE_JOINT, (*a, 2), (*b, 2))
        c.face(TILE_MID, (*b, 0), (*stop, 0), (*stop, 4), (*b, 4))
        c.line(COPING, (*b, 4), (*stop, 4))
        self.emit(c.flush_wall, ring[7], ring[8])
        for t, size in ((.5, 7), (.57, 9), (.64, 7), (.76, 6), (.83, 8)):
            self.foliage(ring[7].lerp(ring[8], t)-self.along*3, size, BUSHES)
        self.emit(c.flush_wall, ring[7], ring[8])

    def court_hedge(self):
        """The clipped hedge in its kerb, and the cherry tree at its end."""
        c, rng = self.canvas, self.rng
        x0, x1, near, far = 27, 85, -7, -2
        self.cherry(self.on(68, -3.5))
        ends = [self.on(x, near) for x in (x0, x1)]
        c.face(LEAVES[0], (*ends[0], 1), (*ends[1], 1), (*ends[1], 5), (*ends[0], 5))
        side = self.on(x0, far)
        c.face(LEAVES[2], (*side, 1), (*ends[0], 1), (*ends[0], 5), (*side, 5))
        self.slab(LEAVES[1], x0, x1, near, far, 5)
        for _ in range(170):
            spot = self.on(rng.uniform(x0+1, x1-1), rng.uniform(near+.5, far-.5))
            c.ink.fill(rng.choice((LEAVES[0], LEAVES[3], LEAVES[1])), (*c.point(*spot, 5), 1, 1))
        for _ in range(60):
            spot = self.on(rng.uniform(x0, x1), near)
            c.ink.fill(rng.choice((LEAVES[2], LEAVES[1])), (*c.point(*spot, rng.randint(2, 4)), 1, 1))
        c.line(KERB, (*ends[0], 1), (*ends[1], 1))
        c.line(KERB_DARK, (*ends[0], 0), (*ends[1], 0))
        self.emit(c.flush_wall, self.ring[2], self.ring[3])

    def cherry(self, spot):
        """The tree from the spring photograph, small enough to see past."""
        sprite = tree_prop(0, 0, "櫻花樹", seed_for("isotope-cherry"), 13)
        self.canvas.ink.blit(sprite.image, sprite.rect.move(self.canvas.point(*spot, 4)))
        self.emit(self.canvas.flush_wall, self.ring[2], self.ring[3])

    def pergola(self):
        """Brown rafters on braced posts before the bungalow's road end."""
        c = self.canvas
        start, stop, near, far, z = 56, 4, -6, 0, 11
        for d in range(stop, start+1, 4):
            c.line(TIMBER_DARK, (*self.on(near-1, d), z-1), (*self.on(far, d), z-1))
            c.line(TIMBER_LIGHT, (*self.on(near-1, d), z), (*self.on(far, d), z))
        c.line(TIMBER, (*self.on(far, start), z-1), (*self.on(far, stop), z-1))
        c.line(TIMBER_DARK, (*self.on(near, start+1), z-3), (*self.on(near, stop-1), z-3))
        c.line(TIMBER, (*self.on(near, start+1), z-2), (*self.on(near, stop-1), z-2))
        c.line(TIMBER_LIGHT, (*self.on(near, start+1), z-1), (*self.on(near, stop-1), z-1))
        for k in range(4):
            d = start-2-(start-stop-4)*k/3
            foot = self.on(near, d)
            c.line(TIMBER_DARK, (foot.x+1, foot.y, 0), (foot.x+1, foot.y, z-3))
            c.line(TIMBER, (*foot, 0), (*foot, z-3))
            for way in (-4, 4):
                if stop <= d+way <= start:
                    c.line(TIMBER, (*foot, z-7), (*self.on(near, d+way), z-3))
        self.emit(c.flush_wall, self.ring[1], self.ring[2])

    def awning(self):
        """A round green awning along most of the road end."""
        c = self.canvas
        start, stop = 109, 30
        steps = ((0, 15), (-1, 14.5), (-1.8, 12.5), (-2.2, 10.5))
        for (x0, z0), (x1, z1), color in zip(steps, steps[1:], (AWNING_LIGHT, AWNING, AWNING_DARK)):
            c.face(color, (*self.on(x0, start), z0), (*self.on(x0, stop), z0),
                   (*self.on(x1, stop), z1), (*self.on(x1, start), z1))
        for d in range(stop, start+1, 8):         # Seams between the hoops.
            for (x0, z0), (x1, z1) in zip(steps[:-1], steps[1:]):
                c.line(tone(AWNING_DARK, .85), (*self.on(x0, d), z0), (*self.on(x1, d), z1))
        self.emit(c.flush_wall, self.ring[1], self.ring[2])

    # -- The white block

    def porch(self):
        ring, rng, z = self.ring, self.rng, PORCH
        self.deck(self.front, z)
        self.roofline(self.front, z, COPING, COPING_SHADE)
        self.emit(self.canvas.flush_roof, z)
        self.stand(ring[5], ring[6], lambda w: _porch(w, rng), z)
        self.stand(ring[6], ring[7], lambda w: _coped(_tile(w, z, rng)), z, .9)

    def annex(self):
        """The lower end: a slate-grey deck behind a blank tiled wall."""
        ring, rng, z = self.ring, self.rng, ANNEX
        self.deck(self.blank, z, SLATE, SLATE_FLECKS)
        self.box(108, 117, -112, -104, z, 3, RED, tone(RED, .8), shadow=METAL_DARK)
        self.slab(AC, 108, 117, -104, -101, z+1)
        self.vent(135, -82, z)
        self.line(METAL_DARK, (100, -95), (150, -95), z)
        self.roofline(self.blank, z, COPING, COPING_SHADE)
        self.emit(self.canvas.flush_roof, z)
        bend = self.along_edge(ring[7], ring[8], STEP)
        self.stand(bend, ring[8], lambda w: _blank(w, z, rng), z)
        corner = self.across_edge(ring[8], ring[9], SHEDS)
        self.stand(ring[8], corner, lambda w: _annex_side(w, rng), z, .9)

    def along_edge(self, a, b, d):
        """Where the wall from ``a`` to ``b`` reaches plan depth ``d``."""
        da, db = ((p-self.corner).dot(self.inward) for p in (a, b))
        return a.lerp(b, (d-da)/(db-da))

    def across_edge(self, a, b, x):
        xa, xb = ((p-self.corner).dot(self.along) for p in (a, b))
        return a.lerp(b, (x-xa)/(xb-xa))

    def sheds(self):
        """Two ribbed roofs and a tiled terrace between block and reactor."""
        ring, rng, c = self.ring, self.rng, self.canvas
        self.deck(self.shed, SHED, METAL, (METAL_RIB, "#c6cecf"))
        for x in range(178, 236, 4):
            self.line(METAL_RIB, (x, SPLIT-1), (x, -125), SHED)
        self.slab(PATIO, SHEDS, 177, -113, SPLIT, SHED)
        for x in range(SHEDS+4, 177, 4):
            self.line(PATIO_JOINT, (x, -113), (x, SPLIT), SHED)
        for d in range(-110, round(SPLIT), 4):
            self.line(PATIO_JOINT, (SHEDS, d), (177, d), SHED)
        self.line(COPING, (177, -118), (177, SPLIT), SHED)
        self.roofline(self.shed, SHED, IVORY, METAL_DARK, 1)
        self.emit(c.flush_roof, SHED)
        corner = self.across_edge(ring[8], ring[9], SHEDS)
        self.stand(corner, ring[9], lambda w: _siding(w, SHED, rng), SHED, .92, METAL)
        self.deck(self.loft, LOFT, METAL, (METAL_RIB, "#c6cecf"))
        for x in range(SHEDS+3, 236, 4):
            self.line(METAL_RIB, (x, BACK), (x, SPLIT), LOFT)
        self.roofline(self.loft, LOFT, IVORY, METAL_DARK, 1)
        self.emit(c.flush_roof, LOFT)
        self.stand(self.on(SHEDS, SPLIT), self.on(230, SPLIT), lambda w: _siding(w, LOFT, rng), LOFT, .92, METAL)

    def tower(self):
        """The stair tower: blank tiles above the main roof."""
        c, rng, z = self.canvas, self.rng, TOWER
        x0, x1, d0, d1 = STAIR
        near_left, near_right, far_right, far_left = corners = self.quad(x0, x1, d0, d1)
        c.face(COPING, *[(*p, z) for p in corners])
        self.slab(TOWER_DECK, x0+2, x1-2, d0+2, d1-2, z)
        self.slab(tone(TOWER_DECK, .8), x0+2, x1-2, d1-5, d1-2, z)
        self.vent((x0+x1)/2, -14, z)
        self.vent((x0+x1)/2+1, -5, z)
        self.emit(c.flush_roof, z)
        for a, b, light in ((far_left, near_left, 1), (near_left, near_right, .9)):
            wall = _coped(_tile(c.span(a, b), z-MAIN+1, rng))
            c.sheet(shade(wall, light) if light != 1 else wall, a, b, z)
            self.emit(c.flush_wall, a, b)

    def block(self):
        """The main roof, then whatever of its walls the lower parts leave."""
        ring, rng, c, z = self.ring, self.rng, self.canvas, MAIN
        self.deck(self.top, z)
        x0, x1, d0, d1 = STAIR
        for line in (((96, -36), (x0, -36)), ((x1, -30), (228, -30)), ((x0, STEP), (x0, d0)), ((200, BACK), (200, 0))):
            self.line(DECK_SEAM, *line, z)
        self.slab(DECK_SEAM, x1, x1+6, d0+2, d1, z)  # The tower's shadow.
        for k in range(4):                        # Pipes that dive below the metal roof.
            x = 161+k*8
            self.line(DECK_SEAM, (x+1, BACK+1), (x+1, BACK+13), z)
            self.line(AC, (x, BACK), (x, BACK+12), z+1)
        for x, d in ((105, -66), (212, -44)):
            self.vent(x, d, z)
        self.roofline(self.top, z, COPING, COPING_SHADE)
        self.emit(c.flush_roof, z)
        bend = self.along_edge(ring[7], ring[8], STEP)
        self.stand(ring[3], ring[7], lambda w: _above_porch(w, rng), z)
        self.stand(ring[7], bend, lambda w: _entrance_side(w, rng), z)
        self.stand(bend, self.on(SHEDS, STEP), lambda w: _coped(_tile(w, z, rng)), z, .9)
        self.stand(self.on(SHEDS-2, BACK), self.on(230, BACK), lambda w: _coped(_tile(w, z, rng)), z, .9)

    # -- The bungalow

    def bungalow(self):
        ring, rng, c, z = self.ring, self.rng, self.canvas, LOW
        x0, x1, d = GAP
        self.shelter()
        self.deck(self.low, z)
        self.raised()
        for a, b in (((36, 4), (36, 108)), ((2, 62), (46, 62)), ((222, 28), (222, 108)), ((100, 66), (100, 108)),
                     ((46, 14), (100, 14))):
            self.line(DECK_SEAM, a, b, z)
        for a, b in (((37, 4), (37, 108)), ((2, 63), (46, 63))):
            self.line(DECK_LIGHT, a, b, z)
        self.link()
        self.box(226, 238, 80, 94, z, 5, IVORY, IVORY_DARK)
        for u, v in ((58, 92), (22, 102), (212, 40)):
            self.vent(u, v, z, COPING)
        c.clip(self.low, z)
        edge = self.low.copy()
        edge.erase(self.polygon(*ring), (0, 0))
        edge.erase(self.region(self.on(x0, 0), self.on(x1, 0), self.on(x1, d), self.on(x0, d)), (0, 0))
        c.stamp(edge, z, EAVE_LIGHT)
        for a, b in ((ring[1], ring[0]), (ring[0], ring[11])):
            c.line(EAVE_DARK, (a.x, a.y+1, z), (b.x, b.y+1, z))
        for a, b in ((ring[1], ring[0]), (ring[0], ring[11]), (ring[1], ring[2]), (ring[2], ring[3]),
                     (ring[10], ring[11]), (self.on(x0, d+1), self.on(x1, d+1)),
                     (self.on(x1+1, d), self.on(x1+1, 0))):
            c.line(EAVE_LIGHT, (*a, z), (*b, z), 2 if a == ring[1] else 1)
        c.clip(self.low, z)
        self.emit(c.flush_roof, z)
        self.stand(ring[1], ring[2], lambda w: _road_end(w, rng), z, coping=EAVE_LIGHT)
        self.stand(ring[2], ring[3], lambda w: _piers(w, rng), z, .94, EAVE_LIGHT)
        self.stand(ring[10], ring[11], lambda w: _piers(w, rng), z, .94, EAVE_LIGHT)
        self.stand(self.on(x0-1, d), self.on(x1, d), lambda w: _gap_side(w, rng), z, .7, EAVE_LIGHT)
        self.stand(self.on(x1, d), self.on(x1, -2), lambda w: _gap_side(w, rng), z, .6, EAVE_LIGHT)
        c.stamp(self.gap, 0, SOFFIT)
        self.emit(c.flush_roof, 0)

    def shelter(self):
        """The arched green sheet over the side door, beside the block."""
        c = self.canvas
        arch = ((81, 2), (83, 6), (87, 9), (92, 10), (97, 9))
        near, far = 2, 15
        for (x0, z0), (x1, z1), color in zip(arch, arch[1:], (AWNING, SHEET_DARK, SHEET, SHEET_LIGHT)):
            c.face(color, (*self.on(x0, near), LOW+z0), (*self.on(x1, near), LOW+z1),
                   (*self.on(x1, far), LOW+z1), (*self.on(x0, far), LOW+z0))
        for d in (near, (near+far)/2, far):
            for (x0, z0), (x1, z1) in zip(arch, arch[1:]):
                c.line(METAL, (*self.on(x0, d), LOW+z0), (*self.on(x1, d), LOW+z1))
        self.emit(c.flush_roof, LOW)

    def raised(self):
        """The upper slab, set back behind the eave on the road side."""
        z = LOW
        self.box(48, 128, 30, 100, z, 3, DECK, EAVE)
        c, rng = self.canvas, self.rng
        for _ in range(170):
            spot = self.on(rng.uniform(51, 124), rng.uniform(33, 97))
            c.ink.fill(rng.choice(DECK_FLECKS), (*c.point(*spot, z+3), rng.randint(1, 4), 1))
        for a, b in (((48, 30), (128, 30)), ((48, 30), (48, 100))):
            self.line(EAVE_LIGHT, a, b, z+3)
        self.line(DECK_SEAM, (50, 64), (126, 64), z+3)
        self.line(DECK_LIGHT, (50, 65), (126, 65), z+3)

    def link(self):
        """Ivory sheets over the middle, and the plant casing that joins them."""
        z = LOW
        self.box(133, 203, 60, 107, z, 5, IVORY, IVORY_DARK, IVORY_RIB)
        for k in range(3):
            x = 150+k*9
            self.slab(GLASS, x, x+5, 64, 71, z+5)
            self.slab(SKY, x, x+5, 70, 71, z+5)
        self.box(142, 177, 29, 59, z, 4, "#d9cdb4", "#a99c82")
        for d in (32, 49):
            for k in range(3):
                x = 147+k*10
                self.slab("#f0e8d4", x-1, x+5, d-1, d+9, z+4)
                self.slab(REVEAL, x, x+3, d, d+8, z+4)
        self.line("#8f8a6c", (143, 45), (176, 45), z+4, 3)
