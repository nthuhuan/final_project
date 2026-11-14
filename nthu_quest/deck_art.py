"""Wooden planks laid across the local direction of an authored walkway."""
import math

import pygame

from .art_types import ART_SCALE as S, seed_for


def _segments(shape):
    segments = []
    for points, closed in shape.lines:
        if closed:
            continue
        distance = 0.0
        for first, last in zip(points, points[1:]):
            a, b = pygame.Vector2(first), pygame.Vector2(last)
            length = a.distance_to(b)
            if length > 1e-8:
                direction = (b-a)/length
                segments.append((a.x, a.y, direction.x, direction.y, length, distance))
                distance += length
    if segments:
        return segments
    # Filled decks have a long axis rather than an open centerline. Use the
    # traced edge direction instead of turning their perimeter into a walkway.
    edges = [pygame.Vector2(b)-a for points, _ in shape.lines
             for a, b in zip(points, points[1:]) if pygame.Vector2(b).distance_squared_to(a) > 1e-8]
    direction = max(edges, key=lambda p: p.length_squared()).normalize() if edges else pygame.Vector2(1, 0)
    center = pygame.Vector2(shape.bounds.topleft)+shape.mask.centroid()
    return [(center.x, center.y, direction.x, direction.y, max(shape.bounds.size), 0.0)]


def deck_image(shape):
    """Bake a small local image once, retaining full SVG masks and round caps.

    Plank joints use cumulative path distance, while wood grain runs across
    each plank. Because this is evaluated in world coordinates, bends rotate
    the boards and cached map chunks never reset their texture phase.
    """
    size = shape.bounds.w*S, shape.bounds.h*S
    image = pygame.Surface(size, pygame.SRCALPHA)
    mask = shape.mask.scale(size)
    segments = _segments(shape)
    salt = seed_for((shape.id, "directional-deck"))
    bases = ((148, 120, 82), (156, 127, 87), (161, 132, 91), (152, 124, 84))
    for y in range(size[1]):
        py = shape.bounds.y+(y+.5)/S
        for x in range(size[0]):
            if not mask.get_at((x, y)):
                continue
            px = shape.bounds.x+(x+.5)/S
            nearest = math.inf
            along = across = 0.0
            for ax, ay, ux, uy, length, offset in segments:
                dx, dy = px-ax, py-ay
                projected = dx*ux+dy*uy
                bounded = max(0.0, min(length, projected))
                distance = (dx-ux*bounded)**2+(dy-uy*bounded)**2
                if distance < nearest:
                    nearest = distance
                    along = (offset+projected)*S
                    across = (-dx*uy+dy*ux)*S
            board = math.floor(along/5)
            phase = along-board*5
            variant = (salt+board*2654435761) & 0xffffffff
            if phase < .95:
                color = (91, 72, 49)
            elif phase < 1.75:
                color = (189, 157, 108)
            else:
                base = bases[variant % len(bases)]
                grain = (math.floor(across/3)+variant) % 13
                shade = -13 if grain == 0 else 8 if grain == 4 and phase < 3.5 else 0
                color = tuple(c+shade for c in base)
            image.set_at((x, y), color)
    return image
