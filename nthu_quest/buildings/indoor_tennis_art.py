"""室內網球場 (indoor tennis court): a green sheet-metal hall under one great arch.

References:
- The campus map's photograph of the north-east corner with the signboard
  (https://campusmap.cc.nthu.edu.tw/tour/spring51.jpg).
- Google Street View, July 2017: the drive at the north-east corner at
  24.79663 N, 120.99061 E, and the lawn before the entrance at 24.79652 N,
  120.99061 E. The openings of the east side were measured from these two.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roof.

map.svg turns the campus so that real north faces the lower right and real east
faces the lower left, which leaves two sides of the hall in view:
- East: the arched gable. White brick at the foot, a long ribbon of dark
  windows, then ribbed cladding with four tall roller shutters. Pairs of open
  ladders flank every shutter, each with a fan at the bottom, and
  one more pair stands above the middle. The recessed entrance is near the right
  end, with a red apron, an entry pad and a corner window beyond it.
- North: the low eave. Darker cladding between pale downpipes, the same brick,
  and the red fire main with its two bollards.
The vault is pale mint sheet with three tan patches, a flashing across its
middle, and leaf litter along the north gutter.

Plan x runs north along the gable and d runs west into the hall, both in art
pixels from the south-east corner.
"""
import math

import pygame

from ..block_art import BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = ((107.0, 1.7), (1.3, 128.3), (149.7, 246.7), (222.2, 156.5), (252.1, 117.4))

WIDTH, DEPTH = 189.8, 164.9

# Heights in art pixels, from the pavement.
BRICK = 6
RIBBON = 7, 15        # The long window, from sill to head.
SILL = 23             # Foot of the shutters and the fans.
EAVE = 27
HEAD = 48             # The upper cladding starts here, over the shutters.
CROWN = 70
RADIUS = ((WIDTH/2)**2+(CROWN-EAVE)**2)/(2*(CROWN-EAVE))

NORTH_LIGHT = .9

# Shares of the gable from its left (south) end.
WINDOW_BAND = .062, .755
DOOR = .763, .836
CORNER_WINDOW = .885, .96
SHUTTERS = 4
PITCH = 17            # Screen columns from shutter to shutter,
SHUTTER = 8           # ... of which the shutter takes these.

DOWNPIPES = (.035, .2, .365, .53, .695, .86, .99)

SHEET = "#71877a"
SHEET_RIB = "#5f7568"
SHEET_LIGHT = "#8b9f90"
SHEET_SHADE = "#4b5e53"
UPPER = "#6a8073"
UPPER_RIB = "#5a6f62"
TRIM = "#a9bba9"
RECESS = "#2f3d36"
RECESS_SOFT = "#43554a"
STEEL = ("#a0a7a5", "#929997")
STEEL_FRAME = "#c6ccc8"
STEEL_EDGE = "#6e7675"
VOID = "#20272a"
FAN = "#6f655b"

BRICKS = ("#c4c2ba", "#bbb9b1", "#cfcdc5", "#b0aea6")
JOINT = "#a5a39b"
STAIN = "#8f8a83"

FRAME = "#4b4340"
GLASS = ("#33424a", "#40525a", "#2a373e")
GLINT = "#86a3a8"
INSIDE = "#5d7d52"    # Green columns and trees seen through the ribbon.
COURT = "#3e5f74"
BENCH = "#b0583c"
HANDLE = "#d8d2bf"
APRON = "#a8493f"
APRON_FLECKS = ("#b75a4d", "#963d36", "#b1675b")
CURB = "#a9b5ae"

PIPE = "#d6dcd4"
PIPE_SHADE = "#93a097"
FIRE = "#d03c34"
FIRE_SHADE = "#982c2a"
BOLLARD = "#eba52c"
BOARD = "#24292b"
LETTER = "#eceee8"
LEAVES = ("#53743f", "#739250", "#38532f", "#94ab60")

MINT = "#b3c5a9"
MINT_FLECKS = (1.03, .96, 1.02, .97)
TAN = "#d0bd98"
RUST = "#a9835c"
VERGE = "#d3dfc8"
GUTTER = "#cdd4c8"
LITTER = ("#7d6a4c", "#66573f", "#92805c")
DAMP = "#a2b69f"

# Roof plan read off the orthophoto: x from, x to, d from, d to.
PATCHES = ((158, 189, 88, 156), (62, 116, 88, 152), (60, 113, 14, 78))
FLASHING = 80, 85     # Across the middle of the vault, along x.


def rise(x):
    """Height of the vault above the pavement at a station of the gable."""
    out = max(-WIDTH/2, min(WIDTH/2, x-WIDTH/2))
    return CROWN-RADIUS+math.sqrt(RADIUS*RADIUS-out*out)


def indoor_tennis_props(shape, rings, mask):
    """Build the hall on its outline; [] if the footprint has changed."""
    return _Hall(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------
# Texture rows count down from the wall's top, so height z lies in row
# ``wall.get_height()-z``.

def _cladding(wall, z0, z1, color, rib, pitch=4, start=1):
    """Ribbed sheets between two heights."""
    y, h, width = wall.get_height()-z1, z1-z0, wall.get_width()
    wall.fill(color, (0, y, width, h))
    for x in range(start, width, pitch):
        wall.fill(rib, (x, y, 1, h))
        wall.fill(tone(color, 1.07), (x+1, y, 1, h))


def _brickwork(wall, rng, height=BRICK):
    """Thin pale bricks, rain-streaked, under a metal sill."""
    width, foot = wall.get_width(), wall.get_height()
    for row in range(height):
        y = foot-height+row
        wall.fill(BRICKS[row % 2], (0, y, width, 1))
        for x in range((row//2 % 2)*3, width, 6):
            if row % 2 == 0:
                wall.fill(JOINT, (x, y, 1, 1))
    for _ in range(width//3):
        wall.fill(rng.choice(BRICKS[2:]), (rng.randrange(width), foot-rng.randint(1, height), 2, 1))
    for _ in range(width//14):
        wall.fill(STAIN, (rng.randrange(width), foot-height, 1, rng.randint(2, height)))
    wall.fill(tone(JOINT, .85), (0, foot-1, width, 1))
    wall.fill(TRIM, (0, foot-height-1, width, 1))


def _glazing(wall, x0, x1, rng):
    """Two rows of panes in dark frames, reflecting the lawn."""
    z0, z1 = RIBBON
    top, foot = wall.get_height()-z1, wall.get_height()-z0
    wall.fill(FRAME, (x0, top, x1-x0, foot-top))
    x, wide = x0+1, True
    while x < x1-1:                                # Broad panes alternate with slim ones.
        w = min(5 if wide else 2, x1-1-x)
        for y, h in ((top+1, 3), (top+5, foot-top-6)):
            wall.fill(rng.choice(GLASS), (x, y, w, h))
        if wide:
            wall.fill(GLINT, (x+rng.randrange(max(1, w-1)), top+1, min(2, w), 1))
            if rng.random() < .55:
                wall.fill(INSIDE, (x+rng.randrange(w), top+2, 1, foot-top-3))
                wall.fill(FRAME, (x, top+4, w, 1))
        x, wide = x+w+1, not wide
    wall.fill(SHEET_SHADE, (x0, top-1, x1-x0, 1))


def _ladder(wall, x, z0, z1):
    """A column of open cells between thin sills, three columns wide."""
    top, foot = wall.get_height()-z1, wall.get_height()-z0
    wall.fill(TRIM, (x, top, 3, foot-top))
    for y in range(top, foot-3, 5):
        wall.fill(RECESS, (x, y, 3, 4))
        wall.fill(RECESS_SOFT, (x+2, y+1, 1, 3))


def _shutter(wall, x):
    top, foot = wall.get_height()-HEAD, wall.get_height()-SILL
    wall.fill(STEEL_FRAME, (x-1, top, SHUTTER+2, foot-top+1))
    for y in range(top, foot-4):
        wall.fill(STEEL[(y-top) % 4 == 3], (x, y, SHUTTER, 1))
    wall.fill(STEEL_EDGE, (x, foot-5, SHUTTER, 1))
    wall.fill(VOID, (x, foot-4, SHUTTER, 4))       # Left ajar, with a green girder behind.
    wall.fill(INSIDE, (x+1, foot-2, SHUTTER-3, 1))


def _fan(wall, x):
    y = wall.get_height()-SILL-3
    wall.fill(VOID, (x, y, 3, 3))
    wall.fill(FAN, (x+1, y, 1, 3))
    wall.fill(FAN, (x, y+1, 3, 1))
    wall.fill(TRIM, (x, y+3, 3, 1))


def _entrance(wall, x0, x1):
    """Two pairs of brown glass doors set back under a green soffit."""
    top, foot = wall.get_height()-RIBBON[1]-1, wall.get_height()
    w = x1-x0
    wall.fill(FRAME, (x0, top, w, foot-top))
    wall.fill(TRIM, (x0-1, top-1, w+2, 1))
    wall.fill(RECESS, (x0, top, w, 2))
    wall.fill(GLASS[1], (x0+1, top+2, w-2, 2))
    wall.fill(GLINT, (x0+2, top+2, 2, 1))
    half = w//2
    wall.fill(VOID, (x0+1, top+5, half-1, foot-top-5))   # The left pair stands open.
    wall.fill(BENCH, (x0+1, foot-6, half-1, 1))
    wall.fill(COURT, (x0+1, foot-5, half-1, 5))
    wall.fill(HANDLE, (x0+half-1, foot-6, 1, 3))
    wall.fill(GLASS[1], (x0+half+1, top+5, w-half-2, 5))
    wall.fill(GLINT, (x0+half+1, top+5, 1, 2))
    wall.fill(LETTER, (x0+half+2, top+7, 1, 1))
    wall.fill(HANDLE, (x0+half+(w-half)//2, foot-6, 1, 2))
    wall.fill(tone(FRAME, .8), (x0+half+1, foot-4, w-half-2, 4))
    wall.fill(SHEET_SHADE, (x1-1, top, 1, foot-top))


def _layout(width):
    """Left columns of the shutters and of the ladders between and beside them."""
    middle = round(width/2)
    first = middle-SHUTTERS*PITCH//2+(PITCH-SHUTTER)//2
    shutters = [first+k*PITCH for k in range(SHUTTERS)]
    ladders = [x+k for x in shutters for k in (-8, -4)]
    end = shutters[-1]+SHUTTER
    return shutters, ladders+[end+1, end+5]


def _gable(width, rng):
    wall = pygame.Surface((width, CROWN), pygame.SRCALPHA)
    row = lambda z: wall.get_height()-z
    at = lambda share: round(share*width)
    _cladding(wall, HEAD, CROWN, UPPER, UPPER_RIB)
    _cladding(wall, BRICK, HEAD, SHEET, SHEET_RIB)
    shutters, ladders = _layout(width)
    left, right = ladders[0]-1, ladders[-1]+4
    # Beside the openings the upper sheets come down to the eave line.
    for x0, x1 in ((0, left), (right, width)):
        for y in range(row(HEAD), row(EAVE)):
            for x in range(x0, x1):
                wall.set_at((x, y), pygame.Color(UPPER_RIB if x % 4 == 1 else UPPER))
        wall.fill(TRIM, (x0, row(EAVE), x1-x0, 1))
        wall.fill(SHEET_SHADE, (x0, row(EAVE)+1, x1-x0, 1))
    for x in ladders:
        _ladder(wall, x, 28, HEAD)
        _fan(wall, x)
    for x in shutters:
        _shutter(wall, x)
    wall.fill(TRIM, (left, row(HEAD)-1, right-left, 1))
    wall.fill(SHEET_SHADE, (left, row(HEAD), right-left, 1))
    middle = ladders[4]                            # The pair over the middle.
    for x in (middle, middle+4):
        _ladder(wall, x, HEAD+2, HEAD+17)
    _brickwork(wall, rng)
    _glazing(wall, at(WINDOW_BAND[0]), at(WINDOW_BAND[1]), rng)
    _glazing(wall, at(.018), at(.045), rng)
    _glazing(wall, at(CORNER_WINDOW[0]), at(CORNER_WINDOW[1]), rng)
    x0, x1 = at(DOOR[0]), at(DOOR[1])
    _entrance(wall, x0, x1)
    wall.fill(LETTER, (x1+2, row(10), 1, 2))       # The entry pad.
    for x in range(width):                         # Cut the sheets off along the arch.
        top = row(round(rise((x+.5)/width*WIDTH)))
        wall.fill((0, 0, 0, 0), (x, 0, 1, top-3))
        wall.fill(SHEET_SHADE, (x, top-3, 1, 4))
    return wall


def _north_side(width, rng):
    wall = pygame.Surface((width, EAVE), pygame.SRCALPHA)
    _cladding(wall, BRICK, EAVE, "#62776a", "#4f6357", 3)
    _brickwork(wall, rng)
    wall.fill(GUTTER, (0, 0, width, 1))
    wall.fill(PIPE_SHADE, (0, 1, width, 1))
    wall.fill("#3f5046", (0, 2, width, 2))         # In the shade of the eave.
    for share in DOWNPIPES:
        x = min(width-2, round(share*width))
        wall.fill(PIPE, (x, 1, 1, EAVE-1))
        wall.fill(PIPE_SHADE, (x+1, 1, 1, EAVE-1))
        wall.fill(PIPE_SHADE, (x, EAVE-BRICK-2, 1, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Hall(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[1], OUTLINE[2], DEPTH, CROWN+12)
        self.roofs = {"vault": mask}
        self.columns = {}                          # First and last footprint row by column.
        across, tall = mask.get_size()
        for x in range(across):
            rows = [y for y in range(tall) if mask.get_at((x, y))]
            if rows:
                self.columns[x] = rows[0], rows[-1]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.signboard()
        self.fire_main()
        self.bushes()
        self.apron()
        self.vault()                               # The walls tuck their spare rows under its edge.
        # The traced footprint is a stair of double pixels; step out to reach its foot.
        self.stand((0, -1.5), (self.width, -1.5), _gable, CROWN)
        self.stand((self.width+1, 0), (self.width+1, DEPTH), _north_side, EAVE, NORTH_LIGHT)
        self.seal(self.heights(), SHEET_SHADE)
        return self.canvas.props

    def heights(self):
        return [(self.mask, EAVE)]

    def lifted(self, x, y):
        """The canvas row where the vault over a footprint pixel appears."""
        along = (x-self.corner.x)*self.along.x+(y-self.corner.y)*self.along.y
        return round(y-rise(along))+round(self.canvas.offset.y)

    def solid(self, heights):
        """Everything above ground that the hall blocks, vault included."""
        body, top = pygame.Surface(self.canvas.ink.get_size(), pygame.SRCALPHA), round(self.canvas.offset.y)
        for x, (first, last) in self.columns.items():
            y = self.lifted(x, first)
            body.fill("white", (x+round(self.canvas.offset.x), y, 1, last+top-y))
        return pygame.mask.from_surface(body)

    # -- In front of the walls

    def signboard(self):
        """The black board before the corner: five white characters over English."""
        c, d, x0, x1 = self.canvas, -7, 165, 187
        for x in (x0, x1):
            c.line(BOARD, (x, d, 0), (x, d, 11))
        c.face(BOARD, (x0, d, 2), (x1, d, 2), (x1, d, 11), (x0, d, 11))
        for k in range(5):
            u, v = c.point(x0+2.4+k*3.9, d, 9)
            c.ink.fill(LETTER, (u, v, 2, 3))
            c.ink.fill(BOARD, (u+k % 2, v+1, 1, 1))
        c.line("#9fa4a1", (x0+5, d, 4), (x1-5, d, 4))
        self.emit(c.flush_wall, (x0, d), (x1, d))

    def fire_main(self):
        """The red pipe along the north wall, behind two striped bollards."""
        c, x = self.canvas, self.width
        for d in (34, 42):
            u, v = c.point(x+7, d)
            c.ink.fill(BOLLARD, (u, v-7, 2, 7))
            c.ink.fill(LETTER, (u, v-6, 2, 1))
            c.ink.fill(LETTER, (u, v-4, 2, 1))
            self.emit(c.flush_object, x+7, d)
        a, b = (x+3, 33), (x+3, 128)
        c.line(FIRE_SHADE, (*a, 2), (*b, 3))
        c.line(FIRE, (*a, 3), (*b, 4))
        for d in range(33, 129, 19):
            c.line(FIRE_SHADE, (x+3, d, 0), (x+3, d, 3))
        self.emit(c.flush_wall, a, b)

    def bushes(self):
        """Ferns by the corner, and weeds along the brick."""
        c = self.canvas
        for x, d, size in ((self.width+4, 6, 9), (self.width+4, 17, 8), (self.width+4, 140, 9), (self.width+4, 150, 8),
                           (118, -3, 5), (74, -3, 6), (31, -3, 5), (6, -4, 8)):
            self.shrub(x, d, size, 0, LEAVES)
            self.emit(c.flush_object, x, d)

    def apron(self):
        """The red ramp before the doors, between two pale curbs."""
        c = self.canvas
        x0, x1 = (share*self.width for share in DOOR)
        self.slab(CURB, x0-3, x1+3, -7, 1, 0)
        self.slab(APRON, x0-1, x1+1, -8, 1, 0)
        for _ in range(26):
            c.ink.fill(self.rng.choice(APRON_FLECKS),
                       (*c.point(self.rng.uniform(x0, x1), self.rng.uniform(-6, 0)), 2, 1))
        self.emit(c.flush_roof, 0)

    # -- The vault

    @staticmethod
    def light(color, x):
        """A sheet's colour in the light at its place on the arch."""
        return tone(color, 1+round((1-2*x/WIDTH)*4)*.028)   # Brightest at the south eave.

    def strips(self, color, x0, x1, d0, d1, step=3):
        """A sheet bent over the arch, in bands of light from south to north."""
        c, x = self.canvas, x0
        while x < x1:
            end = min(x1, x+step)
            c.face(self.light(color, (x+end)/2),
                   (x, d0, rise(x)), (end, d0, rise(end)), (end, d1, rise(end)), (x, d1, rise(x)))
            x = end

    def seam(self, color, x0, x1, d):
        """A line that follows the arch at one depth."""
        steps = max(1, round((x1-x0)/4))
        stations = [x0+(x1-x0)*k/steps for k in range(steps+1)]
        pygame.draw.lines(self.canvas.ink, color, False, [self.canvas.point(x, d, rise(x)) for x in stations])

    def vault(self):
        c, rng = self.canvas, self.rng
        self.strips(MINT, -4, WIDTH+4, -4, DEPTH+4)
        for d in range(6, round(DEPTH), 6):
            self.seam(tone(MINT, .955), 0, WIDTH, d)
        for _ in range(620):
            x, d = rng.uniform(2, WIDTH-2), rng.uniform(2, DEPTH-2)
            c.ink.fill(self.light(tone(MINT, rng.choice(MINT_FLECKS)), x), (*c.point(x, d, rise(x)), rng.randint(1, 4), 1))
        for _ in range(230):                       # Damp sheets by the trees on the south side.
            x, d = abs(rng.gauss(0, 9)), rng.gauss(74, 36)
            if 2 < d < DEPTH-2:
                c.ink.fill(tone(DAMP, rng.uniform(.95, 1.06)), (*c.point(x, d, rise(x)), rng.randint(2, 5), 1))
        self.strips(tone(MINT, .94), 0, WIDTH, *FLASHING)
        self.seam(tone(MINT, 1.08), 0, WIDTH, FLASHING[1])
        for x0, x1, d0, d1 in PATCHES:
            self.strips(TAN, x0, x1, d0, d1)
            for d in range(d0+4, d1, 4):
                self.seam(self.light(tone(TAN, .88), (x0+x1)/2), x0, x1, d)
            for _ in range(46):
                x, d = rng.uniform(x0+1, x1-1), rng.uniform(d0+1, d1-4)
                c.ink.fill(self.light(tone(TAN, rng.choice((1.07, .87, .94))), x),
                           (*c.point(x, d, rise(x)), rng.randint(1, 3), 1))
            for x in (x0, x1):
                c.line(RUST, (x, d0, rise(x)), (x, d1, rise(x)))
        for x in (1, WIDTH-2):
            c.line(VERGE, (x, 0, rise(x)), (x, DEPTH, rise(x)))
        for d in (.5, DEPTH-1):
            self.seam(VERGE, 0, WIDTH, d)
        for _ in range(70):                        # Litter drifts against the north gutter.
            x, d = WIDTH-1-abs(rng.gauss(0, 2.5)), abs(rng.gauss(0, 48))
            if d < DEPTH-3:
                c.ink.fill(rng.choice(LITTER), (*c.point(x, d, rise(x)), rng.randint(1, 3), 1))
        self.trim_vault()
        self.emit(self.flush_vault)

    def trim_vault(self):
        """Keep the paint to the footprint, lifted onto the arch."""
        ink, left = self.canvas.ink, round(self.canvas.offset.x)
        body = pygame.Surface(ink.get_size(), pygame.SRCALPHA)
        for x, (first, last) in self.columns.items():
            top = self.lifted(x, first)
            body.fill("white", (x+left, top, 1, self.lifted(x, last+1)-top))
        outside = pygame.mask.from_surface(body)
        outside.invert()
        outside.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def flush_vault(self):
        """Cut the vault into bands that sort at the ground below them."""
        c = self.canvas
        left, top, ink = round(c.offset.x), round(c.offset.y), c.ink
        whole = ink.copy()
        ink.fill(0)
        for y in range(0, self.mask.get_size()[1], 3):
            box = None
            for x, (first, last) in self.columns.items():
                begin, end = max(first, y), min(last+1, y+3)
                if begin < end:
                    a, b = self.lifted(x, begin), self.lifted(x, end)
                    if b > a:
                        area = pygame.Rect(x+left, a, 1, b-a)
                        ink.blit(whole, area, area)
                        box = area if box is None else box.union(area)
            if box:
                c._emit(box, y+3+top, "building-roof")
                ink.fill(0, box)
