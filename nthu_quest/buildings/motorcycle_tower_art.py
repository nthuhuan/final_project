"""立體機車停車場 (機車塔): the four-storey motorcycle park by the north gate.

References:
- The university's campus map photograph of the opposite, campus-side corner:
  https://campusmap.cc.nthu.edu.tw/tour/park/spring66.jpg (March 2009).
- Visitors' photographs on Google Maps (國立清華大學 機車塔, 2020) of both the
  campus-side corner and the north corner with its green ramp.
- Google Street View from 光復路 (July 2025 and April 2026), around 24.7975 N,
  120.9958 E, for the whole north-east front and the two small annexes.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roofs.
  The main block has the size of the traced outline to within a metre.

map.svg turns the campus so that the front towards 光復路 faces the viewer:
- Two blocks of pink brick, each with two upright strips of windows, stand on a
  grey granite base. Between them two wide bays stay open: cream steel beams
  and wire railings with rows of parked scooters behind. The way out is a ramp
  with steel handrails, below a no-entry sign.
- A broad pale fascia crowns everything. It reaches past the brick at either
  end, where the ramps swing round the corner on curved cream slabs.
- The roof carries a low double-pitched canopy of solar panels in a cream
  frame, newer than the 2009 and 2020 photographs.
- Of the two small shapes on the outline, the one in front is a plant shed
  clad in louvres and the one beside it a flat-roofed concrete hut.

The brick's return behind each corner is drawn shorter than it is. At its true
five metres the roof would hide the curved slabs. The blue parking sign appears
in the photographs of 2020 but no longer in the latest Street View.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, tone


FASCIA = 10
STOREY = 13
BASE = 16                        # The granite ground floor.
HEIGHT = BASE+3*STOREY-1+FASCIA  # The roof's edge.
CANOPY = HEIGHT+7                # The eaves of the solar panels, then their ridge.
RIDGE = 3
SHED = 17
SHED_RIDGE = 4
HUT = 17
LAP = 2                          # Spare rows of wall that tuck under a roof's edge.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (30.4, 137.3), (.7, 138.0), (2.2, 201.6), (35.0, 197.0), (35.0, 219.7),
    (95.8, 216.1), (93.0, 184.0), (177.9, 183.6), (176.1, 1.5), (30.8, 5.1),
)
# Stations along the front, measured from the block's left end.
END = 147
BRICK = (10, 45), (102, 137)
PIER = 74
WINDOWS = 7, 23                  # Within a block, from its outer edge.
RETURN = 6                       # From the front back to the curved slabs.
APRON = 8                        # Nothing before the front reaches a walker's feet.
SWING = 12                       # How far a slab turns back as it reaches the corner.
# The solar canopy on the orthophoto, in footprint pixels.
PANELS = pygame.Rect(41, 20, 126, 147)
COLUMNS = (48, 72), (75, 99), (107, 131), (133, 157)
ROWS = (25, 57), (59, 90), (93, 123), (126, 156)
PANEL_RIDGE = 103

PINK = "#b98a85"
PINK_LIGHT = "#c99d96"
PINK_DARK = "#a5756f"
PINK_JOINT = "#b07f7a"
GRANITE = "#8c918f"
GRANITE_LIGHT = "#9ea3a0"
GRANITE_DARK = "#747a79"
GRANITE_BAND = "#666d6b"
FASCIA_GREY = "#bcc0bf"
FASCIA_LIGHT = "#cbcfcc"
FASCIA_DARK = "#a7acab"
COPING = "#7d827c"
COPING_LIGHT = "#969b93"
CREAM = "#ddd8c8"                # Steel beams and slab edges.
CREAM_LIGHT = "#ece8da"
CREAM_SHADE = "#b5b0a1"
CREAM_DARK = "#8f8b7f"
VOID = "#23272b"
VOID_LIGHT = "#34393b"
CEILING = "#44463f"
RAIL = "#d5d9d6"
RAIL_SHADE = "#8f9695"
FRAME = "#e9ebe6"
GLASS = ("#8ba3ab", "#7c949e", "#9db2b6")
GLASS_LOW = ("#45535a", "#3b4850")
GLINT = "#d3e2e2"

DECK = "#77787a"
DECK_FLECKS = ("#818283", "#6c6d70", "#7d7b78", "#727577")
DECK_STAIN = "#666769"
DECK_SHADE = "#54565b"
RIM = "#a9aca6"
RIM_SHADE = "#5d605f"
SUN_FRAME = "#e0dab9"
SUN_FRAME_LIGHT = "#eee9cc"
SUN_FRAME_SHADE = "#b9b391"
SOLAR = "#46526d"
SOLAR_CELL = "#3c4760"
SOLAR_LIGHT = "#5a6884"
SOLAR_JOINT = "#7c8799"
SOLAR_GLINT = "#b9c3cc"          # The left slope catches the sky.
VENT = "#eceee9"

LOUVRE = "#857e70"
LOUVRE_DARK = "#6b6558"
POST = "#bcc0bd"
POST_SHADE = "#8f9492"
TIN = "#cfcba9"
TIN_SEAM = "#b7b38f"
TIN_LIGHT = "#dedbbf"
CONCRETE = "#a09e95"
CONCRETE_LIGHT = "#b5b3a9"
CONCRETE_DARK = "#7d7c75"
PLASTER = "#b7ac9b"
PLASTER_DARK = "#9a907f"
LEAF_LITTER = ("#8b7a56", "#75805a", "#9b8a62")

RAMP = "#b9b6ad"
RAMP_SHADE = "#9b988f"
GREEN_RAMP = "#5f9a78"
GREEN_DARK = "#4a7f62"
GREEN_LIGHT = "#76ad8a"
CABINET = "#d6d1c0"
CABINET_LIGHT = "#e8e4d6"
CABINET_SHADE = "#a8a394"
SWITCHGEAR = "#2f6a52"
SWITCHGEAR_LIGHT = "#43836a"
RED = "#c8372f"
WHITE = "#f2f3ee"
YELLOW = "#e9c931"
BLUE = "#2b4fa3"
LED = "#ff5a3c"
INK = "#26292b"
SCOOTERS = ("#c94540", "#4878bd", "#e6e8e4", "#e6e8e4", "#9aa2a6", "#6a7076", "#dc9440", "#b9c0c3")


def motorcycle_tower_props(shape, rings, mask):
    """Build the motorcycle park on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = [min(rings[0], key=lambda p: p.distance_to(corner)) for corner in OUTLINE]
    if any(p.distance_to(corner) > 1.5 for p, corner in zip(corners, OUTLINE)):
        return []
    return _MotorcycleTower(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _fascia(wall, rng):
    """The pale terrazzo band around the whole roof, below a dark coping."""
    width = wall.get_width()
    wall.fill(FASCIA_GREY, (0, 0, width, FASCIA))
    for _ in range(width*FASCIA//24):
        wall.fill(rng.choice((FASCIA_LIGHT, FASCIA_DARK)), (rng.randrange(width), rng.randrange(2, FASCIA-1), 2, 1))
    for _ in range(width//9):                      # Rain marks below the coping.
        wall.fill(FASCIA_DARK, (rng.randrange(width), 2, 1, rng.randrange(2, 6)))
    for x in range(21, width-8, 21):
        wall.fill(FASCIA_DARK, (x, 2, 1, FASCIA-3))
    wall.fill(COPING_LIGHT, (0, 0, width, 1))
    wall.fill(COPING, (0, 1, width, 1))
    wall.fill(CREAM, (0, FASCIA-1, width, 1))


def _window(wall, x, y, rng):
    """A tall pane above a short one in a white frame, on a granite sill."""
    wall.fill(FRAME, (x, y, 5, 9))
    wall.fill(rng.choice(GLASS), (x+1, y+1, 3, 4))
    wall.fill(GLINT, (x+1, y+1+rng.randrange(2), 2, 1))
    wall.fill(rng.choice(GLASS_LOW), (x+1, y+6, 3, 2))
    wall.fill(GRANITE_DARK, (x, y+9, 5, 2))


def _brick(width, rng, *, mirrored=False):
    """Pink brick with two strips of windows over the granite ground floor."""
    wall = pygame.Surface((width, HEIGHT-FASCIA), pygame.SRCALPHA)
    foot = HEIGHT-FASCIA-BASE
    wall.fill(PINK)
    for y in range(foot):
        if y % 2:
            wall.fill(PINK_JOINT, (0, y, width, 1))
        for x in range(y//2 % 2*2, width, 4):
            if rng.random() < .34:
                wall.fill(rng.choice((PINK_LIGHT, PINK_LIGHT, PINK_DARK)), (x, y, 3, 1))
    wall.fill(PINK_DARK, (0, 0, width, 1))         # Shade below the fascia.
    strips = [width-5-x for x in WINDOWS] if mirrored else WINDOWS
    for floor in range(3):
        for x in strips:
            _window(wall, x, 2+floor*STOREY, rng)
    lamp = 2 if mirrored else width-4
    wall.fill(INK, (lamp, foot-11, 2, 2))
    wall.fill(GRANITE, (0, foot, width, BASE))
    for _ in range(width*BASE//9):
        wall.fill(rng.choice((GRANITE_LIGHT, GRANITE_DARK)), (rng.randrange(width), rng.randrange(foot, foot+BASE), 1, 1))
    for row, y in enumerate(range(foot+4, foot+BASE, 4)):
        wall.fill(GRANITE_DARK, (0, y, width, 1))
        for x in range(4+row % 2*5, width, 10):
            wall.fill(GRANITE_DARK, (x, y-3, 1, 3))
    wall.fill(GRANITE_BAND, (0, foot, width, 1))
    wall.fill(GRANITE_LIGHT, (0, foot+1, width, 1))
    for x in strips:
        wall.fill(FRAME, (x, foot+3, 5, 4))
        wall.fill(GLASS_LOW[0], (x+1, foot+4, 3, 2))
        wall.fill(GLASS[0], (x+1, foot+4, 1, 1))
    wall.fill(GRANITE_BAND, (0, foot+BASE-1, width, 1))
    return wall


def _parked(wall, y, width, rng):
    """A row of scooters on the floor above row ``y``, behind a wire railing."""
    wall.fill(RAIL_SHADE, (0, y-2, width, 1))
    x = rng.randrange(3)
    while x < width-3:
        if rng.random() < .85:
            color = rng.choice(SCOOTERS)
            wall.fill(color, (x, y-3, 3, 2))
            wall.fill(tone(color, .68), (x+2, y-2, 1, 1))
            wall.fill(INK, (x, y-1, 3, 1))
        x += rng.choice((4, 4, 5, 6))
    wall.fill(RAIL, (0, y-4, width, 1))
    for post in range(3, width, 9):
        wall.fill(RAIL, (post, y-4, 1, 4))


def _no_entry(wall, x, y):
    wall.fill(RED, (x+1, y, 3, 5))
    wall.fill(RED, (x, y+1, 5, 3))
    wall.fill(WHITE, (x+1, y+2, 3, 1))


def _bays(width, rng):
    """Two open bays of parked scooters between cream steel beams."""
    wall = pygame.Surface((width, HEIGHT-FASCIA), pygame.SRCALPHA)
    wall.fill(VOID)
    pier = PIER-BRICK[0][1]
    for floor in range(3):
        slab = 12+floor*STOREY
        top = 0 if floor == 0 else slab-STOREY+4
        wall.fill(CEILING, (0, top, width, 1))     # Steel decking in the half-light.
        for x in range(rng.randrange(6), width, 9):
            wall.fill(VOID_LIGHT, (x, top+1, 3, 1))
        _parked(wall, slab, width, rng)
        wall.fill(CREAM_LIGHT, (0, slab, width, 1))
        wall.fill(CREAM, (0, slab+1, width, 2))
        wall.fill(CREAM_SHADE, (0, slab+3, width, 1))
    # The lowest slab edge lines up with the granite band beside it.
    wall.fill(GRANITE_LIGHT, (0, slab, width, 1))
    wall.fill(GRANITE, (0, slab+1, width, 1))
    wall.fill(CREAM, (0, slab+2, width, 2))
    wall.fill(CREAM_SHADE, (0, slab+4, width, 1))
    ground = slab+5
    wall.fill(VOID_LIGHT, (0, HEIGHT-FASCIA-2, width, 2))
    _parked(wall.subsurface((0, 0, pier, HEIGHT-FASCIA)), HEIGHT-FASCIA-1, pier, rng)
    lit = pier+6                                   # Daylight from the far side.
    wall.fill("#59605f", (lit, ground+1, 6, 3))
    wall.fill("#7d8583", (lit+1, ground+1, 2, 2))
    for y, height in ((0, 12), (16, 9), (29, 9), (43, HEIGHT-FASCIA-43)):
        wall.fill(CREAM, (pier-2, y, 4, height))
        wall.fill(CREAM_LIGHT, (pier-2, y, 1, height))
        wall.fill(CREAM_SHADE, (pier, y, 1, height))
        wall.fill(CREAM_DARK, (pier+1, y, 1, height))
    _no_entry(wall, pier+11, slab+1)
    wall.fill(VOID, (0, 0, 1, HEIGHT-FASCIA))      # The brick block's shade.
    return wall


def _louvres(width, rng):
    """The plant shed: brown louvres between light posts, on a concrete kerb."""
    wall = pygame.Surface((width, SHED), pygame.SRCALPHA)
    wall.fill(LOUVRE)
    for y in range(2, SHED-2, 2):
        wall.fill(LOUVRE_DARK, (0, y, width, 1))
    for k, x in enumerate(range(0, width, 6)):
        wall.fill(POST, (x, 1, 1, SHED-3))
        wall.fill(POST_SHADE, (x+1, 1, 1, SHED-3))
        if rng.random() < .3:
            wall.fill(tone(LOUVRE, 1.1), (x+2, rng.randrange(2, 8)//2*2+1, 4, 1))
    wall.fill(POST, (width-1, 1, 1, SHED-3))
    wall.fill(TIN_LIGHT, (0, 0, width, 1))
    wall.fill(POST_SHADE, (0, 1, width, 1))
    wall.fill(CONCRETE, (0, SHED-2, width, 2))
    wall.fill(CONCRETE_DARK, (0, SHED-1, width, 1))
    wall.fill(SWITCHGEAR, (width-11, SHED-8, 5, 5))             # A green notice.
    wall.fill(WHITE, (width-10, SHED-7, 3, 1))
    wall.fill(SWITCHGEAR_LIGHT, (width-10, SHED-5, 3, 1))
    return wall


def _hut(width, rng):
    """Weathered concrete: a heavy roof slab over a plain wall."""
    wall = pygame.Surface((width, HUT), pygame.SRCALPHA)
    wall.fill(PLASTER)
    for _ in range(width):
        wall.fill(rng.choice((PLASTER_DARK, tone(PLASTER, 1.06))), (rng.randrange(width), rng.randrange(8, HUT), 2, 1))
    wall.fill(CONCRETE, (0, 0, width, 6))
    for _ in range(width//2):
        wall.fill(rng.choice((CONCRETE_DARK, CONCRETE_DARK, CONCRETE_LIGHT)),
                  (rng.randrange(width), rng.randrange(0, 3), 1, rng.randrange(2, 4)))
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(tone(CONCRETE_DARK, .7), (0, 6, width, 1))        # The slab's shade.
    wall.fill(PLASTER_DARK, (0, 7, width, 1))
    for x in (round(width*.2), round(width*.72)):
        wall.fill(INK, (x, 8, 4, 2))
        wall.fill(CONCRETE_LIGHT, (x, 10, 4, 1))
    wall.fill(CONCRETE_DARK, (round(width*.48), 6, 1, HUT-6))   # A drainpipe.
    wall.fill(CONCRETE_DARK, (0, HUT-1, width, 1))
    return wall


# -- The building -----------------------------------------------------------

class _MotorcycleTower:
    """Painted from the nearest piece to the farthest, each behind the last."""

    def __init__(self, shape, corners, mask):
        self.ring = r = corners
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "motorcycle-tower")))
        self.canvas = PlanCanvas(shape, ((0, 0), (100, 0), (100, 100), (0, 100)), headroom=CANOPY+RIDGE+10)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        along = (r[7]-r[6]).normalize()
        self.right = r[7]
        self.left = r[7]-along*END
        self.main = self.left, self.right, r[8], r[9]

    def build(self):
        self.forecourt()
        self.shed()
        self.hut()
        self.solar_roof()
        self.roof()
        self.front()
        self.curved_slabs(BRICK[0][0], -1)
        self.curved_slabs(BRICK[1][1], 1)
        return self.canvas.props

    # -- Shared drawing

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def region(self, *points):
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", points)
        pygame.draw.lines(image, "white", True, points, 3)
        return self.mask.overlap_mask(pygame.mask.from_surface(image), (0, 0))

    def stand(self, a, b, texture):
        """Raise a finished elevation, tucked under the roof's edge by LAP rows."""
        width, height = self.canvas.span(a, b), texture.get_height()
        image = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
        for y in range(LAP):
            image.blit(texture, (0, y), (0, 0, width, 1))
        image.blit(texture, (0, LAP))
        self.canvas.sheet(image, a, b, height+LAP)
        self.emit(self.canvas.flush_wall, a, b)

    def along(self, x, out=0):
        """A point ``x`` from the front's left end, ``out`` pixels before it."""
        return self.left.lerp(self.right, x/END)+(0, out)

    def fleck(self, roof, z, colors, density, wide=3):
        rng, ink = self.rng, self.canvas.ink
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(self.canvas.offset.x), round(self.canvas.offset.y)-z
        for _ in range(roof.count()//density):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                ink.fill(rng.choice(colors), (left+x, top+y, rng.randint(1, wide), 1))

    def roofline(self, roof, z, edge, inner):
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

    # -- Along the front

    def forecourt(self):
        """Signs, switchgear, handrails and the two ramps before the front."""
        c, rng, ink = self.canvas, self.rng, self.canvas.ink
        # 停車場, with the number of free spaces in red.
        spot = self.along(118, APRON)
        x, y = c.point(*spot)
        ink.fill(POST_SHADE, (x+4, y-4, 1, 5))
        ink.fill(BLUE, (x, y-16, 10, 7))
        ink.fill(WHITE, (x+1, y-15, 1, 5))
        ink.fill(WHITE, (x+2, y-15, 2, 1))
        ink.fill(WHITE, (x+2, y-13, 2, 1))
        ink.fill(WHITE, (x+4, y-14, 1, 1))
        for row in (-14, -12):
            ink.fill("#b9c6e6", (x+6, y+row, 3, 1))
        ink.fill(INK, (x, y-9, 10, 4))
        for left in (2, 4, 6):
            ink.fill(LED, (x+left, y-8, 1, 2))
        ink.fill(RED, (x, y-5, 10, 1))
        self.emit(c.flush_object, *spot)

        spot = self.ring[5]+(2, -1)                # No entry: this is the way out.
        x, y = c.point(*spot)
        ink.fill(POST_SHADE, (x+2, y-12, 1, 13))
        _no_entry(ink, x, y-16)
        ink.fill(WHITE, (x+1, y-10, 3, 5))
        for row in range(3):
            ink.fill(INK, (x+2, y-9+row*2, 1, 1))
        self.emit(c.flush_object, *spot)

        # Green switchgear before a row of cream cabinets.
        self.box(BRICK[1][0]+2, 8, 7, 3, 6, SWITCHGEAR, SWITCHGEAR_LIGHT, tone(SWITCHGEAR, .7), 5)
        self.box(BRICK[1][0]+1, 25, 4, 3, 9, CABINET, CABINET_LIGHT, CABINET_SHADE, 8)

        # Handrails on both sides of the way out.
        sides = PIER+4, BRICK[1][0]-2
        for side, splay in zip(sides, (-3, 2)):
            a, b = self.along(side, 1), self.along(side+splay, APRON)
            c.line(RAIL, (*a, 6), (*b, 5))
            c.line(RAIL_SHADE, (*a, 3), (*b, 2))
            for k in range(4):
                p = a.lerp(b, k/3)
                c.line(RAIL_SHADE, (*p, 0), (*p, 5))
            self.emit(c.flush_object, *a)
        # Both ramps lie flat, so they sort behind anyone who walks across them.
        a, b = self.along(sides[0], 0), self.along(sides[1], 0)
        c.face(RAMP, (*a, 0), (*b, 0), (*(b+(2, APRON)), 0), (*(a+(-3, APRON)), 0))
        for _ in range(18):
            p = a.lerp(b, rng.uniform(.04, .9))+(0, rng.randrange(1, APRON))
            ink.fill(rng.choice((tone(RAMP, 1.05), tone(RAMP, .94))), (*c.point(*p), rng.randint(2, 4), 1))
        c.line(RAMP_SHADE, (*(a+(-3, APRON)), 0), (*(b+(2, APRON)), 0))
        self.emit(c.flush_object, *a)
        a, b = self.along(BRICK[1][1]+1, 0), self.along(END-1, 0)
        c.face(GRANITE_LIGHT, (*a, 0), (*(b+(2, 0)), 0), (*(b+(3, APRON-2)), 0), (*(a+(-2, APRON)), 0))
        c.face(GREEN_RAMP, (*(a+(1, 0)), 0), (*b, 0), (*(b+(1, APRON-1)), 0), (*(a+(0, APRON)), 0))
        for _ in range(14):
            p = a.lerp(b, rng.uniform(.15, .85))+(0, rng.randrange(1, APRON))
            ink.fill(rng.choice((GREEN_DARK, GREEN_LIGHT)), (*c.point(*p), rng.randint(1, 3), 1))
        self.emit(c.flush_object, *a)

    def box(self, x, width, out, deep, tall, color, light, dark, pitch):
        """A cabinet against the front, with doors every ``pitch`` pixels."""
        c, ink = self.canvas, self.canvas.ink
        left, foot = c.point(*self.along(x, out))
        ink.fill(light, (left, foot-tall-deep, width, deep))
        ink.fill(color, (left, foot-tall, width, tall))
        ink.fill(dark, (left, foot-tall, width, 1))
        for k in range(pitch, width, pitch):
            ink.fill(dark, (left+k, foot-tall, 1, tall))
        for k in range(2, width-2, pitch):
            ink.fill(dark, (left+k, foot-tall+2, 2, 1))
        ink.fill(dark, (left, foot-1, width, 1))
        self.emit(c.flush_object, *self.along(x, out))

    def front(self):
        """Both brick blocks, the open bays between them and the fascia above."""
        c, rng = self.canvas, self.rng
        width = c.span(self.left, self.right)
        wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
        _fascia(wall, rng)
        (a, b), (e, f) = BRICK
        wall.blit(_brick(b-a, rng), (a, FASCIA))
        wall.blit(_bays(e-b, rng), (b, FASCIA))
        wall.blit(_brick(f-e, rng, mirrored=True), (e, FASCIA))
        # 公告: the yellow notice at the corner, above a small red one.
        x, y = f-6, HEIGHT-13
        wall.fill(YELLOW, (x, y, 6, 5))
        for row in (1, 3):
            wall.fill(tone(YELLOW, .62), (x+1, y+row, 4, 1))
        wall.fill(WHITE, (x+1, y+6, 4, 4))
        wall.fill(RED, (x+1, y+6, 4, 1))
        wall.fill(RED, (x+2, y+8, 2, 1))
        self.stand(self.left, self.right, wall)

    def curved_slabs(self, edge, side):
        """Beyond the brick, three ramp slabs swing back round the corner."""
        c, ink = self.canvas, self.canvas.ink
        reach = min(edge, END-edge)
        curve = reach-2                            # The last columns are a pier.
        columns = []
        for k in range(reach):
            x = edge+k if side > 0 else edge-1-k
            t = min(1, k/curve)
            columns.append((x, t, RETURN+SWING*(1-math.sqrt(1-t*t))))
        floors = [BASE-1+k*STOREY for k in range(3)]
        for x, t, back in columns:
            left, foot = c.point(*self.along(x))
            ink.fill(VOID, (left, foot-HEIGHT+FASCIA-2, 1, HEIGHT-FASCIA+2))
            if side > 0:                           # The green ramp runs in below them.
                for rise, amount in ((RETURN+SWING, .5), (13, .72), (7, .9), (3, 1)):
                    ink.fill(tone(GREEN_RAMP, amount-(x % 4 == 0)*.06), (left, foot-rise, 1, rise+1))
            near = foot-round(back)
            if t == 1:                             # The pier at the end of the curve.
                color = CREAM if x in (edge+curve, edge-1-curve) else CREAM_SHADE
                ink.fill(color, (left, near-HEIGHT, 1, HEIGHT))
                continue
            light = 1-.2*t
            for z in floors:
                top = near-z
                ink.fill(VOID_LIGHT, (left, top-8, 1, 2))
                ink.fill(tone(CREAM_LIGHT, light), (left, top, 1, 1))
                ink.fill(tone(CREAM, light), (left, top+1, 1, 2))
                ink.fill(tone(CREAM_SHADE, light), (left, top+3, 1, 1))
                ink.fill(tone(RAIL, light), (left, top-4, 1, 1))
                ink.fill(RAIL_SHADE, (left, top-2, 1, 1))
                if round(t*curve) % 4 == 2:
                    ink.fill(tone(RAIL, light), (left, top-4, 1, 4))
        path = [self.along(x, -back) for x, _, back in sorted(columns)]
        self.emit(c.flush_wall, *path)

    # -- Roofs

    def roof(self):
        c, z = self.canvas, HEIGHT
        roof = self.region(*self.main)
        c.stamp(roof, z, DECK)
        self.fleck(roof, z, DECK_FLECKS, 13, 4)
        for x in (58, 104, 150):                   # Joints in the waterproofing.
            c.line(DECK_STAIN, (x, 168, z), (x, 182, z))
        # The canopy shades the deck beside and in front of it.
        area = PANELS
        c.face(DECK_SHADE, *[(x, y, z) for x, y in (
            (area.left+3, area.top+4), (area.right+4, area.top+4),
            (area.right+4, area.bottom+4), (area.left+3, area.bottom+4))])
        for x, y in ((123, 7), (137, 7)):          # Two white extractors.
            left, top = c.point(x, y, z)
            c.ink.fill(DECK_SHADE, (left-1, top+2, 5, 1))
            c.ink.fill(FASCIA_DARK, (left, top, 4, 2))
            c.ink.fill(VENT, (left, top-2, 4, 2))
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.emit(c.flush_roof, z)

    def slope(self, x):
        """Height of the solar canopy above a plan column."""
        half = (PANELS.right-PANEL_RIDGE) if x > PANEL_RIDGE else (PANEL_RIDGE-PANELS.left)
        return CANOPY+RIDGE*(1-abs(x-PANEL_RIDGE)/half)

    def sheet(self, color, left, top, right, bottom, lift=0):
        """A strip of the canopy that follows its slope."""
        c = self.canvas
        for x in range(left, right):
            z = self.slope(x)+lift
            a, b = c.point(x, top, z), c.point(x, bottom, z)
            c.ink.fill(color, (a[0], a[1], 1, b[1]-a[1]))

    def solar_roof(self):
        """Sixteen fields of panels in a cream steel frame, over slim posts."""
        c, ink, rng, area = self.canvas, self.canvas.ink, self.rng, PANELS
        self.sheet(SUN_FRAME, *area.topleft, *area.bottomright)
        for _ in range(130):
            x, y = rng.randrange(area.left, area.right-3), rng.randrange(area.top, area.bottom)
            self.sheet(rng.choice((SUN_FRAME_LIGHT, tone(SUN_FRAME, .95))), x, y, x+rng.randint(1, 3), y+1)
        self.sheet(SUN_FRAME_LIGHT, PANEL_RIDGE-1, area.top, PANEL_RIDGE+1, area.bottom)
        self.sheet(SUN_FRAME_SHADE, PANEL_RIDGE+1, area.top, PANEL_RIDGE+2, area.bottom)
        for left, right in COLUMNS:
            for top, bottom in ROWS:
                self.panels(left, top, right, bottom, sunny=right < PANEL_RIDGE)
        self.sheet(SUN_FRAME_LIGHT, area.left, 91, area.right, 92)
        # The front edge, the dark gap below it and the posts.
        for x in range(area.left, area.right):
            left, top = c.point(x, area.bottom, self.slope(x))
            foot = c.point(x, area.bottom, HEIGHT)[1]
            ink.fill(SUN_FRAME_SHADE, (left, top, 1, 2))
            ink.fill(DECK_SHADE, (left, top+2, 1, foot-top-2))
            ink.fill(tone(DECK_SHADE, .75), (left, top+2, 1, 1))
        for x in (area.left, 73, PANEL_RIDGE, 132, area.right-2):
            left, top = c.point(x, area.bottom, self.slope(x))
            foot = c.point(x, area.bottom, HEIGHT)[1]
            ink.fill(SUN_FRAME, (left, top+2, 1, foot-top-2))
            ink.fill(SUN_FRAME_SHADE, (left+1, top+2, 1, foot-top-2))
        self.emit(c.flush_roof, CANOPY)

    def panels(self, left, top, right, bottom, sunny):
        """One field: five modules across and four deep."""
        rng = self.rng
        self.sheet(SOLAR, left, top, right, bottom)
        rows = [round(top+k*(bottom-top)/4) for k in range(5)]
        columns = [round(left+k*(right-left)/5) for k in range(6)]
        for a, b in zip(rows, rows[1:]):
            for e, f in zip(columns, columns[1:]):
                if rng.random() < .3:
                    self.sheet(SOLAR_LIGHT if sunny else SOLAR_CELL, e, a, f, b)
                self.sheet(SOLAR_LIGHT, e+1, a+2+rng.randrange(3), f-1, a+3+rng.randrange(1, 3))
        for x in columns[1:-1]:
            self.sheet(SOLAR_CELL, x, top, x+1, bottom)
        for y in rows[1:-1]:
            self.sheet(SOLAR_JOINT, left, y, right, y+1)
            if sunny:
                for _ in range(4):
                    x = rng.randrange(left, right-5)
                    self.sheet(SOLAR_GLINT, x, y, x+rng.randint(2, 5), y+1)
        self.sheet(tone(SOLAR_CELL, .85), left, top, right, top+1)

    def shed(self):
        """The louvred plant shed, its low ridge parallel to the front."""
        c, rng, r = self.canvas, self.rng, self.ring
        near_left, near_right, far_right = r[4:7]
        far_left = self.along(near_left.x-self.left.x)
        a, b = near_left.lerp(far_left, .5), near_right.lerp(far_right, .5)
        eave, ridge = SHED, SHED+SHED_RIDGE
        c.face(tone(TIN, .9), (*far_left, eave), (*far_right, eave), (*b, ridge), (*a, ridge))
        c.face(TIN, (*a, ridge), (*b, ridge), (*near_right, eave), (*near_left, eave))
        steps = round(near_left.distance_to(near_right)/5)
        for k in range(1, steps):
            t = k/steps
            c.line(TIN_SEAM, (*a.lerp(b, t), ridge), (*near_left.lerp(near_right, t), eave))
            c.line(tone(TIN_SEAM, .9), (*far_left.lerp(far_right, t), eave), (*a.lerp(b, t), ridge))
        for _ in range(40):                        # Leaves from the camphor trees.
            p = near_left.lerp(near_right, rng.uniform(.03, .95)).lerp(
                far_left.lerp(far_right, rng.uniform(.03, .95)), rng.random())
            c.ink.fill(rng.choice(LEAF_LITTER), (*c.point(*p, eave+2), 1, 1))
        c.line(TIN_LIGHT, (*a, ridge), (*b, ridge))
        c.line(TIN_LIGHT, (*near_left, eave), (*near_right, eave))
        self.emit(c.flush_roof, eave)
        self.stand(near_left, near_right, _louvres(c.span(near_left, near_right), rng))

    def hut(self):
        """The concrete hut beside the ramp, with leaves on its flat roof."""
        c, rng, r = self.canvas, self.rng, self.ring
        roof = self.region(*r[:4], self.along(r[3].x-self.left.x), self.left)
        c.stamp(roof, HUT, CONCRETE_DARK)
        self.fleck(roof, HUT, (CONCRETE, tone(CONCRETE_DARK, .9), CONCRETE_DARK), 8)
        self.fleck(roof, HUT, LEAF_LITTER, 34, 2)
        self.roofline(roof, HUT, CONCRETE_LIGHT, tone(CONCRETE_DARK, .75))
        self.emit(c.flush_roof, HUT)
        self.stand(r[2], r[3], _hut(c.span(r[2], r[3]), rng))
