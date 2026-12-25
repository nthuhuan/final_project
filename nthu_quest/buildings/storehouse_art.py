"""總務處庫房: a metal-clad storehouse, a small brick block and a walled tank yard.

References:
- Google Street View of July 2017 from the brick footpath on the north side,
  24.79690 N, 120.99481 E to 24.79702 N, 120.99517 E. It shows all three parts;
  the notice on the storehouse is signed 總務處事務組.
- The NLSC orthophotos (wmts.nlsc.gov.tw) of 2014 to 2017 for the storehouse's
  roof, and PHOTO2 for the brick block's. The storehouse is gone from the 2019
  picture, so this is how the traced outline looked before that.

map.svg turns the campus so that real north faces the lower right. The north-east
fronts, the ones along the footpath, therefore face the viewer:
- The storehouse at the back. White ribbed sheets clad an upper floor that juts
  out over grey render, with a grilled window to either side of a step in the
  front. Below are more grilled windows, loose white pipes tied to the corner,
  an extractor hood, an iron hatch and the red-lettered notice.
- Three low storeys of dusty pink brick with a dark flat roof, whose raised half
  has its own pale rim. A fir and a shrub fill the gap behind it.
- The yard's mould-stained wall with its steel gate, a controller with coloured
  lights, the sign 腳踏車請牽行 and a lamp. Cream tanks lie under a sheet roof.

Plain sheets continue where the brick block hides the storehouse's front. Each
part has its own plan: x runs along its front and d runs back into it.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


# Traced corners from building_art._rings.
STORE = ((8.8, 49.4), (116.3, 45.2), (114.9, 32.8), (144.9, 32.1), (144.2, .6), (6.7, 4.2))
ANNEX = ((2.4, 134.3), (53.0, 128.6), (50.2, 89.4), (79.5, 88.7), (77.8, 54.0),
         (12.3, 57.9), (15.2, 90.1), (1.0, 91.5))
# Near-left, near-right, far-right and far-left of each part.
STORE_QUAD = (STORE[0], (145.2, 44.1), STORE[4], STORE[5])
BRICK_QUAD = (ANNEX[6], ANNEX[3], ANNEX[4], ANNEX[5])
YARD_QUAD = (ANNEX[0], ANNEX[1], ANNEX[2], ANNEX[7])

GROUND = 14           # The storehouse's ground floor, in native art pixels.
UPPER = 14
HEIGHT = GROUND+UPPER
LEDGE = 2             # The floor slab below the sheets.
OVERHANG = 3
STEP = 106, 12        # Where the front steps back: plan x and d.
STOREY = 12
BRICK = 3*STOREY+4
LOFT = 7              # The raised half of the brick block's roof.
WALL = 12
CANOPY = 25
LAP = 2               # Spare rows of wall that tuck under a roof's edge.
MARGIN = 24

SHEET = "#cdd2c7"
SHEET_LIGHT = "#dde1d7"
SHEET_DARK = "#b9bfb3"
SHEET_STAIN = "#bdb9a4"
TRIM = "#c6bd9c"
TRIM_DARK = "#9d9578"
SLAB = "#b0a797"
SLAB_DARK = "#7c7468"
RENDER = "#a59d93"
RENDER_LIGHT = "#b5ada2"
RENDER_DARK = "#8e867c"
RENDER_FOOT = "#77746a"
SILL = "#c3baaa"
SHADOW = "#55533f"
HOLE = "#2b2a29"
IRON = "#5b4b42"
BARS = "#a9a79d"
PANE = "#454c4d"
PANES = ("#525b5b", "#5f6763", "#3b4243")
CURTAIN = "#9b9a88"
PIPE = "#e9ebe6"
PIPE_SHADE = "#aeb2ad"
HOOD = "#6a5d53"
HOOD_LIGHT = "#85776b"
NOTICE = "#f3f2ec"
NOTICE_RED = "#cb6660"

ROOF = "#c2cab3"
ROOF_LIGHT = "#d3dac5"
ROOF_RIB = "#a9b29b"
ROOF_LAP = "#97a08a"
ROOF_EDGE = "#6c5e50"
ROOF_VERGE = "#8d947f"
RUSTS = ("#b59a78", "#a98868", "#bfae8c")
LEAVES = ("#7f8a55", "#93814f", "#66743f")

CLAY = "#a88f88"
CLAY_LIGHT = "#baa29a"
CLAY_DARK = "#957c75"
MORTAR = "#8b756e"
COPING = "#cbb3a4"
COPING_LIGHT = "#dcc7b8"
FRAME = "#c9c8be"
LOUVRE = "#8a7b70"
LOUVRE_DARK = "#64574e"
DECK = "#504e53"
DECK_FLECKS = ("#5a585c", "#48464b", "#625f60")
GULLY = "#3b393d"
STEEL = "#aab0b0"
STEEL_LIGHT = "#c6cbca"
STEEL_DARK = "#767d7e"
DOME = "#f2f1ea"

STONE = "#8d8f87"
STONE_VEIN = "#b3b6ab"
MOULD = ("#5c5d56", "#6c6d65", "#4c4d47")
STONE_TOP = "#777870"
GATE = "#7b7876"
GATE_LIGHT = "#8d8a87"
GATE_DARK = "#54514f"
CANOPY_SHEET = "#cdceac"
CANOPY_LIGHT = "#dadbbd"
CANOPY_RIB = "#b6b895"
CANOPY_DRY = ("#d0bf94", "#c6b386", "#b9b18a")
CANOPY_TRIM = "#707a4c"
CANOPY_TRIM_DARK = "#4d5536"
GLOOM = "#2d2b2a"
TANK = "#bdb297"
TANK_LIGHT = "#d6ccb2"
TANK_DARK = "#8c8169"
CORRUGATED = "#7f8d8f"
CORRUGATED_DARK = "#5f6c6e"
BOARD = "#2b2a30"
CHALK = "#d9d9d2"
CONTROLLER = "#494b4c"
GREEN = "#43d071"
RED = "#d8423c"
LAMP = "#eef4f2"

TURF = "#73824d"
TURFS = ("#85955a", "#62713f", "#7c8a52", "#91975f")
PAVER = "#a09d89"
COBBLES = ("#8c8a80", "#a3a196", "#6c6a62")
FIR = ("#24402c", "#335439", "#477048", "#5f8a55")
SHRUB = ("#2f4a30", "#466540", "#5f7f4e", "#86996a")


def storehouse_props(shape, rings, mask):
    """Build the three parts on their outline; [] if the footprint has changed."""
    if len(rings) != 2:
        return []
    store, annex = sorted(rings, key=lambda ring: min(p.y for p in ring))
    for ring, outline in ((store, STORE), (annex, ANNEX)):
        if len(ring) != len(outline):
            return []
        if any(min(p.distance_to(corner) for p in ring) > 1.5 for corner in outline):
            return []
    return _Storehouse(shape, mask).build()


# -- Storehouse elevations ---------------------------------------------------

def _grille(wall, x, y, w, h):
    """A window behind upright bars in a brown iron frame."""
    wall.fill(IRON, (x, y, w, h))
    wall.fill(PANE, (x+1, y+1, w-2, h-2))
    for k in range(x+1, x+w-1, 2):
        wall.fill(BARS, (k, y+1, 1, h-2))
    wall.fill(tone(IRON, .8), (x, y+h-1, w, 1))


def _sheets(width, rng, windows=(), trim=()):
    """The upper floor: ribbed sheets, screwed down in rows."""
    wall = pygame.Surface((max(1, width), UPPER), pygame.SRCALPHA)
    wall.fill(SHEET)
    for x in range(0, width, 3):
        wall.fill(SHEET_LIGHT, (x, 0, 1, UPPER))
        wall.fill(SHEET_DARK, (x+2, 0, 1, UPPER))
    for x in range(1, width, 6):
        wall.fill(SHEET_DARK, (x, 5, 1, 1))
        wall.fill(SHEET_DARK, (x, UPPER-3, 1, 1))
    for _ in range(width//6):                      # Rain leaves grey-brown runs.
        x, tall = rng.randrange(width), rng.randrange(2, 6)
        wall.fill(SHEET_STAIN, (x, rng.choice((1, UPPER-tall-1)), 1, tall))
    for x in windows:
        _grille(wall, x, 3, 8, 7)
        wall.fill(SHEET_STAIN, (x+rng.randrange(8), 10, 1, 3))
    for x in trim:
        wall.fill(TRIM, (x, 0, 2, UPPER))
        wall.fill(TRIM_DARK, (x, 0, 1, UPPER))
    wall.fill(ROOF_EDGE, (0, 0, width, 1))         # The eave's shadow.
    wall.fill(tone(SHEET, .82), (0, 1, width, 1))
    return wall


def _slab(width, rng):
    band = pygame.Surface((max(1, width), LEDGE), pygame.SRCALPHA)
    band.fill(SLAB)
    band.fill(SLAB_DARK, (0, LEDGE-1, width, 1))
    for _ in range(width//5):
        band.fill(RENDER_DARK, (rng.randrange(width), 0, rng.randint(1, 3), 1))
    return band


def _casement(wall, x, z, w, rng, *, lattice=False):
    """A ground floor window, whose top is lost in the overhang's shade."""
    y = GROUND-z-7
    wall.fill(IRON, (x, y, w, 7))
    middle = x+w//2
    for left, right in ((x+1, middle), (middle+1, x+w-1)):
        wall.fill(PANE, (left, y+1, right-left, 1))
        wall.fill(CURTAIN if rng.random() < .55 else rng.choice(PANES), (left, y+3, right-left, 3))
    if lattice:
        for k in range(5):
            for left in range(x+1+k % 2, x+w-1, 2):
                wall.set_at((left, y+1+k), pygame.Color("#7f7c70"))
    wall.fill(SILL, (x-1, y+7, w+2, 1))


def _rendered(width, rng):
    wall = pygame.Surface((max(1, width), GROUND), pygame.SRCALPHA)
    wall.fill(RENDER)
    for _ in range(width*GROUND//18):
        wall.fill(rng.choice((RENDER_LIGHT, RENDER_DARK)),
                  (rng.randrange(width), rng.randrange(GROUND), rng.randint(1, 3), 1))
    for _ in range(width//4):
        wall.fill(RENDER_FOOT, (rng.randrange(width), GROUND-2, rng.randint(1, 3), 1))
    wall.fill(RENDER_FOOT, (0, GROUND-1, width, 1))
    return wall


def _shade_top(wall, rows):
    """Shade below an overhang, deepest at the top."""
    for y, value in enumerate(rows):
        wall.fill((value, value, min(255, value+6), 255), (0, y, wall.get_width(), 1),
                  special_flags=pygame.BLEND_RGBA_MULT)
    return wall


SOFFIT = (90, 90, 90, 90, 100, 120, 160, 205)


def _store_front(width, rng):
    """The front that comes forward; its western end shows past the brick."""
    wall = _rendered(width, rng)
    for x in range(width-18, 4, -22):
        _casement(wall, x, 2, 9, rng, lattice=True)
    _shade_top(wall, SOFFIT)
    # Spare white pipes lean in a bundle against the corner.
    wall.fill(PIPE_SHADE, (width-3, 4, 1, GROUND-4))
    wall.fill(PIPE, (width-2, 4, 1, GROUND-4))
    for k in range(4, GROUND-1):
        wall.set_at((width-5+(k-4)//4, k), pygame.Color(PIPE))
    for x in (width-15, width-9):                  # Floodlights below the slab.
        wall.fill(PIPE, (x, 5, 2, 1))
    return wall


def _store_side(width, rng):
    """The front that steps back, with the hood, the hatch and the notice."""
    wall = _rendered(width, rng)
    _casement(wall, 4, 2, 6, rng)
    _casement(wall, 15, 2, 7, rng)
    _shade_top(wall, SOFFIT)
    wall.fill(HOLE, (0, GROUND-5, 3, 4))
    wall.fill(PIPE_SHADE, (11, 4, 1, GROUND-5))
    wall.fill(HOOD, (12, 5, 3, 3))
    wall.fill(HOOD_LIGHT, (12, 5, 3, 1))
    wall.fill(HOLE, (12, 8, 2, 1))
    wall.fill(NOTICE, (width-6, 6, 5, 6))
    for x in (width-5, width-3):                   # Upright lines of small red print.
        wall.fill(NOTICE_RED, (x, 7, 1, 4))
    return wall


def _store_end(width, rng):
    """The end against the next building, a sliver two columns wide."""
    wall = pygame.Surface((max(1, width), HEIGHT), pygame.SRCALPHA)
    wall.blit(_shade_top(_rendered(width, rng), SOFFIT), (0, UPPER))
    wall.blit(_slab(width, rng), (0, UPPER))
    wall.blit(_sheets(width, rng), (0, 0))
    return wall


# -- Brick elevations --------------------------------------------------------

def _bricks(width, rng):
    """Dusty pink tiles laid like long bricks, with dark joints."""
    wall = pygame.Surface((max(1, width), BRICK), pygame.SRCALPHA)
    wall.fill(CLAY)
    for row in range(BRICK//2+1):
        y = row*2
        for x in range(-(row % 2)*2, width, 4):
            color = rng.choice((CLAY, CLAY, CLAY_LIGHT, CLAY_LIGHT, CLAY_DARK))
            wall.fill(color, (x, y, 3, 1))
        if row % 2:
            wall.fill(CLAY_DARK, (0, y+1, width, 1))
            for x in range(row % 4, width, 4):
                wall.fill(MORTAR, (x, y+1, 2, 1))
    wall.fill(COPING_LIGHT, (0, 0, width, 1))
    wall.fill(tone(CLAY, .8), (0, 1, width, 1))
    wall.fill(tone(CLAY, .72), (0, BRICK-1, width, 1))
    return wall


def _strip(wall, x, y, w, rng):
    """Three sliding panes in a deep reveal."""
    wall.fill(MORTAR, (x-1, y-1, w+2, 1))
    wall.fill(HOLE, (x, y, w, 6))
    for k in range(3):
        left, right = x+1+k*(w-1)//3, x+(k+1)*(w-1)//3
        wall.fill(rng.choice(PANES), (left, y+1, max(1, right-left), 5))
        if rng.random() < .5:
            wall.fill("#8fa0a1", (left, y+1, 1, 2))
        wall.fill(FRAME, (right, y+1, 1, 5))
    wall.fill(COPING, (x-1, y+6, w+2, 1))


def _brick_front(width, rng):
    """Three bays, measured from the corner by the footpath."""
    wall = _bricks(width, rng)
    bays = ((width-19, 13), (width-38, 13), (width-60, 17))
    for floor in range(3):
        y = BRICK-(3+floor*STOREY)-6
        for index, (x, w) in enumerate(bays):
            if floor == 2 and index == 0:          # The top bay is shut by louvres.
                wall.fill(HOLE, (x, y-2, w, 8))
                for k in range(8):
                    wall.fill(LOUVRE if k % 2 else LOUVRE_DARK, (x+2, y-2+k, w-2, 1))
                wall.fill(COPING, (x-1, y+6, w+2, 1))
            elif floor == 0 and index == 0:        # A barred vent beside the bush.
                wall.fill(HOLE, (x+5, y, 8, 6))
                for k in range(x+6, x+13, 2):
                    wall.fill(LOUVRE_DARK, (k, y, 1, 6))
                wall.fill(COPING, (x+4, y+6, 10, 1))
            else:
                _strip(wall, x, y, w, rng)
    wall.fill(tone(CLAY_LIGHT, 1.05), (width-1, 1, 1, BRICK-2))
    return wall


# -- Yard elevations ---------------------------------------------------------

def _stained(width, rng):
    """Old render, black with mould between pale veins."""
    wall = pygame.Surface((max(1, width), WALL), pygame.SRCALPHA)
    wall.fill(STONE)
    for _ in range(width*WALL//8):
        x, y = rng.randrange(width), rng.randrange(1, WALL-2)
        wall.fill(rng.choice(MOULD), (x, y, rng.choice((1, 1, 2)), rng.randint(1, 4)))
    for x in range(1, width, 4):                   # Veins wander down the wall.
        u = x+rng.randrange(2)
        for y in range(1, WALL-2):
            if rng.random() < .75 and u < width:
                wall.set_at((max(0, u), y), pygame.Color(STONE_VEIN))
            u += rng.choice((-1, 0, 0, 1))
    wall.fill(STONE_TOP, (0, 0, width, 1))
    wall.fill("#55554e", (0, WALL-2, width, 2))
    return wall


def _yard_front(width, rng):
    """Gate, controller, sign and lamp, from east to west."""
    wall = _stained(width, rng)
    wall.fill(GATE, (8, 0, 9, WALL-1))
    wall.fill(GATE_LIGHT, (9, 1, 3, WALL-3))
    wall.fill(GATE_DARK, (8, 0, 1, WALL-1))
    wall.fill(GATE_DARK, (16, 0, 1, WALL-1))
    wall.fill(STONE_VEIN, (17, 0, 1, WALL-1))
    wall.fill(CHALK, (14, 5, 1, 2))
    wall.fill(HOLE, (29, 0, 1, WALL-2))            # The controller's conduit.
    wall.fill(CONTROLLER, (27, 4, 6, 4))
    wall.fill(STEEL, (28, 4, 4, 1))
    for x, y in ((28, 7), (29, 6), (30, 7)):
        wall.set_at((x, y), pygame.Color(GREEN))
    wall.set_at((31, 5), pygame.Color(RED))
    wall.fill(BOARD, (width-12, 2, 4, 9))          # 腳踏車請牽行, read downwards.
    for y in (3, 5, 7, 9):
        wall.fill(CHALK, (width-11, y, 2, 1))
    wall.fill(HOLE, (width-6, 3, 4, 4))
    wall.fill(LAMP, (width-5, 4, 2, 2))
    return wall


def _drum(view, x, y, w, h):
    """A tank on its side, domed at both ends and lit from above."""
    for row in range(h):
        bulge = 1-abs(2*row+1-h)/h                 # The ends curve back.
        cut = round(3*(1-bulge)**1.5)
        light = TANK_LIGHT if row in (1, 2) else TANK if row < h*.6 else TANK_DARK
        view.fill(light, (x+cut, y+row, w-2*cut, 1))
        view.fill(tone(light, .84), (x+w-cut-2, y+row, 2, 1))
    for k in range(x+6, x+w-4, 6):                 # Welded seams.
        view.fill(TANK_DARK, (k, y+1, 1, h-2))


def _under_canopy(width, rng):
    """What shows over the wall: cream tanks, pipework and the posts."""
    tall = CANOPY-WALL
    view = pygame.Surface((max(1, width), tall), pygame.SRCALPHA)
    view.fill(GLOOM)
    for x, w, top in ((10, 22, 4), (36, 13, 3)):   # Two tanks lying down.
        _drum(view, x, top, w, tall-top+2)
    view.fill(TANK_DARK, (30, 6, 7, tall))         # A smaller one stands between.
    view.fill(TANK, (31, 5, 4, tall))
    view.fill(TANK_LIGHT, (32, 5, 1, tall))
    view.fill(STEEL_DARK, (33, 2, 1, 3))
    for x in range(2, 9):                          # A ribbed screen beside the gate.
        view.fill(CORRUGATED if x % 2 else CORRUGATED_DARK, (x, 1, 1, tall))
    view.fill(STEEL_DARK, (9, 3, 24, 1))
    view.fill(STEEL_DARK, (20, 3, 1, tall))
    for x in (0, 35, width-2):
        view.fill(STEEL, (x, 0, 1, tall))
        view.fill(STEEL_DARK, (x+1, 0, 1, tall))
    for y, value in enumerate((110, 160, 210)):    # The sheet roof's shade.
        view.fill((value, value, value, 255), (0, y, width, 1), special_flags=pygame.BLEND_RGBA_MULT)
    return view


def _lapped(wall):
    """Repeat the top row, so that no gap opens under the roof's edge."""
    width, height = wall.get_size()
    tall = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        tall.blit(wall, (0, y), (0, 0, width, 1))
    tall.blit(wall, (0, LAP))
    return tall


# -- The building -----------------------------------------------------------

class _Storehouse:
    def __init__(self, shape, mask):
        self.rng = Random(seed_for((shape.id, "storehouse")))
        headroom = BRICK+LOFT+8
        self.store, self.brick, self.yard = (
            PlanCanvas(shape, quad, headroom=headroom, margin=MARGIN)
            for quad in (STORE_QUAD, BRICK_QUAD, YARD_QUAD))
        self.cover = pygame.Mask(self.store.ink.get_size())
        size = mask.get_size()
        upper = pygame.Mask((size[0], 52), fill=True)
        self.store_mask = mask.overlap_mask(upper, (0, 0))
        rest = mask.copy()
        rest.erase(self.store_mask, (0, 0))
        # Along their shared edge the raster's last rows belong to the block.
        yard = pygame.Mask(size)
        yard.draw(pygame.Mask((54, size[1]), fill=True), (0, 91))
        yard.draw(pygame.Mask((13, size[1]), fill=True), (0, 88))
        self.yard_mask = rest.overlap_mask(yard, (0, 0))
        self.brick_mask = rest
        self.brick_mask.erase(self.yard_mask, (0, 0))

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.yard_parts()
        self.brick_parts()
        self.greenery()
        self.store_parts()
        return self.yard.props+self.brick.props+self.store.props

    # -- Shared drawing

    def emit(self, canvas, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def stand(self, canvas, a, b, texture, top, light=1.0, *, lap=False):
        """``texture(width, rng)`` draws the wall in screen columns."""
        width = canvas.span(a, b)
        if width > 0:
            wall = texture(width, self.rng)
            if lap:
                wall, top = _lapped(wall), top+LAP
            canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, top)
            self.emit(canvas, canvas.flush_wall, a, b)

    def scatter(self, canvas, region, z, flecks, count, longest=3):
        rects = region.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(canvas.offset.x), round(canvas.offset.y)-z
        for _ in range(count):
            x, y = self.rng.randrange(box.left, box.right), self.rng.randrange(box.top, box.bottom)
            if region.get_at((x, y)):
                canvas.ink.fill(self.rng.choice(flecks),
                                (left+x, top+y, self.rng.randint(1, longest), 1))

    def hem(self, canvas, region, z, color, front):
        """Trim round a sheet roof, with a darker drop along its near edge."""
        edge = region.copy()
        edge.erase(inset(region, 1), (0, 0))
        canvas.stamp(edge, z, color)
        near = region.copy()
        near.erase(region, (0, -1))
        canvas.stamp(near, z, front)

    # -- The tank yard

    def yard_parts(self):
        c, rng = self.yard, self.rng
        width, depth = c.width, c.length
        self.stand(c, (0, 0), (width, 0), _yard_front, WALL)
        # Broken glass and weeds along the top of the wall.
        for x in range(1, round(width)-1):
            if rng.random() < .3 and not 8 <= x <= 17:
                u, v = c.point(x, 0, WALL)
                c.ink.fill(rng.choice((CHALK, STEEL, SHRUB[1], SHRUB[1])), (u, v-1, 1, 1))
        self.emit(c, c.flush_wall, (0, 0), (width, 0))
        self.canopy()
        self.stand(c, (0, 1), (width, 1), _under_canopy, CANOPY+1, lap=True)
        self.stand(c, (0, depth), (0, 0), lambda w, r: shade(_stained(w, r), .9), WALL)

    def canopy(self):
        """Pale green sheets on posts, dry leaves lying in their ribs."""
        c, rng, z = self.yard, self.rng, CANOPY
        c.stamp(self.yard_mask, z, CANOPY_SHEET)
        for x in range(2, round(c.width)+2, 3):
            c.line(CANOPY_RIB, (x, 1, z), (x, c.length, z))
            if x % 2:
                c.line(CANOPY_LIGHT, (x+1, 1, z), (x+1, c.length, z))
        c.line(CANOPY_RIB, (0, c.length*.52, z), (c.width, c.length*.52, z))
        self.scatter(c, self.yard_mask, z, CANOPY_DRY, 60, 3)
        self.scatter(c, self.yard_mask, z, LEAVES, 24, 2)
        self.hem(c, self.yard_mask, z, CANOPY_TRIM, CANOPY_TRIM_DARK)
        c.clip(self.yard_mask, z)
        self.emit(c, c.flush_roof, z)

    # -- The brick block

    def brick_parts(self):
        c = self.brick
        self.cabinet()
        self.brick_roof()
        self.stand(c, (0, 0), (c.width, 0), _brick_front, BRICK, .97, lap=True)
        self.stand(c, (0, c.length), (0, 0), _bricks, BRICK, .86, lap=True)

    def cabinet(self):
        """The steel box at the corner and the cable duct that runs from it."""
        c, x = self.brick, self.brick.width
        c.face(STEEL_DARK, (x+1, 7, 2), (x+4, 7, 2), (x+4, 29, 2), (x+1, 29, 2))
        c.face(STEEL, (x+1, 7, 4), (x+4, 7, 4), (x+4, 29, 4), (x+1, 29, 4))
        c.line(STEEL_LIGHT, (x+1, 8, 4), (x+1, 29, 4))
        self.box(c, (x, x+6, 1, 7), 0, 7, STEEL_LIGHT, STEEL_DARK)
        c.line(STEEL, (x+3, 1, 1), (x+3, 1, 6))
        self.emit(c, c.flush_wall, (x, 1), (x+6, 1))

    @staticmethod
    def box(c, rect, z, up, top, side):
        x0, x1, d0, d1 = rect
        corners = (x0, d0), (x1, d0), (x1, d1), (x0, d1)
        low, high = z, z+up
        c.face(side, (*corners[0], low), (*corners[1], low), (*corners[1], high), (*corners[0], high))
        c.face(tone(side, 1.1), (*corners[3], low), (*corners[0], low), (*corners[0], high), (*corners[3], high))
        c.face(top, *[(*p, high) for p in corners])

    def brick_roof(self):
        """A dark deck inside a pale rim; its eastern half is one step higher."""
        c, z = self.brick, BRICK
        inner = inset(self.brick_mask, 3)
        c.stamp(self.brick_mask, z, COPING)
        c.stamp(inset(self.brick_mask, 1), z, COPING_LIGHT)
        c.stamp(inset(self.brick_mask, 2), z, GULLY)
        c.stamp(inner, z, DECK)
        self.scatter(c, inner, z, DECK_FLECKS, 150, 4)
        # Two round ventilators and the pipes that join them.
        for x, d in ((49, 18), (42, 15)):
            for shift, color in ((0, GULLY), (1, STEEL)):
                c.line(color, (x, d, z+shift), (39, 28, z+shift))
        for x, d in ((42, 15), (49, 18)):
            u, v = c.point(x, d, z)
            pygame.draw.ellipse(c.ink, GULLY, (u-2, v-1, 8, 5))
            pygame.draw.ellipse(c.ink, STEEL_DARK, (u-3, v-3, 7, 5))
            pygame.draw.ellipse(c.ink, STEEL_LIGHT, (u-3, v-5, 7, 5))
            pygame.draw.ellipse(c.ink, STEEL, (u-1, v-4, 3, 3))
        rect, up = (4, 34, 6, 27), LOFT
        x0, x1, d0, d1 = rect
        c.face(GULLY, (x0, d0-2, z), (x1+2, d0-2, z), (x1+2, d1, z), (x0, d1, z))
        self.box(c, rect, z, up, COPING_LIGHT, CLAY_DARK)
        for row in range(1, up-1, 2):
            c.line(CLAY, (x0, d0, z+row), (x1-1, d0, z+row))
        top = z+up
        for pad, color in ((2, GULLY), (3, DECK)):
            c.face(color, (x0+pad, d0+pad, top), (x1-pad, d0+pad, top),
                   (x1-pad, d1-pad, top), (x0+pad, d1-pad, top))
        for _ in range(40):
            x, d = self.rng.uniform(x0+4, x1-6), self.rng.uniform(d0+4, d1-4)
            c.ink.fill(self.rng.choice(DECK_FLECKS), (*c.point(x, d, top), self.rng.randint(1, 3), 1))
        u, v = c.point(10, 16, top)
        pygame.draw.ellipse(c.ink, STEEL_DARK, (u-2, v-1, 6, 4))
        pygame.draw.ellipse(c.ink, DOME, (u-2, v-3, 5, 5))
        self.emit(c, c.flush_roof, z)

    # -- Beside the walls

    def greenery(self):
        """The fir and the shrub in the gap, and grass up to the footpath."""
        c = self.store
        self.shrub(81, -4, 13)
        self.emit(c, c.flush_wall, (70, -5), (95, -5))
        self.fir(75, -3, 34, 15)
        self.emit(c, c.flush_wall, (66, -3), (90, -3))
        self.turf()

    def fir(self, x, d, tall, wide):
        """Drooping tiers that narrow towards the tip."""
        ink, rng = self.store.ink, self.rng
        u, v = self.store.point(x, d)
        ink.fill("#4a3a2c", (u, v-3, 2, 4))
        for k in range(tall):                      # k counts down from the tip.
            tier = k % 6
            half = (k*.72+tier*.8)/tall*wide/1.55+.6
            y = v-tall-2+k
            for dx in range(-round(half), round(half)+1):
                edge = abs(dx)/(half+.5)
                if edge > .75 and rng.random() < .35:
                    continue
                if tier < 2 and edge < .6:
                    color = FIR[0]
                else:
                    color = FIR[3] if dx < 0 and rng.random() < .22 else rng.choice((FIR[1], FIR[1], FIR[2]))
                ink.set_at((u+dx, y), pygame.Color(color))

    def shrub(self, x, d, size):
        ink, rng = self.store.ink, self.rng
        u, v = self.store.point(x, d)
        left = u-size//2
        pygame.draw.ellipse(ink, SHRUB[0], (left, v-size+2, size, size-1))
        pygame.draw.ellipse(ink, SHRUB[1], (left+1, v-size+1, size-2, size-3))
        for _ in range(size*3):
            ink.fill(rng.choice(SHRUB[1:]), (left+rng.randrange(1, size-1), v-size+2+rng.randrange(size-4), 1, 1))

    def turf(self):
        """Grass grown through concrete pavers, behind a kerb of cobbles."""
        c, rng = self.store, self.rng
        (step, back), width = STEP, round(c.width)
        for start, stop, d in ((64, step+3, 0), (step, width, back)):
            for x in range(start, stop):
                reach = 7
                if stop == width:                  # Both strips taper at their west ends.
                    reach = min(7, (width-x)*.45)
                elif x > step-2:
                    reach = min(7, (stop-x)*1.6)
                for k in range(round(reach)):
                    u, v = c.point(x, d-1-k)
                    paved = (u+2*v) % 5 == 0 and rng.random() < .55
                    c.ink.fill(PAVER if paved else rng.choice((TURF, TURF, *TURFS)), (u, v, 1, 1))
                if reach > 1 and (stop == width or x > 84):
                    u, v = c.point(x, d-round(reach))
                    c.ink.fill(COBBLES[(u//2) % 3], (u, v, 2, 1))
                    c.ink.fill(tone(COBBLES[(u//2+1) % 3], .78), (u, v+1, 2, 1))
        a, b = (64, 0), (width, 0)
        self.emit(c, c.flush_wall, (a[0], back), (b[0], back))

    # -- The storehouse

    def store_parts(self):
        c = self.store
        (step, back), width, depth = STEP, c.width, c.length
        self.store_roof()
        # Sheets first, then the slab they stand on, then the wall set back below.
        fronts = ((0, 0), (step, 0), False), ((step, back), (width, back), True)
        for a, b, stepped in fronts:
            span = c.span(a, b)
            windows = (13,) if stepped else (span-18, span-52)
            trim = (span-2,) if stepped else (0, span-2)
            self.stand(c, a, b, lambda w, r: _sheets(w, r, windows, trim), HEIGHT, lap=True)
            self.stand(c, a, b, _slab, GROUND)
        self.stand(c, (0, depth), (0, 0), _store_end, HEIGHT, .9, lap=True)
        under = OVERHANG
        for a, b, texture in (
                ((0, under), (step-under, under), _store_front),
                ((step-under, back+under), (width-under, back+under), _store_side)):
            self.stand(c, a, b, texture, GROUND)
        # Bare ground in the shade of the overhang.
        c.face(SHADOW, (0, 0, 0), (step, 0, 0), (step, back, 0), (width, back, 0),
               (width, back+under+1, 0), (step-under, back+under+1, 0), (step-under, under+1, 0),
               (0, under+1, 0))
        self.emit(c, c.flush_wall, (0, 2), (width, 2))

    def store_roof(self):
        """One sweep of pale sheets, rusting along the eave."""
        c, rng, z = self.store, self.rng, HEIGHT
        region = self.store_mask
        c.stamp(region, z, ROOF)
        for x in range(1, round(c.width)+2, 4):
            c.line(ROOF_RIB, (x, 0, z), (x, c.length, z))
            c.line(ROOF_LIGHT, (x+1, 0, z), (x+1, c.length, z))
        for d in (c.length*.36, c.length*.7):      # The sheets lap twice.
            c.line(ROOF_LAP, (0, d, z), (c.width, d, z))
        self.scatter(c, region, z, RUSTS, 45, 3)
        self.scatter(c, region, z, LEAVES, 40, 2)
        for d in (c.length*.36, c.length*.7):      # Rust starts at the laps.
            for x in range(2, round(c.width), 2):
                if rng.random() < .3:
                    c.line(rng.choice(RUSTS), (x, d-1, z), (x, d-rng.randint(1, 4), z))
        for a, b in (((0, 0), (STEP[0], 0)), (STEP, (c.width, STEP[1]))):
            for x in range(round(a[0]), round(b[0])):
                if rng.random() < .55:
                    tall = rng.randint(1, 5)
                    c.line(rng.choice(RUSTS), (x, a[1], z), (x, a[1]+tall, z))
        self.hem(c, region, z, ROOF_VERGE, ROOF_EDGE)
        c.clip(region, z)
        self.emit(c, c.flush_roof, z)
