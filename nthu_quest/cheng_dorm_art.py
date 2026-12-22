"""誠齋 in campus art pixels. Facades and porch from NTHU Student Housing:
https://sthousing.site.nthu.edu.tw/p/404-1254-13682.php?Lang=zh-tw
"""
from math import ceil
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 21
HEIGHT = 3 * STOREY + 7
PORCH = 23
WHITE = "#fffcec"
TILE = "#e2e5df"
INK = "#314350"
FAN = "#526369"
GOLD = "#ffdf8e"
GREEN = "#19453f"
DECK = "#8295a6"


def _tiles(width, height, rng):
    wall = pygame.Surface((width, height))
    wall.fill(TILE)
    for y in range(2, height, 2):
        for x in range(y % 4, width, 4):
            wall.fill(rng.choice(("#cdd3d0", "#d5dad6", TILE, WHITE)), (x, y, 3, 1))
    wall.fill(WHITE, (0, 0, width, 2))
    wall.fill("#888c82", (0, height-2, width, 2))
    return wall


def _window(wall, x, y, width, height, rng):
    wall.fill("#9ca39f", (x-1, y-1, width+2, height+2))
    wall.fill(INK, (x, y, width, height))
    mid = x + width//2
    for left, right in ((x, mid), (mid+1, x+width)):
        glass = rng.choice(("#486472", "#748f99", "#61808b", "#a9b9b5", "#546775"))
        wall.fill(glass, (left, y+1, right-left, height-1))
    wall.fill("#d1d6c9", (mid, y, 1, height))
    wall.fill(WHITE, (x-1, y+height, width+2, 1))


def _rooms(wall, feet, rng):
    """Fold the two rows of windows at each projecting corner. The condensers
    hang level, so compensate for the wall slope when placing their grilles.
    """
    width = wall.get_width()
    for bay in range(13):
        x, end = round(width*bay/13), round(width*(bay+1)/13)
        w = end-x
        panel = _tiles(w, HEIGHT, rng)
        for floor in range(3):
            y = 5 + floor*STOREY
            _window(panel, 2, y, 9, 5, rng)
            _window(panel, 2, y+8, 9, 5, rng)
        panel.fill("#abb8c2", (8, 0, w-8, HEIGHT), pygame.BLEND_RGB_MULT)
        panel.fill("#899599", (w-2, 0, 1, HEIGHT))
        panel.fill("#cdd4d2", (w-1, 0, 1, HEIGHT))
        for i in range(w):
            # Keep the lit panes level except for a one-pixel fall. The
            # return recedes sharply into the drainpipe at the next bay.
            if i <= 7:
                fold = feet[x]-feet[x+i]-int(i >= 5)
            else:
                fold = round(5*(w-1-i)/(w-8))
            wall.fill("#647988", (x+i, 0, 1, fold))
            wall.blit(panel, (x+i, fold), (i, 0, 1, HEIGHT-fold))
        for floor in range(3):
            for i in range(6):
                col = x+7+i
                y = 19 + floor*STOREY + feet[x+9]-feet[col]
                wall.fill("#69777c", (col, y+1, 1, 5))
                wall.fill("#d0d6cf", (col, y, 1, 5))
                wall.set_at((col, y), WHITE)
                if 1 <= i <= 3:
                    wall.fill(FAN, (col, y+1, 1, 3))
                if i == 2:
                    wall.set_at((col, y+2), "#a3b0aa")


# Raised metal characters on the end wall. Keep their strokes level at game zoom.
_NAME = (
    ("..#.....#.#", "........#..", "#####.#####", "......#.#..",
     ".###..#.#..", "......###.#", ".###..#.#.#", "......#..#.",
     ".###..#..#.", ".#.#..#.#.#", ".###.#.#..#"),
    (".....#.....", "###########", ".#.#####.#.", "..#..#..#..",
     ".#.#.#.#.#.", "#..#.#.#..#", ".#.......#.", ".#########.",
     ".#.......#.", ".#########.", ".#...#...#.", "#..#.#.#..#"),
)


def _end(wall, edge, feet, rng):
    w = wall.get_width()
    if edge == 8:
        for y in (11, 32):
            _window(wall, 1, y, 4, 9, rng)
        wall.fill("#485959", (1, HEIGHT-18, 8, 16))
        wall.fill("#739394", (2, HEIGHT-14, 6, 10))
        wall.fill("#e7e4ce", (10, HEIGHT-14, 6, 12))
        wall.fill("#51727c", (11, HEIGHT-12, 4, 5))
        wall.fill(INK, (11, HEIGHT-5, 4, 1))
    elif edge == 10:
        for y in (8, 29, 50):
            _window(wall, 3, y, w-6, 5, rng)
    wall.fill("#b0bfcf", special_flags=pygame.BLEND_RGB_MULT)
    if edge == 8:
        for offset, color in ((1, "#424854"), (0, GOLD)):
            for j, glyph in enumerate(_NAME):
                for y, row in enumerate(glyph):
                    for x, pixel in enumerate(row):
                        if pixel == "#":
                            top = 19+j*15+feet[6]-feet[x+6]
                            wall.set_at((x+6, top+y+offset), color)


def _entrance(wall):
    """Tiled lintel and piers, dark green glazing, collection bins and steps."""
    w = wall.get_width()
    wall.fill("#8a9089", (0, 3, w, 1))
    wall.fill("#fff0c3", (0, 4, w, 1))
    wall.fill("#253636", (3, 5, w-6, 14))
    for x in range(4, w-6, 4):
        wall.fill("#637e7d", (x, 5, 3, 3))
        wall.fill("#3d5959", (x, 10, 3, 8))
        wall.fill(GREEN, (x-1, 8, 1, 11))
    wall.fill(GREEN, (3, 8, w-6, 2))
    for x in (2, w//2-1, w-5):
        wall.fill("#c9c8b6", (x, 5, 3, 14))
        wall.fill(WHITE, (x, 5, 1, 14))
    for x in (5, 10, 16, 24):
        wall.fill("#f3ebd0", (x, 10, 2, 3))
    for x in (29, 33):
        pygame.draw.circle(wall, "#a25478", (x, 13), 1)
    for i, color in enumerate(("#489280", "#4986b4", "#aa4946")):
        x = 7 + i*4
        wall.fill("#dcd6b7", (x, 13, 4, 6))
        wall.fill(color, (x+1, 15, 2, 4))
        wall.fill(INK, (x+1, 14, 2, 1))
    for y in (19, 21):
        wall.fill("#c0c5b9", (0, y, w, 1))
        wall.fill("#697575", (0, y+1, w, 1))


def _roof(mask, ring, rng):
    """Interpret the flat deck in the campus blue-grey palette."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(DECK)
    along = (ring[5]-ring[6]).normalize()
    across = along.rotate(90)

    def point(u, v, z=0):
        p = ring[6]+along*u+across*v
        return round(p.x), round(p.y-z)

    for v in range(0, 90, 12):
        pygame.draw.line(roof, "#758797", point(-10, v), point(240, v))
    for u in range(0, 240, 24):
        pygame.draw.line(roof, "#798d9f", point(u, -10), point(u, 90))
    for _ in range(mask.count()//26):
        x, y = rng.randrange(roof.get_width()), rng.randrange(roof.get_height())
        roof.fill(rng.choice(("#9eafb5", "#758797")), (x, y, 2, 1))
    for dz, color in ((0, "#586879"), (2, "#c1cbc7")):
        pipe = [(15, 45), (51, 45), (51, 50), (182, 50), (182, 45), (220, 45)]
        pygame.draw.lines(roof, color, False, [point(u, v, dz) for u, v in pipe], 2)
        for u in (63, 76, 156, 169):
            pygame.draw.line(roof, color, point(u, 40, dz), point(u, 50, dz))

    def housing(u, v, w, d, h):
        corners = [(u, v), (u+w, v), (u+w, v+d), (u, v+d)]
        base = [point(*p) for p in corners]
        lid = [point(*p, h) for p in corners]
        pygame.draw.polygon(roof, "#586879", [(x+5, y+2) for x, y in base])
        for i, color in ((0, "#a1b1b4"), (3, TILE)):
            pygame.draw.polygon(roof, color, [base[i], base[i-1], lid[i-1], lid[i]])
        pygame.draw.polygon(roof, "#99acb0", lid)
        pygame.draw.lines(roof, WHITE, True, lid, 2)
        if h > 6:
            for x in range(u+4, u+w-4, 5):
                pygame.draw.line(roof, "#566c74", point(x, v+d, 4), point(x+2, v+d, 4), 2)
        else:
            for y in range(v+2, v+d-1, 2):
                pygame.draw.line(roof, "#516877", point(u+1, y, h), point(u+w-2, y, h))

    housing(5, 32, 24, 24, 10)
    housing(201, 38, 24, 24, 10)
    for u in (59, 72, 152, 165):
        housing(u, 32, 9, 9, 4)
    for color in (WHITE, TILE, "#536676", "#66798a"):
        inset = mask.copy()
        for shift in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            inset = inset.overlap_mask(mask, shift)
        rim = mask.copy()
        rim.erase(inset, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        mask = inset
    return roof


def _project(props, shape, mask, height, roof, walls):
    """Project smooth window courses, sorting each strip at the rasterized
    wall foot. Recesses can have more than one wall in the same column.
    """
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    front = mask.copy()
    front.erase(mask, (0, -1))
    for run in front.get_bounding_rects():
        foot = run.bottom
        strip = pygame.Surface((run.width, height), pygame.SRCALPHA)
        for x in range(run.left, run.right):
            # Match the pixel to the nearest traced facade at its own depth.
            best = float("inf")
            for left, feet, wall in walls:
                i = min(len(feet)-1, max(0, x-left))
                y = feet[i]
                distance = abs(y-foot)+3*abs(x-left-i)
                if distance < best:
                    best, src, col, dy = distance, wall, i, y-foot
            dx = x-run.x
            strip.fill(src.get_at((col, 0 if dy > 0 else height-1)), (dx, 0, 1, height))
            strip.blit(src, (dx, dy), (col, 0, 1, height))
        visible = pygame.Mask(strip.get_size(), fill=True)
        visible.erase(mask, (-run.left, -foot))
        if visible.count():
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, run.left, foot-height, foot, "building-wall")
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom, "building-roof")


def cheng_dorm_props(shape, rings, mask):
    if len(rings) != 1 or len(rings[0]) != 21:
        return []
    ring = rings[0]
    start = min(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:]+ring[:start]
    if ring[1].x > ring[0].x:
        ring = ring[:1]+ring[:0:-1]
    anchors = {0: (175, 1), 5: (143, 37), 6: (1, 148), 8: (14, 179), 9: (33, 202),
               11: (55, 215), 12: (124, 161), 13: (139, 177), 14: (183, 141),
               15: (167, 124), 16: (235, 67)}
    main_edges = (1, 2, 6, 8, 9, 10, 11, 17)
    if any(ring[i].distance_to(p) > 2 for i, p in anchors.items()):
        return []
    if any(round(ring[i+1].x)-round(ring[i].x) < (17 if i == 8 else 1)
           for i in main_edges):
        return []
    # The middle projection is a single-storey canopy. Partition only the
    # local drawing mask, keeping even the stepped pixels around the corners.
    main = mask.copy()
    a, b = ring[12], ring[15]
    # Work in map cells so adjacent diagonal runs stay separate after scaling.
    column = pygame.Mask((ART_SCALE, mask.get_size()[1]), fill=True)
    for x in range(round(a.x/ART_SCALE), ceil(ring[14].x/ART_SCALE)):
        t = min(1, ((x+.5)*ART_SCALE-a.x)/(b.x-a.x))
        top = round(a.lerp(b, t).y/ART_SCALE)*ART_SCALE
        main.erase(column, (x*ART_SCALE, top))
    canopy = mask.copy()
    canopy.erase(main, (0, 0))

    rng = Random(seed_for(shape.id))
    props = []

    def facade(edge):
        # A continuous run of rooms above the entrance, from corner 11 to 16.
        a, b = ring[edge], ring[16 if edge == 11 else edge+1]
        width = round(b.x)-round(a.x)
        feet = [round(a.y+(b.y-a.y)*(i+.5)/width) for i in range(width)]
        wall = _tiles(width, PORCH if edge in (12, 13) else HEIGHT, rng)
        if edge == 11:
            _rooms(wall, feet, rng)
        elif edge == 13:
            _entrance(wall)
        else:
            _end(wall, edge, feet, rng)
        return round(a.x), feet, wall

    walls = [facade(i) for i in main_edges]
    _project(props, shape, main, HEIGHT, _roof(main, ring, rng), walls)
    lid = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    lid.fill("#b4c1bf")
    pygame.draw.lines(lid, WHITE, False, ring[12:15], 2)
    _project(props, shape, canopy, PORCH, lid, [facade(12), facade(13)])
    return props
