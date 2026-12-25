"""General Building IV, as seen from the campus entrance.

https://attractions.site.nthu.edu.tw/p/406-1515-186944,r8697.php
https://emi.site.nthu.edu.tw/p/412-1594-21696.php?Lang=en
https://iphd.site.nthu.edu.tw/p/406-1222-257520,r8750.php
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


HEIGHT = 44
INK = "#303948"
STEEL = "#657481"
CREAM = "#e6e3d4"
LIGHT = "#fff7dd"


def _windows(width, rng):
    """Two floors of dark transoms and recessed panels between concrete fins."""
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(CREAM)
    wall.fill("#a7aaa5", (0, HEIGHT-3, width, 3))
    bays = max(1, round(width/19.6))
    for i in range(bays):
        left, right = round(i*width/bays), round((i+1)*width/bays)
        x, w = left+3, right-left-5
        if w < 6:
            continue
        for y in (5, 25):
            wall.fill("#acb1b1", (x, y-2, w, 19))
            wall.fill("#c4c5bc", (x+1, y+12, w-1, 5))
            wall.fill(INK, (x, y, w, 11))
            for dx in range(1, w-3, 5):
                glass = rng.choice(("#65808d", "#84a2ab", "#56717f", "#9da7a0"))
                wall.fill(glass, (x+dx, y+1, 4, 2))
                wall.fill(glass, (x+dx, y+4, 4, 6))
                wall.fill("#bdd1c6", (x+dx, y+4, 3, 1))
                wall.fill("#465968", (x+dx, y+9, 4, 1))
            wall.fill(STEEL, (x-1, y+11, w+2, 2))
            wall.fill(LIGHT, (x-1, y+11, w+2, 1))
        wall.fill("#69737b", (left, 0, 3, HEIGHT))
        wall.fill("#9fa7a9", (left, 0, 2, HEIGHT))
        wall.fill("#d5d6c9", (left, 0, 1, HEIGHT))
    wall.fill(STEEL, (0, 0, width, 4))
    wall.fill(LIGHT, (0, 0, width, 1))
    wall.fill("#bdc4c1", (0, 1, width, 2))
    return wall


def _doors(wall, x, w):
    wall.fill(INK, (x, 24, w, 20))
    for dx in (x+2, x+w//2+1):
        wall.fill("#547080", (dx, 26, w//2-3, 15))
        wall.fill("#96b9bf", (dx, 26, w//2-3, 4))
        wall.fill("#7597a0", (dx, 31, 3, 9))
        wall.fill(LIGHT, (dx+w//2-5, 34, 1, 4))
    for y in (40, 42):
        wall.fill("#909697", (x-2, y, w+4, 2))
        wall.fill("#d9d8cc", (x-2, y, w+4, 1))


def _post_office(wall):
    _doors(wall, 23, 32)
    wall.fill(INK, (18, 18, 42, 8))
    wall.fill("#247053", (19, 19, 40, 6))
    wall.fill("#f4cf6b", (19, 19, 40, 1))
    # Winged postal emblem and the paired green and red street boxes.
    for i in range(3):
        wall.fill(LIGHT, (28+i*2, 20+i, 20-i*4, 1))
    wall.fill("#f4cf6b", (36, 21, 4, 4))
    for x, color, shade in ((65, "#34845d", "#265944"), (75, "#df5340", "#9b3934")):
        wall.fill(INK, (x+3, 39, 2, 5))
        wall.fill(shade, (x, 31, 8, 10))
        wall.fill(color, (x, 31, 7, 9))
        wall.fill(LIGHT, (x+1, 31, 5, 1))
        wall.fill(INK, (x+1, 33, 5, 1))
        wall.fill(CREAM, (x+2, 36, 3, 2))


def _portico(wall, center):
    # Pale steel frames with opposed diagonal braces on both storeys.
    for side in (-1, 1):
        inner, outer = center+side*11, center+side*28
        for y, end in ((5, 21), (41, 23)):
            pygame.draw.line(wall, INK, (inner, y), (outer, end), 4)
            pygame.draw.line(wall, "#749698", (inner, y), (outer, end), 2)
        for x in (outer, inner):
            wall.fill(STEEL, (x-2, 3, 5, 41))
            wall.fill("#b2c7c3", (x-2, 3, 4, 41))
            wall.fill(LIGHT, (x-2, 3, 1, 41))
            for y in range(6, 43, 6):
                wall.fill("#899d9c", (x-1, y, 3, 1))
    _doors(wall, center-9, 18)
    wall.fill("#495460", (center-32, 18, 65, 8))
    pygame.draw.polygon(wall, "#bcc8c6", [(center-29, 13), (center+29, 13),
                                         (center+33, 18), (center-33, 18)])
    wall.fill(CREAM, (center-33, 18, 67, 5))
    wall.fill(LIGHT, (center-33, 18, 67, 1))
    wall.fill("#aeada3", (center-33, 22, 67, 2))
    for dx in (-18, 17):
        wall.fill("#939995", (center+dx, 16, 2, 7))
    wall.fill(INK, (center-9, 15, 19, 9))
    # Roman numeral on the entrance plaque.
    for y in (17, 21):
        wall.fill(LIGHT, (center-6, y, 5, 1))
    wall.fill(LIGHT, (center-4, 17, 1, 5))
    pygame.draw.lines(wall, LIGHT, False, [(center, 17), (center+3, 21), (center+6, 17)])


def _shop_and_stair(wall, x):
    _doors(wall, x-8, 24)
    # Translucent canopy, slender posts and landing over the shop entrance.
    wall.fill(STEEL, (x-23, 12, 111, 5))
    for dx in range(-22, 88, 8):
        wall.fill("#b9d8d7", (x+dx, 12, 7, 4))
        wall.fill("#e6f5e7", (x+dx, 12, 4, 1))
    for dx in (32, 55, 77, 86):
        wall.fill(STEEL, (x+dx, 17, 2, 26))
        wall.fill(CREAM, (x+dx, 17, 1, 26))
    wall.fill(INK, (x-23, 17, 55, 10))
    wall.fill("#50c54c", (x-21, 19, 7, 3))
    wall.fill("#1472ca", (x-21, 22, 7, 3))
    letters = {"F": (7, 4, 6, 4, 4), "A": (2, 5, 7, 5, 5), "M": (17, 27, 21, 17, 17),
               "I": (7, 2, 2, 2, 7), "L": (4, 4, 4, 4, 7), "Y": (5, 5, 2, 2, 2),
               "R": (6, 5, 6, 5, 5), "T": (7, 2, 2, 2, 2)}
    left = x-12
    for letter in "FAMILYMART":
        rows = letters[letter]
        width = max(rows).bit_length()
        for y, bits in enumerate(rows):
            for bit in range(width):
                if bits & (1 << bit):
                    wall.set_at((left+width-1-bit, 19+y), LIGHT)
        left += width+1
    # Two flights with a short level landing. Keep the treads visible through
    # the blue-green glazing, below a continuous bright handrail.
    for i in range(28):
        dx = x+32+i*2
        y = 41-min(i, 9)-min(9, max(0, i-12))
        wall.fill(INK, (dx, y, 2, 3))
        wall.fill(CREAM, (dx, y, 2, 1))
        wall.fill("#76a5aa", (dx, y-5, 2, 5))
        wall.fill("#abcac4", (dx, y-5, 2, 2))
        if i % 4 == 0:
            wall.fill(CREAM, (dx, y-6, 1, 7))
        wall.fill(LIGHT, (dx, y-6, 2, 1))


WEST_WING = 72      # Art pixels: the wing whose newer surface is paler.


def _roof(mask, runs, rng):
    """Bare grey-white concrete, weathered in blotches, with a light coping.

    The 2024 orthophoto shows a paler west wing and rain stains along the front.
    """
    width, height = mask.get_size()
    roof = pygame.Surface((width, height), pygame.SRCALPHA)
    roof.fill("#b0ada4")
    roof.fill("#cbc8bf", (0, 0, WEST_WING, height))
    for _ in range(width*height//900):
        x, y = rng.randrange(width), rng.randrange(height)
        stain = rng.choice(("#c0bdb3", "#d6d3ca", "#bdb5a8") if x < WEST_WING else ("#a6a39a", "#bcbab1", "#a29c92"))
        for _ in range(26):
            roof.fill(stain, (round(rng.gauss(x, 9)), round(rng.gauss(y, 6)), rng.randint(2, 6), 1))
    for x in range(12, width, 20):
        roof.fill("#a5a299", (x, 0, 1, height))
    for y in range(12, height, 20):
        roof.fill("#a5a299", (0, y, width, 1))
    for _ in range(width*height//60):
        roof.fill(rng.choice(("#c6c3ba", "#a09d95")),
                  (rng.randrange(width), rng.randrange(height), 2, 1))

    inset = mask
    for color, thickness in ((STEEL, 1), (CREAM, 3), ("#88877f", 3)):
        inner = inset.copy()
        for offset in ((0, thickness), (0, -thickness), (thickness, 0), (-thickness, 0)):
            inner = inner.overlap_mask(inset, offset)
        rim = inset.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        inset = inner

    # Group the roof services over the two wings, with a louvred stair
    # headhouse above the main entrance.
    unit = pygame.Mask((36, 30), fill=True)
    for x, y in ((20, 56), (20, height-103), (width-62, 153), (width//2-16, height-55)):
        if inset.overlap_area(unit, (x, y)) != unit.count():
            continue
        roof.fill("#8c8a82", (x+4, y+6, 32, 24))
        roof.fill(STEEL, (x, y, 32, 24))
        roof.fill("#b8c0bb", (x, y, 32, 22))
        roof.fill(CREAM, (x, y, 32, 17))
        if x == width//2-16:
            roof.fill(STEEL, (x+2, y+2, 28, 13))
            for dx in range(4, 30, 4):
                roof.fill("#9db1b8", (x+dx, y+2, 2, 13))
            roof.fill(INK, (x+19, y+17, 8, 7))
            continue
        for dx in (8, 23):
            center = x+dx, y+8
            pygame.draw.circle(roof, STEEL, center, 6)
            pygame.draw.circle(roof, INK, center, 4)
            for dy in (-2, 0, 2):
                roof.fill("#8c9c9f", (x+dx-3, y+8+dy, 7, 1))
    for run in runs:
        y = run.bottom-10
        for x in range(run.x, run.right, 5):
            roof.fill("#c4d0c9", (x, y, 1, 8))
        roof.fill(INK, (run.x, y, run.width, 2))
        roof.fill("#e5e8d9", (run.x, y, run.width, 1))
    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def general_4_props(shape, mask):
    width, height = mask.get_size()
    # The long, nearly horizontal street front faces down the screen.
    # Use the actual lower edge of each mask column, including the little
    # returns facing the courtyard. Reversing the SVG winding has no effect.
    edge = mask.copy()
    edge.erase(mask, (0, -1))
    runs = sorted(edge.get_bounding_rects(), key=lambda r: (r.bottom, r.x))
    front = [r for r in runs if r.bottom >= height-8]
    if width < 328 or height < 260 or sum(r.width for r in front) < width-6:
        return []
    rng = Random(seed_for(shape.id))
    wall = _windows(width, rng)
    _post_office(wall)
    _portico(wall, width//2)
    _shop_and_stair(wall, width-91)
    roof = _roof(mask, runs, rng)
    props = []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE

    def emit(image, x, y, depth, kind):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, shape.bounds.y+depth/ART_SCALE,
                          kind, ("building", shape.id)))

    for run in runs:
        if run in front:
            panel = wall.subsurface((run.x, 0, run.width, HEIGHT))
        else:
            panel = _windows(run.width, rng)
        emit(panel, run.x, run.bottom-HEIGHT, run.bottom, "building-wall")
    for y in range(0, height, 3):
        strip = roof.subsurface((0, y, width, min(3, height-y)))
        box = strip.get_bounding_rect()
        if box:
            emit(strip.subsurface(box), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")
    return props
