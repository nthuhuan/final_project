"""C. L. Liu Building after the 2024 renovation, in native campus pixels.

Entrance, louvres and All in One: https://www.nthu.edu.tw/hotNews/content/1173
Lake elevation: https://nb.aotter.net/post/66386d07d84e8d755f5c7b6b
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 8
HEIGHT = STOREY * 8 + 5
WHITE = "#fffdf1"
IVORY = "#eeeae0"
STEEL = "#707888"
DARK = "#364052"
BRICK = "#b9645a"


def _facade(width, edge, rng):
    """Paint upright, then shear by whole columns to keep the windows crisp."""
    wall = pygame.Surface((width, HEIGHT))
    shade = edge in (1, 16, 29, 35, 12)
    base, trim, shadow = (("#d2d6d7", "#eef0e9", "#9da9b4") if shade
                          else (IVORY, WHITE, "#b8bdc1"))
    wall.fill(base)

    def bar(color, x, y, w, h):
        wall.fill(color, (x, y, w, h))

    bar(shadow, 0, HEIGHT-3, width, 3)
    bar(trim, 0, 0, width, 3)
    bar(shadow, 0, 3, width, 1)
    bar(trim, 0, 0, 2, HEIGHT)
    bar(shadow, width-2, 0, 2, HEIGHT)
    if edge in (2, 24):  # Solid end piers beside the curved stair landings.
        if edge == 2:
            # Counter the steep slope of this wall so the characters read upright.
            for j, glyph in enumerate(_INSCRIPTION):
                for y, bits in enumerate(glyph):
                    for x in range(13):
                        if bits & (1 << (12-x)):
                            wall.set_at((x+6, 14+14*j+y-round(x*1.19)), DARK)
        return wall
    if edge in (9, 17):
        for y in range(6, HEIGHT-14, STOREY):
            bar(shadow, 3, y, 4, 5)
            bar(DARK, 3, y, 3, 4)
            bar("#889da6", 3, y+2, 3, 1)
        # The small side doors line up with the two secondary portals.
        bar(trim, 1, HEIGHT-14, width-2, 14)
        bar(DARK, 2, HEIGHT-12, width-4, 12)
        bar("#71939f", 3, HEIGHT-10, width-6, 6)
        bar(DARK, width//2, HEIGHT-11, 1, 11)
        bar("#b9d5d0", 3, HEIGHT-10, width-6, 1)
        bar(STEEL, 0, HEIGHT-14, width, 1)
        return wall
    if edge == 13:  # Folded central screen behind the suspended cube.
        bar("#c1c6cb", 0, 0, width//2, HEIGHT)
        bar("#e1dfd8", width//2, 0, width//2, HEIGHT)
        bar(trim, width//2, 0, 1, HEIGHT)
        for y in range(6, HEIGHT, STOREY):
            for x in (2, width-7):
                bar(shadow, x, y, 5, 6)
                bar("#667784", x, y+1, 5, 5)
                bar(base, x+2, y, 1, 6)
                bar(trim, x, y+3, 5, 1)
        return wall

    bays = max(1, round(width/14))
    for i in range(bays):
        left, right = round(width*i/bays), round(width*(i+1)/bays)
        x, w = left+2, right-left-4
        screened = bays > 3 and i in (0, bays-1)
        for y in range(6, HEIGHT, STOREY):
            bar(trim, x-1, y, w+2, 7)
            bar(shadow, x-1, y-1, w+2, 2)
            bar(DARK, x, y, w, 6)
            bar(rng.choice(("#658395", "#7799a8", "#687c8d", "#a48e78")),
                x, y+1, w, 3)
            bar("#a7c8cb", x, y+1, w//2, 1)
            bar("#8e9da5", x, y+3, w, 1)
            bar(base, x+w//2, y, 1, 6)
            if screened:
                for dx in range(0, w, 2):
                    bar("#abb4b8", x+dx, y, 1, 6)
        if screened:
            bar(shadow, left, 0, 1, HEIGHT)
    # Deep metal sunshades in three continuous bands, with narrow supports.
    for y in (3, 3+3*STOREY, 3+6*STOREY):
        bar(shadow, 0, y+3, width, 1)
        bar("#484655", 0, y, width, 3)
        for dy in (0, 2):
            bar("#766c75", 0, y+dy, width, 1)
        for x in range(3, width, 7):
            bar("#615966", x, y, 1, 4)
    return wall


def _roof(mask, ring, rng):
    """Dark weathered concrete, red tiles on the lakeward end, panels and coolers.

    After the NLSC orthophoto (PHOTO2025, marked 2024).
    """
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#7d7c76")
    # Local axes run inland from the lake and across the two wings.
    inland = (ring[1]-ring[2]).normalize()
    across = inland.rotate(-90)

    def point(x, y, z=0):
        p = ring[2]+inland*x+across*y
        return round(p.x), round(p.y-z)

    def line(color, a, b, width=1):
        pygame.draw.line(roof, color, point(*a), point(*b), width)

    def slab(color, x, y, w, h, z=0):
        pygame.draw.polygon(roof, color, [point(x, y, z), point(x+w, y, z),
                                         point(x+w, y+h, z), point(x, y+h, z)])

    for i in range(0, 324, 18):
        line("#74736e", (i, 0), (i, 320))
        line("#858379", (-5, i), (268, i))
    for _ in range(150):                             # Broad stains left by standing rain.
        x, y = rng.randrange(265), rng.randrange(318)
        slab(rng.choice(("#76756f", "#858379", "#6e6d69")), x, y, rng.randint(4, 16), rng.randint(2, 7))
    for _ in range(480):
        x, y = rng.randrange(265), rng.randrange(318)
        line(rng.choice(("#96938a", "#686864")), (x, y), (x+2, y))
    slab(BRICK, -2, 212, 86, 112)
    for i in range(-2, 84, 6):
        line("#a34f45", (i, 212), (i, 324))
    for i in range(212, 324, 6):
        line("#c9786a", (-2, i), (84, i))
    pygame.draw.lines(roof, "#5f5f5c", True, ring, 12)
    pygame.draw.lines(roof, "#c3c1b8", True, ring, 8)
    pygame.draw.lines(roof, WHITE, True, ring, 5)

    def housing(x, y, w, h, z):
        slab("#687f93", x-3, y-4, w+3, h+4)
        for dz in range(z):
            line("#a6b1ba", (x, y, dz), (x+w, y, dz), 2)
            line(IVORY, (x, y, dz), (x, y+h, dz), 2)
        slab(WHITE, x-1, y-1, w+2, h+2, z)
        slab("#a9b9bf", x+2, y+2, w-4, h-4, z)

    for y in (12, 226):
        housing(6, y+29, 26, 24, 12)
        for x in (12, 21):
            line("#dbe4e1", (x, y+34, 12), (x, y+48, 12), 2)
        housing(211, y+18, 36, 33, 9)
        # Low banks of vents, with pipes and small fan housings.
        line(STEEL, (32, y+38), (213, y+38), 3)
        line("#dce1da", (32, y+38), (213, y+38))
        for x in (155, 179) if y == 12 else (96, 120, 155, 179):
            housing(x, y+15, 18, 21, 4)
            center = point(x+9, y+25, 4)
            pygame.draw.circle(roof, "#7a8994", center, 6)
            pygame.draw.circle(roof, "#536578", center, 5)
            for dy in (-3, 0, 3):
                pygame.draw.line(roof, "#94a5b3", (center[0]-4, center[1]+dy),
                                 (center[0]+4, center[1]+dy))
        for x in range(214, 245, 4):
            line("#879ca6", (x, y+21, 9), (x, y+48, 9))
    # Four cooling towers stand on the block that joins the wings.
    slab("#8f8d85", 138, 108, 46, 84)
    for x, y in ((150, 124), (172, 124), (150, 150), (172, 150), (161, 176)):
        center = point(x, y, 0)
        pygame.draw.ellipse(roof, "#5c5d5b", (center[0]-10, center[1]-5, 23, 15))
        pygame.draw.rect(roof, "#a5a9a2", (center[0]-9, center[1]-8, 19, 9))
        pygame.draw.ellipse(roof, "#dcdcd2", (center[0]-9, center[1]-15, 19, 13))
        pygame.draw.ellipse(roof, "#5d7a72", (center[0]-6, center[1]-13, 13, 9))
        pygame.draw.ellipse(roof, "#93aaa0", (center[0]-2, center[1]-10, 5, 3))
    # Rows of photovoltaic panels on the wing beside 台達館.
    for x in range(44, 146, 17):
        slab("#5c5d5a", x+2, 6, 14, 56)
        slab("#34465e", x, 8, 13, 54, 3)
        line("#8ba3b8", (x, 8, 3), (x, 62, 3))
        for y in range(8, 62, 9):
            line("#5b7593", (x, y, 3), (x+12, y, 3))
    # Paired rails on the long, raised parapets.
    for edge in (1, 16, 27, 28, 29):
        a, b = ring[edge], ring[edge+1]
        inset = (b-a).rotate(90).normalize()*4
        a, b = a+inset, b+inset
        steps = round(a.distance_to(b)/9)
        for i in range(1, steps):
            p = a.lerp(b, i/steps)
            pygame.draw.line(roof, STEEL, p, p-(0, 4))
        for z in (2, 4):
            pygame.draw.line(roof, "#596b7c", a-(0, z), b-(0, z))
    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


# Hand-lettered 13-pixel 劉炯朗館 on the lake-facing pier.
_INSCRIPTION = (
    (0x0479, 0x1849, 0x1069, 0x1629, 0x1949, 0x0419, 0x0a09,
     0x11c9, 0x0f89, 0x0409, 0x1fc1, 0x0e81, 0x1fc3),
    (0x0400, 0x04ff, 0x0481, 0x1581, 0x16bd, 0x14a5, 0x08a5,
     0x04a5, 0x04bd, 0x0a81, 0x0981, 0x1081, 0x1087),
    (0x0400, 0x023f, 0x1fa1, 0x10a1, 0x1fbf, 0x10a1, 0x1fa1,
     0x1021, 0x123f, 0x1221, 0x1521, 0x1841, 0x0087),
    (0x0410, 0x0a08, 0x11ff, 0x0481, 0x1f7c, 0x1144, 0x1f7c,
     0x1140, 0x1f7e, 0x1042, 0x1442, 0x1a7e, 0x1142),
)


def _cube(image, center):
    """Three faces of the tilted stainless-steel lattice above the canopy."""
    top = pygame.Vector2(center) - (0, 14)
    left, right, down = pygame.Vector2(-13, 7), pygame.Vector2(13, 7), pygame.Vector2(0, 14)
    for start, u, v, fill, wire in (
            (top, left, right, "#c6d7dd", WHITE),
            (top+left, right, down, "#8299ac", "#f5ffff"),
            (top+right, left, down, "#637b94", "#c6e3ec")):
        corners = [start, start+u, start+u+v, start+v]
        pygame.draw.polygon(image, fill, corners)
        for i in range(1, 5):
            pygame.draw.line(image, wire, start+u*i/5, start+u*i/5+v)
            pygame.draw.line(image, wire, start+v*i/5, start+v*i/5+u)
        pygame.draw.lines(image, "white", True, corners)
    # The sculpture resolves into EE / CS from two directions. Use negative
    # space among the bright wires to keep both monograms at this scale.
    e, c, s = (7, 4, 7, 4, 7), (7, 4, 4, 4, 7), (7, 4, 7, 1, 7)
    cx, cy = center
    for start, slope, glyphs in ((cx-13, 1, (e, e)), (cx, -1, (c, s))):
        for i, glyph in enumerate(glyphs):
            for y, bits in enumerate(glyph):
                for x in range(3):
                    if bits & (4 >> x):
                        dx = 3+5*i+x
                        dy = round((dx-6.5)*slope*7/13)
                        image.set_at((start+dx, cy+dy+y), DARK)


def _entrance(image, center, forward, rng):
    """Broad steps split by a planted strip, and the white portal frame."""
    side = forward.rotate(-90)

    def pt(x, d, z=0):
        p = center + side*x + forward*d
        rise = min(7, max(0, (44-d)/5))
        return round(p.x), round(p.y-z-rise)

    def panel(color, x, d, z, x1, d1, z1):
        pygame.draw.polygon(image, color, [pt(x, d, z), pt(x1, d, z),
                                           pt(x1, d1, z1), pt(x, d1, z1)])

    pygame.draw.polygon(image, "#828690", [pt(-27, 0, -7), pt(-27, 0), pt(-27, 40)])
    panel("#a5a3a0", -27, 0, 0, 27, 40, 0)
    panel("#d5cabc", -27, 0, 0, 27, 10, 0)
    for d in range(10, 40, 5):
        panel("#c3c5c7", -27, d, 0, 27, d+3, 0)
        pygame.draw.line(image, IVORY, pt(-27, d+3), pt(27, d+3))
    panel(WHITE, -5, 8, 0, 5, 58, 0)
    panel("#5a8142", -3, 8, 0, 3, 57, 0)
    for _ in range(62):
        pygame.draw.circle(image, rng.choice(("#386740", "#90b947", "#bbd568")),
                           pt(rng.randint(-2, 2), rng.randint(10, 55)), 1)
    panel(DARK, -13, 1, 0, 13, 1, 18)
    for x in range(-12, 12, 6):
        panel("#467488", x, 1, 1, x+4, 1, 15)
        panel("#9bbdc1", x, 1, 6, x+4, 1, 7)
    for x in (-20, 16):
        panel("#91959b", x, 0, 0, x, 4, 17)
        panel(WHITE, x, 4, 0, x+4, 4, 17)
    panel("#c5d0d0", -20, 0, 18, 20, 4, 18)
    panel(WHITE, -20, 4, 15, 20, 4, 19)
    pygame.draw.line(image, DARK, pt(-19, 4, 20), pt(19, 4, 20))
    _cube(image, pt(0, 5, 34))


def liu_props(shape, rings, mask):
    """Anchor the measured elevations to the two stair arcs and recessed entry."""
    if len(rings) != 1 or len(rings[0]) != 36:
        return []
    ring = rings[0]
    # Start one vertex before the long outside wall, regardless of path start.
    i = max(range(len(ring)), key=lambda j: ring[j-1].distance_to(ring[j]))
    if ring[i].x > ring[i-1].x:
        ring = list(reversed(ring))
        i = len(ring)-i
    ring = ring[i-2:]+ring[:i-2]
    forward = ring[2]-ring[1]
    if not (260 < forward.length() < 265 and forward.x < 0 < forward.y
            and 36 < ring[13].distance_to(ring[14]) < 40):
        return []
    forward.normalize_ip()
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    key = ("building", shape.id)
    props = []

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+depth)/ART_SCALE, kind, key))

    # Each visible edge runs from right to left. Sample its actual ground
    # height per column, including the two semicircular stair landings.
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(b.x), round(a.x)
        if x0 >= x1:
            continue
        width = x1-x0
        if 3 <= edge <= 6 or 18 <= edge <= 21:
            wall = pygame.Surface((width, HEIGHT))
            wall.fill(DARK)
            for y in range(2, HEIGHT-3, STOREY):
                wall.fill("#718493", (0, y+2, width, 3))
                wall.fill("#a1a9a9", (0, y+4, width, 1))
                wall.fill(IVORY, (0, y+5, width, 3))
                wall.fill(WHITE, (0, y+5, width, 1))
            wall.fill("#c3c8c3", (0, 0, 1, HEIGHT))
        else:
            wall = _facade(width, edge, rng)
        for left in range(0, width, 5):
            w = min(5, width-left)
            feet = [round(b.y+(a.y-b.y)*(left+x)/width) for x in range(w)]
            # Extend the parapet across rounding gaps in the doubled world mask.
            top = min(feet)-HEIGHT-3
            strip = pygame.Surface((w, max(feet)-top+1), pygame.SRCALPHA)
            for x, foot in enumerate(feet):
                offset = foot-min(feet)
                strip.fill(WHITE, (x, offset, 1, 3))
                strip.blit(wall, (x, offset+3), (left+x, 0, 1, HEIGHT))
            emit(strip, x0+left, top, feet[w//2])

    roof = _roof(mask, ring, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")

    center = (ring[13]+ring[14])/2
    porch = pygame.Surface((124, 138), pygame.SRCALPHA)
    _entrance(porch, pygame.Vector2(70, 70), forward, rng)
    emit(porch, round(center.x)-70, round(center.y)-70, max(ring[13].y, ring[14].y)+4)
    return props
