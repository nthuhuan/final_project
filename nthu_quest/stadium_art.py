"""What stands around the sports fields and in the yards of the western dormitories.

References: Google Street View of 2017 (the white stands and the roofed
platform beside the running track, the climbing wall, the lattice behind home
plate, the playground of 西院, the bamboo beside its road), visitors' photo
spheres of March and April 2026 (the volleyball courts) and the NLSC
orthophoto (PHOTO2025, marked 2024) for every footprint.

street_art hangs these under their Inkscape names. The objects paint one thing
on the foot of its stroke. The long buildings are painted whole and then cut
into upright slices, each sorted at the front edge of the footprint below it.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .plan_canvas import tone


SHADOW = (30, 38, 34, 75)
WHITE = "#e9e8e1"
WHITE_LOW = "#cbcac2"
WHITE_DARK = "#aeada6"
STEEL = "#8f9496"
STEEL_LIGHT = "#b9bdbc"
SLICE = 4               # Art pixels; an even number keeps slices on whole world units.


def _plan(shape, half):
    """The footprint of a long building: ``at(u, v, z)`` in art pixels.

    u runs along the stroke, v from the side that turns to the viewer (0) to
    the far side (1), and z upwards.
    """
    a, b = (pygame.Vector2(p)*ART_SCALE for p in (shape.lines[0][0][0], shape.lines[0][0][-1]))
    if a.y > b.y:
        a, b = b, a
    along = b-a
    away = along.normalize().rotate(-90) if along.length() else pygame.Vector2(1, 0)
    if away.y > 0:
        away = -away
    return lambda u, v, z=0: a+along*u+away*half*(2*v-1)-pygame.Vector2(0, z)


def _sliced(shape, height, at, draw):
    """Paint with ``draw(image, at)`` on one canvas and cut it into sorted slices."""
    corners = [at(u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
    left = 2*math.floor(min(p.x for p in corners)/2)-SLICE
    top = math.floor(min(p.y for p in corners))-height-4
    width = SLICE*math.ceil((max(p.x for p in corners)-left+SLICE)/SLICE)
    image = pygame.Surface((width, math.ceil(max(p.y for p in corners))+4-top), pygame.SRCALPHA)
    origin = pygame.Vector2(left, top)
    draw(image, lambda u, v, z=0: at(u, v, z)-origin)
    props = []
    for x in range(0, width, SLICE):
        middle = left+x+SLICE/2
        feet = []
        for p, q in zip(corners, corners[1:]+corners[:1]):
            low, high = sorted((p.x, q.x))
            if low <= middle <= high and high > low:
                feet.append(p.lerp(q, (middle-p.x)/(q.x-p.x)).y)
        foot = max(feet) if feet else min(corners, key=lambda p: abs(p.x-middle)).y
        part = image.subsurface((x, 0, SLICE, image.get_height())).copy()
        if part.get_bounding_rect().w:
            props.append(Prop(part, part.get_rect(topleft=(left+x, top)), foot/ART_SCALE, "street", ("street", shape.id)))
    return props


def bleachers(shape):
    """A solid white stand: tall towards the lane, stepping down to the track."""
    at = _plan(shape, 11.6)
    tiers, high, low = 6, 15, 3

    def draw(image, at):
        rng = _rng(shape)
        pygame.draw.polygon(image, SHADOW, [at(0, -.12), at(1, -.12), at(1.01, 1), at(1.01, 0)])
        for k in range(tiers):                       # From the lowest, farthest row up.
            v1, v0 = 1-k/tiers, 1-(k+1)/tiers
            z = low+(high-low)*k/(tiers-1)
            pygame.draw.polygon(image, WHITE_LOW, [at(1, v1), at(1, v0), at(1, v0, z), at(1, v1, z)])
            pygame.draw.polygon(image, tone(WHITE, 1-.012*(tiers-k)), [at(0, v1, z), at(1, v1, z), at(1, v0, z), at(0, v0, z)])
            pygame.draw.line(image, "#b7b6ae", at(0, v1, z), at(1, v1, z))
        for _ in range(130):                         # Rain streaks and moss on the seats.
            u, v = rng.random(), rng.random()
            p = at(u, v, low+(high-low)*(1-v))
            image.fill(rng.choice(("#d6d5cd", "#f4f3ec", "#c9cbbf")), (round(p.x), round(p.y), rng.randint(1, 3), 1))
        for lift in range(high):
            pygame.draw.line(image, tone(WHITE_LOW, .84+.012*lift), at(0, 0, lift), at(1, 0, lift), 2)
        for _ in range(90):
            p = at(rng.random(), 0, rng.uniform(1, high-1))
            image.fill(rng.choice(("#b5b4ac", "#d9d8d0", "#a8aa9e")), (round(p.x), round(p.y), 1, rng.randint(1, 4)))
        pygame.draw.line(image, "#f7f6f0", at(0, 0, high), at(1, 0, high), 2)
        pygame.draw.line(image, "#dcdbd3", at(1, 0, high), at(1, 1, low))
    return _sliced(shape, high+2, at, draw)


def reviewing_stand(shape):
    """The roofed platform: three bays of columns below a slab with upstand beams."""
    at = _plan(shape, 24)
    floor, wall, soffit, roof = 6, 16, 23, 29

    def draw(image, at):
        rng = _rng(shape)
        quad = lambda color, *points: pygame.draw.polygon(image, color, [at(*p) for p in points])
        quad(SHADOW, (0, -.08), (1.02, -.08), (1.04, 1), (1, 1), (1, 0))
        quad("#8c8b86", (0, 0, floor), (1, 0, floor), (1, 1, floor), (0, 1, floor))      # In the shade of the roof.
        for u in (0, 1/3, 2/3, 1):
            pygame.draw.line(image, WHITE_LOW, at(u, .97, floor), at(u, .97, soffit), 5)
        quad("#4c4e50", (0, 0, floor), (1, 0, floor), (1, 0, soffit), (0, 0, soffit))
        quad(WHITE_LOW, (0, 0), (1, 0), (1, 0, wall), (0, 0, wall))
        quad(WHITE_DARK, (0, 0), (1, 0), (1, 0, floor), (0, 0, floor))
        quad("#d9d8d1", (1, 0), (1, 1), (1, 1, floor), (1, 0, floor))
        quad("#6a6b6b", (1, .08, floor), (1, .9, floor), (1, .9, soffit), (1, .08, soffit))
        pygame.draw.line(image, "#f1f0ea", at(0, 0, wall), at(1, 0, wall))
        for u in (.01, 1/3, 2/3, .99):
            pygame.draw.line(image, WHITE, at(u, 0), at(u, 0, soffit), 5)
            pygame.draw.line(image, WHITE_DARK, at(u, 0)+(3, 0), at(u, 0, soffit)+(3, 0))
        for v in (.06, .94):
            pygame.draw.line(image, WHITE, at(1, v), at(1, v, soffit), 4)
        quad("#54565b", (0, 0, roof), (1, 0, roof), (1, 1, roof), (0, 1, roof))          # The sunk panels.
        for _ in range(240):
            p = at(rng.uniform(.03, .97), rng.uniform(.05, .95), roof)
            image.fill(rng.choice(("#5f6166", "#4b4d52", "#6a6b6c")), (round(p.x), round(p.y), rng.randint(2, 7), 1))
        for u in (0, 1/3, 2/3, 1):
            pygame.draw.line(image, "#9d9c95", at(u, 0, roof)+(0, 2), at(u, 1, roof)+(0, 2), 3)
            pygame.draw.line(image, WHITE, at(u, 0, roof), at(u, 1, roof), 3)
        pygame.draw.line(image, WHITE, at(0, 1, roof), at(1, 1, roof), 3)
        quad(WHITE_LOW, (0, 0, soffit), (1, 0, soffit), (1, 0, roof), (0, 0, roof))
        quad(WHITE, (1, 0, soffit), (1, 1, soffit), (1, 1, roof), (1, 0, roof))
        pygame.draw.line(image, "#f7f6f0", at(0, 0, roof), at(1, 0, roof), 2)
        pygame.draw.line(image, "#83827c", at(0, 0, soffit), at(1, 0, soffit))
    return _sliced(shape, roof+2, at, draw)


def _rng(shape):
    return Random(seed_for((shape.name, shape.id)))


# -- Fences: ``draw(image, a, b, rng)`` between two posts --------------------

def mesh(height, post, wire, rail=None, step=3):
    """Wire mesh between posts; the wires are thin enough to see through."""
    wire = pygame.Color(wire)
    veil = (*wire[:3], 46)
    threads = (*wire[:3], 120)

    def draw(image, a, b, rng):
        pygame.draw.line(image, SHADOW, a+(1, 1), b+(1, 1), 2)
        up = pygame.Vector2(0, -height)
        pygame.draw.polygon(image, veil, [a, b, b+up, a+up])
        for lift in range(step, height, step):
            pygame.draw.line(image, threads, a-(0, lift), b-(0, lift))
        for k in range(1, 4):
            p = a.lerp(b, k/4)
            pygame.draw.line(image, threads, p, p+up)
        for p in (a, b):
            image.fill(post, (round(p.x)-1, round(p.y)-height, 2, height+1))
        pygame.draw.line(image, rail or post, a+up, b+up)
    return draw


def backstop(image, a, b, rng):
    """The lattice behind home plate, leaning over it at the top."""
    height = 42
    lean = pygame.Vector2(0, -height)
    pygame.draw.line(image, SHADOW, a+(2, 1), b+(2, 1), 3)
    pygame.draw.polygon(image, (142, 150, 150, 34), [a, b, b+lean, a+lean])
    for lift in range(6, height, 6):
        pygame.draw.line(image, (122, 128, 128, 170), a-(0, lift), b-(0, lift))
    middle = a.lerp(b, .5)
    pygame.draw.line(image, (122, 128, 128, 170), middle, middle+lean)
    pygame.draw.line(image, (122, 128, 128, 120), a, b-(0, height*.5))
    for p in (a, b):
        pygame.draw.line(image, "#6f7576", p, p+lean, 2)
        pygame.draw.line(image, STEEL_LIGHT, p, p+lean)
    pygame.draw.line(image, STEEL_LIGHT, a+lean, b+lean, 2)


# -- Single objects: ``draw(image, x, y, rng)`` on the foot (x, y) -----------

def floodlight(image, x, y, rng):
    """A tall concrete mast with two racks of lamps."""
    pygame.draw.ellipse(image, SHADOW, (x-4, y-2, 12, 5))
    image.fill("#7f8483", (x-1, y-88, 4, 89))
    image.fill("#a9adab", (x-1, y-88, 2, 89))
    image.fill("#6c7170", (x-2, y-14, 6, 15))
    image.fill("#949997", (x-2, y-14, 2, 15))
    for row, half in ((y-94, 9), (y-86, 7)):
        image.fill("#5b6162", (x-half, row+3, half*2+2, 1))
        for u in range(x-half, x+half+1, 5):
            image.fill("#3f4548", (u-1, row-1, 5, 5))
            image.fill("#eef0e6", (u, row, 3, 3))


def climbing_wall(image, x, y, rng):
    """A tower of weathered panels studded with holds, propped by two raking struts."""
    pygame.draw.ellipse(image, SHADOW, (x-17, y-6, 38, 10))
    for side in (-1, 1):
        pygame.draw.line(image, "#4c5359", (x+side*17, y), (x+side*8, y-44), 2)
        pygame.draw.line(image, "#79818a", (x+side*17-1, y), (x+side*8-1, y-44))
    image.fill("#8b8a77", (x-10, y-66, 21, 67))
    image.fill("#a3a18b", (x-10, y-66, 15, 67))
    for row in range(y-60, y, 9):
        image.fill("#7b7a69", (x-10, row, 21, 1))
    image.fill("#7b7a69", (x-3, y-66, 1, 67))
    image.fill("#8f5f8e", (x-10, y-12, 21, 7))
    for _ in range(60):
        image.fill(rng.choice(("#c25a4a", "#d8b34a", "#4a7db0", "#5c8b56", "#6a6a5e", "#dcd9c8")),
                   (x-9+rng.randrange(18), y-64+rng.randrange(62), 2, 1))
    pygame.draw.polygon(image, "#b9b7a2", [(x-10, y-66), (x+10, y-66), (x+14, y-70), (x-6, y-70)])


def white_pavilion(image, x, y, rng):
    """The shelter at the head of the straight: a broad folded roof over a narrow base."""
    pygame.draw.polygon(image, SHADOW, [(x-24, y-8), (x+4, y+2), (x+32, y-8), (x+4, y-20)])
    pygame.draw.polygon(image, "#7f8f9a", [(x-15, y-9), (x+2, y-1), (x+2, y-15), (x-15, y-21)])
    pygame.draw.polygon(image, "#95a5af", [(x+2, y-1), (x+18, y-9), (x+18, y-21), (x+2, y-15)])
    image.fill("#4f5c66", (x-9, y-15, 6, 10))
    pygame.draw.polygon(image, "#c3ced2", [(x-27, y-20), (x+2, y-9), (x+2, y-16), (x-24, y-27)])
    pygame.draw.polygon(image, "#d7e0e1", [(x+2, y-9), (x+29, y-20), (x+26, y-27), (x+2, y-16)])
    pygame.draw.polygon(image, "#e6ebea", [(x-24, y-27), (x+2, y-16), (x+26, y-27), (x+1, y-37)])
    pygame.draw.line(image, "#c0cacc", (x+1, y-37), (x+2, y-16))
    pygame.draw.lines(image, "#f7f9f6", False, [(x-24, y-27), (x+2, y-16), (x+26, y-27)])


def scorer_hut(image, x, y, rng):
    """A white hut with a pale, faded roof beside the outfield."""
    pygame.draw.polygon(image, SHADOW, [(x-12, y-5), (x+3, y+2), (x+20, y-6), (x+3, y-13)])
    pygame.draw.polygon(image, "#bfbdb4", [(x-12, y-6), (x+2, y), (x+2, y-13), (x-12, y-19)])
    pygame.draw.polygon(image, "#dcdad1", [(x+2, y), (x+15, y-6), (x+15, y-19), (x+2, y-13)])
    image.fill("#5f6b70", (x+6, y-12, 6, 5))
    pygame.draw.polygon(image, "#e4d3cf", [(x-15, y-18), (x+2, y-11), (x+18, y-18), (x+1, y-27)])
    pygame.draw.lines(image, "#f4ebe6", False, [(x-15, y-18), (x+2, y-11), (x+18, y-18)])


def dugout(image, x, y, rng):
    """A white awning over the players' bench."""
    pygame.draw.polygon(image, SHADOW, [(x-13, y-6), (x+2, y+6), (x+17, y-3), (x+3, y-14)])
    for u, v in ((x-11, y-8), (x+1, y+2), (x+13, y-7)):
        image.fill("#6c716f", (u, v-14, 1, 15))
    pygame.draw.line(image, "#4e7a9d", (x-8, y-8), (x+2, y), 3)
    pygame.draw.polygon(image, "#efede3", [(x-13, y-21), (x+2, y-9), (x+15, y-19), (x, y-31)])
    pygame.draw.polygon(image, "#c4c1b4", [(x-13, y-21), (x+2, y-9), (x+2, y-7), (x-13, y-19)])
    pygame.draw.polygon(image, "#d9d6ca", [(x+2, y-9), (x+15, y-19), (x+15, y-17), (x+2, y-7)])


def blue_shelter(image, x, y, rng):
    """An open rest shelter under a faded blue roof."""
    pygame.draw.polygon(image, SHADOW, [(x-14, y-6), (x+3, y+2), (x+21, y-7), (x+3, y-15)])
    for u, v in ((x-13, y-7), (x+1, y), (x+14, y-7)):
        image.fill("#80858a", (u, v-17, 2, 18))
    image.fill("#8b7355", (x-7, y-7, 14, 2))
    pygame.draw.polygon(image, "#5e7ba6", [(x-17, y-21), (x+2, y-12), (x+20, y-21), (x+2, y-31)])
    for k in range(1, 5):
        pygame.draw.line(image, "#50698f", (x-17+k*4, y-21+k*2), (x+2+k*4-1, y-31+k*2))
    pygame.draw.lines(image, "#87a0c4", False, [(x-17, y-21), (x+2, y-12), (x+20, y-21)])


def playground(image, x, y, rng):
    """A climbing frame with green roofs, a red tube and a blue slide."""
    pygame.draw.ellipse(image, SHADOW, (x-25, y-8, 54, 12))
    for u in (x-12, x-3, x+6, x+15):
        image.fill("#3f66a5", (u, y-26, 2, 26))
    image.fill("#d8b23f", (x-13, y-12, 31, 3))
    image.fill("#b8453f", (x-13, y-17, 12, 5))
    image.fill("#d8b23f", (x+6, y-17, 11, 5))
    for k in range(17):                              # The slide runs out to the left.
        pygame.draw.line(image, "#c94a45", (x-14-k, y-11+round(k*.62)), (x-14-k, y-8+round(k*.62)))
    image.fill("#e0716a", (x-31, y-1, 4, 2))
    for k in range(12):
        pygame.draw.line(image, "#4a7fc0", (x+18+k, y-11+k), (x+18+k, y-8+k))
    for u, w in ((x-14, 13), (x+5, 14)):
        pygame.draw.polygon(image, "#4e7d57", [(u-2, y-26), (u+w+1, y-26), (u+w//2, y-37)])
        pygame.draw.polygon(image, "#6fa377", [(u-2, y-26), (u+w//2, y-26), (u+w//2, y-37)])
    image.fill("#e8c859", (x-2, y-25, 7, 2))


def bamboo(image, x, y, rng):
    """A dense clump: yellow-green culms below arching sprays."""
    pygame.draw.ellipse(image, SHADOW, (x-20, y-9, 44, 12))
    for _ in range(26):
        foot, lean = x+rng.randint(-10, 10), rng.uniform(-.34, .34)
        rise = rng.randint(38, 62)
        color = rng.choice(("#7f8f4c", "#94a35a", "#6c7d43", "#a5ad66"))
        base = y-rng.randint(0, 6)
        for k in range(rise):
            u = round(foot+lean*k*(k/rise+.35))
            image.fill(tone(color, .82) if k % 9 == 0 else color, (u, base-k, 2 if k < rise*.5 else 1, 1))
    crown = []
    for _ in range(520):
        angle, r = rng.uniform(0, math.tau), math.sqrt(rng.random())
        crown.append((x+math.cos(angle)*r*27, y-45+math.sin(angle)*r*20))
    for u, v in sorted(crown, key=lambda p: p[1], reverse=True):
        shade = min(4, max(0, round((y-26-v)/10+rng.uniform(-.9, .9))))
        color = ("#3c5a38", "#4b6d40", "#5f834b", "#7a9b58", "#97b168")[shade]
        side = rng.choice((-1, 1))
        for k in range(rng.randint(3, 6)):
            image.fill(color, (round(u+side*k), round(v+k*.7), 2, 1))


def notice_board(image, x, y, rng):
    """The plum-coloured boards of the campus, lettered in white."""
    pygame.draw.ellipse(image, SHADOW, (x-10, y-2, 23, 5))
    for u in (x-9, x+8):
        image.fill("#4a2438", (u, y-26, 2, 27))
    image.fill("#7d3457", (x-9, y-27, 18, 17))
    image.fill("#96486c", (x-9, y-27, 18, 2))
    for row, w in ((y-22, 10), (y-18, 13), (y-14, 7)):
        image.fill("#efe4ea", (x-6, row, w, 1))


def parking_sign(image, x, y, rng):
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
    image.fill("#85898a", (x-1, y-26, 2, 27))
    image.fill("#2f5fa8", (x-5, y-34, 10, 11))
    image.fill("#f3f3ec", (x-2, y-32, 1, 7))
    image.fill("#f3f3ec", (x-2, y-32, 4, 1))
    image.fill("#f3f3ec", (x+2, y-31, 1, 2))
    image.fill("#f3f3ec", (x-2, y-29, 4, 1))


def foul_pole(image, x, y, rng):
    """The yellow ladder of a pole that marks the end of the foul line."""
    pygame.draw.ellipse(image, SHADOW, (x-4, y-2, 10, 4))
    for u in (x-2, x+2):
        image.fill("#b8902c", (u+1, y-74, 1, 75))
        image.fill("#e3bd3f", (u, y-74, 1, 75))
    for row in range(y-72, y, 5):
        image.fill("#e3bd3f", (x-2, row, 5, 1))


OBJECTS = {
    "球場燈柱": (26, 104, floodlight),
    "攀岩牆": (44, 78, climbing_wall),
    "白頂涼亭": (68, 46, white_pavilion),
    "記錄小屋": (44, 36, scorer_hut),
    "球員休息棚": (40, 46, dugout),
    "藍頂棚": (46, 40, blue_shelter),
    "溜滑梯": (68, 46, playground),
    "竹叢": (76, 78, bamboo),
    "紫紅告示牌": (28, 34, notice_board),
    "停車標誌": (16, 40, parking_sign),
    "界外標竿": (14, 82, foul_pole),
}
FENCES = {              # Height of the canvas above the ground, then the painter of one stretch.
    "本壘護網": (44, backstop),
    "棒球場圍網": (12, mesh(9, "#6d5f4f", "#8d8472", "#85775f")),
    "球場綠網": (26, mesh(22, "#3f6a54", "#5d8a70", "#58836b", 4)),
}
LONG = {"看台": bleachers, "司令台": reviewing_stand}
NAMES = frozenset(OBJECTS) | frozenset(FENCES) | frozenset(LONG)
