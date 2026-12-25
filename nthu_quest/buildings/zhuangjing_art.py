"""莊敬樓: a five-storey slab of pale tile under a roof of solar panels.

The staff dormitory at 西院 41-44, built in 1984 (year 73) according to the
university's table of dormitory maintenance fees.

References:
- Google Street View, July 2017: the east side from 24.79743 N, 120.99098 E,
  the north end from 24.79746 N, 120.99062 E and 24.79735 N, 120.99056 E, the
  west side from 24.79718 N, 120.99037 E.
- Visitors' photo spheres on Google Maps from 2026: the east side at
  24.79722 N, 120.99096 E and 24.79756 N, 120.99089 E, the south end and the
  frame of the solar roof at 24.79687 N, 120.99090 E.
- The NLSC orthophotos (wmts.nlsc.gov.tw): PHOTO2, marked 2024, for the solar
  roof, and PHOTO2019 for the parapet and stair heads before it was built.

map.svg turns the campus so that real east faces the lower left and real north
the lower right:
- The long east side has nine columns of four-leaf windows, set in shallow grey
  recesses between white piers. Every other pier is ventilated: its panels
  change tone from floor to floor and carry a pair of round vents.
- The north end is a blank white wall.
- The entrances and their four stair towers are on the west side, out of sight;
  only the tower heads show behind the roof.

No photograph shows more of the low southern annexe than its white roof, so its
wall is kept plain.

Plan x runs north along the east side and d runs west into the building, both in
art pixels from the south-east corner.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, same_outline, tiles
from ..plan_canvas import tone
from ..solar_art import STEEL_SHADE, solar_canopy


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (0.9, 17.2), (26.0, 44.8), (19.7, 49.4), (165.0, 220.2), (204.6, 184.8), (193.3, 171.7), (184.8, 171.0),
    (195.0, 162.2), (185.1, 151.9), (174.2, 161.5), (174.2, 149.1), (153.3, 123.0), (158.3, 119.1), (121.2, 73.1),
    (110.5, 80.9), (111.6, 72.4), (92.2, 48.4), (84.7, 47.6), (93.9, 39.9), (83.7, 29.3), (75.2, 38.1), (75.2, 26.4),
    (62.8, 13.4), (45.1, 28.6), (20.0, 0.3),
)

# Plan stations read off the orthophotos.
LENGTH = 224.2
BACK = 53             # The west wall between the stair towers.
TOWERS = (26, 41.5), (83, 100), (123, 143), (185, 200)      # Stair towers from x to x.
FRAME = 100, 123      # White beams join the middle two, with open wells between them.
SOLAR_X = 3, 221      # The panels, from end to end
SOLAR_D = 4, 27.5, 51 # ... and from eave to ridge to eave.
SOLAR_ROWS = 44
SHRUBS = (            # (x, d, size) along the east foot, nearest first.
    (211, -4, 10), (189, -4, 13), (180, -3, 10), (164, -3, 10), (155, -4, 13), (136, -3, 10), (114, -4, 13),
    (105, -3, 10), (86, -4, 11), (65, -4, 13), (56, -3, 10), (37, -4, 12), (14, -3, 10),
)

# Heights in art pixels.
FLOORS = 5
STOREY = 13
PARAPET = 4
ROOF = FLOORS*STOREY+PARAPET
TOWER_TOP = ROOF+3
SOLAR_EAVE = ROOF+2
SOLAR_RIDGE = ROOF+7
ANNEX = 11

# The rhythm of the east side, in screen columns.
BAYS = 9
WINDOW = 9, 6         # Columns and rows of a window, frame included.
SOUTH_MARGIN = 6      # Wall left of the first window
NORTH_MARGIN = 3      # ... and right of the last.
SILL = 4              # Rows of wall below a window.
VENTED = 1, 3, 5, 7   # Bays with a ventilated pier to their right.
SPLIT = 6             # The bay whose top floor has a narrow window of its own.
COOLERS = {(8, 3), (7, 1), (7, 4), (6, 2), (5, 3), (4, 1), (3, 2), (2, 4), (1, 1), (1, 3), (0, 2)}     # (bay, floor)

TILE = ("#dcdcd6", "#d4d4ce", "#e6e6e0", "#c6c6c0")
RECESS = ("#b7b6ae", "#aeada5", "#c1c0b8", "#9f9e96")
RECESS_EDGE = "#8c8b84"
VENT_PANEL = "#c3c4bf"
VENT = "#4b4d4e"
BLANK = ("#e4e4df", "#dededa", "#ededea", "#d2d2cd")
PATCH = "#cfcfca"
STREAK = "#a09f98"
STREAK_DARK = "#6f6e69"
COPING = "#f0efe9"
COPING_SHADE = "#a9a89f"
WINDOW_FRAME = "#34383a"
PANES = ("#8d9490", "#6e7877", "#a9aaa0", "#56605f")
GLINT = "#c3cfd0"
BLIND = "#c9c7ba"
BAR = "#7d7c77"
PIPE = "#c9c9c4"

DECK = "#8e8a80"
DECK_FLECKS = ("#979388", "#847f75", "#9d988c", "#7b776e")
TOWER_ROOF = "#b9b1a0"
TOWER_FLECKS = ("#c4bcab", "#aca493", "#a59d8d")
WELL = "#3b4149"
METAL = "#e6e9e8"
METAL_RIB = "#cbd1d2"
LEAVES = ("#46663b", "#5f8248", "#2f472b", "#86a55f")


def zhuangjing_props(shape, rings, mask):
    """Build 莊敬樓 on its outline; [] if the footprint has changed."""
    return _Dormitory(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _streaks(wall, x, y, w, rows, rng, color=STREAK):
    """Rain marks below a coping or a sill."""
    for _ in range(max(1, w//4)):
        wall.fill(tone(color, rng.uniform(1, 1.15)), (x+rng.randrange(w), y, 1, rng.randint(1, rows)))


def _window_row(floor):
    """The top row of the windows on a floor, counted from the ground."""
    return ROOF-floor*STOREY-SILL-WINDOW[1]


def _bays(width):
    """The left column of every window, from south to north."""
    room = width-SOUTH_MARGIN-NORTH_MARGIN-WINDOW[0]
    return [SOUTH_MARGIN+round(k*room/(BAYS-1)) for k in range(BAYS)]


def _window(wall, x, y, w, h, rng, barred=False):
    """Sliding leaves of dim glass, curtains and blinds in a black frame."""
    wall.fill(WINDOW_FRAME, (x, y, w, h))
    middle = w//2
    for left, columns in ((1, 1), (2, middle-2), (middle+1, middle-2), (w-2, 1)) if w > 5 else ((1, w-2),):
        pane = rng.choice(PANES)
        wall.fill(pane, (x+left, y+1, columns, h-2))
        chance = rng.random()
        if chance < .18:                                # A blind, seen as pale slats.
            for row in range(y+1, y+h-1, 2):
                wall.fill(BLIND, (x+left, row, columns, 1))
        elif chance < .5:
            wall.fill(GLINT, (x+left, y+1, 1, 1))
    if barred:
        for column in range(x+1, x+w-1, 2):
            wall.fill(BAR, (column, y+1, 1, h-2))
    wall.fill(tone(TILE[2], 1.04), (x, y+h, w, 1))      # The lit sill.


def _cooler(wall, x, y):
    """An outdoor unit on brackets, with its shadow."""
    wall.fill(STREAK_DARK, (x, y+1, 6, 4))
    wall.fill(AC, (x, y, 5, 4))
    wall.fill(AC_SHADE, (x+4, y, 1, 4))
    wall.fill(AC_FAN, (x+1, y+1, 2, 2))


def _east_wall(width, rng):
    """White piers and grey recesses with a window on each floor."""
    wall = tiles(width, ROOF, rng, TILE)
    w, h = WINDOW
    bays = _bays(width)
    for k, x in enumerate(bays):
        wall.blit(tiles(w+2, ROOF-PARAPET, rng, RECESS), (x-1, PARAPET))
        wall.fill(RECESS_EDGE, (x-1, PARAPET, w+2, 1))
        wall.fill(RECESS_EDGE, (x-1, PARAPET, 1, ROOF-PARAPET))
        if k in VENTED:
            left, right = x+w+1, bays[k+1]-1
            for floor in range(FLOORS):
                top = ROOF-(floor+1)*STOREY
                wall.fill(VENT_PANEL, (left, top, right-left, STOREY//2))
                for column in (left+1, right-2):
                    wall.fill(VENT, (column, top+STOREY-4, 1, 1))
    for k, x in enumerate(bays):
        for floor in range(FLOORS):
            y = _window_row(floor)
            if k == SPLIT and floor == FLOORS-1:
                _window(wall, x, y, 3, h, rng)
                _window(wall, x+4, y, w-4, h, rng)
            else:
                _window(wall, x, y, w, h, rng, barred=not floor)
            _streaks(wall, x, y+h+1, w, 3, rng)
            if (k, floor) in COOLERS:
                _cooler(wall, x+(w-5 if k % 2 else 0), y+h-1)
    wall.fill(COPING, (0, 0, width, 1))
    _streaks(wall, 0, 1, width, 3, rng, COPING_SHADE)
    wall.fill(RECESS_EDGE, (0, ROOF-1, width, 1))
    return wall


def _north_wall(width, rng):
    """Blank white tile with old repairs and a rainwater pipe."""
    wall = tiles(width, ROOF, rng, BLANK, 34)
    for _ in range(5):                                  # Patches where the tiles were made good.
        x, y = rng.randrange(4, width-7), rng.randrange(8, ROOF-10)
        wall.fill(PATCH, (x, y, rng.randint(2, 5), 1))
        wall.fill(PATCH, (x+rng.randint(0, 2), y+1, rng.randint(1, 3), 1))
    _streaks(wall, 0, 1, width, 9, rng, PATCH)
    wall.fill(PIPE, (width-3, 2, 1, ROOF-2))
    wall.fill(tone(PIPE, .8), (width-2, 2, 1, ROOF-2))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(tone(BLANK[3], .85), (0, ROOF-1, width, 1))
    return wall


def _tower_wall(height):
    """The plain tiled side of a stair tower."""
    def wall(width, rng):
        image = tiles(width, height, rng, TILE)
        _streaks(image, 0, 1, width, min(height, 6), rng)
        image.fill(COPING, (0, 0, width, 1))
        return image
    return wall


def _annex_wall(width, rng):
    wall = tiles(width, ANNEX, rng, RECESS)
    wall.fill(METAL, (0, 0, width, 1))
    wall.fill(STEEL_SHADE, (0, 1, width, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Dormitory(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[2], OUTLINE[3], 63, SOLAR_RIDGE+12)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far = 200
        head = lambda x0, x1: ((x0, BACK), (x1, BACK), (x1, far), (x0, far))
        parts = self.share(annex=((-far, -far), (-5, -far), (-5, 6), (.3, 6), (.3, far), (-far, far)),
                           frame=head(*FRAME), **{f"tower{k}": head(*span) for k, span in enumerate(TOWERS)}, main=())
        heads = parts["frame"]
        for k in range(len(TOWERS)):
            heads.draw(parts[f"tower{k}"], (0, 0))
        self.roofs = {"annex": parts["annex"], "heads": heads, "main": parts["main"]}

    def heights(self):
        tops = {"annex": ANNEX, "heads": TOWER_TOP, "main": ROOF}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.shrubs()
        self.solar_roof()
        self.main_roof()
        self.walls()
        self.stair_heads()
        self.annex()
        self.seal(self.heights(), TILE[1])
        return self.canvas.props

    # -- Pieces

    def shrubs(self):
        """Evergreens between the building and the lane."""
        for x, d, size in SHRUBS:
            self.shrub(x, d, size, 0, LEAVES)
            self.emit(self.canvas.flush_object, x, d)

    def solar_roof(self):
        """Two shallow slopes of panels on a steel frame over the old roof."""
        solar_canopy(self, SOLAR_X, SOLAR_D, ROOF, SOLAR_EAVE, SOLAR_RIDGE, SOLAR_ROWS)

    def main_roof(self):
        """What the panels leave free: the old parapet and its thick piers."""
        c, roof, z = self.canvas, self.roofs["main"], ROOF
        self.deck(roof, z, DECK, DECK_FLECKS)
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["heads"])
        columns = c.span((0, 0), (LENGTH, 0))
        bays = _bays(columns)
        for left, right in zip(bays, bays[1:]):
            x0, x1 = ((column+shift)*LENGTH/columns for column, shift in ((left, WINDOW[0]+1), (right, -1)))
            self.slab(COPING, x0, x1, 0, 4, z)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)

    def walls(self):
        v = self.corners
        self.stand(v[2], v[3], _east_wall, ROOF)
        self.stand(v[3], v[4], _north_wall, ROOF, .95)

    def stair_heads(self):
        """The tops of the western stair towers, behind the panels."""
        c, roof, z, v = self.canvas, self.roofs["heads"], TOWER_TOP, self.corners
        self.deck(roof, z, TOWER_ROOF, TOWER_FLECKS, 8)
        self.roofline(roof, z, COPING, COPING_SHADE, width=1)
        x0, x1 = FRAME
        self.slab(COPING, x0, x1, BACK, 63, z)
        middle = (x0+x1)/2
        for a, b in ((x0+1, middle-1), (middle+1, x1-1)):      # Open wells between white beams.
            self.slab(WELL, a, b, BACK, 56.5, z)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        for a, b in (TOWERS[0], (TOWERS[1][0], TOWERS[2][1]), TOWERS[3]):
            self.stand((a, BACK), (b, BACK), _tower_wall(z-ROOF), z, 1, ROOF)
        for a, b in ((6, 7), (11, 12), (17, 18)):              # Their north sides, down to the ground.
            self.stand(v[a], v[b], _tower_wall(z), z, .92)
        for a, b in ((6, 5), (17, 16)):
            self.stand(v[a], v[b], _tower_wall(ROOF), ROOF, .92)

    def annex(self):
        """A low shed with a white metal roof against the south end."""
        c, roof, z = self.canvas, self.roofs["annex"], ANNEX
        self.deck(roof, z, METAL, (METAL_RIB,), 40)
        for d in range(10, 33, 3):
            c.line(METAL_RIB, (-38, d, z), (1, d, z))
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["main"], width=1)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[0], self.corners[1], _annex_wall, z)
