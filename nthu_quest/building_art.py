"""Project pixel roofs and walls from the traced footprints."""
from random import Random

import pygame

from .building_styles import BUILDING_STYLES, UNKNOWN_BUILDING


WALL_COLORS = {
    "pale": "#d9dbce", "gray": "#b6c0b6", "sand": "#d3c2a2",
    "rose": "#c8a79c", "brick": "#ac7965", "stone": "#b3a48e",
}
ROOF_COLORS = {
    "blue": "#617e9c", "slate": "#68758a", "silver": "#a9babd",
    "gray": "#8a9291", "charcoal": "#575f63", "sand": "#ae977b", "green": "#749a81",
}
FLOOR_HEIGHT = 5


def shade(color, light):
    return tuple(min(255, round(channel * light)) for channel in pygame.Color(color)[:3])


def quad(image, color, origin, across, down, left, top, right, bottom):
    pygame.draw.polygon(image, color, [
        origin + across * u + down * v
        for u, v in ((left, top), (right, top), (right, bottom), (left, bottom))
    ])


def contains(ring, point):
    x, y = point
    return sum((ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay)
               for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1])) % 2


def facing_walls(rings, near):
    faces = []
    for index, ring in enumerate(rings):
        edges = list(zip(ring, ring[1:] + ring[:1]))
        area = sum(a.cross(b) for a, b in edges)
        # Even-odd courtyard contours face toward the open space inside.
        hole = sum(contains(other, ring[0]) for j, other in enumerate(rings) if j != index) % 2
        orientation = 1 if (area > 0) != bool(hole) else -1
        for a, b in edges:
            edge = b - a
            normal = pygame.Vector2(edge.y, -edge.x) * orientation
            if normal.dot(near) > 0:
                faces.append((a, b, normal.normalize()))
    return sorted(faces, key=lambda face: (face[0] + face[1]).dot(near))


def paint_wall(image, face, drop, profile, door_color=None):
    start, end, normal = face
    length = start.distance_to(end)
    across = (end - start) / length
    height = round(drop.y)
    down = drop / height
    material = WALL_COLORS[profile.wall]
    light = 0.88 + 0.15 * normal.dot(pygame.Vector2(-0.8, 0.6))
    wall = shade(material, light)
    trim = shade(material, light * 1.14)
    recess = shade("#4a6976", light)

    def strip(color, u0, v0, u1, v1):
        quad(image, color, start, across, down, u0, v0, u1, v1)

    strip(wall, 0, 0, length, height)
    strip(shade(material, light * 0.66), 0, height - 2, length, height)
    strip(trim, 0, 1, length, 2)
    if profile.windows == "blank" or length < 3:
        return
    for floor in range(profile.floors):
        top = 3 + floor * FLOOR_HEIGHT
        bottom = top + 2
        windows = profile.windows
        if windows == "lobby" and floor != profile.floors - 1:
            continue
        if windows in ("ribbon", "glass", "open", "lobby"):
            strip(recess, 1, top, length - 1, bottom)
            pitch = 9 if windows in ("open", "ribbon") else 5
            for x in range(pitch, int(length) - 1, pitch):
                strip(wall, x, top, x + 1, bottom)
            strip(trim, 0, bottom + 1, length, bottom + 1)
        else:
            pitch, width = {"balcony": (9, 6), "frame": (10, 7)}.get(windows, (6, 3))
            count = max(1, int((length - 2) // pitch))
            inset = max(1, (length - (count - 1) * pitch - width) / 2)
            for index in range(count):
                left = inset + pitch * index
                right = min(length - 1, left + width)
                strip(recess, left, top, right, bottom)
                if windows in ("balcony", "frame"):
                    strip(trim, left, bottom, right, bottom + 1)
                if windows == "frame":
                    strip(shade("#ddd9c9", light), left - 1, top - 1, left, bottom + 1)
    if door_color and length > 19:
        middle = length / 2
        strip(recess, middle - 4, height - 8, middle + 4, height - 2)
        strip(door_color, middle - 5, height - 9, middle + 5, height - 8)
        strip(trim, middle, height - 7, middle + 1, height - 2)


def paint_roof(mask, rings, profile, identifier):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    color = ROOF_COLORS[profile.roof_color]
    roof.fill(color)
    edges = (b - a for ring in rings for a, b in zip(ring, ring[1:] + ring[:1]))
    along = max(edges, key=lambda edge: edge.length_squared()).normalize()
    if along.x < 0 or (along.x == 0 and along.y < 0):
        along = -along
    across = pygame.Vector2(-along.y, along.x)
    points = [p for ring in rings for p in ring]
    us = [p.dot(along) for p in points]
    vs = [p.dot(across) for p in points]
    left, right, top, bottom = min(us), max(us), min(vs), max(vs)
    width, depth = right - left, bottom - top
    treatment = profile.roof

    def panel(fill, u0, v0, u1, v1):
        quad(roof, fill, pygame.Vector2(), along, across,
             left + width * u0, top + depth * v0, left + width * u1, top + depth * v1)

    if treatment in ("ridge", "barrel", "metal"):
        if treatment == "ridge":
            panel(shade(color, 1.19), 0, 0, 1, 0.48)
            panel(shade(color, 0.84), 0, 0.50, 1, 1)
        if treatment == "barrel":
            for band, brightness in enumerate((0.95, 1.1, 1.22, 1.25, 1.11, 0.99, 0.88, 0.8)):
                panel(shade(color, brightness), 0, band / 8, 1, (band + 1) / 8)
        for v in range(round(top) + 3, round(bottom), 5):
            pygame.draw.line(roof, shade(color, 0.92), along * left + across * v, along * right + across * v)
    else:
        for v in range(round(top) + 10, round(bottom), 15):
            pygame.draw.line(roof, shade(color, 0.93), along * left + across * v, along * right + across * v)
        if treatment in ("terrace", "garden"):
            panel(shade(color, 0.69), 0.14, 0.20, 0.86, 0.83)
            panel(shade(color, 1.22), 0.14, 0.16, 0.86, 0.75)
            panel(shade(color, 0.95), 0.19, 0.24, 0.81, 0.67)
        if treatment == "garden":
            for lo, hi in ((0.22, 0.47), (0.53, 0.78)):
                panel("#607a58", lo, 0.27, hi, 0.64)
                panel("#8fa46b", lo + 0.015, 0.28, hi - 0.015, 0.57)
        if treatment == "skylight":
            panel("#435e71", 0.26, 0.35, 0.73, 0.64)
            panel("#7d9da9", 0.28, 0.37, 0.71, 0.57)
            for u in (0.37, 0.48, 0.59):
                panel("#526e7f", u, 0.36, u + 0.012, 0.59)
        if treatment in ("parapet", "terrace", "mechanical"):
            rng = Random(identifier)
            count = 7 if treatment == "mechanical" else min(3, int(width * depth / 1400))
            fixture = pygame.Mask((8, 7), fill=True)
            if min(mask.get_size()) >= 16:
                for _ in range(count * 4):
                    if not count:
                        break
                    x = rng.randrange(3, roof.get_width() - 10)
                    y = rng.randrange(3, roof.get_height() - 9)
                    if mask.overlap_area(fixture, (x, y)) == fixture.count():
                        pygame.draw.rect(roof, shade(color, 0.64), (x + 1, y + 2, 7, 5))
                        pygame.draw.rect(roof, "#b8c0b7", (x, y, 7, 4))
                        pygame.draw.line(roof, "#869892", (x + 1, y + 2), (x + 5, y + 2))
                        count -= 1
        if treatment == "library":
            # The guide shows a curved front hall against a taller rectilinear wing.
            w, h = roof.get_size()
            pygame.draw.ellipse(roof, "#69777a", (w * 0.07, h * 0.10, w * 0.55, h * 0.61))
            pygame.draw.ellipse(roof, "#b7bdb4", (w * 0.08, h * 0.08, w * 0.51, h * 0.52))
            pygame.draw.ellipse(roof, "#778a8c", (w * 0.20, h * 0.19, w * 0.27, h * 0.25))
            panel("#c1c6bc", 0.16, 0.56, 0.88, 0.87)
            panel("#8b9c98", 0.19, 0.61, 0.85, 0.81)

    for offset, edge_color in (((-1, -1), shade(color, 0.64)), ((1, 1), shade(color, 1.45))):
        edge = mask.copy()
        edge.erase(mask, offset)
        edge.to_surface(roof, setcolor=edge_color, unsetcolor=None)
    stencil = mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    roof.blit(stencil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def draw_building(mask, bounds, polygons, name, identifier):
    profile = BUILDING_STYLES.get(name, UNKNOWN_BUILDING)
    height = 3 + FLOOR_HEIGHT * profile.floors
    drop = pygame.Vector2(height // 4, height)
    rect = bounds.union(bounds.move(-round(drop.x), -height))
    rings = [[pygame.Vector2(x - bounds.x, y - bounds.y) for x, y in ring] for ring in polygons]
    image = pygame.Surface(rect.size, pygame.SRCALPHA)
    faces = facing_walls(rings, drop)
    main_face = max(faces, key=lambda face: face[0].distance_squared_to(face[1]), default=None)
    for face in faces:
        door = None
        if face is main_face and profile.windows not in ("blank", "open"):
            door = "#745894" if name == "第四綜合大樓" else "#98a79f"
        paint_wall(image, face, drop, profile, door)
    image.blit(paint_roof(mask, rings, profile, identifier), (0, 0))
    return image, rect
