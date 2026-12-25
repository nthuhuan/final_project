"""學齋 (Dormitory Shiue): seven white storeys fanned around a curved courtyard.

Exterior references from the NTHU Student Housing Division and IMBA housing:
https://sthousing.site.nthu.edu.tw/p/404-1254-13731.php?Lang=zh-tw
https://imba.nthu.edu.tw/Shiue

Five wings radiate from a curved spine. Along the courtyard arc a concrete
canopy shades the ground floor and carries a continuous terrace railing at
the second floor; above it, stacked projecting balconies with silver railings
alternate with white bays and their window air conditioners. In front of the
spine sits the single-storey lobby, whose curved roof slab rests on a round
column. Behind it a white stair tower rises with staggered porthole windows,
the vertical 學齋 inscription and a small gabled cap.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 9
FLOORS = 7
PARAPET = 4
HEIGHT = PARAPET + FLOORS*STOREY + 2  # Seven storeys, parapet and stone plinth.
CROWN = 9    # Gabled cap of the porthole tower above the parapet.
LOBBY = 18   # The tall single-storey lobby, including its roof slab.
TOWER_DEPTH = 14

WHITE = "#ece9e0"
WHITE_LIGHT = "#f8f6ef"
WHITE_SHADE = "#c9c6bc"
STONE = "#98948b"
STONE_DARK = "#77746d"
STONE_LIGHT = "#b3afa5"
RECESS = "#4c5257"
RECESS_DARK = "#363b40"
RAIL = "#d9dede"
BALUSTER = "#8c969a"
SLAB = "#f5f3eb"
SLAB_SHADE = "#a5a299"
FRAME = "#3d4850"
GLASS = "#6c8893"
GLASS_LIGHT = "#a9c2c6"
PORTHOLE = "#3c4b55"
AC = "#e8e6de"
AC_SHADE = "#9f9c94"
FASCIA = "#98938a"
FASCIA_LIGHT = "#dcd8cd"
SOFFIT = "#6f6c66"
LETTER = "#47453f"
LIT = "#ecd39a"
CONCRETE = "#c3bfb5"

# 學 / 齋 at eleven pixels square, stacked down the tower as on the real wall.
_GLYPHS = (
    (".##.#.#.##.",
     ".#...#...#.",
     ".##.#.#.##.",
     ".##.....##.",
     "###########",
     "#.........#",
     "..#######..",
     "......#....",
     "###########",
     ".....#.....",
     "...###....."),
    (".....#.....",
     ".#########.",
     "...#.#.#...",
     "###.###.###",
     "..##.#.##..",
     ".#.#####.#.",
     "...#...#...",
     "...#####...",
     "...#...#...",
     "..#..#..#..",
     ".#...#...#."),
)


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return PARAPET + (FLOORS-1-floor)*STOREY


def _base(image, x0, x1, rng):
    """Smooth white render with its parapet coping and stone plinth."""
    width = x1-x0
    image.fill(WHITE, (x0, 0, width, HEIGHT))
    for _ in range(width*4):
        x, y = rng.randrange(x0, x1), rng.randrange(PARAPET, HEIGHT-3)
        image.fill(rng.choice(("#e2dfd5", "#f3f1ea")), (x, y, min(2, x1-x), 1))
    image.fill(WHITE_LIGHT, (x0, 0, width, 1))
    image.fill(WHITE_SHADE, (x0, PARAPET-1, width, 1))
    for floor in range(1, FLOORS):
        image.fill("#e0ddd3", (x0, _top(floor)+STOREY-1, width, 1))
    image.fill(STONE, (x0, HEIGHT-3, width, 2))
    image.fill(STONE_LIGHT, (x0, HEIGHT-3, width, 1))
    for x in range(x0+2, x1, 5):
        image.fill(STONE_DARK, (x, HEIGHT-2, 1, 1))
    image.fill("#5f5c56", (x0, HEIGHT-1, width, 1))


def _balcony(image, x0, x1, top, rng):
    """A projecting balcony: sliding door, silver railing and slab edge."""
    width = x1-x0
    if width < 3:
        return
    image.fill(RECESS, (x0, top, width, 7))
    image.fill(RECESS_DARK, (x0, top, width, 1))
    glass = LIT if rng.random() < .04 else rng.choice((GLASS, "#5d7882", "#7894a0"))
    image.fill(FRAME, (x0+1, top+1, width-2, 5))
    image.fill(glass, (x0+1, top+2, width-2, 4))
    image.fill(GLASS_LIGHT if glass != LIT else "#fff0c4", (x0+1, top+2, 1, 1))
    if width >= 6:
        image.fill(FRAME, (x0+width//2, top+1, 1, 5))
    # Railing in front of the door, then the slab and its shaded soffit.
    image.fill(RAIL, (x0, top+4, width, 1))
    for x in range(x0, x1, 2):
        image.fill(BALUSTER, (x, top+5, 1, 2))
    image.fill(SLAB, (x0, top+7, width, 1))
    image.fill(SLAB_SHADE, (x0, top+8, width, 1))
    image.fill("#bab6ac", (x1-1, top+4, 1, 4))


def _window(image, x0, x1, top, rng, *, unit=True):
    """Dark-framed window with a hanging air conditioner below its sill."""
    width = x1-x0
    if width < 3:
        return
    lit = rng.random() < .03
    image.fill(FRAME, (x0, top+1, width, 4))
    image.fill(LIT if lit else rng.choice((GLASS, "#5f7d88")), (x0+1, top+2, width-2, 2))
    image.fill("#fff0c4" if lit else GLASS_LIGHT, (x0+1, top+2, 1, 1))
    image.fill(WHITE_LIGHT, (x0, top+5, width, 1))
    if unit:
        size = min(3, width)
        left = x0 if rng.randrange(2) else x1-size
        image.fill(AC, (left, top+6, size, 2))
        image.fill(AC_SHADE, (left, top+7, size, 1))
        image.set_at((left+size//2, top+6), "#b9b6ad")


def _modules(width, pitch):
    count = max(1, round(width/pitch))
    return [(round(i*width/count), round((i+1)*width/count)) for i in range(count)]


def _wing(width, rng):
    """Long wing side: columns of balconies between white window bays."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _base(image, 0, width, rng)
    for m0, m1 in _modules(width, 14):
        span = m1-m0
        balcony = (m0+1, m0+1+min(7, span-5)) if span >= 9 else None
        window = (balcony[1]+2 if balcony else m0+2, m1-1)
        for floor in range(FLOORS):
            top = _top(floor)
            if floor and balcony:
                _balcony(image, *balcony, top, rng)
            elif balcony:
                _window(image, *balcony, top, rng, unit=False)
            _window(image, *window, top, rng, unit=floor > 0)
    return image


def _arc(width, rng):
    """Courtyard frontage: ground-floor arcade under a long terrace canopy."""
    image = _wing(width, rng)
    upper, ground = _top(1), _top(0)
    # Continuous second-floor terrace railing standing on the canopy slab.
    image.fill(RAIL, (0, upper+4, width, 1))
    image.fill(WHITE_LIGHT, (0, upper+3, width, 1))
    for x in range(0, width, 2):
        image.fill(BALUSTER, (x, upper+5, 1, 2))
    image.fill(SLAB, (0, upper+7, width, 1))
    image.fill(FASCIA, (0, upper+8, width, 1))
    image.fill(_tone(FASCIA, .85), (0, ground, width, 1))
    image.fill(SOFFIT, (0, ground+1, width, 1))
    # The shaded arcade wall behind the canopy columns.
    image.fill("#bdb9af", (0, ground+2, width, HEIGHT-3-ground-2))
    for m0, m1 in _modules(width, 13):
        span = m1-m0
        kind = rng.choice(("door", "window", "window", "board"))
        x0, x1 = m0+3, m1-1
        if x1-x0 >= 3:
            if kind == "door":
                image.fill("#4b4440", (x0, ground+2, min(5, x1-x0), HEIGHT-3-ground-2))
                image.fill("#5f7a83", (x0+1, ground+3, min(5, x1-x0)-2, HEIGHT-3-ground-3))
                image.fill(GLASS_LIGHT, (x0+1, ground+3, 1, 1))
            else:
                image.fill(FRAME, (x0, ground+2, x1-x0, 4))
                image.fill("#576f78", (x0+1, ground+3, x1-x0-2, 2))
                if kind == "board":
                    for x in range(x0+1, x1-1, 2):
                        image.set_at((x, ground+3), rng.choice(("#f2efe3", "#e7c96a", "#d78f7d")))
        if span >= 4:
            image.fill(WHITE, (m0, ground+1, 2, HEIGHT-3-ground-1))
            image.fill(WHITE_LIGHT, (m0, ground+1, 1, HEIGHT-3-ground-1))
    return image


def _plain(width, rng):
    """Stair halls and short returns: a narrow column of landing windows."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _base(image, 0, width, rng)
    if width >= 5:
        x = width//2-1
        for floor in range(FLOORS):
            top = _top(floor)
            image.fill(FRAME, (x, top+2, 2, 4))
            image.fill(GLASS, (x, top+3, 2, 2))
    return image


def _porthole(image, cx, cy, radius):
    """Round window in a raised white ring, lit on the upper left."""
    for dy in range(-radius-1, radius+2):
        for dx in range(-radius-1, radius+2):
            distance = (dx*dx+dy*dy)**.5
            if distance <= radius-.3:
                color = "#8fb0b8" if dx+dy <= -radius+.5 else PORTHOLE
                if dx > 0 and dy > 0:
                    color = "#2f3a42"
            elif distance <= radius+.7:
                color = WHITE_SHADE if dx+dy > 0 else WHITE_LIGHT
            else:
                continue
            image.set_at((cx+dx, cy+dy), color)


def _tower(width, rng):
    """The porthole stair tower behind the lobby, with its gabled cap."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _base(image, 0, width, rng)
    image.fill(WHITE_LIGHT, (0, 0, 1, HEIGHT-3))
    image.fill(WHITE_SHADE, (width-1, 1, 1, HEIGHT-4))
    for floor in range(FLOORS):
        top = _top(floor)
        # Large portholes, smaller staggered ones and tiny square lights.
        _porthole(image, 6, top+4, 3)
        _porthole(image, 13, top+6, 2)
        image.fill(FRAME, (17, top+2, 2, 3))
        image.fill(GLASS, (17, top+3, 2, 1))
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    image.set_at((width-12+x, _top(5)+1+g*13+y), LETTER)
    crown = pygame.Surface((width+2, CROWN), pygame.SRCALPHA)
    middle = (width+2)//2
    crown.fill(FASCIA_LIGHT, (0, CROWN-3, width+2, 1))
    crown.fill(FASCIA, (0, CROWN-2, width+2, 1))
    crown.fill(SOFFIT, (1, CROWN-1, width, 1))
    for row in range(CROWN-3):
        half = round(3+(middle-4)*row/(CROWN-4))
        crown.fill(WHITE, (middle-half, row, 2*half, 1))
        crown.set_at((middle-half, row), FASCIA_LIGHT)
        crown.set_at((middle+half-1, row), FASCIA)
    crown.fill(WHITE_LIGHT, (middle-3, 0, 6, 1))
    crown.fill(PORTHOLE, (middle-1, 3, 2, 2))
    return image, crown


def _gable_roof(width):
    """The cap's two roof planes, running back over the tower's depth."""
    size = width+2
    image = pygame.Surface((size, TOWER_DEPTH+CROWN), pygame.SRCALPHA)
    middle, eave = size//2, CROWN-3
    pygame.draw.polygon(image, "#dbd7cc", [(0, TOWER_DEPTH+eave), (middle, TOWER_DEPTH),
                                            (middle, 0), (0, eave)])
    pygame.draw.polygon(image, "#aba79d", [(middle, TOWER_DEPTH), (size-1, TOWER_DEPTH+eave),
                                            (size-1, eave), (middle, 0)])
    pygame.draw.line(image, WHITE_LIGHT, (middle, 0), (middle, TOWER_DEPTH))
    pygame.draw.line(image, FASCIA, (0, eave), (middle, 0))
    pygame.draw.line(image, "#8a867d", (middle, 0), (size-1, eave))
    return image


def _lobby(kind, width, rng):
    """The single-storey lobby under its thick, overhanging roof slab."""
    image = pygame.Surface((width, LOBBY), pygame.SRCALPHA)
    image.fill("#e3dfd5")
    for _ in range(width*2):
        image.set_at((rng.randrange(width), rng.randrange(4, LOBBY-3)), "#d6d2c7")
    image.fill(FASCIA_LIGHT, (0, 0, width, 1))
    image.fill(FASCIA, (0, 1, width, 3))
    image.fill(_tone(FASCIA, .82), (0, 3, width, 1))
    image.fill(SOFFIT, (0, 4, width, 1))
    image.fill(STONE, (0, LOBBY-3, width, 2))
    image.fill(STONE_LIGHT, (0, LOBBY-3, width, 1))
    image.fill("#5f5c56", (0, LOBBY-1, width, 1))
    if kind == "entrance" and width >= 16:
        # Notice-board window and the red house sign.
        image.fill(FRAME, (2, 6, 7, 7))
        image.fill("#6e8a92", (3, 7, 5, 5))
        for x, y, color in ((3, 8, "#f2efe3"), (5, 7, "#e7c96a"), (6, 9, "#f2efe3"),
                            (4, 10, "#9cc3d8"), (7, 8, "#d78f7d")):
            image.set_at((x, y), color)
        porch = width-14
        image.fill("#b8473f", (porch-3, 7, 2, 3))
        image.fill("#f0e2c8", (porch-3, 8, 2, 1))
        # Glass doors deep in the shaded porch under the slab's curved corner.
        image.fill("#8e8a82", (porch, 5, width-porch, LOBBY-8))
        image.fill("#7a7770", (porch, 5, width-porch, 1))
        image.fill(FRAME, (porch+2, 6, 7, LOBBY-9))
        image.fill("#4f6c75", (porch+3, 7, 5, LOBBY-10))
        image.fill(GLASS_LIGHT, (porch+3, 7, 1, 2))
        image.fill(FRAME, (porch+5, 7, 1, LOBBY-10))
        image.set_at((porch+1, 6), "#ffe3a0")
        # Round column holding up the corner of the roof slab.
        image.fill(WHITE, (width-4, 5, 4, LOBBY-8))
        image.fill(WHITE_LIGHT, (width-4, 5, 1, LOBBY-8))
        image.fill(WHITE_SHADE, (width-1, 5, 1, LOBBY-8))
        image.fill(STONE, (width-4, LOBBY-3, 4, 2))
    elif kind == "lounge" and width >= 12:
        # The lounge's round picture window between two narrow lights.
        middle = width//2
        _porthole(image, middle, 9, 4)
        for x in (2, width-4):
            image.fill(FRAME, (x, 6, 2, 7))
            image.fill(GLASS, (x, 7, 2, 5))
    elif kind == "window" and width >= 8:
        for x0, x1 in _modules(width, 9):
            if x1-x0 >= 5:
                image.fill(FRAME, (x0+1, 6, x1-x0-2, 7))
                image.fill("#61808a", (x0+2, 7, x1-x0-4, 5))
                image.fill(GLASS_LIGHT, (x0+2, 7, 1, 1))
                image.fill(FRAME, (x0+2, 9, x1-x0-4, 1))
    elif kind == "curve":
        for x in range(1, width-1, 4):
            image.fill(FRAME, (x, 6, 2, 7))
            image.fill(GLASS, (x, 7, 2, 5))
    return image


# Facade programmes by canonical edge, counted around the traced footprint.
_TALL = {13: "wing", 25: "wing", 35: "wing", 84: "wing", 37: "tower",
         **{edge: "arc" for edge in range(50, 78)}}
_LOBBY = {40: "curve", 41: "curve", 42: "entrance", 44: "lounge", 46: "window", 47: "window"}
_CHECKS = ((0, (7.2, 17.8)), (20, (279.2, 57.2)), (35, (377.5, 244.5)), (36, (286.5, 253.2)),
           (37, (288.2, 265.5)), (42, (316.0, 346.0)), (50, (254.0, 269.5)))


def _normalized(rings):
    """The single traced ring, clockwise on screen, numbered from its long
    southern wing face at edge 35. None if the footprint changed."""
    if len(rings) != 1 or len(rings[0]) != 87:
        return None
    ring = [pygame.Vector2(p) for p in rings[0]]
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) < 0:
        ring.reverse()
    longest = max(range(87), key=lambda i: ring[i].distance_squared_to(ring[(i+1) % 87]))
    shift = (longest-35) % 87
    ring = ring[shift:]+ring[:shift]
    if any(ring[i].distance_to(p) > 3 for i, p in _CHECKS):
        return None
    return ring


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _fits(safe, base):
    w, h = safe.get_size()
    if not (0 <= base.left and base.right < w and 0 <= base.top and base.bottom < h):
        return False
    return safe.overlap_area(pygame.Mask(base.size, fill=True), base.topleft) == base.w*base.h


def _box(roof, safe, center, size, height):
    """A white rooftop stair hall, only where it fits the roof."""
    base = pygame.Rect(round(center.x-size[0]/2), round(center.y-size[1]/2), *size)
    if not _fits(safe, base):
        return False
    roof.fill("#8a867f", base.move(3, 2))
    front = pygame.Rect(base.x, base.bottom-height, base.w, height)
    roof.fill(WHITE, front)
    roof.fill(WHITE_SHADE, (front.right-2, front.y, 2, front.h))
    roof.fill(FRAME, (front.x+3, front.bottom-5, 3, 5))
    roof.fill(GLASS, (front.x+4, front.bottom-4, 1, 2))
    raised = base.move(0, -height)
    roof.fill("#aeaa9f", raised)
    roof.fill("#bdb9ae", raised.inflate(-4, -4))
    pygame.draw.rect(roof, WHITE_LIGHT, raised, 1)
    roof.fill(WHITE_SHADE, (raised.x, raised.bottom-1, raised.w, 1))
    return True


def _condenser(roof, safe, center):
    """A small air-conditioning condenser on the lobby's flat roof."""
    base = pygame.Rect(round(center.x)-5, round(center.y)-3, 11, 7)
    if not _fits(safe, base):
        return
    roof.fill("#85817a", base.move(2, 2))
    roof.fill("#9a9890", (base.x, base.bottom-3, base.w, 3))
    raised = base.move(0, -3)
    roof.fill("#d8d8d0", raised)
    pygame.draw.rect(roof, "#9a9890", raised, 1)
    for x in (raised.x+3, raised.x+7):
        pygame.draw.circle(roof, "#5c6468", (x, raised.centery), 2)
        roof.set_at((x, raised.centery), "#b7bdbd")


def _tanks(roof, safe, center):
    w, h = safe.get_size()
    for i in range(3):
        x, y = round(center.x-13+i*9), round(center.y)
        if not all(0 <= px < w and 0 <= py < h and safe.get_at((px, py))
                   for px, py in ((x, y-6), (x+8, y-6), (x+1, y+7), (x+8, y+7))):
            continue
        pygame.draw.ellipse(roof, "#77786f", (x+1, y+2, 8, 6))
        roof.fill("#aeb2ad", (x, y-3, 8, 6))
        pygame.draw.ellipse(roof, "#dadcd6", (x, y-6, 8, 6))
        pygame.draw.ellipse(roof, "#f4f6f1", (x+2, y-5, 3, 2))


def _roof(mask, ring, rng):
    """Flat concrete roofs: coping, drains, stair halls and water tanks."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(CONCRETE)
    w, h = roof.get_size()
    for x in range(5, w, 12):
        roof.fill("#bab6ab", (x, 0, 1, h))
    for y in range(7, h, 12):
        roof.fill("#b8b4a9", (0, y, w, 1))
    for _ in range(w*h//30):
        x, y = rng.randrange(w), rng.randrange(h)
        roof.fill(rng.choice(("#cfcbc1", "#b0aca2")), (x, y, rng.randint(1, 2), 1))
    eroded = mask
    for color in ("#f5f2ea", "#dcd8ce", "#8f8b84"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    safe = mask
    for _ in range(5):
        safe = _erode(safe)
    # Stair halls where the wings meet the curved spine.
    for a, b, size in ((ring[5], ring[72], (14, 10)), (ring[18], ring[63], (12, 9)),
                       (ring[26], ring[56], (14, 10)), (ring[85], ring[83], (10, 8))):
        _box(roof, safe, a.lerp(b, .5), size, 7)
    # Water tanks on the far ends of the wings.
    _tanks(roof, safe, ring[31].lerp(ring[29], .5).lerp(ring[35], .5))
    _tanks(roof, safe, ring[1].lerp(ring[84], .35))
    _tanks(roof, safe, ring[22].lerp(ring[25], .45))
    roof.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def _lobby_roof(mask, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#bcb8ad")
    w, h = roof.get_size()
    for _ in range(w*h//40):
        roof.set_at((rng.randrange(w), rng.randrange(h)), rng.choice(("#c9c5ba", "#aca89e")))
    eroded = mask
    for color in (FASCIA_LIGHT, "#cdc9be", "#9b978d"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    safe = mask
    for _ in range(5):
        safe = _erode(safe)
    if safe.count():
        x, y = safe.centroid()
        for dx, dy in ((-8, -6), (6, 4)):
            _condenser(roof, safe, pygame.Vector2(x+dx, y+dy))
    roof.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def xue_dorm_props(shape, rings, mask):
    ring = _normalized(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    key = ("building", shape.id)
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, key))

    # The lobby is cut from the spine along the porthole tower's front wall.
    corner = pygame.Vector2(ring[50].x+2, ring[37].y)
    outline = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(outline, "white", [corner]+ring[37:51])
    tall = mask.copy()
    tall.erase(pygame.mask.from_surface(outline), (0, 0))
    # Raster slivers along the lobby's outline stay low with the lobby.
    tall = tall.connected_component()
    lobby = mask.copy()
    lobby.erase(tall, (0, 0))
    tall_ring = list(enumerate(ring))[:38]+[("corner", corner)]+list(enumerate(ring))[50:]
    lobby_ring = [("corner", corner)]+list(enumerate(ring))[37:51]

    def wall(a, b, texture, height, tone, raised, columns=None):
        x0, x1 = round(b.x), round(a.x)
        if x1 <= x0:
            return []
        width = x1-x0
        length = a.distance_to(b)
        feet = [round(b.y+(a.y-b.y)*(i+.5)/width) for i in range(width)]
        top = min(feet)-height
        image = pygame.Surface((width, max(feet)-top), pygame.SRCALPHA)
        for i, foot in enumerate(feet):
            column = columns(x0+i) if columns else min(texture.get_width()-1,
                                                        int((i+.5)*length/width))
            image.blit(texture, (i, foot-height-top), (column, 0, 1, height))
        value = round(255*tone)
        image.fill((value, value, value), special_flags=pygame.BLEND_RGB_MULT)
        # A wall never shows through this building's own roof at its height.
        visible = pygame.mask.from_surface(image)
        visible.erase(raised, (-x0, -height-top))
        image.blit(visible.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
                   (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # Short strips sort against walkers at each column's own foot.
        for left in range(0, width, 4):
            strip = pygame.Rect(left, 0, min(4, width-left), image.get_height())
            box = image.subsurface(strip).get_bounding_rect().move(strip.topleft)
            if box:
                emit(image.subsurface(box).copy(), x0+box.x, top+box.y,
                     feet[left+strip.width//2], "building-wall")
        return feet

    def tone(a, b):
        normal = pygame.Vector2(b.y-a.y, a.x-b.x).normalize()
        return 1-.17*max(0, normal.x)-.04*max(0, -normal.x)

    edges = list(zip(tall_ring, tall_ring[1:]+tall_ring[:1]))
    arc = [(a, b) for (label, a), (_, b) in edges if _TALL.get(label) == "arc" and b.x < a.x]
    left = min(round(b.x) for a, b in arc)
    arc_texture = _arc(max(round(a.x) for a, b in arc)-left, rng)
    for (label, a), (_, b) in edges:
        if a.distance_squared_to(b) < 1 or round(b.x) >= round(a.x):
            continue
        kind = _TALL.get(label, "plain")
        if kind == "arc":
            wall(a, b, arc_texture, HEIGHT, tone(a, b), tall,
                 columns=lambda x: min(arc_texture.get_width()-1, max(0, x-left)))
        elif kind == "tower":
            texture, crown = _tower(round(a.x)-round(b.x), rng)
            feet = wall(a, b, texture, HEIGHT, 1, tall)
            # The cap stands above the roof plane, so it is part of the tower.
            foot = max(feet)
            emit(_gable_roof(texture.get_width()), round(b.x)-1,
                 foot-HEIGHT-CROWN-TOWER_DEPTH, foot-.5, "building-wall")
            emit(crown, round(b.x)-1, foot-HEIGHT-CROWN, foot, "building-wall")
        else:
            length = round(a.distance_to(b))
            build = _wing if kind == "wing" or length >= 24 else _plain
            wall(a, b, build(max(2, length), rng), HEIGHT, tone(a, b), tall)
    for (label, a), (_, b) in zip(lobby_ring, lobby_ring[1:]+lobby_ring[:1]):
        if label in _LOBBY and round(b.x) < round(a.x):
            texture = _lobby(_LOBBY[label], max(2, round(a.distance_to(b))), rng)
            wall(a, b, texture, LOBBY, tone(a, b), lobby)

    for surface, raised in ((_roof(tall, ring, rng), HEIGHT), (_lobby_roof(lobby, rng), LOBBY)):
        for y in range(0, surface.get_height(), 3):
            row = surface.subsurface((0, y, surface.get_width(), min(3, surface.get_height()-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y-raised+box.y, y+box.bottom,
                     "building-roof")
    return props
