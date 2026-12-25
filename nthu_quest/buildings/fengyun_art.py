"""Fengyun Hall, looking across the lakeside terraces towards the footbridge.

https://alumni.site.nthu.edu.tw/p/404-1346-155111.php?Lang=zh-tw
https://ipe.site.nthu.edu.tw/p/412-1300-20301.php?Lang=en
Roofs: NLSC orthophoto of 2024. The round end over the drive: photograph of
December 2026 taken from the road beside the building.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..flat_roof_art import FlatRoof


TILE = "#deddd1"
LIGHT = "#fff6dc"
SHADE = "#959fa0"
INK = "#344451"
FRAME = "#486572"


def _glass(image, x, y, width, height, pitch, *, turquoise=False):
    """Reflect the sky and tree line in continuous panes around each bend."""
    sky, mid, dark = (("#a1e4db", "#63bbb8", "#408e98") if turquoise else
                      ("#abd7d9", "#76a9b8", "#4e7b8c"))
    image.fill(INK, (x-1, y-1, width+2, height+2))
    for i in range(width):
        u = i % pitch
        image.fill(mid, (x+i, y, 1, height))
        image.fill(sky, (x+i, y, 1, 2))
        for j in range(height):
            if (i+j//2) % 24 in (4, 5, 8):
                image.set_at((x+i, y+j), sky)
            if j >= height-2-(i//3*7+i//5) % 3:
                image.set_at((x+i, y+j), dark)
        if u == 0:
            image.fill(FRAME, (x+i, y, 1, height))
        elif u == 1:
            image.fill("#c6e2d6", (x+i, y, 1, height))
    for row in ((3, 11, 20) if turquoise else (height-3,)):
        image.fill(FRAME, (x, y+row, width, 1))
    image.fill(LIGHT, (x-1, y+height+1, width+2, 1))


def _walls(width, height, rng):
    wall = pygame.Surface((width, height))
    wall.fill(TILE)
    # Broken grout lines on the small off-white tiles.
    for x in range(0, width, 4):
        wall.fill("#d3d3c9", (x, 0, 1, height))
        for y in range(3, height, 4):
            if rng.randrange(3):
                wall.fill("#cbcfc6", (x, y, 4, 1))
    wall.fill(SHADE, (0, height-2, width, 2))
    if height == 32:
        _glass(wall, 6, 4, 127, 10, 7)
        wall.fill(INK, (0, 18, width, 14))
        for x in range(3, width, 7):
            wall.fill("#426270", (x, 21, 6, 10))
            wall.fill("#71949a", (x, 22, 6, 2))
        for x in range(10, width, 24):
            wall.fill("#717e82", (x, 18, 5, 14))
            wall.fill("#babdb2", (x, 20, 3, 12))
    elif height == 48:
        for y in (4, 20, 36):
            _glass(wall, 38, y, 76, 9, 6)
            _glass(wall, 119, y, 80, 10, 7)
            _glass(wall, 203, y, 22, 9, 5)
        for x in (116, 130, 187, 201):
            wall.fill(SHADE, (x, 2, 3, 46))
            wall.fill(TILE, (x, 1, 2, 46))
        for x in (139, 175):
            wall.fill(FRAME, (x, 4, 1, 42))
    elif height == 64:
        for y in (5, 21, 37, 53):
            _glass(wall, 136, y, 67, 8, 6)
        # The two upper floors share a single curved curtain wall. Below,
        # the pillars frame a deep soffit and the recessed glass lobby.
        _glass(wall, 217, 6, 39, 23, 8, turquoise=True)
        wall.fill("#283440", (216, 35, 53, 29))
        wall.fill("#394852", (218, 39, 49, 25))
        for x in range(221, 266, 6):
            wall.fill("#36626a", (x, 43, 5, 19))
            wall.fill("#649498", (x, 44, 5, 3))
            wall.fill(INK, (x, 49, 5, 1))
        for x in (224, 254):
            wall.fill(SHADE, (x, 35, 6, 29))
            wall.fill(TILE, (x, 36, 4, 28))
            wall.fill(LIGHT, (x, 37, 1, 27))
        # Twin lanterns in the shade of the arcade.
        wall.fill("#26353c", (237, 44, 2, 20))
        wall.fill("#26353c", (233, 45, 10, 1))
        for x in (233, 242):
            wall.fill("#293338", (x-2, 46, 5, 6))
            wall.fill("#db9855", (x-1, 47, 3, 4))
            wall.fill("#ffe69b", (x, 47, 2, 3))
        # The actual east doors sit back behind the end column.
        for y in (6, 22):
            _glass(wall, 260, y, 10, 9, 5)
        for x in (259, 265):
            wall.fill("#b1c2b8", (x, 46, 7, 18))
            wall.fill("#264650", (x+1, 47, 5, 16))
            wall.fill("#54838b", (x+1, 48, 5, 4))
        for x in (263, 267):
            wall.fill("#ffdc85", (x, 55, 1, 4))
    elif height == 88:
        _tower(wall)
    return wall


# Two vertical inscriptions on the white stair tower, in nine-pixel type.
_LETTERS = {
    "風": (0x0fe, 0x082, 0x0ba, 0x092, 0x0ba, 0x0ba, 0x092, 0x0be, 0x103),
    "雲": (0x0fe, 0x010, 0x1ff, 0x155, 0x054, 0x0fe, 0x1ff, 0x044, 0x0fa),
    "際": (0x1a9, 0x16f, 0x155, 0x1aa, 0x15d, 0x100, 0x1bf, 0x12a, 0x149),
    "會": (0x010, 0x06c, 0x183, 0x0fe, 0x0aa, 0x0fe, 0x044, 0x07c, 0x07c),
    "水": (0x010, 0x010, 0x012, 0x1d4, 0x058, 0x058, 0x094, 0x112, 0x031),
    "木": (0x010, 0x010, 0x1ff, 0x038, 0x054, 0x092, 0x111, 0x010, 0x010),
    "清": (0x088, 0x03e, 0x088, 0x07f, 0x022, 0x0be, 0x122, 0x13e, 0x126),
    "華": (0x044, 0x1ff, 0x044, 0x0fe, 0x054, 0x1ff, 0x054, 0x0fe, 0x010),
}


def _tower(wall):
    wall.fill("#a0a8a7", (192, 0, 5, 88))
    wall.fill(LIGHT, (197, 0, 1, 88))
    for x, top, text in ((212, 5, "風雲際會"), (200, 12, "水木清華")):
        for i, char in enumerate(text):
            for y, row in enumerate(_LETTERS[char]):
                for bit in range(9):
                    if row & (1 << bit):
                        wall.set_at((x+8-bit, top+i*11+y), "#28564f")
    for y in (50, 63, 76):
        wall.fill(SHADE, (212, y, 9, 11))
        for x in range(212, 221, 3):
            for dy in range(0, 11, 3):
                wall.fill("#647a82", (x, y+dy, 2, 2))


def _planter(roof, x, y, width, rng):
    roof.fill("#717f7e", (x+2, y+3, width, 6))
    roof.fill("#e7debf", (x, y, width, 6))
    for u in range(x+1, x+width-1):
        roof.fill("#42594e", (u, y-1, 1, 5))
        roof.fill(rng.choice(("#658358", "#77954f", "#92a75e")), (u, y-2, 1, 4))
        roof.fill(rng.choice(("#afbc68", "#c4ca7e")), (u, y-rng.randrange(2, 4), 1, 1))


def _roof(size, outline, height, rng):
    roof = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(roof, "white", outline)
    mask = pygame.mask.from_surface(roof)
    bounds = roof.get_bounding_rect()
    # Whitewashed upper decks; the terraces below them keep a sandy coat.
    base, seam = ("#e9e5da", "#dbd6ca") if height >= 64 else ("#e3dccd", "#d4ccbc")
    roof.fill(base)
    for x in range(7, size[0], 14):
        pygame.draw.line(roof, seam, (x, 0), (x+13, size[1]))
    for y in range(9, size[1], 14):
        pygame.draw.line(roof, seam, (0, y), (size[0], y-16))
    for _ in range(bounds.w*bounds.h//38):
        p = rng.randrange(bounds.left, bounds.right), rng.randrange(bounds.top, bounds.bottom)
        roof.fill(rng.choice((seam, "#f1eee5", "#cfc8b9")), (*p, rng.randint(1, 3), 1))
    if height == 32:
        _planter(roof, 15, 116, 17, rng)
        _planter(roof, 80, 160, 24, rng)
        pygame.draw.polygon(roof, "#c9bda9", [(33, 96), (130, 95), (130, 192),
                            (118, 188), (108, 161), (91, 145), (47, 136), (33, 124)])
    if height == 48:
        pygame.draw.polygon(roof, "#d9c3a8", [(130, 70), (220, 76), (220, 192),
                            (186, 188), (177, 161), (152, 166), (139, 159)])
        _planter(roof, 142, 192, 18, rng)
        _planter(roof, 163, 192, 16, rng)
    if height in (48, 64):
        # The field of solar panels runs on from the terrace onto the main roof.
        deck = FlatRoof(size, (0, 0), (1, 0), rng)
        deck.image = roof
        for panels in (((88, 110, 45, 14), (88, 124, 45, 26)) if height == 48 else ((142, 101, 44, 40),)):
            deck.solar(*panels)
        if height == 64:
            pygame.draw.polygon(roof, "#c3c3a2", [(150, 44), (176, 22), (212, 22), (212, 40), (206, 41), (206, 44)])
    # Shaded inner parapet and sunlit coping.
    for color, dy, w in (("#879395", 3, 5), (SHADE, 0, 7), (LIGHT, 0, 4)):
        pygame.draw.lines(roof, color, True, [(x, y+dy) for x, y in outline], w)
    pygame.draw.lines(roof, "#66757b", True, outline)
    if height == 32:
        # Three courses of silver railing follow the low, curved terrace.
        for (right, yr), (left, yl) in zip(outline[:11], outline[1:12]):
            for x in range(left, right, 7):
                y = round(yl+(yr-yl)*(x-left)/(right-left))
                roof.fill("#586a71", (x, y-10, 2, 9))
                roof.fill(LIGHT, (x, y-10, 1, 9))
        for dy in (5, 8, 11):
            edge = [(x, y-dy) for x, y in outline[:12]]
            pygame.draw.lines(roof, "#5a6e78", False, edge, 2)
            pygame.draw.lines(roof, "#f3f1dc", False, edge)
    if height == 64:
        # Raised service enclosure, condenser fans and twin pipes.
        roof.fill("#828f90", (165, 51, 41, 40))
        roof.fill("#78858a", (164, 43, 36, 42))
        roof.fill(TILE, (164, 43, 32, 42))
        roof.fill(LIGHT, (164, 43, 36, 32))
        roof.fill("#a4afac", (166, 45, 32, 28))
        roof.fill("#4f5c63", (169, 77, 9, 8))
        for x in (179, 188):
            roof.fill("#758185", (x+1, 52, 8, 15))
            roof.fill("#d4d5c6", (x, 50, 8, 14))
            for y in range(52, 63, 2):
                roof.fill("#63777a", (x+1, y, 6, 1))
        for y in range(77, 84, 2):
            roof.fill("#79898a", (184, y, 8, 1))
        for dy in (0, 4):
            roof.fill("#7f9190", (200, 71+dy, 38, 3))
            roof.fill("#e4e0cd", (200, 71+dy, 38, 1))
        for x in (214, 231):
            roof.fill("#728183", (x+2, 76, 16, 18))
            roof.fill("#8b9392", (x, 73, 15, 18))
            roof.fill("#e2dfcc", (x, 73, 14, 14))
            for radius, color in ((6, SHADE), (5, INK), (2, "#c9ccc2")):
                pygame.draw.circle(roof, color, (x+7, 80), radius)
            for dx, dy in ((-3, -2), (2, -3), (3, 2), (-2, 3)):
                roof.fill("#819496", (x+6+dx, 79+dy, 2, 2))
    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def _landing():
    """Short glazed canopy where the existing bridge meets the third floor."""
    image = pygame.Surface((32, 19), pygame.SRCALPHA)
    image.fill("#788487", (3, 4, 29, 15))
    image.fill(INK, (0, 0, 28, 15))
    image.fill("#54737c", (2, 1, 24, 12))
    for x in (2, 9, 16, 23):
        image.fill("#83b6bc", (x, 2, 4, 9))
        image.fill("#b3dad5", (x, 3, 4, 2))
    for x in (0, 26):
        image.fill(TILE, (x, 0, 3, 16))
    image.fill(LIGHT, (0, 0, 29, 1))
    image.fill(TILE, (0, 12, 29, 2))
    return image


# The round end of the upper floors, carried on two columns over the drive.
OVERHANG = ((274, 72), (298, 72), (304, 82), (309, 97), (310, 112), (307, 128), (301, 140), (274, 142))
SOFFIT = 24


def _overhang(emit, rng):
    """The drive to the lake passes below it, between the hall and the hedge."""
    top, bottom = OVERHANG[0][1], OVERHANG[-1][1]
    left, right = OVERHANG[0][0], max(x for x, _ in OVERHANG)
    deck = FlatRoof((right+2, bottom+1), (0, 0), (1, 0), rng, base="#e9e5da")
    deck.solar(276, 110, 26, 27)
    ink = pygame.Surface(deck.image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(ink, "white", OVERHANG)
    plan = pygame.mask.from_surface(ink)
    for color, dy, w in (("#879395", 3, 4), (LIGHT, 0, 4)):
        pygame.draw.lines(deck.image, color, False, [(x, y+dy) for x, y in OVERHANG], w)
    plan.to_surface(deck.image, setcolor=None, unsetcolor=(0, 0, 0, 0))
    for y in range(top, bottom+1, 3):
        row = deck.image.subsurface((0, y, right+2, min(3, bottom+1-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-64, y+box.bottom, "building-roof")
    # The white band of the round end: a ribbon of blue glass above the soffit.
    deep = 64-SOFFIT
    for x in range(left, right+1, 2):
        column = [y for y in range(top, bottom+1) if plan.get_at((min(x, right), y))]
        if not column:
            continue
        foot = column[-1]+1
        band = pygame.Surface((2, deep), pygame.SRCALPHA)
        turn = max(0, (x-296)/16)
        tint = tuple(round(c*(1-.22*turn)) for c in pygame.Color(TILE)[:3])
        band.fill(tint)
        for row in (5, 21):
            band.fill("#4e7b8c", (0, row, 2, 9))
            band.fill("#8fc0c9" if x % 8 else FRAME, (0, row, 2, 3))
            band.fill(LIGHT, (0, row+9, 2, 1))
        band.fill("#6d5642", (0, deep-3, 2, 3))     # The timber boards of the soffit.
        band.fill("#8a6d52", (0, deep-3, 2, 1))
        emit(band, x, foot-64, foot, "building-wall")
    # The upper floors join the hall behind the entrance, clear of its doors.
    link = pygame.Surface((18, 16))
    link.fill("#e9e5da")
    link.fill(LIGHT, (0, 0, 18, 2))
    emit(link, 257, top-64, top+16, "building-roof")
    wall = pygame.Surface((18, deep))
    wall.fill(tuple(round(c*.86) for c in pygame.Color(TILE)[:3]))
    wall.fill(LIGHT, (0, 0, 18, 2))
    for row in (5, 21):
        _glass(wall, 1, row, 16, 8, 5)
    wall.fill("#6d5642", (0, deep-3, 18, 3))
    emit(wall, 257, top+16-64, top+16, "building-wall")
    for x, foot in ((294, 88), (294, 139)):         # Square piers standing in the hedge.
        pier = pygame.Surface((8, SOFFIT+1), pygame.SRCALPHA)
        pier.fill(SHADE)
        pier.fill(TILE, (0, 0, 6, SOFFIT+1))
        pier.fill(LIGHT, (0, 0, 1, SOFFIT+1))
        emit(pier, x, foot-SOFFIT, foot, "building-wall")


def fengyun_props(shape, rings):
    """Register each setback to the long entrance edge and the lakeside arc."""
    if len(rings) != 1 or len(rings[0]) != 60:
        return []
    ring = rings[0]
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) < 0:
        ring = ring[::-1]
    start = max(range(len(ring)), key=lambda i: ring[i].distance_to(ring[i-1]))-1
    ring = ring[start:]+ring[:start]
    if any(ring[i].distance_to(p) > 2 for i, p in
           ((0, (260, 62)), (1, (273, 134)), (16, (160, 232)), (41, (55, 44)))):
        return []
    plan = [(round(p.x), round(p.y)) for p in ring]
    rng = Random(seed_for(shape.id))
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    size = shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    def level(outline, height):
        wall = _walls(size[0], height, rng)
        roof = _roof(size, outline, height, rng)
        # Project the texture one column at a time so the glazing stays
        # continuous over the short segments of the curved SVG outline.
        for (right, yr), (left, yl) in zip(outline, outline[1:]+outline[:1]):
            for x in range(left, right, 5):
                width = min(right-x, 5)
                feet = [round(yl+(yr-yl)*(i-left)/(right-left)) for i in range(x, x+width)]
                top = min(feet)-height
                panel = pygame.Surface((width, max(feet)-top+1), pygame.SRCALPHA)
                for i, foot in enumerate(feet):
                    y = foot-height-top
                    panel.blit(wall, (i, y), (x+i, 0, 1, height))
                emit(panel, x, top, feet[width//2], "building-wall")
        for y in range(0, size[1], 3):
            row = roof.subsurface((0, y, size[0], min(3, size[1]-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom,
                     "building-roof")

    # The west wing ends in an open terrace. Leave the footbridge landing
    # visible by setting the third-floor roof back from the north parapet.
    level(plan[21:41]+[(103, 75), (150, 96), (150, 172)], 32)
    level([(33, 99), (91, 95), (97, 80), plan[47], (211, 96), (209, 160)] +
          plan[10:22]+[(119, 169), (112, 153), (94, 135), (69, 128),
                       (45, 125), (36, 119)], 48)
    # Recess the entry bay to the portal's depth. Projecting the entire
    # curved facade across it would hide actors stepping out onto the road.
    level(plan[47:]+[plan[0], (272, 82), (259, 83), (259, 130), (255, 138),
                     (246, 145), (233, 148), (215, 146), (181, 150),
                     (154, 157), (141, 153), (137, 148)], 64)
    level([(192, 146), (221, 146), (224, 182), (197, 182), (192, 175)], 88)
    steps = pygame.Surface((15, 6))
    for y in (0, 3):
        steps.fill(SHADE, (0, y, 15, 3))
        steps.fill(TILE, (0, y, 15, 2))
    emit(steps, 259, 83, 84, "building-wall")
    hedge = pygame.Surface((14, 32), pygame.SRCALPHA)
    for y in range(4, 27, 6):
        _planter(hedge, 0, y, 8+y//6, rng)
    emit(hedge, 259, 102, 134, "building-wall")
    emit(_landing(), 55, 42, 110, "building-roof")
    hall = len(props)
    _overhang(emit, rng)
    for prop in props[hall:]:
        prop.overhang = True
    return props
