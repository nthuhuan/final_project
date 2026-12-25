"""Ground surfaces between the buildings of the campus.

References: visitors' photo spheres of 2022 (the gate) and 2026 (the groves, the
great lawn and the car park by the lake), Google Street View of 2017 for the
square in front of 化工館, and the NLSC orthophoto (PHOTO2025, marked 2024).
Between 成功湖 and the basketball courts: photo spheres of 2023 (the lakeside
square, then still a building site, and the shallows) and of February 2026
(the squares of the general buildings), and Street View of 2017 for the brick
walks around 昆明湖.
In the dormitory quarter: photographs of December 2026 (the square between 清齋
and 新齋, the court of 清齋) and photo spheres of February 2026 (the cobbles
before 儒齋 and up to 學齋).
Beside the running track: Street View of 2017 (the granite slabs below the stands).
On the south campus: photo spheres of 2022 (奕園, whose ponds are a meadow by
now), February and October 2026 (荷塘 under its duckweed, the cleared hillside
behind 台積館) and the orthophoto, which shows the black netting laid there.

A shape in the 特別渲染 layer takes its surface from its name. The surfaces only
paint: walking is decided by terrain, obstacles and barriers as everywhere else.
Tiles repeat on the global art-pixel grid, so neighbouring shapes join.
"""
from functools import lru_cache
import math
from random import Random

import pygame

from .art_types import ART_SCALE, seed_for


PLAZA = "化工館廣場"
# Names in the 特別渲染 layer and the tile each of them lays.
SURFACES = {
    "樹林地面": "grove",
    "人行道": "sidewalk",
    "石板廣場": "slate",
    "植草磚地面": "grass-paver",
    "柏油地面": "road",
    "紅磚道": "brick-walk",
    "紅磚地面": "brick",
    "白方磚廣場": "white-tile",
    "灰方磚廣場": "dark-tile",
    "抿石廣場": "washed-stone",
    "黑白花紋鋪面": "harlequin",
    "黑白格地磚": "checker",
    "灰磚道": "grey-paver",
    "紅灰磚格": "plaid",
    "看台石磚": "granite",
    "疏林草地": "lawn",
    "裸土地面": "earth",
    "黑網整地": "netting",
}
WETLAND = "淺水濕地"
MARSH = "草澤"
LOTUS = "荷葉水面"
STEPS = {"白色階梯": ("#e4e1d8", "#aaa79e", "#f5f3ec"), "藍色看台": ("#5b8fc0", "#3b628f", "#8db6d8")}
GROUNDS = frozenset(SURFACES) | {PLAZA, WETLAND, MARSH, LOTUS} | frozenset(STEPS)
CLEARINGS = frozenset(("疏林草地",))   # The woods of the 山壁 layer do not grow by themselves here.
TILES = frozenset(("grove", "sidewalk", "slate", "grass-paver", "brick-walk", "brick", "white-tile",
                   "dark-tile", "washed-stone", "harlequin", "checker", "grey-paver", "plaid", "earth", "netting",
                   "granite"))
SIZE = 192

PINK = "#c69c8f"
PINK_ROW = "#b98d81"
PINK_FLECKS = ("#d0a99c", "#bb9185", "#c9a193", "#b48a7e")
BAND = "#6d6860"
BAND_LIGHT = "#8a847a"
STEP = "#dcbcae"
GREY = "#b8b4a9"

PLAZA_CENTER = 2069.0, 3537.0    # World coordinates of the mosaic drum.
RINGS = 20, 34, 48               # Radii of the three dark steps around it.


def _dab(tile, color, x, y, w=1, h=1):
    """Fill a small mark that wraps around the edges of its tile."""
    width, height = tile.get_size()
    for dx in (0, -width):
        for dy in (0, -height):
            tile.fill(color, (x % width+dx, y % height+dy, w, h))


def _grove(tile, rng):
    """Bare earth under old trees: roots, leaf litter and thin tufts of grass."""
    tile.fill("#8b7b5b")
    for _ in range(120):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        color = rng.choice(("#847453", "#93835f", "#7f7250", "#7f8357", "#889061"))
        for _ in range(34):
            _dab(tile, color, round(rng.gauss(x, 8)), round(rng.gauss(y, 5)), rng.randint(2, 5))
    for _ in range(900):
        _dab(tile, rng.choice(("#a58c5f", "#b39764", "#6f6146", "#9a7550", "#77694b")),
             rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 3))
    for _ in range(330):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        _dab(tile, "#6c7a4a", x, y, 2)
        _dab(tile, rng.choice(("#94a066", "#87955b")), x+rng.randint(-1, 1), y-1, 1)


def _sidewalk(tile, rng):
    """Pale concrete slabs, brushed and slightly uneven in tone."""
    tile.fill("#bab7ad")
    for y in range(0, SIZE, 12):
        for x in range(0, SIZE, 12):
            tile.fill(rng.choice(("#bab7ad", "#bebbb1", "#b5b2a8", "#c1beb4")), (x, y, 12, 12))
    for _ in range(700):
        _dab(tile, rng.choice(("#c9c6bc", "#adaaa0", "#b1aea4")), rng.randrange(SIZE), rng.randrange(SIZE),
             rng.randint(1, 3))
    for k in range(0, SIZE, 12):
        tile.fill("#a09d94", (k, 0, 1, SIZE))
        tile.fill("#a09d94", (0, k, SIZE, 1))


def _slate(tile, rng):
    """Irregular slabs of grey slate in pale mortar, as in front of the gate pillar."""
    cells = 24
    pitch = SIZE/cells
    sites = {(i, j): ((i+rng.uniform(.12, .88))*pitch, (j+rng.uniform(.12, .88))*pitch,
                      rng.choice(("#868d89", "#7a827f", "#92978f", "#8a8d84", "#717a79", "#9a9c93")))
             for i in range(cells) for j in range(cells)}
    for y in range(SIZE):
        for x in range(SIZE):
            near = []
            ci, cj = int(x/pitch), int(y/pitch)
            for i in range(ci-1, ci+2):
                for j in range(cj-1, cj+2):
                    sx, sy, color = sites[i % cells, j % cells]
                    sx += (i-i % cells)*pitch
                    sy += (j-j % cells)*pitch
                    near.append((math.hypot((x-sx)*.8, y-sy), color))
            near.sort()
            tile.set_at((x, y), pygame.Color("#b3b0a4" if near[1][0]-near[0][0] < .8 else near[0][1]))
    for _ in range(420):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        if tile.get_at((x, y)) != pygame.Color("#b3b0a4"):
            tile.fill(rng.choice(("#9ba19b", "#6d7573", "#a3a49a")), (x, y, rng.randint(1, 2), 1))


def _grass_paver(tile, rng):
    """Concrete lattices with a tuft of grass in every opening."""
    tile.fill("#a9a9a2")
    for y in range(0, SIZE, 4):
        shift = 2 if y//4 % 2 else 0
        for x in range(0, SIZE, 4):
            green = rng.random() < .82
            _dab(tile, rng.choice(("#7d8f5a", "#8a9b63", "#6f8250")) if green else "#8d8468", x+shift, y+1, 2, 2)
            if green and rng.random() < .35:
                _dab(tile, "#a3b073", x+shift, y+1)
    for k in range(0, SIZE, 16):
        tile.fill("#9a9a93", (k, 0, 1, SIZE))
        tile.fill("#bcbcb4", (0, k, SIZE, 1))


def _brick(tile, rng):
    """Red clay pavers, four art pixels long, in broken rows."""
    tile.fill("#a96d60")
    for y in range(0, SIZE, 3):
        shift = 2 if y//3 % 2 else 0
        for x in range(0, SIZE, 4):
            _dab(tile, rng.choice(("#a96d60", "#a2675b", "#b17668", "#ab7164", "#9b6257")), x+shift, y, 4, 3)
            _dab(tile, "#8c594f", x+shift, y, 1, 3)
        tile.fill("#93604f", (0, y+2, SIZE, 1))
    for _ in range(260):
        _dab(tile, rng.choice(("#c08a7b", "#7f5148", "#b99a86")), rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 2))


def _brick_walk(tile, rng):
    """The red pavers of the walks, parted into fields by bands of grey ones."""
    _brick(tile, rng)
    for k in range(0, SIZE, 48):
        for rect in ((k, 0, 5, SIZE), (0, k, SIZE, 5)):
            tile.fill("#9f9d96", rect)
        for u in range(0, SIZE, 5):
            tile.fill("#7f7e79", (k, u, 5, 1))
            tile.fill("#7f7e79", (u, k, 1, 5))
        for _ in range(60):
            tile.fill(rng.choice(("#b1afa7", "#8f8d87")), (k+rng.randrange(4), rng.randrange(SIZE), 1, 1))
            tile.fill(rng.choice(("#b1afa7", "#8f8d87")), (rng.randrange(SIZE), k+rng.randrange(4), 1, 1))


def _white_tile(tile, rng):
    """Small off-white tiles between dark bands, in front of 第三綜合大樓."""
    tile.fill("#cbc8c0")
    for y in range(0, SIZE, 3):
        for x in range(0, SIZE, 3):
            tile.fill(rng.choice(("#cbc8c0", "#d2cfc7", "#c4c1b9", "#cecbc4")), (x, y, 3, 3))
    for k in range(0, SIZE, 3):
        tile.fill("#aeaba4", (k, 0, 1, SIZE))
        tile.fill("#aeaba4", (0, k, SIZE, 1))
    for k in range(0, SIZE, 64):
        tile.fill("#6f6f70", (k, 0, 4, SIZE))
        tile.fill("#6f6f70", (0, k, SIZE, 4))
    for _ in range(160):
        _dab(tile, rng.choice(("#b5b0a5", "#dedbd3")), rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 3))


def _dark_tile(tile, rng):
    """Charcoal tiles in pale joints, as in the forecourt of 劉炯朗館."""
    tile.fill("#696a6b")
    for y in range(0, SIZE, 4):
        for x in range(0, SIZE, 4):
            tile.fill(rng.choice(("#696a6b", "#626465", "#717272", "#5c5e60", "#77766f")), (x, y, 4, 4))
    for k in range(0, SIZE, 4):
        tile.fill("#83837f", (k, 0, 1, SIZE))
        tile.fill("#83837f", (0, k, SIZE, 1))


def _washed_stone(tile, rng):
    """Dark exposed gravel set in cement."""
    tile.fill("#6d6b63")
    for _ in range(9500):
        tile.set_at((rng.randrange(SIZE), rng.randrange(SIZE)),
                    pygame.Color(rng.choice(("#5d5b55", "#7d7b72", "#8e8b80", "#524f4a", "#77715f", "#9b988c"))))
    for _ in range(22):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        for _ in range(60):
            _dab(tile, rng.choice(("#7c7a72", "#85827a")), round(rng.gauss(x, 8)), round(rng.gauss(y, 5)))


def _harlequin(tile, rng):
    """The lakeside square: white paving with staggered rows of dark slanted slabs."""
    tile.fill("#d9d6cd")
    for _ in range(1500):
        _dab(tile, rng.choice(("#d0cdc4", "#e3e0d8", "#c9c5bb")), rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 3))
    for y in range(0, SIZE, 8):
        for x in range(0, SIZE, 12):
            for k in range(6):
                _dab(tile, "#5b5c5f" if k % 5 else "#77787a", x+(6 if y//8 % 2 else 0)+k, y+6-k, 4, 1)


def _checker(tile, rng):
    """Black and white slabs before the door of 台達館."""
    for y in range(0, SIZE, 8):
        for x in range(0, SIZE, 8):
            dark = (x+y)//8 % 2
            tile.fill(rng.choice(("#55565a", "#4d4e53") if dark else ("#d5d2c9", "#cbc8bf")), (x, y, 8, 8))
            tile.fill("#8c8a85", (x, y, 8, 1))
            tile.fill("#8c8a85", (x, y, 1, 8))


def _grey_paver(tile, rng):
    """Square grey-brown cobbles, darker where the wheels run damp."""
    tile.fill("#8f8c84")
    for y in range(0, SIZE, 4):
        shift = 2 if y//4 % 2 else 0
        for x in range(0, SIZE, 4):
            _dab(tile, rng.choice(("#8f8c84", "#98958c", "#87847d", "#928d82", "#9d9a92")), x+shift, y, 4, 4)
            _dab(tile, "#77746d", x+shift, y, 1, 4)
        tile.fill("#77746d", (0, y, SIZE, 1))
    for _ in range(420):
        _dab(tile, rng.choice(("#a5a299", "#7d7a72", "#857b69")), rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 2))


def _plaid(tile, rng):
    """Red and grey-green pavers in stepped diamonds, two bricks to a side."""
    brick = 3
    for y in range(SIZE//brick):
        for x in range(SIZE//brick):
            a, b = (x+y)//4 % 2, (x-y)//4 % 2
            red = a == b
            color = rng.choice(("#a8736a", "#a06b62", "#b07c72") if red else ("#9a9a88", "#929281", "#a3a392"))
            tile.fill(color, (x*brick, y*brick, brick, brick))
            seam = "#875a53" if red else "#7f8071"
            tile.fill(seam, (x*brick, y*brick, brick, 1) if (x+y) % 2 else (x*brick, y*brick, 1, brick))


def _earth(tile, rng):
    """Raw orange soil: wheel ruts, clods and the first tufts of weeds."""
    tile.fill("#bd8f69")
    for _ in range(130):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        color = rng.choice(("#b58661", "#c69a75", "#b98b63", "#ae7f5c", "#c9a07c"))
        for _ in range(30):
            _dab(tile, color, round(rng.gauss(x, 11)), round(rng.gauss(y, 4)), rng.randint(3, 8))
    for _ in range(760):
        _dab(tile, rng.choice(("#d3ab88", "#a27453", "#96694b", "#c8a483")), rng.randrange(SIZE), rng.randrange(SIZE),
             rng.randint(1, 2))
    for _ in range(70):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        _dab(tile, "#7b7d4b", x, y, 3)
        _dab(tile, "#98a05f", x+rng.randint(0, 1), y-1, 1)


def _netting(tile, rng):
    """Black dust netting pegged over cleared ground, in strips that show soil between."""
    tile.fill("#57504a")
    for y in range(0, SIZE, 2):
        for x in range(y//2 % 2, SIZE, 2):
            tile.fill("#4d4742", (x, y, 1, 1))
    for _ in range(190):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        color = rng.choice(("#5f574f", "#514b46", "#665d53", "#4a4541"))
        for _ in range(14):
            _dab(tile, color, round(rng.gauss(x, 8)), round(rng.gauss(y, 3)), rng.randint(2, 6))
    for k in range(0, SIZE, 24):                     # Where two strips overlap.
        for x in range(SIZE):
            y = k+round(2*math.sin(math.tau*x/SIZE+k))
            _dab(tile, "#6f665c", x, y)
            if rng.random() < .16:
                _dab(tile, rng.choice(("#a97f60", "#96704f", "#b98e6c")), x, y+1, rng.randint(1, 5))
    for _ in range(60):
        _dab(tile, rng.choice(("#6d7a4c", "#82905a")), rng.randrange(SIZE), rng.randrange(SIZE), rng.randint(1, 2))


def _granite(tile, rng):
    """Speckled grey slabs in broken rows, as on the apron of the running track."""
    tile.fill("#a19b94")
    for y in range(0, SIZE, 8):
        shift = 8 if y//8 % 2 else 0
        for x in range(0, SIZE, 16):
            _dab(tile, rng.choice(("#a19b94", "#a7a19a", "#9b958f", "#a49d97")), x+shift, y, 16, 8)
            _dab(tile, "#868079", x+shift, y, 1, 8)
        tile.fill("#868079", (0, y, SIZE, 1))
    for _ in range(5200):
        tile.set_at((rng.randrange(SIZE), rng.randrange(SIZE)),
                    pygame.Color(rng.choice(("#b7b1a9", "#8f8983", "#c4beb5", "#837d77"))))


_PAINT = {"grove": _grove, "sidewalk": _sidewalk, "slate": _slate, "grass-paver": _grass_paver,
          "brick-walk": _brick_walk, "brick": _brick, "white-tile": _white_tile, "dark-tile": _dark_tile,
          "washed-stone": _washed_stone, "harlequin": _harlequin, "checker": _checker, "grey-paver": _grey_paver,
          "plaid": _plaid, "earth": _earth, "netting": _netting, "granite": _granite}


@lru_cache(maxsize=len(TILES))
def ground_tile(kind):
    tile = pygame.Surface((SIZE, SIZE))
    _PAINT[kind](tile, Random(seed_for("ground/"+kind)))
    return tile


def named_ground(shape, texture):
    """The surface of a named shape in its local art bounds; ``texture(kind)`` finds tiles."""
    image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), pygame.SRCALPHA)
    if shape.name == PLAZA:
        _plaza(image, shape)
        return image
    if shape.name == WETLAND:
        _wetland(image, shape)
        return image
    if shape.name in (MARSH, LOTUS):
        (_marsh if shape.name == MARSH else _lotus)(image, shape)
        return image
    if shape.name in STEPS:
        _treads(image, shape, *STEPS[shape.name])
        return image
    tile = texture(SURFACES[shape.name])
    w, h = tile.get_size()
    left, top = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE
    for y in range(-(top % h), image.get_height(), h):
        for x in range(-(left % w), image.get_width(), w):
            image.blit(tile, (x, y))
    return image


def _plaza(image, shape):
    """Pink paving that climbs in dark, curved steps around the mosaic drum."""
    rng = Random(seed_for(shape.name))
    width, height = image.get_size()
    left, top = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE
    at = lambda x, y: (round(x*ART_SCALE-left), round(y*ART_SCALE-top))
    image.fill(PINK)
    for y in range(height):
        row = y+top
        if row % 4 == 0:
            image.fill(PINK_ROW, (0, y, width, 1))
        else:
            for x in range(-(left+row//4 % 2*4) % 8, width, 8):
                image.fill(PINK_ROW, (x, y, 1, 1))
    for _ in range(width*height//22):
        image.fill(rng.choice(PINK_FLECKS), (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    cx, cy = PLAZA_CENTER
    for radius, reach, edge in zip(RINGS, (90, 90, 36), (2050, 2054, None)):
        # A dark tread with a pale nosing on its lower, inner side. The two inner
        # steps run out straight towards the road.
        for extra, color in ((0, STEP), (1, BAND), (1.5, BAND_LIGHT), (2, BAND), (2.5, BAND)):
            r = radius+extra
            line = [at(cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a)))
                    for a in range(-reach, reach+1, 3)]
            if edge is not None:
                line = [at(edge, cy-r), *line, at(edge, cy+r)]
            pygame.draw.lines(image, color, False, line)
    for k in range(6):                               # Low steps up from the road.
        x = 2034+k*2.6
        pygame.draw.line(image, BAND, at(x+.5, 3500), at(x+.5, 3570))
        pygame.draw.line(image, STEP, at(x, 3500), at(x, 3570))


def _treads(image, shape, tread, riser, nosing):
    """Long steps between the two sides of a strip.

    The first half of the outline is the lower edge, the second half the upper
    one drawn backwards, so that steps also follow a curve.
    """
    ring = [pygame.Vector2(p) for p in shape.polygons[0]]
    half = len(ring)//2
    low, high = ring[:half], ring[:-half-1:-1]
    left, top = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE
    image.fill(tread)
    width = low[half//2].distance_to(high[half//2])
    count = max(2, round(width/3.2))
    for k in range(count):
        line = [a.lerp(b, k/count)*ART_SCALE-(left, top) for a, b in zip(low, high)]
        pygame.draw.lines(image, riser, False, line, 2)
        pygame.draw.lines(image, nosing, False, [p-(0, 2) for p in line], 1)


def _wetland(image, shape):
    """Clear brown shallows: silt below, reeds, floating leaves, a rubble bank."""
    rng = Random(seed_for(shape.name))
    width, height = image.get_size()
    image.fill((128, 106, 72, 205))
    for _ in range(width*height//900):
        x, y = rng.randrange(width), rng.randrange(height)
        color = rng.choice(((112, 92, 62, 215), (146, 122, 84, 205), (118, 112, 82, 190), (104, 104, 84, 175)))
        for _ in range(26):
            image.fill(color, (round(rng.gauss(x, 14)), round(rng.gauss(y, 6)), rng.randint(3, 12), rng.randint(1, 2)))
    water = shape.mask.scale((width, height))
    inner = water.copy()
    for dx, dy in ((9, 0), (-9, 0), (0, 9), (0, -9), (6, 6), (-6, -6), (6, -6), (-6, 6)):
        inner = inner.overlap_mask(water, (dx, dy))
    bank = water.copy()
    bank.erase(inner, (0, 0))
    bank.to_surface(image, setcolor="#8b8069", unsetcolor=None)
    for _ in range(bank.count()//9):
        x, y = rng.randrange(width), rng.randrange(height)
        if bank.get_at((x, y)):
            image.fill(rng.choice(("#a89c82", "#776c58", "#968b74", "#5f5747", "#b5aa91")), (x, y, rng.randint(2, 4), rng.randint(1, 3)))

    def place(count, margin, paint):
        for _ in range(count):
            x, y = rng.randrange(margin, max(margin+1, width-margin)), rng.randrange(margin, max(margin+1, height-margin))
            if inner.get_at((x, y)):
                paint(x, y)

    def reeds(x, y):
        for _ in range(rng.randint(26, 60)):
            u, v = round(rng.gauss(x, 9)), round(rng.gauss(y, 3.5))
            tall = rng.randint(5, 11)
            image.fill(rng.choice(("#4c6b3c", "#5f8148", "#79995a", "#8fab68")), (u, v-tall, 1, tall))

    def pads(x, y):
        for _ in range(rng.randint(8, 18)):
            u, v = round(rng.gauss(x, 13)), round(rng.gauss(y, 6))
            pygame.draw.ellipse(image, "#5d7a49", (u, v+1, 6, 3))
            pygame.draw.ellipse(image, rng.choice(("#86a663", "#9ab872", "#769757")), (u, v, 6, 3))

    place(width*height//4200, 12, pads)
    place(width*height//3000, 14, reeds)


def _marsh(image, shape):
    """A pond that has grown over: a thick meadow of climbing weeds, reeds along
    its banks and a few dark pools, left clear for the water of the map below."""
    rng = Random(seed_for(shape.name))
    width, height = image.get_size()
    greens = ("#5f8a3f", "#6d9a48", "#7dab53", "#8fba61", "#527a39", "#a2c673")
    image.fill(greens[1])
    for _ in range(width*height//520):
        x, y = rng.randrange(width), rng.randrange(height)
        color = rng.choice(greens[:5])
        for _ in range(16):
            image.fill(color, (round(rng.gauss(x, 9)), round(rng.gauss(y, 4)), rng.randint(3, 8), rng.randint(1, 2)))
    for _ in range(width*height//46):                # Leaf by leaf, lit from the upper left.
        x, y = rng.randrange(width), rng.randrange(height)
        image.fill("#4a7034", (x+1, y+1, 2, 1))
        image.fill(rng.choice(greens[2:]), (x, y, rng.randint(1, 3), 1))
    meadow = shape.mask.scale((width, height))
    inner = meadow.copy()
    for dx, dy in ((26, 0), (-26, 0), (0, 22), (0, -22)):
        inner = inner.overlap_mask(meadow, (dx, dy))
    pools = pygame.Surface((width, height), pygame.SRCALPHA)
    for _ in range(max(1, width*height//52000)):
        for _ in range(60):
            x, y = rng.randrange(width), rng.randrange(height)
            if inner.get_at((x, y)):
                for _ in range(26):
                    w, h = rng.randint(10, 26), rng.randint(5, 11)
                    pygame.draw.ellipse(pools, "white", (round(rng.gauss(x, 11))-w//2, round(rng.gauss(y, 7))-h//2, w, h))
                break
    pool = pygame.mask.from_surface(pools).overlap_mask(inner, (0, 0))
    pool.to_surface(image, setcolor=(0, 0, 0, 0), unsetcolor=None)
    rim = pool.copy()
    for offset in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        rim.draw(pool, offset)
    rim.erase(pool, (0, 0))
    rim.to_surface(image, setcolor="#4a6a35", unsetcolor=None)
    for _ in range(width*height//900):
        x, y = rng.randrange(width), rng.randrange(height)
        if not meadow.get_at((x, y)) or pool.get_at((x, y)):
            continue
        dry = not inner.get_at((x, y)) and rng.random() < .55
        for _ in range(rng.randint(5, 12)):
            u, v = round(rng.gauss(x, 4)), round(rng.gauss(y, 1.5))
            tall = rng.randint(4, 10)
            color = rng.choice(("#a89a5c", "#c0b172", "#8d8148") if dry else ("#4f7a36", "#6f9c49", "#93b964"))
            image.fill(color, (u, v-tall, 1, tall))


def _lotus(image, shape):
    """Duckweed over the whole pond and rafts of lotus leaves, with gaps of water."""
    rng = Random(seed_for(shape.name))
    width, height = image.get_size()
    weed = pygame.Surface((width, height), pygame.SRCALPHA)
    for _ in range(width*height//150):
        x, y = rng.randrange(width), rng.randrange(height)
        color = rng.choice(("#93a955", "#a1b65f", "#869c4c", "#adc06b"))
        for _ in range(16):
            weed.fill(color, (round(rng.gauss(x, 13)), round(rng.gauss(y, 5)), rng.randint(2, 9), rng.randint(1, 2)))
    image.blit(weed, (0, 0))
    pond = shape.mask.scale((width, height))
    leaves = []
    for _ in range(max(3, width*height//3400)):
        x, y = rng.uniform(.12, .88)*width, rng.uniform(.12, .88)*height
        leaves += [(rng.gauss(x, 24), rng.gauss(y, 13)) for _ in range(rng.randint(14, 26))]
    for x, y in sorted(leaves, key=lambda p: p[1]):
        x, y = round(x), round(y)
        if not (4 <= x < width-10 and 6 <= y < height-6 and pond.get_at((x, y))):
            continue
        w = rng.randint(7, 11)
        lift = rng.randint(0, 4)
        image.fill("#3f6a3b", (x+w//2, y-lift, 1, lift+2))
        pygame.draw.ellipse(image, "#456f3d", (x, y-lift+1, w, w//2+1))
        pygame.draw.ellipse(image, rng.choice(("#74a352", "#86b361", "#65954a", "#97bf70")), (x, y-lift, w, w//2+1))
        image.fill("#b5d58d", (x+w//2-1, y-lift+1, 2, 1))
        if rng.random() < .05:                       # A late flower above the leaves.
            image.fill("#d98fae", (x+w//2-1, y-lift-6, 3, 3))
            image.fill("#f3c9d8", (x+w//2-1, y-lift-6, 1, 2))
