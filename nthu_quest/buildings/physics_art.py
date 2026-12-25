"""Pixel model of NTHU's Physics Building, in native campus art pixels.

The measured plan runs from the vine-covered gate (depth 0) towards the
tall laboratory wing. The open concrete roof frames and arched windows
follow https://www.onenessarchitects.com/project/Department-of-Physics-nthu
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


def physics_props(shape, rings):
    # Register the model to the long parking-side wall, independent of the
    # SVG path's starting vertex. Fall back on other / simplified footprints.
    if len(rings) != 2:
        return []
    outer, courtyard = sorted(rings, key=len, reverse=True)
    a, b = max(zip(outer, outer[1:]+outer[:1]), key=lambda pair: pair[0].distance_to(pair[1]))
    if a.x > b.x:
        a, b = b, a
    if not 268 < a.distance_to(b) < 276:
        return []
    back = (b-a)/272
    right = back.rotate(90)
    origin = a - 98*back - 190*right
    center = sum(courtyard, pygame.Vector2())/len(courtyard)
    if center.distance_to(origin + 94*right + 159*back) > 6:
        return []
    offset = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []
    # Headroom for the seven-storey wing and its open pavilions.
    pad = 100
    ink = pygame.Surface((shape.bounds.w*ART_SCALE+8, shape.bounds.h*ART_SCALE+pad+8),
                         pygame.SRCALPHA)

    def point(x, d, z=0):
        p = origin + x*right + d*back
        return round(p.x)+4, round(p.y-z)+pad

    def face(color, *vertices):
        pygame.draw.polygon(ink, color, [point(*v) for v in vertices])

    def line(color, start, end, width=1):
        pygame.draw.line(ink, color, point(*start), point(*end), width)

    def emit(rect, ground_y, kind):
        world = rect.move(round(offset.x)-4, round(offset.y)-pad)
        props.append(Prop(ink.subsurface(rect).copy(), world,
                          (offset.y+ground_y-pad)/ART_SCALE, kind, ("building", shape.id)))

    def wall(start, end, *, overhang=0):
        # Short vertical slices sort against walkers at each bay's foot.
        x0, y0 = point(*start)
        x1, y1 = point(*end)
        bounds = ink.get_bounding_rect()
        for x in range(bounds.left, bounds.right, 6):
            rect = pygame.Rect(x, bounds.top, min(6, bounds.right-x), bounds.h)
            t = (rect.centerx-x0)/(x1-x0) if x1 != x0 else .5
            rect = ink.subsurface(rect).get_bounding_rect().move(rect.topleft)
            if not rect:
                continue
            emit(rect, y0+(y1-y0)*max(0, min(1, t))+overhang, "building-wall")
        ink.fill(0, bounds)

    def roof(z):
        bounds = ink.get_bounding_rect()
        for y in range(bounds.top, bounds.bottom, 4):
            row = pygame.Rect(bounds.left, y, bounds.w, min(4, bounds.bottom-y))
            rect = ink.subsurface(row).get_bounding_rect().move(row.topleft)
            if rect:
                emit(rect, rect.bottom+z, "building-roof")
        ink.fill(0, bounds)

    def facade(start, end, floors, lobby=False):
        x, d = start
        dx, dd = end[0]-x, end[1]-d
        side = dd > dx
        stone, shade, trim = (("#a0a39c", "#717d7b", "#c3c4b2") if side else
                              ("#d2ceba", "#a6a799", "#f3ebd2"))
        bays = max(1, round(max(dx, dd)/13))
        height = floors*10+3

        def panel(color, u, z, v, top):
            left = x+dx*u/bays, d+dd*u/bays
            right_edge = x+dx*v/bays, d+dd*v/bays
            face(color, (*left, z), (*right_edge, z), (*right_edge, top), (*left, top))

        panel(stone, 0, 0, bays, height)
        panel(shade, 0, 0, bays, 2)
        for floor in range(floors):
            z = floor*10
            panel(shade, 0, z+9, bays, z+10)
            panel(trim, 0, z+10, bays, z+11)
            for i in range(bays):
                if lobby and (floors == 2 or bays//3 <= i < bays-bays//3):
                    panel("#35474c", i+.08, z+1, i+.95, z+9)
                    panel("#688990", i+.17, z+2, i+.85, z+7)
                    panel("#abc2b9", i+.18, z+5, i+.83, z+6)
                    panel("#394e56", i+.48, z+1, i+.56, z+8)
                    continue
                # Small arched fanlight above each recessed square window.
                panel(trim, i+.18, z+2, i+.82, z+7)
                panel("#35424b", i+.26, z+3, i+.74, z+7)
                panel("#35424b", i+.37, z+7, i+.63, z+8)
                panel("#35424b", i+.46, z+8, i+.54, z+9)
                glass = rng.choice(("#69868c", "#87a3a1", "#597781", "#506670"))
                panel(glass, i+.33, z+4, i+.45, z+6)
                panel(glass, i+.56, z+4, i+.66, z+6)
        panel(shade, 0, height-2, bays, height)
        for i in range(bays):
            panel(shade, i+.05, 1, i+.15, height-1)
            panel(trim, i, 0, i+.07, height)
            panel(trim, i+.43, height-2, i+.55, height)
        panel(trim, 0, height, bays, height+1)
        # Projecting concrete eyebrows over the side entrances.
        if side and floors >= 5:
            panel("#64706e", 0, 17, bays, 21)
            panel("#d9d6c2", 0, 20, bays, 22)
            panel("#f3ebd2", 0, 22, bays, 23)
        wall(start, end)

    pavilions = {7: [(x, d) for x in (7, 139) for d in (255, 317)],
                 3: [(6, 108), (138, 108)]}

    def terrace(outline, floors):
        z = floors*10+3
        corners = [(x, d, z) for x, d in outline]
        # Pale equipment decks crown the tall wing; the rest is dark concrete.
        face("#c9c8bf" if floors == 7 else "#8b8f88", *corners)
        # Clip paving seams and cast shadows to this terrace alone.
        surface = pygame.mask.from_surface(ink)
        xs, ds = zip(*outline)
        for x in range(min(xs)+9, max(xs), 14):
            line("#b7b7ad" if floors == 7 else "#80867f", (x, min(ds), z), (x, max(ds), z))
        for d in range(min(ds)+8, max(ds), 14):
            line("#b7b7ad" if floors == 7 else "#80867f", (min(xs), d, z), (max(xs), d, z))
        for _ in range(surface.count()//38):
            x, d = rng.randint(min(xs), max(xs)), rng.randint(min(ds), max(ds))
            line(rng.choice(("#e0ded4", "#b0b0a8") if floors == 7 else ("#9b9d94", "#767d78")), (x, d, z), (x+1, d, z))
        if floors == 7:                              # White plant with rows of square vents.
            for u, d, w, h in ((62, 262, 66, 84), (-22, 252, 24, 46)):
                face("#8f928c", *((u+a, d+b, z) for a, b in ((4, -4), (w+4, -4), (w+4, h), (4, h))))
                face("#ebe9e0", *((u+a, d+b, z+5) for a, b in ((0, 0), (w, 0), (w, h), (0, h))))
                for a in range(6, w-5, 12):
                    for b in range(6, h-5, 12):
                        face("#6f7977", *((u+a+i, d+b+j, z+5) for i, j in ((0, 0), (5, 0), (5, 5), (0, 5))))
        for x, d in pavilions.get(floors, []):
            if not min(xs) <= x <= max(xs):
                continue
            for i in range(5):
                u, v = x+5+i*11, d-6+i*11
                line("#59696b", (u, d-6, z), (u, d+38, z), 3)
                line("#59696b", (x+5, v, z), (x+49, v, z), 3)
        # The upper storeys shade the adjoining lower roofs.
        if floors < 7:
            d = max(ds)
            line("#617371", (min(xs), d, z), (max(xs), d, z), 15)
        ink.blit(surface.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
                 (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        for a, b in zip(corners, corners[1:]+corners[:1]):
            line("#586866", a, b, 6)
            line("#d6d5bf", a, b, 3)
            line("#f2ecd3", a, b)
        roof(z)

    def balustrade(x, d, length, z):
        for u in range(x, x+length+1, 5):
            line("#707c76", (u, d, z), (u, d, z+5), 3)
            line("#ece7d1", (u-1, d, z), (u-1, d, z+5))
        line("#93988d", (x, d, z+4), (x+length, d, z+4), 3)
        line("#f1ecd8", (x, d, z+6), (x+length, d, z+6), 2)
        wall((x, d), (x+length, d), overhang=4)

    def frame(x, d, z, height):
        # Freestanding posts, open coffer grid and projecting eaves.
        w = length = 44
        top = z+height
        for u in (x, x+w/2, x+w):
            for v in (d, d+length/2, d+length):
                line("#626c68", (u, v, z), (u, v, top), 5)
                line("#e4deca", (u-1, v, z), (u-1, v, top), 3)
                wall((u, v), (u, v))
        for i in range(5):
            u, v = x+w*i/4, d+length*i/4
            for a, b in (((x-2, v), (x+w+2, v)), ((u, d-2), (u, d+length+2))):
                line("#596463", (*a, top-2), (*b, top-2), 3)
                line("#bcbfae", (*a, top-1), (*b, top-1), 3)
                line("#f3ebd1", (*a, top), (*b, top), 2)
        for v in (d-2, d+length+2):
            line("#5e6a6b", (x-3, v, top-3), (x+w+3, v, top-3), 3)
            line("#b8baaa", (x-3, v, top-1), (x+w+3, v, top-1), 4)
            line("#fff2d5", (x-3, v, top+1), (x+w+3, v, top+1), 2)
        roof(top)

    # Rear towers rise above the two lower wings flanking the courtyard.
    facade((-29, 246), (190, 246), 7)
    facade((190, 246), (190, 370), 7)
    terrace([(-29, 246), (-27, 306), (-3, 304), (0, 368), (56, 369),
             (64, 353), (128, 355), (133, 373), (190, 370), (190, 246)], 7)
    facade((-21, 201), (0, 201), 5)
    facade((0, 189), (190, 189), 5, lobby=True)
    facade((190, 189), (190, 246), 5)
    terrace([(-21, 246), (190, 246), (190, 189), (0, 189), (0, 201), (-21, 201)], 5)
    facade((-2, 99), (57, 99), 3)
    facade((57, 99), (58, 189), 3)
    facade((-30, 140), (-4, 141), 3)
    terrace([(-2, 99), (-4, 141), (-30, 140), (-29, 201), (0, 201),
             (0, 189), (58, 189), (57, 99)], 3)
    facade((130, 98), (190, 98), 3)
    facade((190, 98), (190, 189), 3)
    terrace([(130, 98), (130, 189), (190, 189), (190, 98)], 3)
    facade((57, 98), (134, 98), 2, lobby=True)
    terrace([(57, 98), (57, 128), (130, 128), (134, 98)], 2)
    balustrade(3, 246, 185, 73)
    balustrade(2, 189, 185, 53)
    balustrade(59, 98, 70, 23)
    for floors, locations in pavilions.items():
        for x, d in locations:
            frame(x, d, floors*10+3, 19 if floors == 7 else 15)

    # The stair and canopy occupy the narrow projection of the existing SVG.
    # Two flights rise to a landing with paired handrails and globe lamps.
    def step(i):
        return 2+i*4+(8 if i >= 11 else 0), i*.54

    face("#7c8378", (56, 1, 0), (135, 1, 0), (134, 99, 0), (56, 99, 0))
    for i in range(22):
        d, z = step(i)
        stop = step(i+1)[0]
        face("#bcb9a7" if i > 8 else "#899487", (58, d, z), (132, d, z), (132, stop, z), (58, stop, z))
        line("#747e79", (58, d, z), (132, d, z), 2)
        line("#e6e0c7" if i > 8 else "#a4b39c", (58, d+1, z), (132, d+1, z))
    roof(2)
    for x in (70, 120):
        for i in (0, 11):
            d, z = step(i)
            stop = d+43
            for u in range(0, 44, 10):
                line("#4c605e", (x, d+u, z+u*.135), (x, d+u, z+u*.135+5), 2)
            line("#435658", (x, d, z+5), (x, stop, z+11), 2)
            line("#e3e2c9", (x, d, z+6), (x, stop, z+12))
            wall((x, d), (x, stop))

    def ivy(x, d, z, drop):
        dark = rng.choice(("#254e3f", "#365e43", "#355742"))
        end = z-rng.randint(2, drop)
        line(dark, (x, d, z), (x, d, end), 2)
        for level in range(round(z)+1, round(end), -2):
            tone = rng.choice(("#517542", "#68904b", "#385f3b", "#477243"))
            if level > z-3:
                tone = rng.choice(("#89ab57", "#aabb68", "#68904b"))
            pygame.draw.rect(ink, tone, (*point(x+rng.randint(-1, 1), d, level), 2, 2))

    for x in (56, 124):
        face("#d1cdb3", (x, 1, 0), (x+10, 1, 0), (x+10, 1, 15), (x, 1, 15))
        wall((x, 1), (x+10, 1))
        face("#7f8b7f", (x+10, 1, 0), (x+10, 98, 0), (x+10, 98, 15), (x+10, 1, 15))
        line("#c3c6ac", (x+10, 1, 3), (x+10, 98, 3), 3)
        for d in range(1, 99):
            for u in (x+1, x+6, x+10):
                ivy(u, d, 16+rng.randrange(4), 13)
        wall((x+10, 1), (x+10, 98))
        for d in (12, 52, 80):
            line("#525f58", (x+5, d, 16), (x+5, d, 25), 2)
            pygame.draw.circle(ink, "#788874", point(x+5, d, 25), 4)
            pygame.draw.circle(ink, "#fff2bf", point(x+5, d, 26), 3)
            wall((x+5, d), (x+5, d), overhang=5)
    for x in (60, 129):
        for d in (5, 38):
            line("#737e70", (x, d, 4), (x, d, 45), 9)
            line("#d1cdb3", (x-2, d, 4), (x-2, d, 45), 5)
            for z in (46, 34, 22):
                for u in range(x-5, x+5):
                    ivy(u, d, z, 16)
            wall((x, d), (x, d))
    for d in (4, 20, 38):
        line("#565f54", (55, d, 42), (134, d, 42), 5)
        line("#d3cfad", (55, d, 45), (134, d, 45), 4)
    for x in range(57, 135, 15):
        line("#6a7565", (x, 2, 43), (x, 40, 43), 5)
        line("#e1dbc3", (x, 2, 46), (x, 40, 46), 4)
    roof(45)
    for d in (38, 4):
        for x in range(55, 135):
            ivy(x, d, 48+rng.randrange(4), 24 if x%7 == 0 else 14)
        wall((55, d), (134, d), overhang=8)
    for x in (56, 133):
        for d in range(3, 40):
            ivy(x, d, 48+rng.randrange(3), 14)
        wall((x, 3), (x, 40), overhang=7)
    return props
