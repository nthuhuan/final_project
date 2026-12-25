"""Ren Dormitory, after the Housing Office's exterior and 1F entrance photos.

https://sthousing.site.nthu.edu.tw/p/404-1254-13650.php?Lang=zh-tw
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..flat_roof_art import CONCRETE, FlatRoof, WHITE


STOREY = 16
HEIGHT = 4 * STOREY + 4
IVORY = "#f7f5e4"
BRICK = "#b36e59"
INK = "#303e49"


def _room(wall, x, top, width, rng):
    """Wide transom over the narrow casements, with a projecting condenser."""
    mid = x + width//2
    curtain = rng.choice(("#7397a6", "#627b88", "#94a9b2", "#455e71", "#8a9991"))
    wall.fill("#878e90", (mid-3, top+4, 7, 9))
    wall.fill(IVORY, (mid-3, top+4, 7, 7))
    wall.fill(curtain, (mid-2, top+4, 5, 6))
    wall.fill(INK, (mid+1, top+4, 1, 6))
    wall.fill(IVORY, (mid, top+4, 1, 6))
    wall.fill(IVORY, (x, top, width, 5))
    wall.fill(INK, (x+1, top+1, width-2, 3))
    wall.fill("#496877", (x+1, top+2, width-2, 2))
    for col in (mid-3, mid, mid+3):
        wall.fill(IVORY, (col, top+1, 1, 3))
    wall.fill("#4b5a61", (mid-3, top+9, 7, 1))
    wall.fill("#72797c", (x+1, top+7, 5, 5))
    wall.fill("#e3e1d3", (x, top+5, 5, 5))
    wall.fill(IVORY, (x, top+5, 5, 1))
    wall.fill("#505b60", (x+1, top+6, 3, 3))
    wall.set_at((x+2, top+7), "#aeb4b1")


def _facade(edge, width, side, rng):
    wall = pygame.Surface((width, HEIGHT))
    tile, seam, light = (("#a6adb1", "#929aa2", "#c6ccca") if side else
                         ("#d7d9d2", "#c2c5c1", "#edeee4"))
    wall.fill(tile)
    for y in range(2, HEIGHT, 2):
        for x in range(y % 4, width, 4):
            wall.fill(rng.choice((seam, tile, light)), (x, y, 3, 1))
    wall.fill(light, (0, 0, width, 3))
    wall.fill(seam, (width-1, 0, 1, HEIGHT))
    for floor in range(4):
        y = 4 + floor*STOREY
        wall.fill("#804f46" if side else BRICK, (0, y+13, width, 3))
        wall.fill("#714945" if side else "#98594d", (0, y+15, width, 1))
        if edge in (14, 22):
            # Leave the final bay for the rounded stair enclosure.
            rooms = 6 if edge == 14 else 5
            span = width if edge == 14 else width-18
            for i in range(rooms):
                left, right = round(i*span/rooms), round((i+1)*span/rooms)
                _room(wall, left+1, y, right-left-2, rng)
        elif edge == 10:
            if floor in (1, 2):
                for x in range(2, width-8, 10):
                    wall.fill(IVORY, (x, y, 10, 5))
                    wall.fill(INK, (x+1, y+1, 8, 3))
                    wall.fill("#859da0", (x+1, y+2, 8, 2))
                    wall.fill(IVORY, (x+5, y+1, 1, 3))
            elif floor == 3:
                for x in range(width//2-8, width//2+8, 4):
                    wall.fill(INK, (x, y, 4, STOREY))
                    wall.fill("#516f77", (x+1, y+3, 3, 12))
                    wall.fill("#b7d1c9", (x+1, y+4, 1, 6))
        elif width >= 9:
            for x in range(2, width-6, 9):
                wall.fill(light, (x, y+1, 7, 10))
                wall.fill(INK, (x+1, y+2, 5, 8))
                wall.fill("#748e9a", (x+1, y+3, 4, 6))
                wall.fill(light, (x+3, y+2, 1, 8))
                wall.fill(light, (x, y+5, 7, 1))
    if edge in (14, 22):
        # Ribbed green awning separating the lower level from the rooms.
        for x in range(width):
            wall.fill("#364c4a", (x, HEIGHT-16, 1, 7))
            wall.fill("#76aaa0" if x % 6 else "#b1d4bf", (x, HEIGHT-16, 1, 5))
            wall.fill("#538677", (x, HEIGHT-13, 1, 1))
    return wall


def _tower():
    """Curved white tile and continuous red courses at the east end."""
    tower = pygame.Surface((18, HEIGHT+13), pygame.SRCALPHA)
    for x in range(18):
        # Continue the flat roof into the curved corner of the parapet.
        y = round(13*(1-((x-5)/13)**2)**.5)
        tone = sum(x >= edge for edge in (2, 6, 12, 16))
        tile = ("#a8b0b1", "#d1d5ce", "#e6e6da", "#bdc3c1", "#929ca3")[tone]
        band = ("#995947", BRICK, "#ce866c", "#ab6857", "#844e47")[tone]
        join = max(0, round((18-x)*.63)-4)
        tower.fill(CONCRETE, (x, join, 1, y-join))
        tower.fill("#6b6a66", (x, max(0, y-5), 1, 2))
        tower.fill(tile, (x, y, 1, HEIGHT))
        tower.fill(IVORY, (x, y-3, 1, 4))
        if x % 3 == 1:
            tower.fill(("#9aa2a6", "#c3c8c4", "#dadcd3", "#aeb6b6", "#869198")[tone],
                       (x, y+1, 1, HEIGHT-1))
        for floor in range(1, 5):
            tower.fill(band, (x, y+floor*STOREY+1, 1, 3))
    return tower


# The raised metal characters read right to left above the glass doors.
_SIGN = (
    "000010000 001000000",
    "111111111 001011110",
    "010101010 010000000",
    "101010101 110000000",
    "010111010 010000000",
    "011111110 010000000",
    "010010010 010111111",
    "011010110 010000000",
    "100010010 010000000",
)


def _lettering():
    # Raise the lettering above the tree canopy in the campus camera.
    image = pygame.Surface((20, 22), pygame.SRCALPHA)
    for x in range(19):
        top = 6 - round((x-9)*.34) + (1 if x < 9 else -1)
        for y, row in enumerate(_SIGN):
            if row[x] == "1":
                image.set_at((x+1, top+y+1), IVORY)
                image.set_at((x, top+y), INK)
    return image


def _entrance():
    image = pygame.Surface((32, 54), pygame.SRCALPHA)

    def point(x, depth, z=0):
        return round(15+x*.85+depth*.53), round(38-x*.53+depth*.85-z)

    def line(color, a, b, width=1):
        pygame.draw.line(image, color, point(*a), point(*b), width)

    for step in range(0, 12, 2):
        line("#69747b", (-8, step+1), (8, step+1), 2)
        line("#dbdaca", (-8, step), (8, step))
    for x in (-8, 8):
        for depth in (0, 5, 10):
            line("#839391", (x, depth), (x, depth, 6))
        line(IVORY, (x, 0, 5), (x, 10, 5))
        line("#773c37", (x, 0, 6), (x, 10, 6))
    line("#24677c", (-9, 0, 13), (9, 0, 13), 4)
    for x in range(-7, 8, 3):
        line("#e9cd62", (x, 0, 13), (x+1, 0, 13))
    pygame.draw.polygon(image, "#adcbc4", [point(x, d, 20) for x, d in
                                           ((-12, 0), (12, 0), (12, 5), (-12, 5))])
    for x in (-12, -6, 0, 6, 12):
        line("#485556", (x, 0, 20), (x, 5, 20))
    for d in (0, 5):
        line(INK, (-12, d, 20), (12, d, 20))
    return image


def _roof(mask, ring, rng):
    """Dark concrete, with green drying galleries along the uphill side."""
    corner = min(ring, key=lambda p: p.x)
    deck = FlatRoof(mask.get_size(), corner, (81, -49), rng)
    deck.kerb((62, 34), (200, 34))
    deck.awning(0, -2, 28, 54)
    deck.awning(133, 0, 160, 14)
    deck.vents(84, 292, 15, 13)
    deck.kerb(*[(180+17*math.cos(math.radians(a)), 34-17*math.sin(math.radians(a))) for a in range(0, 181, 15)])
    deck.kerb((14, 72), (14, 34), (20, 26), (30, 26), (36, 34), (36, 40), (50, 40))
    deck.membrane(WHITE, 60, 22, 18, 34)
    deck.tank(82, 48, 6)
    for u in (256, 272, 288):
        deck.tank(u, 44, 5)
    deck.block(200, 58, 10, 9, 4, WHITE)
    deck.block(214, 57, 9, 10, 4, WHITE)
    return deck.finish(mask)


def ren_dorm_props(shape, rings, mask):
    """Use the straight frontage, independent of how the back curve is sampled."""
    if len(rings) != 1 or len(rings[0]) < 24:
        return []
    ring = rings[0]
    start = min(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:] + ring[:start]
    if ring[1].x > ring[0].x:
        ring = ring[:1] + ring[:0:-1]
    if not (32 <= ring[11].x-ring[10].x <= 37 and
            all(78 <= ring[i+1].x-ring[i].x <= 86 for i in (14, 22))):
        return []

    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+depth)/ART_SCALE, kind, ("building", shape.id)))

    for edge, (a, b) in enumerate(zip(ring, ring[1:])):
        width = round(b.x)-round(a.x)
        if width <= 0:
            continue
        wall = _facade(edge, width, b.y > a.y, rng)
        # Project continuous courses onto the diagonal, then sort short spans
        # at ground depth so a walker can pass behind just part of the wing.
        for left in range(0, width, 4):
            cols = range(left, min(left+4, width))
            feet = [round(a.y+(b.y-a.y)*(x+.5)/width) for x in cols]
            top = min(feet)-HEIGHT-3
            strip = pygame.Surface((len(cols), max(feet)-top), pygame.SRCALPHA)
            for x, foot in enumerate(feet):
                y = foot-top-HEIGHT
                strip.fill(IVORY, (x, y-3, 1, 3))
                strip.blit(wall, (x, y), (left+x, 0, 1, HEIGHT))
            emit(strip, round(a.x)+left, top, feet[len(feet)//2])

    roof = _roof(mask, ring, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")

    door = (ring[10]+ring[11])/2
    emit(_lettering(), door.x-9, door.y-HEIGHT, ring[10].y+1)
    emit(_entrance(), door.x-15, door.y-38, ring[10].y+1)
    end = ring[23]
    emit(_tower(), end.x-18, end.y-HEIGHT, end.y+13)
    return props
