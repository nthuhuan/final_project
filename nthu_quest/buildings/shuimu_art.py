"""水木生活中心, viewed from the road beside the skating rink.

https://yushan.site.nthu.edu.tw/p/412-1518-17643.php?Lang=zh-tw
https://ipe.site.nthu.edu.tw/p/412-1300-20301.php?Lang=en
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..flat_roof_art import CREAM, FlatRoof, MOSS, PALE


HEIGHT = 54
WHITE = "#f6f5e9"
TILE = "#dcded8"
STONE = "#b2bcbf"
STEEL = "#697987"
INK = "#263544"


def _glass(wall, x, y, width, height, rng):
    """Transoms over shaded panes, with broken sky and tree reflections."""
    wall.fill(INK, (x, y, width, height))
    for dx in range(1, width-1, 5):
        w = min(4, width-dx-1)
        pane = rng.choice(("#527487", "#648691", "#425966", "#799299"))
        wall.fill(pane, (x+dx, y+1, w, height-2))
        wall.fill("#a4bfbd", (x+dx, y+2, w, 1))
        wall.fill("#364e58", (x+dx, y+height-rng.randint(4, 6), w, 3))
        wall.fill("#97afb0", (x+dx, y+5, 1, rng.randint(2, 5)))
    wall.fill(INK, (x, y+4, width, 1))


def _arch(wall, x, width, rng):
    """Clip the glazing to a stepped semicircle, leaving a recessed reveal."""
    wall.fill("#c6ccc9", (x-1, 6, width+2, 15))
    _glass(wall, x, 7, width, 14, rng)
    for dx in range(width):
        u = (2*dx+1)/width-1
        rise = round(12*(1-u*u)**.5)
        wall.fill(TILE, (x+dx, 6, 1, 12-rise))
        wall.fill(STEEL, (x+dx, 18-rise, 1, 2))
        wall.fill(INK, (x+dx, 20-rise, 1, 1))
    wall.fill(WHITE, (x-1, 21, width+2, 1))
    wall.fill(STONE, (x, 22, width, 1))


def _shop(wall, x, width, rng):
    _glass(wall, x, 30, width, 18, rng)
    mid = x+width//2
    # Projecting white frames in front of the shop windows.
    wall.fill(WHITE, (mid-6, 36, 12, 2))
    for dx in (-6, 4):
        wall.fill(TILE, (mid+dx, 38, 2, 10))
        wall.fill(STEEL, (mid+dx+2, 38, 1, 10))
    wall.fill(INK, (x-1, 30, width+2, 4))
    for i, color in enumerate(("#82c6ac", "#47a98c", "#41967f", "#33836d", "#206053", "#194c49")):
        wall.fill(color, (x-1, 26+i, width+2, 1))
    for dx in (-5, -3, 0, 1, 3, 5):
        wall.fill(WHITE, (mid+dx, 30, 1, 1))


def _wing(group, shops, rng):
    width = group[-1].right-group[0].left
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(TILE)
    for _ in range(width*2):
        wall.fill(rng.choice(("#cbd1ce", "#e7e9df")),
                  (rng.randrange(width), rng.randrange(HEIGHT), 2, 1))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill(STONE, (0, 3, width, 1))
    wall.fill(STEEL, (0, HEIGHT-2, width, 2))
    result = wall.copy()
    bays = 5 if shops else round(width/24)
    for i in range(bays):
        left, right = round(width*i/bays), round(width*(i+1)/bays)
        x, w = left+2, right-left-4
        wall.fill(WHITE, (left, 5, 1, HEIGHT-7))
        wall.fill(STONE, (left+1, 6, 1, HEIGHT-8))
        if shops:
            _arch(wall, x, w, rng)
        else:
            _glass(wall, x, 9, w, 12, rng)
            wall.fill(WHITE, (x-1, 21, w+2, 2))
            wall.fill(STONE, (x, 23, w, 1))
        if shops and i < 3:
            _shop(wall, x, w, rng)
        else:
            _glass(wall, x, 30, w, 16, rng)
            wall.fill(WHITE, (x-1, 27, w+2, 2))
            wall.fill(STEEL, (x, 29, w, 1))
            if shops or i % 3 == 1:
                wall.fill(STONE, (x+2, 37, w-3, 10))
                wall.fill(TILE, (x+2, 36, w-5, 10))
            elif i % 3 == 0:
                wall.fill("#b68156", (x+3, 35, 6, 10))
                wall.fill("#f1d69b", (x+5, 36, 2, 6))
        for dx in range(x+2, x+w, 6):
            wall.fill("#c6ccc7", (dx, 22, 1, rng.randrange(1, 4)))
        # A clipped hedge in the low tiled planter.
        for dx in range(left+1, right-1, 2):
            y = rng.randrange(43, 47)
            wall.fill("#2d5047", (dx, y, 2, 49-y))
            wall.fill(rng.choice(("#69915a", "#507752", "#7b995e")), (dx, y, 2, 2))
        wall.fill(WHITE, (left, 49, right-left, 1))
        # The native mask drops two pixels at a time. Step between bays so a
        # change of ground height never bisects a semicircle or a transom.
        center = group[0].left+(left+right)//2
        foot = next(r.bottom for r in group if r.left <= center < r.right)
        for run in group:
            start = max(left, run.left-group[0].left)
            stop = min(right, run.right-group[0].left)
            offset = foot-run.bottom
            if stop > start:
                result.blit(wall, (start, 5+offset), (start, 5, stop-start, 45))
    return result


# Two vertical columns, read from the right, on the curved entrance wall.
_LETTERS = {
    "水": ("....#....", "....#..#.", "###.#.#..", "..#.##...", "..#.#.#..",
           ".#..#.#..", ".#..#..#.", "#...#...#", "...##...."),
    "木": ("....#....", "....#....", "#########", "...###...", "..#.#.#..",
           "..#.#.#..", ".#..#..#.", "#...#...#", "....#...."),
    "生": ("....#....", "..#.#....", ".#######.", ".#..#....", "#...#....",
           "..#####..", "....#....", "....#....", "#########"),
    "活": ("#.....###", ".#.###...", "......#..", "#..######", ".#....#..",
           "...#####.", ".#.#...#.", "#..#...#.", "#..#####."),
    "中": ("....#....", "....#....", "#########", "#...#...#", "#...#...#",
           "#########", "....#....", "....#....", "....#...."),
    "心": ("...#.....", "....#....", "..#..#...", "..#......", ".##....#.",
           "#.#.....#", "#.#...#..", "..#...#..", "...###..."),
}


def _sign():
    wall = pygame.Surface((26, 50), pygame.SRCALPHA)
    for x in range(26):
        curve = max(0, 6-x)**2//6
        color = (STEEL, "#96a4ad", STONE, "#c6cece", "#d3d7d5", "#e4e6df")[min(x, 5)]
        wall.fill(color, (x, 1, 1, 48-curve))
        wall.fill(WHITE, (x, 0, 1, 2))
        wall.fill(STEEL, (x, 49-curve, 1, 1))
    for x, y, column in ((15, 3, "水木"), (5, 7, "生活中心")):
        for i, letter in enumerate(column):
            for dy, row in enumerate(_LETTERS[letter]):
                for dx, pixel in enumerate(row):
                    if pixel == "#":
                        wall.set_at((x+dx, y+10*i+dy), "#583d64")
    return wall


def _entrance(width):
    """Recessed glass doors, red LED board and pink tile stairs."""
    lobby = pygame.Surface((width, HEIGHT+19))
    lobby.fill(STONE)
    lobby.fill(TILE, (0, 0, width, 11))
    for x in range(1, width, 4):
        lobby.fill(STEEL, (x, 4, 1, 7))
    lobby.fill(WHITE, (0, 3, width, 1))
    lobby.fill(TILE, (0, 11, width, 10))
    lobby.fill(INK, (1, 22, width-2, 27))
    mid = width//2
    for x in (mid-10, mid+1):
        lobby.fill("#718d99", (x, 30, 9, 18))
        lobby.fill("#354f60", (x+1, 31, 7, 16))
        lobby.fill("#77979d", (x+2, 31, 2, 12))
    for x in (mid-3, mid+2):
        lobby.fill("#ffdc94", (x, 38, 1, 4))
    lobby.fill(WHITE, (0, 20, width, 2))
    for i, bits in enumerate(("7575", "2725", "5757", "7257", "3575", "2752")):
        for dy, row in enumerate(bits):
            for dx in range(3):
                if int(row) & 1 << dx:
                    lobby.set_at((2+i*4+dx, 24+dy), "#ff5746")
    # Small green and blue convenience store lightbox on the door jamb.
    lobby.fill(INK, (width-6, 29, 6, 8))
    for i, color in enumerate(("#39a269", WHITE, "#327da5")):
        lobby.fill(color, (width-6, 29+2*i, 6, 2))
    lobby.fill("#cbaea0", (0, 49, width, 24))
    for y in range(52, HEIGHT+19, 3):
        lobby.fill("#8a716e", (0, y, width, 2))
        lobby.fill("#eed0b7", (0, y+2, width, 1))
    return lobby


def _ramp():
    """The white loop railing descends to the right along the shopfront."""
    ramp = pygame.Surface((82, 31), pygame.SRCALPHA)
    for x in range(82):
        y = 11+x//8
        ramp.fill(STEEL, (x, y, 1, 31-y))
        ramp.fill("#b5b7b2", (x, y, 1, 8))
        ramp.fill("#899298", (x, y+8, 1, 10-x//8))
        ramp.fill(WHITE, (x, y+7, 1, 1))
    for x in range(0, 80, 4):
        y = 18+x//8
        top = y-10-(x//4 % 4)*2
        for dx in (0, 2):
            ramp.fill(STEEL, (x+dx+1, top+1, 1, y-top))
            ramp.fill(WHITE, (x+dx, top+1, 1, y-top))
        ramp.set_at((x+1, top), WHITE)
    pygame.draw.line(ramp, WHITE, (0, 12), (81, 22))
    return ramp


def _bikes():
    """Parked bicycles beneath the last arches, just past the end of the ramp."""
    image = pygame.Surface((46, 17), pygame.SRCALPHA)
    for x, y, paint in ((0, 11, "#c37443"), (15, 10, "#6297aa"), (30, 9, "#af5851")):
        pygame.draw.ellipse(image, "#656968", (x, y+2, 16, 3))
        for dx in (3, 12):
            pygame.draw.circle(image, INK, (x+dx, y), 3, 1)
        points = [(3, 0), (6, -4), (8, 0), (3, 0), (11, -4), (12, 0)]
        pygame.draw.lines(image, paint, False, [(x+i, y+j) for i, j in points])
        image.fill(INK, (x+4, y-6, 4, 2))
        image.fill(STEEL, (x+10, y-7, 1, 4))
        image.fill(INK, (x+10, y-7, 3, 1))
    return image


def _roof(mask, joints, rng):
    """Algae-dark decks, solar panels along the front and one pale expansion joint."""
    size = mask.get_size()
    deck = FlatRoof(size, (0, 0), (1, 0), rng, base=MOSS, stains=1.6)
    for x, y, w, h in ((44, 44, 34, 40), (350, 14, 26, 60)):          # Planted corners.
        for _ in range(w*h//5):
            deck.image.fill(rng.choice(("#6d7f4e", "#83965b", "#5d6f45", "#98a767")),
                            (x+rng.randrange(w), y+rng.randrange(h), rng.randint(1, 4), 1))
    middle = joints[1]
    deck.membrane(PALE, middle-6, 24, 13, size[1]-24)
    deck.block(middle-17, 58, 9, 34, 5, CREAM)
    deck.kerb((30, 131), (joints[0]-6, 124))
    deck.kerb((middle+12, 16), (joints[2]-8, 8))
    deck.kerb((joints[2]+2, 86), (joints[2]+84, 82))
    deck.solar(joints[0]-22, 107, 62, 16)
    deck.solar(middle+8, 98, 94, 38)
    deck.solar(joints[2]+12, 106, 98, 13)
    deck.block(middle+50, 14, 20, 10, 5, WHITE)
    deck.block(joints[2]-22, 96, 13, 26, 4, CREAM, slats=True)
    deck.tank(joints[0]-20, 48, 9, 5, "#7f9488")                    # The green dome on the west wing.
    for x, y in ((joints[0]-86, 80), (joints[1]+66, 60), (joints[2]+34, 62)):
        deck.block(x, y, 24, 11, 5, PALE)                            # Condensers in pairs.
        for dx in (6, 18):
            center = deck.point(x+dx, y+5, 5)
            pygame.draw.circle(deck.image, STEEL, center, 4)
            pygame.draw.circle(deck.image, INK, center, 3)
    for x in (joints[0], joints[2]):
        for dx, color in ((3, "#5b6057"), (1, STEEL), (0, WHITE)):
            pygame.draw.line(deck.image, color, (x+dx-8, 0), (x+dx, size[1]), 2)
    roof = deck.image
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    for offset, color in (((-2, -2), STONE), ((2, 2), WHITE)):
        rim = mask.copy()
        rim.erase(mask, offset)
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
    return roof


def shuimu_props(shape, mask):
    # Follow the rasterized foot of each facade. The three wide wings are
    # separated by short returns, with a projecting fin left of the doors.
    edge = mask.copy()
    edge.erase(mask, (0, -1))
    width, height = mask.get_size()
    runs = sorted((r for r in edge.get_bounding_rects() if r.bottom > height*2/3),
                  key=lambda r: r.x)
    spans = []
    for run in runs:
        if (spans and run.left == spans[-1][-1].right and
                abs(run.bottom-spans[-1][-1].bottom) <= 3):
            spans[-1].append(run)
        else:
            spans.append([run])
    if len(spans) != 8:
        return []
    west, _, fin, lobby, _, shops, _, east = spans
    door = lobby[0]
    if (door.width < 25 or fin[0].bottom != max(r.bottom for r in runs) or
            any(group[-1].right-group[0].left < 112 for group in (west, shops, east))):
        return []

    props = []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, shape.bounds.y+depth/ART_SCALE,
                          kind, ("building", shape.id)))

    rng = Random(seed_for(shape.id))
    for group in spans:
        if group is lobby:
            emit(_entrance(door.width), door.x, door.bottom-HEIGHT, door.bottom)
            continue
        left = group[0].left
        length = group[-1].right-left
        if group in (west, shops, east):
            wall = _wing(group, group is shops, rng)
        else:
            wall = pygame.Surface((length, HEIGHT))
            wall.fill(STONE)
            wall.fill(STEEL, (0, 0, 2, HEIGHT))
            wall.fill(TILE, (length-2, 0, 2, HEIGHT))
        for run in group:
            panel = wall.subsurface((run.x-left, 0, run.width, HEIGHT))
            emit(panel, run.x, run.bottom-HEIGHT, run.bottom)

    emit(_sign(), door.x-26, fin[0].bottom-50, fin[0].bottom)
    emit(_ramp(), door.right-3, door.bottom-15, door.bottom+16)
    end = shops[-1]
    emit(_bikes(), end.right-50, end.bottom-7, end.bottom+9)

    roof = _roof(mask, (fin[0].x, shops[0].x, east[0].x), rng)
    for y in range(0, height, 3):
        strip = roof.subsurface((0, y, width, min(3, height-y)))
        box = strip.get_bounding_rect()
        if box:
            emit(strip.subsurface(box), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")
    return props
