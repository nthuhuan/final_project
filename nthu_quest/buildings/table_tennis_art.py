"""The old gym's inverted concrete umbrellas and five-bay entrance.

https://www.lib.nthu.edu.tw/events/2022/architecture/images/timeline197003.jpg
https://www.lib.nthu.edu.tw/events/2025/history/image/startingline_13.jpg
Roof layout from NLSC PHOTO2, level 19, column 438350, rows 224851–224852.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


HEIGHT = 60
CREAM = "#f5ecd1"
LIGHT = "#fff9df"
INK = "#354953"
SHELL = ("#849597", "#98a6a6", "#aebbb7", "#c2cbc2", "#cfd5cc",
         "#dedfce", "#edebd7", "#f8f4df", "#fffbe8")


def _roof(mask, left, bottom, top, rng):
    """Shade two rows of six saddles in the hall's own coordinate system."""
    image = mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0))
    along, across = bottom-left, top-left
    area = along.cross(across)
    for y in range(image.get_height()):
        for x in range(image.get_width()):
            if not mask.get_at((x, y)):
                continue
            dx, dy = x-left.x, y-left.y
            u = (dx*across.y-dy*across.x)/area
            v = (dy*along.x-dx*along.y)/area
            # Each shell dips at a column near the long edge. Its four
            # corners rise, leaving straight ridges between adjacent shells.
            row = min(5.999, max(0, u*6))
            a = (row % 1)*2-1
            b = min(v, 1-v)
            b = (b-.16)/(.16 if b < .16 else .34)
            slope = (1-abs(b)) * (1 if a > 0 else -1)
            cross = (1-abs(a)) * (1 if b > 0 else -1)
            if v > .5:
                cross = -cross
            tone = 4 + 3.5*slope - 1.5*cross + abs(b) - (1-abs(a))*(1-abs(b))
            if rng.randrange(12) == 0:
                tone -= 1
            color = SHELL[max(0, min(len(SHELL)-1, round(tone)))]
            if abs(a) > .94 or abs(v-.5) < .006:
                color = LIGHT
            elif abs(a) < .065 and abs(b) < .04:
                color = "#657777"
            elif abs(a) < .15 and abs(b) < .10:
                color = "#98a29b"
            image.set_at((x, y), color)
    rim = mask.copy()
    for offset in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        rim = rim.overlap_mask(mask, offset)
    edge = mask.copy()
    edge.erase(rim, (0, 0))
    edge.to_surface(image, setcolor="#828d89", unsetcolor=None)
    return image


def _window(image, x, y, width, height, panes):
    image.fill(INK, (x, y, width, height))
    image.fill("#65919b", (x+1, y+1, width-2, height-2))
    image.fill("#a6caca", (x+1, y+1, width-2, 2))
    image.fill("#466574", (x+1, y+height-3, width-2, 2))
    for i in range(1, panes):
        image.fill(INK, (x+round(i*width/panes), y, 1, height))
    image.fill(LIGHT, (x-1, y+height, width+2, 1))


def _facade(width, front):
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(CREAM if front else "#c2c3b4")
    wall.fill("#abae9c" if front else "#868e8c", (0, 24, width, 1))
    wall.fill("#9e9985", (0, 56, width, 4))
    wall.fill("#dbd5ba", (0, 56, width, 1))
    wall.fill("#626e6b", (0, 59, width, 1))
    # The five pointed clerestories are the gaps between six flared columns.
    pitch = (width-6)/5
    for i in range(5):
        x = round(3+(i+.5)*pitch)
        if front:
            _window(wall, x-7, 15, 15, 7, 4)
            wall.fill("#344d5b", (x-7, 8, 15, 8))
            for j in (-4, 0, 4):
                wall.fill("#a1a79b", (x+j, 9, 1, 7))
            wall.fill("#c8c4aa", (x-7, 16, 15, 1))
            _window(wall, x-3, 26, 7, 7, 2)
        elif i != 2:
            _window(wall, x-4, 24, 9, 9, 2)
        if i == 2:
            wall.fill(INK, (x-10, 41, 21, 16))
            for j in (-9, -4, 1, 6):
                wall.fill("#3b6067", (x+j, 44, 4, 11))
                wall.fill("#709b9c", (x+j, 45, 4, 3))
            for j in (-2, 2):
                wall.fill("#fdd68b", (x+j, 50, 1, 3))
            for y in (56, 58):
                wall.fill(LIGHT, (x-11, y, 23, 1))
        elif i in (1, 3):
            _window(wall, x-7, 44, 15, 9, 4)
        else:
            for j in (-6, 3):
                _window(wall, x+j, 43, 4, 11, 1)

    # Projecting balcony, with a white coping above a ribbed ochre fascia.
    for y, h, color in ((33, 3, LIGHT), (36, 2, "#716d59"), (38, 3, "#bf9e6f"),
                        (41, 1, "#786859"), (42, 1, "#a6a595")):
        wall.fill(color, (0, y, width, h))
    for x in range(0, width, 2):
        wall.fill("#c6bda2", (x, 36, 1, 2))
        wall.fill("#a98d69", (x, 38, 1, 3))
    for i in range(6):
        x = round(3+i*pitch)
        # Sloping concrete buttresses below the gallery.
        wall.fill("#b3ad97" if front else "#999f95", (x-1, 15, 3, 18))
        wall.fill(LIGHT if front else CREAM, (x-1, 20, 1, 13))
        wall.fill("#888b80", (x-1, 33, 2, 8))
        for y in range(41, 58):
            reach = (y-41)//3
            start = x-2-reach if front else x-2
            wall.fill("#867f70", (start, y, 5+reach, 1))
            wall.fill("#d7c8a6" if front else "#b6b39e", (start, y, 3+reach, 1))
            wall.fill(LIGHT, (start if front else x+reach, y, 2, 1))

    # The straight eave shades the underside down to each column head.
    for x in range(width):
        t = ((x-3)/pitch+.5) % 1 - .5
        depth = round(23-32*abs(t))
        if not front:
            depth = round(9+13*abs(1-2*x/width)**2)
        wall.fill("#747f80", (x, 0, 1, depth+1))
        wall.fill("#a6b0aa" if front else "#8d9a98", (x, 0, 1, depth))
        wall.fill("#d7dac9" if front else "#b8bdb3", (x, 0, 1, depth//2))
        if front and t < 0:
            wall.fill("#cbcbb8", (x, depth//2, 1, depth-depth//2))
    wall.fill(LIGHT, (0, 0, width, 2))
    wall.fill("#717c7a", (0, 2, width, 1))
    return wall


def table_tennis_props(shape, rings, mask):
    if len(rings) != 1 or len(rings[0]) != 4:
        return []
    top, left, right, bottom = sorted(rings[0], key=lambda p: p.y)
    if not (left.x < top.x < right.x and top.y < left.y < bottom.y):
        return []
    bounds = mask.get_bounding_rects()
    if len(bounds) != 1:
        return []
    width, height = mask.get_size()
    feet = {x: next(y+1 for y in reversed(range(height)) if mask.get_at((x, y)))
            for x in range(bounds[0].left, bounds[0].right, ART_SCALE)}
    corner = max(feet, key=feet.get)
    if min(corner-bounds[0].left, bounds[0].right-corner) < 120:
        return []
    roof = _roof(mask, left, bottom, top, Random(seed_for(shape.id)))
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(shape.bounds.x*ART_SCALE+x, shape.bounds.y*ART_SCALE+y))
        props.append(Prop(image, rect, shape.bounds.y+foot/ART_SCALE, kind, ("building", shape.id)))

    # Clip the first and last wall pixels to the exact raster footprint.
    # Interpolate the texture between mask samples for finer window frames.
    for begin, end in ((bounds[0].left, corner), (corner, bounds[0].right)):
        wall = _facade(end-begin, begin < corner)
        last = end-ART_SCALE
        slope = (feet[last]-feet[begin])/(last-begin)
        for x in range(begin, end, ART_SCALE):
            foot = feet[x]
            panel = pygame.Surface((ART_SCALE, HEIGHT))
            panel.fill(LIGHT)
            panel.fill("#626e6b", (0, HEIGHT-4, ART_SCALE, 4))
            for i in range(ART_SCALE):
                col = x+i-begin
                delta = round(feet[begin]+slope*(col-.5))-foot
                panel.blit(wall, (i, delta), (col, 0, 1, HEIGHT))
            emit(panel, x, foot-HEIGHT, foot, "building-wall")
    for y in range(0, height, 3):
        strip = roof.subsurface((0, y, width, min(3, height-y)))
        box = strip.get_bounding_rect()
        if box:
            emit(strip.subsurface(box).copy(), box.x, y+box.y-HEIGHT, y+box.bottom,
                 "building-roof")
    return props
