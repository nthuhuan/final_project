"""合勤演藝廳 (ZyXEL Auditorium), the white two-storey hall beside 行政大樓.

Exterior references:
- NTHU attractions page, three official photos: the window front and timber
  deck seen from the pigeon square, the wrought-iron blade sign under the white
  box, and the roadside walk with its black 合勤演藝廳 board and blank wall.
  https://attractions.site.nthu.edu.tw/p/16-1515-187026.php?Lang=en
- Google Maps photosphere on the deck, March 2026: three two-storey window
  bays, the parapet that slopes down to the east terrace, the outside stair,
  two grilled windows, and the cantilevered box with its ribbon window.
- Google Street View from the lake road and satellite imagery: the auditorium
  wing, the weathered flat roof and the sunken blue-grey terrace.

map.svg turns the campus so that real north points to the lower right. The
square front therefore faces the camera, with the stair on its left and the
box on its right. Positions below use ``u`` along that front from its stair end
and ``d`` outwards from it, both in native art pixels.
"""
import functools
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


HEIGHT = 36       # Two storeys, matching the 18 px floors of 行政大樓 next door.
DECK = HEIGHT-3   # Roof surface behind the parapet.
BOX = 39          # The projecting box stands slightly above the main parapet.
SOFFIT = 15       # Underside of the box, level with the first-floor ceiling.
TERRACE = 19
TIMBER = 2

BAYS = 50         # u: the windows start here; the sloping wall ends here.
LANDING = 10      # u: top of the outside stair.
CHEEK = 20        # The solid balustrade gives way to black rails here.
STAIR_FOOT = 36
STEPS = 6
STAIR_WIDTH = 13
AUDITORIUM = 106  # u: blank side wall of the auditorium wing.

# Corners of path1747, from the road end of the auditorium wing.
_LANDMARKS = (
    (103.0, 0.5), (54.9, 40.7), (94.0, 90.9), (73.1, 106.3), (65.2, 95.7),
    (0.3, 146.8), (25.2, 176.9), (21.3, 180.0), (28.7, 189.0), (34.0, 185.0),
    (49.5, 202.0), (152.5, 117.5), (162.0, 127.5), (192.0, 104.5),
)

WHITE = "#f5f2e7"       # Painted render in the sun, facing the stair end.
FRONT = "#e2e6e2"       # The same paint on the square front.
COPING = "#fffdf2"
STAIN = "#cdd4d1"
SHADE = "#b3bdbf"
ALUMINIUM = "#d3d9d7"
GLASS = "#57788a"
GLASS_DARK = "#35505f"
GLASS_SKY = "#8fb3bb"
BLIND = "#8a9da1"
INK = "#293e4d"
IRON = "#23282b"
RAIL = "#fbfbf4"
STEEL = "#c4ccce"
ROOF = "#aea999"
TERRACE_FLOOR = "#93a9af"
STEP = "#dddcd3"
STEP_EDGE = "#7d817f"
PLANKS = ("#8d786b", "#9c887a", "#7c685d", "#a8968a", "#86705f")
OCHRE = "#c99d52"
SEAM = "#6a564b"
FASCIA = "#5a3827"
BRICKS = ("#b09a8a", "#a38d80", "#bba798")
SIGN = "#25292b"


@functools.lru_cache(maxsize=1024)
def _tone(color, amount=1.0):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _canonical(rings):
    """Order the footprint as _LANDMARKS; None once its corners have moved."""
    if len(rings) != 1 or len(rings[0]) != len(_LANDMARKS):
        return None
    count = len(_LANDMARKS)
    for ring in (rings[0], rings[0][::-1]):
        start = min(range(count), key=lambda i: ring[i].distance_squared_to(_LANDMARKS[0]))
        ring = ring[start:]+ring[:start]
        if all(p.distance_to(q) <= 2 for p, q in zip(ring, _LANDMARKS)):
            return ring
    return None


class _Plan:
    """Ground coordinates measured from the two ends of the window front."""

    def __init__(self, ring):
        self.start = ring[10]
        self.length = ring[10].distance_to(ring[11])
        self.along = (ring[11]-ring[10]).normalize()
        self.out = pygame.Vector2(-self.along.y, self.along.x)

    def at(self, x, y):
        x, y = x+.5-self.start.x, y+.5-self.start.y
        return x*self.along.x+y*self.along.y, x*self.out.x+y*self.out.y

    def ground(self, u, d):
        return self.start+self.along*u+self.out*d

    def point(self, u, d, z=0):
        p = self.ground(u, d)
        return round(p.x), round(p.y-z)


def _crest(u):
    """Parapet beside the windows: a steep drop, then a shallow one."""
    if u > 34:
        return 27+(HEIGHT-27)*min(1, (u-34)/(BAYS-36))
    return 23+4*max(0, u-18)/16


def _stair(u):
    if u < LANDING:
        return TERRACE
    step = math.ceil((STAIR_FOOT-u)*STEPS/(STAIR_FOOT-LANDING))
    return max(TIMBER, round(TERRACE*step/STEPS))


def _inset(mask, distance):
    for _ in range(distance):
        inner = mask.copy()
        for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            inner = inner.overlap_mask(mask, offset)
        mask = inner
    return mask


# ---------------------------------------------------------------------------
# Upright elevations, one pixel per screen column. Row 0 is the highest pixel.
# ---------------------------------------------------------------------------

def _window(wall, x, y, width, height, transom, rng):
    """Four panes over four shorter ones, in thin silver frames.

    The front is sheared by almost a pixel per column, so the reveal stays
    dark and only the mullions and one transom are light.
    """
    wall.fill(INK, (x, y, width, height))
    for left in range(x+1, x+width-1, 4):
        upper = transom-1
        wall.fill(GLASS, (left, y+1, 3, upper))
        wall.fill(GLASS_SKY, (left, y+1, 2, 2))
        wall.fill(GLASS_DARK, (left, y+upper-1, 3, 2))
        if rng.random() < .25:
            wall.fill(BLIND, (left, y+1, 3, upper-2))
        wall.fill(GLASS_DARK, (left, y+transom+1, 3, height-transom-2))
    for left in range(x, x+width, 4):
        wall.fill(ALUMINIUM, (left, y, 1, height))
    wall.fill(ALUMINIUM, (x, y+transom, width, 1))
    wall.fill(SHADE, (x, y+height, width, 1))


def _streaks(wall, rng, count):
    """Rain marks running down from the coping."""
    width, height = wall.get_size()
    for _ in range(count):
        color = tuple(wall.get_at((0, height//2)))[:3]
        wall.fill(_tone(color, rng.choice((.95, .97))),
                  (rng.randrange(width), 1, 1, rng.randint(2, 7)))


def _front(width, rng):
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(FRONT)
    _streaks(wall, rng, 26)
    for bay in range(3):
        x = 2+21*bay
        _window(wall, x, 8, 17, 12, 8, rng)
        _window(wall, x, 23, 17, 11, 7, rng)
    # The glazed double door opens onto the deck from the middle bay.
    door = 23+4
    wall.fill(COPING, (door, 25, 9, 9))
    for x in (door+1, door+5):
        wall.fill(GLASS_DARK, (x, 26, 3, 8))
        wall.fill("#7f9aa0", (x, 26, 3, 2))
    wall.fill("#f2f1e6", (door+5, 28, 2, 2))
    wall.fill(IRON, (door+4, 30, 1, 2))
    # Downpipe and floodlight on the pier toward the box.
    wall.fill("#bcc5c4", (42, 21, 1, 13))
    wall.fill(IRON, (41, 20, 2, 2))
    wall.fill(SHADE, (0, 0, 1, HEIGHT))
    wall.fill(SEAM, (0, HEIGHT-TIMBER, width, TIMBER))
    return wall


def _stair_wall(width, rng):
    """The plain wall behind the stair: one condenser and two grilles."""
    wall = pygame.Surface((width, HEIGHT))
    wall.fill("#e7eae5")
    _streaks(wall, rng, 8)
    for x in (width-13, width-6):
        wall.fill(SHADE, (x-1, HEIGHT-12, 7, 8))
        wall.fill(GLASS_DARK, (x, HEIGHT-11, 5, 6))
        for bar in range(x, x+5, 2):
            wall.fill(ALUMINIUM, (bar, HEIGHT-11, 1, 6))
        wall.fill(COPING, (x-1, HEIGHT-5, 7, 1))
    x, y = width-20, HEIGHT-18
    wall.fill("#8f9b9d", (x-1, y-1, 8, 8))
    wall.fill("#fbfbf4", (x, y, 6, 6))
    wall.fill("#4d595f", (x+1, y+1, 3, 4))
    wall.fill(STAIN, (x+4, y+7, 1, 5))
    return wall


def _recess(wall, width):
    """Open ground floor below the box, darkest against its soffit."""
    top = wall.get_height()-SOFFIT
    wall.fill("#c6c1b1", (0, top, width, SOFFIT))
    wall.fill("#6f6e66", (0, top, width, 2))
    wall.fill("#9b978a", (0, top+2, width, 2))
    wall.fill("#8b877c", (0, top+SOFFIT-2, width, 2))


def _box_side(width, rng):
    wall = pygame.Surface((width, BOX))
    wall.fill(WHITE)
    _recess(wall, width)
    wall.fill("#eae6d9", (width-3, BOX-SOFFIT, 3, SOFFIT))
    wall.fill("#c9c8be", (0, BOX-SOFFIT-1, width, 1))
    return wall


def _box_front(width, rng):
    wall = pygame.Surface((width, BOX))
    wall.fill("#eaede8")
    _streaks(wall, rng, 7)
    left, span = 2, 4*((width-6)//4)+1
    wall.fill(ALUMINIUM, (left, 13, span, 7))
    for x in range(left+1, left+span-1, 4):
        wall.fill(GLASS_DARK, (x, 14, 3, 5))
        wall.fill(rng.choice((GLASS, BLIND, "#70909a")), (x, 14, 3, 3))
        wall.fill(GLASS_SKY, (x, 14, 2, 1))
    wall.fill(SHADE, (left, 20, span, 1))
    _recess(wall, width)
    wall.fill(STAIN, (0, BOX-SOFFIT-1, width, 1))
    for x in (0, width-3):
        wall.fill("#dfe0d8", (x, BOX-SOFFIT, 3, SOFFIT))
    # The hall's own door is in the shade of the box.
    wall.fill(IRON, (11, BOX-12, 8, 11))
    for x in (12, 16):
        wall.fill("#4c636c", (x, BOX-11, 2, 10))
        wall.fill("#ffe1a0", (x, BOX-7, 2, 2))
    return wall


def _blank_wall(width, rng):
    """Windowless auditorium wall, dappled by the roadside pines."""
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(WHITE)
    for x, lean in ((4, .34), (13, .28), (24, .38), (33, .3)):
        for y in range(1, HEIGHT):
            left = round(x+y*lean)
            wall.fill("#d9dcd6", (left, y, 1 if y < 14 else 2, 1))
            if rng.random() < .5:
                wall.fill("#e6e6dc", (left+rng.randint(-4, 3), y, rng.randint(2, 4), 1))
    wall.fill(STAIN, (0, HEIGHT-2, width, 2))
    for x in range(0, width, 2):
        wall.set_at((x, HEIGHT-3), pygame.Color("#b9bb9f"))
    return wall


# ---------------------------------------------------------------------------
# Relief: each footprint pixel has one height, so occlusion is exact.
# ---------------------------------------------------------------------------

def _relief(mask, plan):
    """Return height, part and (u, d) for every pixel of the footprint."""
    width, height = mask.get_size()
    inner = _inset(mask, 2)
    heights = [[0]*width for _ in range(height+3)]
    cells = {}
    end = plan.length
    for y in range(height):
        for x in range(width):
            if not mask.get_at((x, y)):
                continue
            u, d = plan.at(x, y)
            rim = not inner.get_at((x, y))
            if u >= end and d >= -8:
                part, z = ("box", BOX) if rim or u < end+2 or d < -6 else ("roof", BOX-3)
                for left in (end+8, end+21):
                    if left <= u < left+8 and -2 <= d < 5:
                        fan = math.hypot(u-left-4, d-1.5) < 2.4
                        part, z = "fan" if fan else "condenser", BOX+1
            elif u < BAYS and d >= -STAIR_WIDTH:
                part, z = "stair", _stair(u)
                if u < CHEEK and d >= -2.8:
                    part, z = "cheek", z+1
                elif u < 1.5:
                    part, z = "cheek", z+4
                elif u >= STAIR_FOOT:
                    part = "timber"
            elif u < BAYS and d >= -STAIR_WIDTH-2:
                part, z = "slope", round(_crest(u))
            elif u < BAYS and d >= -37:
                part, z = ("sill", TERRACE+4) if rim or -.8 <= u < 1.5 else ("terrace", TERRACE)
            else:
                part, z = "roof", DECK
                if rim or u < BAYS+2 and d >= -39:
                    part, z = "parapet", HEIGHT
                elif u > AUDITORIUM and abs(d+57) < 1.1:
                    part, z = "parapet", HEIGHT-1
                elif end-9 <= u < end-1 and -21 <= d < -15:
                    part, z = "hatch", DECK+5
            heights[y][x] = z
            cells[x, y] = part, u, d
    return heights, cells


def _top_color(part, u, d, x, y, mottle):
    if part in ("parapet", "box", "slope", "cheek", "sill"):
        return COPING
    if part in ("fan", "condenser", "hatch"):
        return {"fan": "#536068", "condenser": "#eef0ea", "hatch": "#d3d6ce"}[part]
    if part == "timber":
        return _plank(u, d)
    if part == "stair":
        if u < LANDING:
            return STEP
        phase = (STAIR_FOOT-u)*STEPS/(STAIR_FOOT-LANDING) % 1
        return STEP_EDGE if phase < .34 else STEP
    if part == "terrace":
        if u > BAYS-5 or d < -33:
            return _tone(TERRACE_FLOOR, .82)
        return _tone(TERRACE_FLOOR, 1.08 if round(u) % 12 == 0 else 1)
    # Expansion joints in the weathered waterproofing.
    color = tuple(mottle.get_at((x, y)))[:3]
    if round(u) % 19 == 0 or round(d) % 17 == 0:
        return _tone(color, .92)
    return color


@functools.lru_cache(maxsize=1024)
def _board(board, piece):
    rng = Random(board*101+piece)
    return OCHRE if rng.random() < .05 else rng.choice(PLANKS)


def _plank(u, d, shade=1.0):
    """Weathered boards laid square to the windows, with ochre replacements."""
    board = math.floor(u/3)
    if u-board*3 < .75:
        return _tone(SEAM, shade)
    return _tone(_board(board, math.floor((d+(board*37) % 23)/23)), shade)


def _roof_mottle(size, rng):
    """Rain-darkened waterproofing, as it looks from the air."""
    image = pygame.Surface(size)
    image.fill(ROOF)
    for _ in range(9):
        x, y, radius = rng.randrange(size[0]), rng.randrange(size[1]), rng.randint(5, 11)
        for _ in range(radius*9):
            spot = pygame.Vector2(rng.uniform(0, radius), 0).rotate(rng.uniform(0, 360))
            image.fill(_tone(ROOF, .9), (x+spot.x, y+spot.y*.7, rng.randint(2, 4), 1))
    for _ in range(size[0]*size[1]//26):
        image.fill(_tone(ROOF, rng.choice((.91, .95, 1.04, 1.07))),
                   (rng.randrange(size[0]), rng.randrange(size[1]), rng.randint(1, 5), rng.randint(1, 2)))
    return image


def _building(mask, ring, plan, rng, emit):
    """Rasterize the relief column by column, nearest ground row first."""
    heights, cells = _relief(mask, plan)
    width, height = mask.get_size()
    mottle = _roof_mottle((width, height), rng)

    walls = {}
    for face, a, b, paint in (
            ("front", plan.ground(BAYS, 0), ring[11], _front),
            ("slope", plan.ground(0, -STAIR_WIDTH), plan.ground(BAYS, -STAIR_WIDTH), _stair_wall),
            ("side", ring[11], ring[12], _box_side),
            ("box", ring[12], ring[13], _box_front),
            ("blank", ring[1], ring[2], _blank_wall)):
        walls[face] = a, (b.y-a.y)/(b.x-a.x), paint(max(1, round(b.x)-round(a.x)+1), rng)

    def elevation(part, u, d, across):
        """Name the painted wall, if any, behind one exposed side pixel."""
        if part == "box" and across and d > 4:
            return "box"
        if part == "box" and not across and d > -3:
            return "side"
        if part == "parapet" and across and u > BAYS-1 and abs(d) < 3:
            return "front"
        if part == "parapet" and not across and abs(u-AUDITORIUM) < 3 and d < -56:
            return "blank"
        return "slope" if part == "slope" and across else "plain"

    strips = {}
    for x in range(width):
        horizon = height+1
        ahead = 0
        for y in range(height-1, -1, -1):
            z = heights[y][x]
            top = y-z
            if (x, y) in cells and top < horizon:
                part, u, d = cells[x, y]
                band = y//3
                roof = part in ("roof", "parapet", "terrace", "box", "condenser", "fan", "hatch")
                key = ("building-roof", "top", band) if roof else ("building-wall", "top", band)
                strips.setdefault(key, []).append((x, top, _top_color(part, u, d, x, y, mottle)))
                if z > ahead and horizon > top+1:
                    # A front face drops away down-right; an end face down-left.
                    right = heights[y+2][min(width-1, x+2)]
                    left = heights[y+2][max(0, x-2)] if x >= 2 else 0
                    across = right <= left
                    face = elevation(part, u, d, across)
                    wall = strips.setdefault(("building-wall", face, band), [])
                    if face in walls:
                        # Shear along the true wall line, not its rounded pixels.
                        start, slope, texture = walls[face]
                        column = max(0, min(texture.get_width()-1, x-round(start.x)))
                        tall = texture.get_height()
                        foot = round(start.y+(x+.5-start.x)*slope)
                    for row in range(top+1, min(horizon, y-ahead+1)):
                        if face in walls:
                            color = texture.get_at((column, max(0, min(tall-1, tall-foot+row))))
                        else:
                            color = FRONT if across else WHITE
                            if part == "timber":
                                color = _plank(u, d)
                            elif part in ("condenser", "fan", "hatch"):
                                color = "#8d9a9c" if across else "#b9c1bf"
                            elif part == "stair":
                                color = "#cfd5d1"
                            elif part in ("parapet", "box") and z-ahead < 4:
                                color = STAIN
                            elif row == y and part != "parapet":
                                color = SHADE
                        wall.append((x, row, color))
                horizon = top
            ahead = z
    for (kind, _, band), pixels in strips.items():
        if not pixels:
            continue
        left, top = min(p[0] for p in pixels), min(p[1] for p in pixels)
        image = pygame.Surface((max(p[0] for p in pixels)-left+1,
                                max(p[1] for p in pixels)-top+1), pygame.SRCALPHA)
        for x, y, color in pixels:
            image.set_at((x-left, y-top), _tone(color) if isinstance(color, str) else color)
        emit(image, left, top, min(height, band*3+3), kind)


# ---------------------------------------------------------------------------
# Deck, walk, rails and signs outside the footprint
# ---------------------------------------------------------------------------

def _paving(mask, plan, u0, u1, d0, d1, paint):
    """Paint open ground in one (u, d) rectangle, never below the building."""
    corners = [plan.point(u, d) for u in (u0, u1) for d in (d0, d1)]
    left, top = min(x for x, _ in corners)-1, min(y for _, y in corners)-TIMBER-1
    right, bottom = max(x for x, _ in corners)+2, max(y for _, y in corners)+2
    image = pygame.Surface((right-left, bottom-top), pygame.SRCALPHA)
    width, height = mask.get_size()
    for y in range(top+TIMBER, bottom):
        for x in range(left, right):
            if 0 <= x < width and 0 <= y < height and mask.get_at((x, y)):
                continue
            u, d = plan.at(x, y)
            if u0 <= u < u1 and d0 <= d < d1:
                paint(image, x-left, y-top, u, d)
    return image, left, top


def _deck(image, x, y, u, d):
    """Raised timber deck on the square, then a paved drain with its grating."""
    if d < 37:
        image.fill(FASCIA, (x, y-TIMBER+1, 1, TIMBER))
        image.set_at((x, y-TIMBER), _plank(u, d, .84 if d < 10 else 1))
    elif d >= 39:
        grate = round(u) % 3 and 39.6 < d < 41.4
        image.set_at((x, y), _tone("#5c6263" if grate else "#b3b1a6"))


def _walk(image, x, y, u, d):
    """Brick walk to the glazed passage, with the ramp on its stair side."""
    if u < 71 or 78 <= u < 79.2:
        color = "#8f8f88"          # Low washed-stone kerbs of the ramp.
    elif u < 78:
        color = "#c9c8be" if round(d) % 9 else "#aeada4"
    elif d < -120:
        color = "#85857f"          # Asphalt lip at the pavement.
    else:
        row = math.floor(d/3)
        joint = d-row*3 < .8 or (u+row % 2*3) % 6 < .9
        color = "#8c7a70" if joint else BRICKS[(math.floor(u/6)*7+row*5) % 3]
    image.set_at((x, y), _tone(color))


def _rail(plan, start, stop, base, color, shadow, emit, owner=None):
    """A low tubular rail split into short pieces that follow the ground."""
    a, b = plan.ground(*start), plan.ground(*stop)
    steps = max(1, round(a.distance_to(b)/7))
    for i in range(steps):
        p, q = a.lerp(b, i/steps), a.lerp(b, (i+1)/steps)
        left, top = round(min(p.x, q.x))-1, round(min(p.y, q.y))-base-8
        image = pygame.Surface((abs(round(q.x)-round(p.x))+4, abs(round(q.y)-round(p.y))+12),
                               pygame.SRCALPHA)

        def place(v, z):
            return round(v.x)-left, round(v.y)-base-z-top

        for v in (p, q) if i == steps-1 else (p,):
            pygame.draw.line(image, shadow, place(v, 0), place(v, 4))
        pygame.draw.line(image, color, place(p, 5), place(q, 5))
        emit(image, left, top, (p.y+q.y)/2, owner=owner)


def _stair_rail(plan, emit):
    """Black balusters down the open foot of the outside stair."""
    image = pygame.Surface((24, 32), pygame.SRCALPHA)
    left, top = plan.point(CHEEK, -1, _stair(CHEEK)+10)
    posts = [plan.point(u, -1, _stair(u)) for u in range(CHEEK, STAIR_FOOT+3, 4)]
    for x, y in posts:
        pygame.draw.line(image, IRON, (x-left, y-top), (x-left, y-top-4))
    for (x, y), (nx, ny) in zip(posts, posts[1:]):
        pygame.draw.line(image, IRON, (x-left, y-top-4), (nx-left, ny-top-4))
    emit(image, left, top, plan.ground(CHEEK, 0).y)


def _blade_sign(plan, emit):
    """White plate on a black scrolled bracket, beside the box pillar."""
    image = pygame.Surface((11, 10), pygame.SRCALPHA)
    pygame.draw.line(image, IRON, (10, 0), (10, 9))
    pygame.draw.line(image, IRON, (1, 2), (10, 2))
    for x, y in ((8, 1), (7, 0), (2, 1)):
        image.set_at((x, y), pygame.Color(IRON))
    image.fill(IRON, (0, 3, 10, 6))
    image.fill("#f8f7ee", (1, 4, 8, 4))
    for x in (2, 4, 6):
        image.fill("#4a4d4c", (x, 5, 1, 2))
    x, y = plan.point(plan.length, 11, 14)
    emit(image, x-11, y, plan.ground(plan.length, 12).y)


def _road_sign(plan, emit, owner):
    """The black 合勤演藝廳 / ZyXEL Auditorium board beside the road."""
    image = pygame.Surface((20, 19), pygame.SRCALPHA)
    for x in (1, 17):
        image.fill(SIGN, (x, 1, 2, 18))
        image.fill("#50575a", (x, 1, 1, 18))
    image.fill("#50575a", (0, 0, 20, 1))
    image.fill(SIGN, (0, 1, 20, 1))
    image.fill(SIGN, (2, 4, 16, 9))
    for i in range(5):
        image.fill("#f3f1e6", (3+3*i, 5, 2, 3))
        image.set_at((3+3*i+i % 2, 6), pygame.Color("#8b9090"))
    image.fill("#b9bab2", (4, 10, 12, 1))
    foot = plan.ground(AUDITORIUM-10, -124)
    emit(image, round(foot.x)-10, round(foot.y)-18, foot.y, owner=owner)


def zyxel_hall_props(shape, rings):
    """Draw the hall on its own footprint; [] lets an edited outline fall back."""
    ring = _canonical(rings)
    if ring is None:
        return []
    # Trace the outline in native pixels. The world mask has half the detail,
    # so doubling it would step every parapet and window two pixels at a time.
    outline = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), pygame.SRCALPHA)
    pygame.draw.polygon(outline, "white", ring)
    mask = pygame.mask.from_surface(outline)
    plan = _Plan(ring)
    rng = Random(seed_for(shape.id))
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    building = ("building", shape.id)
    props = []

    def emit(image, x, y, foot, kind="building-wall", owner=None):
        box = image.get_bounding_rect()
        if box:
            rect = box.move(round(origin.x)+x, round(origin.y)+y)
            props.append(Prop(image.subsurface(box).copy(), rect,
                              (origin.y+foot)/ART_SCALE, kind, owner or building))

    _building(mask, ring, plan, rng, emit)
    # Paving lies below every walker, so it sorts behind the whole building
    # and stays put when the hall fades to reveal somebody.
    for name, area, paint in (
            ("deck", (STAIR_FOOT, plan.length-.5, -1, 42), _deck),
            ("walk", (70, AUDITORIUM+1, -124, -57), _walk)):
        emit(*_paving(mask, plan, *area, paint), -2, owner=(f"hall-{name}", shape.id))
    for u0, u1 in ((BAYS+2, BAYS+25), (BAYS+57, plan.length-2)):
        _rail(plan, (u0, 2.5), (u1, 2.5), TIMBER, RAIL, "#d6dad5", emit)
    _stair_rail(plan, emit)
    _blade_sign(plan, emit)
    # Standing behind these should not fade the hall itself.
    for u in (71, 78.6):
        _rail(plan, (u, -120), (u, -78), 0, STEEL, "#858f92", emit, owner=(f"hall-ramp-{u}", shape.id))
    _road_sign(plan, emit, ("hall-sign", shape.id))
    return props
