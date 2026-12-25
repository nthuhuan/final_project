"""千紫游泳館, seen from the basketball courts.

Glazing: https://campusmap.cc.nthu.edu.tw/tour/spring22.jpg
Pool: https://www.lib.nthu.edu.tw/events/2025/history/startingline.html
Roof: NLSC PHOTO2, zoom 19, columns 438350–351, rows 224850–851.
"""
import pygame

from ..art_types import ART_SCALE, Prop


HALL = 68
WING = 42
WHITE = "#f4f2df"
TILE = "#dfe3da"
INK = "#283744"


def _high_window(wall, x, w, sunny):
    """Bevelled tiled reveal, six rows of glass and the lower pool gallery."""
    edge = x+w
    pygame.draw.polygon(wall, "#828c93", [(x-3, 14), (x, 10), (edge, 10),
                                         (edge+3, 14), (edge+3, 46), (x-3, 46)])
    pygame.draw.polygon(wall, "#53606e", [(x, 10), (edge, 10), (edge+3, 14), (x-3, 14)])
    wall.fill("#b8c2bf" if sunny else "#97a2a5", (x-3, 14, 3, 32))
    wall.fill(INK, (x, 13, w, 33))
    sky, glass = ("#afced6", "#7497b1") if sunny else ("#8fafbb", "#5e7c95")
    for i in range(1, w-1):
        col = x+i
        if i % 5 == 0:
            continue
        wall.fill(glass, (col, 15, 1, 30))
        wall.fill(sky, (col, 15, 1, 5+(col//7) % 3))
        wall.fill("#c1d9da" if sunny else sky, (col, 16+(i//2+x) % 16, 1, 3))
        # Broken reflections of the pine crowns across adjacent panes.
        h = 5+(col//4*7+col//9) % 9+col % 3
        wall.fill("#405d69", (col, 45-h, 1, h))
        wall.fill("#344c57", (col, 49-h, 1, h-4))
    for y in (19, 24, 29, 34, 39):
        wall.fill("#344557", (x, y, w, 1))
    wall.fill(WHITE if sunny else TILE, (x-3, 46, w+6, 2))
    wall.fill("#869195", (x-3, 48, w+6, 1))
    wall.fill(INK, (x-1, 52, w+2, 14))
    for i in range(1, w-1):
        if i % 5 == 0:
            continue
        col = x+i
        wall.fill("#496476", (col, 54, 1, 10))
        wall.fill("#83abae", (col, 55, 1, 2))
        wall.fill("#377484", (col, 60, 1, 4))
        wall.set_at((col, 61), "#cd8064" if i % 4 == 1 else "#98cfce")
        if col % 3:
            wall.set_at((col, 63), "#62bdc8")
    wall.fill(TILE, (x-2, 66, w+4, 1))


def _facade(width, height, sunny, bays):
    wall = pygame.Surface((width, height))
    wall.fill(TILE if sunny else "#b5bfc0")
    grout = "#d4d8d2" if sunny else "#aab5b8"
    for x in range(4, width, 5):
        wall.fill(grout, (x, 2, 1, height-3))
    for y in range(5, height, 5):
        wall.fill(grout, (0, y, width, 1))
    wall.fill(WHITE if sunny else TILE, (0, 0, width, 3))
    wall.fill("#717b82", (0, height-1, width, 1))
    if height == HALL:
        for i in range(bays):
            center = round((i+.5)*width/bays)
            w = 36 if sunny or bays == 1 else 26
            _high_window(wall, center-w//2, w, sunny)
    else:
        for x in range(6, width-15, 21):
            for y in (8, 26):
                wall.fill("#74828b", (x-1, y-2, 16, 12))
                wall.fill(INK, (x, y, 14, 10))
                for u in range(x+1, x+14, 4):
                    wall.fill("#567383", (u, y+1, 2, 8))
                    wall.fill("#a5c3c1", (u, y+2, 2, 2))
                wall.fill(TILE, (x-1, y+10, 16, 1))
        if sunny:
            wall.fill("#8e9692", (22, 7, 10, 30))
            for y in range(9, 37, 3):
                wall.fill("#d6d9ca", (22, y, 10, 1))
    return wall


def _roof(size, outline, point, annex):
    roof = pygame.Surface(size, pygame.SRCALPHA)
    edge = [(round(p.x), round(p.y)) for p in outline]
    pygame.draw.polygon(roof, "#768786" if annex else "#888e95", edge)

    def slab(color, u, d, w, h, lift=0):
        pygame.draw.polygon(roof, color, [point(u, d, lift), point(u+w, d, lift),
                                         point(u+w, d+h, lift), point(u, d+h, lift)])

    def seam(color, u, d, du, dd):
        pygame.draw.line(roof, color, point(u, d), point(u+du, d+dd))

    if annex:
        slab("#586b72", -15, 77, 14, 222)
        seam("#b0bbb1", -36, 82, 0, 212)
        for d in range(91, 267, 21):
            slab("#465961", -30, d-3, 19, 11)
            slab("#959f9c", -31, d, 15, 9)
            slab("#d9d8bf", -31, d, 15, 9, 4)
            slab("#f5edcd", -29, d+1, 11, 6, 4)
            slab("#a2adab", -24, d+1, 1, 6, 4)
        slab("#505c64", -37, 270, 31, 23)
        slab("#a5aea8", -38, 275, 28, 19)
        slab("#ede4cd", -38, 275, 28, 19, 6)
        slab("#c5c7ba", -36, 277, 24, 15, 6)
    else:
        for d in range(14, 300, 23):
            seam("#7a818c", 5, d, 179, 0)
        for u in (8, 48, 92, 140, 181):
            seam("#a1a4a4", u, 6, 0, 290)
        # The last bank on the west is half length. Leave a service aisle
        # with a line of raised vents between the two arrays.
        for u in (9, 105):
            for row in range(8):
                if row == 7 and u == 9:
                    break
                d = 10+row*34
                height = 13 if row == 7 else 26
                slab("#4c5360", u+2, d-3, 76, height+2)
                slab("#24374f", u, d, 76, height)
                for y in range(d, d+height, 13):
                    slab("#3a5373", u, y+1, 76, 10)
                    seam("#516f8f", u, y+3, 76, 0)
                    glint = (u+y*3) % 60
                    slab("#49698a", u+glint, y+1, 12, 9)
                for dx in range(0, 77, 8):
                    seam("#658499", u+dx, d, 0, height)
                seam("#9aafba", u, d+height, 76, 0)
        seam("#5a6370", 94, 12, 0, 276)
        for d in range(31, 288, 19):
            slab("#545968", 91, d-3, 9, 8)
            slab("#9baaa7", 90, d, 7, 7)
            slab("#e0e2d0", 90, d, 7, 7, 3)
            slab("#98c2c6", 91, d+1, 5, 5, 3)
    pygame.draw.lines(roof, "#505965", True, edge, 5)
    pygame.draw.lines(roof, TILE, True, edge, 3)
    pygame.draw.lines(roof, WHITE, True, edge)
    return roof


def swimming_pool_props(shape, rings):
    if len(rings) != 1 or len(rings[0]) < 7:
        return []
    # Follow the two visible sides from the east wing around the notch.
    ring = rings[0]
    start = min(range(len(ring)), key=lambda i: ring[i].x)
    ring = ring[start:]+ring[:start]
    if ring[1].y < ring[0].y:
        ring = ring[:1]+ring[:0:-1]
    left, end, notch, front, right = ring[:5]
    back = ring[-1]
    if any(p.distance_to(expected) > 3 for p, expected in (
            (left, (2, 146)), (end, (146, 325)), (notch, (182, 298)),
            (front, (229, 353)), (right, (374, 232)), (back, (181, 0)))):
        return []

    # Project the roof furniture along the pool axes. The lower roof ends
    # on the line from the notch to the far wall, behind the tall windows.
    join = left.lerp(back, (end-notch).length()/left.distance_to(back))
    across, inward = (right-front)/189, (join-front)/303

    def point(u, d, lift=0):
        p = front+across*u+inward*d
        return round(p.x), round(p.y-lift)

    size = shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE
    ox, oy = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(ox+x, oy+y))
        props.append(Prop(image, rect, (oy+foot)/ART_SCALE, kind, ("building", shape.id)))

    eaves = pygame.Surface((size[0], size[1]+HALL), pygame.SRCALPHA)
    for height, outline in ((HALL, [join, notch]+ring[3:]), (WING, [left, end, notch, join])):
        roof = _roof(size, outline, point, height == WING)
        eaves.blit(roof, (0, HALL-height))
        for y in range(0, size[1], 3):
            row = roof.subsurface((0, y, size[0], min(3, size[1]-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom,
                     "building-roof")

    # Four of the five long-side windows rise above the service wing.
    # Split at the notch to bring the fifth bay down to the ground.
    for a, b, height, base, bays in (
            (left, end, WING, 0, 0), (end, notch, WING, 0, 0),
            (join, notch, HALL, WING, 4), (notch, front, HALL, 0, 1),
            (front, right, HALL, 0, 3)):
        first, last = round(a.x), round(b.x)
        wall = _facade(last-first, height, b.y < a.y, bays)
        slope = (b.y-a.y)/(b.x-a.x)
        for x in range(first, last, 4):
            feet = [round(a.y+(col-a.x)*slope) for col in range(x, min(x+4, last))]
            top = min(feet)
            panel = pygame.Surface((len(feet), height-base+max(feet)-top), pygame.SRCALPHA)
            for i, foot in enumerate(feet):
                panel.blit(wall, (i, foot-top), (x+i-first, 0, 1, height-base))
            # Never blend the same pixel twice when the building fades.
            panel.blit(eaves, (-x, height-HALL-top), special_flags=pygame.BLEND_RGBA_SUB)
            emit(panel, x, top-height, feet[len(feet)//2], "building-wall")
    return props
