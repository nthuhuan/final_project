"""原子爐: the Tsing Hua Open-pool Reactor's hall and office tower (1961).

References:
- Wikimedia Commons: HD.15.060, a 1960s colour photograph of the whole east
  side, and NTHU_Nuclear_Reactor_Building_2017-12-28.jpg of the entrance.
- The university's campus map photograph, from the north-west.
- The NLSC orthophoto of 2024 (wmts.nlsc.gov.tw, PHOTO2) for every roof, and a
  visitor's photograph from the road for today's blue and white paint.

map.svg turns the campus so that real north faces the lower right and real
east the lower left: the two sides that matter here.

A windowless hall stands at the back. Eight white fins divide its long side
into seven sky blue bays, and its roof has seven pits along either side and
rows of round vents down the middle. The stack rises behind its far corner;
in reality it stands a few steps outside the traced outline.

A three-storey office tower floats on a dark recess above a two-storey base.
Its narrow front is all glass, its long side a blank wall with one column of
windows, and a blue bridge links it to the hall. The base is a glass curtain
below a white cornice, entered through a wine-red granite portal with gilt
letters. A low plant shed with a pale metal roof fills the corner by the hall.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


HALL = 76
BASE = 24             # Two storeys of curtain wall.
GAP = 4               # The dark recess below the tower.
TOWER = BASE+GAP+36   # Three storeys above it.
STACK = 110
SHED = 14
LEAN = 14
WING = 13
ANNEX = 18
DECK = 10
BRIDGE = (45, 59)
PORTAL = 21
LAP = 2               # Spare rows of wall that tuck under a roof's edge.
BAYS = 7

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (95.7, 1.3), (0.6, 75.4), (37.7, 119.7), (43.4, 115.1), (66.5, 143.7),
    (43.4, 161.2), (120.5, 252.4), (116.4, 255.8), (137.6, 281.0), (148.9, 271.1),
    (163.6, 288.5), (325.0, 151.5), (319.2, 144.6), (348.5, 119.1), (285.7, 50.4),
    (258.9, 72.1), (299.4, 121.4), (269.3, 144.8), (259.2, 132.6), (183.4, 195.3),
    (172.3, 181.9), (216.1, 147.1), (194.4, 118.1), (221.0, 96.1), (231.3, 107.6),
    (259.1, 83.4), (249.7, 72.3), (262.9, 61.5), (254.6, 51.1), (235.5, 66.3),
    (200.9, 26.7), (149.3, 71.2),
)
TOWER_FRONT = .258, .464    # Along the base's front, measured from its east end.
PORTAL_FRONT = .49, .70

BLUE = "#9ccbe3"
BLUE_LIGHT = "#b2d9ec"
BLUE_JOINT = "#8dbdd7"
BLUE_SHADE = "#6f9fbd"
BLUE_STAIN = "#86b1c9"
WHITE = "#f1f3f0"
WHITE_SHADE = "#c3ced3"
WHITE_DARK = "#93a2aa"
PALE = "#cfe3ec"            # The tower's long side and the low walls.
PALE_LIGHT = "#dcecf2"
PALE_STAIN = "#bcd3de"
NAVY = "#24364a"
BRIDGE_BLUE = "#3d74b4"
BRIDGE_DARK = "#2d588c"

GLASS = ("#9fd0cf", "#8ac2c6", "#b4ddd8", "#7ab4bb")
GLASS_LOW = ("#58828a", "#486d76", "#6b969a", "#3b5a63")
GLINT = "#e2f3ee"
MULLION = "#80786f"
FRAME = "#66868a"           # Glazing bars within the glass.
MULLION_LIGHT = "#b9b3a9"
CORNICE = "#eeebe2"
CORNICE_SHADE = "#b7b4ab"
LOUVRE = "#8d938f"
PLINTH = "#777b79"
DARK = "#22292f"
ORANGE = "#b8713f"          # The newer window frames.

GRANITE = "#7b2c33"
GRANITE_LIGHT = "#98434a"
GRANITE_DARK = "#531c23"
GILT = "#e6bd5a"
LOBBY = "#e8c987"
PAVING = "#c3b8ad"

SLATE = "#8593a2"           # The hall's waterproofed roof.
SLATE_FLECKS = ("#8f9cab", "#7b8998", "#828f9b", "#93a0ac")
BEAM = "#bcc7cf"
PIT = "#6c7079"
PIT_FLECKS = ("#78777c", "#62666f", "#746d70")
PIT_WALL = "#4f5660"
VENT = "#3c4650"
VENT_RIM = "#a9b5bf"
PIPE = "#b28f78"
CONCRETE = "#d8d4cb"        # The office roofs.
CONCRETE_FLECKS = ("#e4e0d7", "#c9c4ba", "#cfc7bb", "#dedad1")
SHADOW = "#9a9890"
SEAM = "#bab5ab"
HATCH = "#5c5654"
METAL = "#dde0c4"           # The shed's roof.
METAL_RIB = "#c6cbaf"
RUST = "#c29a6c"
GREENISH = "#a9c0b1"
GREENISH_RIB = "#8fa99a"
SLATS = "#8f6552"
SLATS_DARK = "#6e4a3c"
TIN = "#b9c4ca"
TIN_RIB = "#a1adb4"
MOSS = "#8f9680"
MOSS_FLECKS = ("#9ca287", "#828a76", "#a0a67f", "#878d7f")

# The stack's columns, lit from the left.
FLUE = ("#a9b4b8", "#c6cfd1", "#dde3e2", "#e8ebe8", "#e0e5e3", "#cdd5d6", "#b5bfc3", "#9aa7ad",
        "#84929a", "#74838c")
YELLOW = "#f0c62d"
RED = "#c5322d"
BOARD = "#26292b"
LETTER = "#e8e8e0"
LEAVES = ("#4c6b40", "#6b854c", "#344b31", "#8ea25c")
PALM_BARK = "#93826c"
PALM = ("#4d8146", "#2f5a37", "#7cab57")


def reactor_props(shape, rings, mask):
    """Build the reactor on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = [min(rings[0], key=lambda p: p.distance_to(corner)) for corner in OUTLINE]
    if any(p.distance_to(corner) > 1.5 for p, corner in zip(corners, OUTLINE)):
        return []
    return _Reactor(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _hall(width, rng, *, bays=BAYS, ladder=False):
    """Sky blue concrete, cast in lifts, between white fins."""
    wall = pygame.Surface((width, HALL), pygame.SRCALPHA)
    wall.fill(BLUE)
    for y in range(9, HALL, 8):
        wall.fill(BLUE_JOINT, (0, y, width, 1))
        for _ in range(width//14):
            wall.fill(BLUE_JOINT, (rng.randrange(width), y, 1, 8))
    for _ in range(width*HALL//150):
        wall.fill(rng.choice((BLUE_LIGHT, BLUE_JOINT)), (rng.randrange(width), rng.randrange(6, HALL), 3, 1))
    for _ in range(width//7):                      # Rain runs down from the parapet.
        wall.fill(BLUE_STAIN, (rng.randrange(width), 5, 1, rng.randrange(4, 22)))
    wall.fill(BLUE_SHADE, (0, 3, width, 3))        # The edge beam's shadow.
    wall.fill(BLUE_JOINT, (0, HALL-3, width, 3))
    for k in range(bays):                          # Small windows at the foot.
        left = round((k+.5)*width/bays)
        wall.fill(DARK, (left, HALL-8, 4, 3))
        wall.fill(GLASS[1], (left+1, HALL-8, 2, 1))
    for k in range(bays+1):
        left = min(width-3, round(k*(width-3)/bays))
        wall.fill(BLUE_SHADE, (left+3, 3, 3, HALL-3))
        wall.fill(WHITE_DARK, (left+3, 2, 1, HALL-2))
        wall.fill(WHITE, (left, 0, 3, HALL))
        wall.fill(WHITE_SHADE, (left+2, 3, 1, HALL-3))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill(WHITE_SHADE, (0, 2, width, 1))
    if ladder:                                     # The caged ladder to the roof.
        wall.fill(WHITE_DARK, (7, 2, 1, HALL-2))
        wall.fill(WHITE_DARK, (10, 2, 1, HALL-2))
        for y in range(4, HALL, 3):
            wall.fill(WHITE_SHADE, (8, y, 2, 1))
        wall.fill(WHITE, (5, 8, 8, 1))
        wall.fill(WHITE_DARK, (5, 9, 8, 1))
    return wall


def _glass(wall, x, y, w, h, rng, panes):
    wall.fill(rng.choice(panes), (x, y, w, h))
    if h > 3 and rng.random() < .4:
        wall.fill(GLINT, (x, y+rng.randrange(h-1), min(w, 2), 1))


def _tower_front(width, rng):
    """Three storeys of glass in a slim white frame, over the recess."""
    wall = pygame.Surface((width, TOWER-BASE), pygame.SRCALPHA)
    wall.fill(WHITE)
    bays = max(3, round((width-2)/4))
    edges = [1+round(k*(width-2)/bays) for k in range(bays+1)]
    for floor in range(3):
        top = 2+floor*11
        for a, b in zip(edges, edges[1:]):
            _glass(wall, a, top, b-a, 3, rng, GLASS)
            _glass(wall, a, top+4, b-a, 6, rng, GLASS)
            wall.fill(FRAME, (a, top, 1, 10))
        wall.fill(FRAME, (1, top+3, width-2, 1))
        wall.fill(WHITE_SHADE, (1, top+10, width-2, 1))
    wall.fill(WHITE, (width-1, 0, 1, 36))
    wall.fill(WHITE_SHADE, (0, 35, width, 1))
    _recess(wall)
    return wall


def _recess(wall):
    wall.fill(NAVY, (0, TOWER-BASE-GAP, wall.get_width(), GAP))
    wall.fill(tone(NAVY, .65), (0, TOWER-BASE-GAP, wall.get_width(), 2))


def _tower_side(width, rng):
    """The long blank wall, where windows replaced a screen of hollow blocks."""
    wall = pygame.Surface((width, TOWER-BASE), pygame.SRCALPHA)
    wall.fill(PALE)
    for _ in range(width*36//40):
        wall.fill(rng.choice((PALE_LIGHT, PALE_STAIN)), (rng.randrange(width), rng.randrange(2, 35), 2, 1))
    for _ in range(width//5):
        wall.fill(PALE_STAIN, (rng.randrange(width), 2, 1, rng.randrange(3, 12)))
    left = round(width*.47)
    wall.fill(PALE_STAIN, (left-1, 3, 7, 31))
    for floor in range(3):
        top = 4+floor*11
        wall.fill(ORANGE, (left, top, 5, 7))
        wall.fill(GLASS_LOW[1], (left+1, top+1, 3, 5))
        wall.fill(GLASS[0], (left+1, top+1, 1, 3))
        wall.fill(WHITE, (left-1, top+7, 7, 1))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill(WHITE_SHADE, (0, 35, width, 1))
    _recess(wall)
    return wall


def _base_front(width, rng):
    """A glass curtain for two storeys, darker and louvred below."""
    wall = pygame.Surface((width, BASE), pygame.SRCALPHA)
    wall.fill(MULLION)
    bays = max(3, round(width/5))
    edges = [round(k*width/bays) for k in range(bays+1)]
    for a, b in zip(edges, edges[1:]):
        _glass(wall, a+1, 4, b-a-1, 2, rng, GLASS)
        _glass(wall, a+1, 7, b-a-1, 5, rng, GLASS)
        _glass(wall, a+1, 14, b-a-1, 3, rng, GLASS_LOW)
        wall.fill(LOUVRE, (a+1, 18, b-a-1, 1))
        wall.fill(GLASS_LOW[3], (a+1, 19, b-a-1, 1))
        wall.fill(LOUVRE, (a+1, 20, b-a-1, 1))
    wall.fill(MULLION_LIGHT, (0, 12, width, 1))
    wall.fill(CORNICE, (0, 0, width, 3))
    wall.fill(CORNICE_SHADE, (0, 3, width, 1))
    wall.fill(PLINTH, (0, 22, width, 2))
    return wall


def _lobby(wall, left, width):
    """The glazed doors behind the portal, lit from inside."""
    wall.fill(DARK, (left, BASE-13, width, 13))
    doors = 3
    for k in range(doors):
        x = left+5+round(k*(width-9)/doors)
        wall.fill(LOBBY, (x, BASE-7, 6, 4))
        wall.fill(tone(LOBBY, .8), (x, BASE-4, 6, 3))
        wall.fill(GLASS_LOW[1], (x+2, BASE-7, 1, 6))


def _base_side(width, rng):
    """Plain pale panels in a concrete frame, with a dark slot between them."""
    wall = pygame.Surface((width, BASE), pygame.SRCALPHA)
    wall.fill(PALE)
    for _ in range(width):
        wall.fill(rng.choice((PALE_LIGHT, PALE_STAIN)), (rng.randrange(width), rng.randrange(4, 22), 2, 1))
    middle = width//2-2
    for top in (5, 14):
        wall.fill(DARK, (middle, top, 5, 6))
        wall.fill(GLASS_LOW[0], (middle+1, top+1, 2, 3))
    wall.fill(WHITE_SHADE, (0, 12, width, 1))
    wall.fill(WHITE_SHADE, (0, 3, 1, 19))
    wall.fill(WHITE_SHADE, (width-1, 3, 1, 19))
    wall.fill(CORNICE, (0, 0, width, 3))
    wall.fill(CORNICE_SHADE, (0, 3, width, 1))
    wall.fill(PLINTH, (0, 22, width, 2))
    return wall


def _shed(width, rng):
    """The plant shed, with its pumps behind louvres."""
    wall = pygame.Surface((width, SHED), pygame.SRCALPHA)
    wall.fill(PALE)
    for _ in range(width//2):
        wall.fill(rng.choice((PALE_LIGHT, PALE_STAIN)), (rng.randrange(width), rng.randrange(3, 12), 2, 1))
    for left in range(5, width-8, 13):
        wall.fill(WHITE_DARK, (left, 4, 7, 5))
        for y in (5, 7):
            wall.fill(DARK, (left+1, y, 5, 1))
    door = width//2-8
    wall.fill(PALE, (door-2, 3, 9, 9))             # A steel door.
    wall.fill(WHITE_DARK, (door, 4, 5, 8))
    wall.fill(WHITE_SHADE, (door+1, 5, 3, 7))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill(WHITE_SHADE, (0, 2, width, 1))
    wall.fill(PLINTH, (0, SHED-2, width, 2))
    return wall


def _lean(width, rng):
    """The end of the low laboratory wing, with the hall's loading door."""
    wall = pygame.Surface((width, LEAN), pygame.SRCALPHA)
    wall.fill(PALE)
    for x in range(2, width, 3):
        wall.fill(PALE_STAIN, (x, 2, 1, LEAN-2))
    for left in (3, 9):
        wall.fill(MULLION, (left, 4, 5, 5))
        wall.fill(rng.choice(GLASS_LOW), (left+1, 5, 3, 3))
    door = width-17
    wall.fill(WHITE_DARK, (door-1, 3, 13, LEAN-3))
    wall.fill("#4f7697", (door, 4, 11, LEAN-4))
    for y in range(5, LEAN, 2):
        wall.fill("#416585", (door, y, 11, 1))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill(WHITE_SHADE, (0, 2, width, 1))
    return wall


def _plain(height):
    """A low pale wall with a few windows."""
    def wall(width, rng):
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        image.fill(PALE)
        for _ in range(width//2):
            image.fill(rng.choice((PALE_LIGHT, PALE_STAIN)),
                       (rng.randrange(width), rng.randrange(3, height), 2, 1))
        for left in range(4, width-6, 10):
            image.fill(MULLION, (left, 5, 6, 5))
            image.fill(rng.choice(GLASS_LOW), (left+1, 6, 4, 3))
        image.fill(WHITE, (0, 0, width, 2))
        image.fill(WHITE_SHADE, (0, 2, width, 1))
        image.fill(PLINTH, (0, height-1, width, 1))
        return image
    return wall


def _slatted(width, rng):
    """The brown deck and stair beside the base."""
    wall = pygame.Surface((width, DECK), pygame.SRCALPHA)
    wall.fill(SLATS_DARK)
    for y in range(1, DECK, 2):
        wall.fill(SLATS, (0, y, width, 1))
    wall.fill(tone(SLATS, 1.2), (0, 0, width, 1))
    return wall


# -- The building -----------------------------------------------------------

def _cross(a, b, c, d):
    """Where the lines through ``a``-``b`` and ``c``-``d`` meet."""
    u, v = b-a, d-c
    return a+u*((c-a).cross(v)/u.cross(v))


class _Reactor:
    """Painted from the nearest piece to the farthest, each behind the last."""

    def __init__(self, shape, corners, mask):
        self.ring = r = corners
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "reactor")))
        self.canvas = PlanCanvas(shape, ((0, 0), (100, 0), (100, 100), (0, 100)), headroom=STACK+14)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        self.claimed = pygame.Mask(mask.get_size())
        # South-east, north-east, north-west and south-west, as they stand.
        self.hall = (_cross(r[0], r[1], r[3], r[4]), _cross(r[3], r[4], r[20], r[21]), r[21], r[0])
        self.base = (_cross(r[9], r[10], r[18], r[19]), r[10], r[11], _cross(r[11], r[12], r[18], r[19]))
        near, far = TOWER_FRONT
        south_east, north_east, north_west, south_west = self.base
        self.tower = (south_east.lerp(south_west, near), north_east.lerp(north_west, near),
                      north_east.lerp(north_west, far), south_east.lerp(south_west, far))

    def build(self):
        self.forecourt()
        self.portal()
        self.notice()
        self.office_tower()
        self.office_base()
        self.deck_stair()
        self.shed()
        self.bridge()
        self.reactor_hall()
        self.west_side()
        self.stack()
        return self.canvas.props

    # -- Shared drawing

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def region(self, *points, grow=0):
        """The part of the footprint inside ``points`` that is still free."""
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", points)
        if grow:
            pygame.draw.lines(image, "white", True, points, 2*grow+1)
        region = self.mask.overlap_mask(pygame.mask.from_surface(image), (0, 0))
        region.erase(self.claimed, (0, 0))
        return region

    def claim(self, *points, grow=0):
        """Take that part, so that no other roof covers it as well."""
        region = self.region(*points, grow=grow)
        self.claimed.draw(region, (0, 0))
        return region

    def stand(self, a, b, texture, height, light=1.0, foot=0):
        """``texture`` is called with the wall's width in screen columns."""
        width = self.canvas.span(a, b)
        wall = texture(width, self.rng)
        image = pygame.Surface((width, wall.get_height()+LAP), pygame.SRCALPHA)
        for y in range(LAP):
            image.blit(wall, (0, y), (0, 0, width, 1))
        image.blit(wall, (0, LAP))
        self.canvas.sheet(shade(image, light) if light != 1 else image, a, b, height+foot+LAP)
        self.emit(self.canvas.flush_wall, a, b)

    def deck(self, roof, z, color, flecks, density=22):
        c, rng = self.canvas, self.rng
        c.stamp(roof, z, color)
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//density):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def roofline(self, roof, z, edge=CORNICE, inner=CORNICE_SHADE):
        """A parapet; the far one also shows its shaded inner face."""
        c = self.canvas
        c.clip(roof, z)
        field = inset(roof.copy(), 2)
        face = field.copy()
        face.erase(field, (0, 2))
        c.stamp(face, z, inner)
        rim = roof.copy()
        rim.erase(field, (0, 0))
        c.stamp(rim, z, edge)

    @staticmethod
    def spot(quad, east, north):
        """A point inside a volume: 0..1 from its west side and its south side."""
        south_east, north_east, north_west, south_west = quad
        return south_west.lerp(south_east, east).lerp(north_west.lerp(north_east, east), north)

    def patch(self, color, quad, west, south, east, north, z):
        corners = ((west, south), (east, south), (east, north), (west, north))
        self.canvas.face(color, *[(*self.spot(quad, *corner), z) for corner in corners])

    def line(self, color, a, b, z, width=1):
        self.canvas.line(color, (*a, z), (*b, z), width)

    def ribs(self, color, near, far, z, pitch=4):
        """Seams of a metal roof, between two opposite edges."""
        steps = max(2, round(near[0].distance_to(near[1])/pitch))
        for k in range(1, steps):
            self.line(color, near[0].lerp(near[1], k/steps), far[0].lerp(far[1], k/steps), z)

    # -- The front garden and the entrance

    def ahead(self, t, out):
        """A point ``out`` pixels before the base's front."""
        a, b = self.base[1:3]
        return a.lerp(b, t)+(b-a).normalize().rotate(90)*out

    def forecourt(self):
        c, rng = self.canvas, self.rng
        front = self.base[1], self.base[2]
        self.board(self.ahead(.735, 1))
        self.palm(self.ahead(.37, 2), 34)
        for start, stop in ((.03, .2), (.24, .34), (.4, .47), (.85, .98)):
            count = max(1, round((stop-start)*front[0].distance_to(front[1])/5))
            for k in range(count+1):
                self.shrub(self.ahead(start+(stop-start)*k/count, 1.5+rng.random()), rng.choice((5, 6, 7)))
        self.emit(c.flush_wall, *front)

    def shrub(self, spot, size):
        ink, rng = self.canvas.ink, self.rng
        x, y = self.canvas.point(*spot)
        pygame.draw.ellipse(ink, LEAVES[2], (x-size//2, y-size//2-1, size+1, size//2+2))
        pygame.draw.ellipse(ink, LEAVES[0], (x-size//2, y-size//2-2, size, size//2+1))
        for _ in range(size):
            ink.fill(rng.choice((LEAVES[1], LEAVES[1], LEAVES[3])),
                     (x-size//2+rng.randrange(1, size), y-size//2-1+rng.randrange(max(1, size//2)), 1, 1))

    def palm(self, spot, tall):
        ink = self.canvas.ink
        x, y = self.canvas.point(*spot)
        ink.fill(PALM_BARK, (x, y-tall, 2, tall))
        ink.fill(tone(PALM_BARK, .75), (x+1, y-tall, 1, tall))
        for dx, dy, color in ((-7, 3, 1), (8, 3, 1), (-4, 5, 1), (5, 5, 1), (-8, -1, 0), (9, -1, 0),
                              (-5, -5, 0), (6, -5, 0), (0, -7, 2), (3, -6, 2), (-3, -6, 2)):
            bend = (x+dx*2//3, y-tall+min(dy, 0)-2)
            pygame.draw.lines(ink, PALM[color], False, ((x, y-tall), bend, (x+dx, y-tall+dy)))
        ink.fill(PALM[2], (x, y-tall-2, 2, 2))
        self.emit(self.canvas.flush_object, *spot)

    def board(self, spot):
        """The black name board: 原子爐 in white."""
        x, y = self.canvas.point(*spot)
        ink = self.canvas.ink
        letters = ("1111 1011 1110 1011 1101", "1110 0100 1111 0100 1100", "1011 1110 0111 1011 1111")
        width = len(letters)*5+3
        ink.fill(BOARD, (x, y-14, 1, 15))
        ink.fill(BOARD, (x+width-1, y-14, 1, 10))
        ink.fill(BOARD, (x, y-14, width, 9))
        ink.fill("#4b5053", (x, y-14, width, 1))
        for k, letter in enumerate(letters):
            self.glyph(LETTER, letter, x+2+k*5, y-12)
        self.emit(self.canvas.flush_object, *spot)

    def glyph(self, color, rows, x, y):
        for row, bits in enumerate(rows.split()):
            for column, bit in enumerate(bits):
                if bit == "1":
                    self.canvas.ink.fill(color, (x+column, y+row, 1, 1))

    def notice(self):
        """The yellow radiation notice, by the shed as it faces the road."""
        a, b = self.ring[5:7]
        spot = a.lerp(b, .5)+(b-a).normalize().rotate(90)*3
        x, y = self.canvas.point(*spot)
        ink = self.canvas.ink
        ink.fill(WHITE_DARK, (x+1, y-4, 1, 5))
        ink.fill(WHITE_DARK, (x+7, y-4, 1, 4))
        ink.fill(YELLOW, (x, y-14, 9, 11))
        ink.fill(tone(YELLOW, .8), (x, y-4, 9, 1))
        ink.fill(BOARD, (x+2, y-13, 5, 1))
        self.glyph(RED, "1100011 1100011 0001000 0011100 0011100", x+1, y-11)
        self.emit(self.canvas.flush_object, *spot)

    def portal(self):
        """Wine-red granite posts and a deep beam with gilt letters."""
        c = self.canvas
        a, b = (self.ahead(t, 0) for t in PORTAL_FRONT)
        front = a_out, b_out = [self.ahead(t, 5) for t in PORTAL_FRONT]
        low = PORTAL-8
        c.face(PAVING, (*a, 0), (*b, 0), (*b_out, 0), (*a_out, 0))
        self.line(tone(PAVING, .82), a_out, b_out, 0)
        c.face(GRANITE_LIGHT, (*a, PORTAL), (*b, PORTAL), (*b_out, PORTAL), (*a_out, PORTAL))
        c.face(GRANITE_DARK, (*a, low), (*a_out, low), (*a_out, PORTAL), (*a, PORTAL))
        width = c.span(a_out, b_out)
        beam = pygame.Surface((width, PORTAL), pygame.SRCALPHA)
        beam.fill(GRANITE, (0, 0, width, 8))
        beam.fill(GRANITE_LIGHT, (0, 0, width, 1))
        beam.fill(GRANITE_DARK, (0, 7, width, 1))
        # 原科中心反應器組
        glyphs = ("11 10 11", "10 11 11", "11 11 01", "01 10 11", "11 10 10", "10 11 11", "11 01 11", "10 11 01")
        for k, glyph in enumerate(glyphs):
            left = 3+round(k*(width-5)/len(glyphs))
            for row, bits in enumerate(glyph.split()):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        beam.fill(GILT, (left+column, 2+row, 1, 1))
        for left in (0, width-4):
            beam.fill(GRANITE, (left, 8, 4, PORTAL-8))
            beam.fill(GRANITE_LIGHT, (left, 8, 1, PORTAL-8))
            beam.fill(GRANITE_DARK, (left+3, 8, 1, PORTAL-8))
        c.sheet(beam, *front, PORTAL)
        self.emit(c.flush_wall, *front)

    # -- The offices

    def office_tower(self):
        south_east, north_east, north_west, _ = self.tower
        roof, z = self.region(*self.tower), TOWER
        self.deck(roof, z, CONCRETE, CONCRETE_FLECKS)
        self.patch(SEAM, self.tower, .08, .62, .92, .64, z)
        self.patch(SHADOW, self.tower, .25, .2, .66, .4, z)
        self.patch(CORNICE, self.tower, .25, .23, .62, .43, z+3)
        self.patch(CORNICE_SHADE, self.tower, .25, .43, .62, .44, z+3)
        self.roofline(roof, z, WHITE, WHITE_SHADE)
        self.emit(self.canvas.flush_roof, z)
        self.stand(north_east, north_west, _tower_front, TOWER-BASE, .95, BASE)
        self.stand(south_east, north_east, _tower_side, TOWER-BASE, 1, BASE)

    def office_base(self):
        r, z, c, rng, quad = self.ring, BASE, self.canvas, self.rng, self.base
        roof = self.claim(r[10], r[11], r[12], r[16], r[17], r[18], quad[0])
        self.deck(roof, z, CONCRETE, CONCRETE_FLECKS)
        for _ in range(70):                        # Weathering towards the edges.
            p = self.spot(quad, rng.random(), rng.choice((.08, .12, .88, .93)))
            c.ink.fill(rng.choice(("#bcb6ab", "#c4bdb1")), (*c.point(*p, z), rng.randint(2, 6), 1))
        side = 1-TOWER_FRONT[1]
        self.patch(SHADOW, quad, side-.05, 0, side, 1, z)           # The tower's shade.
        self.patch(SEAM, quad, side-.065, 0, side-.05, 1, z)
        self.patch(SHADOW, quad, .775, .66, .885, .95, z)
        self.patch(HATCH, quad, .77, .68, .875, .95, z)             # The hatch by the front.
        self.patch(tone(HATCH, .78), quad, .785, .72, .86, .91, z)
        for k in (.2, .34):
            self.line(SEAM, self.spot(quad, k, .05), self.spot(quad, k, .95), z)
        self.roofline(roof, z)
        self.emit(c.flush_roof, z)

        def front(width, rng):
            wall = _base_front(width, rng)
            left, right = (round(t*width) for t in PORTAL_FRONT)
            _lobby(wall, left, right-left)
            return wall
        self.stand(quad[1], quad[2], front, z, .95)

    def deck_stair(self):
        """The brown deck by the base's end, then that end behind it."""
        r, z = self.ring, DECK
        roof = self.claim(r[6], r[7], r[8], r[9], self.base[0], grow=1)
        self.canvas.stamp(roof, z, SLATS)
        self.ribs(SLATS_DARK, (r[7], r[8]), (self.base[0], r[9]), z, 3)
        self.roofline(roof, z, tone(SLATS, 1.15), SLATS_DARK)
        self.emit(self.canvas.flush_roof, z)
        self.stand(r[8], r[9], _slatted, z, .8)
        self.stand(r[7], r[8], _slatted, z)
        self.stand(self.base[0], self.base[1], _base_side, BASE)

    # -- Beside the hall

    def shed(self):
        r, z, c, rng = self.ring, SHED, self.canvas, self.rng
        self.hall_roof = self.claim_hall()
        roof = self.claim(r[4], r[5], r[6], self.base[0], r[19], r[20], self.hall[1], grow=2)
        c.stamp(roof, z, METAL)
        across = r[4]-r[5]
        quad = r[5], r[6], r[6]+across, r[4]
        self.ribs(METAL_RIB, (r[5], r[6]), (r[4], r[6]+across), z)
        for _ in range(60):                        # One rusted sheet.
            p = self.spot(quad, rng.random(), rng.gauss(.34, .05))
            c.ink.fill(rng.choice((RUST, tone(RUST, 1.1), "#cdb083")), (*c.point(*p, z), rng.randint(2, 4), 1))
        # Greener sheets between the hall and the offices.
        a, b = r[5].lerp(r[6], .84), self.hall[2]
        along = (r[6]-r[5]).normalize()*40
        c.face(GREENISH, (*a, z), (*(a+along), z), (*(b+along), z), (*b, z))
        self.ribs(GREENISH_RIB, (a, b), (a+along, b+along), z)
        self.roofline(roof, z, WHITE, WHITE_SHADE)
        self.emit(c.flush_roof, z)
        self.stand(r[6], self.base[0], _plain(z), z, .86)
        self.stand(r[5], r[6], _shed, z)

    def bridge(self):
        """The blue link from the tower to the hall's observation deck."""
        low, high = BRIDGE
        c = self.canvas
        a, b = self.spot(self.tower, .8, 0), self.spot(self.tower, .1, 0)
        back = (self.base[0]-self.base[1]).normalize()*24
        c.face(CORNICE, *[(*p, high) for p in (a, b, b+back, a+back)])
        self.line(CORNICE_SHADE, a+back, a, high)
        self.emit(c.flush_roof, high)
        c.face(BRIDGE_BLUE, (*(a+back), low), (*a, low), (*a, high), (*(a+back), high))
        c.face(BRIDGE_DARK, (*(a+back), low), (*a, low), (*a, low+2), (*(a+back), low+2))
        self.emit(c.flush_wall, a+back, a)

    def claim_hall(self):
        """The hall, stretched over the hidden back edge of the outline."""
        south_east, north_east, north_west, south_west = self.hall
        back = (south_east-north_east).normalize()*4
        return self.claim(south_east+back, north_east, north_west, south_west+back)

    def reactor_hall(self):
        r, c = self.ring, self.canvas
        south_east, north_east, north_west, _ = self.hall
        self.hall_deck(self.hall_roof)
        # The low wing's end stands before the two southern bays.
        lean = self.claim(r[1], r[2], r[3], south_east, grow=2)
        c.stamp(lean, LEAN, TIN)
        self.ribs(TIN_RIB, (r[1], r[2]), (south_east, r[3]), LEAN)
        self.roofline(lean, LEAN, WHITE, WHITE_SHADE)
        self.emit(c.flush_roof, LEAN)
        self.stand(r[2], r[3], _plain(LEAN), LEAN, .84)
        self.stand(r[1], r[2], _lean, LEAN)
        self.stand(south_east, north_east, _hall, HALL)
        self.stand(north_east, north_west, lambda w, rng: _hall(w, rng, bays=5, ladder=True), HALL, .88)

    def hall_deck(self, roof):
        z, c, rng, quad = HALL, self.canvas, self.rng, self.hall
        self.deck(roof, z, SLATE, SLATE_FLECKS, 14)
        for k in range(BAYS):                      # Sunken pits between the beams.
            south, north = k/BAYS+.022, (k+1)/BAYS-.014
            for west, east in ((.04, .23), (.75, .96)):
                self.patch(PIT, quad, west, south, east, north, z)
                for _ in range(16):
                    p = self.spot(quad, rng.uniform(west+.02, east-.05), rng.uniform(south+.02, north-.02))
                    c.ink.fill(rng.choice(PIT_FLECKS), (*c.point(*p, z), rng.randint(1, 4), 1))
                self.patch(PIT_WALL, quad, west, south, east, south+.03, z)
                self.patch(PIT_WALL, quad, west, south, west+.025, north, z)
        for k in range(1, BAYS):
            for west, east in ((.02, .25), (.73, .98)):
                self.line(BEAM, self.spot(quad, west, k/BAYS), self.spot(quad, east, k/BAYS), z, 2)
        for across in (.24, .74):
            self.line(BEAM, self.spot(quad, across, 0), self.spot(quad, across, 1), z, 2)
        for north in (2/7, 5/7):
            self.line(BEAM, self.spot(quad, .25, north), self.spot(quad, .73, north), z)
        for k in range(BAYS):                      # Three round vents in every bay.
            for across in (.36, .5, .64):
                x, y = c.point(*self.spot(quad, across, (k+.5)/BAYS), z)
                for grow, color in ((1, VENT_RIM), (0, VENT)):
                    c.ink.fill(color, (x-2-grow, y-1-grow, 4+2*grow, 3+2*grow))
                    c.ink.fill(color, (x-3-grow, y-grow, 6+2*grow, 1+2*grow))
        path = [self.spot(quad, *p) for p in ((.29, .02), (.29, .72), (.7, .72))]
        for a, b in zip(path, path[1:]):
            self.line(PIT_WALL, a, b, z)
            self.line(PIPE, a, b, z+1, 2)
        x, y = c.point(*self.spot(quad, .57, .5), z)                # One white cowl.
        pygame.draw.ellipse(c.ink, WHITE_SHADE, (x-3, y-3, 6, 5))
        pygame.draw.ellipse(c.ink, WHITE, (x-3, y-4, 5, 4))
        self.roofline(roof, z, WHITE, WHITE_SHADE)
        self.emit(c.flush_roof, z)

    def west_side(self):
        """Two low buildings behind, seen over the offices."""
        r, c = self.ring, self.canvas
        wing = self.claim(r[12], r[13], r[14], r[15], r[16], grow=2)
        c.stamp(wing, WING, TIN)
        self.ribs(TIN_RIB, (r[15], r[12]), (r[14], r[13]), WING)
        self.roofline(wing, WING, WHITE, WHITE_SHADE)
        self.emit(c.flush_roof, WING)
        self.stand(r[12], r[13], _plain(WING), WING, .88)
        self.stand(r[15], r[16], _plain(WING), WING)
        box = self.claim(*r[22:32], grow=2)
        self.deck(box, ANNEX, MOSS, MOSS_FLECKS, 10)
        self.roofline(box, ANNEX, "#c9cbc0", "#8d9183")
        self.emit(c.flush_roof, ANNEX)
        self.stand(r[24], r[25], _plain(ANNEX), ANNEX, .86)
        self.stand(r[22], r[23], _plain(ANNEX), ANNEX, .86)
        self.stand(r[23], r[24], _plain(ANNEX), ANNEX)

    def stack(self):
        """The round concrete stack, rising behind the hall's far corner."""
        c = self.canvas
        foot = self.ring[0]+(1, 4)
        x, y = c.point(*foot)
        width, left, top = len(FLUE), x-len(FLUE)//2, y-STACK
        for k, color in enumerate(FLUE):
            bow = round(1.6*math.sqrt(max(0, 1-((k+.5)/width*2-1)**2)))
            c.ink.fill(color, (left+k, top+2+bow, 1, STACK-2-bow))
            for z in range(9, STACK-8, 9):         # Joints between the cast rings.
                c.ink.fill(tone(color, .88), (left+k, top+2+bow+z, 1, 1))
            c.ink.fill(WHITE if k < 7 else WHITE_SHADE, (left+k, top+2+bow, 1, 2))
        pygame.draw.ellipse(c.ink, WHITE, (left, top, width, 5))
        pygame.draw.ellipse(c.ink, VENT, (left+1, top+1, width-2, 3))
        c.ink.fill(WHITE_DARK, (left+width-1, top-6, 1, 10))        # The lightning rod.
        self.emit(c.flush_object, *foot)
