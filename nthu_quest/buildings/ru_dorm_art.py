"""儒齋: six white storeys on four wings, a curved east wing and five stair towers.

NTHU Student Housing exterior photos IMG_2214 and IMG_2208:
https://sthousing.site.nthu.edu.tw/p/404-1254-13733.php?Lang=zh-tw

White painted render over a cream ground floor, with a first-floor terrace
behind a rust-red handrail. Each room's window sits in a shallow projecting
box under a dark hood, its air conditioner hung below the sill. The wing
ends rise one storey above the roof as stair towers: stacked balconies with
arched soffits beside slatted screens, a column of round portholes, and a
low hipped hat with a dark fascia. 儒齋 runs down the entrance tower above a
thick concrete canopy and a moon-gate wall. The curved east wing carries
continuous balconies; the link between the wings stands on open pilotis.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 11
FLOORS = 6
PARAPET = 4
PLINTH = 3
HEIGHT = PARAPET + FLOORS*STOREY + PLINTH
TOWER = STOREY + 3    # The stair towers' extra storey above the main roof.
HAT = 6               # Rise of the hipped cap from its eaves to the ridge.
OVERHANG = 3

WHITE = "#ecebe2"
WHITE_LIGHT = "#f8f7ef"
WHITE_DIM = "#dddcd2"
SHADE = "#c9c8be"
GROOVE = "#c1c0b5"
STAIN = "#d3d2c7"
CREAM = "#d9cca8"
CREAM_DIM = "#c6b993"
PLINTH_COLOR = "#a8a397"
PLINTH_DARK = "#7c786e"
SLAB = "#b9b7ad"
SLAB_DARK = "#8f8d84"
HOOD = "#585d61"
HOOD_LIGHT = "#80868a"
GLASS = "#3f4c54"
GLASS_DARK = "#2b3338"
GLASS_LIGHT = "#8aa0a8"
ALU = "#b8bfbf"
CURTAINS = ("#d3cbb5", "#a4b8c2", "#e0dccd", "#8f9e8f", "#bba98e", "#c79f93")
AC = "#f3f3ee"
AC_SHADE = "#a9aaa4"
FAN = "#7d8284"
STEEL = "#8b9497"
STEEL_LIGHT = "#b5bcbe"
STEEL_DARK = "#555d61"
RAIL_RED = "#9b5a4d"
VOID = "#55595a"
VOID_DARK = "#393d3e"
SOFFIT = "#a7a8a2"
LOUVER = "#a5abad"
LOUVER_DARK = "#646b6e"
RIM = "#a3a49c"
LETTER = "#2f3436"
HAT_SOUTH = "#7d8386"
HAT_SIDE = "#6a7073"
HAT_NORTH = "#5b6164"
HAT_RIDGE = "#9ca2a3"
FASCIA = "#3b4144"
CONCRETE = "#c2c0b6"
LAUNDRY = ("#ece8dc", "#7c97b8", "#c7685b", "#e1c36a", "#8fae7d", "#d79ab0")

# 儒 from 11-pixel MingLiU; 齋 as hand-cleaned for 新齋, ten pixels square.
_GLYPHS = (
    (".#.#######",
     ".#....#...",
     ".#.#######",
     "##.#..#..#",
     ".#.#######",
     ".#...#....",
     ".#.#######",
     ".#.#.#.#.#",
     ".#.#.#.#.#",
     ".#.#.....#"),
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

_PORTHOLE = ("..###..",
             ".#ooo#.",
             "#ooooo#",
             "#=====#",
             "#ppppp#",
             ".#ppp#.",
             "..###..")
_SMALL_PORTHOLE = (".###.",
                   "#ooo#",
                   "#===#",
                   "#ppp#",
                   ".###.")

# The traced outline has 87 corners. Number them from the south corner of
# the south-west wing's tower, wound so south faces run left to right, and
# check a few landmarks before trusting the hand-assigned facades.
CORNERS = 87
ANCHOR = (44.8, 372.8)
_LANDMARKS = {0: (44.8, 372.8), 2: (57.2, 376.0), 6: (141.5, 354.5), 7: (165.8, 322.2),
              29: (184.2, 154.5), 40: (389.5, 161.8), 55: (255.8, 1.2),
              63: (127.8, 35.2), 75: (11.6, 172.7), 86: (26.0, 339.0)}
ROOMS = {2, 66, 78}                       # Long wing faces of bedroom bays.
TOWER_END = {86}                          # The south-west wing's tower front.
ENTRY = 6                                 # Entrance tower beside the link.
PORTHOLES = {0, 3, 5, 64, 76, 84}         # Tower sides.
BALCONIES = set(range(31, 41))            # The curved east wing.
LINK = {17, 18, 19, 22, 23, 24, 25, 26, 27, 28, 29}
# Wing-end towers by their end face; the entrance tower by its corners.
_TOWER_ENDS = (86, 75, 63, 55)
_ENTRY_TOWER = (5, 6, 7)


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _floor_top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return PARAPET + (FLOORS-1-floor)*STOREY


def _render(image, x0, x1, tone, rng):
    """White render with a coping, faint slab joints and grey run-off."""
    width = x1-x0
    image.fill(_tone(WHITE, tone), (x0, 0, width, HEIGHT))
    for _ in range(width*HEIGHT//14):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET, HEIGHT-PLINTH)
        image.set_at((x, y), _tone(rng.choice((WHITE_LIGHT, WHITE_DIM)), tone))
    for _ in range(max(1, width//7)):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET+2, _floor_top(0)-4)
        image.fill(_tone(STAIN, tone), (x, y, 1, rng.randint(2, 7)))
    image.fill(_tone(WHITE_LIGHT, tone), (x0, 0, width, 1))
    image.fill(_tone(SHADE, tone), (x0, PARAPET-1, width, 1))
    for floor in range(1, FLOORS):
        image.fill(_tone(WHITE_DIM, tone), (x0, _floor_top(floor)+STOREY-1, width, 1))
    image.fill(_tone(PLINTH_COLOR, tone), (x0, HEIGHT-PLINTH, width, PLINTH))
    image.fill(_tone("#c4c0b4", tone), (x0, HEIGHT-PLINTH, width, 1))
    image.fill(_tone(PLINTH_DARK, tone), (x0, HEIGHT-1, width, 1))


def _ground(image, x0, x1, tone, rng, step=8):
    """Cream ground floor under the grey edge of the first-floor slab."""
    width, top = x1-x0, _floor_top(0)
    image.fill(_tone(CREAM, tone), (x0, top, width, STOREY))
    image.fill(_tone(SLAB, tone), (x0, top, width, 2))
    image.fill(_tone(SLAB_DARK, tone), (x0, top+2, width, 1))
    image.fill(_tone(CREAM_DIM, tone), (x0, top+3, width, 1))
    for x in range(x0+2, x1-4, step):
        door = rng.random() < .25
        tall = 8 if door else 5
        image.fill(_tone(WHITE_LIGHT, tone), (x, top+4, 5, tall))
        image.fill(_tone(GLASS_DARK if door else GLASS, tone), (x+1, top+5, 3, tall-1))
        image.set_at((x+1, top+5), _tone(GLASS_LIGHT, tone))
        if door and rng.random() < .7:
            image.set_at((x+2, top+7), _tone(WHITE_LIGHT, tone))  # A posted notice.


def _rail(image, x0, x1, row, tone, red=True):
    """Tube handrail on posts: four texture rows starting at ``row``."""
    image.fill(_tone(RAIL_RED if red else STEEL_LIGHT, tone), (x0, row, x1-x0, 1))
    image.fill(_tone(STEEL, tone), (x0, row+2, x1-x0, 1))
    for x in range(x0, x1, 3):
        image.fill(_tone(STEEL_DARK, tone), (x, row+1, 1, 3))


def _bay(image, x, width, top, tone, rng, ac_left):
    """One room: window in a projecting box under a dark hood, condenser below."""
    image.fill(_tone(WHITE_LIGHT, tone), (x, top, width, STOREY-1))
    image.fill(_tone(SHADE, tone), (x+width, top+1, 1, STOREY-1))
    image.fill(_tone(HOOD_LIGHT, tone), (x-1, top, width+2, 1))
    image.fill(_tone(HOOD, tone), (x-1, top+1, width+2, 1))
    image.fill(_tone(SHADE, tone), (x, top+2, width, 1))
    wx, ww = x+1, width-2
    image.fill(_tone(GLASS, tone), (wx, top+3, ww, 4))
    image.fill(_tone(GLASS_DARK, tone), (wx, top+3, ww, 1))
    image.fill(_tone(ALU, tone), (wx+ww//2, top+3, 1, 4))
    for _ in range(rng.randint(0, 2)):
        c = rng.randrange(wx, wx+ww)
        image.fill(_tone(rng.choice(CURTAINS), tone), (c, top+4, 1, 3))
    image.set_at((wx+1, top+4), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(WHITE_LIGHT, tone), (x, top+7, width, 1))
    image.fill(_tone(SHADE, tone), (x, top+9, width, 1))
    if rng.random() < .9:
        ax = x if ac_left else x+width-4
        image.fill(_tone(AC, tone), (ax, top+8, 4, 2))
        image.fill(_tone(FAN, tone), (ax+1, top+8, 2, 2))
        image.set_at((ax+1, top+8), _tone(AC_SHADE, tone))
        image.fill(_tone(AC_SHADE, tone), (ax, top+10, 4, 1))


def _rooms(image, x0, x1, tone, rng):
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    bays = max(1, round(width/11))
    for k in range(bays):
        bx0, bx1 = x0+k*width//bays, x0+(k+1)*width//bays
        span = bx1-bx0
        image.fill(_tone(GROOVE, tone), (bx1-1, PARAPET, 1, _floor_top(0)-PARAPET))
        if span < 7:
            continue
        box = min(span-3, 9)
        left = bx0+(span-1-box)//2
        ac_left = rng.random() < .5
        for floor in range(1, FLOORS):
            _bay(image, left, box, _floor_top(floor), tone, rng, ac_left)
    _ground(image, x0, x1, tone, rng)
    _rail(image, x0, x1, _floor_top(1)+STOREY-5, tone)


def _recess(image, x0, x1, top, tone, rng, lamp=False):
    """Balcony set into the tower: arched soffit, railing and a curved slab lip."""
    width = x1-x0
    image.fill(_tone(VOID, tone), (x0, top+1, width, 8))
    image.fill(_tone(VOID_DARK, tone), (x0, top+1, width, 2))
    for c in (0, width-1):
        image.set_at((x0+c, top+1), _tone(WHITE, tone))
    for c in (0, 1, width-2, width-1):
        image.set_at((x0+c, top+1), _tone(WHITE_DIM, tone))
    image.set_at((x0, top+2), _tone(WHITE_DIM, tone))
    image.set_at((x1-1, top+2), _tone(WHITE_DIM, tone))
    image.fill(_tone(SOFFIT, tone), (x0+2, top+1, max(1, width-4), 1))
    if lamp:
        image.set_at((x0+width//2, top+2), "#f6e3a1")
    image.fill(_tone(GLASS_DARK, tone), (x0+width//2-1, top+3, 3, 6))
    if rng.random() < .4:
        image.fill(_tone(rng.choice(LAUNDRY), tone), (x0+1+rng.randrange(max(1, width-2)), top+4, 1, 2))
    image.fill(_tone(STEEL_LIGHT, tone), (x0, top+5, width, 1))
    image.fill(_tone(STEEL, tone), (x0, top+7, width, 1))
    for x in range(x0+1, x1, 3):
        image.fill(_tone(STEEL_DARK, tone), (x, top+6, 1, 3))
    image.fill(_tone(WHITE_LIGHT, tone), (x0, top+9, width, 1))
    image.fill(_tone(SHADE, tone), (x0, top+10, width, 1))


def _louvers(image, x0, x1, top, bottom, tone):
    for x in range(x0, x1):
        image.fill(_tone(LOUVER if (x-x0) % 2 else LOUVER_DARK, tone), (x, top, 1, bottom-top))


def _porthole(image, x, top, tone, small=False):
    pattern = _SMALL_PORTHOLE if small else _PORTHOLE
    colors = {"#": RIM, "o": VOID_DARK, "=": STEEL, "p": VOID}
    for dy, row in enumerate(pattern):
        for dx, bit in enumerate(row):
            if bit in colors:
                image.set_at((x+dx, top+dy), _tone(colors[bit], tone))


def _tower_end(image, x0, x1, tone, rng):
    """Stacked tower balconies beside a strip of grey slats."""
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    slats = min(3, width//5)
    for floor in range(1, FLOORS):
        _recess(image, x0+slats, x1-1, _floor_top(floor), tone, rng, lamp=floor == 1)
    if slats:
        _louvers(image, x0, x0+slats, _floor_top(FLOORS-1)+1, _floor_top(0), tone)
    _ground(image, x0, x1, tone, rng, step=7)


def _portholes(image, x0, x1, tone, rng, floors=range(1, FLOORS)):
    """Round windows, one per landing, up the side of a stair tower."""
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    small = width < 9
    size = 5 if small else 7
    if width >= size:
        for floor in floors:
            _porthole(image, x0+(width-size)//2, _floor_top(floor)+(STOREY-size)//2, tone, small)
    _ground(image, x0, x1, tone, rng, step=9)


ENTRY_SLATS = 3
ENTRY_BALCONY = 11    # Columns of the entrance tower front given to balconies.


def _entry(image, x0, x1, tone, rng):
    """Entrance tower: slats, balconies, then a white strip for the name."""
    _render(image, x0, x1, tone, rng)
    split = x0+ENTRY_SLATS+ENTRY_BALCONY
    for floor in range(1, FLOORS):
        _recess(image, x0+ENTRY_SLATS, split-1, _floor_top(floor), tone, rng, lamp=True)
    _louvers(image, x0, x0+ENTRY_SLATS, _floor_top(FLOORS-1)+1, _floor_top(0), tone)
    width = x1-split
    for floor in (1, 5):
        _porthole(image, split+(width-7)//2, _floor_top(floor)+2, tone)
    image.fill(_tone(SHADE, tone), (split, PARAPET, 1, _floor_top(0)-PARAPET))
    _ground(image, x0, x1, tone, rng)


def _balconies(image, x0, x1, tone, rng):
    """Continuous balconies with steel rails, in deep shade, on every floor."""
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    for floor in range(1, FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(VOID, tone), (x0, top, width, 9))
        image.fill(_tone(VOID_DARK, tone), (x0, top, width, 2))
        for x in range(x0+1, x1-2, 6):
            image.fill(_tone(GLASS, tone), (x, top+2, 3, 4))
            image.set_at((x, top+2), _tone(GLASS_LIGHT, tone))
        for x in range(x0, x1):
            if rng.random() < .12:
                image.fill(_tone(rng.choice(LAUNDRY), tone), (x, top+2, 1, rng.randint(1, 3)))
        _rail(image, x0, x1, top+5, tone, red=False)
        image.fill(_tone(WHITE_LIGHT, tone), (x0, top+9, width, 1))
        image.fill(_tone(SHADE, tone), (x0, top+10, width, 1))
    for x in range(x0+rng.randrange(8), x1-1, 16):
        image.fill(_tone(WHITE, tone), (x, _floor_top(FLOORS-1), 2, _floor_top(0)-_floor_top(FLOORS-1)))
    _ground(image, x0, x1, tone, rng)


def _link(image, x0, x1, tone, rng):
    """The link between wings: ribbon windows over an open ground floor."""
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    for floor in range(1, FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(HOOD, tone), (x0, top+1, width, 1))
        image.fill(_tone(GLASS, tone), (x0, top+3, width, 4))
        image.fill(_tone(GLASS_DARK, tone), (x0, top+3, width, 1))
        for x in range(x0+rng.randrange(4), x1, 4):
            image.fill(_tone(ALU, tone), (x, top+3, 1, 4))
        image.fill(_tone(WHITE_LIGHT, tone), (x0, top+7, width, 1))
    top = _floor_top(0)
    image.fill(_tone(VOID_DARK, tone), (x0, top, width, STOREY))
    image.fill(_tone(VOID, tone), (x0, top+6, width, STOREY-6))
    image.fill(_tone(SLAB, tone), (x0, top, width, 2))
    image.fill(_tone(SLAB_DARK, tone), (x0, top+2, width, 1))
    for x in range(x0+rng.randrange(5), x1-1, 6):
        image.fill(_tone(WHITE, tone), (x, top+3, 2, STOREY-3))
        image.fill(_tone(SHADE, tone), (x+1, top+3, 1, STOREY-3))


def _plain(image, x0, x1, tone, rng):
    _render(image, x0, x1, tone, rng)
    width = x1-x0
    if width >= 4:
        x = x0+width//2-1
        for floor in range(1, FLOORS):
            top = _floor_top(floor)
            image.fill(_tone(GLASS_DARK, tone), (x, top+3, 2, 4))
            image.set_at((x, top+3), _tone(GLASS_LIGHT, tone))
    _ground(image, x0, x1, tone, rng)


def _facade(edge, width, tone, rng):
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    if edge in ROOMS:
        _rooms(image, 0, width, tone, rng)
    elif edge in TOWER_END:
        _tower_end(image, 0, width, tone, rng)
    elif edge == ENTRY:
        _entry(image, 0, width, tone, rng)
    elif edge in PORTHOLES:
        _portholes(image, 0, width, tone, rng)
    elif edge in BALCONIES:
        _balconies(image, 0, width, tone, rng)
    elif edge in LINK:
        _link(image, 0, width, tone, rng)
    else:
        _plain(image, 0, width, tone, rng)
    return image


def _face_tone(a, b):
    normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    return 1-.06*max(0, normal.x)-.14*max(0, -normal.x)


def _canonical(rings):
    """Wind the outline so south faces run left to right and start it at the
    south-west tower; None if the traced footprint has changed."""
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


def _towers(ring):
    """Plans of the stair towers, wound like the outline, end face first."""
    plans = []
    for edge in _TOWER_ENDS:
        a, b = ring[edge], ring[(edge+1) % len(ring)]
        inward = pygame.Vector2(b.y-a.y, a.x-b.x).normalize()*20
        plans.append([a, b, b+inward, a+inward])
    first, second, third = (ring[i] for i in _ENTRY_TOWER)
    plans.append([first, second, third, third+first-second])
    return plans


def _hat(image, plan, lift, offset):
    """Low hipped cap with a dark fascia over a tower plan, raised by ``lift``."""
    center = sum(plan, pygame.Vector2())/len(plan)
    eaves = [p+(p-center).normalize()*OVERHANG*1.4 for p in plan]
    long_side = (eaves[1]-eaves[0]).length() >= (eaves[2]-eaves[1]).length()
    axis = (eaves[1]-eaves[0]) if long_side else (eaves[2]-eaves[1])
    length = axis.length()
    across = (eaves[2]-eaves[1]).length() if long_side else (eaves[1]-eaves[0]).length()
    reach = max(0, length/2-across/2)
    axis = axis.normalize()
    ridge = (center-axis*reach, center+axis*reach)

    def screen(p, z):
        return (p.x-offset.x, p.y-z-offset.y)

    def top(p):
        return ridge[0] if p.distance_squared_to(ridge[0]) <= p.distance_squared_to(ridge[1]) else ridge[1]

    faces = []
    for a, b in zip(eaves, eaves[1:]+eaves[:1]):
        ra, rb = top(a), top(b)
        normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
        color = HAT_SOUTH if normal.y > .5 else HAT_NORTH if normal.y < -.5 else HAT_SIDE
        quad = [screen(a, lift), screen(b, lift), screen(rb, lift+HAT), screen(ra, lift+HAT)]
        faces.append((normal.y, quad, color, (a, b)))
    for _, quad, color, _ in sorted(faces, key=lambda f: f[0]):
        pygame.draw.polygon(image, color, quad)
    for a, b in zip(eaves, eaves[1:]+eaves[:1]):
        pygame.draw.line(image, HAT_RIDGE, screen(a, lift), screen(top(a), lift+HAT))
    pygame.draw.line(image, HAT_RIDGE, screen(ridge[0], lift+HAT), screen(ridge[1], lift+HAT))
    for normal_y, _, _, (a, b) in faces:
        if normal_y > -.2:
            pa, pb = screen(a, lift), screen(b, lift)
            pygame.draw.line(image, FASCIA, pa, pb, 2)


def _tower_top(plan, kinds, rng):
    """The storey above the roof and its hat; (image, topleft, front y)."""
    left = min(p.x for p in plan)-OVERHANG*2-1
    right = max(p.x for p in plan)+OVERHANG*2+1
    upper = min(p.y for p in plan)-HEIGHT-TOWER-HAT-OVERHANG*2-1
    lower = max(p.y for p in plan)-HEIGHT+OVERHANG*2+1
    offset = pygame.Vector2(math.floor(left), math.floor(upper))
    image = pygame.Surface((math.ceil(right)-offset.x, math.ceil(lower)-offset.y), pygame.SRCALPHA)
    for index, (a, b) in enumerate(zip(plan, plan[1:]+plan[:1])):
        x0, x1 = round(a.x), round(b.x)
        width = x1-x0
        if width <= 0:
            continue
        tone = _face_tone(a, b)
        face = pygame.Surface((width, TOWER), pygame.SRCALPHA)
        face.fill(_tone(WHITE, tone))
        face.fill(_tone(WHITE_LIGHT, tone), (0, TOWER-1, width, 1))
        kind = kinds[index]
        if kind == "end" and width >= 6:
            slats = min(3, width//5)
            _recess(face, slats, width-1, 1, tone, rng)
            _louvers(face, 0, slats, 1, TOWER-2, tone)
        elif kind == "side" and width >= 5:
            small = width < 9
            size = 5 if small else 7
            _porthole(face, (width-size)//2, (TOWER-size)//2+1, tone, small)
        elif width >= 5:
            face.fill(_tone(GLASS_DARK, tone), (width//2-1, 4, 3, TOWER-5))
        face.fill(_tone(SHADE, tone), (0, 0, width, 2))
        for i in range(width):
            foot = a.y+(b.y-a.y)*(i+.5)/width
            image.blit(face, (x0+i-offset.x, round(foot-HEIGHT-TOWER-offset.y)), (i, 0, 1, TOWER))
    _hat(image, plan, HEIGHT+TOWER, offset)
    return image, offset, max(p.y for p in plan)


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _box(roof, base, height, walls, cap, trim):
    """A rooftop tank stand drawn into the flat roof."""
    raised = [p-pygame.Vector2(0, height) for p in base]
    pygame.draw.polygon(roof, "#8f8d84", [p+pygame.Vector2(3, 2) for p in base])
    for a, b, c, d in zip(base, base[1:]+base[:1], raised[1:]+raised[:1], raised):
        if b.x > a.x:
            pygame.draw.polygon(roof, _tone(walls, _face_tone(a, b)), [a, b, c, d])
            pygame.draw.line(roof, trim, d, c)
    pygame.draw.polygon(roof, cap, raised)
    pygame.draw.lines(roof, trim, True, raised)


def _roof(mask, ring, towers, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(CONCRETE)
    w, h = roof.get_size()
    for _ in range(w*h//24):
        x, y = rng.randrange(w), rng.randrange(h)
        roof.fill(rng.choice(("#cdcbc1", "#b3b1a7", "#bab8ae")), (x, y, rng.randint(1, 3), 1))
    # Waterproofing seams square to each long wing face.
    for edge in sorted(ROOMS):
        a, b = ring[edge], ring[(edge+1) % len(ring)]
        along = (b-a).normalize()
        inward = pygame.Vector2(b.y-a.y, a.x-b.x).normalize()
        for step in range(8, round(a.distance_to(b)), 12):
            p = a+along*step
            pygame.draw.line(roof, "#b0aea4", p+inward*4, p+inward*44)
    # Shadows of the towers fall east across the roof.
    for plan in towers:
        pygame.draw.polygon(roof, "#9d9b92", [p+pygame.Vector2(5, 2) for p in plan])
    eroded = mask
    for color in (WHITE_LIGHT, "#dddbd1", "#9f9d94"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    # A steel railing just inside the parapet, as on the photographed roofs.
    inner = _erode(eroded)
    rail = eroded.copy()
    rail.erase(inner, (0, 0))
    rail_surface = rail.to_surface(setcolor=STEEL_DARK, unsetcolor=(0, 0, 0, 0))
    for x in range(0, w, 2):
        rail_surface.fill((0, 0, 0, 0), (x, 0, 1, h))
    roof.blit(rail_surface, (0, 0))
    # Stainless water tanks on a stand over the junction of the wings.
    hub = ring[22]+pygame.Vector2(-17, -6)
    _box(roof, [hub+pygame.Vector2(x, y) for x, y in ((-12, -6), (12, -6), (12, 6), (-12, 6))],
         4, "#a29f95", "#b8b5ab", "#7f7c73")
    for i in range(3):
        x, y = round(hub.x)+(i-1)*8-3, round(hub.y)-4
        pygame.draw.ellipse(roof, "#6f716f", (x, y+1, 7, 5))
        roof.fill("#a9aeab", (x, y-3, 7, 5))
        pygame.draw.ellipse(roof, "#d8dcd8", (x, y-6, 7, 5))
        pygame.draw.ellipse(roof, "#f4f6f1", (x+1, y-5, 3, 2))
    roof.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def _letters():
    """儒 above 齋, upright, as metal characters fixed to the tower."""
    image = pygame.Surface((10, 23), pygame.SRCALPHA)
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    image.set_at((x, g*13+y), LETTER)
    return image


def _porch(a, b):
    """Canopy, moon-gate wall and barred doors at the foot of the entrance
    tower. Returns (image, topleft, front y) in outline coordinates."""
    along = (b-a).normalize()
    out = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    offset = pygame.Vector2(math.floor(min(a.x, b.x))-12, math.floor(min(a.y, b.y))-30)
    image = pygame.Surface((round(abs(b.x-a.x))+44, round(abs(b.y-a.y))+70), pygame.SRCALPHA)

    def point(u, d, z):
        p = a+along*u+out*d
        return (p.x-offset.x, p.y-z-offset.y)

    def panel(color, *corners):
        pygame.draw.polygon(image, color, [point(*c) for c in corners])

    def line(color, start, end, width=1):
        pygame.draw.line(image, color, point(*start), point(*end), width)

    canopy, thick, low, high, depth, fin = 14, 3, 4, 27, 8, 6
    reach = depth+3
    panel("#b4b1a7", (-2, 0, 0), (high, 0, 0), (high, reach, 0), (-2, reach, 0))
    for d in range(2, reach, 3):
        line("#a19e94", (-1, d, 0), (high-1, d, 0))
    # A barred grille window left of the moon gate, glass doors beyond it.
    panel(VOID_DARK, (-1, 0, 1), (fin-1, 0, 1), (fin-1, 0, 11), (-1, 0, 11))
    for u in range(-1, fin, 2):
        line(STEEL, (u, 0, 1), (u, 0, 11))
    line(STEEL_LIGHT, (-1, 0, 11), (fin-1, 0, 11))
    panel(GLASS_DARK, (11, 0, 0), (23, 0, 0), (23, 0, 11), (11, 0, 11))
    for u in (12, 16, 20):
        panel(GLASS, (u, 0, 1), (u+2, 0, 1), (u+2, 0, 9), (u, 0, 9))
    line("#f0d48c", (16, 0, 10), (17, 0, 10))
    for u in range(11, 24, 2):
        line(STEEL_DARK, (u, 1, 0), (u, 1, 10))
    # The moon-gate wall stands square to the tower and frames the forecourt.
    panel(WHITE_DIM, (fin, 0, 0), (fin, reach, 0), (fin, reach, canopy-thick), (fin, 0, canopy-thick))
    panel(WHITE_LIGHT, (fin, reach, 0), (fin+2, reach, 0), (fin+2, reach, canopy-thick), (fin, reach, canopy-thick))
    hole = [point(fin, reach/2+4*math.cos(t/16*math.tau), 6+4*math.sin(t/16*math.tau))
            for t in range(16)]
    pygame.draw.polygon(image, "#4e5650", hole)
    pygame.draw.lines(image, RIM, True, hole)
    # Thick cantilevered canopy over the doors.
    panel("#a8a59b", (low, depth, canopy-thick), (high, depth, canopy-thick),
          (high, depth, canopy), (low, depth, canopy))
    panel("#8a877e", (high, 0, canopy-thick), (high, depth, canopy-thick),
          (high, depth, canopy), (high, 0, canopy))
    panel("#c3c0b6", (low, 0, canopy), (high, 0, canopy), (high, depth, canopy), (low, depth, canopy))
    line("#d8d5cb", (low, depth, canopy), (high, depth, canopy))
    line("#77746c", (low, depth, canopy-thick), (high, depth, canopy-thick))
    # A low white wall sweeps from the moon gate round the forecourt.
    curve = [(fin+1, reach), (fin+1, reach+5), (fin-1, reach+9), (fin-5, reach+12),
             (fin-11, reach+13), (fin-17, reach+12)]
    for (u0, d0), (u1, d1) in zip(curve, curve[1:]):
        panel("#dedcd2", (u0, d0, 0), (u1, d1, 0), (u1, d1, 4), (u0, d0, 4))
        line("#8f8d84", (u0, d0, 0), (u1, d1, 0))
        line(WHITE_LIGHT, (u0, d0, 4), (u1, d1, 4))
        line(WHITE_LIGHT, (u0, d0-1, 5), (u1, d1-1, 5))
    front = max(point(u, d, 0)[1] for u, d in [(-2, reach), (high, reach), *curve])+offset.y
    box = image.get_bounding_rect()
    return image.subsurface(box).copy(), offset+box.topleft, front


def ru_dorm_props(shape, rings, mask):
    ring = _canonical(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    # Facades for every south-facing edge, in their own texture columns.
    faces = []
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(a.x), round(b.x)
        if x1 <= x0:
            continue
        width = x1-x0
        texture = _facade(edge, width, _face_tone(a, b), Random(seed_for((shape.id, edge))))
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

    for edge, cells in columns.items():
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
            visible = pygame.Mask(strip.get_size(), fill=True)
            visible.erase(mask, (-left, -(top+HEIGHT)))
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, left, top, group[len(group)//2][1])

    towers = _towers(ring)
    roof = _roof(mask, ring, towers, Random(seed_for((shape.id, "roof"))))
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")

    rng = Random(seed_for((shape.id, "towers")))
    for number, plan in enumerate(towers):
        kinds = ("end", "side", "inner", "side") if number < len(_TOWER_ENDS) else \
            ("end", "inner", "inner", "side")
        image, offset, front = _tower_top(plan, kinds, rng)
        emit(image, offset.x, offset.y, front+3)

    # 儒齋 down the white strip of the entrance tower, between its portholes.
    a, b = ring[ENTRY], ring[ENTRY+1]
    width = round(b.x)-round(a.x)
    split = ENTRY_SLATS+ENTRY_BALCONY
    x = round(a.x)+split+(width-split)//2
    foot = a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)
    letters = _letters()
    left = x-letters.get_width()//2
    # Sort after every wall strip under the characters, down to the lowest
    # foot of the sloping wall beneath their left edge.
    lowest = a.y+(b.y-a.y)*(left-a.x)/(b.x-a.x)
    emit(letters, left, round(foot)-HEIGHT+_floor_top(4)+1, max(foot, lowest)+1.5)

    image, offset, front = _porch(a, b)
    emit(image, offset.x, offset.y, front)
    return props
