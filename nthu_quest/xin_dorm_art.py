"""信齋 A/B/C. Exterior references from the NTHU Student Housing Division.

https://sthousing.site.nthu.edu.tw/p/404-1254-13726.php?Lang=zh-tw
"""
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 13
HEIGHT = 5 * STOREY + 5
WHITE = "#faf7e6"
STONE = "#dcdccf"
SHADOW = "#848580"
INK = "#29343e"


def _bay(wall, x, y, width, ground, rng):
    """Deep reveals, dark aluminium transoms and projecting concrete sills."""
    wall.fill("#b7b5a6", (x, y, width, 12))
    wall.fill("#66675f", (x, y, width, 9))
    wall.fill(INK, (x+1, y+1, width-1, 8))
    for left, right in ((x+2, x+width//2), (x+width//2+1, x+width-1)):
        curtain = rng.choice(("#627688", "#809196", "#a09c89", "#495966", "#909c9c"))
        wall.fill("#526372", (left, y+1, right-left, 2))
        wall.fill(curtain, (left, y+4, right-left, 4))
        wall.fill("#abb8b4", (left, y+4, 1, 3))
    if ground:
        for col in range(x+1, x+width, 2):
            wall.fill("#e9e8d8", (col, y, 1, 9))
        wall.fill("#c4cec8", (x, y+4, width, 1))
    else:
        # Small off-white condensers sit on the left of each upper window.
        wall.fill("#434c51", (x+1, y+5, 6, 5))
        wall.fill("#c8cec4", (x, y+4, 6, 5))
        wall.fill(WHITE, (x, y+4, 6, 1))
        wall.fill("#556371", (x+1, y+5, 3, 3))
        wall.set_at((x+2, y+6), "#a1b3b2")
    wall.fill(WHITE, (x-1, y+9, width+1, 1))
    wall.fill("#9c9988", (x, y+10, width, 1))


def _facade(width, side, rng):
    wall = pygame.Surface((width, HEIGHT))
    base, light, dark = (("#b8bcbb", "#ced0ca", "#a3a9ab") if side else
                         (STONE, WHITE, "#c8c7bc"))
    wall.fill(base)
    for _ in range(width*2):
        wall.fill(rng.choice((light, dark)), (rng.randrange(width), rng.randrange(HEIGHT), 2, 1))
    wall.fill(light, (0, 0, width, 2))
    wall.fill(dark, (width-1, 0, 1, HEIGHT))
    wall.fill(SHADOW, (0, HEIGHT-2, width, 2))
    if width >= 22:
        bays = max(1, round((width-5)/13))
        for i in range(bays):
            x = 3+round(i*(width-5)/bays)
            end = 3+round((i+1)*(width-5)/bays)
            for floor in range(5):
                _bay(wall, x, 5+floor*STOREY, end-x-2, floor == 4, rng)
            wall.fill(light, (x-1, 4, 1, HEIGHT-6))
    elif width >= 9:
        # Exposed pipe and its mounting brackets on the narrow return walls.
        wall.fill("#737879", (2, 5, 2, HEIGHT-6))
        wall.fill("#dee0d9", (2, 5, 1, HEIGHT-6))
        for y in range(9, HEIGHT, STOREY):
            wall.fill("#757a7d", (1, y, 3, 1))
    return wall


# 信齋 on the white entrance beam of block A.
_SIGN = (
    "001001000 000010000",
    "001111111 111111111",
    "010000000 010101010",
    "010011110 101010101",
    "110000000 010111010",
    "010011110 011111110",
    "010000000 010010010",
    "010011110 011010110",
    "010010010 100010010",
    "010011110 000000000",
)


def _entry(block):
    """Project the recessed end entrance about the centre of its threshold."""
    image = pygame.Surface((36, HEIGHT+22), pygame.SRCALPHA)

    def point(u, d, z=0):
        return round(18+.55*u-.84*d), round(HEIGHT+.84*u+.55*d-z)

    def line(color, a, b):
        pygame.draw.line(image, color, point(*a), point(*b))

    # The concrete landing rises to B. A and C have flush thresholds.
    pygame.draw.polygon(image, "#92928b", [point(-10, 0), point(10, 0),
                                           point(10, 12), point(-10, 12)])
    if block == "B":
        for d in range(2, 13, 2):
            line("#606360", (-10, d), (10, d))
            line("#e1decd", (-10, d-1), (10, d-1))
    else:
        line("#bbbbae", (-10, 7), (10, 7))
    for u in (-10, 10):
        line(SHADOW, (u, 0), (u, 12))
        line(WHITE, (u, 0, 1), (u, 12, 1))
        if block == "B":
            for d in (0, 6, 12):
                line(INK, (u, d), (u, d, 7))
            line(INK, (u, 0, 6), (u, 12, 6))
            line(WHITE, (u, 0, 7), (u, 12, 7))

    # Dark double-height glazing with three stacked stairwell lights above.
    for x in range(-7, 8):
        px, foot = point(x/.55, 0)
        image.fill(STONE, (px, foot-HEIGHT+6, 1, HEIGHT-6))
        if abs(x) <= 5:
            image.fill("#202932", (px, foot-25, 1, 25))
            for z in (24, 18, 12, 6):
                if x % 3:
                    image.fill("#435865" if z > 12 else "#314450", (px, foot-z, 1, 5))
            for z in (34, 47, 60):
                image.fill(INK, (px, foot-z, 1, 7))
                if x % 4:
                    image.fill("#6d808c", (px, foot-z+1, 1, 5))
                image.fill(WHITE, (px, foot-z+7, 1, 1))
        else:
            image.fill(WHITE, (px, foot-15, 1, 2))
    for x in (-1, 1):
        image.fill("#f5d589", (18+x, HEIGHT-7+x, 1, 2))
    # Foreshorten the lettering less than the wall to keep both glyphs legible.
    for x in range(-11, 12):
        height = 13 if block == "A" else 6
        top = HEIGHT-23-height+round(x*.27)
        image.fill("#747974", (16+x, top, 1, height+2))
        image.fill(STONE, (16+x, top, 1, height))
        image.fill(WHITE, (16+x, top, 1, 2))
        if block == "A" and abs(x) <= 9:
            for y, row in enumerate(_SIGN):
                if row[x+9] == "1":
                    image.set_at((16+x, top+2+y), INK)
    if block == "A":
        # Evergreens flanking the ramp.
        for x, y in ((5, HEIGHT-1), (29, HEIGHT+15)):
            image.fill("#605246", (x-1, y-9, 2, 10))
            for k in range(4):
                top = y-13-4*k
                span = 5-k
                pygame.draw.polygon(image, "#334e41", [(x, top-7), (x-span, top+6),
                                                       (x, top+8), (x+span, top+5)])
                image.fill("#5c8052", (x-span+1, top+2, span, 3))
                image.fill("#8da561", (x-span+2, top, 2, 3))
    else:
        letter = (("1110", "1001", "1110", "1001", "1110") if block == "B" else
                  ("0111", "1000", "1000", "1000", "0111"))
        for y, row in enumerate(letter):
            for x, pixel in enumerate(row):
                if pixel == "1":
                    image.set_at((26+x, HEIGHT-5+y), INK)
    return image


def _laundry():
    """C's open drying shelter, with a shallow corrugated roof and hanging rail."""
    image = pygame.Surface((33, 49), pygame.SRCALPHA)
    for x in (2, 29):
        image.fill(INK, (x, 22-round(x*.65), 2, 27))
        image.fill("#a5aaa3", (x, 22-round(x*.65), 1, 27))
    pygame.draw.line(image, INK, (2, 27), (30, 9))
    for x, color in zip((5, 11, 17, 22), ("#ebecd9", "#5d728f", "#b7785f", "#f5f1df")):
        y = 28-round(x*.65)
        image.fill(INK, (x+1, y-1, 1, 3))
        image.fill(color, (x, y+1, 4, 6))
        image.fill(color, (x-1, y+1, 6, 2))
    pygame.draw.polygon(image, "#55665f", [(0, 17), (26, 0), (32, 7), (6, 25)])
    for x in range(1, 27, 2):
        y = 17-round(x*.65)
        pygame.draw.line(image, "#aeb9aa", (x, y), (x+5, y+6))
    pygame.draw.line(image, INK, (6, 25), (32, 8), 2)
    return image


def xin_dorm_props(shape, rings, mask, roof):
    """The three notched end walls face southwest, from A in the south to C."""
    blocks = sorted(rings, key=lambda r: min(p.y for p in r), reverse=True)
    if [len(r) for r in blocks] != [8, 8, 12]:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []
    rng = Random(seed_for(shape.id))

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+depth)/ART_SCALE, kind, ("building", shape.id)))

    for block, ring in zip("ABC", blocks):
        start = min(range(len(ring)), key=lambda i: ring[i].y)
        ring = ring[start:]+ring[:start]
        if ring[1].x > ring[0].x:
            ring = ring[:1]+ring[:0:-1]
        # Shear each complete elevation in short depth-sorted strips.
        for a, b in zip(ring, ring[1:]+ring[:1]):
            width = round(b.x)-round(a.x)
            if width <= 0:
                continue
            wall = _facade(width, b.y > a.y, rng)
            for left in range(0, width, 4):
                cols = range(left, min(left+4, width))
                feet = [round(a.y+(b.y-a.y)*x/width) for x in cols]
                top = min(feet)-HEIGHT-3
                strip = pygame.Surface((len(cols), max(feet)-top), pygame.SRCALPHA)
                for i, foot in enumerate(feet):
                    y = foot-top-HEIGHT
                    strip.fill(WHITE, (i, y-3, 1, 3))
                    strip.blit(wall, (i, y), (left+i, 0, 1, HEIGHT))
                emit(strip, round(a.x)+left, top, feet[len(feet)//2])

        door = (ring[2]+ring[5])/2
        emit(_entry(block), door.x-18, door.y-HEIGHT, ring[6].y)
        if block == "C":
            emit(_laundry(), ring[6].x-5, ring[6].y-51, ring[6].y+7)

    for offset, color in ((2, "#c2c6c4"), (-2, WHITE)):
        rim = mask.copy()
        rim.erase(mask, (0, offset))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")
    return props
