"""Postal cash machines raised from the authored, rotated SVG footprints."""
import math

import pygame

from .art_types import ART_SCALE, Prop


def atm_props(shape):
    if not shape.polygons:
        return []
    ring = max(shape.polygons, key=len)
    edges = [(pygame.Vector2(a)*ART_SCALE, pygame.Vector2(b)*ART_SCALE)
             for a, b in zip(ring, ring[1:]+ring[:1])]
    longest = max(a.distance_to(b) for a, b in edges)
    if longest < 1:
        return []
    # The lower long edge faces the player; the thin footprint retains the
    # source rotation instead of turning into an axis-aligned map icon.
    a, b = max(((a, b) for a, b in edges if a.distance_to(b) >= longest*.95),
               key=lambda edge: (edge[0].y+edge[1].y)/2)
    if a.x > b.x:
        a, b = b, a
    height = 22
    points = [pygame.Vector2(point)*ART_SCALE for point in ring]
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    rect = pygame.Rect(math.floor(min(xs))-2, math.floor(min(ys))-height-2,
                       math.ceil(max(xs))-math.floor(min(xs))+5,
                       math.ceil(max(ys))-math.floor(min(ys))+height+5)
    image = pygame.Surface(rect.size, pygame.SRCALPHA)
    origin = pygame.Vector2(rect.topleft)

    def panel(color, u0, z0, u1, z1):
        pygame.draw.polygon(image, color,
            [a.lerp(b, u)+pygame.Vector2(0, -height*z)-origin
             for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))])

    pygame.draw.polygon(image, "#365f50", [p-origin for p in points] +
                        [p-pygame.Vector2(0, height)-origin for p in reversed(points)])
    pygame.draw.polygon(image, "#79a88a", [p-pygame.Vector2(0, height)-origin for p in points])
    panel("#283f39", 0, 0, 1, 1)
    panel("#d8dfcb", .08, .05, .92, .94)
    panel("#28724e", .08, .70, .92, .94)
    panel("#f0ce62", .08, .84, .92, .89)
    panel("#263b3f", .19, .43, .81, .68)
    panel("#88c7bc", .29, .49, .71, .62)
    panel("#63716b", .24, .29, .59, .36)
    panel("#e7c867", .72, .30, .84, .40)
    panel("#334c41", .19, .16, .81, .21)
    return [Prop(image, rect, (a.y+b.y)/(2*ART_SCALE), "atm")]
