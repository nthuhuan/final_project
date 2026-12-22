"""實齋 and its adjoining lounge, in campus art pixels.

Exterior, stair and drying gallery photographs from NTHU Student Housing:
https://sthousing.site.nthu.edu.tw/p/404-1254-13681.php?Lang=zh-tw
"""
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 16
HEIGHT = 3 * STOREY + 5
LOUNGE_HEIGHT = 40
IVORY = "#fbf8e8"
TILE = "#dedfd5"
SEAM = "#c8ccc6"
INK = "#31404b"
BRICK = "#a85642"
FAN = "#48565b"
GLASS = "#456575"
SIGN = "#70549c"
GOLD = "#ffdf84"


def _tiles(width, height, rng):
    wall = pygame.Surface((width, height))
    wall.fill(TILE)
    for y in range(3, height-2, 2):
        for x in range(y % 4, width, 4):
            wall.fill(rng.choice((SEAM, "#d0d4ce", TILE, IVORY)), (x, y, 3, 1))
    wall.fill(IVORY, (0, 0, width, 3))
    wall.fill("#797e7d", (0, height-2, width, 2))
    return wall


def _room(wall, x, y, width, rng):
    """A continuous transom over narrow paired casements and a wall-mounted fan."""
    mid = x + width//2
    curtain = rng.choice(("#769197", "#41606c", "#91a9ac", "#94a096", "#485a68"))
    wall.fill("#949e9c", (x, y, width, 4))
    wall.fill(INK, (x, y, width, 3))
    wall.fill("#496670", (x, y+1, width, 2))
    for bar in (mid-2, mid+2):
        wall.fill(IVORY, (bar, y, 1, 4))
    wall.fill(IVORY, (mid-3, y+3, 7, 8))
    for xx in (mid-2, mid+1):
        wall.fill(INK, (xx, y+4, 2, 6))
        wall.fill(curtain if rng.randrange(4) else GLASS, (xx, y+6, 2, 4))
    wall.fill("#939b96", (mid-3, y+11, 7, 1))
    # A short drop pipe, bracket shadow, grille and axle.
    wall.fill("#a4aba5", (x+1, y+4, 1, 4))
    wall.fill("#6e7777", (x+1, y+8, 6, 5))
    wall.fill("#ccd3cd", (x, y+7, 6, 5))
    wall.fill(IVORY, (x, y+7, 6, 1))
    wall.fill(FAN, (x+1, y+8, 3, 3))
    wall.set_at((x+2, y+9), "#98a8a2")


def _rooms(wall, rng):
    width = wall.get_width()
    for floor in range(3):
        y = 3 + floor*STOREY
        wall.fill(BRICK, (0, y+13, width, 3))
        wall.fill("#bf735b", (0, y+13, width, 1))
        wall.fill("#783f38", (0, y+15, width, 1))
        for bay in range(15):
            left, right = round(width*bay/15), round(width*(bay+1)/15)
            _room(wall, left+2, y, right-left-2, rng)
            wall.fill("#a6aeaa", (left+1, y, 1, STOREY))
            wall.fill(IVORY, (left, y, 1, STOREY))


def _lounge(wall, bays, rng):
    """Deep square reveals with round, bisected lights above the lower windows."""
    width = wall.get_width()
    for i in range(bays):
        x, end = round(width*i/bays), round(width*(i+1)/bays)
        mid = (x+end)//2
        wall.fill("#9fa9a8", (x+2, 5, end-x-3, 17))
        wall.fill("#c5ccc7", (x+3, 7, end-x-4, 15))
        wall.fill(IVORY, (x, 5, 2, 18))
        pygame.draw.circle(wall, IVORY, (mid, 15), 6)
        pygame.draw.circle(wall, INK, (mid, 15), 5)
        pygame.draw.circle(wall, GLASS, (mid, 16), 4)
        wall.fill(IVORY, (mid-5, 14, 10, 2))
        wall.fill(IVORY, (x, 22, end-x, 1))
        wall.fill("#929a96", (x, 23, end-x, 1))
        _room(wall, mid-5, 25, 11, rng)
    wall.fill("#793d3b", (width-4, 0, 2, LOUNGE_HEIGHT-2))
    wall.fill("#c35d4f", (width-4, 0, 1, LOUNGE_HEIGHT-2))


# 實齋 on the purple wayfinding board next to the recessed entrance.
_LETTERS = (
    "....#.... ....#....",
    "######### #########",
    "#.#####.# .#.#.##.#",
    "..#.#.#.. #.##.#.#.",
    ".#######. .##.#.##.",
    "..#.#.#.. .#.....#.",
    ".#######. .#######.",
    ".#.....#. .#.....#.",
    ".#######. .#######.",
    ".#.....#. .#..#..#.",
    ".#######. .#..#..#.",
    ".##...##. #.#.#.#.#",
)


def _entrance(wall, feet):
    width = wall.get_width()
    # Dark timber screen with a rising stair behind the slats.
    wall.fill("#423739", (0, 3, width, 13))
    pygame.draw.polygon(wall, "#a18d79", [(0, 4), (width, 14), (width, 16), (0, 6)])
    for x in range(0, width, 2):
        wall.fill("#392c30", (x, 2, 1, 15 + x*3//width))
        wall.set_at((x, 2), "#815d4b")
    wall.fill("#999f99", (1, 21, 11, 17))
    wall.fill("#252c35", (2, 22, 9, 15))
    wall.fill("#516363", (4, 25, 7, 12))
    wall.fill("#fce7ad", (5, 23, 4, 1))
    wall.fill("#b0b6b2", (0, 37, 13, 1))
    wall.fill(IVORY, (1, 36, 11, 1))
    # Keep the small lettering level on screen, as on a freestanding board.
    for x in range(21):
        col = width-21+x
        top = 20 + feet[width-11]-feet[col]
        wall.fill(SIGN, (col, top, 1, 16))
        if 0 < x < 20:
            for y, row in enumerate(_LETTERS):
                if row[x-1] == "#":
                    wall.set_at((col, top+1+y), GOLD)
        if 2 <= x < 14:
            wall.set_at((col, top+14), "#c1aad6")
        if x >= 17:
            wall.fill("#69a9b8", (col, top+14, 1, 2))


def _facade(edge, feet, height, rng):
    width = len(feet)
    wall = _tiles(width, height, rng)
    if height == HEIGHT:
        if edge == 2:
            _rooms(wall, rng)
        elif edge == 0:
            # Projecting stair end, with wide landings and a narrow return.
            for y in range(6, HEIGHT-8, STOREY):
                wall.fill("#a6afad", (4, y, width-8, 9))
                wall.fill(INK, (5, y+1, width-10, 7))
                for x in range(6, width-6, 5):
                    wall.fill("#829c9c", (x, y+2, 4, 6))
                    wall.fill(IVORY, (x, y+1, 1, 7))
                wall.fill(IVORY, (4, y+9, width-8, 1))
        elif edge >= 8:
            wall.fill("#abb5bb", special_flags=pygame.BLEND_RGB_MULT)
    elif edge == 0:
        _entrance(wall, feet)
    elif edge in (16, 18):
        _lounge(wall, 2 if edge == 16 else 4, rng)
    elif edge in (12, 13, 17):
        wall.fill("#bfc8d0", special_flags=pygame.BLEND_RGB_MULT)
    else:
        wall.fill("#d2dadd", special_flags=pygame.BLEND_RGB_MULT)
    return wall


def _roof(mask, ring, lounge, rng):
    """Flat roof and service housings interpreted in the campus roof palette."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#909b9c" if lounge else "#8194a2")
    start, end = (ring[11], ring[10]) if lounge else (ring[6], ring[5])
    along = (end-start).normalize()
    across = along.rotate(90)

    def point(u, v, z=0):
        p = start + u*along + v*across
        return round(p.x), round(p.y-z)

    def panel(color, u, v, w, d, z=0):
        corners = [point(u, v, z), point(u+w, v, z),
                   point(u+w, v+d, z), point(u, v+d, z)]
        pygame.draw.polygon(roof, color, corners)
        return corners

    def housing(u, v, w, d, z):
        panel("#566574", u+4, v+3, w+2, d+1)
        base = panel(TILE, u, v, w, d)
        lid = panel("#a5b4b6", u, v, w, d, z)
        for i, color in ((0, "#9ba7a9"), (2, TILE)):
            pygame.draw.polygon(roof, color, [base[i], base[3], lid[3], lid[i]])
        pygame.draw.lines(roof, IVORY, True, lid)
        if w >= 15:
            panel("#7c8d92", u+2, v+2, w-4, d-4, z)
            panel("#96a6a8", u+3, v+3, w-6, d-6, z)
        else:
            for i in (2, 4, 6):
                pygame.draw.line(roof, "#5c737b", point(u+1, v+i, z), point(u+w-1, v+i, z))
        for x in range(u+3, u+w-3, 5):
            pygame.draw.line(roof, "#617278", point(x, v+d, 3), point(x+2, v+d, 3), 2)

    for v in range(0, 146, 12):
        pygame.draw.line(roof, "#73858f", point(-22, v), point(250, v))
    for u in range(0, 250, 24):
        pygame.draw.line(roof, "#788c94", point(u, -5), point(u, 140))
    for _ in range(mask.count()//24):
        x, y = rng.randrange(roof.get_width()), rng.randrange(roof.get_height())
        roof.fill(rng.choice(("#a2afb0", "#738693")), (x, y, 2, 1))
    if lounge:
        for v, color in ((36, "#62737b"), (35, "#bfcbc7")):
            pygame.draw.lines(roof, color, False, [point(30, v), point(109, v),
                                                    point(109, v+10), point(148, v+10)])
        housing(14, 19, 26, 18, 9)
        housing(141, 39, 15, 10, 5)
        # Slats above the stair continue the dark screen at the entrance.
        panel("#5c6060", 98, 117, 30, 15)
        for x in range(98, 129, 3):
            pygame.draw.line(roof, "#483637", point(x, 116), point(x, 132), 2)
    else:
        # Represent the green translucent drying gallery along the uphill side.
        panel("#537e79", 5, 3, 231, 11)
        for u in range(6, 235, 10):
            panel(rng.choice(("#88bcae", "#98c7b5", "#80b4a8")), u, 4, 8, 8)
        pygame.draw.line(roof, "#c1dacc", point(5, 8), point(236, 8))
        for v, color in ((39, "#546575"), (38, "#b8c2c4")):
            pygame.draw.line(roof, color, point(16, v), point(215, v))
        housing(1, 35, 25, 25, 10)
        housing(207, 25, 20, 19, 8)
        for u in (68, 80, 157, 169):
            housing(u, 33, 8, 8, 4)
    # A pale tiled parapet with a narrow inner shadow follows every notch.
    inside = mask
    for color in (IVORY, TILE, "#556574", "#657681"):
        inner = inside.copy()
        for shift in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            inner = inner.overlap_mask(inside, shift)
        rim = inside.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        inside = inner
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return roof


def _outline(rings, lounge):
    """Register both facades from their southern tip, independent of path winding."""
    if len(rings) != 1 or len(rings[0]) != (19 if lounge else 25):
        return None
    ring = rings[0]
    start = max(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:] + ring[:start]
    if ring[1].x < ring[0].x:
        ring = ring[:1] + ring[:0:-1]
    # Check the door, round-window bays and long slopes before using their indices.
    anchors = ({0: (156, 144), 1: (188, 133), 8: (206, 0), 12: (1, 67),
                16: (42, 103), 17: (74, 88), 18: (88, 118)} if lounge else
               {0: (36, 205), 1: (74, 182), 2: (68, 170), 3: (244, 62),
                5: (209, 1), 6: (2, 130), 8: (0, 150)})
    if any(ring[i].distance_to(p) > 2 for i, p in anchors.items()):
        return None
    return ring


def shi_dorm_props(shape, rings, mask):
    lounge = shape.name == "實齋交誼廳"
    ring = _outline(rings, lounge)
    if not ring:
        return []
    height = LOUNGE_HEIGHT if lounge else HEIGHT
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    # Keep the smooth diagonal window courses, but take the actual foot of
    # every column from the rasterized map. Several recesses have two or
    # three south-facing walls at the same X.
    columns = [[] for _ in range(mask.get_size()[0])]
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(a.x), round(b.x)
        width = x1-x0
        if width <= 0:
            continue
        feet = [round(a.y+(b.y-a.y)*(i+.5)/width) for i in range(width)]
        wall = _facade(edge, feet, height, rng)
        # Include a margin for the map's nearest-neighbour enlargement.
        for x in range(max(0, x0-ART_SCALE), min(len(columns), x1+ART_SCALE)):
            i = min(width-1, max(0, x-x0))
            columns[x].append((feet[i], abs(x-x0-i), wall, i))

    front = mask.copy()
    front.erase(mask, (0, -1))
    for run in front.get_bounding_rects():
        foot = run.bottom
        strip = pygame.Surface((run.width, height), pygame.SRCALPHA)
        for x in range(run.left, run.right):
            if not columns[x]:
                return []
            y, _, wall, i = min(columns[x], key=lambda c: abs(c[0]-foot) + 3*c[1])
            dx = x-run.left
            trim = 0 if y > foot else height-1
            strip.fill(wall.get_at((i, trim)), (dx, 0, 1, height))
            strip.blit(wall, (dx, y-foot), (i, 0, 1, height))
        # A recessed wall must never paint through the projecting wing.
        visible = pygame.Mask(strip.get_size(), fill=True)
        visible.erase(mask, (-run.left, -foot))
        if visible.count():
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, run.left, foot-height, foot, "building-wall")

    roof = _roof(mask, ring, lounge, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom, "building-roof")
    return props
