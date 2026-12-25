"""Delta Hall, viewed from Kunming Lake. All dimensions are native art pixels.

Elevations: https://aha0.webnode.tw/en-us/delta-hall-national-tsing-hua-university/
Entry: https://alumni.site.nthu.edu.tw/p/404-1346-115103.php?Lang=zh-tw
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


HEIGHT = 99  # Six upper floors, three taller lobby floors and the coping.
IVORY = "#fff4da"
INK = "#364457"

# The lettering stays upright on the sloped right jamb of the red portal.
_SIGN = (
    ("00001000000", "00010001000", "00100000100", "01000000010",
     "11111111111", "00000000000", "01111111110", "01000000010",
     "01000000010", "01111111110", "01000000010"),
    ("10000001000", "01000111110", "00000001000", "00001111111",
     "11000100010", "01001111111", "01000001000", "01001111111",
     "01000001000", "10100001000", "00011111111"),
    ("00100001000", "01010111111", "10001100001", "01110011110",
     "01010010010", "01110011110", "01010010000", "01110011111",
     "01000010001", "01010010001", "01101011111"),
)


def _facade(feet, front, rng):
    """Draw an upright elevation before shearing it to the ground edge."""
    width = len(feet)
    wall = pygame.Surface((width, HEIGHT))
    base, light, shade = (("#ede4d2", IVORY, "#b6afa7") if front else
                          ("#b8b4ad", "#dcd7c8", "#868586"))
    wall.fill(base)
    bar = wall.fill

    def windows(x, y, w, h=6, step=4):
        bar(light, (x-1, y, w+2, h+1))
        bar(INK, (x, y, w, h))
        for u in range(x+1, x+w, step):
            glass = rng.choice(("#66818b", "#516875", "#81999a", "#91aaac"))
            bar(glass, (u, y+1, min(step-1, x+w-u), h-1))
            bar("#b5d4d0", (u, y+1, min(2, x+w-u), 1))
        if h > 4:
            bar(shade, (x, y+h-2, w, 1))

    def balconies(x):
        for y in range(4, 85, 10):
            bar(shade, (x, y, 16, 9))
            bar(INK, (x, y, 14, 8))
            bar("#577484", (x+2, y+1, 6, 6))
            bar("#89afae", (x, y+5, 15, 3))
            bar(light, (x, y+4, 15, 1))
            bar(light, (x+7, y+4, 1, 4))
            bar(light, (x, y+8, 16, 1))

    bar(shade, (0, 75, width, 24))
    bar("#555762", (0, HEIGHT-3, width, 3))
    if width < 30:
        if width >= 10:
            for y in range(6, 94, 10):
                windows(3, y, width-6)
    elif front:
        balconies(3)
        for y in range(5, 94, 10):
            for x in (151, 161):
                windows(x, y, 6)
        # A second, blush-coloured frame surrounds the glazing above the lobby.
        bar("#967d74", (22, 25, 126, 72))
        bar("#e6bda6", (21, 24, 125, 72))
        bar("#ffdcc0", (21, 24, 125, 1))
        bar("#bdaca0", (42, 36, 79, 33))
        for y in range(5, 54, 10):
            for x, w in ((26, 11), (46, 20), (71, 21), (97, 19), (126, 15)):
                windows(x, y+1, w)
        for x in (42, 67, 93, 117):
            bar("#a18e83", (x, 36, 4, 30))
            bar("#f6dfc5", (x, 36, 2, 30))
        for y in (56, 66, 77, 88):
            windows(26, y, 11)
        for y in range(36, 94, 10):
            bar("#725f5c", (125, y, 16, 6))
            bar("#ae9686", (128, y+2, 13, 4))
            bar("#ead4ba", (125, y+5, 16, 1))

        # Three-storey terracotta portal, white mullions and inset entrance.
        bar("#85483f", (39, 54, 84, 45))
        bar("#c76e50", (37, 53, 84, 46))
        bar("#f1a17a", (37, 53, 84, 1))
        bar("#e69369", (37, 53, 2, 46))
        for x in range(42, 121, 6):
            bar("#bb624d", (x, 54, 1, 6))
        bar("#ab5946", (103, 60, 2, 39))
        bar(INK, (45, 60, 58, 39))
        for y in range(61, 96, 5):
            for x in range(46, 103, 5):
                glass = "#9fc6cb" if (x+y*2) % 45 < 15 else "#6a929d"
                bar(glass, (x, y, 4, 4))
                bar("#def1e8", (x, y, 3, 1))
                bar("#e1dece", (x-1, y, 1, 5))
            bar("#d9ded0", (45, y+4, 58, 1))
        bar("#a49d92", (50, 83, 48, 16))
        bar(IVORY, (49, 81, 47, 18))
        bar("#293c4b", (52, 85, 41, 14))
        for x in range(53, 93, 5):
            bar("#547780", (x, 86, 4, 11))
            bar("#acd5cb", (x, 86, 4, 3))
            bar("#e4e3d6", (x-1, 90, 1, 8))
        bar(IVORY, (52, 89, 41, 1))
        for j, glyph in enumerate(_SIGN):
            for y, row in enumerate(glyph):
                for x, bit in enumerate(row):
                    if bit == "1":
                        offset = feet[112]-feet[107+x]
                        wall.set_at((107+x, 57+j*13+y+offset), "#302935")
    else:
        balconies(5)
        balconies(width-21)
        for y in range(5, 94, 10):
            for x in range(26, width-27, 13):
                windows(x, y, 9)
        # Projecting brick seminar rooms below the two dark louvred shafts.
        for x in (66, 108):
            bar("#44414a", (x, 30, 10, 38))
            for y in range(31, 68, 2):
                bar("#696060", (x, y, 9, 1))
        bar("#553e40", (43, 69, 103, 28))
        bar("#a55c47", (42, 68, 103, 25))
        bar("#e0936d", (42, 68, 2, 25))
        bar("#809c9c", (42, 64, 103, 4))
        bar(light, (42, 64, 103, 1))
        for x in range(42, 146, 8):
            bar(light, (x, 64, 1, 4))
        for y in (72, 83):
            for x in (50, 84, 118):
                windows(x, y, 19, 7, 5)
    bar(light, (0, 0, width, 2))
    bar(shade, (0, 2, width, 1))
    bar(light, (0, 0, 1, HEIGHT))
    return wall


def _steps(size, start, right, back):
    """Stone landing, inlaid square and stair treads in front of the glass doors."""
    steps = pygame.Surface(size, pygame.SRCALPHA)

    def pt(x, d, z=0):
        p = start + x*right - d*back
        return round(p.x), round(p.y-z)

    def tile(color, x, d, w, h, z):
        pygame.draw.polygon(steps, color, (pt(x, d, z), pt(x+w, d, z),
                                           pt(x+w, d+h, z), pt(x, d+h, z)))

    tile("#7a7b79", 73, 0, 77, 22, 0)
    tile("#c8c4b2", 73, 0, 77, 10, 3)
    for i, color in enumerate((IVORY, "#8e918d", IVORY)):
        tile(color, 106+i*2, i*2, 10-i*4, 10-i*4, 3)
    for i in range(4):
        tile("#aaa99e", 75, 10+i*3, 73, 3, 3-i)
        pygame.draw.line(steps, "#ebe4ce", pt(75, 10+i*3, 3-i), pt(148, 10+i*3, 3-i))
    for x in (73, 148):
        pygame.draw.line(steps, "#62656a", pt(x, 0, 4), pt(x, 22), 4)
        pygame.draw.line(steps, IVORY, pt(x, 0, 6), pt(x, 22, 2), 2)
    return steps


def _roof(size, outer, court, right, back):
    """Approximate the unseen service deck around the actual courtyard."""
    roof = pygame.Surface(size, pygame.SRCALPHA)

    def pt(x, d, z=0):
        p = outer[0] + right*x + back*d
        return round(p.x), round(p.y-z)

    def line(color, a, b, width=1):
        pygame.draw.line(roof, color, pt(*a), pt(*b), width)

    def slab(color, x, d, w, h, z=0):
        pygame.draw.polygon(roof, color, (pt(x, d, z), pt(x+w, d, z),
                                         pt(x+w, d+h, z), pt(x, d+h, z)))

    def housing(x, d, w, h, z):
        slab("#838483", x+4, d-5, w+3, h+5)
        a, b, c = pt(x, d), pt(x+w, d), pt(x+w, d+h)
        u, v, t = pt(x, d, z), pt(x+w, d, z), pt(x+w, d+h, z)
        pygame.draw.polygon(roof, "#ded7be", (a, b, v, u))
        pygame.draw.polygon(roof, "#929594", (b, c, t, v))
        slab("#bfc0b5", x, d, w, h, z)
        pygame.draw.lines(roof, IVORY, False, (u, v, t), 2)
        if z > 6:
            slab("#9b9c95", x+4, d+4, w-8, h-8, z)
            slab("#b7b8ab", x+5, d+5, w-10, h-10, z)
            slab("#7b8285", x+9, d+9, 14, 9, z)
            slab("#e0ded1", x+8, d+10, 13, 9, z+2)
            for i in range(3):
                line("#8b9393", (x+10, d+12+2*i, z+2), (x+19, d+12+2*i, z+2))
        for dz in range(3, z-2, 2):
            line("#606970", (x+5, d, dz), (x+w-5, d, dz))

    pygame.draw.polygon(roof, "#b7a890", outer)
    for i in range(18, 273, 18):
        line("#a39680", (i, 3), (i, 275))
        line("#a39680", (5, i), (269, i))
    # Clip paving joints to both outlines before raising the parapets.
    mask = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(mask, "white", outer)
    pygame.draw.polygon(mask, (0, 0, 0, 0), court)
    roof.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    for ring in (outer, court):
        pygame.draw.lines(roof, "#727778", True, ring, 5)
        pygame.draw.lines(roof, "#e5decb", True, ring, 2)

    # Photovoltaic modules, laid out as on the NLSC orthophoto (PHOTO2025,
    # marked 2024): two long rows beside the lakeward wing, a short bank below
    # them and one row on the opposite wing.
    for x, d, across, along in ((14, 62, 2, 11), (50, 62, 1, 11), (30, 20, 3, 2), (206, 70, 1, 9)):
        slab("#7d7365", x+3, d-4, across*16, along*16+2)
        slab("#e9e2d2", x, d, across*16, along*16)
        for i in range(across):
            for j in range(along):
                u, v = x+i*16, d+j*16
                slab("#34465f", u+1, v+1, 14, 14)
                slab("#4c6a87", u+1, v+2, 13, 12)
                line("#7692a6", (u+8, v+1), (u+8, v+14))
                line("#a4c2cd", (u+1, v+14), (u+14, v+14))

    housing(195, 221, 46, 40, 14)
    housing(20, 244, 34, 22, 8)
    housing(208, 12, 45, 46, 16)
    for x in (246, 252):
        line("#808485", (x+2, 57), (x+2, 194), 3)
        line("#e2dfca", (x, 57), (x, 194), 2)
    for i in range(5):
        x, d = 72+i*24, 212
        line("#e2dfca", (x+8, d+16), (x+8, d+34), 2)
        housing(x, d, 20, 16, 6)
        center = pt(x+10, d+8, 6)
        pygame.draw.circle(roof, "#f6edd6", center, 6)
        pygame.draw.circle(roof, "#59646a", center, 5)
        pygame.draw.circle(roof, "#909a98", center, 3, 1)
        pygame.draw.circle(roof, "#c7c6b7", center, 1)
    # The open metal sunshade folds around the lake-facing corner.
    for start, end in ((outer[0], outer[1]), (outer[3], outer[4])):
        axis = (end-start).normalize()
        inward = axis.rotate(-90)
        length = round(start.distance_to(end))-36
        for i in range(8, length+1, 9):
            a = start + axis*i
            b = a + inward*10
            pygame.draw.line(roof, "#77726b", a, b, 2)
            pygame.draw.line(roof, "#fff4dc", a-(0, 4), b-(0, 4), 2)
        for step in (0, 10):
            a = start + axis*8 + inward*step
            b = a + axis*(length-8)
            pygame.draw.line(roof, "#695f5a", a-(0, 3), b-(0, 3), 2)
            pygame.draw.line(roof, IVORY, a-(0, 5), b-(0, 5))
    return roof


def _ordered(ring, outside):
    """Start at the western corner, following the two visible faces first."""
    i = min(range(len(ring)), key=lambda j: ring[j].x)
    ring = ring[i:] + ring[:i]
    if (ring[1].y > ring[-1].y) != outside:
        ring = ring[:1] + ring[:0:-1]
    return ring


def delta_props(shape, rings):
    if sorted(map(len, rings)) != [4, 10]:
        return []
    court, outer = sorted(rings, key=len)
    outer = _ordered(outer, True)
    court = _ordered(court, False)
    edge = outer[1]-outer[0]
    if not (262 < edge.length() < 270 and 170 <= edge.x <= 177
            and 170 <= outer[4].x-outer[3].x <= 178):
        return []
    right = edge.normalize()
    back = right.rotate(-90)
    center = sum(court, pygame.Vector2())/4
    if center.distance_to(outer[0]+144*right+139*back) > 6:
        return []

    rng = Random(seed_for(shape.id))
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+depth)/ART_SCALE, kind, ("building", shape.id)))

    for ring in (outer, court):
        for i, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
            x0 = round(a.x)
            width = round(b.x)-x0
            if width <= 0:
                continue
            ground = [round(a.y+(b.y-a.y)*x/width) for x in range(width)]
            if ring is outer:
                wall = _facade(ground, i == 0, rng)
            else:
                wall = pygame.Surface((width, HEIGHT))
                wall.fill("#aaa49c" if i == 0 else "#d7ccb9")
                for y in range(4, HEIGHT-4, 10):
                    wall.fill(INK, (2, y, width-4, 7))
                    wall.fill("#739397", (2, y+1, width-4, 4))
                    wall.fill("#c4cfc5", (2, y+4, width-4, 1))
                    for x in range(4, width-2, 7):
                        wall.fill("#e6ddc8", (x, y, 1, 7))

            # Keep each bay at its supporting foot depth for actor occlusion.
            for left in range(0, width, 5):
                feet = ground[left:left+5]
                w = len(feet)
                top = min(feet)-HEIGHT
                strip = pygame.Surface((w, max(feet)-top), pygame.SRCALPHA)
                for j, foot in enumerate(feet):
                    strip.blit(wall, (j, foot-top-HEIGHT), (left+j, 0, 1, HEIGHT))
                emit(strip, x0+left, top, feet[w//2])

    size = shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE
    steps = _steps(size, outer[0], right, back)
    bounds = steps.get_bounding_rect()
    for x in range(bounds.left, bounds.right, 5):
        column = steps.subsurface((x, bounds.top, min(5, bounds.right-x), bounds.h))
        box = column.get_bounding_rect()
        if box:
            emit(column.subsurface(box).copy(), x+box.x, bounds.top+box.y, bounds.top+box.y+6)

    roof = _roof(size, outer, court, right, back)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")
    # A faded building must not darken twice where the courtyard walls run
    # behind the foreground roof, or where the steps overlap the threshold.
    covered = pygame.Mask((size[0], size[1]+HEIGHT))
    for prop in reversed(sorted(props, key=lambda p: p.depth)):
        offset = prop.rect.x-round(origin.x), prop.rect.y-round(origin.y)+HEIGHT
        pixels = pygame.mask.from_surface(prop.image)
        pixels.erase(covered, (-offset[0], -offset[1]))
        covered.draw(pixels, offset)
        pixels.to_surface(prop.image, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return [p for p in props if p.image.get_bounding_rect()]
