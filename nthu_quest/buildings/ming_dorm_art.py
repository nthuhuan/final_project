"""明齋: three white-tiled storeys with a maroon-barred stair at the road end.

NTHU Student Housing exterior photo IMG_0163 (明齋), with IMG_0199 and
IMG_0173 for the long wing seen from the courtyard:
https://sthousing.site.nthu.edu.tw/p/406-1254-13735,r1577.php?Lang=zh-tw

Small glazed white tiles in running bond, a darker course at each floor
slab and a washed-granite plinth. The long south-east face steps between
projecting tile piers and shaded window bays: each room has a white
aluminium slider under a fixed transom with an air conditioner hung below
the sill, and the ground floor's condensers stand on the paving.

The south-west end faces the road over a tall granite retaining base. Its
west half is an open stair inside a cage of maroon steel bars: white concrete
flights zig-zag between half landings and barred doors, and a boxy concrete
hood with a lamp shelters the roof exit. The stair stands inside the traced
outline, so the roof is cut open over it. 明 above 齋 in dark metal reads down
the blank tile of the east half, and a maroon ramp rail runs from the south
corner along the foot of the long face.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 14
FLOORS = 3
PARAPET = 5
PLINTH = 3
HEIGHT = PARAPET + FLOORS*STOREY + PLINTH  # Level with its twin, 平齋.
BASE = 7              # The granite retaining base along the road end.
BAY = 11.4            # Texture columns per room bay on the long face.
PIER = 4              # Projecting tile pier at the start of each bay.
CAGE_WIDTH = 28       # Along the road end from its west corner.
CAGE_DEPTH = 12       # Into the outline, behind the bars.
LANDING = 10          # Floor landings at the barred doors.
TURN = 8              # Half landings against the west bars.
HOOD = 5              # Rise of the concrete hood over the roof exit.

TILE = "#dcddd7"
TILE_LIGHT = "#eeeee8"
JOINT = "#cbccc5"
COURSE = "#bdbeb7"
COPING = "#f6f6f0"
RECESS = "#b9bab4"
SHADOW = "#a1a29c"
GRANITE = "#a3a198"
GRANITE_LIGHT = "#c2c0b6"
GRANITE_DARK = "#7b7971"
GRANITE_DIM = "#8f8d85"
FRAME = "#f4f5f1"
FRAME_SHADE = "#b3b7b5"
GLASS = "#3e4c55"
GLASS_DARK = "#2a3237"
GLASS_LIGHT = "#8fa6ae"
CURTAINS = ("#d6cdb4", "#9fb5bf", "#e2ddcf", "#8c9c8b", "#c1ac8f", "#b9958c", "#6f8796")
AC = "#f2f2ed"
AC_SHADE = "#a5a7a1"
FAN = "#6f7577"
PIPE = "#d9dad3"
PIPE_SHADE = "#9a9d97"
GRILLE = "#b9bdba"
DOOR = "#454b4d"
CAGE = "#7d2f36"
CAGE_LIGHT = "#a54a51"
CAGE_DARK = "#55202a"
BACK = "#9a9b95"
BACK_JOINT = "#8e8f89"
TREAD = "#e2e0d8"
STRINGER = "#efeee7"
STRINGER_DARK = "#7c7a73"
HOOD_TOP = "#dddcd4"
HOOD_FRONT = "#c3c2ba"
HOOD_SIDE = "#a9a8a0"
HOOD_DARK = "#7f7e77"
LAMP = "#f6df93"
LETTER = "#454c50"
ROOF = "#bbbcb5"
ROOF_SEAM = "#a9aaa3"
ROOF_STAIN = "#aeafa8"
DRAIN = "#5f6466"

# 明 from 11-pixel MingLiU; 齋 as hand-cleaned for 新齋, ten pixels square.
_GLYPHS = (
    ("####.#####",
     "#..#.#...#",
     "#..#.#...#",
     "####.#####",
     "#..#.#...#",
     "#..#.#...#",
     "####.#####",
     ".....#...#",
     "....#....#",
     "...#....##"),
    ("....#.....",
     "##########",
     ".#.#.##.#.",
     "#..##.#.#.",
     ".##.#.##.#",
     ".#......#.",
     ".########.",
     ".#...#..#.",
     ".#.#.##.#.",
     "#.#..#.##."),
)

# Corners of the traced outline in native pixels from the footprint's
# top-left, wound so that south faces run left to right. The north-west side
# between "north" and "notch" is a gently curved run of short segments.
_LANDMARKS = {
    "west": (0.0, 150.4), "south": (39.0, 179.6), "east": (209.6, 37.6),
    "north": (177.6, 1.6), "notch": (100.4, 64.4), "bulge": (89.0, 50.6),
    "step": (22.4, 103.0), "neck": (37.6, 119.6),
}
# The three faces seen from the south: the road end, the long room face and
# the short end of the lounge that bulges towards the courtyard.
_FACES = {("west", "south"): "end", ("south", "east"): "rooms", ("step", "neck"): "step"}


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _face_tone(a, b):
    normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    return 1-.06*max(0, normal.x)-.14*max(0, -normal.x)


def _storey_top(floor):
    """Texture row of the slab over ``floor``; floor 0 is the ground floor."""
    return PARAPET + (FLOORS-1-floor)*STOREY


def _tiles(image, x0, x1, top, bottom, tone, face=TILE, joint=JOINT):
    """Small glazed tiles in running bond: two-pixel courses, six-pixel tiles."""
    if x1 <= x0 or bottom <= top:
        return
    image.fill(_tone(face, tone), (x0, top, x1-x0, bottom-top))
    head = _tone(face, tone*.975)
    for y in range(top, bottom):
        if y % 3 == 2:
            image.fill(_tone(joint, tone), (x0, y, x1-x0, 1))
            continue
        shift = 3 if (y//3) % 2 else 0
        for x in range(x0+(shift-x0) % 6, x1, 6):
            image.set_at((x, y), head)


def _glaze(image, x0, x1, tone, rng):
    """Odd tiles catch the light."""
    for _ in range((x1-x0)*HEIGHT//40):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET, HEIGHT-PLINTH)
        if y % 3 != 2 and image.get_at((x, y))[:3] == _tone(TILE, tone):
            image.fill(_tone(TILE_LIGHT, tone), (x, y, 2, 1))


def _parapet(image, x0, x1, tone):
    width = x1-x0
    image.fill(_tone(COPING, tone), (x0, 0, width, 1))
    image.fill(_tone(TILE_LIGHT, tone), (x0, 1, width, 1))
    image.fill(_tone(COURSE, tone), (x0, PARAPET-1, width, 1))


def _courses(image, x0, x1, tone):
    """A darker course of tile marks each floor slab."""
    for floor in range(FLOORS-1):
        image.fill(_tone(COURSE, tone), (x0, _storey_top(floor), x1-x0, 1))


def _plinth(image, x0, x1, tone, rng, height=PLINTH):
    """Washed granite: grey chips on a dark ground, with a pale cap."""
    width, top = x1-x0, HEIGHT-height
    image.fill(_tone(GRANITE, tone), (x0, top, width, height))
    for _ in range(width*height//3):
        image.set_at((rng.randrange(x0, x1), rng.randrange(top, HEIGHT)),
                     _tone(rng.choice((GRANITE_LIGHT, GRANITE_DARK, GRANITE_DIM)), tone))
    image.fill(_tone(GRANITE_LIGHT, tone), (x0, top, width, 1))
    image.fill(_tone(GRANITE_DARK, tone), (x0, HEIGHT-1, width, 1))


def _pipe(image, x, tone):
    image.fill(_tone(PIPE, tone), (x, 1, 1, HEIGHT-2))
    for y in range(4, HEIGHT-2, 7):
        image.set_at((x, y), _tone(PIPE_SHADE, tone))


def _window(image, x, width, top, tone, rng, grille=False):
    """A white aluminium slider, curtains drawn behind; narrow and tall so the
    steep wall's shear leaves it a window rather than a stair of pixels."""
    image.fill(_tone(FRAME, tone), (x, top+2, width, 1))
    image.fill(_tone(GLASS, tone), (x, top+3, width, 5))
    image.fill(_tone(GLASS_DARK, tone), (x, top+3, width, 1))
    for _ in range(rng.randint(0, 2)):
        image.fill(_tone(rng.choice(CURTAINS), tone), (rng.randrange(x, x+width), top+4, 1, 4))
    image.set_at((x, top+4), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(FRAME, tone), (x+width//2, top+3, 1, 5))
    if grille:
        for c in range(x+1, x+width, 2):
            image.fill(_tone(GRILLE, tone), (c, top+3, 1, 5))
    image.fill(_tone(FRAME_SHADE, tone), (x, top+8, width, 1))
    image.fill(_tone(TILE_LIGHT, tone), (x, top+9, width, 1))


def _condenser(image, x, y, tone):
    """Hung on brackets below the sill, its fan to the left."""
    image.fill(_tone(AC, tone), (x, y, 4, 3))
    image.fill(_tone(FAN, tone), (x+1, y+1, 2, 2))
    image.set_at((x+1, y+1), _tone(AC_SHADE, tone))
    image.fill(_tone(AC_SHADE, tone), (x, y+3, 4, 1))


def _ground_unit(image, x, tone):
    """A ground-floor condenser standing on the paving."""
    y = HEIGHT-5
    image.fill(_tone(AC, tone), (x, y, 5, 4))
    image.fill(_tone(FAN, tone), (x+1, y+1, 2, 2))
    image.set_at((x+1, y+1), _tone(AC_SHADE, tone))
    image.fill(_tone(AC_SHADE, tone), (x, y+4, 5, 1))


def _rooms(image, width, tone, rng):
    """The long face: tile piers between shaded bays, one room per bay."""
    _tiles(image, 0, width, 0, HEIGHT, tone)
    bays = max(1, round(width/BAY))
    body = HEIGHT-PLINTH-PARAPET
    units = []
    for k in range(bays):
        x0, x1 = k*width//bays, (k+1)*width//bays
        recess = x0+PIER
        span = x1-recess
        if span < 6:
            continue
        # The bay is set back between the piers. Light comes from the west,
        # so each pier lights its own arris and shades the bay beyond it.
        image.fill(_tone(RECESS, tone), (recess, PARAPET, span, body))
        image.fill(_tone(SHADOW, tone), (recess, PARAPET, 2, body))
        image.fill(_tone(SHADOW, tone), (recess, PARAPET, span, 1))
        image.fill(_tone(TILE_LIGHT, tone), (x0, PARAPET, 1, body))
        x = recess+2
        window = min(4, span-3)
        for floor in range(FLOORS):
            top = _storey_top(floor)
            image.fill(_tone(SHADOW, tone), (recess, top, span, 1))
            _window(image, x, window, top, tone, rng, grille=floor == 0)
            if floor and rng.random() < .85:
                _condenser(image, x, top+10, tone)
        if x0 >= 24 and rng.random() < .65:
            units.append(recess+rng.randrange(0, max(1, span-4)))
        if k % 4 == 2:
            _pipe(image, x1-1, tone)
    _glaze(image, 0, width, tone, rng)
    _parapet(image, 0, width, tone)
    _plinth(image, 0, width, tone, rng)
    for x in units:
        _ground_unit(image, x, tone)
    # The ramp's maroon handrail runs along the foot of the wall from the corner.
    rail = HEIGHT-6
    image.fill(_tone(CAGE, tone), (1, rail, min(width-1, 21), 1))
    for x in range(1, min(width, 22), 5):
        image.fill(_tone(CAGE_DARK, tone), (x, rail+1, 1, 4))


def _end(image, width, length, tone, rng):
    """Blank tile beside the stair over the tall granite base.

    Columns in front of the stair stay clear: the stair prop draws them."""
    cage = next((i for i in range(width) if (i+.5)*length/width >= CAGE_WIDTH), width)
    _tiles(image, cage, width, 0, HEIGHT, tone)
    _glaze(image, cage, width, tone, rng)
    _parapet(image, cage, width, tone)
    _courses(image, cage, width, tone)
    _plinth(image, cage, width, tone, rng, BASE)
    if width-cage > 12:
        _pipe(image, width-2, tone)


def _step(image, width, tone, rng):
    """The short end of the lounge that bulges towards the courtyard."""
    _tiles(image, 0, width, 0, HEIGHT, tone)
    _glaze(image, 0, width, tone, rng)
    _parapet(image, 0, width, tone)
    _courses(image, 0, width, tone)
    _plinth(image, 0, width, tone, rng)
    if width >= 7:
        for floor in range(FLOORS):
            _window(image, (width-4)//2, 4, _storey_top(floor), tone, rng)


def _plain(image, width, tone, rng):
    _tiles(image, 0, width, 0, HEIGHT, tone)
    _parapet(image, 0, width, tone)
    _courses(image, 0, width, tone)
    _plinth(image, 0, width, tone, rng)


def _facade(kind, width, length, tone, rng):
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    if kind == "rooms":
        _rooms(image, width, tone, rng)
    elif kind == "end":
        _end(image, width, length, tone, rng)
    elif kind == "step":
        _step(image, width, tone, rng)
    else:
        _plain(image, width, tone, rng)
    return image


def _canonical(rings):
    """The outline wound so south faces run left to right, starting at the
    west corner of the road end, and the index of each named corner.

    None if the traced footprint has changed."""
    if len(rings) != 1 or len(rings[0]) < len(_LANDMARKS):
        return None
    ring = list(rings[0])
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) > 0:
        ring.reverse()
    found = {}
    for name, point in _LANDMARKS.items():
        i = min(range(len(ring)), key=lambda i: ring[i].distance_squared_to(point))
        if ring[i].distance_to(point) > 2:
            return None
        found[name] = i
    start = found["west"]
    ring = ring[start:]+ring[:start]
    found = {name: (i-start) % len(ring) for name, i in found.items()}
    if any(found[b] != (found[a]+1) % len(ring) for a, b in _FACES):
        return None
    return ring, found


def _cage_axes(west, south):
    along = (south-west).normalize()
    return along, pygame.Vector2(along.y, -along.x)


def _cage_plan(west, south):
    along, inward = _cage_axes(west, south)
    return [west+along*u+inward*d for u, d in
            ((0, 0), (CAGE_WIDTH, 0), (CAGE_WIDTH, CAGE_DEPTH), (0, CAGE_DEPTH))]


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _roof(mask, south, east, plan, rng):
    """Flat concrete inside a tiled parapet, open over the stair cage.

    Returns the roof image and the mask of the footprint it covers."""
    hole = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(hole, "white", plan)
    covered = mask.copy()
    covered.erase(pygame.mask.from_surface(hole), (0, 0))
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(ROOF)
    w, h = roof.get_size()
    for _ in range(w*h//20):
        roof.fill(rng.choice(("#c4c5be", "#b0b1aa", "#b6b7b0")),
                  (rng.randrange(w), rng.randrange(h), rng.randint(1, 3), 1))
    along = (east-south).normalize()
    inward = pygame.Vector2(along.y, -along.x)
    length = south.distance_to(east)
    # Waterproofing seams square to the long face.
    for step in range(9, round(length), 13):
        p = south+along*step
        pygame.draw.line(roof, ROOF_SEAM, p+inward*3, p+inward*90)
    # Rain stains spread from the drains along the south-east parapet.
    for step in range(30, round(length)-10, 48):
        p = south+along*step+inward*6
        pygame.draw.ellipse(roof, ROOF_STAIN, (p.x-6, p.y-4, 12, 7))
        roof.fill(DRAIN, (round(p.x)-1, round(p.y)-1, 2, 2))
    # Two vent stacks on the ridge of the wing, their shadows falling east.
    for step in (70, 150):
        p = south+along*step+inward*22
        x, y = round(p.x), round(p.y)
        roof.fill("#9c9d96", (x+1, y-1, 4, 3))
        roof.fill("#d8d8d0", (x-1, y-4, 3, 4))
        roof.fill(COPING, (x-1, y-4, 3, 1))
        roof.set_at((x, y-3), DRAIN)
    eroded = covered
    for color in (COPING, "#dcdcd5", "#a2a49d"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    covered.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return roof, covered


def _stair(west, south, roof_mask, rng):
    """The open stair in the west half of the road end, inside the outline.

    The end wall behind the stair, the flights and landings are hidden where
    the raised roof beside the opening stands in front of them; the bars and
    the concrete hood are not. Returns (image, topleft, front foot) in
    footprint pixels."""
    along, inward = _cage_axes(west, south)
    W, D = CAGE_WIDTH, CAGE_DEPTH

    def ground(u, d):
        return west+along*u+inward*d

    corners = [ground(u, d)-pygame.Vector2(0, z) for u in (-1, W+1)
               for d in (-2, D+1) for z in (0, HEIGHT+HOOD+2)]
    offset = pygame.Vector2(math.floor(min(p.x for p in corners))-1,
                            math.floor(min(p.y for p in corners))-1)
    size = (math.ceil(max(p.x for p in corners)-offset.x)+2,
            math.ceil(max(p.y for p in corners)-offset.y)+2)
    back = pygame.Surface(size, pygame.SRCALPHA)
    front = pygame.Surface(size, pygame.SRCALPHA)

    def point(u, d, z):
        p = ground(u, d)
        return (p.x-offset.x, p.y-z-offset.y)

    def quad(image, color, *corners):
        pygame.draw.polygon(image, color, [point(*c) for c in corners])

    def line(image, color, a, b, width=1):
        pygame.draw.line(image, color, point(*a), point(*b), width)

    levels = [BASE] + [PLINTH+floor*STOREY for floor in range(1, FLOORS+1)]

    # The end wall in the cage's shade, with a barred door on each landing.
    quad(back, BACK, (0, D, 0), (W, D, 0), (W, D, HEIGHT), (0, D, HEIGHT))
    for z in range(BASE+2, HEIGHT-PARAPET, 3):
        line(back, BACK_JOINT, (0, D, z), (W, D, z))
    for low, high in zip(levels, levels[1:]):
        top = min(11, high-low-2)
        quad(back, DOOR, (W-7, D, low), (W-2, D, low), (W-2, D, low+top), (W-7, D, low+top))
        for u in (W-6, W-4.5, W-3):
            line(back, GRILLE, (u, D, low+1), (u, D, low+top-1))
        line(back, LAMP, (W-4.5, D, low+top+2), (W-4, D, low+top+2))
    # The bars down the west side, seen from within.
    for d in (3, 7, 11):
        line(back, CAGE_DARK, (0, d, BASE), (0, d, HEIGHT+1))

    def edge(u0, z0, u1, z1, d, color):
        """A flight or landing seen side on: its white concrete edge over the
        dark line of its soffit. Its handrail is lost behind the bars."""
        quad(back, color, (u0, d, z0-3), (u1, d, z1-3), (u1, d, z1), (u0, d, z0))
        line(back, STRINGER_DARK, (u0, d, z0-3), (u1, d, z1-3))

    # Each storey climbs in two flights: away from the doors behind, then
    # back along the bars. Only the concrete edges show at this distance.
    for low, high in zip(levels, levels[1:]):
        middle = (low+high)/2
        edge(TURN, middle, W-LANDING, high, D-3, TREAD)
    for low, high in zip(levels, levels[1:]):
        middle = (low+high)/2
        edge(W-LANDING, high, W, high, D/2, STRINGER)
        edge(0, middle, TURN, middle, D/2, STRINGER)
    for low, high in zip(levels, levels[1:]):
        edge(W-LANDING, low, TURN, (low+high)/2, 3, STRINGER)

    clip = pygame.Mask(size, fill=True)
    clip.erase(roof_mask, (-int(offset.x), -int(offset.y)-HEIGHT))
    clip.to_surface(back, setcolor=None, unsetcolor=(0, 0, 0, 0))

    # Washed granite under the cage, and the bars standing on it.
    quad(front, GRANITE, (0, 0, 0), (W, 0, 0), (W, 0, BASE), (0, 0, BASE))
    for _ in range(W*BASE//3):
        x, y = point(rng.uniform(0, W), 0, rng.uniform(.5, BASE-.5))
        front.set_at((math.floor(x), math.floor(y)),
                     rng.choice((GRANITE_LIGHT, GRANITE_DARK, GRANITE_DIM)))
    line(front, GRANITE_LIGHT, (0, 0, BASE), (W, 0, BASE))
    line(front, GRANITE_DARK, (0, 0, 0), (W, 0, 0))
    pitch = 3/along.x
    for k in range(math.floor(W/pitch)+1):
        line(front, CAGE, (k*pitch, 0, BASE+1), (k*pitch, 0, HEIGHT+1))
    for u in (0, W):
        line(front, CAGE_LIGHT, (u, 0, BASE+1), (u, 0, HEIGHT+2))
    for z in levels[1:]:
        line(front, CAGE, (0, 0, z), (W, 0, z))
    line(front, CAGE_DARK, (0, 0, HEIGHT+1), (W, 0, HEIGHT+1))
    line(front, CAGE, (0, 0, HEIGHT+2), (W, 0, HEIGHT+2))
    line(front, CAGE, (0, 0, HEIGHT+2), (0, D, HEIGHT+2))

    # A concrete hood juts over the bars at the roof exit, a lamp beneath.
    u0, u1, d0, d1, z0, z1 = W-12, W-2, -1.5, D, HEIGHT-1, HEIGHT+HOOD
    quad(front, HOOD_SIDE, (u1, d0, z0), (u1, d1, z0), (u1, d1, z1), (u1, d0, z1))
    quad(front, HOOD_FRONT, (u0, d0, z0), (u1, d0, z0), (u1, d0, z1), (u0, d0, z1))
    quad(front, HOOD_TOP, (u0, d0, z1), (u1, d0, z1), (u1, d1, z1), (u0, d1, z1))
    line(front, COPING, (u0, d0, z1), (u1, d0, z1))
    line(front, HOOD_DARK, (u0, d0, z0), (u1, d0, z0))
    line(front, LAMP, ((u0+u1)/2-.6, d0, z0+1), ((u0+u1)/2+.6, d0, z0+1))

    back.blit(front, (0, 0))
    box = back.get_bounding_rect()
    return back.subsurface(box).copy(), offset+box.topleft, ground(W, 0).y


def _letters():
    """明 above 齋, upright, as metal characters fixed to the tile."""
    image = pygame.Surface((10, 23), pygame.SRCALPHA)
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    image.set_at((x, g*13+y), LETTER)
    return image


def ming_dorm_props(shape, rings, mask):
    found = _canonical(rings)
    if found is None:
        return []
    ring, corners = found
    west, south, east = (ring[corners[name]] for name in ("west", "south", "east"))
    kinds = {corners[a]: kind for (a, _), kind in _FACES.items()}
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    plan = _cage_plan(west, south)
    roof, covered = _roof(mask, south, east, plan, Random(seed_for((shape.id, "roof"))))

    # Facades for every south-facing edge, in their own texture columns.
    faces = []
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(a.x), round(b.x)
        if x1 <= x0:
            continue
        width = x1-x0
        kind = kinds.get(edge, "plain")
        rng = Random(seed_for((shape.id, kind, x0, round(a.y))))
        texture = _facade(kind, width, a.distance_to(b), _face_tone(a, b), rng)
        feet = [a.y+(b.y-a.y)*(i+.5)/width for i in range(width)]
        faces.append((edge, x0, x1, feet, texture))

    # Every bottom pixel of the rasterized footprint takes the texture of the
    # face whose ground line passes closest, so walls stand on the map mask.
    bottom = mask.copy()
    bottom.erase(mask, (0, -1))
    columns, seen = {}, set()
    for run in bottom.get_bounding_rects():
        for y in range(run.top, run.bottom):
            for x in range(run.left, run.right):
                if (x, y) in seen or not bottom.get_at((x, y)):
                    continue
                seen.add((x, y))
                best = None
                for face in faces:
                    _, x0, x1, feet, _ = face
                    i = min(x1-x0-1, max(0, x-x0))
                    cost = abs(feet[i]-(y+1))+3*abs(x-x0-i)
                    if best is None or cost < best[0]:
                        best = (cost, face, i)
                if best:
                    columns.setdefault(best[1][0], []).append((x, y+1, best[1][4], best[2]))

    for edge, cells in sorted(columns.items()):
        cells.sort()
        groups, current = [], [cells[0]]
        for cell in cells[1:]:
            last = current[-1]
            if cell[0] == last[0]+1 and abs(cell[1]-last[1]) <= 3 and len(current) < 4:
                current.append(cell)
            else:
                groups.append(current)
                current = [cell]
        groups.append(current)
        for group in groups:
            left = group[0][0]
            top = min(foot for _, foot, _, _ in group)-HEIGHT
            low = max(foot for _, foot, _, _ in group)
            strip = pygame.Surface((group[-1][0]-left+1, low-top), pygame.SRCALPHA)
            for x, foot, texture, i in group:
                strip.blit(texture, (x-left, foot-HEIGHT-top), (i, 0, 1, HEIGHT))
            # A recessed wall must never paint through the raised roof.
            visible = pygame.mask.from_surface(strip)
            visible.erase(covered, (-left, -(top+HEIGHT)))
            if not visible.count():
                continue
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, left, top, group[len(group)//2][1])

    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")

    image, topleft, front = _stair(west, south, covered, Random(seed_for((shape.id, "stair"))))
    emit(image, topleft.x, topleft.y, front)

    # 明齋 down the blank tile east of the stair. Sort it after every wall
    # strip beneath it, down to the lowest foot of the sloping road end.
    along, _ = _cage_axes(west, south)
    middle = west+along*((CAGE_WIDTH+west.distance_to(south))/2+1)
    letters = _letters()
    left = round(middle.x)-letters.get_width()//2

    def foot(x):
        return west.y+(south.y-west.y)*(x-west.x)/(south.x-west.x)

    lowest = max(foot(left), foot(left+letters.get_width()))
    emit(letters, left, round(foot(middle.x))-HEIGHT+PARAPET+3, lowest+1.5)
    return props
