"""加速器館: a pink tiled laboratory front with white accelerator halls behind.

References:
- The university's campus map photograph of the north front (marker 71,
  加速器館, https://campusmap.cc.nthu.edu.tw), with its black name board.
- Google Street View from the lane on the north side: August 2017 at 24.78890 N,
  120.99240 E and 24.78893 N, 120.99192 E, and 2026 at 24.78890 N, 120.99223 E
  and, for the whole east end, 24.78881 N, 120.99243 E.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.
  The traced outline lies on it one to one, at about 4.6 art pixels to the metre.

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left, which leaves the two documented sides in view:
- The north front. Two old storeys wear pale pink tiles. Deep bays between
  heavy piers hold windows that a concrete ledge divides. They flank a tall
  recessed entrance: five slim windows, a tiled balcony over bronze doors, and
  steps beside the new steel-railed ramp. The third storey was added after 2017
  and has ribbon windows above the old cornice, which rises over the entrance.
  The blank east end has small high windows and two fat vent pipes, and the
  accelerator hall's long blank wall at the west end has ivy and a green coping.
- The east end in white render: green awnings, a concrete canopy over a door
  behind a curved white parapet, and the taller stair tower.

The name board stood on the lawn in the map photograph but is gone from Street
View. Trees hide the east side of the rear hall, so its shutter door is taken
from a glimpse of it in 2017 and the rest of that wall is left plain.

Plan x runs west along the north front and d runs south into the building, both
in art pixels from the north-east corner.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone
from ..vegetation_art import tree_prop


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (127.7, 1.8), (185.0, 73.6), (172.2, 82.4), (215.0, 135.8), (49.2, 269.5), (26.6, 243.7), (34.4, 237.3),
    (13.8, 212.9), (27.3, 201.9), (21.3, 193.5), (35.1, 182.5), (3.2, 146.4), (1.8, 100.8),
)

# Plan stations read off the orthophoto and the Street View pictures.
EAST = 36             # The old blank end stops here and the third storey begins.
WEST = 145            # ... and ends here, beside the low hall.
FRONT = 40            # Depth of the front wing,
REAR = 76.5           # ... of the two-storey part behind it,
LOFT = 172            # ... which reaches this far west.
STAIR = 34.3, 57      # The stair tower at the east end, from d to d.
CORE = 93, 108, 40, 63
BAYS = (37, 48.5), (51.5, 65.5), (112, 125), (128.5, 141)
PORCH = 71, 107       # The entrance recess between its piers.
BALCONY = 79, 101
STEPS = 85, 101
RAMP = 30, 75
PIPES = 10.5, 34
SKYLIGHT = 101, 137, 108, 140
SETBACK = 2.5         # The low hall's wall stands back behind its flower bed.

# Heights in art pixels.
HALL = 26
LOW = 31
OLD = 42              # Two storeys and their parapet.
MAIN = 56             # With the third storey.
TOWER = 60
FLOOR = 6             # The ground floor is raised by half a flight.
LOWER = 4, 19         # The bays' two openings.
UPPER = 23, 37
REVEAL = 2.5          # Depth of the bays,
RECESS = 5            # ... and of the entrance.
LAP = 2               # Spare rows of wall that tuck under a roof's edge.

TILE = "#d6bfb3"
TILE_ROW = "#cdb4a8"
TILE_LIGHT = "#e2cfc5"
TILE_JOINT = "#b79d92"
INNER = "#b3958b"
INNER_ROW = "#a98a80"
INNER_DARK = "#80675f"
ADDED = "#e3dad3"
ADDED_ROW = "#dbd1ca"
CORNICE = "#f2ebe0"
CORNICE_SHADE = "#a79488"
LEDGE = "#e4dfd2"
LEDGE_SHADE = "#8f8278"
FLOORING = "#a9a39b"

GLASS = "#2b353b"
PANES = ("#39464d", "#465459", "#313d44")
GLINT = "#8ba5af"
CURTAIN = ("#8f9088", "#a5a69b")
RIBBON = ("#6c9bc0", "#86b1d1", "#5a86ab")
RIBBON_FRAME = "#39464f"
BRONZE = "#a89a72"
BRONZE_DARK = "#5c5340"
DOOR_GLASS = ("#56635c", "#667268", "#4b5851")
NOTICE = "#eef0ea"

WHITE = "#efe7dc"
WHITE_LIGHT = "#faf5ec"
WHITE_ROW = "#e7dccf"
WHITE_SHADE = "#c3b5a7"
STAIN = "#d3c6b7"
CONCRETE = "#d9cfc1"
CONCRETE_LIGHT = "#efe7da"
CONCRETE_SHADE = "#a3988a"
AWNING = "#4f9a72"
AWNING_LIGHT = "#7fc09a"
AWNING_DARK = "#2f6b50"
DOORWAY = "#262b2f"
PLATE = "#e0a63c"
SHUTTER = "#dcc9a0"
SHUTTER_ROW = "#c3ad82"

AC = "#eceae2"
AC_SHADE = "#a9a69d"
AC_FAN = "#5a6060"
PIPE = "#bdb3a6"
PIPE_LIGHT = "#ddd5c9"
PIPE_SHADE = "#85796d"
STEEL = "#e2e6e6"
STEEL_SHADE = "#8c9496"
PAVING = "#bbb7ad"
PAVING_LIGHT = "#d2cec4"
PAVING_SHADE = "#86827a"

BRICK = "#a07d6b"
BRICK_LIGHT = "#bd9a86"
BRICK_JOINT = "#7d5f51"
SOIL = "#6a5845"
LEAVES = ("#4f7444", "#70904f", "#36532f", "#93aa5f")
IVY = ("#54693f", "#3f5433", "#6d7f4a")
COPING = "#b4cbb9"
COPING_SHADE = "#80998a"
BOARD = "#23272a"
LETTER = "#f3f4ee"

TAN = "#c8b196"
TAN_FLECKS = ("#cfb99f", "#c2ab90", "#c5ae91", "#bca58b")
TAN_STAIN = "#b09b84"
RIM = "#f3ebdc"
RIM_SHADE = "#958370"
PALE = "#f0ede5"
PALE_FLECKS = ("#f8f6f0", "#e6e2d8", "#ebe4d8")
PALE_SHADE = "#b3b4ae"
GRAVEL = "#cccbc2"
GRAVEL_FLECKS = ("#d6d5cd", "#c1c0b6", "#c8c3b5")
GRAVEL_STAIN = "#bbb09d"
SHEET = "#f4f5f2"
SHEET_FLECKS = ("#fbfcfa", "#eceeeb")
SEAM = "#c9cecd"
SEAM_DARK = "#a7aeae"
RUST = ("#e8c49a", "#efd6b8", "#dfb285")
BLUSH = ("#eedcd1", "#e8cfc2")
METAL = "#aab3b5"
SLATE = "#5c565e"
BLUE = "#4c70b4"
BLUE_LIGHT = "#7494cf"
BLUE_DARK = "#35528a"
BLUE_RIDGE = "#b9cbea"


def accelerator_props(shape, rings, mask):
    """Build the laboratory on its outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    if any(min(p.distance_to(corner) for p in rings[0]) > 1.5 for corner in OUTLINE):
        return []
    return _Laboratory(shape, mask).build()


# -- Elevations -------------------------------------------------------------

def _courses(width, height, rng, colors=(TILE, TILE_ROW, TILE_LIGHT, TILE_JOINT), chips=26):
    """Long thin tiles: soft courses with a few odd ones among them."""
    base, row, light, joint = colors
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    for y in range(1, height, 2):
        wall.fill(row, (0, y, width, 1))
    for _ in range(width*height//chips):
        wall.fill(light if rng.random() < .6 else joint,
                  (rng.randrange(width), rng.randrange(height), rng.randint(1, 2), 1))
    return wall


def _sash(wall, x, y, w, h, rng, *, panes=PANES, frame=None):
    """Sliding windows: two leaves, some with a curtain or a bit of sky."""
    wall.fill(GLASS, (x, y, w, h))
    middle = x+w//2
    for left, right in ((x, middle), (middle+1, x+w)):
        if right <= left:
            continue
        wall.fill(rng.choice(panes), (left, y, right-left, h))
        chance = rng.random()
        if chance < .3:
            wall.fill(rng.choice(CURTAIN), (left, y+h-max(1, h//2), right-left, max(1, h//2)))
        elif chance < .6:
            wall.fill(GLINT, (left, y, max(1, (right-left)//2), 1))
    if frame:
        wall.fill(frame, (middle, y, 1, h))


def _unit(wall, x, y):
    """An air conditioner, four columns wide."""
    wall.fill(AC, (x, y, 4, 3))
    wall.fill(AC_FAN, (x+1, y+1, 1, 1))
    wall.fill(AC_SHADE, (x+3, y, 1, 3))
    wall.fill(AC_SHADE, (x, y+2, 4, 1))


def _column(width):
    """Plan stations of the front wing to texture columns."""
    return lambda x: round((x-EAST)*width/(WEST-EAST))


def _cornice(x):
    """The old parapet steps up in a short curve over the entrance."""
    inside = min(x-(PORCH[0]-4), PORCH[1]+4-x)
    return OLD+max(0, min(2, math.ceil(inside/1.8)))


def _front(width, rng):
    """The front wing's outer plane; its recesses are left open."""
    wall = _courses(width, MAIN, rng)
    at = _column(width)
    tall = wall.subsurface((0, 0, width, MAIN-OLD))
    tall.blit(_courses(width, MAIN-OLD, rng, (ADDED, ADDED_ROW, "#efe8e2", "#cfc3bb"), 40), (0, 0))
    for x0, x1 in BAYS:                            # Ribbon windows of the added storey.
        left, span = at(x0)-1, at(x1)-at(x0)+2
        wall.fill(RIBBON_FRAME, (left, MAIN-50, span, 5))
        for k in range(left+1, left+span-1):
            wall.fill(RIBBON[0] if (k-left)%3 else RIBBON_FRAME, (k, MAIN-49, 1, 4))
            if (k-left)%3 == 1:
                wall.fill(RIBBON[1], (k, MAIN-49, 1, 2))
            elif (k-left)%3 == 2 and rng.random() < .5:
                wall.fill(RIBBON[2], (k, MAIN-47, 1, 2))
        wall.fill(CORNICE, (left, MAIN-45, span, 1))
    for k in range(5):                             # The lights behind the raised parapet.
        x = at(PORCH[0]+4.5+6.7*k)
        wall.fill(RIBBON_FRAME, (x, MAIN-48, 3, 2))
        wall.fill(RIBBON[2], (x, MAIN-48, 2, 1))
    for column in range(width):
        z = _cornice(EAST+(column+.5)*(WEST-EAST)/width)
        wall.fill(TILE, (column, MAIN-z+2, 1, z-OLD+1))
        wall.fill(CORNICE, (column, MAIN-z, 1, 2))
        wall.fill(CORNICE_SHADE, (column, MAIN-z+2, 1, 1))
    wall.fill(CORNICE, (0, 0, width, 1))
    wall.fill("#cabfb7", (0, 1, width, 1))
    wall.fill(STEEL, (at(PORCH[0]-1), 1, 1, 12))   # A rain pipe on the new wall.
    for x0, x1 in BAYS:
        left, span = at(x0), at(x1)-at(x0)
        for low, high in (LOWER, UPPER):
            wall.fill((0, 0, 0, 0), (left, MAIN-high, span, high-low))
            wall.fill(TILE_JOINT, (left, MAIN-high-1, span, 1))
            wall.fill(TILE_LIGHT, (left, MAIN-low, span, 1))
    left, span = at(PORCH[0]), at(PORCH[1])-at(PORCH[0])
    wall.fill((0, 0, 0, 0), (left, MAIN-UPPER[1], span, UPPER[1]))
    wall.fill(TILE_JOINT, (left, MAIN-UPPER[1]-1, span, 1))
    for x in (EAST, *(x for bay in BAYS for x in bay), *PORCH, WEST):
        edge = min(width-1, max(0, at(x)))         # Crisp arrises make the piers stand out.
        if x in (BAYS[0][0], BAYS[1][0], BAYS[2][0], BAYS[3][0], PORCH[0]):
            wall.fill(TILE_ROW, (edge-1, MAIN-OLD+6, 1, OLD-6))
        elif x not in (EAST, WEST):
            wall.fill(TILE_LIGHT, (edge, MAIN-OLD+6, 1, OLD-6))
    wall.fill(TILE_JOINT, (0, MAIN-1, width, 1))
    return wall


def _bay(width, rng, units=()):
    """The set-back wall of one bay, with two storeys of divided windows."""
    wall = _courses(width, UPPER[1], rng, (INNER, INNER_ROW, "#bea198", INNER_DARK), 40)
    top = UPPER[1]
    for sill, storey in ((8, 0), (27, 1)):
        y = top-sill
        _sash(wall, 1, y-5, width-2, 5, rng, frame=INNER_DARK)
        wall.fill(LEDGE, (0, y-7, width, 1))
        wall.fill(LEDGE_SHADE, (0, y-6, width, 1))
        _sash(wall, 1, y-9, width-2, 2, rng, frame=INNER_DARK)
        wall.fill(LEDGE_SHADE, (1, y, width-2, 1))
        for floor, x in units:
            if floor == storey:
                _unit(wall, x, y-5)
    return wall


def _porch(width, rng):
    """The wall behind the balcony: bronze doors, then five slim windows."""
    wall = _courses(width, UPPER[1], rng, (INNER, INNER_ROW, "#bea198", INNER_DARK), 40)
    top = UPPER[1]
    at = lambda x: round((x-PORCH[0])*width/(PORCH[1]-PORCH[0]))
    for k in range(5):
        x = at(PORCH[0]+2.5+7*k)
        wall.fill(GLASS, (x, top-33, 3, 9))
        wall.fill(PANES[k % 3], (x, top-32, 2, 7))
        wall.fill(GLINT, (x, top-33, 1, 3))
        wall.fill(INNER_DARK, (x, top-28, 3, 1))
        wall.fill(LEDGE_SHADE, (x, top-24, 3, 1))
    for x in (at(73.5), at(101.5)):                # Tall side lights next to the doors.
        wall.fill(GLASS, (x, top-17, 3, 10))
        wall.fill(PANES[1], (x, top-17, 2, 9))
        wall.fill(GLINT, (x, top-17, 1, 4))
        wall.fill(INNER_DARK, (x, top-12, 3, 1))
    left, right = at(80), at(99)
    wall.fill(BRONZE_DARK, (left, top-18, right-left, 18-FLOOR))
    for x in range(left+1, right-1):
        leaf, part = divmod(x-left-1, 4)
        if part == 3:
            continue
        glass = DOOR_GLASS[leaf % 3]
        wall.fill(glass, (x, top-13, 1, 13-FLOOR))
        wall.fill(tone(glass, 1.25), (x, top-13, 1, 3 if part else 5))
    for x in range(left, right, 4):
        wall.fill(BRONZE, (x, top-14, 1, 14-FLOOR))
    wall.fill(BRONZE, (left, top-14, right-left, 1))
    wall.fill(NOTICE, (left+6, top-12, 2, 2))
    return wall


def _blank_end(width, rng):
    """The old east end's north side: four small high windows a storey."""
    wall = _courses(width, OLD, rng)
    for z in (28, 14):
        for x, w in ((4, 3), (10, 3), (14, 4), (19, 4)):
            wall.fill(TILE_JOINT, (x-1, OLD-z-4, w+2, 5))
            wall.fill(GLASS, (x, OLD-z-3, w, 3))
            wall.fill(rng.choice(PANES), (x, OLD-z-3, w-1, 2))
            wall.fill(GLINT, (x, OLD-z-3, 1, 1))
        wall.fill(TILE_JOINT, (0, OLD-z-7, width, 1))
    _unit(wall, 23, OLD-15)
    wall.fill(TILE_ROW, (0, OLD-8, width, 1))
    wall.fill(CORNICE, (0, 0, width, 2))
    wall.fill(CORNICE_SHADE, (0, 2, width, 1))
    wall.fill(WHITE, (0, 0, 1, OLD))               # The white render turns the corner.
    wall.fill(TILE_JOINT, (0, OLD-1, width, 1))
    return wall


def _ivy(wall, root, reach, rng):
    """A climber: bare stems near the ground that spread into leaves."""
    width, height = wall.get_size()
    for _ in range(reach//3):
        x, y = root+rng.randint(-2, 2), height-4
        while y > height-reach and 0 < x < width-1:
            wall.fill(rng.choice(IVY), (x, y, 1, 1))
            if y < height-reach*.45 and rng.random() < .5:
                wall.fill(rng.choice(IVY), (x+rng.choice((-1, 1)), y, rng.randint(1, 2), 1))
            x += rng.choice((-1, 0, 0, 0, 1))
            y -= 1


def _blind_hall(width, rng):
    """The low hall's windowless wall: ivy below a course of upright tiles."""
    wall = _courses(width, LOW, rng)
    wall.fill(TILE_ROW, (0, 2, width, 6))
    for x in range(1, width, 2):                   # Soldier courses near the top.
        wall.fill(TILE, (x, 3, 1, 4))
    wall.fill(TILE_JOINT, (0, 7, width, 1))
    for x in (round(width*.36), round(width*.72)):
        wall.fill(TILE_JOINT, (x, 3, 1, LOW-3))
    for at, reach in ((.07, 14), (.14, 12), (.25, 11), (.5, 25), (.56, 23)):
        _ivy(wall, round(width*at), reach, rng)
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(COPING_SHADE, (0, 2, width, 1))
    wall.fill(TILE_JOINT, (0, LOW-1, width, 1))
    return wall


def _render(width, height, rng):
    """Weathered white render with a light coping."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(WHITE)
    for _ in range(width*height//34):
        wall.fill(rng.choice((WHITE_LIGHT, WHITE_ROW, WHITE_ROW)),
                  (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    for _ in range(width//6):
        wall.fill(STAIN, (rng.randrange(width), 2, 1, rng.randrange(3, 10)))
    wall.fill(WHITE_LIGHT, (0, 0, width, 1))
    wall.fill(WHITE_SHADE, (0, 1, width, 1))
    wall.fill(WHITE_SHADE, (0, height-1, width, 1))
    return wall


def _east_end(width, rng):
    """The white east end: three windows above, two barred ones and a door."""
    wall = _render(width, OLD, rng)
    per = width/34
    for d in (27, 17.5, 8.6):                      # The wall is steep here, so few and plain parts.
        x = round((34-d)*per)
        wall.fill(WHITE_SHADE, (x-1, OLD-35, 5, 9))
        wall.fill(GLASS, (x, OLD-34, 3, 7))
        wall.fill("#66747b", (x, OLD-34, 2, 7))
        wall.fill("#8fa3ab", (x, OLD-31, 1, 3))
        wall.fill(LEDGE, (x, OLD-32, 3, 1))
        wall.fill(WHITE_LIGHT, (x, OLD-27, 3, 1))
    for d in (27, 17.5):
        x = round((34-d)*per)
        wall.fill(GLASS, (x, OLD-18, 4, 9))
        for k in (0, 2):                           # Bars.
            wall.fill("#8b9690", (x+k, OLD-18, 1, 9))
        wall.fill("#8b9690", (x, OLD-13, 4, 1))
        wall.fill(WHITE_LIGHT, (x, OLD-9, 4, 1))
    x = round((34-9)*per)                          # Papered double doors.
    wall.fill(DOORWAY, (x, OLD-17, 4, 12))
    wall.fill("#b9c3c4", (x+1, OLD-16, 1, 5))
    wall.fill("#a6b1b3", (x+3, OLD-16, 1, 5))
    wall.fill(STAIN, (round(width*.3), 3, 1, OLD-12))
    return wall


def _stair_end(width, height, rng):
    """The stair tower's east side: a window to each landing above a door.

    The old end hides the half next to it, so the door and the hooded window
    stand a step further left than they really do.
    """
    wall = _render(width, height, rng)
    for x, z, w, h in ((width//2-1, 48, 2, 6), (2, 27, 4, 7)):
        wall.fill(WHITE_SHADE, (x-1, height-z-h-1, w+2, h+2))
        wall.fill(GLASS, (x, height-z-h, w, h))
        wall.fill("#66747b", (x, height-z-h, w-1, h-1))
    wall.fill("#8f8371", (1, height-14, 6, 14))    # Glazed double doors.
    wall.fill("#d3cdbe", (2, height-13, 4, 13))
    wall.fill("#7f8a87", (2, height-12, 1, 7))
    wall.fill("#7f8a87", (4, height-12, 1, 7))
    return wall


def _shoulder_end(width, rng):
    """The lower bay beside the tower, one small window a storey."""
    wall = _render(width, OLD, rng)
    x = max(1, width//2-1)
    for z in (27, 8):
        wall.fill(WHITE_SHADE, (x-1, OLD-z-7, 4, 8))
        wall.fill(GLASS, (x, OLD-z-6, 2, 6))
        wall.fill(PANES[1], (x, OLD-z-5, 1, 4))
    return wall


def _hall_end(width, rng):
    """The rear hall's east wall with its shutter door."""
    wall = _render(width, HALL, rng)
    x, span = width-12, 8
    wall.fill(WHITE_SHADE, (x-1, HALL-16, span+2, 16))
    wall.fill(SHUTTER, (x, HALL-15, span, 15))
    for y in range(HALL-14, HALL, 2):
        wall.fill(SHUTTER_ROW, (x, y, span, 1))
    _unit(wall, x-7, HALL-9)
    return wall


def _board(width):
    """加速器館 in white on black, above a line of smaller English."""
    board = pygame.Surface((width, 7), pygame.SRCALPHA)
    board.fill(BOARD)
    for k, glyph in enumerate(("11 11 11", "01 11 10", "11 10 11", "10 11 11")):
        for y, row in enumerate(glyph.split()):
            for x, bit in enumerate(row):
                if bit == "1":
                    board.fill(LETTER, (1+3*k+x, 1+y, 1, 1))
    for x in range(1, width-1):
        if x % 5:
            board.fill("#8f9694", (x, 5, 1, 1))
    return board


# -- The building -----------------------------------------------------------

class _Laboratory:
    def __init__(self, shape, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "accelerator")))
        east, west = pygame.Vector2(OUTLINE[4]), pygame.Vector2(OUTLINE[3])
        self.along = (west-east).normalize()
        self.inward = self.along.rotate(-90)
        self.corner = east
        length, depth = east.distance_to(west), 161
        self.canvas = PlanCanvas(shape, (east, west, west+self.inward*depth, east+self.inward*depth),
                                 headroom=TOWER+20)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        self.width = length
        self.corners = [self.plan(p) for p in OUTLINE]
        self.divide()

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.side_door()
        self.awnings()
        self.vent_pipes()
        self.approach()
        self.beds()
        self.old_end()
        self.tower()
        self.shoulder()
        self.front_wing()
        self.low_hall()
        self.core()
        self.rear_wing()
        self.hall()
        return self.canvas.props

    # -- Plan

    def plan(self, point):
        offset = pygame.Vector2(point)-self.corner
        return offset.dot(self.along), offset.dot(self.inward)

    def zone(self, x0, x1, d0, d1):
        """The part of the footprint between two plan stations each way."""
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        corners = ((x0, d0), (x1, d0), (x1, d1), (x0, d1))
        pygame.draw.polygon(image, "white", [self.corner+self.along*x+self.inward*d for x, d in corners])
        return self.mask.overlap_mask(pygame.mask.from_surface(image), (0, 0))

    def divide(self):
        """Share every footprint pixel out between the roofs."""
        rest = self.mask.copy()

        def take(*spans):
            part = pygame.Mask(rest.get_size())
            for span in spans:
                part.draw(self.zone(*span), (0, 0))
            part = part.overlap_mask(rest, (0, 0))
            rest.erase(part, (0, 0))
            return part

        start, stop = STAIR
        self.wing = take((EAST, WEST, -4, FRONT))
        self.end = take((-9, EAST, -4, start))
        self.stair = take((-9, EAST, start, stop))
        self.bay = take((-9, EAST, stop, REAR+1))
        self.loft = take((EAST, LOFT, FRONT, REAR), (WEST, LOFT, start, REAR))
        self.bed = take((WEST, 240, -4, SETBACK))
        self.low = take((WEST, 240, SETBACK, start))
        self.rest = rest

    # -- Shared drawing

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def stand(self, a, b, texture, height, light=1.0):
        """``texture(width, rng)`` draws the wall in screen columns."""
        c = self.canvas
        width = c.span(a, b)
        if width <= 0:
            return
        face = texture(width, self.rng)
        # A steep wall drops more than a row from column to column: repeat its
        # first rows below the roof and its last one at the foot.
        fall = abs(c.at(*b).y-c.at(*a).y)/width
        lap, foot = LAP+math.ceil(fall), 1 if fall > 1 else 0
        wall = pygame.Surface((width, height+lap+foot), pygame.SRCALPHA)
        for y in range(lap):
            wall.blit(face, (0, y), (0, 0, width, 1))
        for y in range(foot):
            wall.blit(face, (0, lap+height+y), (0, height-1, width, 1))
        wall.blit(face, (0, lap))
        c.sheet(shade(wall, light) if light != 1 else wall, a, b, height+lap)
        self.trim(height, lap)
        self.emit(c.flush_wall, a, b)

    def trim(self, height, lap):
        """Drop spare rows that stick out beyond the roof instead of hiding."""
        c = self.canvas
        left, top = round(c.offset.x), round(c.offset.y)-height
        allowed = pygame.Mask(c.ink.get_size())
        for k in range(-1, height+lap+3):
            allowed.draw(self.mask, (left, top+k))
        allowed.invert()
        allowed.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def deck(self, roof, z, color, flecks, share=20):
        c, rng = self.canvas, self.rng
        c.stamp(roof, z, color)
        self.scatter(roof, z, flecks, share)

    def scatter(self, roof, z, flecks, share):
        c, rng = self.canvas, self.rng
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//share):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def roofline(self, roof, z, rim, inner, *higher, width=2):
        """A level parapet, except where the roof meets a ``higher`` part."""
        c = self.canvas
        c.clip(roof, z)
        whole = roof.copy()
        for part in higher:
            whole.draw(part, (0, 0))
        core = inset(whole, width)
        face = core.overlap_mask(roof, (0, 0))
        face.erase(core, (0, 2))
        edge = roof.copy()
        edge.erase(core, (0, 0))
        c.stamp(face, z, inner)
        c.stamp(edge, z, rim)

    def slab(self, color, x0, x1, d0, d1, z):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def box(self, x0, x1, d0, d1, z, up, top, side, shadow=None):
        """A level box: its east and north sides face the viewer."""
        c = self.canvas
        if shadow:
            c.face(shadow, *[(x+2, d+.5, z) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))])
        c.face(side, (x0, d1, z), (x0, d0, z), (x0, d0, z+up), (x0, d1, z+up))
        c.face(tone(side, .88), (x0, d0, z), (x1, d0, z), (x1, d0, z+up), (x0, d0, z+up))
        self.slab(top, x0, x1, d0, d1, z+up)

    def vent(self, x, d, z, color=AC):
        """A small capped pipe or fan on a roof."""
        u, v = self.canvas.point(x, d, z)
        ink = self.canvas.ink
        ink.fill(PIPE_SHADE, (u-1, v+1, 5, 1))
        ink.fill(AC_SHADE, (u-1, v-1, 4, 2))
        ink.fill(color, (u-1, v-3, 4, 2))
        ink.fill(AC_FAN, (u, v-1, 2, 1))

    def shrub(self, x, d, size, z=0, colors=LEAVES):
        ink, rng = self.canvas.ink, self.rng
        u, v = self.canvas.point(x, d, z)
        tall = max(3, size*3//4)
        pygame.draw.ellipse(ink, colors[2], (u-size//2, v-tall, size, tall+1))
        pygame.draw.ellipse(ink, colors[0], (u-size//2, v-tall, size-1, tall-1))
        for _ in range(size*tall//6):
            a, b = rng.gauss(-.5, size/5), rng.gauss(-tall*.6, tall/6)
            if abs(a) < size/2-1 and -tall < b < -1:
                ink.fill(rng.choice((colors[1], colors[1], colors[3])), (round(u+a), round(v+b), 1, 1))

    def blotch(self, x, d, z, size, colors, count):
        """A soft stain, kept to the roof by the clip that follows."""
        c, rng = self.canvas, self.rng
        for _ in range(count):
            c.ink.fill(rng.choice(colors), (*c.point(rng.gauss(x, size), rng.gauss(d, size), z), rng.randint(2, 5), 1))

    # -- Beside the walls

    def side_door(self):
        """The canopy, and the curved white parapet in front of the door."""
        c, reach, bend, stop = self.canvas, -8, 6, 14
        # The slab hangs above the parapet, so it goes first.
        self.box(-6, .5, 1, 11, 20, 3, CONCRETE_LIGHT, CONCRETE)
        c.line(CONCRETE_SHADE, (-6, 11, 20), (-6, 1, 20))
        c.line(CONCRETE_SHADE, (-6, 1, 20), (0, 1, 20))
        self.box(-4.5, -1.5, 7, 10.5, 23, 4, AC, "#c9c6bd")
        u, v = c.point(-4.5, 8.6, 25)
        c.ink.fill(AC_FAN, (u, v-1, 1, 2))
        self.emit(c.flush_wall, (0, 12), (0, 0))
        c.face(STAIN, (reach, stop, 1), (reach, 0, 5), (0, 0, 5), (0, stop, 1))
        crest = [(reach, 0, 10), (reach, bend, 10), (reach, bend+3, 9), (reach, stop-2, 6), (reach, stop, 3)]
        c.face(WHITE, (reach, stop, 0), (reach, 0, 0), *crest)
        c.face(tone(WHITE, .86), (reach, 0, 0), (0, 0, 0), (0, 0, 10), (reach, 0, 10))
        for a, b in zip(crest, crest[1:]):
            c.line(WHITE_LIGHT, a, b)
        c.line(WHITE_LIGHT, crest[0], (0, 0, 10))
        c.line(WHITE_SHADE, (reach, stop, 0), (reach, 0, 0))
        c.line(tone(WHITE_SHADE, .88), (reach, 0, 0), (0, 0, 0))
        u, v = c.point(reach, 1.5, 7)
        c.ink.fill(PLATE, (u-1, v-1, 2, 2))
        self.emit(c.flush_wall, (0, stop), (0, 0))

    def awnings(self):
        """Green hoods over the two barred windows, and a rusty one upstairs."""
        c = self.canvas
        for d in (20.5, 11):
            c.face(AWNING, (-1, d+7, 20), (-1, d, 20), (-3.5, d, 18), (-3.5, d+7, 18))
            c.line(AWNING_LIGHT, (-1, d+7, 20), (-1, d, 20))
            c.line(AWNING_DARK, (-3.5, d+7, 18), (-3.5, d, 18))
        self.emit(c.flush_wall, (0, 30), (0, 10))
        x = self.corners[7][0]
        c.face("#93705f", (x, 55, 37), (x, 47, 37), (x-3, 47, 35), (x-3, 55, 35))
        c.line("#6a4c40", (x-3, 55, 35), (x-3, 47, 35))
        self.emit(c.flush_wall, (x, 56), (x, 46))

    def vent_pipes(self):
        """Two fat ducts climb the blank end and bend back over its roof."""
        c = self.canvas
        for x, foot, top in ((PIPES[0], 16, OLD+5), (PIPES[1], 13, OLD+8)):
            for shift, color in ((-1.3, PIPE_LIGHT), (0, PIPE), (1.3, PIPE_SHADE)):
                c.line(color, (x+shift, -2, foot), (x+shift, -2, top))
            for shift, color in ((0, PIPE_SHADE), (1, PIPE), (2, PIPE_LIGHT)):
                c.line(color, (x-1, -2, top+shift), (x-1, 4, top+shift))
            if foot > 14:                          # The lower end turns into a window.
                for shift, color in ((0, PIPE_SHADE), (1, PIPE), (2, PIPE_LIGHT)):
                    c.line(color, (x-3, -2, foot+shift-1), (x, -2, foot+shift-1))
            for z in (24, 34):
                c.line(PIPE_SHADE, (x-1.3, -2, z), (x+1.3, -2, z))
            self.emit(c.flush_wall, (x-4, -2), (x+3, -2))

    def approach(self):
        """Steps to the entrance, and the railed ramp that climbs beside them."""
        c, near, far = self.canvas, -8, -4
        left, right = STEPS
        start, landing = RAMP
        up = lambda x: FLOOR*min(1, max(0, (x-start)/(landing-start)))
        for x in range(38, 72, 7):                 # Bushes in the bed behind the ramp.
            self.shrub(x, -2.2, self.rng.choice((6, 7, 8)))
        c.face(PAVING, (start, near, 0), (landing, near, FLOOR), (landing, far, FLOOR), (start, far, 0))
        self.slab(PAVING, landing, left, near, 0, FLOOR)
        c.line(PAVING_LIGHT, (start, far, 0), (landing, far, FLOOR))
        self.railing([(start+3, far), (landing, far)], up)
        c.face(PAVING_SHADE, (start, near, 0), (left, near, 0), (left, near, FLOOR), (landing, near, FLOOR))
        c.line(PAVING_LIGHT, (start, near, 0), (landing, near, FLOOR))
        c.line(PAVING_LIGHT, (landing, near, FLOOR), (left, near, FLOOR))
        self.railing([(left, 0), (left, near)], lambda x: FLOOR)
        self.railing([(start, near), (landing, near), (left, near)], up)
        self.emit(c.flush_wall, (start, near), (left, near))
        wall = right+3                             # The tiled cheek west of the steps.
        self.flight(left, right, near)
        c.face(tone(TILE, 1.02), (right, 0, FLOOR), (right, near, 0), (right, near, 4), (right, near/2, 8), (right, 0, 10))
        c.face(TILE_ROW, (right, near, 0), (wall, near, 0), (wall, near, 4), (right, near, 4))
        for a, b in (((0, 10), (near/2, 8)), ((near/2, 8), (near, 4))):
            c.face(CORNICE, (right, *a), (wall, *a), (wall, *b), (right, *b))
        self.emit(c.flush_wall, (left, 0), (wall, 0))

    def flight(self, left, right, near, treads=4):
        """Broad steps: a pale nosing and a dark riser to each tread.

        Every pixel is traced back to its depth on the slope, which keeps the
        steps even where lines drawn one by one would break up.
        """
        c = self.canvas
        outline = [c.point(*p) for p in ((left, near, 0), (right, near, 0), (right, 0, FLOOR), (left, 0, FLOOR))]
        image = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", outline)
        slope = self.inward+pygame.Vector2(0, FLOOR/near)
        top = pygame.Vector2(c.at(left, 0, FLOOR))
        for box in pygame.mask.from_surface(image).get_bounding_rects():
            for u in range(box.left, box.right):
                for v in range(box.top, box.bottom):
                    if image.get_at((u, v)).a:
                        d = self.along.cross(pygame.Vector2(u, v)-top)/self.along.cross(slope)
                        step = d/near*treads
                        part = step % 1 if step > 1 else max(step, .5)  # No riser at the door.
                        c.ink.set_at((u, v), pygame.Color(
                            PAVING_SHADE if part < .26 else PAVING_LIGHT if part > .72 else PAVING))

    def railing(self, path, up):
        """Steel posts below a handrail, five pixels high."""
        c = self.canvas
        for (x0, d0), (x1, d1) in zip(path, path[1:]):
            count = max(1, round(math.hypot(x1-x0, d1-d0)/3.9))
            for k in range(count+1):
                x, d = x0+(x1-x0)*k/count, d0+(d1-d0)*k/count
                c.line(STEEL_SHADE, (x, d, up(x)), (x, d, up(x)+4))
        for (x0, d0), (x1, d1) in zip(path, path[1:]):
            c.line(STEEL, (x0, d0, up(x0)+5), (x1, d1, up(x1)+5))

    def beds(self):
        """Brick flower beds below the blank walls, the board and a tree."""
        c, rng = self.canvas, self.rng
        x, d, z = 151, -7, 3                       # The board from the campus map photograph.
        for post in (x, x+16.5):
            c.line(BOARD, (post, d, 0), (post, d, z+7))
        self.canvas.sheet(_board(c.span((x, d), (x+16.7, d))), (x, d), (x+16.7, d), z+7)
        self.emit(c.flush_wall, (x, d), (x+16.7, d))
        tree = tree_prop(0, 0, "樹木", seed_for("accelerator-lawn"), 11)
        # Its soft ground shadow would leave a hole in the bed, so keep solid pixels.
        pygame.mask.from_surface(tree.image, 250).to_surface(
            c.ink, setsurface=tree.image, unsetcolor=None, dest=tree.rect.move(c.point(142, -1.6, 4)))
        self.emit(c.flush_wall, (134, -6), (150, -6))
        for x0, x1, back, bushes in ((2, 29, 0, (6, 13, 21, 26)), (109, WEST, 0, (113, 121, 128, 134)),
                                     (WEST, self.width, SETBACK, (149, 168, 173, 181, 190, 199, 207))):
            front, z = -4.5, 4
            self.slab(SOIL, x0, x1, front, back, z)
            for _ in range(round((x1-x0)*3)):
                spot = rng.uniform(x0+1, x1-1), rng.uniform(front+1, back)
                c.ink.fill(rng.choice((LEAVES[0], LEAVES[0], LEAVES[1], LEAVES[2], "#7d6a4d")),
                           (*c.point(*spot, z+rng.randint(0, 1)), rng.randint(1, 2), 1))
            for x in bushes:
                self.shrub(x, rng.uniform(-2, -.5), rng.choice((5, 6, 7)), z)
            for a, b, light in (((x0, back), (x0, front), 1.08), ((x0, front), (x1, front), 1)):
                c.face(tone(BRICK, light), (*a, 0), (*b, 0), (*b, z), (*a, z))
                c.line(tone(BRICK_JOINT, light), (*a, 1), (*b, 1))
                c.line(BRICK_LIGHT, (*a, z), (*b, z))
            for x in range(round(x0)+3, round(x1)-1, 5):
                c.line(BRICK_JOINT, (x, front, 2), (x, front, 3))
            self.emit(c.flush_wall, (x0, front), (x1, front))

    # -- The blocks

    def old_end(self):
        """The two-storey end that kept its old height."""
        c, z = self.canvas, OLD
        self.deck(self.end, z, PALE, PALE_FLECKS)
        self.slab(METAL, 2, 7, 2, 34, z)           # A metal strip beside the parapet.
        c.line(SEAM_DARK, (7, 2, z), (7, 34, z))
        self.blotch(31, 18, z, 2.5, BLUSH, 14)
        self.blotch(33, 28, z, 2, RUST, 9)
        self.roofline(self.end, z, RIM, PALE_SHADE, self.wing, self.stair)
        self.vent(20, 22, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[5], (0, 0), _east_end, z)
        self.stand((0, 0), (EAST, 0), _blank_end, z, .95)

    def tower(self):
        c, (start, stop) = self.canvas, STAIR
        self.deck(self.stair, TOWER, GRAVEL, GRAVEL_FLECKS)
        self.blotch(22, 46, TOWER, 4, (GRAVEL_STAIN, "#bdb4a6"), 24)
        self.roofline(self.stair, TOWER, RIM, RIM_SHADE)
        self.vent(25, 44, TOWER)
        self.emit(c.flush_roof, TOWER)
        x = self.corners[6][0]
        self.stand((x-.4, stop), (x, start), lambda w, rng: _stair_end(w, TOWER, rng), TOWER)
        self.stand((x, start), (EAST, start), self.stair_side, TOWER, .93)

    @staticmethod
    def stair_side(width, rng):
        wall = _render(width, TOWER, rng)
        middle = width//2-2
        wall.fill(WHITE_SHADE, (middle-1, 5, 6, 7))
        _sash(wall, middle, 6, 4, 5, rng)
        return wall

    def shoulder(self):
        c, z = self.canvas, OLD
        self.deck(self.bay, z, GRAVEL, GRAVEL_FLECKS)
        c.line(GRAVEL_STAIN, (14, 63, z), (34, 63, z), 2)
        self.roofline(self.bay, z, RIM, RIM_SHADE, self.stair, self.loft)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[7], (self.corners[6][0]-.4, STAIR[1]), _shoulder_end, z)
        self.stand(self.corners[9], self.corners[8], lambda w, rng: _render(w, z, rng), z, .97)
        # The stub of wall between this bay and the rear hall.
        self.stand((self.corners[10][0], REAR), (EAST, REAR), lambda w, rng: _render(w, z, rng), z)

    def front_wing(self):
        """The third storey's roof, the tiled front and what its recesses show."""
        c, z = self.canvas, MAIN
        self.deck(self.wing, z, TAN, TAN_FLECKS, 14)
        for x, d, size, count in ((108, 9, 4, 34), (69, 7, 5, 46), (46, 13, 4, 30), (120, 28, 6, 24), (80, 32, 5, 20)):
            self.blotch(x, d, z, size, (TAN_STAIN, "#bba68d"), count)
        self.roofline(self.wing, z, RIM, RIM_SHADE)
        self.vent(70, 31, z)
        self.vent(104, 5, z, WHITE_LIGHT)
        self.vent(77, 5, z, WHITE_LIGHT)
        self.emit(c.flush_roof, z)
        self.balcony()
        self.stand((EAST, 0), (WEST, 0), _front, z, .95)
        units = ((), ((0, 1), (0, 8), (1, 7)), (), ((1, 6),))
        for (x0, x1), own in zip(BAYS, units):
            for low, _ in (LOWER, UPPER):
                self.slab(TILE_LIGHT if low > 9 else SOIL, x0, x1, 0, REVEAL, low)
            self.reveal(x1, REVEAL, LOWER[0], UPPER[1])
            self.emit(c.flush_wall, (x0, 0), (x1, 0))
            self.stand((x0-2, REVEAL), (x1, REVEAL), lambda w, rng: _bay(w, rng, own), UPPER[1], .9)
        x0, x1 = PORCH
        self.slab(FLOORING, x0, x1, 0, RECESS, FLOOR)
        self.reveal(x1, RECESS, FLOOR, UPPER[1])
        self.emit(c.flush_wall, (x0, 0), (x1, 0))
        self.stand((x0, RECESS), (x1, RECESS), _porch, UPPER[1], .92)
        # The new storey's end shows above the old roof next to it.
        self.stand((EAST, FRONT), (EAST, 0), lambda w, rng: _render(w, z, rng), z)

    def reveal(self, x, depth, low, high):
        """The side of a pier that faces east, into its recess."""
        c = self.canvas
        c.face(tone(TILE, .86), (x, depth, low), (x, 0, low), (x, 0, high), (x, depth, high))
        c.line(tone(TILE, .74), (x, depth, low), (x, depth, high))

    def balcony(self):
        """The tiled box over the doors, level with the piers."""
        c, (x0, x1) = self.canvas, BALCONY
        low, high = 19, 25
        for z in range(low, high):
            c.line(tone(TILE if z % 2 else TILE_ROW, .95), (x0, 0, z), (x1, 0, z))
        self.slab(tone(TILE_LIGHT, 1.02), x0, x1, 0, RECESS, high)
        self.slab(FLOORING, x0+1.5, x1-1.5, 1.6, RECESS, high)
        c.face(TILE_LIGHT, (x0, RECESS, low), (x0, 0, low), (x0, 0, high), (x0, RECESS, high))
        c.line(CORNICE, (x0, 0, high), (x1, 0, high))
        c.line(INNER_DARK, (x0, 0, low), (x1, 0, low))
        self.emit(c.flush_wall, (x0, 0), (x1, 0))

    def low_hall(self):
        c, z = self.canvas, LOW
        self.deck(self.low, z, SHEET, SHEET_FLECKS)
        self.slab(SEAM_DARK, WEST, WEST+7, SETBACK, 36, z)     # The taller wing's shade.
        self.slab(SEAM, WEST+7, WEST+8.5, SETBACK, 36, z)
        for x in (172, 190):
            c.line(SEAM, (x, 4, z), (x, 33, z))
        for d in (23, 26, 29):
            c.line(SEAM, (173, d, z), (206, d, z))
        self.blotch(167, 27, z, 3, BLUSH+RUST[:1], 26)
        self.roofline(self.low, z, "#fdfdfb", SEAM, self.wing, self.loft, self.rest)
        self.vent(203, 13, z)
        self.emit(c.flush_roof, z)
        self.stand((WEST, SETBACK), (self.width, SETBACK), _blind_hall, z, .95)

    def core(self):
        """The dark-roofed stair and lift core in the middle."""
        c, (x0, x1, d0, d1) = self.canvas, CORE
        self.slab(RIM, x0, x1, d0, d1, TOWER)
        self.slab(SLATE, x0+2, x1-2, d0+2, d1-2, TOWER)
        self.vent(x0+5, d1-11, TOWER)
        self.emit(c.flush_roof, TOWER)
        for a, b, light in (((x0, d1), (x0, d0), 1), ((x0, d0), (x1, d0), .93)):
            wall = _render(c.span(a, b), TOWER-OLD+2, self.rng)
            c.sheet(shade(wall, light), a, b, TOWER)
            self.emit(c.flush_wall, a, b)

    def rear_wing(self):
        c, z = self.canvas, OLD
        self.deck(self.loft, z, GRAVEL, GRAVEL_FLECKS)
        for x, d, size, count in ((66, 64, 7, 70), (88, 70, 8, 60), (112, 69, 7, 50), (128, 62, 5, 30), (52, 56, 6, 24)):
            self.blotch(x, d, z, size, (GRAVEL_STAIN, "#c4bbaa"), count)
        self.slab("#9c9d98", CORE[1], CORE[1]+7, FRONT, CORE[3], z)     # The core's shadow.
        self.roofline(self.loft, z, RIM, RIM_SHADE, self.wing, self.bay, self.stair)
        u, v = c.point(131, 66, z)                 # A round cooling tower.
        for k in range(5):
            pygame.draw.ellipse(c.ink, METAL if k < 4 else STEEL, (u-5, v-3-k, 11, 8))
        pygame.draw.ellipse(c.ink, AC_FAN, (u-3, v-6, 7, 5))
        self.vent(148, 60, z)
        self.emit(c.flush_roof, z)
        self.stand((WEST, STAIR[0]), (LOFT, STAIR[0]), lambda w, rng: _render(w, z, rng), z, .93)

    def hall(self):
        """The accelerator hall's white sheets around a blue skylight."""
        c, z = self.canvas, HALL
        self.deck(self.rest, z, SHEET, SHEET_FLECKS, 26)
        for x in (66, 87, 108, 129, 151, 173, 191):
            start = REAR if x < LOFT else STAIR[0]
            c.line(SEAM_DARK, (x, start, z), (x, 159, z))
            c.line("#ffffff", (x+1, start, z), (x+1, 159, z))
        for a, b in (((173, 112), (141, 112)), ((190, 36), (206, 36)), ((66, 98), (87, 98))):
            c.line(SEAM_DARK, (*a, z), (*b, z))
        self.slab(METAL, 148, 152, 79, 92, z)
        self.slab(SEAM, LOFT, LOFT+6, STAIR[0], REAR+3, z)     # Shade of the rear wing.
        for x, d, size, colors, count in ((139, 88, 5, RUST, 60), (141, 117, 4, RUST, 40), (197, 124, 5, BLUSH, 60),
                                          (98, 126, 3, BLUSH, 16), (202, 100, 3, BLUSH, 10)):
            self.blotch(x, d, z, size, colors, count)
        self.skylight(z)
        self.roofline(self.rest, z, "#fdfdfb", SEAM, self.low, self.loft, self.bay)
        self.skylight(z)
        for x, d in ((78, 98), (151, 99), (203, 78), (204, 105), (52, 112)):
            self.vent(x, d, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[11], self.corners[10], _hall_end, z)
        self.stand(self.corners[2], self.corners[1], lambda w, rng: _render(w, z, rng), z, .93)

    def skylight(self, z):
        """A blue gabled sheet whose ridge runs back from the front."""
        c, (x0, x1, d0, d1) = self.canvas, SKYLIGHT
        ridge, eave, top = (x0+x1)/2, z+3, z+8
        self.slab(SEAM_DARK, x0+2, x1+4, d0, d1+1, z)
        c.face(BLUE, (ridge, d0, top), (x1, d0, eave), (x1, d1, eave), (ridge, d1, top))
        c.face(BLUE_LIGHT, (x0, d0, eave), (ridge, d0, top), (ridge, d1, top), (x0, d1, eave))
        for k in range(1, 6):
            for x, height, color in ((x0+(ridge-x0)*k/6, eave+5*k/6, tone(BLUE_LIGHT, .92)),
                                     (x1-(x1-ridge)*k/6, eave+5*k/6, tone(BLUE, .9))):
                c.line(color, (x, d0, height), (x, d1, height))
        c.face(BLUE_DARK, (x0, d0, z), (x1, d0, z), (x1, d0, eave), (ridge, d0, top), (x0, d0, eave))
        c.face(tone(BLUE, .85), (x0, d1, z), (x0, d0, z), (x0, d0, eave), (x0, d1, eave))
        c.line(BLUE_RIDGE, (ridge, d0, top), (ridge, d1, top))
        c.line(BLUE_RIDGE, (x0, d0, eave), (ridge, d0, top))
        c.line(tone(BLUE_RIDGE, .85), (ridge, d0, top), (x1, d0, eave))
