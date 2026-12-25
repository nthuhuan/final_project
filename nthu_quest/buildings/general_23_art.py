"""Weathered concrete wings facing the plaza between General Buildings II and III."""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


def _facade(width, floors, second, shaded, door, rng):
    """Paint a continuous elevation before projecting it onto depth slices."""
    height = 8 * floors + 5
    wall = pygame.Surface((width, height))
    white, concrete, reveal = (("#b5bdb6", "#969f9e", "#68787b") if shaded else
                               ("#e0dbca", "#c6c5b8", "#8e9996"))
    wall.fill(concrete)
    wall.fill(white, (0, 0, width, 3))
    wall.fill(reveal, (0, height-3, width, 3))
    pitch = 10 if second else 8
    bays = max(0, (width-3)//pitch)
    left = (width-bays*pitch)//2
    for row in range(floors):
        y = 4 + row*8
        wall.fill(white, (0, y+5, width, 1))
        for col in range(bays):
            x = left + col*pitch
            w = pitch - (1 if second else 2)
            wall.fill(reveal, (x, y-1, w+1, 6))
            wall.fill("#273e50", (x, y, w, 5))
            tint = ("#648999", "#486779", "#79a0aa", "#527888")[(col*3+row//2)%4]
            wall.fill(tint, (x, y+1, w, 3))
            wall.fill("#94afb2", (x, y+1, w//2, 1))
            wall.fill("#375366", (x+w//2, y, 1, 5))
            if second and (row*7+col*3)%5 < 2:
                # Individual air conditioners under the dark ribbon windows.
                wall.fill(reveal, (x+4, y+4, 5, 3))
                wall.fill(white, (x+3, y+3, 5, 3))
                wall.fill("#78898c", (x+4, y+4, 2, 1))
            if not second or col%3 == 0:
                wall.fill(white, (x-1, y-1, 1, 8))
    for row in range(floors):
        y = 4 + row*8
        for col in range(bays):
            x = left + col*pitch
            if rng.random() < .6:
                # Dirt beneath the sill, trailing down the adjacent pier.
                wall.fill((32, 30, 26), (x-1, y+5, rng.randint(2, pitch-1), 2),
                          special_flags=pygame.BLEND_RGB_SUB)
                wall.fill((42, 40, 35), (x-1, y+7, 1, rng.randint(2, 7)),
                          special_flags=pygame.BLEND_RGB_SUB)
    for _ in range(width//4+1):
        x = rng.randrange(width)
        wall.fill((29, 27, 23), (x, 0, rng.randint(1, 4), 3),
                  special_flags=pygame.BLEND_RGB_SUB)
        wall.fill((26, 24, 22), (x, height-rng.randint(3, 7), 2, 7),
                  special_flags=pygame.BLEND_RGB_SUB)
    if door is not None and width >= 16:
        span = min(width-2, 30 if second else 36)
        x = max(1, min(width-span-1, door-span//2))
        y = height-20
        wall.fill("#315568", (x, y, span, 18))
        for i in range(1, span-3, 4):
            for j in (1, 6, 11):
                wall.fill("#88b7bd" if (i//4+j)%3 else "#598697", (x+i, y+j, 3, 4))
        mid = x+span//2
        wall.fill("#203b4a", (mid-5, height-12, 10, 10))
        for dx in (-4, 1):
            wall.fill("#66949e", (mid+dx, height-11, 3, 8))
            wall.fill("#fad689", (mid+dx, height-11, 3, 1))
        wall.fill(reveal, (x, y, span, 3))
        wall.fill(white, (x-1, y-1, span+2, 2))
        wall.fill(white, (x, height-3, span, 1))
        wall.fill(concrete, (x-1, height-1, span+2, 1))
    return wall


# Weathered areas of the roofs in footprint-local art pixels, after the NLSC
# orthophoto (PHOTO2025, marked 2024): (colour, corners).
PATCHES = {
    True: (("#b3aa99", ((0, 170), (62, 116), (134, 190), (128, 230), (92, 260), (60, 262))),
           ("#eeeee8", ((108, 108), (170, 58), (196, 84), (134, 138)))),
    False: (("#cbbfae", ((0, 300), (30, 200), (150, 210), (262, 214), (130, 394))),
            ("#a9c66a", ((108, 206), (128, 186), (148, 206), (128, 228)))),
}


def _roof(mask, layout, second, rng):
    safe, regions, point = layout
    roof = mask.to_surface(setcolor="#d5d1bf", unsetcolor=(0, 0, 0, 0))
    safe.to_surface(roof, setcolor="#c8c7ba" if second else "#d3cdbf", unsetcolor=None)
    ground = roof.copy()
    for color, corners in PATCHES[second]:
        pygame.draw.polygon(ground, color, corners)
    ground.blit(safe.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    roof.blit(ground, (0, 0))
    rim = safe.copy()
    rim.erase(safe, (2, 2))
    rim.to_surface(roof, setcolor="#8d8d82", unsetcolor=None)
    # Overlapping patches of worn coating, with heavier buildup at parapets.
    width, height = mask.get_size()
    for _ in range(width*height//62):
        x, y = rng.randrange(width), rng.randrange(height)
        if not mask.get_at((x, y)):
            continue
        edge = not safe.get_at((x, y)) or rim.get_at((x, y))
        fade = rng.choice((pygame.BLEND_RGB_ADD, pygame.BLEND_RGB_SUB))
        if edge:
            fade = pygame.BLEND_RGB_SUB
        for _ in range(rng.randint(3, 8)):
            strength = rng.randint(10, 21) if edge else rng.randint(4, 10)
            roof.fill((strength, strength-1, strength+2),
                      (x, y, rng.randint(1, 5), rng.randint(1, 3)), special_flags=fade)
            x += rng.randint(-3, 3)
            y += rng.randint(-2, 2)
    for index, r in enumerate(regions):
        if min(r.size) < 26:
            continue
        # Work in wing coordinates so service rooms and vents follow the roof.
        def box(x, y, w, h, color, lift=0):
            corners = [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
            pygame.draw.polygon(roof, color, [point(u, v)-(0, lift) for u, v in corners])

        for x in range(r.left+12, r.right-2, 18):
            pygame.draw.line(roof, "#b4b2a5", point(x, r.top+1), point(x, r.bottom-2))
        for y in range(r.top+12, r.bottom-2, 18):
            pygame.draw.line(roof, "#b4b2a5", point(r.left+1, y), point(r.right-2, y))
        if min(r.size) < 42:
            continue
        x, y = r.centerx-13, r.centery-7
        if index % 2:
            # Low banks of louvres on the smaller connecting wings.
            for dx in (0, 14):
                box(x+dx+1, y+4, 12, 10, "#85999e")
                box(x+dx, y+2, 12, 10, "#d1cdbd")
                box(x+dx+1, y+3, 10, 8, "#546d78")
                for u in range(2, 11, 2):
                    box(x+dx+u, y+3, 1, 8, "#92a8ac")
            continue
        box(x+1, y+4, 28, 15, "#899ea1")
        for lift in range(8):
            box(x, y, 26, 14, "#c5c4b6", lift)
            box(x+25, y, 2, 14, "#96a8aa", lift)
        box(x, y, 27, 14, "#ddd8c6", 8)
        box(x+2, y+2, 23, 10, "#a3b4b4", 8)
        for dx in (4, 12, 20):
            box(x+dx, y+4, 4, 5, "#526c7a", 8)
            box(x+dx, y+4, 4, 1, "#d2e2db", 8)
    if second:                                       # Water tanks on the brown wing.
        for x, y in ((16, 196), (42, 192), (54, 182), (48, 218)):
            pygame.draw.ellipse(roof, "#8b8579", (x-7, y-2, 17, 12))
            pygame.draw.rect(roof, "#cfcdc2", (x-6, y-8, 13, 11))
            pygame.draw.rect(roof, "#a5a499", (x+3, y-8, 4, 11))
            pygame.draw.ellipse(roof, "#e9e8df", (x-6, y-12, 13, 8))
            pygame.draw.ellipse(roof, "#8f9490", (x-3, y-10, 7, 4), 1)
    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def general_props(shape, mask, profile, layout, edges):
    second = shape.name == "第二綜合大樓"
    height = 8*profile.floors+5
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []
    group = ("building", shape.id)
    # Visible entrances in footprint-local art pixels. The other doors face
    # away from the camera. These accents never create or move a portal.
    doors = ((155, 197), (292, 192)) if second else ((120, 275), (190, 313))
    for a, b, normal in edges:
        if a.x > b.x:
            a, b = b, a
        left, right = round(a.x), round(b.x)
        width = right-left
        if width <= 0:
            continue
        slope = (b.y-a.y)/width
        door = next((x-left for x, y in doors if left <= x <= right
                     and abs(a.y+slope*(x-left)-y) < 5), None)
        rng = Random(seed_for((shape.id, left, round(a.y))))
        wall = _facade(width, profile.floors, second, normal.x < 0, door, rng)
        for start in range(0, width, 6):
            stop = min(start+6, width)
            feet = [round(a.y+slope*(i+.5)) for i in range(start, stop)]
            top = min(feet)-height
            image = pygame.Surface((stop-start, max(feet)-top), pygame.SRCALPHA)
            for i, foot in enumerate(feet):
                image.blit(wall, (i, foot-height-top), (start+i, 0, 1, height))
            x = left+start
            mask.to_surface(image, setcolor=(0, 0, 0, 0), unsetcolor=None,
                            dest=(-x, -height-top))
            rect = image.get_rect(topleft=origin+(x, top))
            depth = shape.bounds.y+sum(feet)/len(feet)/ART_SCALE
            props.append(Prop(image, rect, depth, "building-wall", group))
    roof = _roof(mask, layout, second, Random(seed_for(shape.id)))
    for y in range(0, roof.get_height(), 3):
        h = min(3, roof.get_height()-y)
        strip = roof.subsurface((0, y, roof.get_width(), h))
        rect = strip.get_rect(topleft=origin+(0, y-height))
        props.append(Prop(strip, rect, shape.bounds.y+(y+h)/ART_SCALE, "building-roof", group))
    return props
