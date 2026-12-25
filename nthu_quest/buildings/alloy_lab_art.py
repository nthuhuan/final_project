"""合金實驗室: a low white workshop behind a porch, with a taller clad bay.

References:
- Visitors' photo spheres on Google Maps from 2026, all around the building: the
  lane on its north side at 24.79688 N, between 120.99009 E and 120.99050 E, and
  the car park at 24.79669 N, 120.98978 E. The board by the porch reads
  合金實驗館 Alloy Laboratory.
- Google Street View from 2017 on the lawn at 24.79669 N, 120.99061 E.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.

map.svg turns the campus so that real north faces the lower right and real east
the lower left:
- The long north front looks on the lane. From left to right stand a two-storey
  corner with a railed terrace, the tall bay in rain-streaked corrugated sheet
  over an open ground floor, steel water tanks, long windows over a railing, the
  porch in front of a yellow roller shutter, and a yard wall below more windows.
  Outdoor units sit on a ledge along the parapet.
- The east end is white, with high windows in teal frames.
- Dark asphalt covers both large roofs. Behind them lies a row of low
  rooms with patched, beige and pale green roofs, and a white shed at each end.

The porch, yard wall and tanks really stand a few metres out on the lane. The
front wall is set back a little so that they keep within the traced outline.

Plan x runs west along the north front and d runs south into the building, both
in art pixels from the north-east corner.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along each outline.
OUTLINE = (
    (152.4, 1.2), (120.2, 40.8), (133.7, 52.8), (100.4, 84.6), (93.2, 79.0), (61.9, 116.8), (18.8, 170.2),
    (30.1, 179.7), (58.0, 145.8), (66.1, 154.6), (35.7, 185.0), (45.3, 195.6), (58.0, 184.7), (79.9, 211.2),
    (65.8, 222.1), (94.1, 256.8), (258.1, 120.3), (231.6, 88.9), (248.9, 75.8), (227.7, 59.2), (214.3, 69.1),
    (195.2, 46.4), (157.0, 76.1), (145.3, 60.2), (177.5, 22.7),
)
LEAN_TO = (9.2, 184.3), (0.7, 192.1), (36.4, 232.4), (45.6, 224.6)
OUTLINES = OUTLINE, LEAN_TO

# Plan stations read off the orthophoto and the photo spheres.
WEST = 213.4
FRONT = 8             # The front wall stands this far behind the outline.
CORNER = 18.4, 44.8   # The two-storey corner ends at this x and d.
TALL = 77             # The tall bay ends at this x,
PANEL = 66            # ... its cladding a little before that,
CLAD = 1              # ... and hangs out as far as this d,
UNDER = 4             # ... over the open ground floor.
BACK = 96             # The south wall of the two large halls.
ROOMS = 43.6, 65.5    # The beige room behind them, from x to x.
PORCH = 128, 150, 0   # From x to x, and its front edge.
FENCE = 155, 199      # The yard wall from x to x.
SEAMS = 120, 174      # Joints in the asphalt.

BOARD = 22            # Screen columns of the board by the porch, and what it
GLYPHS = (            # ... says: 合金實驗館, as far as three pixels allow.
    (".#.", "###", "#.#", "###"), (".#.", "###", ".#.", "###"), ("###", "###", ".#.", "#.#"),
    ("#.#", "##.", "#.#", "##."), ("#.#", "###", "###", "#.#"),
)

# Heights in art pixels.
HALL = 28
BAY = 38
CORNER_TOP = 27
TERRACE = 14
OPEN = 14             # The open ground floor below the cladding.
PORCH_TOP = 23
SLAB = 4
WALL = 10
ANNEX = 16
STORE = 14
SHED = 14
ROOM = 13
LOW = 12
CORRIDOR = 11
LEAN = 10

WHITE = "#dcd9cf"
WHITE_LIGHT = "#efede4"
WHITE_SHADE = "#bdb9ad"
STAIN = ("#b4b0a4", "#9a978d", "#a9a498")
COPING = "#f1efe7"
SOFFIT = "#8e8b84"
VOID = "#3a3b3c"
VOID_LIGHT = "#525352"
MESH = "#6d7170"
SHEET = "#c3c5c1"
SHEET_ROW = "#a9aca9"
SHEET_LIGHT = "#d6d8d3"
SOOT = ("#7d7e7c", "#676867", "#8f908d")
FRAME = "#c5c6c0"
GLASS = ("#46525a", "#53616a", "#3b464e")
GLINT = "#93a9b2"
BLIND = "#b9b8ac"
TEAL = "#4b8b87"
SHUTTER = "#c2a65d"
SHUTTER_ROW = "#9d8445"
SHUTTER_DARK = "#6e6040"
RAIL = "#d3d5cf"
PLAQUE = "#35537f"
PLAQUE_TEXT = "#c4d3e4"
RUST = "#a0826a"
EAVES = "#c9b79d"
GATE = "#2f3031"
SIGN = "#232628"
SIGN_TEXT = "#f1f1ec"
STEEL = ("#c9ced0", "#eef1f1", "#8f979b")
BLUE = "#2f5f9e"
PLINTH = "#a19c90"
PLINTH_SHADE = "#7f7b70"
SOIL = "#6c5a4a"
PAVING = "#96897b"
PAVING_FLECKS = ("#a19485", "#8a7e71", "#7f7468", "#aa9d8d")

ASPHALT = "#6c6f75"
ASPHALT_FLECKS = ("#777a80", "#626569", "#7f8184", "#5b5e63")
BAY_DECK = "#5f666e"
BAY_FLECKS = ("#69717a", "#565c64", "#737a80")
JOINT = "#54575c"
RIM = "#d9d7cd"
RIM_SHADE = "#8b8c8b"
LOW_DECK = "#63666b"
PATCHES = ("#e9e6db", "#d6d2c6", "#f3f1e8")
BEIGE = "#e2d6c2"
BEIGE_FLECKS = ("#d8cbb6", "#ebe0ce")
GREEN = "#c2c9b7"
GREEN_ROW = "#a9b19f"
PALE = "#ece9de"
PALE_FLECKS = ("#dedace", "#f6f4eb", "#d2cec2")


def alloy_lab_props(shape, rings, mask):
    """Build 合金實驗室 on its two outlines; [] if either has changed."""
    if len(rings) != len(OUTLINES) or not all(same_outline([r], o) for r, o in zip(rings, OUTLINES)):
        return []
    return _AlloyLab(shape, mask).build()


# -- Elevations -------------------------------------------------------------

def _plaster(width, height, rng, base=WHITE):
    """White paint with soft flecks under a pale coping."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    for _ in range(width*height//22):
        wall.fill(tone(base, rng.choice((1.05, .96, .93))),
                  (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    return wall


def _runs(wall, x, y, w, rows, rng, share=4):
    """Rain marks below a ledge or a coping."""
    for _ in range(max(1, w//share)):
        wall.fill(rng.choice(STAIN), (x+rng.randrange(max(1, w)), y, 1, rng.randint(1, rows)))


def _coping(wall):
    wall.fill(COPING, (0, 0, wall.get_width(), 1))


def _window(wall, x, y, w, h, rng, leaf=4, frame=FRAME, sill=True):
    """Sliding panes in a pale frame, a few of them with blinds down."""
    wall.fill(frame, (x, y, w, h))
    for left in range(x+1, x+w-1, leaf+1):
        span = min(leaf, x+w-1-left)
        wall.fill(BLIND if rng.random() < .08 else rng.choice(GLASS), (left, y+1, span, h-2))
        if rng.random() < .5:
            wall.fill(GLINT, (left, y+1, 1, max(1, (h-2)//2)))
    if h > 6:
        wall.fill(frame, (x, y+h-3, w, 1))
    if sill:
        wall.fill(WHITE_SHADE, (x, y+h, w, 1))


def _sheet(width, height, rng, base=SHEET):
    """Upright corrugations."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    for x in range(0, width, 3):
        wall.fill(tone(base, .87), (x, 0, 1, height))
        wall.fill(tone(base, 1.08), (x+1, 0, 1, height))
    return wall


def _slot(wall, x, y, w, rng):
    """A short clerestory below a stained concrete ledge."""
    wall.fill(WHITE_LIGHT, (x-2, y-3, w+4, 1))
    wall.fill(STAIN[0], (x-2, y-2, w+4, 1))
    wall.fill(SOFFIT, (x-2, y-1, w+4, 1))
    wall.fill(VOID, (x, y, w, 3))
    for k in range(x+3, x+w-1, 4):
        wall.fill(VOID_LIGHT, (k, y, 1, 3))
    _runs(wall, x-2, y+3, w+4, 2, rng)


def _hall_front(width, rng):
    """The long front wall from the tall bay to the west corner."""
    wall = _plaster(width, HALL, rng)
    at = lambda x: round((x-TALL)*width/(WEST-TALL))
    span = lambda a, b: (at(a), at(b)-at(a))
    _runs(wall, 0, 1, width, 6, rng, 3)
    wall.fill(WHITE_SHADE, (0, 3, width, 1))
    y = HALL-19                                         # Every long window has its head here.

    x, w = span(TALL, 99)                               # Long windows over a railed yard.
    _window(wall, x, y+2, w, 8, rng, 4)
    wall.fill(VOID, (x, y+11, w, HALL-y-11))
    for k in range(x, x+w, 2):
        wall.fill(RAIL, (k, y+12, 1, 6))
    wall.fill(RAIL, (x, y+11, w, 1))
    wall.fill(BLUE, (x+w-3, y+13, 2, 6))
    _slot(wall, *span(90, 100)[:1], y-3, at(100)-at(90), rng)

    x, w = span(101, 111)                               # A mesh cage,
    wall.fill(VOID, (x, y+1, w, HALL-y-1))
    for k in range(x, x+w, 3):
        wall.fill(MESH, (k, y+1, 1, HALL-y-1))
    wall.fill(FRAME, (x-1, y, w+2, 1))
    wall.fill(MESH, (x, y+8, w, 1))
    x, w = span(113, 117)                               # ... a boxed duct and a window beside the porch.
    wall.fill(WHITE_LIGHT, (x, 5, w, 13))
    wall.fill(STAIN[1], (x+w, 5, 1, 13))
    wall.fill(SOFFIT, (x, 18, w, 1))
    _window(wall, *span(118.5, 128)[:1], y+1, at(128)-at(118.5), 9, rng, 3)

    x, w = span(131, 144)                               # The roller shutter in the porch's shade,
    wall.fill(tone(WHITE, .8), (at(128), y, at(150)-at(128), HALL-y))
    wall.fill(STAIN[1], (x-1, y+2, w+2, HALL-y-2))
    for row in range(y+3, HALL):
        wall.fill(SHUTTER if (row-y) % 2 else SHUTTER_ROW, (x, row, w, 1))
    wall.fill(SHUTTER_DARK, (x, y+3, w, 1))
    wall.fill(SHUTTER_DARK, (x, HALL-1, w, 1))
    wall.fill(PLAQUE, (at(146), y+7, 4, 4))             # ... the blue name plate and the next window.
    wall.fill(PLAQUE_TEXT, (at(146)+1, y+8, 2, 1))
    _slot(wall, at(146), y-3, 5, rng)
    _window(wall, *span(151, 162)[:1], y+1, at(162)-at(151), 9, rng, 4)

    wall.fill(WHITE_LIGHT, (at(164), 1, 1, HALL-1))     # A joint and its drainpipe.
    wall.fill(STAIN[1], (at(164)+1, 1, 1, HALL-1))
    x, w = span(167, 204)                               # A band of windows with cables slung over it.
    _window(wall, x, y+1, w, 8, rng, 4)
    wall.fill(STAIN[1], (x, y-1, w, 1))
    _slot(wall, at(181), y-4, at(190)-at(181), rng)
    wall.fill(WHITE_LIGHT, (at(173), y-7, at(208)-at(173), 1))
    wall.fill(SOFFIT, (at(173), y-6, at(208)-at(173), 1))
    wall.fill(STAIN[0], (at(209), 1, 1, HALL-1))        # The smooth corner pier.
    wall.fill(WHITE_LIGHT, (at(209)+1, 1, width-at(209)-1, HALL-1))
    _coping(wall)
    return wall


def _cladding(width, rng):
    """Corrugated sheet that soot has washed down, and a white end panel."""
    height = BAY-OPEN
    wall = _sheet(width, height, rng)
    edge = round((PANEL-CORNER[0])*width/(TALL-CORNER[0]))
    for x in range(edge):
        near = min(abs(x-edge*c) for c in (.52, .78, .97))/edge
        long = height*(.75-near*4)+rng.uniform(-4, 4)
        if long > 2:                                    # Dark tongues that climb from the foot.
            wall.fill(rng.choice(SOOT), (x, height-round(long), 1, round(long)))
        if rng.random() < .3:
            wall.fill(SHEET_ROW, (x, 1, 1, rng.randint(2, 9)))
    wall.fill(WHITE_LIGHT, (edge, 0, width-edge, height))
    wall.fill(WHITE_SHADE, (edge, 0, 1, height))
    _runs(wall, edge+1, 1, width-edge-1, 7, rng, 2)
    wall.fill(SOFFIT, (0, height-1, edge, 1))
    _coping(wall)
    return wall


def _undercroft(width, rng):
    """The open ground floor: dark racks, a window and stored machines."""
    wall = pygame.Surface((width, OPEN+2), pygame.SRCALPHA)
    wall.fill(VOID)
    for _ in range(width*2):
        wall.fill(VOID_LIGHT, (rng.randrange(width), rng.randrange(OPEN+2), rng.randint(1, 3), 1))
    foot = OPEN+2
    _window(wall, 0, foot-13, 9, 6, rng, 3, sill=False)
    for x in (10, 20, 30):
        wall.fill(MESH, (x, 0, 1, foot))
    wall.fill(FRAME, (12, foot-8, 6, 7))                # Meshed cabinets,
    wall.fill(MESH, (13, foot-7, 4, 5))
    wall.fill(RUST, (23, foot-9, 4, 8))
    wall.fill(AC, (2, foot-5, 5, 4))                    # ... and an outdoor unit on the ground.
    wall.fill(AC_FAN, (3, foot-4, 2, 2))
    return wall


def _corner_front(width, rng):
    """A sheet-clad room below a terrace with a white rail and a roof."""
    wall = _sheet(width, CORNER_TOP, rng, WHITE)
    deck = CORNER_TOP-TERRACE
    wall.fill(VOID, (0, 3, width, deck-3))
    wall.fill(VOID_LIGHT, (0, 6, width, 1))
    wall.fill(SHEET_LIGHT, (0, 0, width, 2))
    wall.fill(SOFFIT, (0, 2, width, 1))
    for x in (0, width//2, width-1):
        wall.fill(FRAME, (x, 3, 1, deck-3))
    for x in range(0, width, 2):
        wall.fill(WHITE_LIGHT, (x, deck-5, 1, 5))
    wall.fill(WHITE_LIGHT, (0, deck-5, width, 1))
    wall.fill(WHITE_SHADE, (0, deck, width, 1))
    wall.fill(VOID, (3, deck+4, 7, 5))                  # A barred window.
    for x in range(3, 10, 2):
        wall.fill(WHITE_LIGHT, (x, deck+4, 1, 5))
    return wall


def _corner_side(width, rng):
    """The east side: the terrace over plain white sheet."""
    wall = _sheet(width, CORNER_TOP, rng, WHITE)
    deck = CORNER_TOP-TERRACE
    solid = width*2//5                                  # The far part is a closed room.
    wall.fill(WHITE, (0, 0, solid, deck))
    _window(wall, 3, 4, 6, 6, rng, 2, TEAL)
    wall.fill(VOID, (solid, 3, width-solid, deck-3))
    for x in range(solid, width, 2):
        wall.fill(WHITE_LIGHT, (x, deck-5, 1, 5))
    wall.fill(WHITE_LIGHT, (solid, deck-5, width-solid, 1))
    wall.fill(SHEET_LIGHT, (0, 0, width, 2))
    wall.fill(SOFFIT, (0, 2, width, 1))
    wall.fill(WHITE_SHADE, (0, deck, width, 1))
    _window(wall, width-13, deck+3, 8, 5, rng, 3)
    _runs(wall, 0, deck+1, width, 5, rng, 5)
    return wall


def _bay_side(height, windows):
    """The white east wall of the tall bay above its lower neighbours."""
    def wall(width, rng):
        image = _plaster(width, height, rng)
        image.fill(WHITE_SHADE, (0, 5, width, 1))
        _runs(image, 0, 1, width, 7, rng, 3)
        if windows:
            for x in range(3, width-7, 11):
                _window(image, x, 9, 7, 6, rng, 2, TEAL)
                if height > 26:
                    _window(image, x, height-13, 7, 7, rng, 2)
        _coping(image)
        return image
    return wall


def _yard_wall(width, rng):
    """White wall topped with rusty sheet eaves, a gate and a black door."""
    wall = _plaster(width, WALL, rng, WHITE_LIGHT)
    wall.fill(SHEET_LIGHT, (0, 0, width, 1))
    wall.fill(EAVES, (0, 1, width, 2))
    wall.fill(RUST, (0, 3, width, 1))
    for x in range(0, width, 2):
        wall.fill(SHEET_ROW, (x, 0, 1, 1))
    for _ in range(width):                              # Damp creeps up from the ground.
        wall.fill(rng.choice(STAIN), (rng.randrange(width), WALL-1-rng.randrange(2), rng.randint(1, 3), 1))
    gate = round(width*.42)
    wall.fill(EAVES, (gate, 3, 6, WALL-3))
    wall.fill(STAIN[1], (gate, 3, 1, WALL-3))
    wall.fill(STAIN[1], (gate+6, 3, 1, WALL-3))
    wall.fill(GATE, (gate+1, 6, 2, 1))
    wall.fill(GATE, (width-8, 0, 8, WALL))
    wall.fill(MESH, (width-8, 0, 1, WALL))
    wall.fill(MESH, (width-6, 5, 5, 1))
    return wall


def _shed_wall(height, base=SHEET_LIGHT, opening=0):
    """Pale sheet under the edge of a flat roof."""
    def wall(width, rng):
        image = _sheet(width, height, rng, base)
        if opening:
            _window(image, 3, 5, min(opening, max(4, width-5)), 5, rng, 3)
        image.fill(COPING, (0, 0, width, 2))
        image.fill(SOFFIT, (0, 2, width, 1))
        _runs(image, 0, 3, width, 4, rng, 4)
        return image
    return wall


def _plain(height):
    def wall(width, rng):
        image = _plaster(width, height, rng)
        _runs(image, 0, 1, width, 5, rng)
        _coping(image)
        return image
    return wall


# -- The building -----------------------------------------------------------

class _AlloyLab(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[15], OUTLINE[16], 160, BAY+14)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far, (east, deep), (room, room_end) = 300, CORNER, ROOMS
        self.roofs = self.share(
            lean=((-far, -far), (-8, -far), (-8, far), (-far, far)),
            corner=((-far, -far), (east, -far), (east, 60), (-far, 60)),
            store=((-far, 60), (east, 60), (east, BACK+1), (-far, BACK+1)),
            apron=((east, -far), (far, -far), (far, FRONT), (TALL, FRONT), (TALL, CLAD), (east, CLAD)),
            bay=((east, CLAD), (TALL, CLAD), (TALL, BACK), (east, BACK)),
            annex=((WEST-.3, 30), (far, 30), (far, 75), (WEST-.3, 75)),
            shed=((165.1, 118.4), (far, 118.4), (far, far), (150, far), (150, 133), (160.9, 131.5)),
            corridor=((-far, BACK), (room, BACK), (room, far), (-far, far)),
            room=((room, BACK), (room_end, BACK), (room_end, far), (room, far)),
            low=((room_end, BACK), (far, BACK+1), (far, far), (room_end, far)),
            hall=())

    def heights(self):
        tops = {"lean": LEAN, "corner": CORNER_TOP, "store": STORE, "apron": 0, "bay": BAY, "annex": ANNEX,
                "shed": SHED, "corridor": CORRIDOR, "room": ROOM, "low": LOW, "hall": HALL}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.lean_to()
        self.porch()
        self.forecourt()
        self.corner_block()
        self.store()
        self.tall_bay()
        self.annex()
        self.hall()
        self.apron()
        self.back_rooms()
        self.seal(self.heights(), WHITE_SHADE)
        return self.canvas.props

    # -- In front of the wall

    def porch(self):
        """A flat white slab on two posts over the shutter."""
        c, z = self.canvas, PORCH_TOP
        x0, x1, d = PORCH
        self.slab(PALE, x0, x1, d, FRONT, z)
        for _ in range(26):
            c.ink.fill(self.rng.choice(PALE_FLECKS),
                       (*c.point(self.rng.uniform(x0+2, x1-3), self.rng.uniform(d+2, FRONT-1), z), 2, 1))
        c.face(WHITE, (x0, d, z-SLAB), (x1, d, z-SLAB), (x1, d, z), (x0, d, z))
        c.face(WHITE_SHADE, (x0, FRONT, z-SLAB), (x0, d, z-SLAB), (x0, d, z), (x0, FRONT, z))
        c.line(COPING, (x0, d, z), (x1, d, z))
        c.line(SOFFIT, (x0, d, z-SLAB), (x1, d, z-SLAB))
        for _ in range(9):
            u, v = c.point(self.rng.uniform(x0+1, x1-2), d, z-1)
            c.ink.fill(self.rng.choice(STAIN), (u, v, 1, self.rng.randint(1, 3)))
        for x in (x0+2, x1-4):
            u, v = c.point(x, d+1, 0)
            c.ink.fill(WHITE_LIGHT, (u, v-z+SLAB, 2, z-SLAB))
            c.ink.fill(WHITE_SHADE, (u-1, v-z+SLAB, 1, z-SLAB))
        self.emit(c.flush_wall, (x0, d), (x1, d))

    def forecourt(self):
        """The board, planter, water tanks and yard wall on the apron."""
        c = self.canvas
        x, d = 94, 0                                    # The board with the building's name.
        u, v = c.point(x, d, 0)
        for k in range(BOARD):
            top = v-15-round(k*.83)
            c.ink.fill(SIGN, (u+k, top, 1, 9 if 0 < k < BOARD-1 else 15))
        for k, glyph in enumerate(GLYPHS):              # Five characters over a line of English.
            left = u+2+k*4
            top = v-14-round((k*4+3)*.83)
            for row, bits in enumerate(glyph):
                for column, bit in enumerate(bits):
                    if bit == "#":
                        c.ink.fill(SIGN_TEXT, (left+column, top+row, 1, 1))
            c.ink.fill(STEEL[2], (left, top+5, 3 if k % 4 else 2, 1))
        self.emit(c.flush_wall, (x, d), (x+BOARD*1.3, d))
        self.box(121, 127, 0, 6, 0, 3, SOIL, PLINTH)
        self.emit(c.flush_wall, (121, 0), (127, 0))
        self.stand((FENCE[0], 1), (FENCE[1], 1), _yard_wall, WALL)
        c.face(SHEET_LIGHT, (FENCE[0], 1, WALL), (FENCE[1]-9, 1, WALL), (FENCE[1]-9, 4, WALL+1), (FENCE[0], 4, WALL+1))
        self.emit(c.flush_wall, (FENCE[0], 1), (FENCE[1], 1))
        for x in (66, 76):
            self.tank(x, 0)
            self.emit(c.flush_wall, (x-3, 0), (x+3, 0))
        self.box(81, 93, 1, 8, 0, 4, PLINTH, PLINTH_SHADE)
        self.emit(c.flush_wall, (81, 1), (93, 1))

    def tank(self, x, d):
        """A ribbed stainless steel cylinder."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, 0)
        for k in range(12):
            ink.fill(STEEL[0], (u-3, v-k, 6, 1))
            ink.fill(STEEL[1], (u-1, v-k, 1, 1))
            ink.fill(STEEL[2], (u+2, v-k, 1, 1))
            if k % 3 == 2:
                ink.fill(STEEL[2], (u-3, v-k, 6, 1))
        ink.fill(STEEL[1], (u-2, v-12, 4, 1))

    def apron(self):
        """The trodden ground in front of the set-back wall."""
        c, roof = self.canvas, self.roofs["apron"]
        self.deck(roof, 0, PAVING, PAVING_FLECKS, 9)
        c.clip(roof, 0)
        self.emit(c.flush_roof, 0)

    # -- The two large halls

    def lean_to(self):
        c, roof = self.canvas, self.roofs["lean"]
        self.ribs(roof, LEAN, GREEN, GREEN_ROW)
        self.emit(c.flush_roof, LEAN)
        a, b, far = (pygame.Vector2(self.plan(LEAN_TO[i])) for i in (1, 2, 3))
        self.stand(a, b, _shed_wall(LEAN, GREEN), LEAN, .86)
        self.stand(b, far, _shed_wall(LEAN, GREEN), LEAN)

    def corner_block(self):
        c, roof, z = self.canvas, self.roofs["corner"], CORNER_TOP
        self.ribs(roof, z, SHEET_LIGHT, SHEET_ROW)
        self.blotch(10, 34, z, 5, (SHEET, SHEET_ROW), 14)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        beyond = pygame.Vector2(0, 2.4)                 # Close the last columns at the far end.
        self.stand(self.corners[14]+beyond, self.corners[15], _corner_side, z, .9)
        self.stand((0, -.7), (CORNER[0], -.7), _corner_front, z)

    def tall_bay(self):
        c, roof, z = self.canvas, self.roofs["bay"], BAY
        east = CORNER[0]
        self.deck(roof, z, BAY_DECK, BAY_FLECKS)
        self.moss(20, TALL-6, 6, BACK-4, z, 150, BAY_FLECKS)
        for _ in range(16):                             # A few white repairs near the middle.
            c.ink.fill(self.rng.choice(PATCHES), (*c.point(self.rng.gauss(40, 5), self.rng.gauss(62, 7), z), 2, 1))
        self.slab(RIM_SHADE, TALL-6, TALL-4, CLAD, BACK, z)
        self.slab(RIM, TALL-4, TALL, CLAD, BACK, z)     # The broad parapet towards the lower hall.
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        for d in (22, 52, 80):                          # Machines along the east edge.
            self.unit(east+3, d, z)
        self.emit(c.flush_roof, z)
        self.stand((east, CLAD), (TALL, CLAD), _cladding, z, 1, OPEN)
        self.stand((east, self.corners[12].y), (east, CORNER[1]), _bay_side(z, True), z, .9)
        self.stand((east, CORNER[1]), (east, CLAD), _bay_side(z-CORNER_TOP, False), z, .9, CORNER_TOP)
        self.stand((east, BACK), (east, self.corners[12].y), _bay_side(z-STORE, True), z, .9, STORE)
        self.stand((east, UNDER), (TALL, UNDER), _undercroft, OPEN+2)
        self.slab(PAVING, east, TALL, CLAD, UNDER+1, 0)
        self.emit(c.flush_wall, (east, CLAD), (TALL, CLAD))

    def hall(self):
        """Dark asphalt behind a thin coping, with units on the front ledge."""
        c, roof, z = self.canvas, self.roofs["hall"], HALL
        for x in (91, 172, 179, 186, 193, 200):
            self.box(x, x+5, FRONT-3, FRONT, z-2, 5, AC, AC_SHADE)
            u, v = c.point(x+1, FRONT-3, z+2)
            c.ink.fill(AC_FAN, (u, v-1, 2, 2))
        self.emit(c.flush_wall, (TALL, FRONT), (WEST, FRONT))
        self.deck(roof, z, ASPHALT, ASPHALT_FLECKS)
        self.moss(TALL+4, WEST-3, FRONT+3, BACK-3, z, 620, ASPHALT_FLECKS)
        for x in SEAMS:
            c.line(JOINT, (x, FRONT, z), (x, BACK, z))
            c.line(ASPHALT_FLECKS[2], (x+1.5, FRONT, z), (x+1.5, BACK, z))
        c.line(JOINT, (TALL, 54, z), (WEST, 54, z))
        self.slab(JOINT, TALL, TALL+5, FRONT, BACK, z)  # The taller bay's shadow.
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["bay"], width=1)
        self.emit(c.flush_roof, z)
        self.stand((TALL, FRONT), (WEST+1.5, FRONT), _hall_front, z)

    def moss(self, x0, x1, d0, d1, z, count, colors):
        """Streaks that rain has drawn along the fall of a roof."""
        c, rng = self.canvas, self.rng
        for _ in range(count):
            x, d, reach = rng.uniform(x0, x1), rng.uniform(d0, d1), rng.uniform(2, 9)
            c.line(rng.choice(colors), (x, d, z), (x, min(d1, d+reach), z))

    def ribs(self, roof, z, color, row):
        """Corrugated roofing; the ribs run across the plan's x axis."""
        c = self.canvas
        c.stamp(roof, z, color)
        for x in range(-40, 240, 4):
            c.line(row, (x, -10, z), (x, 160, z))
        self.roofline(roof, z, tone(color, 1.08), row, width=1)

    # -- Low rooms and sheds

    def store(self):
        c, roof, z = self.canvas, self.roofs["store"], STORE
        self.deck(roof, z, PALE, PALE_FLECKS, 12)
        self.roofline(roof, z, COPING, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        p = self.corners
        self.stand(p[10]+pygame.Vector2(0, 2), p[11], _shed_wall(z, WHITE, 5), z, .88)
        self.stand(p[11], p[12], _shed_wall(z, WHITE), z)

    def annex(self):
        """The west porch: sheet walls, a concrete slab and an extractor."""
        c, roof, z, p = self.canvas, self.roofs["annex"], ANNEX, self.corners
        self.cyclone(223, 54, z)
        self.box(215, 219, 50, 63, z, 3, SHEET_LIGHT, SHEET_ROW)
        self.box(226, 230, 46, 50, z, 3, AC, AC_SHADE)
        self.emit(c.flush_roof, z)
        self.deck(roof, z, PALE, PALE_FLECKS, 14)
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        self.stand(p[17], p[18], _shed_wall(z, WHITE, 6), z)

    def cyclone(self, x, d, z):
        """A grey cyclone with a white cap."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        ink.fill(SOFFIT, (u-2, v-6, 5, 7))
        ink.fill(SHEET, (u-2, v-6, 3, 7))
        ink.fill(WHITE_LIGHT, (u-3, v-8, 7, 2))
        ink.fill(SOFFIT, (u-3, v-6, 7, 1))

    def back_rooms(self):
        c, p = self.canvas, self.corners
        roof, z = self.roofs["corridor"], CORRIDOR
        self.ribs(roof, z, GREEN, GREEN_ROW)
        self.emit(c.flush_roof, z)
        self.stand(p[6], p[7], _shed_wall(z, GREEN), z, .88)
        self.stand(p[7], p[8], _shed_wall(z, GREEN), z)
        roof, z = self.roofs["room"], ROOM
        self.deck(roof, z, BEIGE, BEIGE_FLECKS, 12)
        self.roofline(roof, z, COPING, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        self.stand((ROOMS[0], p[8].y), p[9], _plain(z), z, .88)
        self.stand((ROOMS[0], 134), (ROOMS[0], p[8].y), _plain(z-CORRIDOR), z, .88, CORRIDOR)
        roof, z = self.roofs["shed"], SHED
        self.deck(roof, z, PALE, PALE_FLECKS, 26)
        self.roofline(roof, z, COPING, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        self.stand(p[1], p[2], _shed_wall(z, WHITE), z, .88)
        self.stand(p[2], p[23], _plain(z-LOW), z, .88, LOW)
        self.stand(p[23], p[24], _shed_wall(z, WHITE, 5), z)
        roof, z = self.roofs["low"], LOW
        self.deck(roof, z, LOW_DECK, ASPHALT_FLECKS, 9)
        for x, size in ((80, 8), (88, 6), (152, 7), (158, 5)):      # White paint that flakes off.
            self.blotch(x, 112, z, size, PATCHES, 70)
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
