"""文齋: a five-storey slab of white mosaic tile, its windows set in a deep grid.

NTHU Student Housing exterior photos IMG_3021 and IMG_3023, the ramp in
IMG_3019, and the corridor and bathroom in IMG_2967 and IMG_2995:
https://sthousing.site.nthu.edu.tw/p/406-1254-13728,r1577.php?Lang=zh-tw
The roof follows the Google Maps satellite image.

The long real-east front, from south to north:
- A blank tiled end, then seven window bays. White piers and beams frame each
  opening; the dark window stands far back over a sill, with a recessed panel
  below it. Every other bay carries an air conditioner and its conduit. The
  ground-floor windows are taller, behind black grilles.
- The entrance: a porch two storeys high with a coffered soffit and a dark
  curtain wall, below three ribbon windows. Steps and a ramp with steel rails
  climb to the doors, past the green gas pipes and their meters.
- A wide blank wall, then the north wing. The ground there is a storey higher,
  held by a cobbled retaining wall in a concrete frame with a wine-red fence,
  so only four storeys show.

No picture shows the north end. Its slot and the stair tower at the south end
are in the traced outline; the bathroom windows are placed from the interior
photos. The great araucaria before the north wing is left to the map's trees.

map.svg turns the campus so that the real east front faces the lower left and
the real north end faces the lower right. Plan x runs north along the front,
d runs west into the building.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


STOREY = 12
UPPER = 4             # Storeys above the taller ground floor.
GROUND = 16
PARAPET = 7
HEIGHT = PARAPET+UPPER*STOREY+GROUND
LAP = 2               # Spare rows of wall that tuck under the roof's edge.
TOWER = 11            # The south stair tower's rise above the main roof.

# Columns of the front elevation, one per screen pixel along the long wall.
FRONT = 161
BAY = 6               # Two columns of pier, the shaded reveal, three of glass.
SOUTH_BAYS = tuple(11+BAY*k for k in range(7))
NORTH_BAYS = tuple(95+BAY*k for k in range(10))
PORCH = (59, 81)
PORCH_TOP = PARAPET+3*STOREY
PORCH_DEPTH = 5
FLOOR = 3             # The lobby floor above the paving.
BED = (92, 161)       # The raised ground before the north wing.
BED_HEIGHT = GROUND-1
BED_DEPTH = 5

# Traced corners from building_art._rings, as plan corners and landmarks.
OUTLINE = ((1.9, 46.6), (163.1, 237.5), (215.1, 190.9), (53.8, .6))
SLOT = ((186.1, 217.0), (177.9, 207.8), (185.0, 201.1), (193.9, 210.3))
STAIR = ((38.6, 28.2), (24.1, 11.3), (34.4, 1.7), (41.5, 10.5))

TILE = "#e3e3dc"
TILE_LIGHT = "#f5f5ef"
JOINT = "#d9d9d1"
STAIN = "#cbcac0"
REVEAL = "#94948b"
SOFFIT = "#77776f"
SLOT_PANEL = "#bdb7a4"
SLOT_SHADE = "#8f8a7b"
GLASS = "#323a3f"
GLASS_DARK = "#20262a"
GLASS_LIGHT = "#6d7d85"
FRAME = "#14181a"
GRILLE = "#586064"
CURTAINS = ("#8d8580", "#a39a90", "#7b6f6c", "#9c8577", "#6d737a", "#8a5a41")
AC = "#f6f6f1"
AC_SHADE = "#b0b2ac"
FAN = "#59636a"
CONDUIT = "#b3b7b6"
LOBBY = "#3b3735"
LOBBY_SKY = "#46525a"
LOBBY_LIGHT = "#6b7c84"
MULLION = "#141516"
COFFER = "#cfccc0"
GAS = "#3c8a78"
METER = "#c9cfce"
STEEL = "#b9c0c2"
STEEL_DARK = "#7c8587"
STEP = "#d9d5c8"
STEP_LIGHT = "#ebe8dc"
STEP_SHADE = "#a9a497"
RAMP = "#a7a295"
RAMP_DARK = "#86817a"
COBBLE_BED = "#5d574d"
COBBLES = ("#8d8674", "#a79d86", "#736c5e", "#beb59c")
CONCRETE = "#a9aaa4"
CONCRETE_LIGHT = "#c8c9c2"
FENCE = "#6f2a30"
FENCE_LIGHT = "#8f3f42"
FENCE_DARK = "#4a1d23"
BIN = "#2f9a63"
BIN_LID = "#63c08c"
BIN_DARK = "#1f6b45"
SIGN = "#2f6db5"

ROOF = "#a29d91"
ROOF_PALE = "#cbc7ba"
ROOF_DARK = "#8b867b"
COPING = "#f4f4ee"
SOLAR = "#2b3d59"
SOLAR_LINE = "#4e6686"


def wen_dorm_props(shape, rings, mask):
    """Build 文齋 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1:
        return []
    found = []
    for corner in OUTLINE+SLOT+STAIR:
        point = min(rings[0], key=lambda p: p.distance_to(corner))
        if point.distance_to(corner) > 2.5:
            return []
        found.append(point)
    return _Dorm(shape, found, mask).build()


def _storey_top(floor):
    """Row of the soffit over ``floor``; floor 0 is the ground floor."""
    return PARAPET+(UPPER-floor)*STOREY


def _tiles(image, rect, rng):
    """White mosaic tile: faint courses, odd bright tiles and rain streaks."""
    rect = pygame.Rect(rect)
    image.fill(TILE, rect)
    for y in range(rect.top, rect.bottom):
        if y % 3 == 2:
            image.fill(JOINT, (rect.x, y, rect.w, 1))
    for _ in range(rect.w*rect.h//45):
        x, y = rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom)
        image.fill(rng.choice((TILE_LIGHT, TILE_LIGHT, JOINT)), (x, y, 1, 1))
    for _ in range(rect.w//9):
        x = rng.randrange(rect.left, rect.right)
        image.fill(STAIN, (x, rect.top, 1, min(rect.h, rng.randint(4, 12))))


def _unit(image, x, y):
    """An outdoor air conditioner, its round fan set in a white case."""
    image.fill(AC, (x, y, 3, 3))
    image.set_at((x+1, y+1), pygame.Color(FAN))
    image.fill(AC_SHADE, (x, y+3, 3, 1))


def _glazing(image, x, y, width, height, rng):
    """A dark window in a black frame, curtains half drawn behind it."""
    image.fill(GLASS, (x, y, width, height))
    image.fill(GLASS_DARK, (x, y, width, 1))
    for _ in range(rng.choice((0, 1, 1))):
        image.fill(rng.choice(CURTAINS), (rng.randrange(x, x+width), y+2, 1, height-2))
    if rng.random() < .6:
        image.fill(GLASS_LIGHT, (x+rng.randrange(width), y+1, 1, 2))


def _bay(image, x, floor, unit, rng):
    """One opening of the grid: reveal, window, sill and recessed panel."""
    top = _storey_top(floor)
    glass = 9 if floor == 0 else 5
    image.fill(SOFFIT, (x+2, top, 4, 1))
    image.fill(REVEAL, (x+2, top+1, 1, glass))
    _glazing(image, x+3, top+1, 3, glass, rng)
    if floor == 0:
        for y in range(top+3, top+glass, 3):
            image.fill(GRILLE, (x+3, y, 3, 1))
    sill = top+1+glass
    image.fill(TILE_LIGHT, (x+2, sill, 4, 1))
    image.fill(SLOT_SHADE, (x+2, sill+1, 4, 1))
    image.fill(SLOT_PANEL, (x+3, sill+2, 3, 1))
    image.fill(SLOT_SHADE, (x+2, sill+2, 1, 1))
    if unit:
        _unit(image, x+3, sill-3)


def _ribbon(image, floor, rng):
    """A wide window over the entrance with two air conditioners."""
    x0, x1 = PORCH
    top, width = _storey_top(floor), x1-x0
    image.fill(SOFFIT, (x0, top, width, 1))
    image.fill(REVEAL, (x0, top+1, 2, 5))
    _glazing(image, x0+2, top+1, width-2, 5, rng)
    for x in range(x0+4, x1-1, 3):
        if rng.random() < .5:
            image.fill(rng.choice(CURTAINS), (x, top+3, 2, 3))
        image.fill(FRAME, (x+2, top+1, 1, 5))
    image.fill(TILE_LIGHT, (x0, top+6, width, 1))
    image.fill(SLOT_PANEL, (x0+1, top+7, width-1, 1))
    image.fill(SLOT_SHADE, (x0, top+8, width, 1))
    for x in (x0+3, x0+12):
        _unit(image, x, top+3)


def _front(rng):
    """The whole front elevation, open where the porch goes in."""
    wall = pygame.Surface((FRONT, HEIGHT), pygame.SRCALPHA)
    _tiles(wall, (0, 0, FRONT, HEIGHT), rng)
    for bays in (SOUTH_BAYS, NORTH_BAYS):
        for k, x in enumerate(bays):
            # Sunlight catches the south-west arris of every pier.
            wall.fill(TILE_LIGHT, (x, PARAPET, 1, HEIGHT-PARAPET-4))
            # Raised ground buries the north wing's lowest storey.
            for floor in range(0 if bays is SOUTH_BAYS else 1, UPPER+1):
                unit = k < 4 if floor == 0 else k % 2 == 0 and rng.random() < .94
                _bay(wall, x, floor, unit, rng)
            if k % 2:
                wall.fill(CONDUIT, (x+1, PARAPET+4, 1, HEIGHT-PARAPET-8))
    for floor in (4, 3, 2):
        _ribbon(wall, floor, rng)
    x0, x1 = PORCH
    wall.fill(CONDUIT, (x1+1, PORCH_TOP+13, 7, 1))
    wall.fill("#7b5f42", (x1+3, HEIGHT-10, 2, 1))     # A small bronze plaque.
    # Parapet coping above, the green water main and a damp foot below.
    wall.fill(TILE_LIGHT, (0, 0, FRONT, 2))
    wall.fill(GAS, (3, HEIGHT-3, x0-5, 1))
    wall.fill(STAIN, (0, HEIGHT-2, FRONT, 1))
    wall.fill("#9a988c", (0, HEIGHT-1, FRONT, 1))
    wall.fill((0, 0, 0, 0), (x0, PORCH_TOP, x1-x0, HEIGHT-PORCH_TOP))
    # The coffers of the porch soffit, seen edge on beneath the beam.
    wall.fill(SOFFIT, (x0, PORCH_TOP, x1-x0, 3))
    for x in range(x0+1, x1, 4):
        wall.fill(COFFER, (x, PORCH_TOP, 1, 3))
    wall.fill(COFFER, (x0, PORCH_TOP, x1-x0, 1))
    return _lapped(wall)


def _lapped(wall):
    """Repeat the coping above the wall so no gap opens under the roof."""
    image = pygame.Surface((wall.get_width(), wall.get_height()+LAP), pygame.SRCALPHA)
    image.fill(TILE_LIGHT, (0, 0, wall.get_width(), LAP))
    image.blit(wall, (0, LAP))
    return image


def _lobby(width, rng):
    """The porch's dark curtain wall, six panes by four, with its doors."""
    height = HEIGHT-PORCH_TOP-FLOOR
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(LOBBY)
    # The sky and the garden reflect in the upper panes.
    wall.fill(LOBBY_SKY, (0, 0, width, height-9))
    for x in range(width):
        for y in range(height-9):
            if (x+y) % 9 < 2:
                wall.set_at((x, y), pygame.Color(LOBBY_LIGHT))
    for _ in range(9):
        wall.fill("#51614c", (rng.randrange(width), rng.randrange(height-14, height-10), 2, 1))
    for x in range(3, width, 4):
        wall.fill(MULLION, (x, 0, 1, height))
    for y in (5, 11, height-9):
        wall.fill(MULLION, (0, y, width, 1))
    # Glass doors fill the two middle panes, a notice on each side of them.
    wall.fill("#7d6a55", (8, height-8, 6, 8))
    wall.fill(MULLION, (11, height-8, 1, 8))
    wall.fill(STEEL, (10, height-5, 1, 2))
    wall.fill("#eef0ea", (6, height-7, 1, 3))
    wall.fill("#eef0ea", (13, height-7, 1, 2))
    return wall


def _end(width, rng, windows):
    """A blank tiled end, with black-framed bathroom windows if ``windows``."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(TILE_LIGHT, (0, 0, width, 2))
    wall.fill(TILE_LIGHT, (0, 0, 1, HEIGHT))
    for floor in range(UPPER+1) if windows else ():
        top, x = _storey_top(floor), width//2-2
        wall.fill(SOFFIT, (x-1, top+1, 6, 1))
        wall.fill(FRAME, (x-1, top+2, 6, 5))
        _glazing(wall, x, top+3, 4, 3, rng)
        wall.fill(FRAME, (x+2, top+2, 1, 5))
        wall.fill(TILE_LIGHT, (x-1, top+7, 6, 1))
    wall.fill(CONDUIT, (width-3, 3, 1, HEIGHT-4))
    wall.fill("#9a988c", (0, HEIGHT-1, width, 1))
    return _lapped(wall)


class _Dorm:
    def __init__(self, shape, corners, mask):
        self.mask = mask
        self.canvas = PlanCanvas(shape, corners[:4], headroom=HEIGHT+TOWER+10)
        self.rng = Random(seed_for((shape.id, "wen-dorm")))
        self.front, self.depth = self.canvas.width, self.canvas.length
        near = corners[0]
        along = (corners[1]-near).normalize()
        inward = (corners[3]-near).normalize()

        def plan(p):
            return (p-near).dot(along), (p-near).dot(inward)

        self.slot = [plan(p) for p in corners[4:8]]
        self.stair = [plan(p) for p in corners[8:12]]

    def column(self, x):
        """Plan distance along the front of an elevation column."""
        return x*self.front/FRONT

    def build(self):
        self.porch()
        self.walls()
        self.ends()
        self.roof()
        self.fixtures()
        return self.canvas.props

    # -- Elevations ---------------------------------------------------------

    def porch(self):
        """The recess behind the front wall: floor, south reveal and lobby."""
        c = self.canvas
        x0, x1 = (self.column(x) for x in PORCH)
        back, top = PORCH_DEPTH, HEIGHT-PORCH_TOP
        c.face(STEP, (x0, 0, FLOOR), (x1, 0, FLOOR), (x1, back, FLOOR), (x0, back, FLOOR))
        start, end = (x0, back), (x1, back)
        c.sheet(_lobby(c.span(start, end), self.rng), start, end, top)
        # A red bin and a carton stand inside the glass on the right.
        u, v = c.point(x0+(x1-x0)*.6, back, FLOOR)
        c.ink.fill("#c23a32", (u, v-4, 2, 4))
        c.ink.fill("#e0675a", (u, v-4, 2, 1))
        c.face(tone(TILE, .8), (x0, 0, FLOOR), (x0, back, FLOOR), (x0, back, top), (x0, 0, top))
        c.line(tone(TILE, .62), (x0, back, FLOOR), (x0, back, top))

    def walls(self):
        c = self.canvas
        c.sheet(_front(self.rng), (0, 0), (self.front, 0), HEIGHT+LAP)
        self.steps()
        self.gas_meters()
        self.ramp()
        self.bicycles()
        self.bins()
        self.retaining_wall()
        c.erase(self.mask, HEIGHT)
        # Steps, ramp and planting bed keep within the walker's clearance of
        # the wall, so they can share the depth of the wall behind them.
        c.flush_wall((0, 0), (self.front, 0))

    def steps(self):
        c = self.canvas
        x0, x1 = (self.column(x) for x in PORCH)
        for i in range(FLOOR):
            z, d = FLOOR-i, -1.8*i
            c.face(STEP, (x0, d, z), (x1, d, z), (x1, d-1.8, z), (x0, d-1.8, z))
            c.line(STEP_LIGHT, (x0, d-1.8, z), (x1, d-1.8, z))
            c.line(STEP_SHADE, (x0, d-1.8, z-1), (x1, d-1.8, z-1))

    def gas_meters(self):
        """Green pipes rise beside the porch to two pale meters."""
        c = self.canvas
        u, v = c.point(self.column(PORCH[0]-5), 0)
        c.ink.fill(GAS, (u, v-13, 1, 13))
        c.ink.fill(GAS, (u, v-13, 3, 1))
        c.ink.fill(METER, (u+1, v-11, 2, 3))
        c.ink.fill(STEEL_DARK, (u+1, v-9, 2, 1))

    def ramp(self):
        """The accessible ramp climbs north along the wall between steel rails."""
        c = self.canvas
        x0, x1 = self.column(PORCH[0]-22), self.column(PORCH[0])
        near, far = -6, -2

        def rail(d, color, posts):
            for i in range(posts+1):
                x, z = x0+(x1-x0)*i/posts, FLOOR*i/posts
                c.line(STEEL_DARK, (x, d, z), (x, d, z+5))
            c.line(color, (x0, d, 5), (x1, d, FLOOR+5))

        rail(far, STEEL_DARK, 2)
        c.face(RAMP, (x0, far, 0), (x1, far, FLOOR), (x1, near, FLOOR), (x0, near, 0))
        c.face(RAMP_DARK, (x0, near, 0), (x1, near, FLOOR), (x1, near, 0))
        rail(near, STEEL, 4)
        # The blue wheelchair sign stands on a post at the foot of the ramp.
        u, v = c.point(x0-4, -4)
        c.ink.fill(STEEL_DARK, (u+1, v-9, 1, 9))
        c.ink.fill("#f2f4f2", (u-1, v-14, 4, 6))
        c.ink.fill(SIGN, (u-1, v-14, 4, 4))
        c.ink.fill("#f2f4f2", (u, v-13, 1, 2))
        c.ink.fill("#f2f4f2", (u+1, v-12, 1, 1))

    def bicycles(self):
        """Bicycles and scooters stand nose to the wall of the south wing."""
        c = self.canvas
        for column, frame in ((6, "#6fb4cf"), (12, "#e9ecea"), (18, "#b8343a"), (25, "#33383c")):
            x = self.column(column)
            for d in (-7, -2):
                u, v = c.point(x, d)
                c.ink.fill("#33383c", (u-1, v-3, 3, 3))
                c.ink.set_at((u, v-2), pygame.Color("#a9aeac"))
            (u0, v0), (u1, v1) = c.point(x, -7, 3), c.point(x, -2, 4)
            pygame.draw.line(c.ink, frame, (u0, v0), (u1, v1))
            c.ink.fill("#2a2d30", (u0-1, v0-2, 2, 1))
            c.ink.fill(STEEL_DARK, (u1, v1-3, 1, 3))
            c.ink.fill("#2a2d30", (u1-1, v1-3, 3, 1))

    def bins(self):
        """Green wheeled bins lined up before the retaining wall."""
        c = self.canvas
        for i in range(3):
            u, v = c.point(self.column(PORCH[1]+1.5+2.7*i), -5)
            c.ink.fill(BIN, (u, v-5, 3, 5))
            c.ink.fill(BIN_DARK, (u+2, v-4, 1, 4))
            c.ink.fill(BIN_LID, (u, v-6, 3, 1))

    def retaining_wall(self):
        """Cobbles in a concrete frame hold up the ground of the north wing."""
        c, rng = self.canvas, self.rng
        x0, x1 = self.column(BED[0]), self.front
        near, top = -BED_DEPTH, BED_HEIGHT
        c.face("#6c7a4c", (x0, 0, top), (x1, 0, top), (x1, near, top-1), (x0, near, top-1))
        for _ in range(70):
            c.ink.set_at(c.point(rng.uniform(x0+1, x1-1), rng.uniform(near+1, 0), top),
                         pygame.Color(rng.choice(("#86955a", "#586741", "#7d6b4e"))))
        # River cobbles set in dark mortar between concrete ribs.
        width = c.span((x0, near), (x1, near))
        face = pygame.Surface((width, top), pygame.SRCALPHA)
        face.fill(COBBLE_BED)
        for y in range(3, top-1, 2):
            for x in range((y//2) % 2, width, 3):
                if rng.random() < .8:
                    face.fill(rng.choice(COBBLES), (x, y, rng.choice((1, 2)), 1))
        for x in range(0, width, 17):
            face.fill(CONCRETE, (x, 0, 2, top))
            face.fill(CONCRETE_LIGHT, (x, 0, 1, top))
        face.fill(CONCRETE_LIGHT, (0, 0, width, 1))
        face.fill(CONCRETE, (0, 1, width, 1))
        face.fill("#474239", (0, top-1, width, 1))
        c.sheet(face, (x0, near), (x1, near), top)
        c.face(tone(COBBLE_BED, .8), (x1, near, 0), (x1, 0, 0), (x1, 0, top), (x1, near, top))
        c.line(CONCRETE, (x1, near, 0), (x1, near, top))
        # The wine-red picket fence along its coping.
        a, b = c.point(x0+2, near+1, top), c.point(x1-2, near+1, top)
        for i in range(b[0]-a[0]+1):
            x = a[0]+i
            y = round(a[1]+(b[1]-a[1])*i/(b[0]-a[0]))
            if i % 3 < 2:
                c.ink.fill((FENCE_LIGHT, FENCE)[i % 3], (x, y-6, 1, 6))
            else:
                c.ink.fill(FENCE_DARK, (x, y-4, 1, 3))

    def ends(self):
        """The north end with its corridor slot, and the south tower's side."""
        c, rng = self.canvas, self.rng
        near, _, _, far = (d for _, d in self.slot)
        depth = -min(x-self.front for x, _ in self.slot)
        # North of the slot first: its reveal faces the front and the light.
        inside, mouth = (self.front-depth, far), (self.front, far)
        reveal = _end(c.span(inside, mouth), rng, False)
        c.sheet(shade(reveal, .9), inside, mouth, HEIGHT+LAP)
        c.sheet(shade(_end(c.span(mouth, (self.front, self.depth)), rng, True), .84),
                mouth, (self.front, self.depth), HEIGHT+LAP)
        c.sheet(shade(_end(c.span((self.front, 0), (self.front, near)), rng, True), .84),
                (self.front, 0), (self.front, near), HEIGHT+LAP)
        c.erase(self.mask, HEIGHT)
        c.flush_wall((self.front, 0), (self.front, self.depth))

        (x1, d), (x0, _) = self.stair[:2]
        side = _end(c.span((x0, d), (x1, d)), rng, False)
        c.sheet(shade(side, .93), (x0, d), (x1, d), HEIGHT+LAP)
        c.erase(self.mask, HEIGHT)
        c.flush_wall((x0, d), (x1, d))

    # -- Roof ---------------------------------------------------------------

    def patch(self, color, x0, x1, d0, d1):
        z = HEIGHT
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def roof(self):
        """Weathered concrete inside a white parapet, with pale repaired bays."""
        c, rng = self.canvas, self.rng
        c.stamp(self.mask, HEIGHT, ROOF)
        for _ in range(420):
            u, v = c.point(rng.uniform(2, self.front-2), rng.uniform(2, self.depth-2), HEIGHT)
            c.ink.fill(rng.choice(("#aaa599", "#98938a", "#9d9789", ROOF_DARK)), (u, v, rng.randint(1, 3), 1))
        for x in range(14, round(self.front), 24):
            c.line(ROOF_DARK, (x, 3, HEIGHT), (x, self.depth-3, HEIGHT))
        c.line(ROOF_DARK, (3, 37, HEIGHT), (self.front-3, 37, HEIGHT))
        self.patch(ROOF_PALE, 57, 81, 31, 66)
        self.patch("#b9b5a8", 57, 81, 63, 66)
        self.patch("#d3cec0", 162, 178, 9, 35)
        self.patch("#d3cec0", 162, 178, 39, 66)
        for x, d in ((28, 50), (98, 55), (118, 48), (226, 8), (152, 30)):
            u, v = c.point(x, d, HEIGHT)
            pygame.draw.ellipse(c.ink, "#948f84", (u-5, v-3, 11, 6))
            c.ink.fill("#5f6164", (u, v, 2, 1))
        for x0, x1, d0, d1, rise in self.blocks():
            # Shadows fall to the right, away from the light on the front.
            shift = rise*.9
            self.patch("#7f7a70", x0+shift*.65, x1+shift*.65, d0+shift*.75, d1+shift*.75)
        c.clip(self.mask, HEIGHT)
        c.stamp(rim(self.mask, 2, 3), HEIGHT, "#837e74")
        c.stamp(rim(self.mask, 0, 2), HEIGHT, COPING)
        c.stamp(rim(self.mask, 1, 2), HEIGHT, "#dcdcd4")
        c.flush_roof(HEIGHT)

    def blocks(self):
        """Plan and rise of everything that stands up from the roof."""
        (inner, d0), (outer, _), (_, d1), _ = self.stair
        yield outer, inner+2, d0, d1, TOWER
        for d in (7, 45):                            # Twin stair and lift heads.
            yield 126, 146, d, d+20, 8
        for x in (180, 197, 214):                    # Solar racks, six by two.
            for d in (15, 40):
                yield x, x+12, d, d+21, 3
        # White water heaters and outdoor units behind the front parapet.
        for x, d, along, across, rise in (
                (6, 6, 6, 8, 5), (28, 8, 13, 6, 4), (47, 8, 8, 8, 6), (59, 9, 8, 8, 6),
                (60, 21, 14, 6, 4), (74, 8, 12, 7, 4), (90, 8, 8, 8, 6), (91, 21, 7, 7, 5),
                (104, 9, 13, 6, 4), (234, 14, 8, 9, 6)):
            yield x, x+along, d, d+across, rise

    def block(self, x0, x1, d0, d1, rise, top, side, *, edge=COPING, base=HEIGHT):
        """A box on the roof: its long side faces the light, its end does not."""
        c, z = self.canvas, base+rise
        c.face(tone(side, .8), (x1, d0, base), (x1, d1, base), (x1, d1, z), (x1, d0, z))
        c.face(side, (x0, d0, base), (x1, d0, base), (x1, d0, z), (x0, d0, z))
        c.face(top, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))
        if edge:
            for a, b in (((x0, d0), (x1, d0)), ((x1, d0), (x1, d1)),
                         ((x1, d1), (x0, d1)), ((x0, d1), (x0, d0))):
                c.line(edge, (*a, z), (*b, z))

    def flush(self, x, d):
        # Sort just past the roof row under the near corner.
        self.canvas.flush_object(x, d-5, "building-fixture")

    def fixtures(self):
        c = self.canvas
        tower, *rest = self.blocks()
        x0, x1, d0, d1, rise = tower
        self.block(*tower, "#8d887d", TILE)
        # A small stair window, and the sunken top inside the parapet.
        u, v = c.point(x1-8, d0, HEIGHT+3)
        c.ink.fill(FRAME, (u, v-4, 3, 4))
        c.ink.fill(GLASS_LIGHT, (u+1, v-3, 1, 2))
        z = HEIGHT+rise
        c.face("#6f5f48", (x0+6, d0+4, z), (x1-6, d0+4, z), (x1-6, d1-4, z), (x0+6, d1-4, z))
        self.flush(x1, d0)

        for x0, x1, d0, d1, rise in rest:
            if rise == 8:                            # Stair and lift heads.
                self.block(x0, x1, d0, d1, rise, "#a7a296", TILE)
                c.face("#77736a", (x0+5, d0+5, HEIGHT+8), (x1-5, d0+5, HEIGHT+8),
                       (x1-5, d1-5, HEIGHT+8), (x0+5, d1-5, HEIGHT+8))
                # The door onto the roof.
                u, v = c.point(x0+8, d0, HEIGHT)
                c.ink.fill("#6e7c82", (u, v-5, 3, 6))
                c.ink.fill("#9aa7ab", (u, v-5, 1, 6))
            elif rise == 3:
                self.solar(x0, x1, d0, d1)
            else:
                self.block(x0, x1, d0, d1, rise, "#f1f1ec", "#d9dad4", edge=None)
                u, v = c.point((x0+x1)/2, (d0+d1)/2, HEIGHT+rise)
                c.ink.fill("#9fa6a6", (u-1, v-1, 3, 2))
                c.ink.fill("#c9cdca", (u-1, v-1, 1, 1))
            self.flush(x1, d0)

    def solar(self, x0, x1, d0, d1):
        """A rack of dark panels tilted towards the real south."""
        c = self.canvas
        low, high = HEIGHT+1, HEIGHT+4
        c.face("#6b6c68", (x1, d0, HEIGHT), (x1, d1, HEIGHT), (x1, d1, high), (x1, d0, high))
        c.face(SOLAR, (x0, d0, low), (x1, d0, high), (x1, d1, high), (x0, d1, low))
        for i in range(1, 5):
            d = d0+(d1-d0)*i/5
            c.line(SOLAR_LINE, (x0, d, low), (x1, d, high))
        middle = (x0+x1)/2
        c.line(SOLAR_LINE, (middle, d0, (low+high)/2), (middle, d1, (low+high)/2))
        c.line("#c5ccd0", (x0, d0, low), (x1, d0, high))
        c.line("#c5ccd0", (x1, d0, high), (x1, d1, high))
