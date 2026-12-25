"""生命科學一館 and 二館: two six-storey halls in small white tile by 厚德路.

References:
- Google Street View along 厚德路 (August 2017 and February to October 2026),
  around 24.7902 N, 120.9904 E for 一館 and 24.7895 N, 120.9897 E for 二館.
- The university's campus map photographs, which show both name boards.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2) for every roof. 一館 lies on
  its traced outline one to one; 二館 is traced about a tenth too wide.

map.svg turns the campus so that real north-east faces the viewer and the road
runs along the right-hand side.

一館 bends with the road. A white lattice of piers and double ledges wraps the
curve, air conditioners sit in the slots above the windows, and a high blank
parapet has one row of slits. A wide bay with sunken balconies stands over the
dark entrance. The end towards the car park is two blank walls with a dark
gap between them.

二館 closes three sides of a garden. White tile piers frame dusty pink panels,
windows and air conditioners. The garden lies two storeys up, level with the
roof of the block beside the ramp, where palms stand behind a steel rail. A
covered walkway with a cream roof crosses it to 一館. By the road, a deep
concrete canopy on a tiled fin shelters the entrance.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone
from ..vegetation_art import tree_prop


STOREY = 11
CROWN = 14            # 一館: the tall parapet with its row of slits.
HEIGHT = CROWN+5*STOREY
COPE = HEIGHT-6*STOREY    # 二館: six equal storeys below a thin coping.
RISE = 9              # 二館's stair towers above the roof.
PODIUM = 2*STOREY     # The garden's level.
WALK = PODIUM+12      # The covered walkway's roof.
CANOPY = 28
STRIP = 3*STOREY      # 一館's low gallery on the garden side.
RAIL = 5
LAP = 2               # Spare rows of wall that tuck under a roof's edge.

# Traced corners from building_art._rings, in order along each outline.
ONE = ((
    (177.6, 0.6), (177.2, 9.7), (129.1, 4.7), (123.1, 62.4), (136.2, 63.1),
    (140.1, 22.1), (146.1, 23.1), (130.9, 172.3), (128.0, 178.3), (0.0, 283.7),
    (17.8, 306.5), (23.2, 301.9), (32.0, 312.8), (26.4, 317.6), (38.2, 332.8),
    (176.1, 222.5), (187.8, 204.1), (192.7, 188.9), (210.1, 12.2), (194.9, 10.8),
    (195.2, 1.2),
),)
TWO = ((
    (19.3, 1.2), (0.9, 193.1), (15.1, 192.4), (5.9, 249.7), (64.2, 255.0),
    (62.1, 268.8), (210.2, 284.4), (209.7, 296.6), (227.2, 297.2), (227.6, 286.5),
    (260.8, 291.1), (268.6, 206.6), (299.7, 210.5), (304.3, 159.6), (273.9, 155.3),
    (279.5, 92.4), (268.6, 91.7), (272.8, 34.0), (239.6, 31.2), (238.2, 19.2),
), (
    (83.0, 76.8), (205.6, 88.1), (195.0, 208.3), (70.6, 198.8),
))
TAIL = .375           # 二館's tall left wing ends here along its front edge.

TILE = "#e9e7e1"
TILE_LIGHT = "#f5f3ed"
TILE_JOINT = "#dddad3"
TILE_MID = "#cfccc5"
TILE_DARK = "#aeaba6"
STAIN = "#cdcac2"
COPING = "#f7f5ef"
COPING_SHADE = "#b9b6ae"

RECESS = "#4b4d52"
SLOT = "#34393f"
WINDOW = "#2d353c"
PANES = ("#3a4650", "#46545d", "#33404a")
CURTAIN = ("#8d8a80", "#a39c8c", "#716f6b")
SKY = "#7f9db0"
FRAME = "#77797b"
AC = "#e3e3dd"
AC_SHADE = "#a7a8a3"
AC_FAN = "#565c60"
DOORWAY = "#24272b"
LAMP = "#e9d39a"

PINK = "#cba69b"
PINK_DARK = "#a98479"
FASCIA = "#bb978b"
FASCIA_LIGHT = "#cfaea2"
FASCIA_DARK = "#8d6d64"

DECK_ONE = "#a9abac"
DECK_ONE_FLECKS = ("#b4b6b6", "#9da0a2", "#afb0ae")
DECK_TWO = "#b2aea3"
DECK_TWO_FLECKS = ("#bfbbb0", "#a5a196", "#b8b1a2", "#aba79d")
SEAM = "#94948f"
SHADOW = "#85857f"
TOWER_DECK = "#6b6263"
TOWER_FLECKS = ("#766c6c", "#605859")
CREAM = "#f0e9d5"
CREAM_RIB = "#ddd3ba"
CREAM_DARK = "#bfb499"
WALK_ROOF = "#eed9ae"
WALK_RIB = "#dcc393"
TEAL = "#4f7a76"
TEAL_LIGHT = "#7ba39c"
TEAL_DARK = "#355753"
MOSS = "#b3c0a3"
PIT = "#434c55"
PIT_DARK = "#333b43"
BEAM = "#cfd0cb"
PLANT = "#b8bcb6"
PLANT_LIGHT = "#dcdfd8"
PLANT_DARK = "#757b78"
PIPE = "#e6e7e1"
RUST = "#9a6253"
STEEL = "#a9afb0"
STEEL_LIGHT = "#e2e6e5"

SAND = "#bfae8c"
SAND_FLECKS = ("#cbbb9a", "#b19f7d", "#b8a784", "#c6b592")
LAWN = ("#95a171", "#879b5d", "#8b9b69", "#95a171")
EARTH = "#8d8261"
LEAVES = ("#4c6b40", "#6b854c", "#344b31", "#8ea25c")
PALM_BARK = "#93826c"
PALM = ("#4d8146", "#2f5a37", "#7cab57")
PAVING = "#b7b6b1"
KERB_YELLOW = "#d9b340"
KERB_BLACK = "#393a3c"
BOARD = "#26292b"
LETTER = "#e8e8e0"


def life_science_props(shape, rings, mask):
    """Build either hall on its traced outline; [] if the footprint has changed."""
    plan, hall = {"生命科學一館": (ONE, _One), "生命科學二館": (TWO, _Two)}[shape.name]
    if [len(r) for r in sorted(rings, key=len, reverse=True)] != [len(r) for r in plan]:
        return []
    corners = []
    for ring, outline in zip(sorted(rings, key=len, reverse=True), plan):
        points = [min(ring, key=lambda p: p.distance_to(corner)) for corner in outline]
        if any(p.distance_to(corner) > 1.5 for p, corner in zip(points, outline)):
            return []
        corners.append(points)
    return hall(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _tile(width, height, rng):
    """Small white mosaic: faint courses and a few darker tiles."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(TILE)
    for y in range(2, height, 3):
        wall.fill(TILE_JOINT, (0, y, width, 1))
    for _ in range(width*height//26):
        wall.fill(rng.choice((TILE_LIGHT, TILE_JOINT, TILE_JOINT)),
                  (rng.randrange(max(1, width)), rng.randrange(height), 2, 1))
    return wall


def _finish(wall):
    wall.fill(COPING, (0, 0, wall.get_width(), 2))
    wall.fill(TILE_MID, (0, 2, wall.get_width(), 1))
    return wall


def _unit(wall, x, y):
    """An air conditioner with its dark fan and a line of shade below."""
    wall.fill(AC, (x, y, 5, 3))
    wall.fill(AC_FAN, (x+1, y+1, 2, 1))
    wall.fill(AC_SHADE, (x+4, y, 1, 3))
    wall.fill(tone(TILE_DARK, .8), (x, y+3, 5, 1))


def _panes(wall, x, y, w, h, rng, *, curtains=.45):
    """Dark sliding windows between thin frames."""
    wall.fill(WINDOW, (x, y, w, h))
    for left in range(x, x+w, 4):
        span = min(3, x+w-left)
        wall.fill(rng.choice(PANES), (left, y, span, h-1))
        if rng.random() < curtains:
            wall.fill(rng.choice(CURTAIN), (left, y+rng.choice((0, 0, 1)), span, h-rng.choice((1, 2))))
        elif rng.random() < .35:
            wall.fill(SKY, (left, y, min(2, span), 1))
        if left+3 < x+w:
            wall.fill(FRAME, (left+3, y, 1, h))


def _lattice(width, bays, rng):
    """一館's front. ``bays`` lists (left, width, wide) openings between piers."""
    wall = _tile(width, HEIGHT, rng)
    for _ in range(width//9):                     # Rain has streaked the parapet.
        x = rng.randrange(width)
        wall.fill(STAIN, (x, 3, 1, rng.randrange(3, CROWN-3)))
    for left, w, wide in bays:
        wall.fill(SLOT, (left, CROWN-6, w, 3))
        wall.fill(rng.choice(PANES), (left+1, CROWN-5, max(1, w-2), 1))
        wall.fill(TILE_LIGHT, (left, CROWN-3, w, 1))
        for floor in range(5):
            top = CROWN+floor*STOREY
            wall.fill(SLOT, (left, top, w, 2))
            wall.fill(TILE_MID, (left, top+2, w, 1))
            _panes(wall, left, top+3, w, 5, rng)
            wall.fill(tone(WINDOW, .8), (left, top+3, w, 1))
            wall.fill(TILE_LIGHT, (left, top+8, w, 1))
            wall.fill(TILE, (left, top+9, w, 2))
            if wide:                              # Sunken balconies behind a low wall.
                wall.fill(RECESS, (left, top, w, 2))
                wall.fill(SLOT, (left, top+3, 2, 5))
                wall.fill(TILE_MID, (left, top+7, w, 1))
            elif w > 6 and rng.random() < .62:
                _unit(wall, left+rng.choice((0, 1, w-5)), top+(0 if rng.random() < .7 else 5))
        wall.fill(TILE_DARK, (left+w, CROWN, 1, HEIGHT-CROWN))
    return _finish(wall)


def _porch(wall, left, w, rng):
    """The entrance under the wide bay: two dark storeys and lit doors."""
    top = HEIGHT-2*STOREY+1
    wall.fill(DOORWAY, (left, top, w, HEIGHT-top))
    wall.fill("#0f1113", (left, top, w, 2))
    wall.fill(TILE_DARK, (left, top, 1, HEIGHT-top))
    wall.fill("#3a4046", (left+4, top+8, w-7, HEIGHT-top-8))
    for x in range(left+5, left+w-4, 3):
        wall.fill("#56656c", (x, top+9, 2, HEIGHT-top-11))
        if rng.random() < .6:
            wall.fill(LAMP, (x, top+10, 2, 1))
    wall.fill(LAMP, (left+w//2-1, top+4, 3, 1))
    wall.fill(PAVING, (left+1, HEIGHT-2, w-1, 2))


def _gable(width, rng, *, gap=False):
    """The end by the car park: blank tile, or the windows in the gap."""
    wall = _tile(width, HEIGHT, rng)
    if gap:
        wall.fill(tone(TILE, .62), (0, 3, width, HEIGHT-3))
        for floor in range(6):
            y = HEIGHT-(floor+1)*STOREY+2
            wall.fill(WINDOW, (0, y, width, 5))
            wall.fill(rng.choice(CURTAIN), (1, y+1, 2, 3))
            wall.fill(AC, (max(0, width-5), y+5, 4, 2))
    else:
        for _ in range(3):
            x = rng.randrange(1, max(2, width-1))
            wall.fill(STAIN, (x, 3, 1, rng.randrange(5, 22)))
        wall.fill(TILE_JOINT, (width//2, 3, 1, HEIGHT-3))
    return _finish(wall)


def _bays(width, rng, *, stair=None, blank=0, first=0):
    """二館's front: tile piers, pink panels, windows and air conditioners.

    ``stair`` is the column of a strip with small windows; ``blank`` leaves a
    solid pier at the right-hand end.
    """
    wall = _tile(width, HEIGHT, rng)
    spans = [(first, (stair if stair is not None else width-blank))]
    if stair is not None:
        spans.append((stair+9, width-blank))
        for floor in range(5):
            y = COPE+floor*STOREY+6
            wall.fill(TILE_DARK, (stair+2, y-1, 5, 1))
            wall.fill(WINDOW, (stair+2, y, 5, 4))
            wall.fill(rng.choice(PANES), (stair+3, y+1, 3, 2))
        wall.fill(TILE_DARK, (stair, 3, 1, HEIGHT-3))
        wall.fill(TILE_MID, (stair+8, 3, 1, HEIGHT-3))
    for start, stop in spans:
        count = max(1, round((stop-start-2)/13)) if stop-start > 8 else 0
        for k in range(count):
            left = start+2+round(k*(stop-start-2)/count)
            w = start+2+round((k+1)*(stop-start-2)/count)-left-3
            _bay(wall, left, w, rng)
    return _finish(wall)


def _bay(wall, left, w, rng, floors=6):
    """One recessed bay, from the glazed top floor to the ground."""
    for floor in range(floors):
        top = COPE+floor*STOREY
        wall.fill(PINK, (left, top, w, 4))
        wall.fill(PINK_DARK, (left, top, w, 1))
        if floor == 0:                            # Taller glass, without a panel.
            wall.fill(WINDOW, (left, top, w, 4))
            wall.fill(SKY, (left+1, top+1, w-2, 2))
            wall.fill(FRAME, (left+w//2, top, 1, 4))
        wall.fill(TILE_LIGHT, (left, top+4, w, 1))
        wall.fill(SLOT, (left, top+5, w, 1))
        _panes(wall, left, top+6, w, 4, rng, curtains=.3)
        wall.fill(TILE_MID, (left, top+10, w, 1))
        if floor and w > 6 and rng.random() < .6:
            _unit(wall, left+rng.choice((0, 1, w-5)), top+1)
    wall.fill(TILE_DARK, (left+w, COPE, 1, HEIGHT-COPE))
    wall.fill(TILE_LIGHT, (left-1, COPE, 1, HEIGHT-COPE))


def _podium(width, rng):
    """The two-storey block: paired windows over deep pink bays."""
    height = PODIUM+2
    wall = _tile(width, height, rng)
    count = max(1, width//13)
    for k in range(count):
        left = 2+round(k*(width-2)/count)
        w = 2+round((k+1)*(width-2)/count)-left-3
        if w < 3:
            wall.fill(WINDOW, (left, 5, max(1, w), 5))
            wall.fill(WINDOW, (left, 16, max(1, w), 5))
            continue
        wall.fill(SLOT, (left+1, 4, w-2, 1))
        _panes(wall, left+1, 6, w-2, 4, rng, curtains=.3)
        wall.fill(TILE_MID, (left+1, 10, w-2, 1))
        wall.fill(PINK_DARK, (left, 13, w, 1))
        wall.fill(PINK, (left, 14, w, height-14))
        _panes(wall, left+1, 15, w-2, 5, rng, curtains=.3)
        wall.fill(TILE_DARK, (left+w, 13, 1, height-13))
        if rng.random() < .7:
            _unit(wall, left+1, 19)
    return _finish(wall)


def _flank(width, rng):
    """二館's road side, seen edge-on: one pier and one dark strip by turns."""
    wall = _tile(width, HEIGHT, rng)
    for x in range(width):
        if x % 3 == 2:
            continue
        for floor in range(6):
            top = COPE+floor*STOREY
            wall.fill(PINK, (x, top, 1, 4))
            wall.fill(WINDOW, (x, top+5, 1, 5))
            wall.fill(TILE_MID, (x, top+10, 1, 1))
    return _finish(wall)


def _portal(width, rng):
    """The canopy from the ramp: a pink beam on a tiled fin, over the doors."""
    wall = pygame.Surface((width, CANOPY), pygame.SRCALPHA)
    wall.fill(DOORWAY)
    fin = width-6
    back = CANOPY-17                               # The entrance wall, in shade.
    wall.fill(tone(TILE, .56), (0, back, fin, 13))
    for x in range(1, fin-4, 7):
        wall.fill(WINDOW, (x+2, back+3, 5, 10))
        wall.fill(tone(PINK, .62), (x+2, back+1, 5, 2))
        wall.fill(tone(SKY, .6), (x+3, back+4, 2, 3))
    door = 9
    wall.fill("#15181b", (door, back+3, 7, 10))
    wall.fill("#8b7d5c", (door+1, back+5, 2, 8))
    wall.fill("#a8976c", (door+4, back+5, 2, 8))
    for x in range(door-2, door+10, 2):            # 生命科學院, in gilt letters.
        wall.fill(LAMP, (x, back+1, 1, 1))
    wall.fill(PAVING, (0, CANOPY-4, fin, 4))
    wall.fill(tone(PAVING, .78), (0, CANOPY-4, fin, 1))
    for x in range(0, 4):                          # A striped kerb beside the ramp.
        wall.fill(KERB_YELLOW if x % 2 else KERB_BLACK, (x, CANOPY-2, 1, 2))
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(FASCIA, (0, 2, width, 6))
    wall.fill(FASCIA_LIGHT, (0, 2, width, 1))
    wall.fill(FASCIA_DARK, (0, 7, width, 1))
    for x in range(5, fin, 8):
        wall.fill(tone(FASCIA, .93), (x, 3, 1, 4))
    wall.fill("#1b1d20", (0, 8, fin, 2))
    for k in range(7):                             # The raking strut below the beam.
        wall.fill(tone(TILE, .7), (fin-7+k, 8, 1, 1+k))
    wall.blit(_tile(6, CANOPY-2, rng), (fin, 2))
    wall.fill(TILE_DARK, (fin, 8, 1, CANOPY-8))
    wall.fill(TILE_MID, (width-1, 2, 1, CANOPY-2))
    return wall


def _screen(width, rng):
    """The curved wall by the road, with its square openings."""
    wall = _tile(width, CANOPY, rng)
    for x in (1, 3):
        for y in (6, 16):
            if x < width:
                wall.fill(SLOT, (x, y, 1, 5))
    return _finish(wall)


def _lapped(wall):
    """Repeat the coping above the wall so no gap opens under the roof."""
    width, height = wall.get_size()
    image = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        image.blit(wall, (0, y), (0, 0, width, 1))
    image.blit(wall, (0, LAP))
    return image


# -- Shared drawing ---------------------------------------------------------

class _Hall:
    """Paints in footprint pixels; ``axes`` turns boxes along a wing."""

    def __init__(self, shape, corners, mask):
        self.corners = corners
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "life-science")))
        self.canvas = PlanCanvas(shape, ((0, 0), (100, 0), (100, 100), (0, 100)),
                                 headroom=HEIGHT+RISE+14)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        self.axes = pygame.Vector2(1, 0), pygame.Vector2(0, -1)

    def turn(self, a, b):
        """Line the axes up with a wall that runs from ``a`` to ``b``."""
        along = (pygame.Vector2(b)-a).normalize()
        self.axes = along, pygame.Vector2(along.y, -along.x)

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def polygon(self, *points):
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", points)
        return pygame.mask.from_surface(image)

    def region(self, *points):
        return self.mask.overlap_mask(self.polygon(*points), (0, 0))

    def stand(self, a, b, texture, height, light=1.0):
        """``texture`` is called with the wall's width in screen columns."""
        width = self.canvas.span(a, b)
        if width > 0:
            # A wall seen nearly edge-on drops many rows from column to column:
            # carry its coping on below the roof, but never past the roof's edge.
            lap = 2*LAP+math.ceil(abs(b[1]-a[1])/width)
            coping = pygame.Surface((width, lap), pygame.SRCALPHA)
            coping.fill(tone(COPING, light))
            self.canvas.sheet(coping, a, b, height+lap)
            below = pygame.Mask(self.canvas.ink.get_size())
            x, y = round(self.canvas.offset.x), round(self.canvas.offset.y)-height
            for k in range(0, lap, 2):
                below.draw(self.mask, (x, y+k))
            below.invert()
            below.to_surface(self.canvas.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
            wall = _lapped(texture(width))
            self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, height+LAP)
            self.emit(self.canvas.flush_wall, a, b)

    # -- Roofs

    def deck(self, roof, z, color, flecks):
        c, rng = self.canvas, self.rng
        c.stamp(roof, z, color)
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//26):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def roofline(self, roof, z):
        """A white parapet; the far one also shows its shaded inner face."""
        c = self.canvas
        c.clip(roof, z)
        inner = inset(roof.copy(), 3)
        face = inner.copy()
        face.erase(inner, (0, 3))
        c.stamp(face, z, COPING_SHADE)
        rim = roof.copy()
        rim.erase(inner, (0, 0))
        c.stamp(rim, z, COPING)
        edge = rim.copy()
        edge.erase(inset(roof.copy(), 2), (0, 0))
        c.stamp(edge, z, TILE)

    def quad(self, u, v, w, d):
        """Near-left, near-right, far-right and far-left corners of a box."""
        along, inward = self.axes
        middle = pygame.Vector2(u, v)
        x, y = along*w/2, inward*d/2
        return middle-x-y, middle+x-y, middle+x+y, middle-x+y

    def slab(self, color, u, v, w, d, z):
        self.canvas.face(color, *[(*p, z) for p in self.quad(u, v, w, d)])

    def line(self, color, a, b, z, width=1):
        self.canvas.line(color, (*a, z), (*b, z), width)

    def box(self, u, v, w, d, z, up, top=PLANT_LIGHT, side=PLANT, ribs=None, shadow=SHADOW):
        """A raised block with a level top; ``ribs`` draws seams across it."""
        c = self.canvas
        corners = self.quad(u, v, w, d)
        if shadow:
            c.face(shadow, *[(p.x+2, p.y+2, z) for p in corners])
        for a, b in zip(corners, corners[1:]+corners[:1]):
            edge = b-a
            if edge.x > .5:                       # This side faces the viewer.
                color = tone(side, .86) if edge.y < -.3*edge.x else side
                c.face(color, (*a, z), (*b, z), (*b, z+up), (*a, z+up))
                c.line(tone(side, .7), (*a, z), (*b, z))
        c.face(top, *[(*p, z+up) for p in corners])
        if ribs:
            near, far = (corners[0], corners[1]), (corners[3], corners[2])
            steps = max(2, round(w/4))
            for k in range(1, steps):
                t = k/steps
                self.line(ribs, near[0].lerp(near[1], t), far[0].lerp(far[1], t), z+up)

    def unit(self, u, v, z, rusty=False):
        """A condenser or pump on a roof."""
        x, y = self.canvas.point(u, v, z)
        ink = self.canvas.ink
        ink.fill(SHADOW, (x-2, y+1, 7, 1))
        ink.fill(PLANT, (x-2, y-1, 6, 2))
        ink.fill(RUST if rusty else PLANT_LIGHT, (x-2, y-3, 6, 2))
        ink.fill(AC_FAN, (x, y-3, 2, 1))

    def drum(self, u, v, size, z, up=5):
        x, y = self.canvas.point(u, v, z)
        tall = max(3, round(size*.7))
        ink = self.canvas.ink
        pygame.draw.ellipse(ink, SHADOW, (x-size//2, y-tall//2+1, size+2, tall))
        for k in range(up):
            pygame.draw.ellipse(ink, PLANT, (x-size//2, y-tall//2-k, size, tall))
        pygame.draw.ellipse(ink, PIPE, (x-size//2, y-tall//2-up, size, tall))
        ink.fill(PLANT_DARK, (x-1, y-up-1, 2, 1))

    def pipes(self, z, *path):
        for shift, color, width in ((-1, SHADOW, 2), (1, PLANT_DARK, 2), (2, PIPE, 1)):
            for a, b in zip(path, path[1:]):
                self.line(color, a, b, z+shift, width)

    def rail(self, a, b, z, *, step=4):
        """Steel posts under a bright handrail."""
        c = self.canvas
        a, b = pygame.Vector2(a), pygame.Vector2(b)
        posts = max(1, round(a.distance_to(b)/step))
        for k in range(posts+1):
            foot = a.lerp(b, k/posts)
            c.line(STEEL, (*foot, z), (*foot, z+RAIL-1))
        c.line(STEEL, (*a, z+3), (*b, z+3))
        c.line(STEEL_LIGHT, (*a, z+RAIL), (*b, z+RAIL))

    # -- Plants and boards

    def shrub(self, u, v, size, z=0):
        ink, rng = self.canvas.ink, self.rng
        x, y = self.canvas.point(u, v, z)
        pygame.draw.ellipse(ink, LEAVES[2], (x-size//2, y-size//2-1, size+1, size//2+2))
        pygame.draw.ellipse(ink, LEAVES[0], (x-size//2, y-size//2-2, size, size//2+1))
        for _ in range(size):
            ink.fill(rng.choice((LEAVES[1], LEAVES[1], LEAVES[3])),
                     (x-size//2+rng.randrange(1, size), y-size//2-1+rng.randrange(max(1, size//2)), 1, 1))

    def hedge(self, a, b, out, *, step=5):
        """Low shrubs along the foot of a wall."""
        a, b = pygame.Vector2(a), pygame.Vector2(b)
        normal = (b-a).normalize().rotate(90)
        count = max(1, round(a.distance_to(b)/step))
        for k in sorted(range(count+1), key=lambda k: a.lerp(b, k/count).y):
            spot = a.lerp(b, k/count)+normal*(out+self.rng.random()*1.5)
            self.shrub(spot.x, spot.y, self.rng.choice((5, 6, 7)))

    def board(self, u, v, number, rise=0):
        """The dark name board with white characters; ``rise`` shortens its far post."""
        x, y = self.canvas.point(u, v)
        ink = self.canvas.ink
        letters = ("11 01 11", "01 11 10", "10 11 01", "11 11 01", number, "11 10 11")
        width = len(letters)*3+3
        ink.fill(BOARD, (x, y-9, 1, 10))
        ink.fill(BOARD, (x+width-1, y-9, 1, 10-rise))
        ink.fill(BOARD, (x, y-9, width, 6))
        ink.fill("#4b5053", (x, y-9, width, 1))
        for k, letter in enumerate(letters):
            for row, bits in enumerate(letter.split()):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        ink.fill(LETTER, (x+2+k*3+column, y-7+row, 1, 1))


# -- 生命科學一館 -------------------------------------------------------------

class _One(_Hall):
    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        ring = self.corners[0]
        low, high, tip = ring[14], ring[15], ring[18]
        self.forecourt(low, high)
        self.roof(low, high, tip)
        self.front(ring)
        self.gallery(ring)
        return self.canvas.props

    def forecourt(self, low, high):
        c = self.canvas
        spot = low.lerp(high, .55)-(0, 3)        # The ground rises along the wall.
        self.board(spot.x, spot.y, "00 11 00", rise=3)
        self.emit(c.flush_object, *spot)
        self.hedge(low.lerp(high, .04), low.lerp(high, .36), 2)
        self.emit(c.flush_wall, low, high)
        self.hedge(low.lerp(high, .57), low.lerp(high, .98), 2)
        self.emit(c.flush_wall, low, high)

    def roof(self, low, high, tip):
        ring, z = self.corners[0], HEIGHT
        top = self.mask.copy()
        top.erase(self.polygon(*self.low_wing()), (0, 0))
        self.deck(top, z, DECK_ONE, DECK_ONE_FLECKS)
        # The straight wing: plant court, glass roof and two pale sheds.
        self.turn(ring[18]+(-60, -6), ring[18])
        self.slab(PIT, 163, 33, 26, 18, z)
        for u, v, rusty in ((154, 30, 1), (163, 29, 0), (171, 31, 0), (157, 38, 0), (167, 38, 1)):
            self.unit(u, v, z, rusty)
        self.box(160, 64, 28, 30, z, 4, TEAL, TEAL_DARK)
        self.glaze(160, 64, 28, 30, z+4)
        self.box(190, 61, 28, 48, z, 8, CREAM, CREAM_DARK, CREAM_RIB)
        self.box(172, 98, 8, 28, z, 4, PLANT, PLANT_DARK)
        self.box(157, 98, 15, 30, z, 6, CREAM, CREAM_DARK, CREAM_RIB)
        self.line(COPING, (139, 86), (204, 92), z, 2)
        self.line(SHADOW, (139, 88), (204, 94), z)
        for a, b in (((138, 128), (197, 133)), ((135, 160), (194, 165))):
            self.line(SEAM, a, b, z)
        self.line(SEAM, (168, 120), (158, 205), z)
        for u, v, rusty in ((139, 148, 0), (148, 146, 0), (142, 155, 1), (151, 154, 0), (185, 111, 0),
                            (182, 148, 0), (177, 176, 0)):
            self.unit(u, v, z, rusty)
        self.pipes(z, (150, 120), (147, 146))
        # The bent wing, down to the sunken plant deck and the end walls.
        self.turn(low, high)
        along, inward = self.axes
        for u, v in ((121, 195), (129, 190), (115, 203), (124, 205)):
            self.unit(u, v, z, u == 124)
        self.drum(112, 214, 8, z)
        for t in (.62, .84):
            foot = low.lerp(high, t)+inward*5
            self.line(SEAM, foot, foot+inward*54, z)
        self.box(83, 241, 27, 26, z, 8, CREAM, CREAM_DARK, CREAM_RIB)
        middle = low+along*62+inward*31
        self.slab(MOSS, *middle, 6, 54, z)
        self.well(low+along*34+inward*31, 48, 50, z)
        self.slab("#d6ccba", *(low+along*5+inward*31), 8, 60, z)
        self.roofline(top, z)
        self.emit(self.canvas.flush_roof, z)

    def glaze(self, u, v, w, d, z):
        """Green glass between pale bars."""
        near_left, near_right, far_right, far_left = self.quad(u, v, w, d)
        for _ in range(26):
            p = near_left.lerp(near_right, self.rng.random()*.9).lerp(
                far_left.lerp(far_right, self.rng.random()*.9), self.rng.random()*.95)
            self.canvas.ink.fill(self.rng.choice((TEAL_LIGHT, TEAL_DARK)), (*self.canvas.point(*p, z), 2, 1))
        for k in range(5):
            self.line(TEAL_LIGHT, near_left.lerp(near_right, k/4), far_left.lerp(far_right, k/4), z)
        for k in range(6):
            self.line(TEAL_DARK if k % 5 else TEAL_LIGHT, near_left.lerp(far_left, k/5),
                      near_right.lerp(far_right, k/5), z)

    def well(self, middle, w, d, z):
        """The open plant deck by the end, crossed by slender beams."""
        self.slab(PIT, *middle, w, d, z)
        corners = self.quad(*middle, w, d)
        near_left, near_right, far_right, far_left = corners
        c, rng = self.canvas, self.rng
        c.face(SEAM, (*far_left, z), (*far_right, z), (far_right.x, far_right.y+6, z), (far_left.x, far_left.y+6, z))
        for _ in range(90):
            p = near_left.lerp(near_right, rng.random()).lerp(far_left.lerp(far_right, rng.random()),
                                                              rng.random()*.85)
            c.ink.fill(PIT_DARK, (*c.point(*p, z), rng.randint(1, 4), 1))
        along, inward = self.axes
        for a, b, rusty in ((-17, -8, 1), (-18, 4, 0), (-10, -14, 0), (-9, 8, 0), (3, -6, 0), (12, 9, 0)):
            self.unit(*(middle+along*a+inward*b), z, rusty)
        for k in range(1, 5):
            t = k/5
            a, b = near_left.lerp(near_right, t), far_left.lerp(far_right, t)
            self.line(PIT_DARK, a+(1, 2), b+(1, 2), z)
            self.line(BEAM, a, b, z, 2)
        self.line(BEAM, near_left, near_right, z, 2)
        self.line(BEAM, near_left, far_left, z, 2)

    def low_wing(self):
        """The slim gallery on the garden side, three storeys high."""
        ring = self.corners[0]
        return ring[2]+(-4, -4), ring[3]+(-4, 4), ring[4]+(0, 4), ring[5], ring[5]+(1.5, -24)

    def front(self, ring):
        rng = self.rng

        def street(width):
            bays = [(5+12*k, 9, False) for k in range(4)]
            bays.append((53, 18, True))
            rest = width-74
            bays += [(74+round(k*rest/5), round((k+1)*rest/5)-round(k*rest/5)-3, False) for k in range(5)]
            wall = _lattice(width, bays, rng)
            _porch(wall, 53, 18, rng)
            return wall

        self.stand(ring[14], ring[15], street, HEIGHT, .94)
        self.stand(ring[15], ring[16], lambda w: _lattice(w, [(1, max(1, w-4), False)], rng), HEIGHT, .88)
        self.stand(ring[16], ring[17], lambda w: _lattice(w, [(0, max(1, w-2), False)], rng), HEIGHT, .84)
        self.stand(ring[17], ring[18], lambda w: _lattice(
            w, [(x, 2, False) for x in range(1, w-2, 4)], rng), HEIGHT, .8)
        # The end walls, nearest first, with the gap between them.
        self.stand(ring[13], ring[14], lambda w: _gable(w, rng), HEIGHT)
        self.stand(ring[9], ring[10], lambda w: _gable(w, rng), HEIGHT)
        self.stand(ring[10], ring[11], lambda w: _gable(w, rng, gap=True), HEIGHT, .8)
        self.stand(ring[11], ring[12], lambda w: _gable(w, rng, gap=True), HEIGHT)

    def gallery(self, ring):
        """A lower roof terrace under open concrete beams."""
        c, rng = self.canvas, self.rng
        top = self.region(*self.low_wing())
        self.deck(top, STRIP, "#c9b596", ("#d6c4a7", "#b9a585"))
        self.turn(ring[2], ring[2]+(20, 2))
        along, inward = self.axes
        for k in range(7):
            spot = ring[3].lerp(ring[2], k/6.5)+(7, -2)
            self.line(SHADOW, spot-along*5+(0, 2), spot+along*5+(0, 2), STRIP)
            self.line(BEAM, spot-along*5, spot+along*5, STRIP, 2)
        self.roofline(top, STRIP)
        self.emit(c.flush_roof, STRIP)

        def wall(width):
            image = _tile(width, STRIP, rng)
            for floor in range(3):
                wide = max(2, width-5)
                image.fill(SLOT, (2, floor*STOREY+3, wide, 1))
                _panes(image, 2, floor*STOREY+5, wide, 4, rng)
            return _finish(image)
        self.stand(ring[3], ring[4], wall, STRIP)
        self.stand(ring[4], ring[5], lambda w: _finish(_tile(w, STRIP, rng)), STRIP, .86)


# -- 生命科學二館 -------------------------------------------------------------

class _Two(_Hall):
    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        ring, court = self.corners
        self.turn(ring[5], ring[6])
        self.split = ring[5].lerp(ring[6], TAIL)
        inward = self.axes[1]
        self.back = self.split+inward*73          # The tail's corner in the court.
        # The right-hand wing's front, level with the top of the ramp.
        self.shoulder = ring[11]
        self.inner = ring[11]-self.axes[0]*74.5
        self.forecourt(ring)
        self.roof(ring)                           # The highest roofs hide what lies behind.
        self.canopy(ring)
        self.walkway(ring)
        self.stand(self.split+(self.split-self.back)*.1, self.back, self.corner, HEIGHT, .86)
        self.garden(ring, court)
        self.podium(ring)
        self.walls(ring, court)
        return self.canvas.props

    def tall(self):
        """The six-storey wings: everything but the canopy and the podium."""
        ring = self.corners[0]
        along, inward = self.axes
        top = self.mask.copy()
        top.erase(self.polygon(self.split, self.back, self.inner, self.shoulder,
                               self.shoulder+along*20-inward*30, ring[10]+(20, 30), self.split-inward*30), (0, 0))
        top.erase(self.bay(), (0, 0))
        return top

    def bay(self):
        ring = self.corners[0]
        return self.region(ring[11], ring[12]+(6, 6), ring[13]+(6, -6), ring[14])

    # -- Beside the ramp

    def forecourt(self, ring):
        c = self.canvas
        self.board(ring[10].x-17, ring[10].y+3, "11 00 11")
        self.emit(c.flush_object, ring[10].x-17, ring[10].y+3)
        self.hedge(ring[4]-(57, 5), ring[4]-(3, 0), 2)
        self.emit(c.flush_wall, ring[3], ring[4])
        self.hedge(ring[5]+(3, 0), ring[6]-(60, 6), 2)
        self.emit(c.flush_wall, ring[5], ring[6])

    def canopy(self, ring):
        """The concrete canopy and the curved wall along its road side."""
        c, rng, z = self.canvas, self.rng, CANOPY
        top = self.bay()
        self.deck(top, z, "#b8b2a8", ("#c5bfb4", "#aaa499"))
        near, far = ring[11].lerp(ring[12], .5), ring[14].lerp(ring[13], .5)
        for t in (.25, .5, .75):                  # Shallow ribs across the slab.
            a, b = ring[11].lerp(ring[14], t), ring[12].lerp(ring[13], t)
            self.line("#938d83", a, b, z)
            self.line("#cbc6bb", a-(0, 1), b-(0, 1), z)
        self.roofline(top, z)
        # The curved wall bows in from the road between the two ends.
        previous = None
        for k in range(13):
            t = k/12
            spot = ring[12].lerp(ring[13], t)+(far-near).normalize().rotate(-90)*(2+20*t*(1-t))
            if previous:
                self.line(COPING_SHADE, previous+(0, 2), spot+(0, 2), z, 2)
                self.line(COPING, previous, spot, z, 3)
            previous = spot
        c.clip(top, z)
        self.emit(c.flush_roof, z)
        self.stand(ring[11], ring[12], lambda w: _portal(w, rng), CANOPY)
        self.stand(ring[12], ring[13], lambda w: _screen(w, rng), CANOPY, .86)

    # -- The garden

    def walkway(self, ring):
        """The cream roof from the right-hand wing to 一館, on slim posts."""
        c = self.canvas
        left, right = ring[7], ring[8]
        inward = self.axes[1]
        reach = (ring[7]-self.inner).dot(-inward)+1
        far_left, far_right = left+inward*reach, right+inward*reach
        c.face(WALK_ROOF, (*left, WALK), (*right, WALK), (*far_right, WALK), (*far_left, WALK))
        for k in range(1, round(reach/5)):
            t = k*5/reach
            self.line(WALK_RIB, left.lerp(far_left, t), right.lerp(far_right, t), WALK)
        self.line(COPING, left, far_left, WALK)
        self.line(CREAM_DARK, right, far_right, WALK)
        self.emit(c.flush_roof, WALK)
        self.stand(left, right, self.walk_end, WALK)
        # The open side, between the posts, in the roof's shade.
        for x in range(round(right.x), round(far_right.x)+1):
            t = (x-right.x)/max(1, far_right.x-right.x)
            y = right.y+(far_right.y-right.y)*t
            c.line("#6f6a5c", (x, y, PODIUM), (x, y, WALK-1))
        for k in range(9):
            foot = right.lerp(far_right, k/8)
            c.line(COPING, (*foot, PODIUM), (*foot, WALK-1))
        self.emit(c.flush_roof, PODIUM)

    @staticmethod
    def walk_end(width):
        wall = pygame.Surface((width, WALK), pygame.SRCALPHA)
        wall.fill(TILE)
        wall.fill(CREAM_DARK, (0, 0, width, 2))
        wall.fill(DOORWAY, (3, 4, max(1, width-6), WALK-PODIUM-4))
        wall.fill(TILE_MID, (0, WALK-PODIUM, width, 1))
        for y in range(WALK-PODIUM+3, WALK, 3):
            wall.fill(TILE_JOINT, (0, y, width, 1))
        return wall

    def garden(self, ring, court):
        c, rng, z = self.canvas, self.rng, PODIUM
        # The traced hole and the podium together, with the seam between them.
        ground = self.polygon(*ring).overlap_mask(self.polygon(
            (64, 66), (214, 80), (203, 200), (290, 200), (290, 302), (110, 302), (110, 205), (62, 205)), (0, 0))
        ground.erase(self.tall(), (0, 0))
        ground.erase(self.bay(), (0, 0))
        self.deck(ground, z, SAND, SAND_FLECKS)
        # Lawn below the trees, and a paved path from the court to the walkway.
        for u, v, w, h in ((162, 108, 54, 22), (112, 138, 40, 44), (166, 150, 46, 30), (160, 196, 52, 40),
                           (150, 250, 60, 46), (246, 248, 34, 78)):
            self.lawn(u, v, w, h)
        for a, b in (((120, 178), (190, 186)), ((190, 186), (207, 214)), ((134, 100), (128, 178))):
            self.line("#b0a996", a, b, z, 5)
            self.line("#cfc8b6", a, b, z, 3)
        along = self.axes[0]
        side, edge = court[1], court[1].lerp(court[2], .92)
        for k in range(12):                        # Beams along the right-hand wing.
            spot = side.lerp(edge, k/11)
            self.line("#a08c6e", spot-along*17+(0, 3), spot+(0, 3), z)
            c.line(TILE_MID, (*(spot-along*17), z), (*(spot-along*17), z+7))
            self.line(COPING, spot-along*18, spot, z+8, 2)
        self.line(TILE, side-along*17, edge-along*17, z+8)
        # Trees and palms, the far ones first.
        plants = [(self.tree, u, v, size) for u, v, size in (
            (146, 112, 19), (172, 116, 15), (112, 138, 17), (99, 152, 15), (162, 152, 18),
            (146, 198, 19), (174, 202, 16), (140, 250, 18), (166, 242, 17), (192, 254, 16))]
        for k in range(4):                         # The palms along the road side.
            spot = ring[11].lerp(ring[10], .2+k*.25)-(9+k % 2*6, 0)
            plants.append((self.palm, *spot, 9+k % 2*2))
        for k in range(5):
            plants.append((self.shrub, 238+rng.randrange(8), 216+k*15, rng.choice((6, 7, 8))))
        for draw, u, v, size in sorted(plants, key=lambda plant: plant[2]):
            draw(u, v, size, z)
        # White beams over the planting beside the walkway.
        for k in range(6):
            spot = ring[9].lerp(ring[9]+self.axes[1]*76, (k+.6)/6)+(3, 0)
            self.line(TILE_MID, spot+(0, 1), spot+along*13+(0, 1), z+9)
            self.line(COPING, spot, spot+along*13, z+9)
        c.clip(self.grown(ground, z), 0)
        # The parapet and its steel rail, along the front and the road.
        for a, b in ((self.split, ring[6]), (ring[9], ring[10])):
            self.line(COPING, a-(0, 1), b-(0, 1), z+2, 3)
            self.rail(a-(0, 2), b-(0, 2), z+2)
        a, b = ring[10]-(2, 1), ring[11]-(2, 0)
        self.line(COPING, a, b, z+2, 3)
        self.rail(a, b, z+2, step=6)
        self.emit(c.flush_roof, z)

    def grown(self, ground, z):
        """The garden and the air above it, as far as a tree may reach."""
        tall = pygame.Mask(ground.get_size())
        for up in range(0, 34, 2):
            tall.draw(ground, (0, -up))
        raised = pygame.Mask((ground.get_size()[0], ground.get_size()[1]))
        raised.draw(tall, (0, -z))
        return raised

    def lawn(self, u, v, w, h):
        c, rng = self.canvas, self.rng
        for _ in range(w*h//5):
            x, y = rng.gauss(0, w/5), rng.gauss(0, h/5)
            c.ink.fill(rng.choice(LAWN), (*c.point(u+x, v+y, PODIUM), rng.randint(2, 4), 1))

    def tree(self, u, v, size, z):
        """One of the campus's own broadleaf trees, rooted in the garden."""
        x, y = self.canvas.point(u, v, z)
        pygame.draw.ellipse(self.canvas.ink, EARTH, (x-size//2-2, y-3, size+4, 7))
        sprite = tree_prop(0, 0, "樹木", seed_for(("life-science", u, v)), size)
        self.canvas.ink.blit(sprite.image, sprite.rect.move(x, y))

    def palm(self, u, v, tall, z):
        ink = self.canvas.ink
        x, y = self.canvas.point(u, v, z)
        ink.fill(EARTH, (x-2, y, 6, 2))
        ink.fill(PALM_BARK, (x, y-tall, 2, tall))
        ink.fill(tone(PALM_BARK, .75), (x+1, y-tall, 1, tall))
        for dx, dy, color in ((-7, 3, 1), (8, 3, 1), (-4, 5, 1), (5, 5, 1), (-8, -1, 0), (9, -1, 0),
                              (-5, -5, 0), (6, -5, 0), (0, -7, 2), (3, -6, 2), (-3, -6, 2)):
            bend = (x+dx*2//3, y-tall+min(dy, 0)-2)
            pygame.draw.lines(ink, PALM[color], False, ((x, y-tall), bend, (x+dx, y-tall+dy)))
        ink.fill(PALM[2], (x, y-tall-2, 2, 2))

    def podium(self, ring):
        rng = self.rng
        height = PODIUM+2
        self.stand(self.split, ring[6], lambda w: _podium(w, rng), height)
        self.stand(ring[9]-(1, 0), ring[10], lambda w: _podium(w, rng), height)
        self.stand(ring[10], ring[11], lambda w: _podium(w, rng), height, .86)

    # -- The wings

    def roof(self, ring):
        c, rng = self.canvas, self.rng
        self.towers()
        top, z = self.tall(), HEIGHT
        self.deck(top, z, DECK_TWO, DECK_TWO_FLECKS)
        for _ in range(260):                       # Weathered patches on the concrete.
            x, y = rng.choice(((36, 90), (45, 200), (160, 45), (240, 110), (240, 175), (90, 235)))
            u, v = rng.gauss(x, 16), rng.gauss(y, 14)
            c.ink.fill(rng.choice(("#a39e91", "#bdb6a6", "#aaa497")), (*c.point(u, v, z), rng.randint(3, 8), 1))
        for a, b in (((52, 8), (34, 185)), ((86, 62), (238, 76)), ((215, 32), (203, 78)), ((30, 112), (76, 116)),
                     ((24, 180), (70, 184)), ((206, 164), (272, 170)), ((66, 212), (62, 262))):
            self.line(SEAM, a, b, z)
        self.slab(PIT, 73, 132, 13, 28, z)         # Light shafts beside the court.
        self.slab(PIT_DARK, 73, 135, 11, 20, z)
        self.slab(PIT, 204, 74, 11, 20, z)
        self.slab(PIT_DARK, 204, 76, 9, 13, z)
        # Chillers in ranks, as they stand on the orthophoto.
        for row in range(3):
            for k in range(8):
                self.unit(124+k*9, 24+row*8+k*.8, z, (row, k) in ((1, 5), (1, 6), (0, 2)))
        for u, v, rusty in ((36, 28, 0), (45, 29, 1), (36, 36, 0), (35, 76, 0), (43, 78, 1), (34, 86, 0),
                            (42, 98, 0), (33, 106, 0), (41, 108, 0), (30, 158, 0), (38, 160, 1), (29, 168, 0),
                            (234, 48, 0), (242, 50, 1), (238, 57, 0), (244, 102, 0), (252, 104, 1), (243, 110, 1),
                            (251, 112, 0), (242, 176, 0), (250, 178, 1), (241, 185, 0), (249, 187, 0),
                            (84, 226, 0), (92, 228, 0), (88, 236, 1), (108, 226, 0)):
            self.unit(u, v, z, bool(rusty))
        self.pipes(z, (56, 20), (50, 70), (46, 112))
        self.pipes(z, (124, 47), (190, 53), (196, 24))
        self.pipes(z, (232, 92), (228, 124))
        self.drum(178, 60, 9, z)
        self.drum(26, 60, 8, z)
        self.drum(104, 250, 8, z)
        self.box(22, 104, 13, 15, z, 6, "#f4f3ee", TILE_DARK)
        self.box(225, 190, 9, 12, z, 4)
        self.roofline(top, z)
        self.emit(c.flush_roof, z)

    def towers(self):
        """Three stair towers with dark decks above the other roofs."""
        c, rng = self.canvas, self.rng
        top = HEIGHT+RISE
        for u, v, w, d in ((45, 206, 38, 34), (242, 142, 48, 24), (108, 30, 22, 42)):
            corners = self.quad(u, v, w, d)
            self.slab(COPING, u, v, w, d, top)
            self.slab(TOWER_DECK, u, v, w-5, d-5, top)
            for _ in range(w*d//22):
                a, b = rng.uniform(-.5, .5)*(w-9), rng.uniform(-.5, .5)*(d-9)
                spot = pygame.Vector2(u, v)+self.axes[0]*a+self.axes[1]*b
                c.ink.fill(rng.choice(TOWER_FLECKS), (*c.point(*spot, top), rng.randint(2, 4), 1))
            self.drum(u+w*.2, v-d*.15, 6, top, 3)
            self.rail(corners[3], corners[2], top)
            self.emit(c.flush_roof, top)

            def wall(width):
                image = _tile(width, top, rng)
                for x in range(4, width-6, 11):
                    image.fill(WINDOW, (x, 4, 5, 3))
                    image.fill(TILE_MID, (x, 7, 5, 1))
                return _finish(image)
            # Only the part above the main roof shows; the deck covers the rest.
            self.canvas.sheet(shade(_lapped(wall(c.span(corners[0], corners[1]))), .95),
                              corners[0], corners[1], top+LAP)
            self.trim(corners[0], corners[1], RISE+LAP)
            self.emit(c.flush_wall, corners[0], corners[1])

    def trim(self, a, b, keep):
        """Keep only the top ``keep`` rows of a wall that stands on a roof."""
        ink = self.canvas.ink
        bounds = ink.get_bounding_rect()
        for x in range(bounds.left, bounds.right):
            column = ink.subsurface((x, bounds.top, 1, bounds.h)).get_bounding_rect()
            ink.fill((0, 0, 0, 0), (x, bounds.top+column.top+keep, 1, bounds.h))

    def walls(self, ring, court):
        rng = self.rng
        # The left-hand wing's front, in two steps.
        self.stand(ring[5], self.split, lambda w: _bays(w, rng, blank=4), HEIGHT)
        self.stand(ring[3], ring[4], lambda w: _bays(w, rng, stair=w-12, first=2), HEIGHT, .98)
        self.stand(ring[1], ring[2], lambda w: _bays(w, rng), HEIGHT, .96)
        # The right-hand wing turns a blank wall to the garden.
        self.stand(self.inner, self.shoulder, self.blind, HEIGHT)
        self.stand(ring[11]+(ring[11]-ring[14])*.2, ring[14], lambda w: _flank(w, rng), HEIGHT, .84)
        self.stand(ring[14], ring[15], lambda w: _flank(w, rng), HEIGHT, .84)
        self.stand(ring[16], ring[17], lambda w: _flank(w, rng), HEIGHT, .84)
        # Around the court.
        self.stand(court[3], court[0], lambda w: _flank(w, rng), HEIGHT, .84)
        self.stand(court[0], court[1], lambda w: _bays(w, rng, stair=w//2-4), HEIGHT, .95)

    def corner(self, width):
        """The left-hand wing's garden side, down to the garden's level."""
        wall = _flank(width, self.rng)
        wall.fill((0, 0, 0, 0), (0, HEIGHT-PODIUM+10, width, PODIUM))
        return wall

    def blind(self, width):
        """Plain tile with joints, a downpipe and the door to the walkway."""
        rng = self.rng
        wall = _tile(width, HEIGHT, rng)
        for floor in range(1, 6):
            wall.fill(TILE_JOINT, (0, COPE+floor*STOREY, width, 1))
        for _ in range(9):
            wall.fill(STAIN, (rng.randrange(width), 3, 1, rng.randrange(4, 18)))
        for floor in range(4):                     # One column of small windows.
            y = COPE+floor*STOREY+4
            wall.fill(WINDOW, (6, y, 6, 4))
            wall.fill(rng.choice(PANES), (7, y+1, 4, 2))
            wall.fill(TILE_MID, (6, y+4, 6, 1))
        wall.fill(TILE_DARK, (width-8, 3, 1, HEIGHT-3))
        return _finish(wall)
