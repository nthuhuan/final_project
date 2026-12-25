"""General Building I, from the clock lawn and above.

https://attractions.site.nthu.edu.tw/p/406-1515-186982,r8697.php?Lang=zh-tw
https://commons.wikimedia.org/wiki/File:NTHU_General_buildings_20240406.jpg
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


HEIGHT = 54
WHITE = "#f2f0e4"
LIGHT = "#fff9e8"
SHADE = "#bbc6c6"
REVEAL = "#75858e"
INK = "#293e4d"


def _elevation(width, side, service, rng):
    """Three recessed ribbons of glass, interrupted by broad white piers."""
    wall = pygame.Surface((width, HEIGHT+1))
    face, edge = (("#d6dcd7", SHADE) if side else (WHITE, "#dedfd7"))
    wall.fill(face)
    wall.fill(edge, (0, 0, 2, HEIGHT))
    wall.fill(REVEAL, (0, HEIGHT-2, width, 3))
    if width < 10:
        return wall
    bays = max(1, round(width/23))
    for bay in range(bays):
        left = round(bay*width/bays)+1
        right = round((bay+1)*width/bays)-1
        span = right-left
        wall.fill(edge, (left-1, 0, 1, HEIGHT-2))
        wall.fill(LIGHT if not side else WHITE, (right, 0, 1, HEIGHT-2))
        for y in (8, 24, 41):
            wall.fill(REVEAL, (left, y-1, span, 10))
            wall.fill(INK, (left, y, span, 8))
            for x in range(left+1, right, 4):
                w = min(3, right-x)
                blind = rng.randrange(5) == 0
                glass = rng.choice(("#69909c", "#527484", "#759ba4", "#517082"))
                wall.fill(glass, (x, y+1, w, 6))
                wall.fill("#a3c4c5", (x, y+1, w, 2))
                wall.fill("#485f6c", (x, y+6, w, 2))
                if blind:
                    wall.fill("#b9bbb2", (x, y+1, w, rng.randint(3, 7)))
            wall.fill(edge, (left, y+9, span, 2))
            wall.fill(WHITE if side else LIGHT, (left, y+9, span, 1))
            if y == 8 and side and bay % 3 == 1:
                wall.fill(REVEAL, (left+3, y+7, 7, 5))
                wall.fill(WHITE, (left+2, y+6, 7, 5))
                wall.fill("#788a8f", (left+3, y+7, 3, 3))
    if service:
        _doors(wall, 0, 36, 15)
    return wall


def _doors(image, x, y, width):
    image.fill(INK, (x, y, width, 18))
    for i in range(x+1, x+width, 5):
        w = min(4, x+width-i)
        image.fill("#43717c", (i, y+2, w, 14))
        image.fill("#85b4b3", (i, y+2, w, 3))
        image.fill("#304f5e", (i, y+6, w, 10))
        image.fill("#ffe1a0", (i, y+10, 1, 3))
    image.fill(SHADE, (x, y+17, width, 1))


def _lawn_front(wall, rng):
    """The projecting end bays have hedges below the office windows."""
    width = wall.get_width()
    for x in range(1, width-1):
        top = rng.choice((46, 47, 47, 48))
        wall.fill("#344d40", (x, top, 1, HEIGHT-top))
        wall.fill(rng.choice(("#546e43", "#617c4c", "#476649")), (x, top, 1, 4))
        wall.fill(rng.choice(("#95a65c", "#799353")), (x, top, 1, rng.randint(1, 2)))
    if width >= 30:
        for x in (3, 12, 21):
            wall.fill(REVEAL, (x+1, 17, 7, 5))
            wall.fill("#e5e3d7", (x, 16, 7, 5))
            wall.fill("#849395", (x+1, 17, 3, 3))
            wall.fill(LIGHT, (x, 16, 7, 1))


def _portico(corners, emit):
    """A low box canopy with green waterproofing over the glass lobby."""
    a, b, c, d = [p-(50, 102) for p in corners]
    image = pygame.Surface((30, 56), pygame.SRCALPHA)
    lobby = pygame.Surface((18, 18))
    _doors(lobby, 0, 0, 18)
    for i in range(18):
        p = b.lerp(c, i/18)
        image.blit(lobby, (round(p.x)+2, round(p.y)-20), (i, 0, 1, 18))
        image.fill("#c7c6b6", (round(p.x), round(p.y)-2, 3, 3))
    for p in (b, c):
        x, y = round(p.x), round(p.y)
        image.fill(REVEAL, (x-1, y-20, 4, 20))
        image.fill(WHITE, (x-1, y-20, 3, 19))
    for offset in range(18, 26):
        color = REVEAL if offset == 18 else WHITE
        pygame.draw.line(image, color, b-(0, offset), c-(0, offset))
        pygame.draw.line(image, SHADE, c-(0, offset), d-(0, offset))
    pygame.draw.polygon(image, LIGHT, [p-(0, 26) for p in (a, b, c, d)])
    pygame.draw.polygon(image, "#689b87", [(8, 6), (5, 8), (20, 27), (24, 25)])
    # Split at the doorway so the far post stays behind an exiting player
    # and the near post stays in front of the sloping facade.
    for x in range(0, 30, 5):
        foot = corners[1].lerp(corners[2], min(1, (x+2)/18)).y
        emit(image.subsurface((x, 0, 5, 56)), 50+x, 102, foot, "building-wall")


def _roof(size, outline, rng):
    roof = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(roof, "#b3c1c4", outline)
    mask = pygame.mask.from_surface(roof)
    for _ in range(540):
        patch = rng.randrange(size[0]), rng.randrange(size[1]), rng.randint(1, 5), 2
        roof.fill(rng.choice(("#a8b8bc", "#c0cbca")), patch)

    # Local axes run along the frontage and back from the lawn respectively.
    def point(u, v, z=0):
        return round(2+.63*u+.777*v), round(71+.777*u-.63*v-z)

    def face(color, *corners):
        pygame.draw.polygon(roof, color, [point(*p) for p in corners])

    def line(color, a, b, width=1):
        pygame.draw.line(roof, color, point(*a), point(*b), width)

    def deck(color, u, v, w, h, z=0):
        face(color, (u, v, z), (u+w, v, z), (u+w, v+h, z), (u, v+h, z))

    def block(u, v, w, h, z):
        deck("#81949b", u+4, v-2, w, h)
        face(WHITE, (u, v), (u+w, v), (u+w, v, z), (u, v, z))
        face(SHADE, (u+w, v), (u+w, v+h), (u+w, v+h, z), (u+w, v, z))
        deck(LIGHT, u, v, w, h, z)
        deck("#a5b3b4", u+2, v+2, w-4, h-4, z)

    def solar(u, v, w, h, z=0):
        """Separate raised banks with silver rails and a tilted blue face."""
        deck("#75868e", u+2, v-3, w, h, z)
        for x in range(u+2, u+w, 10):
            line(INK, (x, v, z), (x, v, z+5), 2)
        face("#23374d", (u, v, z+2), (u+w, v, z+2), (u+w, v+h, z+6), (u, v+h, z+6))
        for i in range(0, w, 8):
            color = ("#324e70", "#3c6083", "#416684", "#345673")[(i//8+u) % 4]
            face(color, (u+i, v, z+3), (u+i+8, v, z+3),
                 (u+i+8, v+h, z+6), (u+i, v+h, z+6))
        for i in range(0, w+1, 8):
            line("#819eaf", (u+i, v, z+3), (u+i, v+h, z+6))
        for j in range(0, h+1, 7):
            level = z+3+3*j/h
            line("#a9c3cd" if j == h else "#7795ab", (u, v+j, level), (u+w, v+j, level))

    for v in (16, 34, 52, 70):
        line("#98adb4", (-25, v), (185, v))
    deck("#99b4a5", 142, 111, 116, 158)
    for u in range(142, 259, 16):
        line("#8ca6a0", (u, 111), (u, 269))
    for v in range(111, 270, 16):
        line("#8ca6a0", (142, v), (258, v))
    pygame.draw.lines(roof, REVEAL, True, outline, 9)
    pygame.draw.lines(roof, WHITE, True, outline, 5)
    pygame.draw.lines(roof, LIGHT, True, outline)
    # Clip only the slab. Raised objects can project above the far parapet.
    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    # Rear plant room, ribbed screen and descending white glazed frame.
    solar(152, 232, 96, 28)
    for v in (218, 232, 246):
        block(139, v, 9, 10, 4)
        line(INK, (142, v+3, 4), (142, v+7, 4), 2)
    block(147, 127, 55, 85, 25)
    for z in range(2, 22):
        line("#657d91" if z%3 else "#788e9f", (153, 127, z), (196, 127, z))
    solar(150, 130, 48, 77, 25)
    deck("#7d998e", 204, 131, 40, 68)
    face("#486472", (202, 135, 25), (241, 135), (202, 135))
    line(WHITE, (202, 135), (241, 135), 2)
    face("#668795", (202, 135, 25), (241, 135), (241, 202), (202, 202, 25))
    for v in range(135, 203, 8):
        line(WHITE, (202, v, 25), (241, v))
    for i in range(7):
        u, z = 202+6.5*i, 25-25*i/6
        line(WHITE, (u, 135), (u, 135, z))
        line(LIGHT, (u, 135, z), (u, 202, z))

    # Stair head and condenser bank at the bare end of the main roof.
    for v in (58, 61):
        line("#778991", (20, v), (158, v), 2)
        line("#d9dfd8", (20, v, 1), (158, v, 1))
        line("#d9dfd8", (20, 47), (20, v, 1))
    block(-16, 34, 25, 29, 12)
    for z in (3, 5, 7):
        line(REVEAL, (-13, 34, z), (5, 34, z))
    block(-11, 43, 12, 12, 21)
    for u in (16, 29):
        block(u, 44, 11, 12, 5)
        center = point(u+5, 50, 5)
        pygame.draw.circle(roof, INK, center, 4)
        pygame.draw.circle(roof, SHADE, center, 2)
    for u in (44, 89, 134):
        solar(u, 13, 40, 42)
    return roof


def administration_props(shape, rings):
    """Anchor the portico to the setback on the lawn side of the main wing."""
    if len(rings) != 1 or len(rings[0]) != 47:
        return []
    ring = rings[0]
    start = min(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:]+ring[:start]
    if ring[1].x > ring[0].x:
        ring = ring[:1]+ring[:0:-1]
    if any(ring[i].distance_to(p) > 2 for i, p in
           ((0, (311, 2)), (22, (2, 71)), (26, (52, 134)), (44, (382, 104)))):
        return []
    rng = Random(seed_for(shape.id))
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=origin+(x, y))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    # The projection at the door is only one storey high. Continue the upper
    # windows along the recessed wall behind it.
    outline = ring[:26]+ring[28:]
    for a, b in zip(outline, outline[1:]+outline[:1]):
        left, right = round(a.x), round(b.x)
        if left >= right:
            continue
        wall = _elevation(right-left, b.y < a.y, a == ring[39], rng)
        if a in (ring[22], ring[30]):
            _lawn_front(wall, rng)
        for x in range(left, right, 4):
            width = min(4, right-x)
            feet = [round(a.y+(b.y-a.y)*(i+.5-left)/(right-left)) for i in range(x, x+width)]
            top = min(feet)-HEIGHT
            panel = pygame.Surface((width, max(feet)-top+1), pygame.SRCALPHA)
            for i, foot in enumerate(feet):
                panel.blit(wall, (i, foot-HEIGHT-top), (x+i-left, 0, 1, HEIGHT+1))
            emit(panel, x, top, feet[width//2], "building-wall")

    roof = _roof((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), outline, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y+box.y-HEIGHT, y+box.bottom, "building-roof")
    _portico(ring[25:29], emit)
    return props
