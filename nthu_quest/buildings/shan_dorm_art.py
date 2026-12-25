"""善齋: two white-tiled storeys behind a maroon picket fence, a drying shed behind.

NTHU Student Housing exterior photos IMG_0264 and IMG_0266, with the
covered ramp IMG_0273 and the drying yard IMG_0285:
https://sthousing.site.nthu.edu.tw/p/406-1254-138229,r1577.php?Lang=zh-tw

Small white glazed tiles in running bond, with soldier courses along the
coping and the first-floor slab. Each room has a tall white casement under a
transom, its air conditioner bracketed below the sill; a gridded window lights
the stair near the south-west end. A fence of maroon flat bars stands a few
steps in front of the ground floor. A clear polycarbonate canopy on maroon
steel covers the ramp behind the tall part of the fence, up to the entrance:
a ribbed stainless sliding door beside a black notice panel, under a maroon
board carrying 善齋 in cream. Beyond it the fence is lower, with a black
wrought gate. Past a narrow passage at the back, the drying yard runs the
length of the dorm under a roof of maroon boards, closed by maroon slats at
its north-east end.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 17
PARAPET = 4
PLINTH = 2
HEIGHT = PARAPET + 2*STOREY + PLINTH
SHED = 20             # The drying shed's slatted eaves, about a storey and a quarter.
FASCIA = 5
CURB = 2
FENCE_OUT = 6         # The walkway between the fence and the ground floor.
FENCE_TALL = 16
FENCE_LOW = 12
CANOPY_WALL = FENCE_TALL + 3
DOOR = 11
WINDOW = 10           # Rows of a casement window, transom included.
BOARD_TOP = 20        # The sheared band of the name board, above the door.
PLAQUE = 12           # Upright plaques, one per character, on that band.
BAYS = 10
STAIR_BAY = 1
PIPES = (3, 7)        # Downpipes on the bay boundaries left of these bays.
# Fence elements, as fractions of the front's length.
TALL_END = .29        # The tall fence and its canopy end at the name board.
CANOPY_START = .08
PANEL = (.29, .35)    # Black notice panel beside the door.
DOOR_SPAN = (.35, .47)
BOARD_SPAN = (.27, .50)
GLYPH_AT = (.325, .445)
WROUGHT = (.80, .88)

TILE = "#e4e6df"
TILE_LIGHT = "#f3f4ef"
TILE_DIM = "#d9dcd5"
GROUT = "#cfd2cb"
SOLDIER = "#d8dbd4"
SOLDIER_JOINT = "#c3c6bf"
SHADE = "#babdb6"
PLINTH_COLOR = "#a6a79e"
PLINTH_DARK = "#7e7f78"
FRAME = "#fbfcf8"
FRAME_SHADE = "#c7cac4"
GLASS = "#4a5a63"
GLASS_DARK = "#2f3a41"
GLASS_LIGHT = "#94aab1"
FROSTED = "#a9b7b5"
CURTAINS = ("#d8d2bf", "#a9bcc4", "#e3dfd2", "#b5a58c", "#8fa08f", "#c8a49b", "#7d93a6")
AC = "#fdfdfb"
AC_SHADE = "#a9aca6"
FAN = "#5d6467"
BRACKET = "#8d9497"
PIPE = "#fbfbf8"
PIPE_SHADE = "#c3c6c0"
IVY = ("#3d6b3f", "#4f7f45", "#2f5636", "#6a9450")
MAROON = "#7c2d2a"
MAROON_LIGHT = "#9d4439"
MAROON_DARK = "#541d1c"
SLAT_GAP = "#391614"
CURB_COLOR = "#b5b3a9"
CURB_DARK = "#8b8981"
PAVING = "#c3c0b5"
PAVING_JOINT = "#aeaba1"
PAVING_SHADE = "#a19e94"
CLEAR = (226, 236, 234, 150)
CLEAR_EDGE = (242, 249, 247, 200)
STEEL = "#b6bbba"
STEEL_LIGHT = "#dde1e0"
STEEL_DARK = "#868c8b"
BOARD = "#5e2422"
BOARD_EDGE = "#3d1716"
LETTER = "#eedcb0"
IRON = "#2b2e30"
IRON_LIGHT = "#5e6568"
NOTICE = "#ebe7d6"
INTERIOR = "#3c3936"
LATTICE = "#c7bfa1"
LATTICE_DARK = "#867f69"
CONCRETE = "#bdbeb5"
CONCRETE_DARK = "#a4a59c"
TANK = "#cfd4d2"
TANK_LIGHT = "#f2f5f3"
TANK_DARK = "#7c817f"

# 善 after 12-pixel MingLiU, narrowed to nine columns; 齋 as cleaned for 新齋.
_GLYPHS = (
    ("..#...#..",
     ".#######.",
     "....#....",
     "..#####..",
     "#########",
     "..#...#..",
     "#########",
     ".#######.",
     ".#.....#.",
     ".#######."),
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

# The traced outline has ten corners. Edge 0 is the main block's front from
# its south corner; then come its north-east end, the slatted link's front and
# end, the drying shed's outer side, south-west end and inner side along the
# passage, the passage's end, and the main block's back and south-west end.
CORNERS = 10
ANCHOR = (46.5, 144.6)
_LANDMARKS = {0: (46.5, 144.6), 1: (145.7, 62.6), 2: (115.1, 26.0), 3: (125.4, 17.7),
              4: (110.2, 0.2), 5: (0.6, 90.6), 6: (7.6, 98.8), 7: (107.3, 17.4),
              8: (114.3, 25.0), 9: (15.5, 108.1)}
FRONT = 0
SHED_SLATS = {2, 7}
MAIN_EDGES = {0, 1, 8, 9}


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _face_tone(a, b):
    normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    return 1-.06*max(0, normal.x)-.14*max(0, -normal.x)


def _floor_top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return PARAPET + (1-floor)*STOREY


def _canonical(rings):
    """Wind the outline so south faces run left to right and start it at the
    main block's south corner; None if the traced footprint has changed."""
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


def _axes(ring):
    """Unit vectors along the front and back into the block; its plan size."""
    along = (ring[1]-ring[0]).normalize()
    back = pygame.Vector2(along.y, -along.x)
    return along, back, (ring[1]-ring[0]).dot(along), (ring[9]-ring[0]).dot(back)


def _split(mask, ring):
    """The main block's pixels and the drying shed's, which lie behind the
    main block's back or beyond its north-east end."""
    along, back, length, depth = _axes(ring)
    main, shed = pygame.Mask(mask.get_size()), pygame.Mask(mask.get_size())
    for y in range(mask.get_size()[1]):
        for x in range(mask.get_size()[0]):
            if mask.get_at((x, y)):
                p = pygame.Vector2(x+.5, y+.5)-ring[0]
                (shed if p.dot(back) > depth+.5 or p.dot(along) > length+.5 else main).set_at((x, y))
    return main, shed


# Facade textures --------------------------------------------------------

def _tiles(image, x0, x1, tone, rng):
    """White tiles in running bond, soldier courses at coping and slab."""
    width, height = x1-x0, image.get_height()
    image.fill(_tone(TILE, tone), (x0, 0, width, height))
    for y in range(PARAPET, height-PLINTH):
        if (y-PARAPET) % 3 == 2:
            image.fill(_tone(GROUT, tone), (x0, y, width, 1))
        else:
            course = (y-PARAPET)//3
            for x in range(x0+(course % 2)*2, x1, 4):
                image.set_at((x, y), _tone(TILE_DIM, tone))
    for _ in range(width*height//45):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET, height-PLINTH)
        image.set_at((x, y), _tone(TILE_LIGHT, tone))
    image.fill(_tone(TILE_LIGHT, tone), (x0, 0, width, 1))
    for row in (1, 2, _floor_top(0), _floor_top(0)+1):
        image.fill(_tone(SOLDIER, tone), (x0, row, width, 1))
        for x in range(x0+row % 2, x1, 2):
            image.set_at((x, row), _tone(SOLDIER_JOINT, tone))
    image.fill(_tone(SHADE, tone), (x0, 3, width, 1))
    image.fill(_tone(TILE_LIGHT, tone), (x0, _floor_top(0)+2, width, 1))
    image.fill(_tone(PLINTH_COLOR, tone), (x0, height-PLINTH, width, PLINTH))
    image.fill(_tone(PLINTH_DARK, tone), (x0, height-1, width, 1))


def _window(image, x, top, tone, rng, frosted=False):
    """Casement pair under a transom, recessed in a white frame below a
    soldier-tile lintel; the reveal casts a shadow down its left side."""
    for i in range(-1, 7):
        image.set_at((x+i, top-1), _tone(SOLDIER_JOINT if i % 2 else SHADE, tone))
    image.fill(_tone(FRAME, tone), (x, top, 6, WINDOW))
    image.fill(_tone(FRAME_SHADE, tone), (x, top, 1, WINDOW))
    image.fill(_tone(GLASS_DARK, tone), (x+1, top+1, 4, 1))
    for left in (x+1, x+3):
        glass = FROSTED if frosted else rng.choice((GLASS, GLASS, GLASS_DARK))
        image.fill(_tone(glass, tone), (left, top+3, 2, WINDOW-4))
        if not frosted and rng.random() < .7:
            image.fill(_tone(rng.choice(CURTAINS), tone),
                       (left+rng.randrange(2), top+3, 1, rng.randint(3, WINDOW-4)))
    image.set_at((x+1, top+3), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(TILE_LIGHT, tone), (x-1, top+WINDOW, 8, 1))
    image.fill(_tone(SHADE, tone), (x, top+WINDOW+1, 6, 1))


def _condenser(image, x, top, tone, left):
    """A split unit hung below the sill, its round fan toward one end; the
    box stands proud of the tiles and shades them beneath."""
    image.fill(_tone(AC, tone), (x, top, 6, 3))
    image.fill(_tone(AC_SHADE, tone), (x, top+2, 6, 1))
    image.fill(_tone(AC_SHADE, tone), (x+5, top, 1, 3))
    fan = x+1 if left else x+3
    image.fill(_tone(FAN, tone), (fan, top, 2, 2))
    image.set_at((fan, top), _tone(BRACKET, tone))
    image.fill(_tone(BRACKET, tone), (x+1, top+3, 6, 1))
    image.fill(_tone(SHADE, tone), (x+2, top+4, 5, 1))


def _stair_window(image, x, tone):
    """Four lights across in a white grid, running down past the landing."""
    top, bottom = _floor_top(1)+2, _floor_top(0)+9
    for i in range(-1, 10):
        image.set_at((x+i, top-1), _tone(SOLDIER_JOINT if i % 2 else SHADE, tone))
    image.fill(_tone(FRAME, tone), (x, top, 9, bottom-top))
    image.fill(_tone(FRAME_SHADE, tone), (x, top, 1, bottom-top))
    for row in range(top+1, bottom-1, 3):
        for col in range(x+1, x+8, 2):
            dark = (row//3+col//2) % 4 == 0
            image.fill(_tone(GLASS_DARK if dark else GLASS, tone), (col, row, 1, 2))
    for col, row in ((x+1, top+1), (x+3, top+7), (x+5, top+13)):
        image.set_at((col, row), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(TILE_LIGHT, tone), (x-1, bottom, 11, 1))
    image.fill(_tone(SHADE, tone), (x, bottom+1, 9, 1))


def _front(width, tone, rng):
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(image, 0, width, tone, rng)
    pitch = width/BAYS
    for bay in range(BAYS):
        center = round((bay+.5)*pitch)
        if bay == STAIR_BAY:
            _stair_window(image, center-4, tone)
            continue
        left = rng.random() < .5
        _window(image, center-3, _floor_top(1)+2, tone, rng)
        _condenser(image, center-3+(0 if left else 1), _floor_top(1)+2+WINDOW+2, tone, left)
        _window(image, center-3, _floor_top(0)+4, tone, rng, frosted=bay == 0)
    for bay in PIPES:
        x = round(bay*pitch)
        image.fill(_tone(PIPE, tone), (x, 1, 1, HEIGHT-PLINTH-1))
        for y in range(4, HEIGHT-PLINTH, 6):
            image.set_at((x, y), _tone(PIPE_SHADE, tone))
    return image


def _ivy(image, x0, x1, tone, rng, clumps):
    for _ in range(clumps):
        cx, cy = rng.randrange(x0+2, x1-2), rng.randrange(PARAPET+2, _floor_top(0)-2)
        for _ in range(9):
            x, y = cx+rng.randint(-2, 2), cy+rng.randint(-2, 2)
            if x0 <= x < x1:
                image.set_at((x, y), _tone(rng.choice(IVY), tone))


def _end(width, tone, rng):
    """The blank south-west end, its tiles grown over by a few creepers."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _tiles(image, 0, width, tone, rng)
    x = width-4
    image.fill(_tone(PIPE, tone), (x, 1, 1, HEIGHT-PLINTH-1))
    for y in range(4, HEIGHT-PLINTH, 6):
        image.set_at((x, y), _tone(PIPE_SHADE, tone))
    _ivy(image, 0, width-6, tone, rng, 3)
    return image


def _fascia(image, x0, x1, tone):
    """The shed's eaves: three maroon boards with dark gaps."""
    for y in range(FASCIA):
        color = (MAROON_LIGHT, MAROON, SLAT_GAP)[y % 3] if y < FASCIA-1 else MAROON_DARK
        image.fill(_tone(color, tone), (x0, y, x1-x0, 1))


def _shed_open(width, tone, rng):
    """The open side of the drying yard: maroon posts under the eaves, the
    lattice-screened store wall in shadow behind them."""
    image = pygame.Surface((width, SHED), pygame.SRCALPHA)
    image.fill(_tone(INTERIOR, tone))
    for x in range(width):
        for y in range(FASCIA+2, SHED-CURB-3):
            if (x+y) % 3 == 0:
                image.set_at((x, y), _tone(LATTICE_DARK, tone))
            elif (x-y) % 3 == 0:
                image.set_at((x, y), _tone(LATTICE, tone))
    image.fill(_tone(LATTICE, tone), (0, SHED-CURB-3, width, 1))
    _fascia(image, 0, width, tone)
    for x in [0, width-2]+list(range(9, width-4, 10)):
        image.fill(_tone(MAROON, tone), (x, FASCIA, 2, SHED-FASCIA-CURB))
        image.fill(_tone(MAROON_LIGHT, tone), (x, FASCIA, 1, SHED-FASCIA-CURB))
    for x in range(width):
        if rng.random() < .15:
            image.fill(_tone(rng.choice(CURTAINS), tone), (x, FASCIA+1, 1, rng.randint(2, 4)))
    image.fill(_tone(CURB_COLOR, tone), (0, SHED-CURB, width, 1))
    image.fill(_tone(CURB_DARK, tone), (0, SHED-1, width, 1))
    return image


def _shed_slats(width, tone):
    """Horizontal maroon slats closing the drying yard's north-east end."""
    image = pygame.Surface((width, SHED), pygame.SRCALPHA)
    for y in range(SHED-CURB):
        image.fill(_tone((MAROON_LIGHT, MAROON, SLAT_GAP)[y % 3], tone), (0, y, width, 1))
    image.fill(_tone(MAROON_DARK, tone), (0, 0, width, 1))
    image.fill(_tone(MAROON_DARK, tone), (0, 0, 1, SHED-CURB))
    image.fill(_tone(CURB_COLOR, tone), (0, SHED-CURB, width, 1))
    image.fill(_tone(CURB_DARK, tone), (0, SHED-1, width, 1))
    return image


def _facade(edge, width, tone, rng):
    if edge == FRONT:
        return _front(width, tone, rng)
    if edge in MAIN_EDGES:
        return _end(width, tone, rng)
    if edge in SHED_SLATS:
        return _shed_slats(width, tone)
    return _shed_open(width, tone, rng)


# Roofs ------------------------------------------------------------------

def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _tanks(roof, center, along, back):
    """Two stainless water tanks on a low concrete stand."""
    corners = [center+along*u+back*v for u, v in ((-11, -5), (11, -5), (11, 5), (-11, 5))]
    pygame.draw.polygon(roof, CONCRETE_DARK, [p+pygame.Vector2(3, 2) for p in corners])
    raised = [p-pygame.Vector2(0, 3) for p in corners]
    for a, b, c, d in zip(corners, corners[1:]+corners[:1], raised[1:]+raised[:1], raised):
        if b.x > a.x:
            pygame.draw.polygon(roof, _tone("#a9aaa1", _face_tone(a, b)), [a, b, c, d])
    pygame.draw.polygon(roof, "#c9cac1", raised)
    pygame.draw.lines(roof, "#8e8f87", True, raised)
    for u in (-5, 5):
        p = center+along*u
        x, y = round(p.x)-3, round(p.y)-6
        pygame.draw.ellipse(roof, TANK_DARK, (x, y+3, 7, 5))
        roof.fill(TANK, (x, y-1, 7, 6))
        roof.fill(TANK_LIGHT, (x+1, y-1, 1, 6))
        roof.fill(TANK_DARK, (x+6, y-1, 1, 6))
        pygame.draw.ellipse(roof, "#e3e8e6", (x, y-4, 7, 5))
        pygame.draw.ellipse(roof, TANK_DARK, (x+2, y-3, 3, 2))


def _main_roof(main, ring, rng):
    along, back, length, depth = _axes(ring)
    roof = pygame.Surface(main.get_size(), pygame.SRCALPHA)
    roof.fill(CONCRETE)
    w, h = roof.get_size()
    for _ in range(w*h//20):
        x, y = rng.randrange(w), rng.randrange(h)
        roof.fill(rng.choice(("#c6c7be", "#b2b3aa", "#b8b9b0")), (x, y, rng.randint(1, 3), 1))
    # Waterproofing joints square to the front, and the drain gutter.
    for u in range(10, round(length)-4, 12):
        pygame.draw.line(roof, "#afb0a7", ring[0]+along*u+back*4, ring[0]+along*u+back*(depth-4))
    pygame.draw.line(roof, "#a9aaa1", ring[0]+along*4+back*(depth-6), ring[0]+along*(length-4)+back*(depth-6))
    _tanks(roof, ring[0]+along*(length-20)+back*(depth*.45), along, back)
    # Vent stacks from the washrooms, near the back parapet.
    for fraction in (.24, .52):
        p = ring[0]+along*(length*fraction)+back*(depth-10)
        x, y = round(p.x), round(p.y)
        roof.fill(CONCRETE_DARK, (x, y-1, 4, 2))
        roof.fill("#d6d7cf", (x-1, y-5, 3, 5))
        roof.fill("#eeefe9", (x-1, y-5, 1, 5))
        roof.fill("#7f8079", (x-1, y-6, 3, 1))
    eroded = main
    for color in (TILE_LIGHT, SOLDIER, "#9c9d95"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    roof.blit(main.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def _shed_roof(shed, main, ring):
    """Maroon boards running the shed's length, with daylight between them;
    the taller main block hides whatever lies behind its roof."""
    along, back, length, depth = _axes(ring)
    roof = pygame.Surface(shed.get_size(), pygame.SRCALPHA)
    colors = [pygame.Color(c) for c in (MAROON_LIGHT, MAROON, SLAT_GAP)]
    for y in range(shed.get_size()[1]):
        for x in range(shed.get_size()[0]):
            if shed.get_at((x, y)):
                v = (pygame.Vector2(x+.5, y+.5)-ring[0]).dot(back)
                roof.set_at((x, y), colors[math.floor(v) % 3])
    rim = shed.copy()
    rim.erase(shed, (0, 1))
    rim.to_surface(roof, setcolor=MAROON_DARK, unsetcolor=None)
    rim = shed.copy()
    rim.erase(shed, (0, -1))
    rim.to_surface(roof, setcolor=MAROON_LIGHT, unsetcolor=None)
    visible = shed.copy()
    visible.erase(main, (0, SHED-HEIGHT))
    roof.blit(visible.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


# The fence --------------------------------------------------------------

def _column(image, x, color, low, high):
    """Fill texture column x from height ``low`` up to ``high`` above its foot."""
    bottom = image.get_height()
    image.fill(color, (x, bottom-high, 1, high-low))


def _bars(width, height, rows=None):
    """Maroon flat bars on a concrete curb, with top and kick rails."""
    image = pygame.Surface((width, rows or height), pygame.SRCALPHA)
    for x in range(width):
        _column(image, x, CURB_COLOR, 0, CURB)
        _column(image, x, CURB_DARK, 0, 1)
        if x % 2 == 0:
            _column(image, x, MAROON, CURB, height)
            _column(image, x, MAROON_LIGHT, height-1, height)
        _column(image, x, MAROON_DARK, height-2, height-1)
        _column(image, x, MAROON_DARK, CURB+1, CURB+2)
    return image


def _fence_texture(width):
    """The fence's front run, taller along the canopy than beyond the door;
    the black notice panel, stainless door and wrought gate in its line."""
    image = pygame.Surface((width, BOARD_TOP), pygame.SRCALPHA)
    tall = round(TALL_END*width)
    image.blit(_bars(tall, FENCE_TALL, BOARD_TOP), (0, 0))
    image.blit(_bars(width-tall, FENCE_LOW, BOARD_TOP), (tall, 0))

    def span(fraction):
        return round(fraction[0]*width), round(fraction[1]*width)

    panel, door, wrought, board = span(PANEL), span(DOOR_SPAN), span(WROUGHT), span(BOARD_SPAN)
    for x in range(*panel):
        _column(image, x, IRON, CURB, DOOR)
    for x, z in ((panel[0]+1, 6), (panel[0]+2, 6), (panel[0]+1, 8)):
        _column(image, x, NOTICE, z-1, z)
    for x in range(*door):
        _column(image, x, (STEEL_LIGHT, STEEL, STEEL_DARK)[(x-door[0]) % 3], CURB, DOOR)
        _column(image, x, STEEL_DARK, DOOR-1, DOOR)
    _column(image, door[0], STEEL_DARK, CURB, DOOR)
    _column(image, door[0]+1, IRON, DOOR//2, DOOR//2+1)  # The card reader.
    # Wrought gate: black bars under a rounded rail, in a heavier frame.
    left, right = wrought
    mid, half = (left+right)/2, (right-left)/2
    for x in range(left, right):
        image.fill((0, 0, 0, 0), (x, 0, 1, image.get_height()-CURB))
        arch = FENCE_LOW-1-round(3*((x+.5-mid)/half)**2)
        frame = x in (left, right-1)
        _column(image, x, IRON, CURB, FENCE_LOW if frame or x % 2 else CURB+1)
        _column(image, x, IRON, FENCE_LOW-1, FENCE_LOW)
        _column(image, x, IRON_LIGHT, arch-1, arch)
    # Posts carry the name board over the panel and door.
    for x in range(*board):
        _column(image, x, BOARD, DOOR, BOARD_TOP)
        _column(image, x, BOARD_EDGE, DOOR, DOOR+1)
        _column(image, x, MAROON_LIGHT, BOARD_TOP-1, BOARD_TOP)
    for x in (board[0], board[1]-2):
        _column(image, x, MAROON, CURB, BOARD_TOP)
        _column(image, x+1, MAROON_DARK, CURB, BOARD_TOP)
    return image


def _plaque(glyph):
    """An upright plaque for one character; walls shear, but signs stay legible."""
    image = pygame.Surface((len(glyph[0])+2, PLAQUE), pygame.SRCALPHA)
    image.fill(BOARD)
    pygame.draw.rect(image, BOARD_EDGE, image.get_rect(), 1)
    image.fill(MAROON_LIGHT, (1, 0, image.get_width()-2, 1))
    for y, row in enumerate(glyph):
        for x, bit in enumerate(row):
            if bit == "#":
                image.set_at((x+1, y+1), LETTER)
    return image


def shan_dorm_props(shape, rings, mask):
    ring = _canonical(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    main, shed = _split(mask, ring)
    along, back, length, depth = _axes(ring)
    out = -back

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

    # Every bottom pixel of the footprint takes the texture of the face whose
    # ground line passes closest, so walls stand exactly on the map mask.
    bottom = mask.copy()
    bottom.erase(mask, (0, -1))
    columns = {}
    for run in bottom.get_bounding_rects():
        for y in range(run.top, run.bottom):
            for x in range(run.left, run.right):
                if not bottom.get_at((x, y)):
                    continue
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
        height = HEIGHT if edge in MAIN_EDGES else SHED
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
            top = min(foot for _, foot, _, _ in group)-height
            low = max(foot for _, foot, _, _ in group)
            strip = pygame.Surface((group[-1][0]-left+1, low-top), pygame.SRCALPHA)
            for x, foot, texture, i in group:
                strip.blit(texture, (x-left, foot-height-top), (i, 0, 1, height))
            # A recessed wall never paints through a raised roof; the shed
            # always stands behind the main block's taller roof.
            visible = pygame.Mask(strip.get_size(), fill=True)
            visible.erase(main, (-left, -(top+HEIGHT)))
            if height == SHED:
                visible.erase(shed, (-left, -(top+SHED)))
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, left, top, group[len(group)//2][1])

    for roof, height in ((_main_roof(main, ring, Random(seed_for((shape.id, "roof")))), HEIGHT),
                         (_shed_roof(shed, main, ring), SHED)):
        for y in range(0, roof.get_height(), 3):
            row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom, "building-roof")

    # The fence, its canopy and the walkway are drawn on one canvas in plan
    # coordinates, then cut into narrow columns sorted at their own feet.
    pad, lift = 12, BOARD_TOP+PLAQUE+8
    w, h = mask.get_size()
    ink = pygame.Surface((w+2*pad, h+lift+pad), pygame.SRCALPHA)

    def point(u, d, z=0):
        p = ring[0]+along*u+out*d
        return pygame.Vector2(p.x+pad, p.y-z+lift)

    def flush(foot_of, step=3):
        box = ink.get_bounding_rect()
        for x in range(box.left, box.right, step):
            col = pygame.Rect(x, box.top, min(step, box.right-x), box.height)
            rect = ink.subsurface(col).get_bounding_rect().move(col.topleft)
            if rect:
                emit(ink.subsurface(rect).copy(), rect.x-pad, rect.y-lift,
                     foot_of(rect.centerx-pad+.5))
        ink.fill((0, 0, 0, 0), box)

    def line_foot(a, b):
        def foot(x):
            t = .5 if abs(b.x-a.x) < 1e-6 else max(0, min(1, (x-a.x)/(b.x-a.x)))
            return a.y+(b.y-a.y)*t
        return foot

    def shear(texture, a, b):
        """Stand a texture on the ground line a-b, one column per pixel."""
        x0, x1 = round(min(a.x, b.x)), round(max(a.x, b.x))
        foot = line_foot(a, b)
        for i, x in enumerate(range(x0, x1)):
            source = round(i*texture.get_width()/max(1, x1-x0))
            ink.blit(texture, (x+pad, round(foot(x+.5))+lift-texture.get_height()),
                     (source, 0, 1, texture.get_height()))

    # Paved walkway between the fence and the ground floor.
    pygame.draw.polygon(ink, PAVING, [point(*p) for p in ((0, 0), (length, 0),
                                                          (length, FENCE_OUT), (0, FENCE_OUT))])
    for u in range(4, round(length), 6):
        pygame.draw.line(ink, PAVING_JOINT, point(u, 0), point(u, FENCE_OUT))
    pygame.draw.line(ink, PAVING_SHADE, point(0, .5), point(length, .5))
    flush(lambda x: line_foot(ring[0], ring[1])(x)-.5)

    # Clear canopy over the ramp, on maroon purlins from the fence to the wall.
    start, end = CANOPY_START*length, TALL_END*length
    pygame.draw.polygon(ink, CLEAR, [point(start, FENCE_OUT, FENCE_TALL), point(end, FENCE_OUT, FENCE_TALL),
                                     point(end, 0, CANOPY_WALL), point(start, 0, CANOPY_WALL)])
    pygame.draw.line(ink, CLEAR_EDGE, point(start, 0, CANOPY_WALL), point(end, 0, CANOPY_WALL))
    for u in range(round(start), round(end)+1, 9):
        pygame.draw.line(ink, MAROON, point(u, FENCE_OUT, FENCE_TALL), point(u, 0, CANOPY_WALL))
    pygame.draw.line(ink, MAROON_DARK, point(start, 0, CANOPY_WALL-1), point(end, 0, CANOPY_WALL-1))
    fence_line = tuple(point(u, FENCE_OUT)-pygame.Vector2(pad, lift) for u in (0, length))
    flush(lambda x: line_foot(*fence_line)(x)-1)

    # Short returns close the walkway at both ends of the fence.
    for u, height in ((0, FENCE_TALL), (length, FENCE_LOW)):
        a, b = ring[0]+along*u, ring[0]+along*u+out*FENCE_OUT
        shear(_bars(max(1, round(b.x)-round(a.x)), height), a, b)
        flush(line_foot(a, b))

    a, b = fence_line
    shear(_fence_texture(round(b.x)-round(a.x)), a, b)
    for fraction, glyph in zip(GLYPH_AT, _GLYPHS):
        plaque = _plaque(glyph)
        base = point(fraction*length, FENCE_OUT, DOOR+4)
        ink.blit(plaque, (round(base.x)-plaque.get_width()//2, round(base.y)-PLAQUE))
    flush(line_foot(a, b))
    return props
