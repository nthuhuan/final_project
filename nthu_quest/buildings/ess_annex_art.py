"""工科新館: seven storeys of white tile around a stair tower with red lattices.

References:
- Google Street View from the court on the north side (August 2017), at
  24.78950 N, 120.99135 E and 24.78950 N, 120.99149 E, and from the paths at
  24.78911 N, 120.99160 E (east end) and 24.78910 N, 120.99105 E (round wing).
- A visitor's photo sphere of the north-east corner (2026) at 24.78920 N,
  120.99160 E, which looks along almost the same line as the game does.
- Visitors' photographs on the Google Maps page of 生醫工程及環境科學館, the
  other half of the same S-shaped building, for the tile and the tower.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roof. It
  lies on the traced outline one to one, at 4.6 art pixels to the metre.

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left, which leaves two sides in view:
- The north front. Small white tiles, a grey line at every floor, and two
  lower storeys in dark grey with one white stripe. Wide windows under concrete
  ledges alternate with pairs of slits, and air conditioners sit in notches
  below them. The stair tower has a dark slot full of glass and a red lattice
  window in its crown. A two-storey porch on legs stands before it, with two
  more red lattices and palms in its shade.
- The east end, blank but for a stack of round balconies with red rails.

The round wing at the back is two storeys of grey tile below a roof terrace.
The walkway on the south side lies wholly behind the tall block and is left out.
The wall towards 生醫工程與環境科學館 is not a real wall: the building goes on
there, so it only carries the tile and its lines.

Plan x runs west along the north front and d runs south into the building.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (238.3, 2.0), (202.3, 29.9), (204.4, 43.0), (192.4, 52.9), (185.3, 44.0),
    (116.0, 100.3), (87.7, 64.9), (70.0, 80.0), (97.0, 115.0), (1.0, 194.0),
    (57.0, 264.0), (139.5, 197.0), (152.0, 211.0), (194.0, 177.0), (182.0, 162.5),
    (210.5, 140.0), (229.3, 162.1), (267.6, 128.1), (253.9, 111.2), (268.0, 99.6),
    (262.4, 92.8), (295.6, 67.0), (291.4, 44.0), (276.2, 18.9), (252.8, 4.4),
)
CORNER, EAST, INNER = OUTLINE[10], OUTLINE[9], OUTLINE[15]   # These fix the two plan axes.

STOREY = 11
FLOORS = 7
PARAPET = 8                        # The blank band above the top windows.
HEIGHT = PARAPET+FLOORS*STOREY     # The main roof, in native art pixels.
TOWER = HEIGHT+15
PORCH = 2*STOREY+5
UNDER = 12                         # Headroom below the porch's upper storey.
TERRACE = 2*STOREY+2               # The round wing's roof.
RAIL = 4
LAP = 2                            # Spare rows that tuck under a roof's edge.
CLEAR = 24                         # Headroom for what stands on the roofs.

# Plan stations, read off the orthophoto and the traced outline.
DEPTH = 89.6
TOWER_X = (109, 161)
SPINE = 197.3                      # The wing that runs on towards 生醫館.
WEST = 249
BALCONY_D = 50                     # The balconies' centre on the east end.
BALCONY_R = 7
BANK = 236                         # The rim in front of the stacked west balconies.
WELL = 60                          # South of this the tower is an open court.

NORTH_LIGHT = .93
SIDE_LIGHT = .98

TILE = "#e2e4e7"
TILE_JOINT = "#d3d6db"
TILE_LIGHT = "#f2f3f4"
TILE_SHADE = "#b3b7be"
STAIN = "#c5c8cc"
BAND = "#8d929b"
BASE = "#868b96"
BASE_JOINT = "#797e89"
BASE_LIGHT = "#969ba5"
STRIPE = "#dcdfe3"
COPING = "#f8f8f6"

RECESS = "#3b3f46"
GLASS = "#333a41"
PANES = ("#414a52", "#4b555d", "#39424a")
CURTAINS = ("#7d7066", "#92867b", "#5f5852", "#a59d93")
SKY = "#8fa5b2"
LEDGE = "#eceded"
FRAME = "#a9aeb2"
NOTCH = "#6c717a"
AC = "#f3f3ef"
AC_SHADE = "#b4b6b3"
FAN = "#555a5e"
HOSE = "#f7f7f4"

SLOT = "#4e535b"
SLOT_DARK = "#33373d"
SLOT_GLASS = "#272d33"
FOLD = "#b9bdc4"

RED = "#b02a30"
RED_LIGHT = "#d1433f"
RED_DARK = "#7a1d23"
LATTICE_GLASS = "#3d444b"
LATTICE_SKY = "#8c9aa2"

VOID = "#24262a"
VOID_LIGHT = "#3a3e44"
DOOR_FRAME = "#9aa0a1"
LAMPLIGHT = "#e9cf92"
PLANTER = "#8fa3b6"
PLANTER_LIGHT = "#b4c3d0"
STEEL = "#bcc2c4"
STEEL_DARK = "#81888b"
STEEL_LIGHT = "#dde1e1"
TRUNK = "#8a7358"
PALM = ("#4f7a3f", "#6f9a4b", "#36592f", "#95b65f")

DECK = "#7c787b"
DECK_FLECKS = ("#858184", "#737073", "#8a8486", "#6c696d")
DAMP = "#a29580"
SHADOW = "#5d5a5e"
RIM_INSIDE = "#b9b7b4"
GUTTER = "#9a655c"                 # Old red primer along the spine's parapet.
COURT = "#565459"
CABIN = "#e3ded0"
CABIN_SIDE = "#b8b2a4"
UNIT = "#eeeeea"
UNIT_SIDE = "#a7a9a7"
UNIT_SEAM = "#7f8383"
PAVING = "#b39d90"
PAVING_FLECKS = ("#bda89b", "#a89286", "#b6a498")
LEAVES = ("#4c6b40", "#6b854c", "#344b31", "#8ea25c")

# Roof plant measured on the orthophoto: x from, x to, d from, d to.
CABINS = ((90, 105, 34, 43), (23, 37, 31, 39), (196, 227, 77, 87), (217, 227, 44, 51))
EAST_UNITS = ((4, 10, 52, 58), (13, 19, 52, 58), (4, 10, 62, 68), (13, 19, 62, 68),
              (22, 28, 57, 63), (5, 11, 73, 79), (16, 25, 73, 79), (68, 74, 22, 28),
              (68, 74, 31, 36))
WEST_UNITS = tuple((x, x+6, d, d+5) for d in (54, 62, 70) for x in (186, 195, 204)) + tuple(
    (219, 226, d, d+5) for d in (-23, -15, -7, 1, 9, 17, 25)) + tuple(
    (x, x+6, 30, 35) for x in (190, 199, 208))


def ess_annex_props(shape, rings, mask):
    """Build 工科新館 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    if any(min(p.distance_to(corner) for p in rings[0]) > 1.5 for corner in OUTLINE):
        return []
    return _Hall(shape, mask).build()


# -- Elevations -------------------------------------------------------------

def tiled(width, height, base, joint):
    """Small square tiles, whose dark joints survive as a faint grid."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(base)
    for y in range(2, height, 3):
        wall.fill(joint, (0, y, width, 1))
    for x in range(2, width, 3):
        wall.fill(joint, (x, 0, 1, height))
    return wall


def shell(width, height, rng):
    """The bare wall: white tile, a line at each floor and the grey base."""
    wall = tiled(width, height, TILE, TILE_JOINT)
    top = height-HEIGHT
    base = height-2*STOREY
    wall.blit(tiled(width, 2*STOREY, BASE, BASE_JOINT), (0, base))
    for _ in range(width//5):                      # Rain streaks below the coping.
        wall.fill(STAIN, (rng.randrange(max(1, width)), 1, 1, rng.randint(2, 7)))
    for floor in range(FLOORS-2):
        wall.fill(BAND, (0, top+PARAPET-1+floor*STOREY, width, 1))
    wall.fill(STRIPE, (0, height-STOREY-1, width, 2))
    wall.fill(BASE_JOINT, (0, height-STOREY+1, width, 1))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(tone(BASE, .72), (0, height-1, width, 1))
    return wall


def _unit(wall, x, y):
    """An air conditioner in its notch."""
    wall.fill(AC, (x, y, 4, 3))
    wall.fill(FAN, (x+1, y+1, 1, 1))
    wall.fill(AC_SHADE, (x+3, y, 1, 3))
    wall.fill(AC_SHADE, (x, y+2, 4, 1))


def panes(wall, x, y, w, h, rng):
    """Sliding windows: dark glass, a curtain here and there, pale frames."""
    wall.fill(GLASS, (x, y, w, h))
    for left in range(x, x+w, 3):
        span = min(2, x+w-left)
        roll = rng.random()
        if roll < .34:
            wall.fill(rng.choice(CURTAINS), (left, y, span, h))
        elif roll < .5:
            wall.fill(SKY, (left, y, 1, min(2, h)))
        else:
            wall.fill(rng.choice(PANES), (left, y, span, h))
        if left+2 < x+w:
            wall.fill(FRAME, (left+2, y, 1, h))


def _wide(wall, x, y, w, rng, *, unit=None):
    """A fanlight, its projecting ledge and wide panes over a deep notch."""
    wall.fill(RECESS, (x, y, w, 2))
    for k in range(x+3, x+w-1, 4):
        wall.fill(NOTCH, (k, y, 1, 2))
    wall.fill(LEDGE, (x-1, y+2, w+2, 1))
    panes(wall, x+1, y+3, w-2, 3, rng)
    wall.fill(TILE_SHADE, (x+1, y+6, w-2, 1))
    notch = x+w//2-2
    wall.fill(NOTCH, (notch, y+6, 5, 3))
    if unit if unit is not None else rng.random() < .6:
        _unit(wall, notch+rng.randrange(2), y+6)


def _slit(wall, x, y, rng):
    """One of the narrow windows that come in pairs."""
    wall.fill(RECESS, (x, y, 2, 2))
    wall.fill(LEDGE, (x, y+2, 2, 1))
    wall.fill(GLASS, (x, y+3, 2, 4))
    if rng.random() < .4:
        wall.fill(rng.choice(CURTAINS), (x, y+3, 2, rng.choice((2, 3))))
    wall.fill(TILE_LIGHT, (x, y+7, 2, 1))


def _ribbon(wall, left, right, y, rng):
    """The third floor: short windows linked by long dark fanlights."""
    pitch = (right-left)/max(1, round((right-left)/9))
    count = round((right-left)/pitch)
    for k in range(count):
        x = round(left+k*pitch)
        linked = k % 2 == 0 and k+1 < count
        wall.fill(RECESS, (x, y, round(pitch)+6 if linked else 6, 2))
        wall.fill(LEDGE, (x, y+2, round(pitch)+6 if linked else 6, 1))
    for k in range(count):
        x = round(left+k*pitch)
        panes(wall, x, y+3, 5, 4, rng)
        wall.fill(TILE_LIGHT, (x, y+7, 5, 1))
        if k % 2:
            wall.fill(NOTCH, (x, y+6, 5, 3))
            if rng.random() < .75:
                _unit(wall, x+rng.randrange(2), y+6)


def facade(width, rng, wides, slits):
    """Window rows of the north front; ``wides`` and ``slits`` are columns."""
    wall = shell(width, HEIGHT, rng)
    for floor in range(FLOORS):
        y = PARAPET+floor*STOREY+1
        if floor == 4:
            _ribbon(wall, 2, width-2, y, rng)
            continue
        for x, w in wides:
            if floor == 6:                         # Square windows at the ground.
                wall.fill(RECESS, (x-1, y, w+2, 2))
                wall.fill(LEDGE, (x-1, y+2, w+2, 1))
                panes(wall, x, y+3, w, 5, rng)
                wall.fill(BASE_LIGHT, (x-1, y+8, w+2, 1))
                if rng.random() < .6:
                    _unit(wall, x+w-2, y+1)
            else:
                _wide(wall, x, y, w, rng)
        for x in slits:
            if floor < 6:
                _slit(wall, x, y, rng)
    for x, w in wides[:2]:                         # Hoses hang over the parapet.
        wall.fill(HOSE, (x+w//2-3, 1, 1, PARAPET+1))
    return wall


def _north_east(width, rng):
    """The front east of the tower: three wide bays between pairs of slits."""
    at = lambda share: round(share*width)
    return facade(width, rng,
                   [(at(.12), 11), (at(.445), 11), (at(.765), 11)],
                   [at(.035), at(.31), at(.375), at(.635), at(.7), at(.955)])


def _north_west(width, rng):
    """The short front between the tower and the corner of the spine."""
    return facade(width, rng, [(6, 10), (width-9, 8)], [2])


def _spine(width, rng):
    """The wing's east wall: broad triple windows between thick piers."""
    wall = shell(width, HEIGHT, rng)
    for floor in range(FLOORS):
        y = PARAPET+floor*STOREY+1
        for x, w in ((1, width//2-2), (width//2+1, width//2-2)):
            wall.fill(RECESS, (x, y, w, 2))
            wall.fill(LEDGE, (x, y+2, w, 1))
            panes(wall, x, y+3, w, 4, rng)
            wall.fill(TILE_LIGHT if floor < 5 else BASE_LIGHT, (x, y+7, w, 1))
            if rng.random() < .5:
                _unit(wall, x+w-4, y+5)
    return wall


def lattice(wall, x, y, w, h):
    """A red steel grid over dark glass, as on the tower and the porch."""
    wall.fill(LATTICE_GLASS, (x, y, w, h))
    wall.fill(LATTICE_SKY, (x+1, y+h//2, w-2, 2))
    wall.fill(tone(LATTICE_GLASS, .7), (x+1, y+1, w-2, 1))
    for k in (0, (w-1)//3, w-1-(w-1)//3, w-1):
        wall.fill(RED, (x+k, y, 1, h))
    for k in (0, h//2-1, h-1):
        wall.fill(RED, (x, y+k, w, 1))
    wall.fill(RED_LIGHT, (x, y, w, 1))
    wall.fill(RED_DARK, (x, y+h-1, w, 1))


def _tower(width, rng):
    """Two folded white faces with a dark glazed slot between them."""
    wall = shell(width, TOWER, rng)
    crown = TOWER-HEIGHT
    left, right = round(width*.43), round(width*.6)
    wall.fill(TILE_LIGHT, (0, 1, 1, TOWER-2*STOREY-1))
    wall.fill(TILE_SHADE, (width-1, 1, 1, TOWER-2*STOREY-1))
    for floor in (0, 1):                           # The faces fold in below the crown.
        y = crown+PARAPET+floor*STOREY
        for k in range(3):
            wall.fill(FOLD, (2+3*k, y+k, left-3-4*k, 1))
            wall.fill(FOLD, (right+1, y+k, width-right-3-4*k, 1))
    top = crown+PARAPET-1
    wall.fill(SLOT, (left, top, right-left, TOWER-top))
    wall.fill(SLOT_DARK, (left, top, 1, TOWER-top))
    wall.fill(SLOT_DARK, (left, top, right-left, 2))
    wall.fill(TILE_LIGHT, (right, top, 1, TOWER-top-2*STOREY))
    for floor in range(FLOORS):
        y = top+3+floor*STOREY
        wall.fill(SLOT_GLASS, (left+1, y, right-left-1, 7))
        wall.fill(FRAME, (left+1, y+3, right-left-1, 1))
        wall.fill(rng.choice(PANES), (left+1, y+4, 2, 3))
        wall.fill(SKY, (right-2, y+1, 1, 2))
    lattice(wall, round(width*.34), 4, round(width*.35), 9)
    return wall


def _tower_side(width, rng):
    """The tower's east flank, which shows above the main roof only."""
    wall = tiled(width, TOWER-HEIGHT+LAP, TILE, TILE_JOINT)     # It reaches below the deck.
    for _ in range(width//6):
        wall.fill(STAIN, (rng.randrange(width), 1, 1, rng.randint(2, 8)))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_SHADE, (0, TOWER-HEIGHT-1, width, 1+LAP))
    return wall


def _east_end(width, rng):
    """A blank wall; the doors behind the balconies stand in a dark column."""
    wall = shell(width, HEIGHT, rng)
    middle = round(width*(DEPTH-BALCONY_D)/DEPTH)
    for floor in range(FLOORS):
        y = PARAPET+floor*STOREY+1
        wall.fill(RECESS, (middle-4, y, 9, 8))
        wall.fill(GLASS, (middle-3, y+1, 3, 7))
        wall.fill(rng.choice(CURTAINS), (middle+1, y+1, 3, 7))
        wall.fill(FRAME, (middle, y+1, 1, 7))
        wall.fill(FRAME, (middle-3, y+3, 7, 1))
        wall.fill(TILE_LIGHT if floor < 5 else BASE_LIGHT, (middle+5, y, 1, 8))
    wall.fill(tone(BAND, .9), (2, PARAPET, 1, HEIGHT-PARAPET-1))   # A drainpipe.
    return wall


def _party_wall(width, rng):
    """Tile and lines only: the building carries on into its other half."""
    return shell(width, HEIGHT, rng)


def _porch_front(width, rng):
    """Two tiled boxes with red lattices, joined by a slot, on two legs."""
    wall = tiled(width, PORCH, TILE, TILE_JOINT)
    box = PORCH-UNDER
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_SHADE, (0, box-1, width, 1))
    middle = width//2
    wall.fill(SLOT, (middle-1, 1, 3, box-1))
    wall.fill(SLOT_DARK, (middle-1, 1, 1, box-1))
    wall.fill(SLOT_GLASS, (middle, 4, 2, 5))
    lattice(wall, 4, 4, middle-9, 8)
    lattice(wall, width-4-(middle-9), 4, middle-9, 8)
    # Below: the lobby's glass behind the shade, between the two legs.
    inside = pygame.Rect(3, box, width-6, UNDER)
    wall.fill(VOID, inside)
    wall.fill(VOID_LIGHT, (inside.x, box+4, inside.w, UNDER-5))
    for x in range(inside.x+3, inside.right-2, 5):
        wall.fill(DOOR_FRAME, (x, box+3, 1, UNDER-4))
        if rng.random() < .6:
            wall.fill(LAMPLIGHT, (x+1, box+4, 2, 1))
    wall.fill(DOOR_FRAME, (inside.x, box+6, inside.w, 1))
    for x in (middle-6, middle+6):                 # Thin red posts below the boxes.
        wall.fill(RED, (x, box, 1, UNDER-1))
    wall.fill(tone(VOID, .8), (inside.x, box, inside.w, 2))
    wall.fill(TILE_LIGHT, (0, box, 1, UNDER))
    wall.fill(TILE_SHADE, (2, box, 1, UNDER))
    wall.fill(TILE_SHADE, (width-1, box, 1, UNDER))
    wall.fill(tone(PAVING, .85), (inside.x, PORCH-1, inside.w, 1))
    return wall


def _porch_side(width, rng):
    """The porch's flank: a tiled box over a way through."""
    wall = tiled(width, PORCH, TILE, TILE_JOINT)
    box = PORCH-UNDER
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_SHADE, (0, box-1, width, 1))
    wall.fill(VOID, (0, box, width-3, UNDER))
    wall.fill(VOID_LIGHT, (0, box+6, width-3, UNDER-6))
    wall.fill(tone(PAVING, .85), (0, PORCH-1, width-3, 1))
    wall.fill(TILE_SHADE, (width-3, box, 1, UNDER))
    return wall


def _round_wall(width, rng):
    """The round wing: grey tile with the white stripe, under a red rail."""
    wall = tiled(width, TERRACE, BASE, BASE_JOINT)
    wall.fill(STRIPE, (0, TERRACE-STOREY-2, width, 3))
    wall.fill(BASE_LIGHT, (0, 0, width, 1))
    for x in range(6, width-5, 11):
        panes(wall, x, TERRACE-8, 6, 5, rng)
    wall.fill(tone(BASE, .72), (0, TERRACE-1, width, 1))
    return wall


def _lapped(wall):
    """Repeat the top row, so that no gap opens under the roof's edge."""
    width, height = wall.get_size()
    tall = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        tall.blit(wall, (0, y), (0, 0, width, 1))
    tall.blit(wall, (0, LAP))
    return tall


def palm(canvas, rng, x, d, z, size):
    """A small palm that stands at a plan point."""
    ink = canvas.ink
    u, v = canvas.point(x, d, z)
    crown = v-size//2-1
    ink.fill(TRUNK, (u, crown, 1, v-crown))
    for k in range(9):
        angle = math.pi*(k/8)
        reach = size*(.62 if k in (0, 8) else .72)
        tip = u+math.cos(angle)*reach, crown-math.sin(angle)*reach*.62+abs(math.cos(angle))*2.4
        pygame.draw.line(ink, PALM[k % 3], (u, crown-1), (round(tip[0]), round(tip[1])))
    for _ in range(size):
        ink.fill(PALM[rng.choice((1, 3))], (u+rng.randint(-size//3, size//3), crown-rng.randint(0, 3), 1, 1))


# -- The building -----------------------------------------------------------

class _Hall:
    def __init__(self, shape, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "ess-annex")))
        near, far, inner = (pygame.Vector2(p) for p in (CORNER, EAST, INNER))
        self.along = (inner-near).normalize()
        self.inward = (far-near).normalize()
        width, depth = WEST*self.along, DEPTH*self.inward
        self.canvas = PlanCanvas(shape, (near, near+width, near+width+depth, near+depth),
                                 headroom=TOWER+CLEAR)
        self.cover = pygame.Mask(self.canvas.ink.get_size())
        rest = mask.copy()
        # Split the footprint into its roofs; each keeps the mask's own edge.
        self.porch = self.take(rest, (100, 0), (170, 0), (170, -26), (100, -26))
        self.walkway = self.take(rest, (115, DEPTH+.8), (115, 145), (160, 145), (160, DEPTH+.8))
        self.round = self.take(rest, (WEST, -5.8), (WEST, 100), (330, 100), (330, -5.8))
        self.tower = self.take(rest, (TOWER_X[0], -2), (TOWER_X[1], -2), (TOWER_X[1], 95), (TOWER_X[0], 95))
        self.east = self.take(rest, (-9, -6), (TOWER_X[0], -6), (TOWER_X[0], 99), (-9, 99))
        self.west = rest

    def take(self, rest, *corners):
        """Cut a plan polygon out of what is left of the footprint."""
        c = self.canvas
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [c.at(*p)-c.offset for p in corners])
        part = rest.overlap_mask(pygame.mask.from_surface(image), (0, 0))
        rest.erase(part, (0, 0))
        return part

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.porch_garden()
        self.porch_block()
        self.balconies()
        self.east_roof()
        self.tower_block()
        self.west_roof()
        self.walls()
        self.round_wing()
        return self.canvas.props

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
        width = self.canvas.span(a, b)
        wall = _lapped(texture(width, self.rng))
        self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, height+LAP)
        self.emit(self.canvas.flush_wall, a, b)

    def box(self, rect, z, up, top, side, *, seams=None, pitch=3):
        """A level box on the roof; ``seams`` rules joints across its top."""
        c = self.canvas
        x0, x1, d0, d1 = rect
        corners = (x0, d0), (x1, d0), (x1, d1), (x0, d1)
        c.face(SHADOW, *[(x+1.5, d-2, z) for x, d in corners])
        c.face(side, (x0, d0, z), (x1, d0, z), (x1, d0, z+up), (x0, d0, z+up))
        c.face(tone(side, 1.14), (x0, d1, z), (x0, d0, z), (x0, d0, z+up), (x0, d1, z+up))
        c.face(top, *[(*p, z+up) for p in corners])
        if seams:
            for x in range(round(x0)+pitch, round(x1), pitch):
                c.line(seams, (x, d0, z+up), (x, d1, z+up))

    def scatter(self, region, z, flecks, share):
        c, rng = self.canvas, self.rng
        rects = region.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(region.count()//share):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if region.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def deck(self, region, z, color, flecks):
        self.canvas.stamp(region, z, color)
        self.scatter(region, z, flecks, 14)

    def parapet(self, region, whole, z):
        """The coping along ``whole``, where it runs through ``region``."""
        for outer, inner, color in ((3, 5, SHADOW), (2, 3, RIM_INSIDE), (0, 2, COPING)):
            band = inset(whole.copy(), outer)
            band.erase(inset(whole, inner), (0, 0))
            self.canvas.stamp(band.overlap_mask(region, (0, 0)), z, color)

    def finish(self, region, z, up):
        """Trim a roof to its footprint and the air just above it."""
        tall = region.copy()
        for k in range(1, up+1):
            tall.draw(region, (0, -k))
        self.canvas.clip(tall, z)
        self.emit(self.canvas.flush_roof, z)

    def plant(self, boxes):
        """Air conditioners and sheds, the far ones first."""
        z = HEIGHT
        for kind, rect in sorted(boxes, key=lambda item: self.canvas.at(item[1][0], item[1][2]).y):
            if kind == "cabin":
                self.box(rect, z, 6, CABIN, CABIN_SIDE)
            else:
                self.box(rect, z, 4, UNIT, UNIT_SIDE, seams=UNIT_SEAM)

    # -- The porch

    def porch_garden(self):
        """Palms and a blue tiled planter in the shade of the porch."""
        c = self.canvas
        left, right = TOWER_X[0]+7, TOWER_X[1]-13
        near, back = -20.5, -18
        c.face(PLANTER, (left, near, 0), (right, near, 0), (right, near, 4), (left, near, 4))
        c.face(PLANTER_LIGHT, (left, near, 4), (right, near, 4), (right, back, 4), (left, back, 4))
        for k, x in enumerate((left+4, left+15, right-5)):
            palm(c, self.rng, x, near+1, 4, 8+k % 2)
        self.emit(c.flush_wall, (left, near), (right, near))
        palm(c, self.rng, 188, -7, 0, 11)                  # Another grows in the corner.
        self.emit(c.flush_wall, (184, -7), (192, -7))

    def porch_block(self):
        c, z = self.canvas, PORCH
        (x0, d0), (x1, d1) = (self.plan(OUTLINE[k]) for k in (12, 13))
        c.stamp(self.porch, z, DECK)
        self.scatter(self.porch, z, DECK_FLECKS, 12)
        solid = self.porch.copy()
        solid.draw(self.tower, (0, 0))             # No coping where it meets the tower.
        self.parapet(self.porch, solid, z)
        middle = (x0+x1)/2
        c.face(SLOT, (middle-2, d0, z), (middle+2, d0, z), (middle+2, 0, z), (middle-2, 0, z))
        self.finish(self.porch, z, 0)
        self.stand((x0, d0), (x1, d1), _porch_front, z, NORTH_LIGHT+.03)
        self.stand((x0, 0), (x0, d0), _porch_side, z, SIDE_LIGHT)
        self.extractor()

    def extractor(self):
        """The stainless duct that leaves the wall beside the porch."""
        c = self.canvas
        left, right, near, z = 94, 106, -5, 15
        c.face(STEEL, (left, near, z+4), (right, near, z+4), (right, 0, z+4), (left, 0, z+4))
        c.face(tone(STEEL, .9), (left, 0, z), (left, near, z), (left, near, z+4), (left, 0, z+4))
        for k, color in enumerate((STEEL_DARK, STEEL_DARK, STEEL, STEEL_LIGHT, STEEL)):
            c.line(color, (left, near, z+k), (right, near, z+k))
        for x in (left+3, left+7):
            c.line(STEEL_DARK, (x, near, z), (x, 0, z+4))
        self.emit(c.flush_wall, (left, near/2), (right, near/2))

    def plan(self, point):
        """Plan x and d of a traced corner."""
        offset = pygame.Vector2(point)-pygame.Vector2(CORNER)
        area = self.along.cross(self.inward)
        return offset.cross(self.inward)/area, self.along.cross(offset)/area

    # -- The east end

    def balconies(self):
        """Six half-round balconies with red rails, the lowest one first."""
        c = self.canvas
        arc = [(-BALCONY_R*math.sin(math.pi*k/12), BALCONY_D+BALCONY_R*math.cos(math.pi*k/12))
               for k in range(13)]
        for floor in range(FLOORS-1, 0, -1):
            z = floor*STOREY
            c.face(tone(BAND, .72), *[(*p, z-1) for p in arc])
            for k in range(4):
                c.face(TILE_SHADE if k == 0 else TILE, *[(*p, z+k) for p in arc])
            c.face(NOTCH, *[(x*.78, BALCONY_D+(d-BALCONY_D)*.78, z+3) for x, d in arc])
            for index, (a, b) in enumerate(zip(arc, arc[1:])):
                c.line(COPING, (*a, z+3), (*b, z+3))
                if index > 4:                      # Seen end on, the rail is too thin to show.
                    c.line(RED, (*a, z+RAIL+1), (*b, z+RAIL+1))
        foot = -BALCONY_R/2
        self.emit(c.flush_wall, (foot, BALCONY_D+BALCONY_R), (foot, BALCONY_D-BALCONY_R))

    # -- Roofs

    def tall(self):
        """Everything at the main roof's level, tower included."""
        whole = self.east.copy()
        whole.draw(self.tower, (0, 0))
        whole.draw(self.west, (0, 0))
        return whole

    def stain(self, spots, z):
        c, rng = self.canvas, self.rng
        for x, d, reach in spots:
            for _ in range(reach*3):
                c.ink.fill(DAMP if rng.random() < .5 else tone(DECK, 1.14),
                           (*c.point(rng.gauss(x, reach*.5), rng.gauss(d, reach*.35), z), rng.randint(2, 5), 1))

    def east_roof(self):
        c, z = self.canvas, HEIGHT
        self.deck(self.east, z, DECK, DECK_FLECKS)
        self.stain(((38, 22, 14), (90, 24, 8)), z)
        c.line(RIM_INSIDE, (3, 45, z), (TOWER_X[0], 45, z))
        c.line(SHADOW, (3, 46, z), (TOWER_X[0], 46, z))
        for x0, d0, x1, d1 in ((30, 4, 30, 30), (30, 30, 44, 30)):     # A pale water pipe.
            c.line(RIM_INSIDE, (x0, d0, z+1), (x1, d1, z+1))
        c.clip(self.east, z)
        self.parapet(self.east, self.tall(), z)
        self.plant([("cabin", r) for r in CABINS[:2]]+[("unit", r) for r in EAST_UNITS])
        self.finish(self.east, z, 8)

    def tower_block(self):
        """The raised roof with its skylight, and the open court at the back."""
        c, z = self.canvas, TOWER
        x0, x1 = TOWER_X
        self.deck(self.tower, z, DECK, DECK_FLECKS)
        c.face(COURT, (x0, WELL, z), (x1, WELL, z), (x1, 95, z), (x0, 95, z))
        c.face(SHADOW, (x0, WELL, z), (x1, WELL, z), (x1, WELL+6, z), (x0, WELL+6, z))
        c.face(CABIN, (x1-24, WELL+6, z), (x1-4, WELL+6, z), (x1-4, WELL+13, z), (x1-24, WELL+13, z))
        c.line(COPING, (x0, WELL, z), (x1, WELL, z), 2)
        for inner, color in ((0, RIM_INSIDE), (1.6, "#8f9496")):       # A long skylight.
            c.face(color, *[(x, d, z) for x, d in (
                (126+inner, 45+inner), (149-inner, 45+inner), (149-inner, 52-inner), (126+inner, 52-inner))])
        c.clip(self.tower, z)
        self.parapet(self.tower, self.tower, z)
        self.finish(self.tower, z, 0)
        self.stand((x0, DEPTH), (x0, 0), _tower_side, TOWER, SIDE_LIGHT)
        self.stand((x0, 0), (x1, 0), _tower, TOWER, NORTH_LIGHT+.02)

    def west_roof(self):
        c, z = self.canvas, HEIGHT
        self.deck(self.west, z, DECK, DECK_FLECKS)
        self.stain(((200, 33, 12), (180, 20, 8)), z)
        c.line(RIM_INSIDE, (TOWER_X[1], 45, z), (218, 45, z))
        c.line(SHADOW, (TOWER_X[1], 46, z), (218, 46, z))
        c.line(GUTTER, (SPINE+5, -26, z), (SPINE+5, 22, z))
        for left, right, color in ((BANK-4, BANK-2, SHADOW), (BANK-2, BANK, COPING)):
            c.face(color, (left, -26, z), (right, -26, z), (right, 78, z), (left, 78, z))
        c.clip(self.west, z)
        self.parapet(self.west, self.tall(), z)
        self.plant([("cabin", r) for r in CABINS[2:]]+[("unit", r) for r in WEST_UNITS])
        self.finish(self.west, z, 8)

    # -- Walls

    def walls(self):
        x0, x1 = TOWER_X
        corner, end = self.plan(OUTLINE[16]), self.plan(OUTLINE[17])
        self.stand((SPINE, 0), corner, _spine, HEIGHT, SIDE_LIGHT)
        self.stand(corner, end, _party_wall, HEIGHT, NORTH_LIGHT)
        self.stand((0, 0), (x0, 0), _north_east, HEIGHT, NORTH_LIGHT)
        self.stand((x1, 0), (SPINE, 0), _north_west, HEIGHT, NORTH_LIGHT)
        self.stand((0, DEPTH), (0, 0), _east_end, HEIGHT)

    def rim(self, outer, inner):
        """A band along the round wing's free edge, not where it meets the block."""
        band = inset(self.mask.copy(), outer)
        band.erase(inset(self.mask, inner), (0, 0))
        return band.overlap_mask(self.round, (0, 0))

    @staticmethod
    def pixels(region):
        for box in region.get_bounding_rects():
            for x in range(box.left, box.right):
                for y in range(box.top, box.bottom):
                    if region.get_at((x, y)):
                        yield x, y

    def round_wing(self):
        """Two storeys of grey tile with a planted terrace behind a red rail."""
        c, rng, z = self.canvas, self.rng, TERRACE
        c.stamp(self.round, z, PAVING)
        self.scatter(self.round, z, PAVING_FLECKS, 10)
        hedge, rail = self.rim(4, 9), self.rim(0, 1)
        left, top = round(c.offset.x), round(c.offset.y)-z
        c.stamp(hedge, z, LEAVES[2])
        for x, y in self.pixels(hedge):
            if rng.random() < .45:
                c.ink.fill(rng.choice(LEAVES), (left+x, top+y, 1, 1))
        c.stamp(self.rim(0, 2), z, BASE_LIGHT)
        # The rail follows the outline above its kerb. Of the step beside the
        # tall block one post would show, as a stray dot, so it is left out.
        step = pygame.Vector2(OUTLINE[19])
        rail.erase(pygame.Mask((12, 12), fill=True), (round(step.x)-9, round(step.y)-9))
        c.stamp(rail, z+RAIL, RED)
        for x, y in self.pixels(rail):
            if x % 5 == 0:
                c.ink.fill(RED_DARK, (left+x, top+y-RAIL+1, 1, RAIL-1))
        self.finish(self.round, z, RAIL)
        # The north side steps back once on its way to the curve.
        near = [self.plan(OUTLINE[k]) for k in (18, 19, 20, 21)]
        self.stand(near[0], near[1], _round_wall, z, NORTH_LIGHT)
        self.stand(near[2], near[3], _round_wall, z, NORTH_LIGHT)
