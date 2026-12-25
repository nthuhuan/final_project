"""Macronix Hall, drawn in native campus pixels relative to its SVG bounds.

Four-storey oval, glazed concourse and seven-storey library, after the photos at
https://attractions.site.nthu.edu.tw/p/406-1515-187049%2Cr8697.php?Lang=zh-tw
The roofs follow the NLSC orthophoto (PHOTO2025, marked 2024): a white cap with
one seam along the oval, slots of light in the grey concourse roof, and solar
panels on the library.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


IVORY = "#eeeadd"
SUN = "#fff9e5"
STEEL = "#536271"
INK = "#303c4c"
HALL, ATRIUM, LIBRARY = 47, 37, 77


def _curve(a, control, b):
    a, control, b = map(pygame.Vector2, (a, control, b))
    return [a.lerp(control, t).lerp(control.lerp(b, t), t)
            for t in (i/32 for i in range(33))]


def _wings(mask):
    # Only divide the interior. All exterior edges, including both entrance
    # recesses, are still cut by the original footprint.
    cut = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(cut, "white", [(0, 0), (206, 0),
                        *_curve((206, 50), (180, 180), (60, 203)), (0, 203)])
    hall = mask.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
    cut.fill(0)
    pygame.draw.polygon(cut, "white", [(0, 256), (148, 252),
                        *_curve((148, 252), (176, 172), (258, 135)),
                        (258, 0), (410, 0), (410, 400), (0, 400)])
    library = mask.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
    atrium = mask.copy()
    atrium.erase(hall, (0, 0))
    atrium.erase(library, (0, 0))
    return hall, atrium, library


def _roof(mask, surface):
    return mask.to_surface(setsurface=surface, unsetcolor=(0, 0, 0, 0))


def _oval(mask):
    """Buff brick drum, recessed glass top floor and a white, tilted cap."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#856559")
    rim = [(2, 116), (9, 105), (23, 110), (45, 75), (71, 48), (105, 21),
           (144, 4), (166, 3), (183, 10), (198, 28), (202, 47),
           *_curve((202, 47), (175, 176), (59, 199)),
           (42, 196), (26, 184), (13, 169), (4, 146)]
    pygame.draw.polygon(roof, "#daa982", rim)
    pygame.draw.lines(roof, "#f2c599", True, rim, 2)
    # Long axis runs SW–NE. The upper storey is set back from the brick.
    cap = [*_curve((23, 124), (85, 36), (143, 14)),
           *_curve((143, 14), (200, 1), (187, 58)),
           *_curve((187, 58), (155, 149), (64, 177)),
           *_curve((64, 177), (5, 189), (23, 124))]
    pygame.draw.polygon(roof, "#936e60", [(x, y+15) for x, y in cap])
    glazing = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    for drop, color in ((11, INK), (9, "#4c677c"), (6, "#7495a6")):
        pygame.draw.polygon(glazing, color, [(x, y+drop) for x, y in cap])
    for x in range(20, 189, 5):
        glazing.fill("#8296ae", (x, 0, 1, 200), pygame.BLEND_RGB_MULT)
    roof.blit(glazing, (0, 0))
    # Clip the standing seams to the cap before adding its bright flashing.
    metal = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(metal, "white", cap)
    panels = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    panels.fill("#eef0ec")
    for start, stop, color in ((-70, -17, "#fafaf6"), (15, 48, "#e6e9e6"), (48, 100, "#dbdfde")):
        pygame.draw.polygon(panels, color, [(0, start), (0, stop),
                            (205, stop+205), (205, start+205)])
    for x in range(-200, 205, 20):
        pygame.draw.line(panels, "#d9dddb", (x, 0), (x+205, 205))
    # One joint runs the length of the oval, slightly towards the concourse.
    pygame.draw.line(panels, "#b9aba0", (52, 168), (176, 46), 2)
    pygame.draw.line(panels, "#fffef8", (51, 167), (175, 45))
    roof.blit(_roof(pygame.mask.from_surface(metal), panels), (0, 0))
    pygame.draw.lines(roof, STEEL, True, cap, 3)
    pygame.draw.lines(roof, "#dae1db", True, cap)
    # A flight of stairs climbs the outside of the oval beside the lawn.
    for i in range(39):
        x, y = 18+i*2, 110-i*2
        pygame.draw.line(roof, "#78584b", (x, y), (x+6, y+6), 3)
        pygame.draw.line(roof, "#e6c4a2", (x, y-1), (x+6, y+5))
    for x in (17, 25):
        pygame.draw.line(roof, "#f9d7ad", (x, x+92), (x+78, x+14), 2)
    return _roof(mask, roof)


def _concourse(mask):
    # Grey metal sheets fan out between the curved walls, with a slot of light
    # in the outer half of every other bay.
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(STEEL)
    inner = [*_curve((55, 202), (180, 180), (206, 50)), (206, 43), (203, 23)]
    outer = [*_curve((64, 274), (217, 235), (280, 87)), (280, 72), (267, 23)]
    for i, (a, b, c, d) in enumerate(zip(inner, outer, inner[1:], outer[1:])):
        a, b, c, d = map(pygame.Vector2, (a, b, c, d))
        pygame.draw.polygon(roof, ("#7b8890", "#84919a", "#8d9aa1", "#84919a")[i%4],
                            [a, b, d, c])
        pygame.draw.line(roof, "#6d7a83", a, b)
        pygame.draw.line(roof, "#a3afb4", a.lerp(b, .04), c.lerp(d, .04))
        if i % 2 == 0:
            low, high = a.lerp(b, .40), a.lerp(b, .82)
            pygame.draw.line(roof, "#56636d", low, high, 4)
            pygame.draw.line(roof, "#9cc3cd", low, high, 2)
            pygame.draw.line(roof, "#d5e8e8", low, low.lerp(high, .35))
    return _roof(mask, roof)


def _library(mask, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#abb0ab")
    for y in range(45, 400, 18):
        pygame.draw.line(roof, "#959e9d", (60, y), (406, y-9))
    for x in range(62, 405, 36):
        pygame.draw.line(roof, "#9fa7a3", (x, 40), (x+10, 390))
    # Set-back top floor wraps around the concourse like an open book.
    top = [(79, 270), *_curve((165, 268), (196, 183), (280, 149)),
           (278, 55), (375, 56), (385, 357), (82, 366)]
    for dx, dy, color in ((7, 16, "#7d8989"), (2, 11, INK), (1, 8, "#648197"),
                          (0, 4, STEEL), (0, 2, IVORY), (0, 0, "#c2c3b8")):
        pygame.draw.polygon(roof, color, [(x+dx, y+dy) for x, y in top])
    pygame.draw.lines(roof, "#909991", True, top, 3)
    pygame.draw.lines(roof, SUN, True, top)
    for x in range(86, 386, 7):
        y = round(366-(x-82)*.03)
        roof.fill("#ced2c8", (x, y+3, 1, 8))
    for y in range(285, 365, 12):
        pygame.draw.line(roof, "#afb2aa", (85, y), (381, y-9))
    for x in range(293, 370, 12):
        pygame.draw.line(roof, "#afb2aa", (x, 59), (x+6, 275))
    for _ in range(1600):
        x, y = rng.randrange(405), rng.randrange(390)
        if not 260 < y < 356 and not (285 < x < 375 and y < 260):
            continue
        roof.fill(rng.choice(("#d3d3c3", "#acb0a7")),
                  (x, y, 2, 1))

    # Roof lights follow the arc of the top-floor reading room.
    arc = _curve((174, 280), (213, 197), (290, 164))
    for i in range(0, 32, 2):
        a, b = arc[i], arc[i+2]
        normal = (b-a).normalize().rotate(90)
        for start, end, color in ((0, 17, "#969e99"), (0, 13, STEEL),
                                  (1, 10, "#89a8b3"), (2, 4, "#b2ccd0")):
            pygame.draw.polygon(roof, color, [a+normal*start, b+normal*start,
                                               b+normal*end, a+normal*end])
        pygame.draw.line(roof, IVORY, a, a+normal*11)
    pygame.draw.lines(roof, SUN, False, arc, 2)

    # Tilted rows of solar cells, and one flat array beside the reading room.
    def solar(x, y, columns, slope):
        for i in range(columns):
            u, v = x+8*i, round(y-8*i*slope)
            for color, drop in (("#7e837d", 3), ("#d3d9d9", 0)):
                pygame.draw.polygon(roof, color, [(u, v+drop), (u+8, v+drop-round(8*slope)),
                                                  (u+10, v+drop+8-round(8*slope)), (u+2, v+drop+8)])
            pygame.draw.polygon(roof, "#3d5268", [(u+1, v+1), (u+7, v+1-round(7*slope)),
                                                  (u+9, v+7-round(7*slope)), (u+3, v+7)])
            pygame.draw.line(roof, "#6f8da3", (u+2, v+3), (u+7, v+3-round(6*slope)))

    for y in (142, 158, 174, 190):
        solar(340, y, 4, .5)
    for y in (162, 178, 194):
        solar(300, y, 4, .5)
    roof.fill("#7e837d", (148, 333, 57, 22))
    roof.fill("#c4cccb", (146, 330, 57, 22))
    for x in range(147, 202, 7):
        for y in (331, 338, 345):
            roof.fill("#466078", (x, y, 6, 6))
            roof.fill("#7393a6", (x, y, 3, 1))

    for path in ([(152, 303), (153, 321), (285, 317), (284, 264)],):
        for offset, color in ((3, "#999e98"), (1, "#d6d5c8"), (0, "#e2e0ce")):
            pygame.draw.lines(roof, color, False, [(x+offset, y+offset) for x, y in path], 2)

    def block(x, y, w, h, rise):
        dx, dy = rise//2, rise//2
        pygame.draw.polygon(roof, "#919892", [(x, y+h+rise), (x+dx, y+h+rise+dy),
                            (x+w+dx, y+h+rise+dy), (x+w+dx, y+rise), (x+w, y), (x, y)])
        roof.fill("#665d59", (x, y, w, h+rise))
        roof.fill("#948173", (x+1, y+h, w-4, rise-1))
        roof.fill("#e2d5bd", (x, y, w, h))
        roof.fill("#a49888", (x+2, y+2, w-4, h-4))
        roof.fill("#bdb4a3", (x+3, y+4, w-6, h-6))
        for u in range(x+6, x+w-5, 3):
            roof.fill("#615d5b", (u, y+h+3, 1, rise-6))

    block(94, 278, 29, 36, 18)
    block(324, 73, 39, 28, 16)
    block(260, 219, 48, 43, 19)
    for x, y, cols, rows in ((132, 292, 3, 1), (222, 332, 4, 1), (319, 230, 3, 2)):
        roof.fill("#828680", (x+3, y+5, 14*cols, 14*rows))
        for i in range(cols):
            for j in range(rows):
                u, v = x+14*i, y+14*j
                roof.fill(STEEL, (u, v, 14, 16))
                roof.fill("#dadbd0", (u, v, 13, 13))
                pygame.draw.circle(roof, "#657078", (u+6, v+6), 5)
                pygame.draw.circle(roof, "#9aa7a4", (u+6, v+6), 3, 1)
                roof.set_at((u+6, v+6), IVORY)
    # Parapet follows the exact outline, including the concave atrium edge.
    outline = mask.outline()
    for width, color in ((8, "#858d8b"), (5, SUN), (1, STEEL)):
        pygame.draw.lines(roof, color, True, outline, width)
    return _roof(mask, roof)


def _facade(width, height, rng):
    wall = pygame.Surface((width, height))
    wall.fill(IVORY)

    def glass(x, y, w, h, pitch):
        wall.fill(INK, (x, y, w, h))
        for u in range(x+1, x+w, pitch):
            color = rng.choice(("#526e86", "#607d91", "#7896a2", "#47617a"))
            wall.fill(color, (u, y+1, min(x+w-u, pitch-1), h-2))
            wall.fill("#a2bec4", (u, y+h-2, min(x+w-u, pitch-2), 1))

    if height == HALL:
        wall.fill("#c59e81")
        for y in range(1, height-12, 3):
            wall.fill("#b68c75", (0, y, width, 1))
            for x in range(y%8, width, 8):
                wall.fill("#d6b296", (x, y+1, 1, 2))
        glass(0, 0, width, 10, 5)
        wall.fill("#efd0a9", (0, 10, width, 2))
        for y in (15, 25):
            glass(7, y, 20, 5, 5)
            glass(32, y, 34, 5, 5)
        glass(0, 35, width, 12, 5)
        wall.fill("#4f4949", (0, 35, width, 3))
        for x in (8, 29, 51):
            wall.fill("#afa698", (x, 35, 5, 12))
            wall.fill(IVORY, (x, 35, 3, 12))
        return wall

    # Recessed glazed base beneath the white cantilever and its timber soffit.
    glass(62, 53, 342, 24, 7)
    wall.fill("#695047", (62, 53, 342, 3))
    wall.fill(INK, (62, 56, 342, 3))
    wall.fill(STEEL, (62, 66, 342, 2))
    for x in range(69, 404, 25):
        wall.fill("#9b9d9b", (x, 54, 6, 23))
        wall.fill(IVORY, (x, 55, 4, 21))
        wall.fill(SUN, (x, 56, 1, 20))
    for y in (6, 17, 28, 43):
        glass(76, y, 315, 5, 7)
        for x in (103, 260, 301):
            wall.fill(IVORY, (x, y, 9, 5))
    for x in (88, 282):
        for y in (3, 15, 27):
            glass(x, y, 79, 12, 6)
            wall.fill("#3f4650", (x, y, 79, 3))
            wall.fill(SUN, (x-2, y-1, 83, 2))
            for u in range(x+2, x+79, 12):
                wall.fill("#a3a59e", (u, y+1, 4, 11))
                wall.fill(IVORY, (u, y+1, 2, 11))
        wall.fill(SUN, (x-2, 39, 83, 3))
        wall.fill("#babcb6", (x-2, 41, 83, 1))
    wall.fill(SUN, (62, 51, 342, 2))
    # A curtain wall reflects the sky over the shaded concourse.
    wall.fill(INK, (198, 3, 53, 74))
    for y in range(5, 73, 8):
        for x in range(200, 250, 6):
            tone = ("#66869f", "#81a3b7", "#a1c3c8")[((x+y//2) % 37)//13]
            if y > 41:
                tone = "#394f62" if x%12 else "#435d70"
            wall.fill(tone, (x, y, 5, 7))
    wall.fill(STEEL, (193, 53, 62, 4))
    wall.fill("#ced6ce", (193, 53, 62, 1))
    wall.fill(INK, (193, 57, 62, 2))
    return wall


def macronix_props(shape, mask):
    """Use the campus model only on the full, correctly oriented trace."""
    width, depth = mask.get_size()
    if (not (402 <= width <= 410 and 388 <= depth <= 396)
            or not all(mask.get_at(p) for p in ((155, 10), (11, 140), (70, 375), (380, 50)))
            or any(mask.get_at(p) for p in ((50, 40), (234, 48), (40, 260)))):
        return []
    rng = Random(seed_for(shape.id))
    hall, atrium, library = _wings(mask)
    # Hide the covered portion even when the player fades the building.
    visible = atrium.copy()
    visible.erase(library, (0, ATRIUM-LIBRARY))
    props = []

    def emit(image, x, y, ground, kind):
        rect = image.get_rect(topleft=(shape.bounds.x*ART_SCALE+x, shape.bounds.y*ART_SCALE+y))
        props.append(Prop(image, rect, shape.bounds.y+ground/ART_SCALE,
                          kind, ("building", shape.id)))

    for wing, height, roof in ((hall, HALL, _oval(hall)),
                               (atrium, ATRIUM, _concourse(visible)),
                               (library, LIBRARY, _library(library, rng))):
        # Keep the renderer's ground-row sorting so walking behind one end
        # of the roof does not change the draw order of the other end.
        for y in range(0, depth, 3):
            strip = roof.subsurface((0, y, width, min(3, depth-y)))
            box = strip.get_bounding_rect()
            if box:
                emit(strip.subsurface(box).copy(), box.x, y+box.y-height,
                     y+box.bottom, "building-roof")
        if height == ATRIUM:
            continue
        wall = _facade(width, height, rng)
        # Each column hangs down from the last roof pixel. Only the upper
        # glass band of the oval is exposed above the adjoining concourse.
        panels = {}
        for x in range(width):
            # The entrance notch can expose two edges in the same column.
            below = depth+height
            for y in range(depth-1, -1, -1):
                if not wing.get_at((x, y)):
                    continue
                bottom = y+1
                if bottom < below:
                    drop = min(height, below-bottom)
                    if height == HALL and atrium.get_at((x, bottom)):
                        drop = height-ATRIUM
                    panels.setdefault(bottom, []).append((x, drop))
                below = y
        for bottom, columns in panels.items():
            left = columns[0][0]
            panel = pygame.Surface((columns[-1][0]-left+1, height), pygame.SRCALPHA)
            for x, drop in columns:
                panel.blit(wall, (x-left, 0), (x, 0, 1, drop))
            emit(panel, left, bottom-height, bottom, "building-wall")
    return props
