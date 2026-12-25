"""南校區變電站: a one-storey gabled shed of grey render beside 清華實驗室.

Photographs: the campus map's own picture of the gable,
https://campusmap.cc.nthu.edu.tw/tour/springO4.jpg
the long side and the campus gable behind the bicycle racks, second photo at
https://attractions.site.nthu.edu.tw/p/16-1515-187058.php?Lang=en
and the roof and the far gable in the architects' aerial view of 清華實驗室,
https://www.twarchitect.org.tw/works/清華大學清華實驗室/
The roof was covered with pale green ribbed sheets after the first picture, and
the NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2) shows rust on its left slope.

map.svg turns the campus so that the gable towards the campus road faces the
viewer, with the long south-east side as a sliver to its left. Both gables are
alike: grey render over a beige dado, piers at the corners, a red steel door
below a thin concrete hood, and three lozenge vents under the ridge.

Plan x runs along the front gable and d runs back below the ridge.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, shade, tone


EAVE = 18
RIDGE = 27
DADO = 7              # The beige band at the foot of every wall.
PIER = 4
VERGE = 2             # The roof reaches past the gable, but not past the long sides.
DOOR = (21, 33)       # Stations along the gable, a little left of the middle.
DOOR_TOP = 14
RIB = 4               # Spacing of the ribs in the roof sheets.

# Near-left, near-right, far-right and far-left, from building_art._rings.
OUTLINE = ((7.3, 99.3), (61.7, 95.4), (53.9, .3), (.9, 4.5))

RENDER = "#959b98"
RENDER_LIGHT = "#a6aba6"
RENDER_DARK = "#7f8583"
PIER_GREY = "#8a908e"
PIER_LIGHT = "#adb1ac"
JOINT = "#858b89"
BEIGE = "#cfc1a8"
BEIGE_DARK = "#b9ab92"
STAIN = "#a89c88"
FOOT = "#77746c"
HOOD = "#c7c8c1"
HOOD_SHADE = "#5f6463"
RED = "#9c2a3c"
RED_LIGHT = "#b83d4d"
RED_DARK = "#6f1b2a"
NOTICE = "#ecebe2"
VENT = "#4d5352"
AC = "#eef0ea"
AC_SHADE = "#a7aba5"
AC_FAN = "#555d5e"
CONDUIT = "#c6c8c1"

ROOF = "#b4c2a2"
ROOF_LIGHT = "#c6d2b4"
ROOF_DARK = "#9aa98a"
ROOF_SHADE = "#a3b193"
SHADE_LIGHT = "#b0bda0"
SHADE_DARK = "#8b9a7d"
RUSTS = ("#b9ad8c", "#b5a080", "#bfb693")
CAP = "#d5dec6"
CAP_SHADE = "#78866d"
TRIM = "#6f8071"
TRIM_LIGHT = "#8fa08d"

CONCRETE = "#bebcb2"
CONCRETE_LIGHT = "#d2d0c6"
CONCRETE_DARK = "#8d8b82"
GRASSES = ("#6f8f45", "#86a457", "#567538")


def south_substation_props(shape, rings):
    """Build 南校區變電站 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = []
    for corner in OUTLINE:
        point = min(rings[0], key=lambda p: p.distance_to(corner))
        if point.distance_to(corner) > 1.5:
            return []
        corners.append(point)
    return _Substation(shape, corners).build()


# -- Elevations -------------------------------------------------------------

def _render(width, height, rng):
    """Painted render with faint formwork joints over the beige dado."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(RENDER)
    for y in range(height-DADO-6, 0, -6):
        wall.fill(JOINT, (0, y, width, 1))
    for _ in range(width*height//26):
        wall.fill(rng.choice((RENDER_LIGHT, RENDER_DARK, RENDER)),
                  (rng.randrange(width), rng.randrange(height), rng.choice((1, 2)), 1))
    wall.fill(BEIGE, (0, height-DADO, width, DADO))
    wall.fill(BEIGE_DARK, (0, height-DADO, width, 1))
    for _ in range(width//5):
        wall.fill(STAIN, (rng.randrange(width), height-rng.choice((2, 2, 3)), rng.choice((1, 2)), 1))
    wall.fill(FOOT, (0, height-1, width, 1))
    return wall


def _conditioner(wall, x, y):
    """A window unit on its bracket."""
    wall.fill(AC, (x, y, 6, 4))
    wall.fill(AC_SHADE, (x, y+3, 6, 1))
    wall.fill(AC_FAN, (x+1, y+1, 2, 2))
    wall.fill(AC_SHADE, (x+4, y+1, 1, 2))
    wall.fill(RENDER_DARK, (x, y+4, 6, 1))


def _gable(width, rng):
    """The front, cut to the slope of its roof."""
    wall = _render(width, RIDGE, rng)
    top = RIDGE-EAVE
    # The raking beam under the roof stands proud and throws a thin shade.
    for x in range(width):
        y = round(top*abs(x+.5-width/2)/(width/2))
        wall.fill((0, 0, 0, 0), (x, 0, 1, y))
        wall.fill(PIER_LIGHT, (x, y, 1, 2))
        wall.fill(RENDER_DARK, (x, y+2, 1, 1))
    for x in (0, width-PIER):                     # Piers stop at the beam.
        wall.fill(PIER_GREY, (x, top+3, PIER, EAVE-4))
        wall.fill(PIER_LIGHT, (x, top+3, 1, EAVE-4))
        wall.fill(RENDER_DARK, (x+PIER-1, top+3, 1, EAVE-4))
    # Three lozenges, the middle one higher.
    middle = (DOOR[0]+DOOR[1])//2
    for x, y in ((middle-5, 8), (middle, 6), (middle+5, 8)):
        wall.fill(VENT, (x-1, y, 3, 1))
        wall.fill(VENT, (x, y-1, 1, 3))
    left, right = DOOR
    door = RIDGE-DOOR_TOP
    wall.fill(HOOD, (left-4, door-3, right-left+8, 2))
    wall.fill(HOOD_SHADE, (left-4, door-1, right-left+8, 1))
    wall.fill(RED, (left, door, right-left, DOOR_TOP-1))
    wall.fill(RED_DARK, (left, door, right-left, 1))
    wall.fill(RED_LIGHT, (left+1, door+2, 4, DOOR_TOP-4))
    wall.fill(RED_LIGHT, ((left+right)//2+1, door+2, 4, DOOR_TOP-4))
    wall.fill(RED_DARK, ((left+right)//2, door, 1, DOOR_TOP-1))
    wall.fill(NOTICE, (left+2, door+4, 2, 2))
    wall.fill(NOTICE, (right-4, door+4, 2, 1))
    wall.fill(CONDUIT, (right+5, door-2, 1, DOOR_TOP))
    wall.fill(NOTICE, (right+7, door+3, 3, 3))    # The meter beside the door.
    _conditioner(wall, 7, top+4)
    _conditioner(wall, width-13, top+4)
    return wall


def _side(width, rng):
    """The long side seen edge-on, a few columns from pier to pier."""
    wall = _render(width, EAVE, rng)
    for x in range(0, width, 3):
        wall.fill(PIER_GREY, (x, 0, 1, EAVE))
    return wall


# -- The building -----------------------------------------------------------

class _Substation:
    def __init__(self, shape, corners):
        self.rng = Random(seed_for((shape.id, "south-substation")))
        self.canvas = PlanCanvas(shape, corners, headroom=RIDGE+8, margin=12)
        self.cover = pygame.Mask(self.canvas.ink.get_size())

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.doorstep()
        self.roof()
        self.walls()
        return self.canvas.props

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def doorstep(self):
        """A concrete landing before the door, with grass along the dado."""
        c, rng = self.canvas, self.rng
        a, b = DOOR[0]-4, DOOR[1]+4
        for d, z in ((-5, 1), (-3, 2)):
            c.face(CONCRETE_LIGHT, (a, d, z), (b, d, z), (b, 1, z), (a, 1, z))
            c.line(CONCRETE_DARK, (a, d, 0), (b, d, 0))
        c.line(CONCRETE, (a, -4, 1), (b, -4, 1))
        self.emit(c.flush_wall, (0, 0), (c.width, 0))
        for x0, x1 in ((1, a-1), (b+1, round(c.width)-1)):
            for x in range(x0, x1):
                u, v = c.point(x, -1)
                c.ink.fill(rng.choice(GRASSES), (u, v-rng.choice((0, 1, 1, 2)), 1, 2))
        self.emit(c.flush_wall, (0, 0), (c.width, 0))

    def walls(self):
        c, rng = self.canvas, self.rng
        width = c.span((0, 0), (c.width, 0))
        c.sheet(_gable(width, rng), (0, 0), (c.width, 0), RIDGE)
        self.emit(c.flush_wall, (0, 0), (c.width, 0))
        width = c.span((0, c.length), (0, 0))
        c.sheet(shade(_side(width, rng), .93), (0, c.length), (0, 0), EAVE)
        self.emit(c.flush_wall, (0, c.length), (0, 0))

    def rise(self, x):
        """Height of the roof above plan station ``x``."""
        middle = self.canvas.width/2
        return RIDGE+1-(RIDGE-EAVE)*abs(x-middle)/middle

    def roof(self):
        """Two slopes of ribbed sheet that meet under a ridge cap."""
        c, rng = self.canvas, self.rng
        middle, front, back = c.width/2, -VERGE, c.length+1
        left, right = 0, c.width

        def slope(x0, x1, base, light, dark):
            c.face(base, *((x, d, self.rise(x)) for x, d in
                           ((x0, front), (x1, front), (x1, back), (x0, back))))
            for k, d in enumerate(range(front+RIB, round(back), RIB)):
                c.line(dark, (x0, d, self.rise(x0)), (x1, d, self.rise(x1)))
                if k % 3 == 0:
                    c.line(light, (x0, d+1, self.rise(x0)), (x1, d+1, self.rise(x1)))
            # Sheets lap once on the way down.
            x = (x0+x1)/2
            c.line(dark, (x, front, self.rise(x)), (x, back, self.rise(x)))

        slope(left, middle, ROOF, ROOF_LIGHT, ROOF_DARK)
        slope(middle, right, ROOF_SHADE, SHADE_LIGHT, SHADE_DARK)
        # Rust runs down the left slope from the laps.
        for _ in range(70):
            x, d = rng.uniform(left+1, middle-3), rng.uniform(front+2, back-2)
            u, v = c.point(x, d, self.rise(x))
            c.ink.fill(rng.choice(RUSTS), (u, v, rng.choice((1, 2, 3)), 1))
        for _ in range(40):
            x, d = rng.uniform(middle+2, right-2), rng.uniform(front+2, back-2)
            u, v = c.point(x, d, self.rise(x))
            c.ink.fill(rng.choice((SHADE_LIGHT, ROOF)), (u, v, 2, 1))
        top = self.rise(middle)
        c.line(CAP_SHADE, (middle+2, front, top-1), (middle+2, back, top-1))
        c.line(CAP, (middle, front, top), (middle, back, top), 2)
        # Dark green trim around the sheets, deepest along the near verge.
        for x in (left, right):
            c.line(TRIM_LIGHT if x == left else TRIM, (x, front, self.rise(x)), (x, back, self.rise(x)))
        for a, b in ((left, middle), (middle, right)):
            c.line(TRIM_LIGHT, (a, back, self.rise(a)), (b, back, self.rise(b)))
            for drop, color in ((1, tone(TRIM, .75)), (0, TRIM)):
                c.line(color, (a, front, self.rise(a)-drop), (b, front, self.rise(b)-drop))
        self.emit(c.flush_roof, EAVE+3)
