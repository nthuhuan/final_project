"""華齋 – three storeys of casements, a recessed porch and an end stair.

NTHU Student Housing, exterior photos IMG_2478 and IMG_2487:
https://sthousing.site.nthu.edu.tw/p/404-1254-13725.php?Lang=zh-tw
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..flat_roof_art import COPING, FlatRoof, PALE


STOREY = 21
HEIGHT = 3*STOREY + 5
BAYS = 11
ENTRY_BAY = 7  # The opening between the two stands of trees in the campus view.
WHITE = "#fff9e5"
SILL = "#dce1d6"
STEEL = "#67767a"
INK = "#303e49"
GLASS = "#466373"
FAN = "#3b494e"
LETTERS = "#273739"
CANOPY = "#a7d9cd"


def _room(wall, x, y, rng):
    """Thin sun hood, paired transoms and a condenser hanging from the sill."""
    wall.fill("#969d94", (x-4, y+1, 10, 14))
    wall.fill("#818980", (x-5, y, 11, 2))
    wall.fill(WHITE, (x-5, y-1, 10, 1))
    wall.fill(SILL, (x-4, y+2, 9, 12))
    for left in (x-3, x+1):
        wall.fill(INK, (left, y+3, 3, 2))
        wall.fill(GLASS, (left, y+6, 3, 7))
        curtain = rng.choice(("#7399af", "#8aaba9", "#b6beaa", "#53778a", "#3b5160"))
        wall.fill(curtain, (left, y+7, 2, 6))
        wall.fill("#bed6d2", (left, y+7, 1, 2))
    # The projecting AC boxes turn toward the viewer. Compensate for part
    # of the wall shear to keep the fan grilles round at native resolution.
    for dx in range(-3, 5):
        top = y+11+round(.55*dx)
        wall.fill("#71796e", (x+dx, top+1, 1, 6))
        if dx < 4:
            wall.fill(SILL, (x+dx, top, 1, 5))
            wall.set_at((x+dx, top), WHITE)
        if -2 <= dx <= 0:
            wall.fill(FAN, (x+dx, top+1, 1, 3))
        if dx == -1:
            wall.set_at((x+dx, top+2), "#a1b3af")
        if dx == 2:
            wall.fill("#87958f", (x+dx, top+1, 1, 3))


def _facade(width, side, rng):
    wall = pygame.Surface((width, HEIGHT))
    base, shade, light = (("#a2abaa", "#909b9b", "#c4cdca") if side else
                          ("#d1d2be", "#bbbfac", "#e7e5ce"))
    wall.fill(base)
    # Rain streaks below the concrete bands and moss at ground level.
    for y in range(3, HEIGHT-3, STOREY):
        for _ in range(width//3):
            wall.fill(rng.choice((light, shade)), (rng.randrange(width), y, 1, rng.randint(2, 12)))
        wall.fill(light, (0, y-2, width, 3))
        wall.fill(shade, (0, y+1, width, 1))
    wall.fill("#777764", (0, HEIGHT-3, width, 3))
    wall.fill("#56574c", (0, HEIGHT-1, width, 1))
    for x in range(width):
        wall.fill(rng.choice(("#989681", "#b4ae8e", shade)),
                  (x, HEIGHT-4, 1, rng.randint(1, 2)))
    if side:
        for floor in range(3):
            y = 6+floor*STOREY
            wall.fill(SILL, (15, y, 10, 17))
            wall.fill(INK, (16, y+1, 8, 16))
            for x in (16, 20):
                wall.fill(GLASS, (x, y+5, 3, 11))
                wall.fill("#94b1af", (x, y+5, 1, 8))
                wall.fill(STEEL, (x, y+1, 3, 2))
    else:
        for bay in range(BAYS):
            x = round((bay+.5)*width/BAYS)
            for floor in range(3):
                if floor == 2 and abs(bay-ENTRY_BAY) <= 1:
                    continue
                _room(wall, x, 5+floor*STOREY, rng)
        for x in (1, width-3):
            wall.fill(STEEL, (x, 1, 2, HEIGHT-2))
            wall.fill(light, (x, 1, 1, HEIGHT-3))
    return wall


# Freestanding metal characters read from right to left above the porch.
_SIGN = (
    "....#.... ..#...#..",
    "######### #########",
    ".#.#.##.# ..#...#..",
    "#.#.#.#.# .#######.",
    ".##.#.##. ..#.#.#..",
    ".#.....#. #########",
    ".#######. ..#.#.#..",
    ".#.....#. .#######.",
    ".#######. ....#....",
    ".#.###.#. #########",
    "#.#.#.#.# ....#....",
)


def _porch():
    """Depth along the porch projects down and right from the glass doors."""
    image = pygame.Surface((44, 58), pygame.SRCALPHA)

    def point(x, d, z):
        return round(17+x+.65*d), round(40-.8*x+.78*d-z)

    def panel(color, a, b, c, d):
        pygame.draw.polygon(image, color, [point(*p) for p in (a, b, c, d)])

    def line(color, a, b, width=1):
        pygame.draw.line(image, color, point(*a), point(*b), width)

    panel(INK, (-12, 0, 0), (12, 0, 0), (12, 0, 22), (-12, 0, 22))
    for x in (-10, -5, 0, 5):
        panel(GLASS, (x, 0, 2), (x+4, 0, 2), (x+4, 0, 16), (x, 0, 16))
        line("#8ab0b3", (x+2, 0, 10), (x+2, 0, 15), 2)
        line(SILL, (x, 0, 1), (x, 0, 17))
    line(SILL, (-10, 0, 9), (10, 0, 9))
    for x in (-1, 1):
        line("#ffdc84", (x, 0, 5), (x, 0, 8))
    for x in (-12, 12):
        panel("#a9b1a9", (x, 0, 0), (x, 6, 0), (x, 6, 20), (x, 0, 20))
        line(WHITE, (x, 6, 0), (x, 6, 20), 2)
    panel("#bfc0ae", (-14, 0, 21), (14, 0, 21), (14, 7, 21), (-14, 7, 21))
    for d in range(0, 13, 3):
        line(STEEL, (-11, d, 0), (11, d, 0), 3)
        line(SILL, (-11, d, 1), (11, d, 1))
    # Keep each glyph upright while the pair follows the lintel.
    for x in range(-14, 15):
        left, y = point(x, 7, 21)
        image.fill("#515b55", (left, y, 1, 4))
        image.fill(WHITE, (left, y-1, 1, 3))
        if 0 < abs(x) <= 9:
            top = point(-5 if x < 0 else 5, 7, 34)[1]
            image.fill("#e6e5ce", (left, top-1, 1, max(13, y-top+1)))
            for i, row in enumerate(_SIGN):
                if row[x+9] == "#":
                    image.set_at((left, top+i), LETTERS)
    return image


def _stair():
    """Fold the exposed stair around the landings on the visible short wall."""
    image = pygame.Surface((48, 108), pygame.SRCALPHA)

    def point(x, d, z):
        return round(10+x-.8*d), round(HEIGHT+1.12*x+.65*d-z)

    def line(color, a, b, width=1):
        pygame.draw.line(image, color, point(*a), point(*b), width)

    def slab(a, b, d, depth, z, color):
        corners = [point(x, t, z) for x, t in ((a, d), (b, d), (b, depth), (a, depth))]
        pygame.draw.polygon(image, color, corners)
        pygame.draw.lines(image, STEEL, True, corners)

    def rail(a, b, d, z, end):
        for h, color in ((0, INK), (4, STEEL), (8, INK), (9, SILL)):
            line(color, (a, d, z+h), (b, d, end+h))
        for i in range(4):
            x, y = a+(b-a)*i/3, z+(end-z)*i/3
            line(STEEL, (x, d, y), (x, d, y+8))

    def flight(a, b, d, z, end):
        line(INK, (a, d, z-1), (b, d, end-1), 2)
        for i in range(8):
            x, h = a+(b-a)*i/8, z+(end-z)*i/8
            line(INK, (x, d, h), (x, d+5, h), 2)
            line("#aab6b6", (x, d, h+1), (x, d+5, h+1))
        rail(a, b, d+5, z, end)

    flight(33, 24, 1, 1, STOREY)
    flight(5, 16, 1, 32, 2*STOREY)
    flight(5, 16, 7, 32, STOREY)
    for a, b, h in ((15, 26, STOREY), (15, 26, 2*STOREY), (1, 6, 32)):
        line(STEEL, (a, 0, h-9), (a, 11, h), 2)
        line(INK, (a, 11, h-1), (b, 11, h-1), 2)
        slab(a, b, 0, 11, h, "#b6bfbb")
        rail(a, b, 11, h, h)
        line(INK, (b, 11, h+8), (b, 1, h+8))
        line(STEEL, (b, 1, h), (b, 1, h+8))
    for x in (15, 26):
        line(STEEL, (x, 11, 42), (x, 11, 62))
        line(SILL, (x+1, 11, 42), (x+1, 11, 62))
    slab(12, 28, 0, 13, 63, CANOPY)
    for x in range(13, 28, 4):
        line("#e3fbec", (x, 0, 63), (x, 13, 63))
    line("#61848a", (12, 6, 63), (28, 6, 63))
    return image


def _terrace(mask, front, end, rng):
    """Tanks, white membranes and grey plant behind the photographed rail."""
    deck = FlatRoof(mask.get_size(), front, end-front, rng, inward=-1)
    deck.panel("#7d7c77", 4, 22, 60, 26)
    deck.joints("#73726d", 4, 22, 60, 26, 13)
    deck.kerb((0, 20), (64, 20))
    for u, v, w, d, color in ((66, 20, 5, 26, COPING), (94, 20, 22, 23, PALE), (128, 26, 21, 18, PALE),
                              (149, 26, 20, 22, WHITE), (128, 3, 36, 22, WHITE)):
        deck.membrane(color, u, v, w, d)
    for _ in range(26):                              # Pipes and plant on the middle of the deck.
        deck.block(rng.uniform(46, 118), rng.uniform(4, 15), rng.uniform(2, 6), 2, rng.randint(1, 3), PALE)
    for u in (14, 28, 41):
        deck.tank(u, 17, 5)
    for u in (4, 13):
        deck.block(u, 3, 7, 6, 4, WHITE)
    roof = deck.finish(mask)
    for u in range(5, 174, 8):
        deck.line(INK, (u, 3), (u, 3, 5))
    for h, color in ((3, STEEL), (5, INK), (6, SILL)):
        deck.line(color, (5, 3, h), (173, 3, h))
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return roof


def hua_dorm_props(shape, rings, mask):
    if len(rings) != 1 or len(rings[0]) != 4:
        return []
    # The two elevations meet at the south corner. Check the slopes before
    # placing the hand-drawn stairs and lintel, regardless of SVG path order.
    west, south, north, east = sorted(rings[0], key=lambda p: p.x)
    if any(p.distance_to(expected) > 2 for p, expected in (
            (west, (0, 109)), (south, (37, 151)), (north, (142, 0)), (east, (177, 39)))):
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(origin.x+round(x), origin.y+round(y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    # Shear uninterrupted courses along the SVG edges. Use the actual raster
    # bottom for each pair of columns so the wall ends exactly at the map mask.
    rng = Random(seed_for(shape.id))
    side = _facade(round(south.x-west.x), True, rng)
    front = _facade(round(east.x-south.x), False, rng)
    bottom = mask.copy()
    bottom.erase(mask, (0, -1))
    for run in bottom.get_bounding_rects():
        strip = pygame.Surface((run.width, HEIGHT))
        for x in range(run.left, run.right):
            a, b, face = (west, south, side) if x < round(south.x) else (south, east, front)
            i = max(0, min(face.get_width()-1, x-round(a.x)))
            y = round(a.y+(b.y-a.y)*(x+.5-a.x)/(b.x-a.x))
            dx = x-run.left
            strip.fill(face.get_at((i, 0 if y > run.bottom else HEIGHT-1)), (dx, 0, 1, HEIGHT))
            strip.blit(face, (dx, y-run.bottom), (i, 0, 1, HEIGHT))
        emit(strip, run.x, run.bottom-HEIGHT, run.bottom)

    roof = _terrace(mask, south, east, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-HEIGHT,
                 y+box.bottom, "building-roof")

    door = south.lerp(east, (ENTRY_BAY+.5)/BAYS)
    emit(_porch(), door.x-17, door.y-40, door.y+14)
    emit(_stair(), west.x-10, west.y-HEIGHT, south.y)
    return props
