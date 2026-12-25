"""靜齋: two pink-tiled quadrangles stepping down a slope, joined corner to corner.

NTHU Student Housing photos of the entrance and south wing (IMG_1296), the
retaining wall and east gables (IMG_1288), the south courtyard (IMG_1337), the
north courtyard (IMG_1342) and the drying yard (GOPR3348-2):
https://sthousing.site.nthu.edu.tw/p/406-1254-13729,r1577.php?Lang=zh-tw
The roofs follow the NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2 and PHOTO_MIX),
onto which the traced outline falls almost exactly.

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left. Room numbers give the levels: 1xx is lowest, at the
north end, and 4xx highest, along the south-west. From left to right, the east
side shows:
- A blank gable, then a stairwell glazed from top to bottom in glass block.
- The great blank gable of the south wing, a floodlight at its corner. Two
  clipped trees stand before it on a lawn, held up by a dark rubble wall with
  the black name plates of 慧齋 and 靜齋.
- A short link: barred windows over a yellow-green awning.
- The entrance block, one storey lower. Its doors face real south, away from
  the viewer, so only the barrel-shaped teal canopy shows over the roof. Its
  gable carries black cables, a conduit and a fat cream downpipe.
- A second glass-block stairwell and the last gable.

Both courtyards have cream galleries behind bands of upright tile, louvred
doors, and an open concrete stair with black treads and a dark red rail. The
southern one is a lawn with yellow ixora; the northern one is bare concrete
with a stone table. Five cream water tanks stand in a row on the highest roof.
A teal sheet roof covers the drying yard in the corner behind the link.

No picture shows the north and west walls from outside. They repeat the bays
of IMG_1296: deep fascias, barred windows, an air conditioner under each sill.
The same goes for the first gable and the second stairwell. The retaining wall
really stands some metres forward; here it is folded back against the wing.
The drying yard is cut to half its depth, so nothing blocks the path beside it.

Plan x runs north along the east fronts and d runs west into the building.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


PARAPET = 5
ROOM = 9              # Rows of wall between two floor slabs.
SLAB = 2              # The band of upright tiles that covers a slab.
STOREY = ROOM+SLAB
LOW = PARAPET+2*ROOM+SLAB     # Roof of the entrance block and north-east wing.
MID = LOW+STOREY              # Roof of the link, the south wing and 3xx rooms.
HIGH = MID+STOREY             # Roof of the 4xx rooms, carrying the tanks.
TERRACE = STOREY      # The south quadrangle stands one storey up the slope.
LAP = 2               # Spare rows of wall that tuck under the roof's edge.
CROWN = 14            # Headroom for the tanks.
NORTH_LIGHT = .9      # North fronts turn away from the light.
GABLE = .66           # Share of the south wing's front taken by its gable.
YARD_DEPTH = 9        # Keeps the drying yard within a walker's clearance.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (65.0, 1.5), (1.0, 53.2), (32.0, 89.2), (41.8, 81.5), (56.2, 98.5),
    (35.2, 116.5), (79.8, 169.0), (68.8, 178.8), (64.0, 173.0), (48.5, 185.8),
    (53.0, 191.0), (42.8, 200.5), (75.2, 236.0), (82.5, 229.5), (97.2, 246.0),
    (73.0, 263.8), (106.5, 304.8), (116.0, 290.2), (135.8, 314.2), (204.2, 258.5),
    (180.0, 230.8), (195.2, 219.0), (186.5, 210.0), (173.2, 223.2), (166.5, 221.5),
    (158.0, 227.8), (147.8, 214.2), (172.5, 196.2), (140.0, 159.5), (129.0, 167.2),
    (113.8, 150.5), (175.0, 100.8), (151.0, 73.8), (161.2, 64.2), (153.5, 56.0),
    (144.0, 65.0), (141.8, 62.0), (119.2, 82.6), (106.2, 66.6), (116.1, 58.1),
)
# Openings in the roof: south-west, north-west, north-east, south-east corners.
SOUTH_WELL = ((65.7, 61.0), (74.7, 71.6), (57.0, 86.6), (47.8, 75.5))
SOUTH_COURT = ((85.1, 82.5), (105.1, 107.1), (86.9, 123.0), (67.4, 99.7))
NORTH_WELL = ((106.2, 206.5), (115.2, 217.1), (97.5, 232.6), (88.3, 221.8))
NORTH_COURT = ((124.2, 228.6), (145.1, 249.8), (124.2, 266.9), (104.6, 243.6))

TILE = "#d2b7a8"
TILE_LIGHT = "#e4d0c3"
TILE_DIM = "#c6a99a"
JOINT = "#bfa293"
STAIN = "#b79b8d"
FOOT = "#8b7468"
UPRIGHT = "#dcc3b5"
UPRIGHT_JOINT = "#b6988a"
PIER_SHADE = "#a3877a"
SOFFIT = "#73645b"
COPING = "#eeddd1"

FRAME = "#e2e1d8"
BAR = "#bfc2bb"
GLASS = "#4c585c"
GLASS_DARK = "#363f43"
CURTAINS = ("#a9a797", "#8f8d83", "#7f8c8d", "#b7a98f")
AC = "#f5f5ee"
AC_SHADE = "#b1b3ac"
FAN = "#626b6d"
HOSE = "#e9e7dd"
BLOCK = "#7f8d8a"
BLOCKS = ("#95a3a0", "#6b7876", "#a9b7b3", "#748280")
MORTAR = "#c3c9c1"
LAMP = "#3f4443"
LAMP_GLASS = "#d7dad0"
CABLE = "#4b403b"
PIPE = "#e3ddcd"
PIPE_SHADE = "#a99c8e"
AWNING = "#a9b553"
AWNING_LIGHT = "#c9d17a"
AWNING_DARK = "#737d36"

GRASS = "#7f9a4c"
GRASSES = ("#93ad5c", "#6b843f", "#a2b56a")
LEAVES = ("#4f7040", "#63874c", "#3c5834", "#7ea05c")
BARK = "#5d4a3a"
RUBBLE = "#37372f"
STONES = ("#6b6a5f", "#7f7d70", "#595850", "#8d8a7b", "#64625a")
LEDGE = "#9a9687"
LEDGE_DARK = "#58554b"
PLATE = "#1f2422"
PLATE_EDGE = "#4d5450"
GOLD = "#c59a5c"

CANOPY = "#5c9486"
CANOPY_LIGHT = "#86b8a9"
CANOPY_DARK = "#3f6f65"
CANOPY_RIB = "#dfe6df"
STEEL = "#c7ccca"
STEEL_DARK = "#858c8b"

CREAM = "#ece2c6"
CREAM_LIGHT = "#f8f1dc"
CREAM_SHADE = "#c8bd9f"
GALLERY_SHADE = "#6a6254"
SKIRTING = "#2e2c2a"
LOUVRE = "#a3aaa6"
LOUVRE_DARK = "#737b78"
RAIL = "#8a4a42"
BALUSTER = "#aeb0a6"
TREAD = "#2b2c2e"
HYDRANT = "#bf2f2b"
LAWN = "#8b8f55"
LAWNS = ("#9da164", "#777c47", "#a79a68", "#6c7440")
BRICK = "#b4624a"
TERRAZZO = "#9a9a92"
CONCRETE = "#a5a295"
CONCRETES = ("#b5b2a5", "#949184", "#7c7a6f")
IXORA = "#efc94f"
STONE_TABLE = "#d0cdc0"
STONE_STOOL = "#7b4a46"

YARD = "#4fa3a1"
YARD_LIGHT = "#7cc4c0"
YARD_FRAME = "#b9c1bd"
YARD_PANEL = "#d5d6cd"
LAUNDRY = ("#e8e5da", "#7f9bb8", "#c26c62", "#d9be6d")

ROOF = "#968e84"
ROOF_DARK = "#80786f"
ROOF_SEAL = "#8a8e92"          # Grey-blue waterproofing on two of the wings.
ROOF_SEAL_DARK = "#777b80"
ROOF_WHITE = "#f1efe8"
ROOF_PALE = "#ddd5c5"
TANK = "#ebe5c6"
TANK_LIGHT = "#fbf8e4"
TANK_SHADE = "#bfb794"
TANK_DARK = "#8f886c"
WEATHERED = "#a5a399"
CONDUIT = "#b3aba0"


def jing_dorm_props(shape, rings, mask):
    """Build 靜齋 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 5:
        return []
    plans = []
    for corners in (OUTLINE, SOUTH_WELL, SOUTH_COURT, NORTH_WELL, NORTH_COURT):
        found = []
        for corner in corners:
            point = min((p for ring in rings for p in ring), key=lambda p: p.distance_to(corner))
            if point.distance_to(corner) > 1.5:
                return []
            found.append(point)
        plans.append(found)
    return _Dorm(shape, plans, mask).build()


# -- Elevations -------------------------------------------------------------

def _blank(width, height):
    return pygame.Surface((max(1, width), height), pygame.SRCALPHA)


def _storey_tops(height):
    """First row of the rooms on each floor, from the top down."""
    return range(PARAPET, height-ROOM+1, STOREY)


def _bricks(image, rect, rng):
    """Long pink tiles in running bond, with odd pale ones and rain streaks."""
    rect = pygame.Rect(rect)
    image.fill(TILE, rect)
    for y in range(rect.top, rect.bottom):
        if y % 3 == 2:
            image.fill(JOINT, (rect.x, y, rect.w, 1))
            continue
        for x in range(rect.left, rect.right):
            if (x+(y//3 % 2)*3) % 6 == 0:
                image.fill(TILE_DIM, (x, y, 1, 1))
    for _ in range(rect.w*rect.h//28):
        x, y = rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom)
        if y % 3 != 2:
            image.fill(rng.choice((TILE_LIGHT, TILE_LIGHT, TILE_DIM)),
                       (x, y, min(2, rect.right-x), 1))
    for _ in range(rect.w//9):
        image.fill(STAIN, (rng.randrange(rect.left, rect.right), rect.top, 1,
                           min(rect.h, rng.randint(4, 10))))


def _uprights(image, rect):
    """A soldier course: the same tiles stood on end."""
    rect = pygame.Rect(rect)
    image.fill(UPRIGHT, rect)
    for x in range(rect.left+2, rect.right, 3):
        image.fill(UPRIGHT_JOINT, (x, rect.y, 1, rect.h))


def _corner(image, x):
    """Stacked tiles at the end of a wall, a little proud of the fascias."""
    height = image.get_height()
    image.fill(UPRIGHT, (x, 0, 2, height))
    for y in range(3, height, 3):
        image.fill(UPRIGHT_JOINT, (x, y, 2, 1))
    image.fill(TILE_LIGHT, (x, 0, 1, height))


def _fascias(image, *, overhang=True):
    """Upright tiles along the roof and each slab; windows sit back below them."""
    width = image.get_width()
    image.fill(COPING, (0, 0, width, 1))
    _uprights(image, (0, 1, width, PARAPET-1))
    for top in _storey_tops(image.get_height()):
        if top > PARAPET:
            _uprights(image, (0, top-SLAB, width, SLAB))
        if overhang:
            image.fill(SOFFIT, (0, top, width, 1))


def _window(image, x, y, rng, width=6):
    """A two-leaf window of five rows, pale bars crossing its dark panes."""
    image.fill(FRAME, (x, y, width, 4))
    pane = (width-2)//2
    for left in (x+1, x+width-pane):
        image.fill(GLASS_DARK, (left, y+1, pane, 3))
        image.fill(GLASS, (left, y+2, pane, 1))
        if rng.random() < .4:
            image.fill(rng.choice(CURTAINS), (left+rng.randrange(pane), y+1, 1, 3))
    image.fill(PIER_SHADE, (x, y+4, width, 1))


def _unit(image, x, y):
    """An outdoor unit on its bracket, the round fan on the left."""
    image.fill(AC, (x, y, 5, 3))
    image.fill(FAN, (x+1, y+1, 2, 1))
    image.fill(AC_SHADE, (x+4, y, 1, 3))
    image.fill(FOOT, (x+1, y+3, 3, 1))


def _terrace(image, rng):
    """Lawn over a coping and a dark rubble wall, along the foot of a wall."""
    width, height = image.get_size()
    top = height-TERRACE
    for x in range(width):
        blade = rng.choice((1, 1, 2))
        image.fill(rng.choice((GRASS, GRASS, *GRASSES)), (x, top+1-blade, 1, blade+1))
    image.fill(LEDGE, (0, top+2, width, 1))
    image.fill(LEDGE_DARK, (0, top+3, width, 1))
    image.fill(RUBBLE, (0, top+4, width, height-top-4))
    for row, y in enumerate(range(top+4, height, 2)):
        x = -(row % 2)-rng.randrange(2)
        while x < width:
            stone = rng.choice((2, 3, 3, 4))
            image.fill(rng.choice(STONES), (x, y+(rng.random() < .25), stone, rng.choice((1, 2))))
            x += stone+1


def _tree(image, x, foot):
    """A small clipped tree with a forked trunk, standing on row ``foot``."""
    image.fill(BARK, (x, foot-5, 1, 5))
    image.fill(BARK, (x-2, foot-6, 1, 2))
    image.fill(BARK, (x+2, foot-6, 1, 2))
    for dx, dy, rx, ry, leaf in ((0, -9, 6, 4, 2), (0, -10, 5, 4, 0), (-1, -11, 4, 3, 1)):
        pygame.draw.ellipse(image, LEAVES[leaf], (x+dx-rx, foot+dy-ry, 2*rx+1, 2*ry+1))
    for dx, dy in ((-3, -13), (0, -12), (-2, -10), (2, -13), (-4, -10)):
        image.fill(LEAVES[3], (x+dx, foot+dy, 1, 1))
    for dx, dy in ((3, -8), (4, -10), (-1, -7), (1, -9)):
        image.fill(LEAVES[2], (x+dx, foot+dy, 1, 1))


def _plates(image, x, y):
    """The black granite names on the rubble wall, gilded: 慧齋 and 靜齋."""
    for left, arrow in ((x, -1), (x+13, 1)):
        image.fill(PLATE_EDGE, (left, y, 10, 5))
        image.fill(PLATE, (left, y, 9, 4))
        for glyph in (left+1, left+5):
            image.fill(GOLD, (glyph, y+1, 3, 1))
            image.fill(GOLD, (glyph+1, y+2, 1, 1))
            image.fill(tone(GOLD, .8), (glyph+(arrow > 0)*2, y+3, 1, 1))


def _gable(width, height, rng, *, terrace=False, lamp=False, pipes=False):
    """A wing's blank end: upright tiles along the top and at each floor."""
    wall = _blank(width, height)
    _bricks(wall, (0, 0, width, height), rng)
    _fascias(wall, overhang=False)
    _corner(wall, 0)
    _corner(wall, width-2)
    if lamp:
        x = width-6
        wall.fill(LAMP, (x, 2, 3, 3))
        wall.fill(LAMP_GLASS, (x, 3, 2, 1))
        wall.fill(STAIN, (x+1, 5, 1, 4))
    if pipes:
        x = round(width*.72)
        # Black cables sag from the floodlight to the conduits by the downpipe.
        lamp_x = round(width*.26)
        wall.fill(LAMP, (lamp_x, 1, 3, 3))
        wall.fill(LAMP_GLASS, (lamp_x, 2, 2, 1))
        for i in range(lamp_x+3, x-5):
            t = (i-lamp_x-3)/max(1, x-lamp_x-9)
            wall.fill(CABLE, (i, 2+round(12*t*(1-t)), 1, 1))
        wall.fill(HOSE, (x-5, 2, 1, height-3))
        wall.fill(CABLE, (x-4, 4, 1, height-5))
        wall.fill(PIPE, (x, 0, 2, height-1))
        wall.fill(PIPE_SHADE, (x+2, 1, 1, height-2))
        wall.fill(PIPE_SHADE, (x, 8, 2, 1))
    if terrace:
        _terrace(wall, rng)
    else:
        wall.fill(FOOT, (0, height-1, width, 1))
    return wall


def _south_gable(width, rng):
    """The great gable of IMG_1296 over its lawn and name plates."""
    wall = _gable(width, MID, rng, terrace=True, lamp=True)
    _plates(wall, round(width*.2), MID-6)
    return wall


def _rooms(width, height, bays, rng, *, plinth=False):
    """Bedroom bays: a barred window under the fascia, the unit at its sill."""
    wall = _blank(width, height)
    _bricks(wall, (0, 0, width, height), rng)
    _fascias(wall)
    floors = list(_storey_tops(height))
    if plinth:
        floors.pop()
        top = height-STOREY
        _bricks(wall, (0, top, width, STOREY), rng)
        _uprights(wall, (0, top, width, SLAB))
    for top in floors:
        for bay in range(bays):
            x = round((bay+.5)*width/bays)-3
            _window(wall, x, top+1, rng)
            if rng.random() < .85:
                _unit(wall, x, top+6)
                wall.fill(HOSE, (x+7, top+2, 1, 5))
                wall.fill(HOSE, (x+5, top+7, 2, 1))
    _corner(wall, 0)
    _corner(wall, width-2)
    wall.fill(FOOT, (0, height-1, width, 1))
    return wall


def _glass_stair(width, height, rng, *, terrace=False):
    """A stairwell whose whole front is glass block in a white mortar grid."""
    wall = _blank(width, height)
    _bricks(wall, (0, 0, width, height), rng)
    wall.fill(COPING, (0, 0, width, 1))
    _uprights(wall, (0, 1, width, PARAPET-1))
    wall.fill(SOFFIT, (0, PARAPET, width, 1))
    foot = height-(TERRACE if terrace else 2)
    x0, x1, top = 1, width-5, PARAPET+1
    wall.fill(MORTAR, (x0, top, x1-x0, foot-top))
    for y in range(top, foot-1, 3):
        for x in range(x0+1, x1-1, 3):
            # The sky catches the upper blocks; lower ones show the dark stair.
            lit = rng.random() > (y-top)/(foot-top)
            wall.fill(rng.choice(BLOCKS[::2] if lit else (BLOCK, *BLOCKS[1::2])), (x, y, 2, 2))
            wall.set_at((x+rng.randrange(2), y), pygame.Color(BLOCKS[2]))
    if terrace:
        _terrace(wall, rng)
        pygame.draw.ellipse(wall, LEAVES[2], (width-8, foot-5, 8, 6))
        pygame.draw.ellipse(wall, LEAVES[1], (width-7, foot-5, 5, 4))
        wall.fill(LEAVES[3], (width-6, foot-4, 2, 1))
    else:
        wall.fill(LEDGE, (0, foot, width, 2))
    return wall


def _link(width, rng):
    """The set-back link: two windows, a unit between, and the awning below."""
    wall = _blank(width, MID)
    _bricks(wall, (0, 0, width, MID), rng)
    _fascias(wall)
    upper, lower = list(_storey_tops(MID))[:2]
    for x in (1, width-8):
        _window(wall, x, upper+1, rng, 7)
    middle = width//2
    _unit(wall, middle-3, upper+5)
    wall.fill(HOSE, (middle+1, upper+1, 1, 4))
    for x in range(0, width*2//3):
        wall.fill(AWNING_LIGHT if x % 4 == 0 else AWNING, (x, lower, 1, 3))
    wall.fill(STEEL_DARK, (0, lower, width*2//3, 1))
    wall.fill(AWNING_DARK, (0, lower+3, width*2//3, 1))
    _window(wall, 1, lower+4, rng, 8)
    _terrace(wall, rng)
    return wall


def _step(width, rng, windows):
    """The storey that rises over a lower roof."""
    wall = _blank(width, STOREY+LAP)
    _bricks(wall, (0, 0, width, STOREY+LAP), rng)
    wall.fill(COPING, (0, 0, width, 1))
    _uprights(wall, (0, 1, width, PARAPET-1))
    wall.fill(SOFFIT if windows else JOINT, (0, PARAPET, width, 1))
    for k in range(windows):
        x = round((k+.5)*width/windows)-3
        wall.fill(FRAME, (x, PARAPET+1, 6, 4))
        wall.fill(GLASS, (x+1, PARAPET+2, 4, 2))
        wall.fill(BAR, (x+2, PARAPET+2, 1, 2))
        wall.fill(BAR, (x+4, PARAPET+2, 1, 2))
    return wall


def _gallery(width, height, doors, rng, *, hydrant=False):
    """Open galleries round a courtyard, cream behind bands of upright tile."""
    wall = _blank(width, height)
    wall.fill(CREAM)
    tops = list(_storey_tops(height))
    for top in tops:
        ground = top == tops[-1]
        wall.fill(CREAM_SHADE, (0, top, width, 2))
        for k in range(doors):
            x = round((k+.5)*width/doors)-1
            wall.fill(FRAME, (x-1, top+2, 5, ROOM-2))
            wall.fill(LOUVRE, (x, top+2, 3, ROOM-2))
            for y in range(top+3, top+ROOM, 3):
                wall.fill(LOUVRE_DARK, (x, y, 3, 1))
        if ground:
            if hydrant:
                wall.fill(HYDRANT, (width//4, top+3, 2, 4))
            wall.fill(SKIRTING, (0, top+ROOM-1, width, 1))
        else:
            for x in range(1, width, 3):
                wall.fill(BALUSTER, (x, top+ROOM-3, 1, 3))
            wall.fill(RAIL, (0, top+ROOM-4, width, 1))
    columns = max(2, round(width/12))
    for k in range(1, columns):
        x = round(k*width/columns)-1
        wall.fill(CREAM_LIGHT, (x, PARAPET, 1, height-PARAPET-1))
        wall.fill(CREAM_SHADE, (x+1, PARAPET, 1, height-PARAPET-1))
    _fascias(wall)
    for top in tops:
        wall.fill(GALLERY_SHADE, (0, top, width, 1))
    return wall


def _well(width, height, rng):
    """A small light well: brick with a glass-block window on each floor."""
    wall = _blank(width, height)
    _bricks(wall, (0, 0, width, height), rng)
    _fascias(wall)
    for top in _storey_tops(height):
        x = width//2-3
        wall.fill(MORTAR, (x, top+2, 7, 5))
        for y in (top+2, top+5):
            for left in (x, x+3):
                wall.fill(rng.choice(BLOCKS), (left+1, y, 2, 2))
    return wall


def _lapped(wall):
    """Repeat the coping above the wall so no gap opens under the roof."""
    width, height = wall.get_size()
    image = _blank(width, height+LAP)
    for y in range(LAP):
        image.blit(wall, (0, y), (0, 0, width, 1))
    image.blit(wall, (0, LAP))
    return image


# -- The building -----------------------------------------------------------

class _Dorm:
    def __init__(self, shape, plans, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "jing-dorm")))
        outline = plans[0]
        north = sum(((outline[b]-outline[a]).normalize() for a, b in
                     ((1, 2), (3, 4), (5, 6), (11, 12), (13, 14), (15, 16), (17, 18))),
                    pygame.Vector2()).normalize()
        west = pygame.Vector2(north.y, -north.x)
        x0, d0 = (min(p.dot(axis) for p in outline) for axis in (north, west))
        x1, d1 = (max(p.dot(axis) for p in outline) for axis in (north, west))
        quad = [north*x+west*d for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
        self.canvas = PlanCanvas(shape, quad, headroom=HIGH+CROWN)
        self.corner, self.south_well, self.south_court, self.north_well, self.north_court = (
            [pygame.Vector2(p.dot(north)-x0, p.dot(west)-d0) for p in plan] for plan in plans)
        self.walls = []
        self.levels = self.split()

    def split(self):
        """Part the footprint into its three roof levels."""
        v = self.corner
        east = pygame.Vector2(0, -1)      # Keep the line off the courts' far edge.
        (a, b), (c, d) = self.north_well[:2], self.north_court[:2]
        low = self.zone((v[6].x-9, -6), (v[18].x+6, -6), (v[18].x+6, d.y), d+east, c+east,
                        b+east, a+east, v[6], (v[6].x-9, v[6].y))
        # The porch on the west side is as low as the entrance block.
        low.draw(self.zone(v[20]+(4, .8), v[21]+(4, 4), v[22]+(-4, 4), v[23]+(-1, 1)), (0, 0))
        (a, b), (c, d) = self.south_well[:2], self.south_court[:2]
        high = self.zone((-6, a.y), a, b, c, d, (v[30].x+6, d.y), v[31]+(6, 6), v[36]+(-1, 12),
                         (-6, v[36].y))
        high.erase(self.zone(v[32]+(4, .8), v[33]+(4, 4), v[34]+(-4, 4), v[35]+(-4, .8)), (0, 0))
        middle = self.mask.copy()
        middle.erase(low, (0, 0))
        high.erase(low, (0, 0))
        middle.erase(high, (0, 0))
        return {LOW: low, MID: middle, HIGH: high}

    def zone(self, *corners):
        c = self.canvas
        area = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(area, "white", [c.at(*p)-c.offset for p in corners])
        return self.mask.overlap_mask(pygame.mask.from_surface(area), (0, 0))

    def build(self):
        self.east_side()
        self.north_side()
        self.upper_storeys()
        self.courts()
        self.drying_yard()
        self.settle()
        self.roofs()
        self.fixtures()
        return self.canvas.props

    # -- Walls --------------------------------------------------------------

    def keep(self, *path):
        """Lift the ink off the canvas as one wall standing on ``path``."""
        c = self.canvas
        box = c.ink.get_bounding_rect()
        self.walls.append((box, c.ink.subsurface(box).copy(), path))
        c.ink.fill(0, box)

    def settle(self):
        """Trim each wall by the roofs and the walls before it, nearest first."""
        c = self.canvas
        cover = pygame.Mask(c.ink.get_size())
        nearest = sorted(self.walls, key=lambda wall: -sum(c.at(*p).y for p in wall[2])/len(wall[2]))
        for box, art, path in nearest:
            c.ink.blit(art, box)
            for z, mask in self.levels.items():
                c.erase(mask, z)
            ink = pygame.mask.from_surface(c.ink)
            cover.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
            cover.draw(ink, (0, 0))
            c.flush_wall(*path)

    def stand(self, a, b, height, texture, light=1.0, trees=()):
        """``texture`` is called with the wall's width in screen columns."""
        c = self.canvas
        wall = _lapped(texture(c.span(a, b)))
        c.sheet(shade(wall, light) if light != 1 else wall, a, b, height+LAP)
        for t in trees:
            foot = pygame.Vector2(a).lerp(b, t)
            _tree(c.ink, *c.point(*foot, TERRACE-1))
        self.keep(a, b)

    def east_side(self):
        v, rng = self.corner, self.rng
        self.stand(v[1], v[2], MID, lambda w: _gable(w, MID, rng, terrace=True))
        self.stand(v[3], v[4], MID, lambda w: _glass_stair(w, MID, rng, terrace=True))
        end = v[5].lerp(v[6], GABLE)
        self.stand(v[5], end, MID, lambda w: _south_gable(w, rng), trees=(.24, .74))
        self.stand(end, v[6], MID, lambda w: _link(w, rng))
        self.canopy_side(v[9], v[10])
        self.stand(v[11], v[12], LOW, lambda w: _gable(w, LOW, rng, pipes=True))
        self.stand(v[13], v[14], LOW, lambda w: _glass_stair(w, LOW, rng))
        self.stand(v[15], v[16], LOW, lambda w: _gable(w, LOW, rng, lamp=True))
        self.stand(v[17], v[18], LOW, lambda w: _gable(w, LOW, rng))

    def canopy_side(self, a, b):
        """The open east end of the entrance canopy on its steel posts."""
        c = self.canvas
        c.line(STEEL, (*a, 0), (*a, LOW-5))
        c.face(CANOPY_DARK, (*a, LOW-6), (*b, LOW-6), (*b, LOW), (*a.lerp(b, .5), LOW), (*a, LOW-3))
        c.line(CANOPY_RIB, (*a, LOW-3), (*a.lerp(b, .5), LOW))
        self.keep(a, b)

    def step_up(self, a, b, d):
        """Where a north front crosses the line between two roof levels."""
        return a.lerp(b, (d-a.y)/(b.y-a.y))

    def north_side(self):
        v, rng = self.corner, self.rng

        def blank(height, terrace=False):
            return lambda w: _gable(w, height, rng, terrace=terrace)

        def rooms(height, pitch=12, plinth=False):
            return lambda w: _rooms(w, height, max(1, round(w/pitch)), rng, plinth=plinth)

        self.stand(v[2], v[3], MID, blank(MID, terrace=True), NORTH_LIGHT)
        self.stand(v[12], v[13], LOW, blank(LOW), NORTH_LIGHT)
        self.stand(v[16], v[17], LOW, blank(LOW), NORTH_LIGHT)
        # The long north front steps up where the 3xx rooms begin.
        step = self.step_up(v[18], v[19], self.north_court[1].y)
        self.stand(v[18], step, LOW, rooms(LOW), NORTH_LIGHT)
        self.stand(step, v[19], MID, rooms(MID), NORTH_LIGHT)
        self.stand(v[20], v[21], LOW, rooms(LOW), NORTH_LIGHT)
        self.stand(v[26], v[27], MID, rooms(MID), NORTH_LIGHT)
        step = self.step_up(v[30], v[31], self.south_court[1].y)
        self.stand(v[30], step, MID, rooms(MID, plinth=True), NORTH_LIGHT)
        self.stand(step, v[31], HIGH, rooms(HIGH, plinth=True), NORTH_LIGHT)
        self.stand(v[32], v[33], MID, blank(MID), NORTH_LIGHT)
        self.stand(v[38], v[39], HIGH, rooms(HIGH, plinth=True), NORTH_LIGHT)

    def upper_storeys(self):
        """East faces of the storeys that rise over the lower roofs."""
        v, rng = self.corner, self.rng

        def step(a, b, height, windows):
            self.stand(a, b, height, lambda w: _step(w, rng, windows))

        (a, b), (c, d) = self.north_well[:2], self.north_court[:2]
        step(v[6], a, MID, 0)
        step(b, c, MID, 1)
        step(d, self.step_up(v[18], v[19], d.y)+(1, 0), MID, 2)
        (a, b), (c, d) = self.south_well[:2], self.south_court[:2]
        step((0, a.y), a, HIGH, 3)
        step(b, c, HIGH, 1)
        step(d, self.step_up(v[30], v[31], d.y)+(1, 0), HIGH, 3)

    # -- Courtyards ---------------------------------------------------------

    def courts(self):
        rng = self.rng

        def gallery(doors, hydrant=False):
            return lambda w, h: _gallery(w, h, doors, rng, hydrant=hydrant)

        def well(w, h):
            return _well(w, h, rng)

        self.opening(self.south_well, TERRACE, MID, HIGH, well, well, None)
        self.opening(self.north_well, 0, LOW, MID, well, well, None)
        self.opening(self.south_court, TERRACE, MID, HIGH, gallery(2), gallery(3), self.garden)
        self.opening(self.north_court, 0, LOW, MID, gallery(2), gallery(3, True), self.paved)

    def opening(self, plan, floor, near, far, end, side, furnish):
        """Look down into a court: its floor, its south end and its west side."""
        c = self.canvas
        a, b, _, e = plan
        # Back the whole opening first, so rounding leaves no pinholes in it.
        for width in (0, 3):
            pygame.draw.polygon(c.ink, GALLERY_SHADE, [c.point(*p, near) for p in plan], width)
        ground = [c.point(*p, floor) for p in plan]
        pygame.draw.polygon(c.ink, TERRAZZO, ground)
        if furnish:
            furnish(plan, floor)
        c.sheet(shade(_lapped(end(c.span(e, a), near-floor)), NORTH_LIGHT), e, a, near+LAP)
        c.sheet(_lapped(side(c.span(a, b), far-floor)), a, b, far+LAP)
        c.line(CREAM_SHADE if furnish else SOFFIT, (*a, floor), (*a, near-PARAPET))
        if furnish:
            self.stair(plan, floor)
        self.keep(e, a, b)

    def ground(self, plan, floor, color, flecks, edge):
        """Fleck a court's floor and edge it with a kerb of red brick."""
        c, rng = self.canvas, self.rng
        a, b, far, e = plan
        points = [c.point(*p, floor) for p in plan]
        pygame.draw.polygon(c.ink, color, points)
        for _ in range(420):
            u, w = rng.random(), rng.random()
            spot = a.lerp(b, u).lerp(e.lerp(far, u), w)
            c.ink.fill(rng.choice(flecks), (*c.point(spot.x, spot.y, floor), rng.randint(1, 2), 1))
        # The terrazzo walk of the gallery, then its kerb.
        for p, q, out in ((a, b, (0, -1)), (e, a, (1, 0))):
            out = pygame.Vector2(out)
            c.line(TERRAZZO, (*(p+out), floor), (*(q+out), floor))
            c.line(edge, (*(p+out*2), floor), (*(q+out*2), floor))

    def garden(self, plan, floor):
        """IMG_1337: a dry lawn with clumps of yellow ixora."""
        c, rng = self.canvas, self.rng
        self.ground(plan, floor, LAWN, LAWNS, BRICK)
        a, b, far, e = plan
        for u, w, size in ((.20, .40, 9), (.36, .70, 7)):
            spot = a.lerp(b, u).lerp(e.lerp(far, u), w)
            x, y = c.point(spot.x, spot.y, floor)
            bush = pygame.Rect(x-size//2, y-size+2, size, size-2)
            pygame.draw.ellipse(c.ink, LEAVES[2], bush)
            pygame.draw.ellipse(c.ink, LEAVES[0], bush.inflate(-2, -2).move(-1, 0))
            for _ in range(size*2):
                px, py = rng.randrange(bush.left+1, bush.right-1), rng.randrange(bush.top+1, bush.bottom-1)
                c.ink.fill(rng.choice((IXORA, IXORA, LEAVES[3])), (px, py, 1, 1))

    def paved(self, plan, floor):
        """IMG_1342: stained concrete with a round stone table and its stools."""
        c = self.canvas
        self.ground(plan, floor, CONCRETE, CONCRETES, BRICK)
        a, b, far, e = plan
        # The near roofs hide all but the court's far corner, so it stands there.
        spot = a.lerp(b, .25).lerp(e.lerp(far, .25), .2)
        x, y = c.point(spot.x, spot.y, floor)
        c.ink.fill(CONCRETES[2], (x-1, y, 5, 1))         # Its shadow falls to the right.
        c.ink.fill(WEATHERED, (x-1, y-1, 2, 1))
        c.ink.fill(STONE_TABLE, (x-2, y-3, 5, 2))
        c.ink.fill("#f0ede2", (x-1, y-3, 3, 1))
        for dx, dy in ((-5, -1), (4, -2), (-1, 1)):
            c.ink.fill(STONE_TABLE, (x+dx, y+dy-1, 2, 1))
            c.ink.fill(STONE_STOOL, (x+dx, y+dy, 2, 1))

    def stair(self, plan, floor):
        """The open stair that folds back and forth up to the west gallery."""
        c = self.canvas
        a, b, far, e = plan
        near, off = a.lerp(b, .74), e.lerp(far, .74)
        west, east = near.lerp(off, .04), near.lerp(off, .56)
        rise = STOREY/2
        for k in range(4):
            up, z = k % 2 == 0, floor+k*rise
            lane = pygame.Vector2(-2 if up else 2, 0)
            p, q = (west+lane, east+lane) if up else (east+lane, west+lane)
            c.line(CREAM_SHADE, (*p, z-2), (*q, z+rise-2))
            c.line(CREAM_LIGHT, (*p, z-1), (*q, z+rise-1))
            c.line(TREAD, (*p, z), (*q, z+rise))
            if not up:
                c.line(RAIL, (*p, z+3), (*q, z+rise+3))

    def drying_yard(self):
        """The fenced yard in the west corner under its teal sheet roof."""
        c, rng = self.canvas, self.rng
        v = self.corner
        back, depth = v[30].x, YARD_DEPTH
        d0, d1 = v[30].y+1, v[30].y+37
        front = back+depth
        c.face(CONCRETE, (back, d0, 0), (front, d0, 0), (front, d1, 0), (back, d1, 0))
        for d in range(round(d0)+2, round(d1)-2, 3):
            if rng.random() < .7:
                c.line(rng.choice(LAUNDRY), (back+4, d, 9), (back+4, d, 12), 2)
        # Corrugated sheet below, upright steel bars above.
        c.face(YARD_PANEL, (front, d0, 0), (front, d1, 0), (front, d1, 5), (front, d0, 5))
        for i in range(round((d1-d0)/2)+1):
            d = min(d1, d0+i*2)
            post = i % 5 == 0
            c.line(STEEL_DARK if post else BAR, (front, d, 0 if post else 1), (front, d, 15))
        c.line(STEEL_DARK, (front, d0, 10), (front, d1, 10))
        c.face(YARD, (back, d0, 19), (front, d0, 16), (front, d1, 16), (back, d1, 19))
        for i in range(7):
            d = d0+(d1-d0)*i/6
            c.line(YARD_FRAME, (back, d, 19), (front, d, 16))
            if i < 6:
                c.line(YARD_LIGHT, (back+2, d+2.5, 18.4), (front-2, d+2.5, 16.6))
        c.line(YARD_FRAME, (front, d0, 16), (front, d1, 16))
        self.keep((front, d0), (front, d1))

    # -- Roofs --------------------------------------------------------------

    def patch(self, color, z, x0, x1, d0, d1):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def roofs(self):
        c = self.canvas
        for z, paint in ((LOW, self.low_roof), (MID, self.middle_roof), (HIGH, self.high_roof)):
            mask = self.levels[z]
            c.stamp(mask, z, ROOF)
            self.weather(z, 700)
            paint(z)
            c.clip(mask, z)
            c.stamp(rim(mask, 2, 3), z, ROOF_DARK)
            # With no outer inset rim() trims the mask it is given, so lend it a copy.
            c.stamp(rim(mask.copy(), 0, 2), z, COPING)
            c.stamp(rim(mask, 1, 2), z, UPRIGHT)
            if z == LOW:
                self.canopy(z)
                self.porch_roof(z)
            self.fins(z)
            c.clip(mask, z)
            c.flush_roof(z)

    def weather(self, z, flecks):
        c, rng = self.canvas, self.rng
        for _ in range(flecks):
            u, v = c.point(rng.uniform(0, c.width), rng.uniform(0, c.length), z)
            c.ink.fill(rng.choice(("#a1998e", "#8d857b", "#928a80", ROOF_DARK)),
                       (u, v, rng.randint(1, 3), 1))

    def sealed(self, z, x0, x1, d0, d1):
        """A wing resurfaced in grey-blue, its sheets lapped across the slope."""
        c, rng = self.canvas, self.rng
        self.patch(ROOF_SEAL, z, x0, x1, d0, d1)
        for x in range(round(x0)+9, round(x1), 9):
            c.line(ROOF_SEAL_DARK, (x, d0, z), (x, d1, z))
        for _ in range(round((x1-x0)*(d1-d0)/30)):
            c.ink.fill(rng.choice(("#979b9e", ROOF_SEAL_DARK)),
                       (*c.point(rng.uniform(x0, x1), rng.uniform(d0, d1), z), 2, 1))

    def conduit(self, z, color, *points):
        for a, b in zip(points, points[1:]):
            self.canvas.line(color, (*a, z), (*b, z))

    def low_roof(self, z):
        v, c = self.corner, self.canvas
        self.sealed(z, v[17].x-6, v[18].x, v[17].y, self.north_court[1].y)
        # An upstand parts the entrance block from the north-east wing.
        for dz, color in ((0, ROOF_DARK), (1, COPING)):
            c.line(color, (v[13].x+1, v[13].y, z+dz), (v[13].x+1, self.north_well[1].y, z+dz))
        x = self.north_court[2].x
        self.conduit(z, CONDUIT, (v[16].x-1, 10), (x-8, 33), (v[11].x+22, 33))
        c.line(ROOF_DARK, (v[11].x+24, v[11].y, z), (v[11].x+24, v[6].y, z))
        u, w = c.point(x+6, 54, z)
        pygame.draw.ellipse(c.ink, WEATHERED, (u-2, w-2, 5, 3))
        c.ink.fill(ROOF_WHITE, (u-1, w-2, 2, 1))

    def canopy(self, z):
        """Five ribs over teal sheet that curls down away from the wall."""
        c, v = self.canvas, self.corner
        (x0, d1), (x1, d0) = v[8], v[10]
        sheet = self.zone((x0-4, d0-1), (x1-.5, d0-1), (x1-.5, d1+1), (x0-4, d1+1))
        c.stamp(sheet, z, CANOPY)
        self.patch(CANOPY_DARK, z, x0-2, x0+2, d0, d1)
        c.line(CANOPY_LIGHT, (x0+4, d0, z), (x0+4, d1, z))
        for i in range(6):
            d = d0+(d1-d0)*i/5
            c.line(CANOPY_RIB, (x0-1, d, z), (x1-1, d, z))

    def porch_roof(self, z):
        v = self.corner
        self.patch(ROOF_PALE, z, v[22].x+2, v[21].x-2, v[20].y+2, v[21].y-2)

    def middle_roof(self, z):
        v, c = self.corner, self.canvas
        wing = v[5].lerp(v[6], GABLE)
        self.sealed(z, v[5].x, wing.x, v[5].y, self.south_court[2].y)
        court = self.north_court
        # Fresh white paint beside the north court; older cream patches by it.
        self.patch(ROOF_WHITE, z, court[0].x-4, court[1].x+6, court[0].y, court[0].y+31)
        c.line("#d5d3cb", (court[0].x+14, court[0].y, z), (court[0].x+14, court[0].y+31, z))
        self.patch(ROOF_PALE, z, court[0].x-17, court[0].x-6, court[0].y+33, court[0].y+41)
        self.patch("#bfb5a4", z, v[28].x+1, v[28].x+29, v[28].y-10, v[28].y-2)
        link = v[30].x
        for x in (link+2, link+22, link+46):
            c.line(ROOF_DARK, (x, v[6].y, z), (x, v[27].y, z))
        c.line(ROOF_DARK, (wing.x, v[6].y+25, z), (link+62, v[6].y+25, z))
        self.conduit(z, CONDUIT, (wing.x+6, 72), (self.south_court[1].x+4, self.south_court[1].y))
        self.conduit(z, ROOF_DARK, (2, 92), (v[2].x-2, 92))

    def high_roof(self, z):
        v, c = self.corner, self.canvas
        line = self.south_court[0].y
        for x in (24, 60, 92, 118):
            c.line(ROOF_DARK, (x, line, z), (x, v[31].y, z))
        self.sealed(z, v[36].x+4, v[30].x+4, line+22, v[31].y+4)
        # Cables fan out from the small tank to the rooms behind.
        hub = (v[36].x+9, line+24)
        for x, d in ((9, 21), (19, 22), (27, 15)):
            self.conduit(z, "#6b6866", hub, (hub[0]+x, hub[1]+d))
        self.conduit(z, CONDUIT, (4, line+8), (v[30].x-6, line+8))

    def fins(self, z):
        """The gables rise a tile's height above the roofs behind them."""
        c, v = self.canvas, self.corner
        wing = v[5].lerp(v[6], GABLE)
        for level, a, b in ((MID, v[1], v[2]), (MID, v[5], wing), (LOW, v[11], v[12]),
                            (LOW, v[15], v[16])):
            if level == z:
                c.face(UPRIGHT, (*a, z), (*b, z), (*b, z+2), (*a, z+2))
                for i in range(1, round(a.distance_to(b)/3)):
                    foot = a.lerp(b, i*3/a.distance_to(b))
                    c.line(UPRIGHT_JOINT, (*foot, z), (*foot, z+1))
                c.line(COPING, (*a, z+2), (*b, z+2))

    # -- On the roofs -------------------------------------------------------

    def flush(self, x, d):
        # Sort just past the roof row under the near corner.
        self.canvas.flush_object(x, d-5, "building-fixture")

    def tank(self, x, d, z, radius, height):
        """A cream drum with a domed lid, ringed by its ribs."""
        c = self.canvas
        u, v = c.point(x, d, z)
        wide, deep = 2*radius+1, radius+1
        pygame.draw.ellipse(c.ink, ROOF_DARK, (u-radius+2, v-deep//2+1, wide+1, deep))
        pygame.draw.ellipse(c.ink, TANK_DARK, (u-radius, v-deep//2, wide, deep))
        c.ink.fill(TANK, (u-radius, v-height, wide, height))
        pygame.draw.ellipse(c.ink, TANK, (u-radius, v-deep//2-1, wide, deep))
        c.ink.fill(TANK_SHADE, (u+radius-2, v-height, 3, height))
        c.ink.fill(TANK_LIGHT, (u-radius+1, v-height, 1, height-1))
        for row in range(2, height, 3):
            c.ink.fill(TANK_SHADE, (u-radius+1, v-row, wide-2, 1))
        lid = pygame.Rect(u-radius, v-height-deep//2-1, wide, deep)
        pygame.draw.ellipse(c.ink, TANK_SHADE, lid)
        pygame.draw.ellipse(c.ink, TANK_LIGHT, lid.inflate(-2, -2))
        c.ink.fill(TANK_SHADE, (u-1, lid.centery-1, 2, 1))
        self.flush(x+radius*.7, d-radius*.7)

    def block(self, x0, x1, d0, d1, z, rise, top, side):
        """A box on the roof: its east side faces the light, its north does not."""
        c, crest = self.canvas, z+rise
        c.face(tone(side, .8), (x1, d0, z), (x1, d1, z), (x1, d1, crest), (x1, d0, crest))
        c.face(side, (x0, d0, z), (x1, d0, z), (x1, d0, crest), (x0, d0, crest))
        c.face(top, (x0, d0, crest), (x1, d0, crest), (x1, d1, crest), (x0, d1, crest))
        self.flush(x1, d0)

    def fixtures(self):
        v = self.corner
        line = self.south_court[0].y
        well, court, north = self.south_well, self.south_court, self.north_court
        # Five big tanks in a row, two by the court and three further south.
        self.block(well[1].x-2, well[1].x+11, line+31, line+38, HIGH, 3, ROOF_WHITE, "#d8d4c8")
        for x in (31, 42.5, 54, 81.5, 98.5):
            self.tank(x, line+14.5, HIGH, 5, 7)
        self.tank(v[36].x+10, line+25, HIGH, 3, 5)
        # The weathered stairhead that shows over the stairwell in IMG_1296.
        self.block(well[1].x+3, court[0].x-3, well[2].y+3, well[1].y-8, MID, 6, WEATHERED, "#8c8a80")
        self.block(north[1].x+8, north[1].x+26, north[1].y+3, north[1].y+10, MID, 4,
                   ROOF_PALE, "#cfc6b4")
        self.block(v[17].x-7, v[17].x+7, v[17].y-2, v[17].y+12, LOW, 3, ROOF_WHITE, "#d8d4c8")
