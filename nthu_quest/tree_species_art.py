"""Campus trees with a silhouette of their own, one map layer per species.

References: visitors' photo spheres from February and October 2026 along the
main avenue, the great lawn, the roundabout and 光復路, Google Street View of
2017 and 2022, and the NLSC orthophoto (PHOTO2025, marked 2024).

榕樹: broad, dark domes on fused trunks, with beards of rust-red aerial roots.
木棉: straight pale trunks and level tiers of twigs; the pads of leaves are thin
and partly yellow, as in the cool months. The species is judged from photographs.
松樹: tall bare trunks below a few flat, loose shelves of needles.
木麻黃: taller still, a drooping olive-brown haze rather than leaves.
圓球樹: trees clipped into a ball above a short stem.
棕櫚: royal palms, a smooth grey column under one crown of drooping fronds.
南洋杉: a dark, narrow spire of level whorls, thinner towards the tip.

A map circle is the trunk's footprint, which blocks the way. The crown is a
multiple of its diameter, kept within the natural range of the species.
"""
from functools import lru_cache
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


BANYAN = ("#22382b", "#335138", "#4b7046", "#6b8f54", "#93ad6c")
BANYAN_WARM = ("#2c3d28", "#435a35", "#5d7641", "#7c914d", "#9fae63")
KAPOK = ("#4a5b34", "#6d8145", "#8fa157", "#b3b66a", "#d0b25a")
PINE = ("#263f33", "#38593f", "#527350", "#718d60", "#93a874")
CASUARINA = ("#3f4a35", "#596445", "#737a52", "#8d8f62", "#aaa678")
PALM = ("#2f4a2f", "#46683a", "#648747", "#87a45a", "#b0bf78")
ARAUCARIA = ("#1f3430", "#2c4a3e", "#3d614b", "#557a59", "#789870")
BALL = ("#2a4430", "#3d6340", "#568050", "#759b60", "#98b476")

BARK = "#4a3a31"
BARK_LIGHT = "#8d7565"
ROOT = ("#6d4a3c", "#8f6350", "#a97c62")
PALE_BARK = "#6d675c"
PALE_LIGHT = "#b9b1a1"
PINE_BARK = "#4b3830"
PINE_LIGHT = "#94705a"

# Crown width in world units: a multiple of the circle, then its natural range.
SIZES = {
    "榕樹": (3.8, 34, 54),
    "木棉": (3.4, 21, 26),
    "松樹": (4.0, 25, 33),
    "木麻黃": (3.4, 20, 26),
    "圓球樹": (1.6, 11, 18),
    "棕櫚": (4.0, 18, 23),
    "南洋杉": (3.4, 16, 21),
}
TREE_LAYERS = frozenset(SIZES)
VARIANTS = 8


def _pad(surface, color, x, y, w, h, rng=None):
    """A mass of leaves with stepped, slightly broken edges."""
    w, h = max(3, round(w)), max(2, round(h))
    left, top = round(x-w/2), round(y-h/2)
    for row in range(h):
        t = (row+.5)/h*2-1
        half = w/2*math.sqrt(max(0, 1-abs(t)**2.4))
        inset = round(w/2-half)
        if rng is not None:
            a, b = inset+rng.randint(0, 1), inset+rng.randint(0, 1)
        else:
            a = b = inset
        if w-a-b > 0:
            surface.fill(color, (left+a, top+row, w-a-b, 1))


def _crown(size, pads, palette, rng, leaves):
    """Paint lobes from the back forward, then speckle them with leaf marks.

    Light falls from the upper left, as on every other tree on the map.
    """
    crown = pygame.Surface(size, pygame.SRCALPHA)
    for x, y, w, h in pads:
        _pad(crown, palette[0], x+1, y+2, w+2, h+2, rng)
    for x, y, w, h in pads:
        _pad(crown, palette[1], x, y+1, w, h, rng)
        _pad(crown, palette[2], x-w*.07, y-h*.10, w*.78, h*.70, rng)
        _pad(crown, palette[3], x-w*.13, y-h*.22, w*.46, h*.36, rng)
    mask = pygame.mask.from_surface(crown)
    for _ in range(leaves):
        x, y, w, h = rng.choice(pads)
        a, b = rng.uniform(-.48, .48), rng.uniform(-.48, .46)
        u, v = round(x+a*w), round(y+b*h)
        if not (0 <= u < size[0]-2 and 0 <= v < size[1]-1 and mask.get_at((u, v))):
            continue
        glow = 1.9-1.9*b-1.0*a+rng.uniform(-.9, .9)
        crown.fill(palette[max(0, min(4, round(glow)))], (u, v, rng.choice((1, 2, 2, 3)), 1))
    crown.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)), (0, 0),
               special_flags=pygame.BLEND_RGBA_MULT)
    return crown


def _limb(surface, points, width, dark, light):
    pygame.draw.lines(surface, dark, False, points, width+1)
    pygame.draw.lines(surface, light, False, [(x-1, y) for x, y in points], max(1, width-2))


def _canvas(width, height, shadow):
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    foot = width//2, height-4
    pygame.draw.ellipse(image, (30, 42, 32, 70), (foot[0]-shadow//2, foot[1]-shadow//8, shadow, shadow//4))
    return image, foot


@lru_cache(maxsize=64)
def _banyan(variant, width):
    rng = Random(seed_for(("banyan", variant)))
    height = round(width*.88)
    image, (cx, foot) = _canvas(width+4, height, round(width*.62))
    palette = BANYAN_WARM if variant % 4 == 3 else BANYAN
    base = height*.46                                # Where the crown's skirt hangs.
    # Several stems lean apart from one foot and flare into roots at the ground.
    stems = max(4, round(width/20))
    for k in range(stems):
        t = k/(stems-1)*2-1
        top = cx+t*width*.36+rng.uniform(-3, 3), base-abs(t)*2-rng.uniform(0, 8)
        knee = cx+t*width*.15+rng.uniform(-2, 2), foot-(foot-base)*.50
        toe = cx+t*width*.10+rng.uniform(-1, 1), foot-abs(t)*2
        _limb(image, [toe, knee, top], max(2, round(width/26)), BARK, BARK_LIGHT)
    for _ in range(round(width*.16)):                # Aerial roots fused onto the trunk.
        x = cx+rng.gauss(0, width*.05)
        y = rng.uniform(base+6, foot-7)
        image.fill(rng.choice(ROOT), (round(x), round(y), 1, rng.randint(4, 9)))
    for side in (-1, 1):                             # A few reach the ground as props.
        x = cx+side*width*rng.uniform(.19, .27)
        pygame.draw.line(image, ROOT[0], (x, base), (x+rng.choice((-1, 1)), foot-3), 1)
    rows = ((.15, .46, 3), (.25, .76, 4), (.37, .94, 5), (.49, 1.0, 6))
    pads = []
    for level, spread, count in rows:
        for k in range(count):
            t = k/(count-1)*2-1
            w = width*rng.uniform(.24, .33)
            x = cx+t*(width*spread-w)/2+rng.uniform(-2, 2)
            pads.append((max(w/2+3, min(width-w/2, x)), height*level+abs(t)*height*.04+rng.uniform(-3, 3),
                         w, height*rng.uniform(.15, .21)))
    # Beards of roots hang free below the skirt, in front of the far branches.
    for _ in range(round(width*.42)):
        t = rng.uniform(-1, 1)
        x, y = cx+t*width*.40, height*.55-abs(t)*2
        length = rng.uniform(.05, .20)*height*(1.25-abs(t)*.7)
        image.fill(rng.choice(ROOT), (round(x), round(y), 1, max(3, round(length))))
    image.blit(_crown(image.get_size(), pads, palette, rng, width*7), (0, 0))
    for _ in range(3):                               # Gaps where a bough shows through.
        x, y = cx+rng.uniform(-.28, .28)*width, height*rng.uniform(.36, .50)
        pygame.draw.line(image, BARK, (x, y+4), (x+rng.choice((-5, 5)), y), 2)
    return image


@lru_cache(maxsize=64)
def _kapok(variant, width):
    rng = Random(seed_for(("kapok", variant)))
    height = round(width*1.42)
    image, (cx, foot) = _canvas(width+4, height, round(width*.42))
    tiers = 4
    boughs = []
    for tier in range(tiers):
        y = height*(.17+tier*.135+rng.uniform(-.025, .025))
        reach = width*(.24+.07*tier if tier < 3 else .40)
        for side in (-1, 1):
            if tier and rng.random() < .16:
                continue
            tip = cx+side*reach*rng.uniform(.70, 1.12), max(7, y-rng.uniform(1, 7))
            boughs.append(((cx, y+3), (cx+side*reach*.5, y+1), tip))
    for points in boughs:
        _limb(image, points, 2, PALE_BARK, PALE_LIGHT)
        (_, _), (mx, my), (tx, ty) = points
        for k in range(3):
            pygame.draw.line(image, PALE_BARK, (mx+(tx-mx)*k/3, my), (mx+(tx-mx)*k/3+rng.choice((-2, 2)), my-4))
    pygame.draw.polygon(image, PALE_BARK, [(cx-1, 4), (cx+1, 4), (cx+2, foot-8), (cx+4, foot), (cx-4, foot), (cx-2, foot-8)])
    pygame.draw.line(image, PALE_LIGHT, (cx-1, 8), (cx-1, foot-1), 2)
    for _ in range(12):                              # The trunk keeps its warts.
        image.fill(rng.choice(("#8b8375", "#57524a")), (cx+rng.randint(-1, 1), rng.randrange(round(height*.55), foot-2), 1, 1))
    pads = [(cx+rng.uniform(-3, 3), height*.09, width*.30, height*.075)]
    for _, (mx, my), (tx, ty) in boughs:
        w = width*rng.uniform(.22, .32)
        pads.append((max(w/2+3, min(width-w/2, tx)), ty-1, w, height*rng.uniform(.055, .08)))
        if rng.random() < .8:
            pads.append((mx+rng.uniform(-3, 3), my-4, width*rng.uniform(.18, .26), height*.055))
    image.blit(_crown(image.get_size(), pads, KAPOK, rng, width*4), (0, 0))
    return image


@lru_cache(maxsize=64)
def _pine(variant, width):
    rng = Random(seed_for(("pine", variant)))
    height = round(width*1.55)
    image, (cx, foot) = _canvas(width+4, height, round(width*.42))
    lean = rng.uniform(-.09, .09)*width
    top = cx+lean, height*.12
    bend = cx+lean*.2+rng.uniform(-2, 2), height*.55
    _limb(image, [(cx, foot), bend, top], 4, PINE_BARK, PINE_LIGHT)
    pygame.draw.polygon(image, PINE_BARK, [(cx-4, foot+1), (cx+4, foot+1), (cx+1, foot-7), (cx-1, foot-7)])
    for y in range(round(height*.5), foot, 4):       # Plates of bark.
        image.fill(PINE_BARK, (round(cx+(bend[0]-cx)*(foot-y)/(foot-bend[1]))-1, y, 2, 1))
    pads = []
    shelves = 5
    for k in range(shelves):
        t = k/(shelves-1)
        y = height*(.10+.40*t+rng.uniform(-.03, .03)*(k > 0))
        x = top[0]+(bend[0]-top[0])*t
        for side in ((0,) if k == 0 else (-1, 1)):
            if k > 1 and rng.random() < .2:
                continue
            reach = width*(.12+.24*math.sin(math.pi*(.25+.65*t)))*rng.uniform(.75, 1.15)
            tip = x+side*reach, y+rng.uniform(-6, 5)*(k > 0)
            if side:
                _limb(image, [(x, y+5), tip], 1, PINE_BARK, PINE_LIGHT)
            w = width*rng.uniform(.34, .46)
            pads.append((max(w/2+3, min(width-w/2, tip[0])), tip[1], w, height*rng.uniform(.07, .10)))
    image.blit(_crown(image.get_size(), pads, PINE, rng, width*5), (0, 0))
    for x, y, w, h in pads:                          # Needles stick out above each shelf.
        for _ in range(5):
            u = x+rng.uniform(-.4, .4)*w
            pygame.draw.line(image, rng.choice(PINE[1:4]), (u, y-h*.3), (u+rng.choice((-1, 1)), y-h*.75))
    return image


@lru_cache(maxsize=64)
def _casuarina(variant, width):
    rng = Random(seed_for(("casuarina", variant)))
    height = round(width*2.0)
    image, (cx, foot) = _canvas(width+4, height, round(width*.40))
    _limb(image, [(cx, foot), (cx+rng.randint(-1, 1), height*.5), (cx+rng.randint(-2, 2), height*.08)], 4,
          PINE_BARK, PINE_LIGHT)
    plumes = []
    for k in range(15):
        t = k/14
        half = width*(.10+.36*math.sin(math.pi*min(1, .12+t*.80)))
        x, y = cx+rng.uniform(-1, 1)*half*.8, height*(.07+.58*t)
        plumes.append((x, y, width*rng.uniform(.24, .34)))
        pygame.draw.line(image, PINE_BARK, (cx, y+6), (x, y), 1)
    for shade, share, drop in ((0, 1.0, 2), (1, .9, 1), (2, .65, 0), (3, .35, -1), (4, .14, -2)):
        for x, y, size in plumes:                    # Drooping threads, brighter to the upper left.
            for _ in range(round(size*2.2*share)):
                a = rng.gauss(0, .30)-shade*.05
                u, v = x+a*size, y+rng.gauss(0, size*.26)+abs(a)*size*.5+drop-shade
                if 1 <= u < image.get_width()-2 and 1 <= v < foot-10:
                    image.fill(CASUARINA[shade], (round(u), round(v), 1, rng.randint(2, 5)))
    return image


@lru_cache(maxsize=64)
def _ball(variant, width):
    rng = Random(seed_for(("ball", variant)))
    height = round(width*1.12)
    image, (cx, foot) = _canvas(width+4, height, round(width*.72))
    image.fill(BARK, (cx-2, foot-7, 4, 7))
    image.fill(BARK_LIGHT, (cx-2, foot-7, 1, 7))
    image.blit(_crown(image.get_size(), [(cx, height*.45, width*.96, height*.82)], BALL, rng, width*8), (0, 0))
    return image


@lru_cache(maxsize=64)
def _palm(variant, width):
    rng = Random(seed_for(("palm", variant)))
    height = round(width*2.1)
    image, (cx, foot) = _canvas(width+4, height, round(width*.38))
    crown = round(width*.42)
    for y in range(crown, foot+1):                   # A column that swells in the middle.
        t = (y-crown)/(foot-crown)
        half = 1.6+1.1*math.sin(math.pi*min(1, .15+t*.8))
        left = round(cx-half)
        image.fill("#8b867a", (left, y, round(half*2)+1, 1))
        image.fill("#bdb7a7", (left, y, 2, 1))
        if y % 7 == variant % 7:
            image.fill("#746f64", (left, y, round(half*2)+1, 1))
    image.fill("#6f8f4a", (cx-2, crown, 4, 9))       # The green shaft below the fronds.
    image.fill("#94ad62", (cx-2, crown, 1, 9))
    fronds = [math.radians(a+rng.uniform(-7, 7)) for a in (-168, -140, -112, -84, -58, -30, -8, 14, 166)]
    for shade, drop in ((0, 2), (1, 0), (2, -1)):
        for angle in fronds:
            reach = width*.45*rng.uniform(.86, 1.0)
            for k in range(26):
                t = k/25
                x = cx+math.cos(angle)*reach*t
                y = crown+math.sin(angle)*reach*.62*t+t*t*width*.26+drop
                hang = round((1-abs(t-.55))*width*.10)
                color = PALM[min(4, shade+1+(math.cos(angle) < 0)+(k % 3 == 0)-(shade == 0))]
                if 1 <= x < image.get_width()-1 and y >= 1:
                    image.fill(color, (round(x), round(y), 1, max(1, hang-shade*2)))
    return image


@lru_cache(maxsize=64)
def _araucaria(variant, width):
    rng = Random(seed_for(("araucaria", variant)))
    height = round(width*2.5)
    image, (cx, foot) = _canvas(width+4, height, round(width*.44))
    image.fill(PINE_BARK, (cx-2, round(height*.3), 4, foot-round(height*.3)))
    image.fill(PINE_LIGHT, (cx-2, round(height*.6), 1, foot-round(height*.6)))
    pygame.draw.line(image, ARAUCARIA[1], (cx, 3), (cx, height*.3), 2)
    tiers = 12
    for k in reversed(range(tiers)):                 # From the lowest whorl to the tip.
        t = k/(tiers-1)
        y = height*(.05+.78*t)
        half = width*(.07+.40*t**.75)*rng.uniform(.88, 1.05)
        for side in (-1, 1):
            for j in range(round(half)):
                u = j/half
                rise = -u*u*width*.07+(1-u)*2
                thick = max(2, round(width*.085*(1-u*.55)))
                x, v = cx+side*j, round(y+rise)
                image.fill(ARAUCARIA[0], (x, v+thick-1, 1, 2))
                image.fill(ARAUCARIA[1 if side > 0 else 2], (x, v, 1, thick))
                if rng.random() < .45:
                    image.fill(ARAUCARIA[rng.choice((2, 3, 3, 4)) if side < 0 else 2], (x, v-rng.randint(0, 1), 1, 1))
    return image


_PAINT = {"榕樹": _banyan, "木棉": _kapok, "松樹": _pine, "木麻黃": _casuarina, "圓球樹": _ball,
          "棕櫚": _palm, "南洋杉": _araucaria}


def species_tree(shape):
    """One circle of a species layer becomes one tree on that footpoint."""
    factor, least, most = SIZES[shape.kind]
    rng = Random(seed_for((shape.kind, shape.id)))
    size = max(least, min(most, max(shape.bounds.size)*factor*rng.uniform(.92, 1.08)))
    width = 4*round(size*ART_SCALE/4)
    image = _PAINT[shape.kind](rng.randrange(VARIANTS), width)
    x, y = shape.bounds.centerx, shape.bounds.bottom-max(1, shape.bounds.height*.10)
    rect = image.get_rect(midbottom=(round(x*ART_SCALE), round(y*ART_SCALE)+4))
    return Prop(image, rect, float(y), shape.kind)
