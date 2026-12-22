"""義齋, after the Housing Office's exterior and entrance photos.

https://sthousing.site.nthu.edu.tw/p/404-1254-13635.php?Lang=zh-tw

The camera looks at the long north facade. Its west end is the projecting
service-centre block: a three-storey curved glass bay over the blue windows of
the 1st Dormitory Service Center, open square frames at the corner and the
name in gold characters. The east end is a rounded, windowless stair tower
beside a recessed entrance under a glass canopy.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 16
PARAPET = 4
HEIGHT = PARAPET + 5*STOREY + 2
SERVICE = PARAPET + 3*STOREY     # Top of the service-centre ground floor.
BASE = SERVICE + 20              # Top of the white base and stone footing.
WHITE = "#eff0e8"
IVORY = "#fbfbf3"
SHADE = "#c9cec8"
FRAME = "#735a48"
BLUE = "#2f5fae"
GOLD = "#f0c95e"
SIGN = "#f1d23b"
RED = "#b8333a"
GLASS = ("#41596a", "#5a7483", "#8ea2ab", "#c5ccc4", "#6b7f78", "#4a6274")

# Map edges, numbered from the southernmost corner of the east stair tower.
TOWER_EAST, TOWER_NORTH = 30, 0
END, END_NORTH = 28, 29
ENTRANCE, NOTCH = 2, 3
WING, BLOCK = 4, 5
CYLINDER = (7, 8)


def _shade(wall, color):
    wall.fill(color, special_flags=pygame.BLEND_RGB_MULT)


def _painted(width, height, rng):
    """Painted render, a coping under the railing and a little weathering."""
    wall = pygame.Surface((width, height))
    wall.fill(WHITE)
    for _ in range(width*height//14):
        x, y = rng.randrange(width), rng.randrange(PARAPET, height)
        wall.set_at((x, y), rng.choice(("#e4e6de", "#f6f6ee", "#dcdfd8")))
    # Grey run-off stains under sills, as on the north and south facades.
    for _ in range(width//9):
        x, y = rng.randrange(width), rng.randrange(PARAPET+4, height-6)
        wall.fill(rng.choice(("#d6d9d2", "#cdd1ca")), (x, y, 1, rng.randrange(2, 6)))
    wall.fill(IVORY, (0, 0, width, 1))
    wall.fill("#e7e9e2", (0, 1, width, 2))
    wall.fill(SHADE, (0, PARAPET-1, width, 1))
    wall.fill("#a4aaa5", (0, height-2, width, 1))
    wall.fill("#7c837f", (0, height-1, width, 1))
    return wall


def _window(wall, x, y, width, height, rng):
    """Brown aluminium frame, sliding panes and the odd drawn curtain."""
    wall.fill(FRAME, (x, y, width, height))
    wall.fill(rng.choice(GLASS), (x+1, y+1, width-2, height-2))
    if rng.randrange(3):
        wall.fill(rng.choice(GLASS), (x+1, y+1, (width-2)//2, height-2))
    if width >= 5:
        wall.fill(FRAME, (x+width//2, y+1, 1, height-2))
    if height >= 7:
        wall.fill(FRAME, (x+1, y+height//3, width-2, 1))
    wall.set_at((x+1, y+1), "#a9bdc3")
    wall.fill("#d4d8d1", (x-1, y+height, width+2, 1))


def _condenser(wall, x, y, width=5):
    """A wall-hung air-conditioner: a white box over its bracket shadow."""
    wall.fill("#f9f9f4", (x, y, width, 3))
    wall.fill("#d3d7d1", (x+width-1, y, 1, 3))
    wall.set_at((x+width-2, y+1), "#7b8582")
    wall.fill("#7f8985", (x, y+3, width, 1))
    wall.fill("#c3c8c2", (x+1, y+4, width-1, 1))


def _rooms(wall, rng, bays, floors=range(5), door=False):
    """Alternate a wide room window with a tall one beside a small one."""
    width = wall.get_width()
    for floor in floors:
        top = PARAPET + floor*STOREY
        for bay in range(bays):
            left, right = round(width*bay/bays), round(width*(bay+1)/bays)
            if door and floor == 4 and bay == bays-1:
                _door(wall, left, right-left)
                continue
            if bay % 2 == 0:
                # Wide sliding window with its condenser underneath.
                _window(wall, left+1, top+3, 7, 7, rng)
                if rng.randrange(6):
                    _condenser(wall, left+3, top+11)
            else:
                _window(wall, left+1, top+2, 3, 10, rng)
                _window(wall, left+5, top+3, 4, 4, rng)
                if rng.randrange(6):
                    _condenser(wall, left+5, top+9, 4)


def _door(wall, x, width):
    """Glass doors under a thin glass canopy, as at both entrances."""
    bottom = HEIGHT-2
    wall.fill("#b7bebb", (x+1, bottom-11, width-2, 11))
    wall.fill("#26343d", (x+2, bottom-10, width-4, 10))
    wall.fill("#6f8a94", (x+3, bottom-9, 1, 7))
    wall.fill("#9aa5a3", (x+width//2, bottom-10, 1, 10))
    wall.fill("#4f6065", (x, bottom-14, width, 1))
    wall.fill("#a9c6c0", (x, bottom-16, width, 2))
    wall.fill("#dbeee8", (x, bottom-16, width, 1))


def _pipe(wall, x):
    wall.fill("#c1c6c1", (x, PARAPET, 1, HEIGHT-PARAPET-2))
    wall.fill("#9da39f", (x+1, PARAPET, 1, HEIGHT-PARAPET-2))


def _footing(wall, top, rng):
    """Rubble retaining wall under the service block, beside the road."""
    width = wall.get_width()
    wall.fill("#8f948d", (0, top, width, HEIGHT-top))
    for y in range(top, HEIGHT, 2):
        for x in range(-(y % 4), width, 4):
            wall.fill(rng.choice(("#a5a89f", "#7d827c", "#b2b4aa", "#969a92")), (x, y, 3, 1))


def _cylinder(width, start, total, rng):
    """Curved ribbon glazing between deep white slabs, over the blue lobby."""
    wall = _painted(width, HEIGHT, rng)
    for floor in range(3):
        top = PARAPET + floor*STOREY
        wall.fill(IVORY, (0, top, width, 5))
        wall.fill("#aab3b4", (0, top+5, width, 1))
        wall.fill("#30475a", (0, top+6, width, 9))
        for x in range(width):
            col = start + x
            if col % 3 == 0:
                wall.fill("#1d2a33", (x, top+6, 1, 9))
            else:
                curtain = ("#d9e1e5", "#b3c4d0", "#e8ece6", "#9db2c4")[(col//3 + floor) % 4]
                wall.fill(curtain, (x, top+7, 1, 4 + (col+floor) % 3))
        wall.fill("#dfe3dc", (0, top+15, width, 1))
    wall.fill("#7f8a8e", (0, SERVICE, width, 2))
    _lobby(wall, 0, width, start)
    _footing(wall, HEIGHT-6, rng)
    # Light the bay as a drum: brightest where it turns towards the camera.
    for x in range(width):
        t = (start + x + .5) / total
        light = .80 + .22*math.sin(math.pi*min(1, t*1.3))
        tint = tuple(min(255, round(255*light)) for _ in range(3))
        column = wall.subsurface((x, 0, 1, HEIGHT))
        column.fill(tint, special_flags=pygame.BLEND_RGB_MULT)
    # Placard of the 1st Dormitory Service Center under the bay.
    for x in range(width):
        col = start + x
        if 3 <= col <= 11:
            wall.fill(SIGN if 3 < col < 11 else "#8b7a2b", (x, BASE-3, 1, 6))
            if 4 < col < 10:
                wall.set_at((x, BASE-1), "#5c4b1d")
                wall.set_at((x, BASE+1), "#5c4b1d" if col % 2 else SIGN)
    if start == 0:
        # The drum stands proud of the block's flat face.
        wall.subsurface((0, 0, 1, HEIGHT)).fill("#b2babd", special_flags=pygame.BLEND_RGB_MULT)
    return wall


def _lobby(wall, x0, x1, start=0):
    """Blue tinted panes in brown frames: the service centre's ground floor."""
    top = SERVICE + 3
    wall.fill(FRAME, (x0, top, x1-x0, 14))
    wall.fill(BLUE, (x0, top+1, x1-x0, 12))
    for x in range(x0, x1):
        if (start + x) % 4 == 0:
            wall.fill(FRAME, (x, top, 1, 14))
        elif (start + x) % 4 == 1:
            wall.fill("#4d7cc4", (x, top+2, 1, 4))
    wall.fill(FRAME, (x0, top+5, x1-x0, 1))
    wall.fill("#d4d8d1", (x0, top+14, x1-x0, 1))


# The two gilt characters 義齋, read top to bottom beside the curved bay.
_NAME = (
    "..#...#..",
    "#########",
    "....#....",
    ".#######.",
    "....#....",
    "#########",
    "..#.#.##.",
    "####.#...",
    "..#..#.#.",
    ".##.#.#..",
    "#.#....##",
    ".........",
    ".........",
    "....#....",
    "#########",
    "..#...#..",
    "...###...",
    ".##...##.",
    "#.#####.#",
    "..#...#..",
    ".#######.",
    "..#.#.#..",
    ".#..#..#.",
    "#..##...#",
)


def _block(wall, feet, rng):
    """East face of the service block: open corner frames over the blue lobby."""
    width = wall.get_width()
    for floor in range(3):
        top = PARAPET + floor*STOREY
        wall.fill("#e3e6df", (0, top+15, width, 1))
    _lobby(wall, 2, width-11)
    _footing(wall, HEIGHT-6, rng)
    # Open square frames at the corner show the sky through the slab ends.
    for top in [PARAPET + f*STOREY for f in range(3)] + [SERVICE+1]:
        x = width-9
        wall.fill("#5e6c76", (x, top+2, 7, 12))
        wall.fill("#8193a0", (x+2, top+5, 5, 9))
        wall.fill("#b3c7d2", (x+3, top+6, 4, 8))
        wall.fill("#d3e0e5", (x+5, top+9, 2, 5))
        wall.fill(IVORY, (x-1, top+1, 9, 1))
        wall.fill(IVORY, (x-1, top+2, 1, 12))


def _name(wall, feet):
    """Gilt characters, kept level on screen as they are on the real wall."""
    for x in range(9):
        col = 9 + x
        if col >= len(feet):
            break
        top = 14 + feet[9] - feet[col]
        for y, row in enumerate(_NAME):
            if row[x] == "#":
                wall.set_at((col+1, top+y+1), "#857446")
                wall.set_at((col, top+y), GOLD)


def _tower(wall, left, right):
    """A smooth, windowless drum: shade each column by how far it turns."""
    width = wall.get_width()
    for x in range(width):
        t = x/max(1, width-1)
        amount = left + (right-left)*t**.7
        tint = tuple(max(0, min(255, round(255*amount))) for _ in range(3))
        wall.subsurface((x, 0, 1, HEIGHT)).fill(tint, special_flags=pygame.BLEND_RGB_MULT)


def _facade(edge, feet, rng, offset=0):
    width = len(feet)
    if edge in CYLINDER:
        return _cylinder(width, offset, 15, rng)
    wall = _painted(width, HEIGHT, rng)
    if edge == WING:
        _rooms(wall, rng, 14, door=True)
        for bay in (4, 9):
            _pipe(wall, round(width*bay/14)-1)
    elif edge == BLOCK:
        _block(wall, feet, rng)
        _shade(wall, "#dce2e6")
        _name(wall, feet)
    elif edge == ENTRANCE:
        _rooms(wall, rng, 1, floors=range(4))
        _door(wall, 0, width)
    elif edge == END_NORTH:
        _rooms(wall, rng, 1)
    elif edge == TOWER_NORTH:
        _tower(wall, 1.0, .9)
    elif edge == TOWER_EAST:
        # A red standpipe runs along the drum, then drops to the hydrant.
        for x in range(1, width-6):
            wall.set_at((x, HEIGHT-24), RED)
            wall.set_at((x, HEIGHT-23), "#7d2228")
        for step in range(7):
            wall.fill(RED, (width-6+step//2, HEIGHT-24+step, 1, 2))
        wall.fill(RED, (width-3, HEIGHT-17, 1, 10))
        wall.fill("#7d2228", (width-4, HEIGHT-9, 3, 2))
        _tower(wall, .68, .93)
    elif edge == END:
        _pipe(wall, 3)
        for floor in range(5):
            top = PARAPET + floor*STOREY
            _window(wall, width-10, top+4, 6, 4, rng)
        _shade(wall, "#d3d9de")
    elif edge == NOTCH:
        _shade(wall, "#c3cbd1")
    else:
        _shade(wall, "#b9c2c8")
    return wall


def _roof(mask, ring, rng):
    """Flat roof behind a railing, with the bay's half-round top at the west."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#8e9ca7")
    start, end = ring[WING], ring[WING+1]
    along = (end-start).normalize()
    across = along.rotate(-90)

    def point(u, v, z=0):
        p = start + u*along + v*across
        return round(p.x), round(p.y-z)

    def panel(color, u, v, w, d, z=0):
        corners = [point(u, v, z), point(u+w, v, z),
                   point(u+w, v+d, z), point(u, v+d, z)]
        pygame.draw.polygon(roof, color, corners)
        return corners

    def housing(u, v, w, d, z):
        panel("#5d6b77", u+3, v-2, w+2, d)
        base = panel("#dfe1da", u, v, w, d)
        lid = panel("#b9c3c5", u, v, w, d, z)
        for i, color in ((0, "#c3c8c2"), (2, "#e7e8e0")):
            pygame.draw.polygon(roof, color, [base[i], base[3], lid[3], lid[i]])
        pygame.draw.lines(roof, IVORY, True, lid)

    for v in range(-30, 80, 10):
        pygame.draw.line(roof, "#7f8e99", point(-60, v), point(240, v))
    for u in range(-60, 240, 14):
        pygame.draw.line(roof, "#84939e", point(u, -30), point(u, 80))
    for _ in range(mask.count()//22):
        x, y = rng.randrange(roof.get_width()), rng.randrange(roof.get_height())
        roof.fill(rng.choice(("#9eabb3", "#7c8b96", "#a3aeb2")), (x, y, 2, 1))
    # Stair and water-tank housings along the spine of the wing.
    housing(8, 24, 14, 12, 8)
    housing(108, 26, 12, 10, 7)
    for u in (40, 60, 80):
        housing(u, 30, 4, 4, 3)
    # The service block keeps two stainless tanks behind its railing.
    for u, v in ((176, 14), (184, 22)):
        housing(u, v, 6, 6, 6)
    # Half-round roof slab of the curved glass bay.
    drum = [ring[i] for i in range(CYLINDER[0], CYLINDER[0]+4)]
    pygame.draw.polygon(roof, "#a9b5ba", drum)
    pygame.draw.lines(roof, IVORY, False, drum, 2)
    # Pale coping, a steel railing on posts and its shadow follow every notch.
    inside = mask
    for depth, color in enumerate((IVORY, "#d8dcd5", None, "#e4eae9", "#5f6f7b")):
        inner = inside.copy()
        for shift in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            inner = inner.overlap_mask(inside, shift)
        rim = inside.copy()
        rim.erase(inner, (0, 0))
        if color:
            rim.to_surface(roof, setcolor=color, unsetcolor=None)
        else:
            for x, y in rim.outline():
                roof.set_at((x, y), "#7e8b93" if (x+y) % 3 else "#d3d9d8")
        inside = inner
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return roof


def _outline(rings):
    """Register the facades from the stair tower's tip, whatever the path winding."""
    if len(rings) != 1 or len(rings[0]) != 31:
        return None
    ring = rings[0]
    start = max(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:] + ring[:start]
    if ring[1].x < ring[0].x:
        ring = ring[:1] + ring[:0:-1]
    # The stair tower, both ends of the long facade, the drum and the far end.
    anchors = {0: (48, 189), 2: (52, 171), WING: (67, 169), BLOCK: (197, 61),
               6: (227, 95), CYLINDER[0]: (227, 80), 9: (242, 59),
               19: (178, 2), 28: (1, 146)}
    if any(ring[i].distance_to(p) > 2 for i, p in anchors.items()):
        return None
    return ring


def yi_dorm_props(shape, rings, mask):
    ring = _outline(rings)
    if not ring:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    # Every south-facing column takes its foot from the rasterized map and its
    # texture from the facade edge whose ground line passes closest to it.
    columns = [[] for _ in range(mask.get_size()[0])]
    drum = 0
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(a.x), round(b.x)
        width = x1-x0
        if width <= 0:
            continue
        feet = [round(a.y+(b.y-a.y)*(i+.5)/width) for i in range(width)]
        wall = _facade(edge, feet, rng, drum)
        if edge in CYLINDER:
            drum += width
        for x in range(max(0, x0-ART_SCALE), min(len(columns), x1+ART_SCALE)):
            i = min(width-1, max(0, x-x0))
            columns[x].append((feet[i], abs(x-x0-i), wall, i))

    front = mask.copy()
    front.erase(mask, (0, -1))
    for run in front.get_bounding_rects():
        foot = run.bottom
        strip = pygame.Surface((run.width, HEIGHT), pygame.SRCALPHA)
        for x in range(run.left, run.right):
            if not columns[x]:
                return []
            y, _, wall, i = min(columns[x], key=lambda c: abs(c[0]-foot) + 3*c[1])
            dx = x-run.left
            trim = 0 if y > foot else HEIGHT-1
            strip.fill(wall.get_at((i, trim)), (dx, 0, 1, HEIGHT))
            strip.blit(wall, (dx, y-foot), (i, 0, 1, HEIGHT))
        # A recessed wall must never paint through a projecting wing.
        visible = pygame.Mask(strip.get_size(), fill=True)
        visible.erase(mask, (-run.left, -foot))
        if visible.count():
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, run.left, foot-HEIGHT, foot, "building-wall")

    roof = _roof(mask, ring, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")
    return props
