"""慧齋: two storeys of pink brick tile wrapped round two paved courtyards.

NTHU Student Housing photos of the north wing (IMG_3252), the entrance
(IMG_3159, IMG_3154), both courtyards (IMG_3202, IMG_3239, IMG_3221) and the
recycling bins (IMG_3171):
https://sthousing.site.nthu.edu.tw/p/406-1254-13730,r1577.php?Lang=zh-tw
The roof follows the Google Maps satellite image.

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left. Seen from there, left to right:
- The east end is blank pink tile with a floodlight and a grey cabinet.
- The north-east wing has four bays between tiled piers. White casements carry
  their air conditioners below the sill; those on the ground floor are barred.
- The entrance hides in the corner behind that wing: a recess two storeys
  high with ribbon windows over white glass doors, a ramp with a steel rail,
  and red brick stairs climbing to the right along the wall.
- The west block's long wall of bedrooms, then the narrow washroom block.

Each courtyard is paved in pinkish-brown tile. Galleries run round it behind
dark pebble-dash parapets, with louvred doors in cream walls. The lounge
between the courtyards looks into the eastern one through sliding glass doors.

No picture shows the bedroom windows of the west block or the washroom
windows from outside. They repeat the photographed ones, placed from the
interior photos. The recess is drawn a little wider than it is, because the
wing in front would otherwise cover the doors.

Plan x runs west along the north fronts and d runs south into the building.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


PARAPET = 6
STOREY = 14
HEIGHT = PARAPET+2*STOREY+2
LAP = 2               # Spare rows of wall that tuck under the roof's edge.
CROWN = 12            # Headroom for the pipes and boxes on the roof.
NORTH_LIGHT = .9      # North fronts turn away from the light.

WINGS = 4             # Photographed bays of the north-east wing.
BEDROOMS = 5          # Bays along the west block's outer wall.
UPPER_SILL = PARAPET+7
SLAB = PARAPET+11     # The soldier course between the storeys.
LOWER_SILL = SLAB+10

RECESS = .70          # Share of the entrance wall taken by the recess.
RECESS_TOP = 7
RECESS_DEPTH = 6
FLOOR = 2
TREADS = 4
CLIMB = 6             # Rise of the brick stairs beside the entrance.

# Rows of a courtyard elevation.
ROOF_BAND = 8
RAIL_BAND = (15, 21)
WALK = 31

# Traced corners from building_art._rings: the outline, then each courtyard.
OUTLINE = {
    "south_a": (130.5, 27.7), "south_b": (144.5, 43.0),
    "south_c": (64.4, 109.2), "south_d": (76.1, 120.5),
    "south_e": (63.0, 132.8), "south_f": (80.7, 151.1),
    "east_a": (1.7, 217.0), "east_b": (13.2, 231.1),
    "east_c": (1.1, 241.2), "east_d": (55.8, 306.1),
    "wing_a": (70.2, 295.0), "wing_b": (79.6, 306.8), "wing_c": (131.6, 263.5),
    "corner_a": (125.0, 255.4), "corner_b": (136.9, 245.1),
    "entry_a": (128.1, 234.3), "entry_b": (155.5, 212.4),
    "west_a": (144.5, 199.5), "west_b": (218.0, 134.0),
    "wash_a": (225.0, 143.0), "wash_b": (240.0, 132.0), "wash_c": (177.5, 56.0),
    "wash_d": (194.5, 41.0), "wash_e": (162.5, .5),
}
WEST_COURT = {"a": (85.5, 149.3), "b": (164.6, 82.5), "c": (185.3, 107.0), "d": (107.4, 174.9)}
EAST_COURT = {"a": (35.2, 244.9), "b": (79.1, 207.3), "c": (100.8, 234.0), "d": (56.8, 271.3)}

TILE = "#d2b7a8"
TILE_LIGHT = "#e4d0c3"
TILE_DIM = "#c6a99a"
JOINT = "#bfa293"
STAIN = "#b79b8d"
FOOT = "#8b7468"
PIER = "#e0c9bb"
PIER_SHADE = "#a88c7f"
FRAME = "#f1eee2"
GLASS = "#56666b"
GLASS_LIGHT = "#8fa3a4"
GLASS_DARK = "#39464b"
BAR = "#87918e"
CURTAINS = ("#a9a797", "#8f8d83", "#c4bda7", "#7f8c8d")
AC = "#f6f5ee"
AC_SHADE = "#b3b4ad"
FAN = "#626b6d"
CONDUIT = "#7d675d"
PIPE = "#5b5752"
SOFFIT = "#5f5448"
SIGN = "#8a5a32"
STEEL = "#c7ccca"
STEEL_DARK = "#858c8b"
RAMP = "#878a87"
RAMP_DARK = "#686b69"
STEP = "#9c9d98"
STEP_LIGHT = "#bfc0ba"
STAIR = "#a5523f"
STAIR_LIGHT = "#c37460"
STAIR_DARK = "#6b3229"
GRASS = "#7f8e52"
GRASSES = ("#93a262", "#6b7a45", "#8a7c55", "#a39468")
LEAVES = ("#4f7040", "#63874c", "#3c5834", "#7ea05c")

BAND = "#83867f"
BAND_LIGHT = "#a8aaa1"
BAND_DARK = "#666a67"
CREAM = "#ece2cb"
CREAM_SHADE = "#c9bfa9"
GALLERY_SHADE = "#6a655b"
LOUVRE = "#8f9896"
LOUVRE_DARK = "#69716f"
TERRAZZO = "#9ba09d"
TERRAZZO_DARK = "#7d8380"
CURB = "#c9c9c0"
PAVER = "#bf9c90"
PAVER_LIGHT = "#d3b7aa"
PAVER_DARK = "#a98579"
PAVER_SHADE = "#8a6c66"
HYDRANT = "#c22f2c"
BINS = (("#c9373b", "#e2686a"), ("#2c5fbe", "#5e8ae0"), ("#e5b63a", "#d8d7cc"))

ROOF = "#9b9284"
ROOF_DARK = "#857d70"
ROOF_PALE = "#ddd6c8"
COPING = "#efe6da"
TANK = "#efece3"
RUST = "#a8693f"


def hui_dorm_props(shape, rings, mask):
    """Build 慧齋 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 3:
        return []
    plans = []
    for corners in (OUTLINE, WEST_COURT, EAST_COURT):
        found = {}
        for name, corner in corners.items():
            point = min((p for ring in rings for p in ring), key=lambda p: p.distance_to(corner))
            if point.distance_to(corner) > 2.5:
                return []
            found[name] = point
        plans.append(found)
    return _Dorm(shape, plans, mask).build()


# -- Elevations -------------------------------------------------------------

def _tiles(image, rect, rng):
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
    for _ in range(rect.w*rect.h//26):
        x, y = rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom)
        if y % 3 != 2:
            image.fill(rng.choice((TILE_LIGHT, TILE_LIGHT, TILE_DIM)),
                       (x, y, min(2, rect.right-x), 1))
    for _ in range(rect.w//8):
        x = rng.randrange(rect.left, rect.right)
        image.fill(STAIN, (x, rect.top, 1, min(rect.h, rng.randint(4, 11))))


def _grid(image, rect):
    """Tiles stacked in a plain grid, as on every pier and outer corner."""
    rect = pygame.Rect(rect)
    image.fill(PIER, rect)
    for y in range(rect.top, rect.bottom, 3):
        image.fill(TILE_DIM, (rect.x, y, rect.w, 1))
    image.fill(TILE_LIGHT, (rect.x, rect.y, 1, rect.h))


def _finish(wall):
    """Coping, damp foot and the spare rows that tuck under the roof."""
    width = wall.get_width()
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_LIGHT, (0, 1, width, 2))
    wall.fill(JOINT, (0, 3, width, 1))
    wall.fill(FOOT, (0, HEIGHT-1, width, 1))
    image = pygame.Surface((width, HEIGHT+LAP), pygame.SRCALPHA)
    image.fill(COPING, (0, 0, width, LAP))
    image.blit(wall, (0, LAP))
    return image


def _wall(width, rng, *, left=0, right=0):
    """A bare tiled wall with stacked corner tiles ``left`` and ``right``."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(wall, (0, 0, width, HEIGHT), rng)
    for x, columns in ((0, left), (width-right, right)):
        if columns:
            _grid(wall, (x, 0, columns, HEIGHT))
    return wall


def _casement(image, x, sill, barred, rng):
    """A white casement under its transom, seven columns by seven rows."""
    top = sill-7
    image.fill(FRAME, (x, top, 7, 7))
    for left in (x+1, x+4):
        image.fill(GLASS, (left, top+1, 2, 1))
        image.fill(GLASS_DARK if barred else GLASS, (left, top+3, 2, 3))
        if barred:
            image.fill(BAR, (left, top+4, 2, 1))
        elif rng.random() < .6:
            image.fill(rng.choice(CURTAINS), (left+rng.randrange(2), top+3, 1, 3))
        else:
            image.fill(GLASS_LIGHT, (left, top+3, 1, 2))
    image.fill(PIER_SHADE, (x, sill, 7, 1))


def _unit(image, x, y):
    """An outdoor unit hanging below a sill, its round fan on the left."""
    image.fill(AC, (x, y, 5, 4))
    image.fill(FAN, (x+1, y+1, 2, 2))
    image.fill(AC_SHADE, (x, y+3, 5, 1))
    image.fill(AC_SHADE, (x+4, y, 1, 4))


def _bedrooms(image, left, right, bays, rng):
    """Bays between tiled piers: one window and one air conditioner a storey."""
    pitch = (right-left)/bays
    image.fill(PIER_SHADE, (left, SLAB-1, right-left, 1))
    image.fill(PIER, (left, SLAB, right-left, 2))
    for x in range(left, right, 2):
        image.fill(TILE_DIM, (x, SLAB, 1, 2))
    for bay in range(bays):
        x = left+round(bay*pitch)
        middle = x+round(pitch/2)
        for sill, barred in ((UPPER_SILL, False), (LOWER_SILL, True)):
            _casement(image, middle-2, sill, barred, rng)
            _unit(image, middle, sill+1)
        # Refrigerant pipes run down the wall beside the windows.
        image.fill(CONDUIT, (middle+5, UPPER_SILL-3, 1, HEIGHT-UPPER_SILL+1))
    for bay in range(bays+1):
        x = min(right-2, left+round(bay*pitch))
        _grid(image, (x, 3, 2, HEIGHT-4))
        if bay < bays:
            image.fill(PIER_SHADE, (x+2, 3, 1, HEIGHT-4))


def _north_wing(width, rng):
    """The photographed front: four bays and a blank end beside the entrance."""
    wall = _wall(width, rng)
    _bedrooms(wall, 0, width, WINGS, rng)
    # Dark downpipes stand just inside both outer piers.
    for x in (3, width-3):
        wall.fill(PIPE, (x, 4, 1, HEIGHT-5))
    return wall


def _west_wing(width, rng):
    """A blank bay with the stair window, then the row of bedrooms."""
    wall = _wall(width, rng)
    start = width-round(BEDROOMS*13)
    _bedrooms(wall, start, width, BEDROOMS, rng)
    if start >= 7:
        _casement(wall, start//2-3, SLAB+1, False, rng)
    return wall


def _washrooms(width, rng):
    """Frosted, barred windows high on the washroom block."""
    wall = _wall(width, rng, left=2, right=2)
    x = width//2-3
    for sill in (UPPER_SILL, LOWER_SILL):
        wall.fill(FRAME, (x, sill-6, 7, 6))
        for left in (x+1, x+4):
            wall.fill("#b7bdb3", (left, sill-5, 2, 4))
            wall.fill("#8d9590", (left, sill-3, 2, 1))
        wall.fill(PIER_SHADE, (x, sill, 7, 1))
    return wall


def _east_end(width, rng):
    """Blank tile with a floodlight high up and a grey cabinet at the foot."""
    wall = _wall(width, rng, left=2, right=3)
    x = width//6
    wall.fill("#4e5250", (x, 13, 3, 3))
    wall.fill("#e9e6d6", (x, 11, 2, 2))
    wall.fill(CONDUIT, (x+1, 16, 1, HEIGHT-17))
    wall.fill("#66706b", (width-14, HEIGHT-7, 7, 6))
    wall.fill("#89938d", (width-14, HEIGHT-7, 7, 1))
    wall.fill("#4b5450", (width-8, HEIGHT-6, 1, 5))
    return wall


def _entry_back(width, rng):
    """The recess's rear wall: ribbon windows, a tiled spandrel, glass doors."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(FRAME, (0, 12, width, 8))
    for x in range(1, width, 4):
        wall.fill(GLASS_LIGHT, (x, 13, 3, 1))
        wall.fill(GLASS, (x, 15, 3, 4))
        wall.fill(rng.choice(CURTAINS), (x, 15, rng.choice((1, 2)), 4))
    wall.fill(PIER_SHADE, (0, 20, width, 1))
    top, foot = 25, HEIGHT-FLOOR
    wall.fill(FRAME, (0, top, width, foot-top))
    for x in range(1, width, 4):
        wall.fill(GLASS_LIGHT, (x, top+1, 3, 1))
        wall.fill(GLASS_DARK, (x, top+3, 3, foot-top-4))
        wall.fill(GLASS, (x, top+3, 1, foot-top-4))
    # Notices on the panes, and the carved wooden name board over the doors.
    for x, y, color in ((width-7, top+4, "#e8d9ef"), (width-3, top+4, "#f4f3ea"),
                        (width-3, top+7, "#9fd0d8")):
        wall.fill(color, (x, y, 2, 2))
    wall.fill(SIGN, (width-8, top-3, 5, 3))
    wall.fill("#3f2616", (width-7, top-2, 1, 1))
    wall.fill("#3f2616", (width-5, top-2, 1, 1))
    return wall


def _entry_front(width, rng):
    """The entrance wall in the plane of the stairs, open at the recess."""
    wall = _wall(width, rng, right=1)
    edge = round(width*RECESS)
    _grid(wall, (edge, 0, 2, HEIGHT))
    wall = _finish(wall)
    wall.fill((0, 0, 0, 0), (0, RECESS_TOP+LAP, edge, HEIGHT-RECESS_TOP))
    # The brown slatted ceiling, seen edge on beneath the beam.
    wall.fill(SOFFIT, (0, RECESS_TOP+LAP, edge, 1))
    return wall


def _pebbles(image, rect, rng, base=BAND):
    """Pebble-dash, streaked with black algae below its pale upper arris."""
    rect = pygame.Rect(rect)
    image.fill(base, rect)
    for _ in range(rect.w*rect.h//5):
        image.fill(rng.choice((tone(base, 1.12), tone(base, .88), tone(base, .94))),
                   (rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom), 1, 1))
    for _ in range(rect.w//3):
        image.fill(tone(base, .8), (rng.randrange(rect.left, rect.right), rect.top+1, 1,
                                    rng.randint(1, rect.h-2)))
    image.fill(tone(base, 1.3), (rect.x, rect.y, rect.w, 1))
    image.fill(tone(base, .68), (rect.x, rect.bottom-1, rect.w, 1))


def _gallery(width, rng, base=BAND):
    """Two open galleries: what shows behind is lifted by their depth."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    wall.fill(CREAM)
    wall.fill(CREAM_SHADE, (0, ROOF_BAND, width, 2))
    wall.fill(CREAM_SHADE, (0, RAIL_BAND[1], width, 2))
    _pebbles(wall, (0, 0, width, ROOF_BAND), rng, base)
    _pebbles(wall, (0, RAIL_BAND[0], width, RAIL_BAND[1]-RAIL_BAND[0]), rng, base)
    wall.fill(GALLERY_SHADE, (0, ROOF_BAND, width, 1))
    wall.fill(GALLERY_SHADE, (0, RAIL_BAND[1], width, 1))
    wall.fill(TERRAZZO_DARK, (0, WALK-1, width, 1))
    wall.fill(TERRAZZO, (0, WALK, width, HEIGHT-WALK))
    for _ in range(width):
        wall.fill(TERRAZZO_DARK, (rng.randrange(width), rng.randrange(WALK, HEIGHT-2), 1, 1))
    wall.fill(CURB, (0, HEIGHT-2, width, 1))
    wall.fill(PAVER_SHADE, (0, HEIGHT-1, width, 1))
    return wall


def _storeys():
    """First row and height of the doors that show in each gallery."""
    yield ROOF_BAND+1, RAIL_BAND[0]-ROOF_BAND-1
    yield RAIL_BAND[1]+1, WALK-RAIL_BAND[1]-2


def _rooms(width, doors, rng):
    """The long side of a courtyard: a louvred door and a meter to each room."""
    wall = _gallery(width, rng)
    for top, rows in _storeys():
        for k in range(doors):
            x = round((k+.5)*width/doors)-1
            wall.fill(LOUVRE, (x, top, 4, rows))
            for y in range(top+1, top+rows, 3):
                wall.fill(LOUVRE_DARK, (x, y, 4, 1))
            wall.fill(FRAME, (x-1, top, 1, rows))
            wall.fill(FRAME, (x+4, top, 1, rows))
            wall.fill("#8b8f8a", (x-3, top+1, 1, 2))
    return wall


def _court_end(width, rng):
    """The west court's far end: hydrant, two washroom doors and the passage."""
    wall = _gallery(width, rng, BAND_LIGHT)
    for top, rows in _storeys():
        wall.fill("#4b4844", (width//2-2, top, 2, rows))
        wall.fill("#7a746c", (width//2-2, top+2, 1, 1))
        wall.fill("#7a746c", (width//2-1, top+4, 1, 1))
        wall.fill("#b8847c", (width//2+2, top, 2, rows))
        wall.fill("#3c3a36", (width-4, top, 4, rows))
        wall.fill(HYDRANT, (2, top+1, 3, 4))
        wall.fill("#f0dcd2", (3, top+2, 1, 1))
    return wall


def _lounge(width, rng):
    """The lounge: a ribbon of windows above, sliding glass doors below."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    wall.fill(CREAM)
    _pebbles(wall, (0, 0, width, ROOF_BAND-1), rng, BAND_LIGHT)
    _pebbles(wall, (0, RAIL_BAND[0]-1, width, RAIL_BAND[1]-RAIL_BAND[0]), rng, BAND_LIGHT)
    for x in range(1, width, 4):
        wall.fill(GLASS_DARK, (x, ROOF_BAND, 3, 1))
        wall.fill(GLASS, (x, ROOF_BAND+2, 3, 3))
        wall.fill(rng.choice((GLASS_LIGHT, GLASS_DARK, CURTAINS[0])), (x, ROOF_BAND+2, 2, 3))
    top = RAIL_BAND[1]
    for x in range(1, width, 4):
        wall.fill(GLASS_DARK, (x, top, 3, 1))
        wall.fill(GLASS, (x, top+2, 3, HEIGHT-top-5))
        wall.fill(GLASS_LIGHT, (x, top+2, 1, 4))
        wall.fill(FRAME, (x, top+7, 3, 1) if x % 8 == 1 else (x+3, top+2, 1, 1))
    wall.fill(CURB, (0, HEIGHT-2, width, 1))
    wall.fill(PAVER_SHADE, (0, HEIGHT-1, width, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Dorm:
    def __init__(self, shape, plans, mask):
        outline, west, east = plans
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "hui-dorm")))
        along = sum(((b-a).normalize() for a, b in (
            (outline["wing_b"], outline["wing_c"]), (outline["west_a"], outline["west_b"]),
            (west["a"], west["b"]), (west["d"], west["c"]))), pygame.Vector2()).normalize()
        inward = pygame.Vector2(along.y, -along.x)
        points = [p for plan in plans for p in plan.values()]
        left, near = (min(p.dot(axis) for p in points) for axis in (along, inward))
        right, far = (max(p.dot(axis) for p in points) for axis in (along, inward))
        quad = [along*x+inward*d for x, d in ((left, near), (right, near), (right, far), (left, far))]
        self.canvas = PlanCanvas(shape, quad, headroom=HEIGHT+CROWN+6)
        self.corner, self.west, self.east = (
            {name: (p.dot(along)-left, p.dot(inward)-near) for name, p in plan.items()}
            for plan in plans)
        # Everything nearer the viewer that is already drawn. A faded building
        # must not show a hidden wall through the one in front of it.
        self.cover = pygame.Mask(self.canvas.ink.get_size())

    def build(self):
        c, rng = self.corner, self.rng
        # Nearest first: each wall is trimmed by those in front of it.
        self.north_wing()
        self.stand("wing_a", "wing_b", _wall(self.span("wing_a", "wing_b"), rng, right=2))
        self.east_end()
        self.stand("east_d", "wing_a", _wall(self.span("east_d", "wing_a"), rng, left=2), NORTH_LIGHT)
        self.stand("corner_a", "corner_b",
                   _wall(self.span("corner_a", "corner_b"), rng, right=3), NORTH_LIGHT)
        self.entrance()
        self.stand("east_a", "east_b", _wall(self.span("east_a", "east_b"), rng, left=2))
        self.court(self.east, _rooms(self.spread(self.east, "a", "b"), 4, rng),
                   _lounge(self.spread(self.east, "b", "c"), rng), bins=False)
        self.stand("west_a", "west_b", _west_wing(self.span("west_a", "west_b"), rng), NORTH_LIGHT)
        self.stand("wash_a", "wash_b", _washrooms(self.span("wash_a", "wash_b"), rng), NORTH_LIGHT)
        self.stand("west_b", "wash_a", _wall(self.span("west_b", "wash_a"), rng))
        self.stand("south_e", "south_f", _wall(self.span("south_e", "south_f"), rng, left=2))
        self.court(self.west, _rooms(self.spread(self.west, "a", "b"), 6, rng),
                   _court_end(self.spread(self.west, "b", "c"), rng), bins=True)
        for a, b in (("south_c", "south_d"), ("south_a", "south_b")):
            self.stand(a, b, _wall(self.span(a, b), rng, left=2))
        self.roof()
        self.fixtures(c)
        return self.canvas.props

    # -- Walls --------------------------------------------------------------

    def spread(self, plan, a, b):
        return self.canvas.span(plan[a], plan[b])

    def span(self, a, b):
        return self.spread(self.corner, a, b)

    def settle(self, *path):
        """Trim the ink by the roof and nearer walls, then cut it into columns."""
        c = self.canvas
        c.erase(self.mask, HEIGHT)
        ink = pygame.mask.from_surface(c.ink)
        self.cover.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(ink, (0, 0))
        c.flush_wall(*path)

    def stand(self, a, b, wall, light=1.0):
        a, b = self.corner[a], self.corner[b]
        self.canvas.sheet(shade(_finish(wall), light), a, b, HEIGHT+LAP)
        self.settle(a, b)

    def verge(self, a, b, out):
        """A ragged strip of grass and bare earth at the foot of a wall."""
        c, rng = self.canvas, self.rng
        for i in range(round(a.distance_to(b)*9)):
            t, reach = rng.random(), rng.random()**1.5
            spot = a.lerp(b, t)+out*(reach*6.5)
            u, v = c.point(spot.x, spot.y)
            c.ink.fill(rng.choice((GRASS, GRASS, *GRASSES)), (u, v, rng.randint(1, 2), 1))

    def north_wing(self):
        c = self.canvas
        a, b = (pygame.Vector2(self.corner[n]) for n in ("wing_b", "wing_c"))
        self.verge(a, b, pygame.Vector2(0, -1))
        wall = _finish(_north_wing(c.span(a, b), self.rng))
        c.sheet(shade(wall, NORTH_LIGHT), a, b, HEIGHT+LAP)
        # An evergreen shrub half hides the third bay's lower window.
        self.bush(a.lerp(b, .64), 11, 9)
        self.bush(a.lerp(b, .93), 6, 5)
        self.settle(a, b)

    def bush(self, foot, width, height):
        c, rng = self.canvas, self.rng
        u, v = c.point(foot.x, foot.y-3)
        ball = pygame.Rect(u-width//2, v-height, width, height)
        pygame.draw.ellipse(c.ink, LEAVES[2], ball)
        pygame.draw.ellipse(c.ink, LEAVES[0], ball.inflate(-2, -2).move(-1, -1))
        for _ in range(width*height//3):
            x, y = rng.randrange(ball.left+1, ball.right-1), rng.randrange(ball.top+1, ball.bottom-1)
            if c.ink.get_at((x, y))[:3] in {tuple(pygame.Color(k))[:3] for k in LEAVES}:
                lit = (x-ball.x)/width+(y-ball.y)/height < .95
                c.ink.fill(rng.choice(LEAVES[1::2] if lit else LEAVES[:3:2]), (x, y, 1, 1))

    def east_end(self):
        c = self.canvas
        a, b = (pygame.Vector2(self.corner[n]) for n in ("east_c", "east_d"))
        self.verge(a, b, pygame.Vector2(-1, 0))
        c.sheet(_finish(_east_end(c.span(a, b), self.rng)), a, b, HEIGHT+LAP)
        self.settle(a, b)

    def entrance(self):
        """The recess with its doors, the ramp on its left and stairs on its right."""
        c, rng = self.canvas, self.rng
        (x0, d), (x2, d2) = self.corner["entry_a"], self.corner["entry_b"]
        x1 = x0+(x2-x0)*RECESS
        back, slope = d+RECESS_DEPTH, (d2-d)/(x2-x0)
        c.face(STEP, (x0, d, FLOOR), (x1, d, FLOOR), (x1, back, FLOOR), (x0, back, FLOOR))
        start, end = (x0, back), (x1, back)
        c.sheet(shade(_entry_back(c.span(start, end), rng), NORTH_LIGHT), start, end, HEIGHT)
        # The tiled return on the right still catches the light.
        c.face(TILE, (x1, d, FLOOR), (x1, back, FLOOR), (x1, back, HEIGHT), (x1, d, HEIGHT))
        for z in range(FLOOR+3, HEIGHT, 3):
            c.line(JOINT, (x1, back, z), (x1, d, z))
        c.line(PIER_SHADE, (x1, back, FLOOR), (x1, back, HEIGHT))
        front = _entry_front(c.span((x0, d), (x2, d2)), rng)
        c.sheet(shade(front, NORTH_LIGHT), (x0, d), (x2, d2), HEIGHT+LAP)

        # Two terrazzo steps before the doors, beside the ramp.
        ramp = x0+8
        for i in range(FLOOR):
            z, n = FLOOR-i, d-3*i
            c.face(STEP, (ramp, n, z), (x1+1, n, z), (x1+1, n-3, z), (ramp, n-3, z))
            c.line(STEP_LIGHT, (ramp, n-3, z), (x1+1, n-3, z))
            c.line(RAMP_DARK, (ramp, n-3, z-1), (x1+1, n-3, z-1))
        c.face(RAMP, (x0, d, FLOOR), (ramp, d, FLOOR), (ramp, d-13, 0), (x0, d-13, 0))
        for i in range(4):
            n = i*13/3
            z = FLOOR*(1-i/3)
            c.line(STEEL_DARK, (ramp, d-n, z), (ramp, d-n, z+5))
        c.line(STEEL, (ramp, d, FLOOR+5), (ramp, d-13, 5))
        c.line(STEEL_DARK, (ramp, d, FLOOR+3), (ramp, d-13, 3))

        # Red brick stairs climb west along the wall to the higher ground.
        foot = x1-1
        for i in range(TREADS):
            a, b = (foot+(x2-foot)*k/TREADS for k in (i, i+1))
            wall, z = d+slope*(a-x0), CLIMB*(i+1)/TREADS
            c.face(STAIR_DARK, (a, wall-7, 0), (b, wall-7, 0), (b, wall-7, z), (a, wall-7, z))
            c.face(STAIR, (a, wall-7, z), (b, wall-7, z), (b, wall, z), (a, wall, z))
            c.line(STAIR_LIGHT, (a, wall-7, z), (a, wall, z))
        c.line(STEEL_DARK, (foot, d+slope*(foot-x0), 6), (x2, d2, CLIMB+6))
        self.settle((x0, d), (x2, d2))

    def court(self, plan, side, end, *, bins):
        """A sunken view of a courtyard: paving, gallery side and far end."""
        c, rng = self.canvas, self.rng
        a, b, far = plan["a"], plan["b"], plan["c"]
        # Back the whole opening first, so rounding leaves no pinholes in it.
        opening = [c.point(*plan[n], HEIGHT) for n in "abcd"]
        pygame.draw.polygon(c.ink, BAND_DARK, opening)
        pygame.draw.polygon(c.ink, BAND_DARK, opening, 3)
        outline = [c.point(*plan[n]) for n in "abcd"]
        pygame.draw.polygon(c.ink, PAVER, outline)
        paving = pygame.mask.from_threshold(c.ink, pygame.Color(PAVER), (1, 1, 1, 255))
        box = pygame.Rect(outline[0], (0, 0)).unionall([pygame.Rect(p, (1, 1)) for p in outline])
        for y in range(box.top, box.bottom):
            for x in range(box.left, box.right):
                if paving.get_at((x, y)):
                    if (x+y) % 4 == 0 or (x-y) % 4 == 0:
                        c.ink.set_at((x, y), pygame.Color(PAVER_LIGHT))
                    elif rng.random() < .12:
                        c.ink.set_at((x, y), pygame.Color(PAVER_DARK))
        pygame.draw.polygon(c.ink, PAVER, outline, 1)
        # The south range shades the paving along its foot.
        shadow = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        shadow.fill("white")
        reach = [c.point(a[0], a[1]+1), c.point(b[0], b[1]+1), c.point(b[0], b[1]-2), c.point(a[0], a[1]-2)]
        pygame.draw.polygon(shadow, "#ddd2d3", reach)
        c.ink.blit(shadow, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        c.sheet(shade(side, NORTH_LIGHT), a, b, HEIGHT)
        c.sheet(end, b, far, HEIGHT)
        c.line(tone(BAND_DARK, .9), (*b, WALK-RAIL_BAND[1]), (*b, HEIGHT-1))
        if bins:
            # Recycling bins stand on the paving against the gallery's kerb.
            for i, (body, lid) in enumerate(BINS):
                t = .30+.045*i
                u, v = c.point(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t-2)
                c.ink.fill(body, (u, v-4, 3, 5))
                c.ink.fill(tone(body, .72), (u+2, v-3, 1, 4))
                c.ink.fill(lid, (u, v-5, 3, 1))
        self.settle(a, b, far)

    # -- Roof ---------------------------------------------------------------

    def patch(self, color, x0, x1, d0, d1):
        z = HEIGHT
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def roof(self):
        """Weathered screed inside a pale coping, with whitewashed repairs."""
        c, rng = self.canvas, self.rng
        c.stamp(self.mask, HEIGHT, ROOF)
        width, depth = c.width, c.length
        for _ in range(900):
            u, v = c.point(rng.uniform(0, width), rng.uniform(0, depth), HEIGHT)
            c.ink.fill(rng.choice(("#a69d8f", "#92897b", "#978e80", ROOF_DARK)),
                       (u, v, rng.randint(1, 3), 1))
        wing, east, west = self.corner["wing_b"], self.east, self.west
        edge, court = wing[1], east["d"][1]
        # The white roofs: the north-east stair, the lounge and the south side.
        self.patch(ROOF_PALE, 0, wing[0]-2, edge+10, court+4)
        self.patch(ROOF_PALE, east["c"][0]+3, west["d"][0]-3, court-2, west["d"][1]-1)
        self.patch("#e6dfd2", east["a"][0]+22, east["a"][0]+42, east["a"][1]+4, c.length)
        self.patch("#cfc7b8", self.corner["wash_a"][0]+3, width, 70, 92)
        self.patch("#cfc7b8", self.corner["wash_a"][0]+3, width, 118, 148)
        for x in range(26, round(width), 27):
            c.line(ROOF_DARK, (x, 0, HEIGHT), (x, depth, HEIGHT))
        for d in (edge+24, west["c"][1]-14, west["b"][1]+10):
            c.line(ROOF_DARK, (0, d, HEIGHT), (width, d, HEIGHT))
        # A low upstand parts the north-east wing from the courtyard's roof.
        for dz, color in ((0, "#776f63"), (1, COPING), (2, COPING)):
            c.line(color, (wing[0]+2, court-9, HEIGHT+dz), (east["c"][0]+14, court-9, HEIGHT+dz))
        for x0, x1, d0, d1, rise in self.boxes():
            # Shadows fall to the right, away from the light.
            s = rise*.9
            self.patch("#7b7366", x0+s*.75, x1+s*.75, d0-s*.65, d1-s*.65)
        for x, d in ((40, 104), (150, 76), (205, 78), (120, 100), (96, 24)):
            u, v = c.point(x, d, HEIGHT)
            pygame.draw.ellipse(c.ink, "#8b8375", (u-5, v-3, 11, 6))
            c.ink.fill("#57544e", (u, v, 2, 1))
        c.clip(self.mask, HEIGHT)
        c.stamp(rim(self.mask, 2, 3), HEIGHT, "#7f776a")
        # With no outer inset rim() trims the mask it is given, so lend it a copy.
        c.stamp(rim(self.mask.copy(), 0, 2), HEIGHT, COPING)
        c.stamp(rim(self.mask, 1, 2), HEIGHT, "#d6c9bb")
        c.flush_roof(HEIGHT)

    def boxes(self):
        """Plan and rise of the tanks and outdoor units seen from above."""
        wash = self.corner["wash_a"][0]
        north = self.corner["west_b"][1]
        for x in (wash-38, wash-25, wash-12):
            yield x, x+8, north+6, north+13, 4
        yield wash+8, wash+15, self.west["c"][1]+8, self.west["c"][1]+16, 7     # The rusty vent.
        yield 14, 22, self.east["a"][1]+8, self.east["a"][1]+16, 5
        yield 30, 40, self.east["a"][1]+8, self.east["a"][1]+14, 4

    def block(self, x0, x1, d0, d1, rise, top, side):
        """A box on the roof: its east side faces the light, its north does not."""
        c, base, z = self.canvas, HEIGHT, HEIGHT+rise
        c.face(tone(side, .8), (x0, d0, base), (x1, d0, base), (x1, d0, z), (x0, d0, z))
        c.face(side, (x0, d1, base), (x0, d0, base), (x0, d0, z), (x0, d1, z))
        c.face(top, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def flush(self, x, d):
        # Sort just past the roof row under the near corner.
        self.canvas.flush_object(x, d-5, "building-fixture")

    def fixtures(self, corner):
        c = self.canvas
        for x0, x1, d0, d1, rise in self.boxes():
            rusty = rise == 7
            self.block(x0, x1, d0, d1, rise, TANK, "#d5d2c7")
            u, v = c.point((x0+x1)/2, (d0+d1)/2, HEIGHT+rise)
            if rusty:
                c.line(RUST, (x0, d0, HEIGHT+rise-1), (x0, d1, HEIGHT+rise-1))
                c.line(RUST, (x0, (d0+d1)/2, HEIGHT+1), (x0, (d0+d1)/2, HEIGHT+rise-1))
                c.line(tone(RUST, .8), (x0+3, d0, HEIGHT+1), (x0+3, d0, HEIGHT+rise-1))
            else:
                c.ink.fill("#9aa1a0", (u-1, v-1, 3, 2))
                c.ink.fill("#c9cdca", (u-1, v-1, 1, 1))
            self.flush(x0, d0)
        # Steel vent pipes bend over the parapet above the entrance stairs.
        x, d = corner["entry_b"]
        for i in (0, 6):
            u, v = c.point(x-4-i, d+7, HEIGHT)
            c.ink.fill(STEEL, (u, v-8, 1, 9))
            c.ink.fill(STEEL_DARK, (u+1, v-8, 1, 9))
            c.ink.fill(STEEL, (u, v-9, 4, 1))
            c.ink.fill(STEEL_DARK, (u+3, v-8, 2, 2))
        self.flush(x-10, d+7)
