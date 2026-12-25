"""Painted lines on the campus roads, from the 路面標線 layer of map.svg.

Positions follow the NLSC orthophoto (PHOTO2025, marked 2024); colours and
patterns follow visitors' photo spheres of February and October 2026, and
Google Street View of 2016 at the crossing beside 小吃部.

The element's name chooses the pattern. A crossing is drawn as one line in the
direction people walk, a row of scooter bays as the line through their middles, a
yellow box as a closed outline, and all other markings
as the line itself. They are paint: they never change where one can walk.
"""
import math

import pygame

from .art_types import ART_SCALE


WHITE = "#d9d9cf"
YELLOW = "#d3ae55"
RED = "#a9565a"
INLAY = "#c4c0b5"      # Strips of pale stone that part the paving of a square.

CROSSING = 7.0          # World units along the traffic: about three metres.
HUMP = 4.0
BAY = 5.0, 2.5         # A scooter bay: length across the row and pitch along it.
BOX_PITCH = 14          # Art pixels between the diagonals of a yellow box.


def _offset(points, distance):
    """A parallel polyline, mitred at every bend."""
    path = [pygame.Vector2(p) for p in points]
    normals = [(b-a).normalize().rotate(90) for a, b in zip(path, path[1:]) if a != b]
    if not normals:
        return path
    joined = [normals[0]]
    for a, b in zip(normals, normals[1:]):
        middle = a+b
        joined.append(middle*(2/max(.5, middle.length_squared())))
    joined.append(normals[-1])
    return [p+n*distance for p, n in zip(path, joined)]


def _dashes(points, on, off):
    """Cut a polyline into dashes of ``on`` art pixels, ``off`` apart."""
    path = [pygame.Vector2(p) for p in points]
    travelled = 0.0
    for a, b in zip(path, path[1:]):
        length = a.distance_to(b)
        if length < 1e-6:
            continue
        start = -(travelled % (on+off))
        while start < length:
            first, last = max(0, start), min(length, start+on)
            if last > first:
                yield a.lerp(b, first/length), a.lerp(b, last/length)
            start += on+off
        travelled += length


def _bars(image, points, color, width, thick, pitch):
    """Bars across the line ``points``, each ``width`` long in the traffic's direction."""
    a, b = pygame.Vector2(points[0]), pygame.Vector2(points[-1])
    if a == b:
        return
    along = (b-a).normalize()
    side = along.rotate(90)*width/2
    count = max(1, math.floor((a.distance_to(b)+pitch-thick)/pitch))
    spare = (a.distance_to(b)-count*pitch+pitch-thick)/2
    for k in range(count):
        start = a+along*(spare+k*pitch)
        end = start+along*thick
        pygame.draw.polygon(image, color, [start-side, end-side, end+side, start+side])


def _bays(image, points):
    """One row of scooter bays: an outline and the lines that part them."""
    a, b = pygame.Vector2(points[0]), pygame.Vector2(points[-1])
    if a == b:
        return
    along = (b-a).normalize()
    side = along.rotate(90)*BAY[0]*ART_SCALE/2
    count = max(1, round(a.distance_to(b)/(BAY[1]*ART_SCALE)))
    pygame.draw.lines(image, WHITE, True, [a-side, b-side, b+side, a+side])
    for k in range(1, count):
        middle = a.lerp(b, k/count)
        pygame.draw.line(image, WHITE, middle-side, middle+side)


def _box(image, points, color):
    """A box junction: an outline and two families of diagonals inside it."""
    if len(points) < 3:
        return
    a, b = pygame.Vector2(points[0]), pygame.Vector2(points[1])
    along = (b-a).normalize()
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    frame = pygame.Rect(math.floor(min(xs))-2, math.floor(min(ys))-2,
                        math.ceil(max(xs)-min(xs))+5, math.ceil(max(ys)-min(ys))+5)
    if not frame.colliderect(image.get_rect()):
        return
    lines, inside = (pygame.Surface(frame.size, pygame.SRCALPHA) for _ in range(2))
    local = [pygame.Vector2(p)-frame.topleft for p in points]
    reach = frame.w+frame.h
    for angle in (45, -45):
        direction = along.rotate(angle)
        normal = direction.rotate(90)
        for k in range(-reach//BOX_PITCH, reach//BOX_PITCH+1):
            middle = local[0]+normal*k*BOX_PITCH
            pygame.draw.line(lines, color, middle-direction*reach, middle+direction*reach)
    pygame.draw.polygon(inside, "white", local)
    lines.blit(inside, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.lines(lines, color, True, local, 2)
    image.blit(lines, frame)


def _lettering(image, points):
    """White characters lettered on the asphalt, read along the line.

    They are too small to be legible; bars and a spine keep their rhythm.
    """
    a, b = pygame.Vector2(points[0]), pygame.Vector2(points[-1])
    if a == b:
        return
    along = (b-a).normalize()
    side = along.rotate(90)
    count = max(1, round(a.distance_to(b)/10))
    for k in range(count):
        middle = a.lerp(b, (k+.5)/count)
        at = lambda u, v: middle+along*u+side*v
        for v in ((-4, -1, 2, 5), (-4, 0, 4), (-3, 1, 4))[k % 3]:
            pygame.draw.line(image, WHITE, at(-3, v), at(3, v))
        for u in ((0,), (-3, 3), (-2, 1))[k % 3]:
            pygame.draw.line(image, WHITE, at(u, -5), at(u, 5))


def _arrow(image, points):
    """A white arrow that points along the line, as painted before the junctions."""
    a, b = pygame.Vector2(points[0]), pygame.Vector2(points[-1])
    if a == b:
        return
    along = (b-a).normalize()
    side = along.rotate(90)
    neck = b-along*min(9, a.distance_to(b)*.6)
    pygame.draw.line(image, WHITE, a, neck, 3)
    pygame.draw.polygon(image, WHITE, [b, neck+side*5, neck-side*5])


def draw_marking(image, shape, origin):
    """Paint one marking on ``image``, whose top left corner is art pixel ``origin``."""
    left, top = origin
    for line, closed in shape.lines:
        points = [(x*ART_SCALE-left, y*ART_SCALE-top) for x, y in line]
        if len(points) < 2:
            continue
        if shape.name == "黃網線":
            _box(image, points, YELLOW)
            continue
        if closed:
            points.append(points[0])
        if shape.name == "斑馬線":
            _bars(image, points, WHITE, CROSSING*ART_SCALE, 2, 5)
        elif shape.name == "機車格":
            _bays(image, points)
        elif shape.name == "減速標線":
            _bars(image, points, YELLOW, HUMP*ART_SCALE, 1, 3)
        elif shape.name == "雙黃線":
            for side in (-1, 1):
                pygame.draw.lines(image, YELLOW, False, _offset(points, side))
        elif shape.name == "紅線":
            pygame.draw.lines(image, RED, False, points)
        elif shape.name == "停止線":
            pygame.draw.lines(image, WHITE, False, points, 2)
        elif shape.name == "廣場白線":
            pygame.draw.lines(image, INLAY, False, points)
        elif shape.name == "白漆字":
            _lettering(image, points)
        elif shape.name == "白箭頭":
            _arrow(image, points)
        elif shape.name == "黃虛線":
            for a, b in _dashes(points, 8, 10):
                pygame.draw.line(image, YELLOW, a, b)
        elif shape.name == "白虛線":
            for a, b in _dashes(points, 8, 10):
                pygame.draw.line(image, WHITE, a, b)
        else:
            pygame.draw.lines(image, WHITE, False, points)
