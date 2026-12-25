"""平齋: three storeys of grey-white tile, deep fins and a maroon stair cage.

NTHU Student Housing exterior photos IMG_0167 (平齋) and IMG_0199 (the
courtyard shared with 明齋):
https://sthousing.site.nthu.edu.tw/p/404-1254-13735.php?Lang=zh-tw

Small grey-white tiles in running bond under a soldier-course parapet with a
projecting ledge, and a steel tube railing round the flat roof. The long
faces are cut into bays by deep piers; each room's window sits in its bay
with an air conditioner hung beneath it, and the condensers of the ground
floor stand in a row along the foot of the wall. On the end facing the
parking, an outside stair zig-zags up behind a cage of maroon bars that
stops a little above the third floor; 平 above 齋 in silver metal characters
reads down the tile above it.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 14
FLOORS = 3
PARAPET = 6
PLINTH = 2
HEIGHT = PARAPET + FLOORS*STOREY + PLINTH
BAY = 10.7            # Texture columns per room bay on the long face.
FIN = 3               # Texture columns of each pier between the bays.
RAIL = 5              # Height of the roof railing above the parapet.
PAD = RAIL+2          # Roof rows kept above the footprint for the railing.

TILE = "#d6d7d1"
TILE_LIGHT = "#e6e7e1"
TILE_DIM = "#c3c4be"
GROUT = "#c8c9c3"
STAIN = "#a9aaa3"
RECESS = "#aeafa9"
RECESS_GROUT = "#a6a7a1"
RECESS_DARK = "#93948e"
FIN_FRONT = "#e4e5df"
FIN_SIDE = "#a6a7a1"
LEDGE = "#eeeee8"
LEDGE_SHADOW = "#8e8f89"
PLINTH_COLOR = "#9a988e"
PLINTH_DARK = "#6f6d65"
FRAME = "#dfe3e1"
GLASS = "#3e4b52"
GLASS_DARK = "#2b3439"
GLASS_LIGHT = "#8ea4ab"
CURTAINS = ("#d6cdb4", "#9fb5bf", "#e2ddcf", "#8c9c8b", "#c1ac8f", "#b9958c", "#6f8796")
AC = "#f1f1ec"
AC_SHADE = "#a4a59f"
FAN = "#767b7c"
BRACKET = "#6a6f70"
PIPE = "#8d9394"
GRILLE = "#5c6367"
DOOR = "#4a4f50"
CAGE = "#7d2f36"
CAGE_LIGHT = "#a54a51"
CAGE_DARK = "#55202a"
STEP = "#f0eee6"
STEP_EDGE = "#a3a097"
STRINGER = "#7f7d76"
LETTER = "#f2f4f2"
LETTER_SHADOW = "#5a5f61"
CONCRETE = "#afb0a9"
STEEL = "#8d9597"
STEEL_LIGHT = "#c9cfd0"
STEEL_DARK = "#596164"
TANK = "#d9dddb"
TANK_DARK = "#8f9594"

# 平 drawn for nine pixels; 齋 as hand-cleaned for 新齋, ten pixels square.
_GLYPHS = (
    (".#######.",
     "....#....",
     ".#..#..#.",
     "..#.#.#..",
     "....#....",
     "#########",
     "....#....",
     "....#....",
     "....#....",
     "....#...."),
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

# The traced outline: a long slab whose courtyard face is a gentle curve of
# 53 segments. Wound so south faces run left to right, it starts at the west
# corner of the end wall that faces the parking.
CORNERS = 56
ANCHOR = (1.5, 131.0)
_LANDMARKS = {0: (1.5, 131.0), 1: (33.0, 169.0), 29: (68.7, 138.1),
              54: (194.5, 34.5), 55: (162.0, 1.0)}
END = 0               # West -> south corner: the stair end.
LONG = range(1, 54)   # South corner -> east corner along the courtyard.

# The stair cage in end-wall units (u along the wall, d out from it, z up).
CAGE_DEPTH = 10
CAGE_TOP = PLINTH + 2*STOREY + 4
CAGE_PITCH = 4
LANDING = 9           # Length of each end landing along the wall.
NAME_AT = 22          # The characters' centre along the end wall.


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _floor_top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return PARAPET + (FLOORS-1-floor)*STOREY


def _face_tone(a, b):
    normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    return 1-.06*max(0, normal.x)-.14*max(0, -normal.x)


def _tiles(image, x0, x1, tone, rng):
    """Small tiles in running bond, the ledged parapet and a stone plinth."""
    width = x1-x0
    image.fill(_tone(TILE, tone), (x0, 0, width, HEIGHT))
    for y in range(PARAPET+1, HEIGHT-PLINTH, 2):
        image.fill(_tone(GROUT, tone), (x0, y, width, 1))
        for x in range(x0+(y//2) % 2*2, x1, 4):
            image.set_at((x, y+1 if y+1 < HEIGHT-PLINTH else y), _tone(GROUT, tone))
    for _ in range(width*HEIGHT//18):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET, HEIGHT-PLINTH)
        image.set_at((x, y), _tone(rng.choice((TILE_LIGHT, TILE_DIM)), tone))
    # Soldier course: upright tiles between the coping and the ledge.
    image.fill(_tone(TILE_LIGHT, tone), (x0, 0, width, PARAPET-2))
    for x in range(x0, x1, 2):
        image.fill(_tone(GROUT, tone), (x, 1, 1, PARAPET-3))
    image.fill(_tone(LEDGE, tone), (x0, 0, width, 1))
    image.fill(_tone(LEDGE, tone), (x0, PARAPET-2, width, 1))
    image.fill(_tone(LEDGE_SHADOW, tone), (x0, PARAPET-1, width, 1))
    # Dark run-off below the ledge, as in the photographs.
    for _ in range(max(1, width//5)):
        x = rng.randrange(x0, x1)
        image.fill(_tone(STAIN, tone), (x, PARAPET, 1, rng.randint(1, 4)))
    image.fill(_tone(PLINTH_COLOR, tone), (x0, HEIGHT-PLINTH, width, PLINTH))
    image.fill(_tone(PLINTH_DARK, tone), (x0, HEIGHT-1, width, 1))


def _window(image, x, width, top, tone, rng):
    """Sliding glass with curtains above a pale sill; ``top`` is its head."""
    image.fill(_tone(GLASS, tone), (x, top, width, 6))
    image.fill(_tone(GLASS_DARK, tone), (x, top, width, 1))
    image.fill(_tone(FRAME, tone), (x+width//2, top+1, 1, 5))
    for _ in range(rng.randint(0, 2)):
        c = rng.randrange(x, x+width)
        if c != x+width//2:
            image.fill(_tone(rng.choice(CURTAINS), tone), (c, top+2, 1, 4))
    image.set_at((x, top+1), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(FRAME, tone), (x, top+6, width, 1))


def _hung_ac(image, x, top, tone):
    """An outdoor unit on a steel bracket, three rows under the window sill."""
    image.fill(_tone(AC, tone), (x, top, 4, 3))
    image.fill(_tone(FAN, tone), (x+1, top, 2, 2))
    image.set_at((x+1, top), _tone(AC_SHADE, tone))
    image.fill(_tone(BRACKET, tone), (x, top+3, 4, 1))


def _condenser(image, x, tone):
    """A ground-floor condenser standing on the paving at the wall's foot."""
    top = HEIGHT-5
    image.fill(_tone(AC, tone), (x, top, 5, 4))
    image.fill(_tone(FAN, tone), (x+1, top+1, 3, 2))
    image.set_at((x+2, top+1), _tone(AC_SHADE, tone))
    image.fill(_tone(AC_SHADE, tone), (x, top+3, 5, 1))
    image.fill(_tone(PLINTH_DARK, tone), (x, HEIGHT-1, 5, 1))


def _long_face(width, tone, rng):
    """Room bays between deep piers, one window and air conditioner a floor."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(image, 0, width, tone, rng)
    bays = max(1, round(width/BAY))
    edges = [k*width//bays for k in range(bays+1)]
    body = HEIGHT-PLINTH-PARAPET
    for k in range(bays):
        x0, x1 = edges[k]+FIN, edges[k+1]
        span = x1-x0
        # The recess between two piers lies in the piers' shade; its tile
        # courses are only hinted at.
        image.fill(_tone(RECESS, tone), (x0, PARAPET, span, body))
        image.fill(_tone(RECESS_DARK, tone), (x0, PARAPET, span, 1))
        image.fill(_tone(RECESS_DARK, tone), (x0, PARAPET, 1, body))
        for y in range(PARAPET+3, HEIGHT-PLINTH, 4):
            image.fill(_tone(RECESS_GROUT, tone), (x0+1, y, span-1, 1))
        if span < 6:
            continue
        glass = min(span-2, 5)
        wx = x0+(span-glass+1)//2
        ac_left = rng.random() < .5
        for floor in range(FLOORS):
            top = _floor_top(floor)
            _window(image, wx, glass, top+2, tone, rng)
            if floor and rng.random() < .92:
                _hung_ac(image, x0+1 if ac_left else x1-4, top+10, tone)
        if rng.random() < .85:
            _condenser(image, x0+rng.randrange(max(1, span-4)), tone)
    # The piers: a shaded flank and a lit face from the ground to the ledge.
    for k, x in enumerate(edges):
        x = min(width-FIN, x)
        image.fill(_tone(FIN_SIDE, tone), (x, PARAPET, 1, body))
        image.fill(_tone(FIN_FRONT, tone), (x+1, PARAPET, FIN-1, body))
        image.fill(_tone(TILE_LIGHT, tone), (x+FIN-1, PARAPET, 1, body))
        if k % 4 == 2:  # A rain-water pipe down every fourth pier.
            image.fill(_tone(PIPE, tone), (x+FIN, PARAPET, 1, body))
            image.fill(_tone(STEEL_LIGHT, tone), (x+FIN, PARAPET, 1, 1))
    return image


def _end_face(width, tone, rng):
    """The stair end: plain tile with a door onto each landing."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(image, 0, width, tone, rng)
    door = max(0, width-6)
    for floor in range(FLOORS):
        bottom = HEIGHT-PLINTH-floor*STOREY
        image.fill(_tone(FRAME, tone), (door, bottom-10, 4, 10))
        image.fill(_tone(DOOR, tone), (door+1, bottom-9, 2, 9))
        for y in range(bottom-8, bottom, 2):
            image.set_at((door+1, y), _tone(GRILLE, tone))
    return image


def _canonical(rings):
    """Wind the outline so south faces run left to right and start it at the
    west corner; None if the traced footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != CORNERS:
        return None
    ring = list(rings[0])
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) > 0:
        ring.reverse()
    start = min(range(len(ring)), key=lambda i: ring[i].distance_squared_to(ANCHOR))
    ring = ring[start:]+ring[:start]
    if any(ring[i].distance_to(p) > 2 for i, p in _LANDMARKS.items()):
        return None
    return ring


def _letters():
    """平 above 齋, upright silver characters with a shadow on the tile."""
    image = pygame.Surface((11, 24), pygame.SRCALPHA)
    for shadow, color in ((1, LETTER_SHADOW), (0, LETTER)):
        for g, glyph in enumerate(_GLYPHS):
            left = (10-len(glyph[0]))//2
            for y, row in enumerate(glyph):
                for x, bit in enumerate(row):
                    if bit == "#":
                        image.set_at((left+x+shadow, g*13+y+shadow), color)
    return image


def _cage(a, b):
    """The outside stair and its cage of bars against the end wall.

    Returns (image, topleft, ground) in outline coordinates, where ground is
    the cage's footprint on the paving for depth sorting."""
    length = a.distance_to(b)
    along = (b-a)/length
    out = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    low = pygame.Vector2(min(a.x, b.x, a.x+out.x*CAGE_DEPTH), min(a.y, b.y)-CAGE_TOP)
    offset = pygame.Vector2(math.floor(low.x)-2, math.floor(low.y)-2)
    image = pygame.Surface((math.ceil(abs(b.x-a.x)+CAGE_DEPTH)+6,
                            math.ceil(abs(b.y-a.y)+CAGE_DEPTH+CAGE_TOP)+6), pygame.SRCALPHA)

    def point(u, d, z):
        p = a+along*u+out*d
        return (p.x-offset.x, p.y-z-offset.y)

    def panel(color, *corners):
        pygame.draw.polygon(image, color, [point(*c) for c in corners])

    def line(color, start, end, width=1):
        pygame.draw.line(image, color, point(*start), point(*end), width)

    u0, u1 = 1, length-1
    half = CAGE_DEPTH/2
    # Bars on the far side, seen through the stair.
    for d in range(0, CAGE_DEPTH+1, 3):
        line(CAGE_DARK, (u0, d, 0), (u0, d, CAGE_TOP))
    line(CAGE_DARK, (u0, 0, CAGE_TOP), (u0, CAGE_DEPTH, CAGE_TOP))

    def landing(start, end, z):
        panel(STRINGER, (start, 0, z-2), (end, 0, z-2), (end, CAGE_DEPTH, z-2), (start, CAGE_DEPTH, z-2))
        panel(STEP, (start, 0, z), (end, 0, z), (end, CAGE_DEPTH, z), (start, CAGE_DEPTH, z))
        line(STEP_EDGE, (start, CAGE_DEPTH, z), (end, CAGE_DEPTH, z))

    def flight(start, end, z0, z1, d0, d1):
        """Steps rising from u=start to u=end between two depths."""
        panel(STRINGER, (start, d1, z0-2), (end, d1, z1-2), (end, d1, z1), (start, d1, z0))
        panel(STEP, (start, d0, z0), (end, d0, z1), (end, d1, z1), (start, d1, z0))
        steps = 7
        for i in range(1, steps):
            u = start+(end-start)*i/steps
            z = z0+(z1-z0)*i/steps
            line(STEP_EDGE, (u, d0, z), (u, d1, z))
        # A maroon handrail on posts along the open side.
        line(CAGE, (start, d1, z0+5), (end, d1, z1+5))
        for i in range(0, steps+1, 2):
            u = start+(end-start)*i/steps
            z = z0+(z1-z0)*i/steps
            line(CAGE_DARK, (u, d1, z), (u, d1, z+5))

    west, east = u0+LANDING, u1-LANDING
    level = [PLINTH+i*STOREY//2 for i in range(5)]
    # Two flights a storey: up the wall side to the west landing, then back
    # along the cage to the door landing at the south corner.
    flight(east, west, PLINTH, level[1], 0, half)
    landing(u0, west, level[1])
    flight(west, east, level[1], level[2], half, CAGE_DEPTH)
    landing(east, u1, level[2])
    flight(east, west, level[2], level[3], 0, half)
    landing(u0, west, level[3])
    flight(west, east, level[3], level[4], half, CAGE_DEPTH)
    landing(east, u1, level[4])
    # Kerb, then the bars of the front and the near side.
    panel(PLINTH_COLOR, (u0, CAGE_DEPTH, 0), (u1, CAGE_DEPTH, 0),
          (u1, CAGE_DEPTH+1, 0), (u0, CAGE_DEPTH+1, 0))
    bars = max(1, round((u1-u0)/CAGE_PITCH))
    for i in range(bars+1):
        line(CAGE, (u0+(u1-u0)*i/bars, CAGE_DEPTH, 0), (u0+(u1-u0)*i/bars, CAGE_DEPTH, CAGE_TOP))
    for d in range(0, CAGE_DEPTH, 3):
        line(CAGE, (u1, d, 0), (u1, d, CAGE_TOP))
    for corner in ((u0, CAGE_DEPTH), (u1, CAGE_DEPTH), (u1, 0)):
        line(CAGE_LIGHT, (*corner, 0), (*corner, CAGE_TOP))
    for z, color in ((CAGE_TOP, CAGE_LIGHT), (CAGE_TOP-1, CAGE_DARK), (1, CAGE_DARK)):
        line(color, (u0, CAGE_DEPTH, z), (u1, CAGE_DEPTH, z))
        line(color, (u1, 0, z), (u1, CAGE_DEPTH, z))
    ground = [pygame.Vector2(point(u, d, 0))+offset for u, d in
              ((u0, 0), (u1, 0), (u1, CAGE_DEPTH+1), (u0, CAGE_DEPTH+1))]
    return image, offset, ground


def _front_y(polygon, x):
    """Lowest screen row of a convex ground polygon in column ``x``."""
    best = None
    for p, q in zip(polygon, polygon[1:]+polygon[:1]):
        if min(p.x, q.x) <= x <= max(p.x, q.x):
            y = p.y if p.x == q.x else p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x)
            y = max(p.y, q.y) if p.x == q.x else y
            best = y if best is None else max(best, y)
    return best


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _roof(mask, ring, rng):
    """Flat concrete roof inside a coping and a steel tube railing.

    The image keeps PAD rows above the footprint for the raised railing."""
    w, h = mask.get_size()
    roof = pygame.Surface((w, h+PAD), pygame.SRCALPHA)
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CONCRETE)
    for _ in range(w*h//22):
        x, y = rng.randrange(w), rng.randrange(h)
        deck.fill(rng.choice(("#babbb4", "#a5a69f", "#aaaba4")), (x, y, rng.randint(1, 3), 1))
    # Waterproofing seams square to the long courtyard face.
    s, e = ring[1], ring[54]
    along = (e-s).normalize()
    inward = pygame.Vector2(-along.y, along.x)
    if inward.dot(ring[55]-s) < 0:
        inward = -inward
    for step in range(10, round(s.distance_to(e)), 12):
        p = s+along*step
        pygame.draw.line(deck, "#a0a19a", p+inward*3, p+inward*60)
    # Stainless water tanks on a low concrete stand towards the east end.
    middle_w, middle_e = (ring[0]+ring[1])/2, (ring[54]+ring[55])/2
    hub = middle_w.lerp(middle_e, .8)
    base = [hub+along*x+inward*y for x, y in ((-12, -5), (12, -5), (12, 5), (-12, 5))]
    pygame.draw.polygon(deck, "#8e8f88", [p+pygame.Vector2(4, 2) for p in base])
    raised = [p-pygame.Vector2(0, 3) for p in base]
    for a, b, c, d in zip(base, base[1:]+base[:1], raised[1:]+raised[:1], raised):
        if b.x > a.x:
            pygame.draw.polygon(deck, "#9d9e97", [a, b, c, d])
    pygame.draw.polygon(deck, "#c6c7c0", raised)
    pygame.draw.lines(deck, "#85867f", True, raised)
    for i in (-1, 1):
        x, y = round(hub.x+along.x*i*6)-4, round(hub.y+along.y*i*6)-7
        pygame.draw.ellipse(deck, TANK_DARK, (x, y+3, 8, 5))
        deck.fill(TANK, (x, y-1, 8, 6))
        deck.fill(TANK_DARK, (x+6, y-1, 2, 6))
        pygame.draw.ellipse(deck, "#eef1ef", (x, y-4, 8, 5))
        pygame.draw.ellipse(deck, "#ffffff", (x+2, y-3, 3, 2))
    eroded = mask
    for color in ("#e8e8e2", "#d4d5ce", "#93948d"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=color, unsetcolor=None)
        eroded = inner
    deck.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    roof.blit(deck, (0, PAD))
    # The railing stands just inside the coping: posts and a top tube.
    rail = [p+pygame.Vector2(0, PAD) for p in _inset(ring, 2.5)]
    edges = list(zip(rail, rail[1:]+rail[:1]))
    lift = pygame.Vector2(0, RAIL)
    carry = 0.0
    for a, b in edges:
        length = a.distance_to(b)
        t = carry
        while t < length:
            p = a.lerp(b, t/length)
            pygame.draw.line(roof, STEEL_DARK, p, p-lift)
            t += 4
        carry = t-length
    for offset, color in ((RAIL-2, STEEL), (RAIL-1, STEEL_DARK), (RAIL, STEEL_LIGHT)):
        pygame.draw.lines(roof, color, True, [p-pygame.Vector2(0, offset) for p in rail])
    return roof


def _inset(ring, distance):
    """The outline moved ``distance`` inward along each corner's bisector."""
    points = []
    for i, p in enumerate(ring):
        before, after = ring[i-1], ring[(i+1) % len(ring)]
        normals = [pygame.Vector2(b.y-a.y, a.x-b.x).normalize()
                   for a, b in ((before, p), (p, after))]
        bisector = normals[0]+normals[1]
        if bisector.length_squared() < 1e-6:
            bisector = normals[0]
        bisector = bisector.normalize()
        points.append(p+bisector*distance/max(.3, bisector.dot(normals[0])))
    return points


def ping_dorm_props(shape, rings, mask):
    ring = _canonical(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    w, s, e = ring[0], ring[1], ring[54]
    end_left, split, long_right = round(w.x), round(s.x), round(e.x)
    end = _end_face(split-end_left, _face_tone(w, s), Random(seed_for((shape.id, "end"))))
    long_face = _long_face(long_right-split, _face_tone(s, e), Random(seed_for((shape.id, "long"))))

    # Every bottom pixel of the rasterized footprint takes the column of the
    # face beneath it, so the walls stand exactly on the map mask.
    bottom = mask.copy()
    bottom.erase(mask, (0, -1))
    cells = []
    for run in bottom.get_bounding_rects():
        for y in range(run.top, run.bottom):
            for x in range(run.left, run.right):
                if bottom.get_at((x, y)):
                    texture, i = (end, x-end_left) if x < split else (long_face, x-split)
                    cells.append((x, y+1, texture, max(0, min(texture.get_width()-1, i))))
    cells.sort(key=lambda c: (c[0], -c[1]))
    groups, current = [], []
    for cell in cells:
        if current and (cell[0] == current[-1][0] or (
                cell[0] == current[-1][0]+1 and abs(cell[1]-current[-1][1]) <= 3
                and len(current) < 4 and cell[2] is current[-1][2])):
            if cell[0] != current[-1][0]:
                current.append(cell)
            continue
        if current:
            groups.append(current)
        current = [cell]
    groups.append(current)

    # 平齋 down the tile above the cage, a little west of the wall's middle.
    # The upright characters are painted into the end wall's own strips, so
    # they sort with the tile behind them and only the cage passes in front.
    centre = w+(s-w).normalize()*NAME_AT
    letters = _letters()
    sign = letters.get_rect(topleft=(round(centre.x)-letters.get_width()//2,
                                     round(centre.y)-HEIGHT+_floor_top(FLOORS-1)+1))

    for group in groups:
        left = group[0][0]
        top = min(foot for _, foot, _, _ in group)-HEIGHT
        low = max(foot for _, foot, _, _ in group)
        strip = pygame.Surface((group[-1][0]-left+1, low-top), pygame.SRCALPHA)
        for x, foot, texture, i in group:
            strip.blit(texture, (x-left, foot-HEIGHT-top), (i, 0, 1, HEIGHT))
        if group[0][2] is end and sign.colliderect(strip.get_rect(topleft=(left, top))):
            overlay = pygame.Surface(strip.get_size(), pygame.SRCALPHA)
            overlay.blit(letters, (sign.x-left, sign.y-top))
            pygame.mask.from_surface(strip).to_surface(overlay, setcolor=None,
                                                       unsetcolor=(0, 0, 0, 0))
            strip.blit(overlay, (0, 0))
        # A wall must never paint through the raised roof.
        visible = pygame.Mask(strip.get_size(), fill=True)
        visible.erase(mask, (-left, -(top+HEIGHT)))
        visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
        emit(strip, left, top, group[len(group)//2][1])

    roof = _roof(mask, ring, Random(seed_for((shape.id, "roof"))))
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-PAD-HEIGHT,
                 max(0, y-PAD+box.bottom), "building-roof")

    # The cage, sliced into narrow columns that each sort at their own front.
    image, offset, ground = _cage(w, s)
    for x in range(0, image.get_width(), 3):
        column = pygame.Rect(x, 0, min(3, image.get_width()-x), image.get_height())
        box = image.subsurface(column).get_bounding_rect()
        if not box:
            continue
        box.move_ip(column.topleft)
        fronts = [_front_y(ground, offset.x+c+.5) for c in range(box.left, box.right)]
        fronts = [f for f in fronts if f is not None]
        if fronts:
            emit(image.subsurface(box).copy(), offset.x+box.x, offset.y+box.y, max(fronts))
    return props
