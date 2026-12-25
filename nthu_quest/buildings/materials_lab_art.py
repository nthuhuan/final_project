"""材料實驗室 (材料實驗館): a white-tiled laboratory with rounded stair towers.

References:
- The university's campus map photograph (marker 20, 材料實驗館,
  https://campusmap.cc.nthu.edu.tw) of the entrance and its black name board.
- Google Street View, July 2017: the road along the north side (24.79687 N,
  120.99086 E), the corner by the entrance (24.79687 N, 120.99106 E and
  24.79687 N, 120.99115 E) and the west lane (24.79652 N, 120.99056 E).
- The NLSC orthophotos (wmts.nlsc.gov.tw, PHOTO2 marked 2024 and earlier years)
  for every roof.

map.svg turns the campus so that real east faces the lower left and real north
the lower right:
- The three-storey north block has five windows a floor towards the road, among
  outdoor units under small green, orange and rusty hoods and one white duct.
- A blank stair tower with a rounded corner stands at either end of it. The
  eastern one holds the entrance below a flat concrete canopy.
- The lower south block is blank above its ground floor windows. Half of its
  roof is painted white and dotted with round vents.
- A small annexe, a bicycle shelter and tin sheds fill the remaining corners.

Trees and bamboo hide most of the east side from every street view. The south
block's wall there follows its west side, which has the same tile, windows and
hooded units; only its doorway and pipes by the north end are seen directly.

Plan x runs north along the east side and d runs west into the building, both in
art pixels from the south block's south-east corner.
"""
import pygame

from ..block_art import AC_FAN, BlockBuilding, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (5.6, 30.6), (27.9, 56.5), (1.7, 77.7), (55.1, 144.1), (68.2, 133.2), (97.2, 169.6), (83.0, 180.9),
    (111.3, 217.3), (128.3, 203.9), (134.0, 209.5), (197.6, 153.3), (193.0, 148.7), (210.0, 135.7),
    (181.3, 99.6), (205.0, 80.5), (177.1, 45.9), (159.1, 60.0), (169.0, 71.7), (159.4, 80.1), (164.0, 85.1),
    (156.9, 91.8), (141.0, 74.8), (149.2, 67.4), (95.1, 1.3), (54.1, 34.9), (32.8, 8.7),
)

# Plan stations, from the outline and the orthophoto.
SOUTH = 85            # The south block ends and the north block starts here.
FACE = 17             # The north block's east wall,
BACK = 105            # ... and the inner side of the western tower.
SHELTER = 131         # The bicycle shelter reaches from here
TOWER = 144           # ... to the stair towers.
WHITE = 146           # The north block's roof is painted white beyond this.
BOARD_AT = 172, -3.5   # The name board by the entrance.
SHAFT = 2, 22, 68, 92 # A light shaft in the south block's roof.

# Heights in art pixels.
STOREY = 14
ROOF = 3*STOREY+5
TOWER_TOP = ROOF+6
SOUTH_TOP = 29
ANNEXE = 17
SHED = 12
COVER = 13            # The shelter's roof.
CANOPY = 13

WALL = ("#d3d2cb", "#c7c6bf", "#e2e1db", "#b7b6af")
WORN = ("#c5c3ba", "#b9b7ae", "#d4d2ca", "#a5a39b")
COPE = "#e9e8e2"
SEAM = "#a9a79f"
STAIN = "#a7a59c"
PLINTH = "#85837b"
CONCRETE = "#bcb9ae"
CONCRETE_SHADE = "#8f8c83"
FRAME = "#eeeeea"
GLASS = ("#43525a", "#516168", "#394750")
GLINT = "#93aab3"
CURTAIN = "#b9b6a8"
SILL = "#aba89f"
VOID = "#2b2e31"
BROWN = "#8a7a62"
BROWN_DARK = "#66593f"
STEEL = "#c3c9ca"
STEEL_LIGHT = "#eceff0"
STEEL_DARK = "#7f8789"
UNIT = "#f4f3ee"
UNIT_SHADOW = "#83817a"
HOODS = {"green": ("#2f9a6a", "#207150"), "orange": ("#d9773a", "#a4532a"), "rust": ("#9a7a58", "#6e543c")}

DECK = "#918b84"
DECK_FLECKS = ("#9a948c", "#87817a", "#8c867e", "#a09a91")
DECK_DARK = "#7a757a"
PAINT = "#ece9e0"
PAINT_FLECKS = ("#f6f4ee", "#e0dbd0", "#e6e1d6", "#d9d2c5")
DIRT = ("#c3b9aa", "#aea394", "#d0c8ba")
SLATE = "#625f68"
SLATE_FLECKS = ("#6c6972", "#58555e", "#67636b")
BLUE = "#8398ab"
BLUE_FLECKS = ("#8da2b4", "#788da0")
RIM = "#d4d1c8"
RIM_SHADE = "#8b877e"
RUST = "#8d5f50"
TEAL = "#5f9c9c"
TIN = "#d9dcd8"
TIN_RIB = "#b9beba"
CREAM = "#e6dfca"
CREAM_RIB = "#cfc7b0"

BAMBOO = ("#4f7d43", "#6f9c51", "#355b35", "#93b765")
BIKES = ("#a83c3c", "#3c5f94", "#50555a", "#c9c9c3")
BOARD = "#25282a"
LETTER = "#e6e8e3"
PAVING = "#aaa79e"

# The road front: columns out of 64 for five windows on every floor.
WINDOWS = 6, 17, 27, 38, 48


def materials_lab_props(shape, rings, mask):
    """Build 材料實驗室 on its outline; [] if the footprint has changed."""
    return _Laboratory(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _window(wall, x, y, w, h, rng):
    """Two sliding sashes below a transom, in a white frame on a stained sill."""
    wall.fill(SILL, (x-1, y-1, w+2, 1))
    wall.fill(FRAME, (x, y, w, h))
    middle = x+w//2
    for left, right in ((x, middle), (middle+1, x+w)):
        wall.fill(rng.choice(GLASS), (left, y, right-left, 2))
        wall.fill(CURTAIN if rng.random() < .25 else rng.choice(GLASS), (left, y+3, right-left, h-3))
        if rng.random() < .6:
            wall.fill(GLINT, (left, y+3, 1, (h-3)//2))
    wall.fill(COPE, (x-1, y+h, w+2, 1))
    wall.fill(STAIN, (x+rng.randrange(w), y+h+1, 1, rng.randint(1, 3)))


def _unit(wall, x, y, rows=3):
    """An outdoor unit: a dark round fan, and its shadow on the pale wall."""
    wall.fill(UNIT, (x, y, 4, rows))
    wall.fill(STEEL, (x+3, y, 1, rows))
    wall.fill(AC_FAN, (x+1, y+1, 2, 1))
    wall.fill(UNIT_SHADOW, (x, y+rows, 4, 1))


def _hood(wall, x, y, kind):
    """An outdoor unit under a small sloping hood."""
    top, edge = HOODS[kind]
    wall.fill(top, (x-1, y, 6, 1))
    wall.fill(edge, (x-1, y+1, 6, 1))
    _unit(wall, x, y+2)


def _duct(wall, x, y, rows, w=1):
    """A round white duct with its shaded side."""
    wall.fill(STEEL_LIGHT, (x, y, w, rows))
    wall.fill(STEEL_DARK, (x+w, y, 1, rows))


def _finish(wall, foot=2):
    """Pale coping, the shade below it and a dark plinth."""
    width, height = wall.get_size()
    wall.fill(COPE, (0, 0, width, 1))
    wall.fill(SEAM, (0, 1, width, 1))
    if foot:
        wall.fill(PLINTH, (0, height-foot, width, foot))
    return wall


def _runs(wall, count, rng, top=2):
    """Faint runs of rain below the coping."""
    for _ in range(count):
        wall.fill(STAIN, (rng.randrange(wall.get_width()), top, 1, rng.randint(2, 7)))


def _north_wall(width, rng):
    """The road front: every window, unit and hood where the photograph has it."""
    wall = tiles(width, ROOF, rng, WALL)
    _runs(wall, 7, rng)
    top = lambda storey: ROOF-storey*STOREY-12          # The head of a floor's windows.
    for storey in range(3):
        for x in WINDOWS:
            _window(wall, x, top(storey), 5, 7, rng)
    _duct(wall, 12, 0, top(0)+4, 1)                     # Down from the roof to a unit by the first window.
    y = top(2)
    wall.fill(GLASS[0], (24, y, 2, 2))
    _unit(wall, 23, y+5)
    _unit(wall, 33, y)
    _duct(wall, 35, y+3, 5)
    y = top(1)
    _unit(wall, 1, y+5, 3)
    _hood(wall, 22, y-1, "rust")
    _hood(wall, 33, y-2, "orange")
    _unit(wall, 44, y)
    y = top(0)
    _unit(wall, 1, y+1)
    _unit(wall, 12, y+4, 3)
    _hood(wall, 22, y-1, "green")
    _unit(wall, 33, y+1)
    _unit(wall, 34, y+5)
    _hood(wall, 44, y-2, "green")
    for x in range(width):                        # A slack cable along the ground floor.
        if x % 9:
            wall.fill(SEAM, (x, ROOF-3-(x % 9 in (1, 8)), 1, 1))
    return _finish(wall)


def _east_wall(width, rng):
    """The recessed side between the south block and the bicycle shelter."""
    wall = tiles(width, ROOF, rng, WORN)
    _runs(wall, 5, rng)
    for storey in range(3):
        y = ROOF-storey*STOREY-12
        for k, x in enumerate((3, 14, 23)):
            _window(wall, x, y, 5, 7, rng)
            if (k+storey) % 3 != 1:
                _unit(wall, x-(3 if k else -5), y+4)
    for x in (11, 21):                                  # Exhaust risers for the fans on the roof.
        _duct(wall, x, 0, ROOF-(12 if x == 11 else 26))
    return _finish(wall)


def _over_shelter(width, rng):
    """The north block's wall above the bicycle shelter."""
    wall = tiles(width, ROOF-COVER, rng, WORN)
    for y in (6, 6+STOREY):
        _window(wall, 2, y, 4, 7, rng)
    return _finish(wall, 0)


def _rounded(wall, columns, start, end):
    """Let the light fall away around a rounded corner, column by column."""
    first = wall.get_width()-columns
    for k in range(columns):
        value = round(255*(start+(end-start)*k/max(1, columns-1)))
        wall.fill((value, value, value, 255), (first+k, 0, 1, wall.get_height()), pygame.BLEND_RGBA_MULT)


def _entrance(width, rng):
    """The tower's front: two windows over the doorway, then a blank curve."""
    wall = tiles(width, TOWER_TOP, rng, WALL)
    _runs(wall, 3, rng)
    _finish(wall)
    for storey in (1, 2):
        _window(wall, 7, TOWER_TOP-storey*STOREY-12, 4, 7, rng)
    foot = TOWER_TOP
    wall.fill(CONCRETE_SHADE, (1, foot-CANOPY, 13, 2))      # Shade below the canopy.
    wall.fill(CONCRETE, (3, foot-CANOPY+2, 9, CANOPY-2))    # The concrete surround,
    wall.fill(VOID, (4, foot-CANOPY+1, 7, CANOPY-1))        # ... a dark doorway
    wall.fill(STEEL, (4, foot-9, 7, 1))
    wall.fill(GLASS[1], (8, foot-8, 3, 8))                  # ... and one leaf of glass.
    wall.fill(GLINT, (9, foot-7, 1, 4))
    wall.fill(STEEL, (7, foot-8, 1, 8))
    wall.fill("#b3524a", (1, foot-7, 1, 2))                 # The hydrant beside it.
    _rounded(wall, 6, 1, .93)
    return wall


def _blank(height, colors=WALL, foot=2):
    def wall(width, rng):
        image = tiles(width, height, rng, colors)
        _runs(image, max(1, width//5), rng)
        return _finish(image, foot)
    return wall


def _south_side(width, rng):
    """A blank upper band over ground floor windows, hooded units and a door."""
    wall = tiles(width, SOUTH_TOP, rng, WORN)
    _runs(wall, 9, rng)
    wall.fill(SEAM, (0, 9, width, 1))
    for x in (17, 36):                                  # Movement joints.
        wall.fill(WORN[3], (x, 0, 1, SOUTH_TOP))
    y = SOUTH_TOP-13
    for x in (3, 10, 20, 28):
        _window(wall, x, y, 5, 8, rng)
    for x, kind in ((4, "rust"), (22, "rust"), (28, "rust")):
        _hood(wall, x, 10, kind)
    _unit(wall, 11, 11)
    door = width-13                                     # The tiled porch and its brown double door.
    wall.fill(WALL[2], (door-1, y-1, 9, 14))
    wall.fill(WALL[1], (door-1, y+1, 9, 1))
    wall.fill(BROWN, (door, y+2, 7, 11))
    wall.fill(VOID, (door+2, y+3, 3, 10))
    wall.fill(BROWN_DARK, (door+1, y+7, 1, 1))
    wall.fill(BROWN_DARK, (door+5, y+7, 1, 1))
    for x in (width-16, width-3):
        _duct(wall, x, 2, SOUTH_TOP-4)
    return _finish(wall)


def _south_return(width, rng):
    """The short wall that turns towards the entrance, with one window."""
    wall = tiles(width, SOUTH_TOP, rng, WORN)
    wall.fill(SEAM, (0, 9, width, 1))
    _runs(wall, 3, rng)
    _window(wall, 3, SOUTH_TOP-13, 6, 8, rng)
    _unit(wall, 7, SOUTH_TOP-7)
    return _finish(wall)


def _shelter(width, rng):
    """Bicycles in the shade below a thin roof on steel posts."""
    wall = pygame.Surface((width, COVER), pygame.SRCALPHA)
    wall.fill("#4a4c4d")
    wall.fill("#5b5d5d", (0, 4, width, 3))
    for x in range(1, width-1, 3):
        color = rng.choice(BIKES)
        wall.fill(VOID, (x, COVER-3, 1, 2))
        wall.fill(VOID, (x+2, COVER-3, 1, 2))
        wall.fill(color, (x, COVER-4, 2, 1))
        wall.fill(color, (x+1, COVER-5, 1, 1))
    for x in (0, width//2, width-1):
        wall.fill(STEEL, (x, 2, 1, COVER-2))
    wall.fill(TIN, (0, 0, width, 1))
    wall.fill(STEEL_DARK, (0, 1, width, 1))
    wall.fill(PAVING, (0, COVER-1, width, 1))
    return wall


def _tin(height):
    """Corrugated sheet: a rib every other column."""
    def wall(width, rng):
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        image.fill(TIN)
        for x in range(1, width, 2):
            image.fill(TIN_RIB, (x, 0, 1, height))
        image.fill(COPE, (0, 0, width, 1))
        image.fill(PLINTH, (0, height-1, width, 1))
        return image
    return wall


def _annexe(width, rng):
    wall = _blank(ANNEXE, WORN)(width, rng)
    _window(wall, 4, ANNEXE-11, 5, 7, rng)
    _window(wall, 13, ANNEXE-11, 5, 7, rng)
    return wall


# -- The building -----------------------------------------------------------

class _Laboratory(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[2], OUTLINE[3], 160, TOWER_TOP+12)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far = 300
        level = lambda x0, x1, d0, d1: ((x0, d0), (x1, d0), (x1, d1), (x0, d1))
        self.roofs = self.share(
            annexe=level(-far, -.5, -far, far),
            south=level(-far, SOUTH, -far, 123),
            entrance=level(TOWER, far, -far, self.corners[8].y+.4),
            shelter=level(SOUTH, TOWER, -far, FACE),
            west=level(TOWER, far, BACK-.4, far),
            sheds=level(-far, TOWER, 112, far),
            main=())

    def heights(self):
        tops = {"annexe": ANNEXE, "south": SOUTH_TOP, "entrance": TOWER_TOP, "shelter": COVER,
                "west": TOWER_TOP, "sheds": SHED, "main": ROOF}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.name_board()
        self.canopy()
        self.stair_tower()
        self.shelter()
        self.bamboo()
        self.north_block()
        self.west_tower()
        self.sheds()
        self.south_block()
        self.annexe()
        self.seal(self.heights(), WORN[3])
        return self.canvas.props

    # -- In front of the walls

    def name_board(self):
        """材料實驗館 in white on a black board between two posts."""
        c, ink = self.canvas, self.canvas.ink
        x, d = BOARD_AT
        u, v = c.point(x, d)
        for post in (u-7, u+6):
            ink.fill(BOARD, (post, v-10, 1, 10))
        ink.fill(BOARD, (u-7, v-10, 14, 1))
        ink.fill(BOARD, (u-6, v-8, 12, 5))
        for k in range(5):                              # Five characters over the English line.
            ink.fill(LETTER, (u-5+2*k, v-7, 1, 2))
        ink.fill("#8f9490", (u-4, v-4, 8, 1))
        self.emit(c.flush_object, x, d)

    def canopy(self):
        """The flat concrete slab over the entrance and the ramp below it."""
        c, near = self.canvas, self.corners[6].y
        left, right, edge = TOWER+4, TOWER+21, near-4
        self.box(left, right, edge, near, CANOPY, 2, "#dedbd1", CONCRETE)
        c.face(CONCRETE_SHADE, (right, edge, CANOPY), (right, near, CANOPY),
               (right, near, CANOPY+2), (right, edge, CANOPY+2))
        self.emit(c.flush_wall, (left, edge), (right, edge))
        self.slab(PAVING, TOWER+6, TOWER+20, near-6, near, 0)
        self.slab("#c5c2b8", TOWER+7, TOWER+19, near-5, near, 0)
        self.emit(c.flush_wall, (left, near), (right, near))

    def bamboo(self):
        """Clumps that hide the foot of the south block from the car park."""
        for x, size in ((78, 8), (58, 11), (52, 9), (31, 10), (24, 8), (6, 11)):
            self.shrub(x, -4, size, 0, BAMBOO)
            self.emit(self.canvas.flush_object, x, -4)

    # -- Blocks

    def tower_roof(self, name, hatch):
        """Dark roofing inside a pale parapet, with a white hatch."""
        roof, z = self.roofs[name], TOWER_TOP
        self.deck(roof, z, SLATE, SLATE_FLECKS, 9)
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        x, d = hatch
        self.box(x, x+6, d, d+6, z, 3, COPE, RIM, "#4d4a53")
        self.emit(self.canvas.flush_roof, z)

    def stair_tower(self):
        front, corner, inner = self.corners[6], self.corners[7], self.corners[8]
        self.tower_roof("entrance", (TOWER+4, 8))
        self.stand((TOWER, front.y), corner, _entrance, TOWER_TOP)
        self.stand(corner, inner, _blank(TOWER_TOP), TOWER_TOP, .92)

    def shelter(self):
        c, roof = self.canvas, self.roofs["shelter"]
        self.deck(roof, COVER, TIN, (TIN_RIB, COPE), 8)
        for x in range(SHELTER, TOWER, 3):
            c.line(TIN_RIB, (x, -3, COVER), (x, FACE, COVER))
        c.clip(roof, COVER)
        self.emit(c.flush_roof, COVER)
        self.stand(self.corners[6], (TOWER, self.corners[6].y), _shelter, COVER)

    def north_block(self):
        c, roof, z = self.canvas, self.roofs["main"], ROOF
        self.fans()
        self.deck(roof, z, DECK, DECK_FLECKS)
        self.slab(DECK_DARK, 127, WHITE, 80, 110, z)
        for x, d, size, count in ((110, 60, 12, 60), (98, 90, 9, 40), (122, 40, 9, 35)):
            self.blotch(x, d, z, size, ("#87817a", "#9c968e", "#7f7a73"), count)
        painted = self.zone((WHITE, 0), (300, 0), (300, 200), (WHITE, 200)).overlap_mask(roof, (0, 0))
        self.deck(painted, z, PAINT, PAINT_FLECKS, 16)
        for d in range(24, 104, 9):                     # Dirt gathers along the old joint.
            self.blotch(152, d, z, 2.4, DIRT, 5)
        c.line(DIRT[1], (157, FACE, z), (157, BACK, z))
        c.line(DIRT[0], (158, 52, z), (178, 44, z))
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["entrance"], self.roofs["west"])
        self.box(98, 103, 98, 104, z, 4, STEEL, STEEL_DARK, "#77716b")      # A vent with its bent pipe.
        c.line(STEEL_LIGHT, (92, 95, z+2), (99, 98, z+4), 2)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[9], self.corners[10], _north_wall, z, .94)
        self.stand(self.corners[8], self.corners[9], _blank(z), z)
        self.stand((SHELTER, FACE), (TOWER, FACE), _over_shelter, z, 1, COVER)
        self.stand(self.corners[4], self.corners[5], _east_wall, z)

    def fans(self):
        """Exhaust fans at the east edge, joined by bright looping ducts."""
        c, z = self.canvas, ROOF
        for x in (138, 124, 110):
            self.box(x-3, x+3, 26, 32, z, 5, STEEL, STEEL_DARK, "#6f6a65")
            c.ink.fill(AC_FAN, (*c.point(x-1, 26, z+3), 2, 1))
            c.line(STEEL_DARK, (x, 26, z+4), (x, 20, z+4), 2)
            c.line(STEEL_LIGHT, (x, 26, z+5), (x, 20, z+5))
            c.line(STEEL_LIGHT, (x, 20, z+5), (x, 20, z), 1)
        c.line(STEEL_DARK, (106, 22, z+6), (140, 22, z+6))
        c.line(STEEL_LIGHT, (106, 22, z+7), (140, 22, z+7))
        self.emit(c.flush_roof, z)

    def west_tower(self):
        inner, corner, end = self.corners[11], self.corners[12], TOWER_TOP
        self.tower_roof("west", (TOWER+5, 109))
        self.stand((TOWER, BACK), (inner.x, BACK), _blank(end-ROOF, WALL, 0), end, 1, ROOF)
        self.stand(inner, corner, _blank(end), end, .92)

    def sheds(self):
        """Tin roofs on the lane side, mostly behind the north block."""
        c, roof, z = self.canvas, self.roofs["sheds"], SHED
        self.deck(roof, z, CREAM, (CREAM_RIB, COPE), 14)
        self.slab("#a8adb2", 84, 97, 133, 158, z)
        for x in range(87, TOWER, 4):
            c.line(CREAM_RIB, (x, 108, z), (x, 158, z))
        c.clip(roof, z)
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[13], self.corners[14], _tin(z), z, .92)

    def south_block(self):
        c, roof, z = self.canvas, self.roofs["south"], SOUTH_TOP
        self.deck(roof, z, DECK, DECK_FLECKS)
        self.blotch(20, 105, z, 10, ("#9c8f80", "#857d74"), 60)
        self.deck(self.zone((58, 88), (84, 88), (84, 119), (58, 119)), z, BLUE, BLUE_FLECKS, 14)
        self.deck(self.zone((0, 0), (SOUTH, 0), (SOUTH, 67), (0, 67)), z, PAINT, PAINT_FLECKS, 16)
        for x, d, size, count in ((16, 34, 7, 26), (80, 58, 5, 14), (8, 8, 5, 12), (38, 22, 4, 10)):
            self.blotch(x, d, z, size, DIRT, count)
        for a, b in (((47, 0), (47, 65)), ((47, 65), (0, 65)), ((31, 0), (31, 28)), ((60, 0), (60, 38))):
            c.line(RUST if a[0] == 47 else DIRT[1], (*a, z), (*b, z))
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["main"])
        self.shaft()
        for x, d in ((70, 60), (72, 26), (40, 58), (40, 24), (13, 58), (14, 22), (22, 38), (69, 97)):
            self.vent(x, d, z, STEEL_LIGHT, STEEL)
        self.vent(38, 97, z, "#a85f52", RUST)
        for x, d in ((79, 44), (79, 104)):              # Units against the taller block.
            self.unit(x, d, z)
        self.emit(c.flush_roof, z)
        self.stand((SOUTH, 0), (SOUTH, FACE), _south_return, z, .92)
        self.stand((0, 0), (SOUTH, 0), _south_side, z)

    def shaft(self):
        """A deep light well with teal glass at its foot."""
        x0, x1, d0, d1 = SHAFT
        z = SOUTH_TOP
        self.slab(CREAM, x0, x1, d0, d1, z)
        self.slab(CONCRETE_SHADE, x0+2, x1-2, d0+3, d1-3, z)
        self.slab("#3d4446", x0+2, x1-6, d0+3, d1-3, z)
        self.slab(TEAL, x0+4, x1-8, d0+6, d1-7, z)
        self.slab("#86bdb9", x0+9, x1-8, d0+6, d1-12, z)

    def vent(self, x, d, z, top, side):
        """A round roof vent on a short collar."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        pygame.draw.ellipse(ink, DIRT[1], (u-3, v-1, 8, 5))
        pygame.draw.ellipse(ink, tone(side, .8), (u-3, v-2, 6, 5))
        pygame.draw.ellipse(ink, top, (u-3, v-4, 6, 5))
        ink.fill(side, (u-1, v-2, 2, 1))

    def annexe(self):
        c, roof, z = self.canvas, self.roofs["annexe"], ANNEXE
        self.deck(roof, z, TIN, (COPE, TIN_RIB), 14)
        for d in range(37, 68, 5):
            c.line(TIN_RIB, (-34, d, z), (0, d, z))
        c.clip(roof, z)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["south"], width=1)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[0], self.corners[1], _annexe, z)
