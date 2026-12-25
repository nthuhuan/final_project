"""Street furniture of the campus: gate, hedges, walls, railings, sheds and poles.

References: visitors' photo spheres of 2022 (the pillar with the university's
name) and of February and October 2026 (the new guard booth, the barriers, the
scooter sheds behind 第四綜合大樓, the watchtower beside 竹屋), Google Street View
of 2017 (the mosaic drum) and the NLSC orthophoto (PHOTO2025, marked 2024).
Around the lakes: photo spheres of 2022 (the rink's railing), April 2023 (the
walk round 成功湖) and February 2026 (the squares of the general buildings), and
Street View of 2017 (昆明湖, the lamps, the sculpture and the tables).
In the dormitory quarter: photographs of December 2026 (the brick ring beside
新齋, the banyans and the sheds beside 信齋), photo spheres of February 2026 and
Street View of 2017 (the cobbled banks and the mirrors).
On the south campus: photo spheres of 2022 (奕園 with its railings and steles),
February and October 2026 (the sculpture on the great lawn, 荷塘, 相思湖, the
barriers round the cleared hillside), Street View of 2017 (the booth and the
name wall of the south gate, 同位素館's railing, the azaleas of 梅園) and the
orthophoto (the folded roof of the pavilion in 梅園).
In front of 小吃部: a photograph of December 2026 and Street View of 2017 (the
railings of the wooden bridge).
The stands, fences and shelters of the sports fields are painted in stadium_art,
the traffic lights in traffic_light_art.

Everything here stands in the 圍欄障壁 layer, whose stroke blocks the way, and
takes its look from its name, like the platform in platform_art. Lines are
followed; for single objects only the middle and the foot of the stroke count.
A storey is about 14 art pixels tall, as on the buildings around.
"""
import math
from random import Random

import pygame

from . import stadium_art, traffic_light_art
from .art_types import ART_SCALE, Prop, seed_for
from .plan_canvas import tone
from .vegetation_art import fence_props


HEDGE = ("#34502f", "#4b6e3b", "#668a48", "#86a65a", "#a9bd6c")
STONE = ("#5b5f60", "#6a6e6d", "#4d5152", "#787a76", "#828179")
CONCRETE = ("#8c8a82", "#97958c", "#7d7b74", "#a3a197")
OLIVE = "#7b8450"
FRAME = "#dedac9"
WHITE = "#ecebe3"
WHITE_SHADE = "#bdbcb3"
BLACK = "#26292b"
BLACK_LIGHT = "#474c4e"
TEAL = "#3f9a98"
TEAL_LIGHT = "#6bbcb7"
WOOD = "#3a322d"
WOOD_LIGHT = "#6b5a4c"
SHADOW = (30, 38, 34, 75)


# -- Lines that follow their stroke -----------------------------------------

def _section(a, b, lift):
    """A canvas around one stretch of a line, in art pixels, and its local ends."""
    a, b = pygame.Vector2(a)*ART_SCALE, pygame.Vector2(b)*ART_SCALE
    left, top = math.floor(min(a.x, b.x))-6, math.floor(min(a.y, b.y))-lift-6
    size = math.ceil(max(a.x, b.x))+7-left, math.ceil(max(a.y, b.y))+6-top
    image = pygame.Surface(size, pygame.SRCALPHA)
    origin = pygame.Vector2(left, top)
    return image, a-origin, b-origin, (left, top), (a.y+b.y)/2/ART_SCALE


def _finish(image, corner, depth, shape_kind="圍欄障壁"):
    return Prop(image, image.get_rect(topleft=corner), depth, shape_kind)


def _hedge(a, b, seed):
    """A clipped hedge, knee high, lit along its top."""
    image, a, b, corner, depth = _section(a, b, 9)
    rng = Random(seed)
    steps = max(1, round(a.distance_to(b)/2))
    pygame.draw.line(image, SHADOW, a+(1, 1), b+(1, 1), 6)
    for color, lift, size in ((HEDGE[0], 1, 7), (HEDGE[1], 3, 7), (HEDGE[2], 5, 6)):
        for k in range(steps+1):
            p = a.lerp(b, k/steps)
            w = size+rng.randint(-1, 1)
            image.fill(color, (round(p.x-w/2), round(p.y-lift-3), w, 4))
    for _ in range(steps*4):
        p = a.lerp(b, rng.random())
        dy = rng.randint(1, 8)
        image.fill(HEDGE[min(4, dy//2+rng.randint(0, 1))], (round(p.x+rng.uniform(-3, 2)), round(p.y-dy), rng.randint(1, 2), 1))
    return _finish(image, corner, depth)


def _wall(height, colors, cap):
    def section(a, b, seed):
        image, a, b, corner, depth = _section(a, b, height+2)
        rng = Random(seed)
        thick = 4
        pygame.draw.line(image, SHADOW, a+(2, 1), b+(2, 1), thick+1)
        for lift in range(height+1):
            color = tone(colors[0], .72+.28*lift/height)
            pygame.draw.line(image, color, a-(0, lift), b-(0, lift), thick)
        for _ in range(round(a.distance_to(b)*height/7)):
            p = a.lerp(b, rng.random())
            image.fill(rng.choice(colors), (round(p.x-1), round(p.y-rng.randint(1, height-2)), rng.randint(2, 3), 2))
        pygame.draw.line(image, tone(cap, .8), a-(0, height), b-(0, height), thick)
        pygame.draw.line(image, cap, a-(0, height+1), b-(0, height+1), max(1, thick-1))
        return _finish(image, corner, depth)
    return section


def _railing(height, post, bars, *, shadow=True):
    """Posts at every joint and ``bars`` of (lift, colour, thickness) between them."""
    def section(a, b, seed):
        image, a, b, corner, depth = _section(a, b, height+2)
        if shadow:
            pygame.draw.line(image, SHADOW, a+(1, 1), b+(1, 1), 2)
        for point in (a, b):
            x, y = round(point.x), round(point.y)
            image.fill(tone(post, .72), (x+1, y-height, 1, height+1))
            image.fill(post, (x-1, y-height, 2, height+1))
        for lift, color, thick in bars:
            pygame.draw.line(image, color, a-(0, lift), b-(0, lift), thick)
        return _finish(image, corner, depth)
    return section


def _drawn(height, draw):
    """One stretch of a fence that ``draw(image, a, b, rng)`` paints."""
    def section(a, b, seed):
        image, a, b, corner, depth = _section(a, b, height)
        draw(image, a, b, Random(seed))
        return _finish(image, corner, depth)
    return section


def _cobble_bank(a, b, seed):
    """River cobbles set in a mossy, sloping bank."""
    image, a, b, corner, depth = _section(a, b, 9)
    rng = Random(seed)
    for lift in range(9):
        pygame.draw.line(image, tone("#75735f", .74+.045*lift), a-(0, lift), b-(0, lift), 4)
    for _ in range(round(a.distance_to(b)*1.6)):
        p = a.lerp(b, rng.random())
        x, y = round(p.x-1), round(p.y-rng.randint(1, 8))
        image.fill(rng.choice(("#a5a08c", "#93907f", "#b4ae99", "#87846f")), (x, y, 2, 2))
        image.fill("#5b5a49", (x, y+2, 2, 1))
    for _ in range(round(a.distance_to(b)*.8)):
        p = a.lerp(b, rng.random())
        image.fill(rng.choice(("#5f7743", "#77905a", "#4c6338")),
                   (round(p.x-1), round(p.y-rng.choice((3, 6, 8, 9, 9, 10))), rng.randint(1, 3), 1))
    return _finish(image, corner, depth)


def _brick_planter(a, b, seed):
    """A seat-high wall of orange brick with shrubs behind it."""
    image, a, b, corner, depth = _section(a, b, 13)
    rng = Random(seed)
    for color, lift, size in ((HEDGE[1], 9, 7), (HEDGE[2], 11, 5)):
        for k in range(5):
            p = a.lerp(b, k/4)
            image.fill(color, (round(p.x-size/2+rng.randint(-1, 1)), round(p.y-lift-rng.randint(0, 2)), size, 5))
    for _ in range(6):
        p = a.lerp(b, rng.random())
        image.fill(rng.choice(HEDGE[2:]), (round(p.x+rng.uniform(-3, 3)), round(p.y-rng.randint(9, 14)), 1, 1))
    for lift in range(8):
        pygame.draw.line(image, tone("#c4764f", .80+.025*lift), a-(0, lift), b-(0, lift), 5)
    for lift in (2, 5):
        pygame.draw.line(image, "#a05f40", a-(0, lift), b-(0, lift), 1)
    pygame.draw.line(image, "#dd9672", a-(0, 8), b-(0, 8), 5)
    pygame.draw.line(image, "#e9b092", a-(0, 9), b-(0, 9), 2)
    return _finish(image, corner, depth)


def _bike_shed(a, b, seed):
    """Bicycles below a lean-to of grey sheeting on bent steel tubes."""
    image, a, b, corner, depth = _section(a, b, 30)
    rng = Random(seed)
    along = (b-a).normalize() if a != b else pygame.Vector2(1, 0)
    back = along.rotate(-90) if along.rotate(-90).y < 0 else along.rotate(90)
    pygame.draw.polygon(image, SHADOW, [a+(1, 1), b+(1, 1), b+back*9, a+back*9])
    for k in range(3):
        p = a.lerp(b, (k+.5)/3)+back*4
        x, y = round(p.x), round(p.y)
        paint = rng.choice(PAINTS)
        image.fill("#23272a", (x, y-4, 1, 5))
        image.fill(paint, (x, y-9, 1, 6))
        image.fill(tone(paint, 1.25), (x-1, y-7, 1, 3))
        image.fill("#6b6f70", (x-2, y-11, 4, 1))
    image.fill("#9da39f", (round(a.x), round(a.y)-15, 1, 16))
    near, far = pygame.Vector2(0, -15), back*11+pygame.Vector2(0, -17)
    pygame.draw.polygon(image, "#8f958c", [a+near, b+near, b+far, a+far])
    for k in range(3):
        p = a.lerp(b, k/3)
        pygame.draw.line(image, "#a7ada2", p+near, p+far)
    pygame.draw.line(image, "#b9beb3", a+far, b+far)
    pygame.draw.line(image, "#5f655f", a+near+(0, 1), b+near+(0, 1))
    pygame.draw.line(image, "#c6cabf", a+near, b+near)
    return _finish(image, corner, depth)


def _iron_fence(a, b, seed):
    """Green iron pales between two rails on a kerb of washed stone."""
    image, a, b, corner, depth = _section(a, b, 13)
    pygame.draw.line(image, "#8d8b82", a, b, 3)
    pygame.draw.line(image, "#a9a79c", a-(0, 1), b-(0, 1), 1)
    for k in range(5):
        p = a.lerp(b, k/5)
        tall = 12 if k == 0 else 10
        image.fill("#2f5648" if k == 0 else "#4a7565", (round(p.x), round(p.y)-tall, 2 if k == 0 else 1, tall))
    for lift in (3, 9):
        pygame.draw.line(image, "#5b8a78", a-(0, lift), b-(0, lift), 1)
    return _finish(image, corner, depth)


# Slate steel posts and cables below a brown timber rest.
_bridge_railing = _railing(12, "#6d7f8d", ((3, "#8d9aa3", 1), (5, "#8d9aa3", 1), (7, "#8d9aa3", 1),
                                           (10, "#5b3d31", 2), (12, "#8d6551", 1)))


def _bridge_front(a, b, seed):
    """The near side of the bridge, where the rusty girder below the boards shows."""
    prop = _bridge_railing(a, b, seed)
    a, b = (pygame.Vector2(p)*ART_SCALE-prop.rect.topleft for p in (a, b))
    pygame.draw.line(prop.image, "#c79a5e", a, b)
    for drop, color in ((1, "#5a3228"), (2, "#74402f"), (3, "#5a3228"), (4, "#3b231d")):
        pygame.draw.line(prop.image, color, a+(0, drop), b+(0, drop))
    return prop


def _stump(a, b, seed):
    """One of the concrete stumps, cast like sawn logs, that ring 相思湖."""
    image, a, b, corner, depth = _section(a, b, 9)
    x, y = round((a.x+b.x)/2), round((a.y+b.y)/2)
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 9, 3))
    image.fill("#a7a498", (x-2, y-6, 6, 7))
    image.fill("#c9c6ba", (x-2, y-6, 3, 7))
    for row in (y-4, y-1):
        image.fill("#918e82", (x-2, row, 6, 1))
    pygame.draw.ellipse(image, "#dfdcd0", (x-2, y-8, 6, 4))
    image.fill("#b5b2a5", (x, y-6, 2, 1))
    return _finish(image, corner, depth)


def _azalea(a, b, seed):
    """Loose, rounded azaleas, a few of them in flower."""
    image, a, b, corner, depth = _section(a, b, 14)
    rng = Random(seed)
    p = a.lerp(b, .5)
    x, y, r = round(p.x), round(p.y), rng.randint(5, 6)
    pygame.draw.ellipse(image, SHADOW, (x-r, y-2, r*2+3, 5))
    for color, lift, size in ((HEDGE[0], 4, r), (HEDGE[1], 5, r-1), (HEDGE[2], 7, r-3)):
        pygame.draw.circle(image, color, (x-(r-size)//2, y-lift), size)
    for _ in range(26):
        u, v = rng.uniform(-r, r), rng.uniform(-r, r)
        if u*u+v*v < r*r:
            image.fill(HEDGE[4 if u+v < -2 else 3 if u+v < 2 else 1], (round(x+u), round(y-5+v), rng.randint(1, 2), 1))
    if seed % 3 == 0:
        for _ in range(9):
            image.fill(rng.choice(("#d46a94", "#e896b4", "#b84f7c")), (x+rng.randint(-r+1, r-1), y-5+rng.randint(-r+2, r-2), 1, 1))
    return _finish(image, corner, depth)


def _jersey(a, b, seed):
    """White plastic barriers with an orange flash, joined end to end."""
    image, a, b, corner, depth = _section(a, b, 9)
    pygame.draw.line(image, SHADOW, a+(2, 1), b+(2, 1), 4)
    for lift in range(8):
        pygame.draw.line(image, tone("#e6e2d8", .74+.032*lift), a-(0, lift), b-(0, lift), 4 if lift < 3 else 2)
    pygame.draw.line(image, "#f6f3ea", a-(0, 8), b-(0, 8), 2)
    middle = a.lerp(b, .5)
    image.fill("#d9793f", (round(middle.x)-2, round(middle.y)-6, 4, 2))
    image.fill("#a8a498", (round(a.x), round(a.y)-8, 1, 9))
    return _finish(image, corner, depth)


SECTIONS = {
    "奕園木欄杆": _railing(10, "#553c30", ((4, "#6b4b3b", 1), (5, "#7d5a47", 1), (8, "#6b4b3b", 1), (9, "#8b6650", 1))),
    "綠鐵欄杆": _iron_fence,
    "湖畔石樁": _stump,
    "杜鵑叢": _azalea,
    "施工護欄": _jersey,
    "卵石擋土牆": _cobble_bank,
    "橘磚花台": _brick_planter,
    "腳踏車棚": _bike_shed,
    # Dark red slats, as along the back of 仁齋.
    "橫木柵欄": _railing(11, "#5a3730", ((2, "#6e423a", 1), (4, "#7c4b41", 1), (6, "#6e423a", 1),
                                      (8, "#7c4b41", 1), (10, "#8a584c", 1))),
    # Cream metal with a dark red timber rest and steel cables below it.
    "環湖欄杆": _railing(11, "#b89a68", ((2, "#8e8f88", 1), (4, "#8e8f88", 1), (7, "#7a453a", 2),
                                        (10, "#a5885a", 1), (11, "#dcc491", 2))),
    "溜冰場欄杆": _railing(9, "#c98a2c", ((4, "#c07f27", 1), (8, "#a86c22", 1), (9, "#e3a53c", 2))),
    "昆明湖橋欄杆": _railing(10, "#a8413c", ((3, "#8f3733", 1), (6, "#b64b44", 1), (9, "#a9a79e", 1), (10, "#eceae2", 2))),
    "白木短欄": _railing(6, "#d5d0c2", ((2, "#b7b1a2", 1), (5, "#e6e1d4", 2)), shadow=False),
    "藤架": _railing(17, "#7a5a41", ((15, "#5b4331", 2), (17, "#4d6b39", 5), (19, "#6f8f4c", 2), (14, "#5a7a42", 1))),
    "矮籬": _hedge,
    "石牆": _wall(9, STONE, "#8e8d85"),
    "水泥圍牆": _wall(11, CONCRETE, "#b4b1a7"),
    "紅磚圍牆": _wall(12, ("#93503f", "#a15b48", "#85473a", "#ab6652"), "#b9866f"),
    "鋼管欄杆": _railing(9, "#a5a49c", ((3, "#8f8f88", 1), (6, "#8f8f88", 1), (9, "#c3c2b9", 1))),
    "黃黑欄杆": _railing(9, "#d3a52c", ((3, "#c39826", 1), (6, "#2f302c", 1), (9, "#e6bb41", 2))),
    "木橋欄杆": _bridge_railing,
    "木橋前側欄杆": _bridge_front,
    **{name: _drawn(height, draw) for name, (height, draw) in stadium_art.FENCES.items()},
}


# -- Single objects ---------------------------------------------------------

def _stand(shape, width, height, draw, *, sink=2, kind="street"):
    """``draw(image, middle, ground, rng)`` paints one object on the stroke's foot."""
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    ground = height-1-sink
    draw(image, width//2, ground, Random(seed_for((shape.name, shape.id))))
    foot = shape.bounds.bottom-1
    rect = image.get_rect(topleft=(round(shape.bounds.centerx*ART_SCALE)-width//2, foot*ART_SCALE-ground))
    return Prop(image, rect, float(foot), kind, ("street", shape.id))


def _bollard(image, x, y, rng):
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
    image.fill(WHITE_SHADE, (x-2, y-7, 5, 8))
    image.fill(WHITE, (x-2, y-7, 3, 8))
    image.fill("#fbfaf4", (x-1, y-8, 3, 1))


def _flagpole(image, x, y, rng):
    """A white pole on a base that flares like a tent."""
    pygame.draw.ellipse(image, SHADOW, (x-12, y-4, 25, 7))
    pygame.draw.ellipse(image, "#5f625c", (x-11, y-5, 23, 7))
    for k in range(12):
        half = 1+round(9*(1-k/11)**2.4)
        image.fill(WHITE_SHADE, (x-half, y-2-k, half*2+1, 1))
        image.fill(WHITE, (x-half, y-2-k, max(1, half), 1))
    image.fill("#a9aca8", (x-1, 4, 3, y-16))
    image.fill("#f4f4ee", (x-1, 4, 1, y-16))
    image.fill("#d6b25c", (x-1, 1, 3, 3))


def _name_pillar(image, x, y, rng):
    """The white, tapering gate pillar with 國立清華大學 down its front."""
    pygame.draw.ellipse(image, SHADOW, (x-13, y-4, 28, 8))
    for k in range(48):
        half = 8-round(3*k/47)
        row = y-k
        image.fill(WHITE_SHADE, (x-half, row, half*2+1, 1))
        image.fill(WHITE, (x-half, row, half*2-2, 1))
        image.fill("#f8f7f0", (x-half, row, 2, 1))
    for row in (y-20, y-46):                         # Mouldings.
        image.fill("#cfcec4", (x-7, row, 15, 1))
        image.fill("#fdfcf6", (x-8, row-1, 16, 1))
    glyphs = (("111", "101", "111"), ("010", "111", "101"), ("101", "111", "011"),
              ("111", "010", "111"), ("010", "111", "101"), ("111", "010", "110"))
    for k, rows in enumerate(glyphs):
        for j, row in enumerate(rows):
            for i, ink in enumerate(row):
                if ink == "1":
                    image.fill("#54565c", (x-2+i, y-43+k*4+j, 1, 1))
    for k in range(17):                              # The hedge around its foot.
        u = x-15+k*2
        for lift, color in ((0, HEDGE[0]), (2, HEDGE[1]), (4, HEDGE[2])):
            image.fill(color, (u, y-lift-rng.randint(0, 1), 3, 3))
        image.fill(rng.choice(HEDGE[2:]), (u, y-5, 1, 1))


def _booth(image, x, y, rng):
    """The gate's guard booth of 2026: dark walls under one sweeping black roof."""
    half, deep = 17, 34
    pygame.draw.rect(image, SHADOW, (x-half+2, y-deep+3, half*2+4, deep))
    image.fill("#303537", (x-half, y-15, half*2+1, 16))
    image.fill("#3d4345", (x-half, y-15, half*2+1, 2))
    for u, w in ((x-14, 8), (x-3, 7), (x+7, 7)):
        image.fill("#17191a", (u-1, y-12, w+2, 8))
        image.fill("#7e97a0", (u, y-11, w, 6))
        image.fill("#b9ccd0", (u, y-11, w//2, 2))
        image.fill("#e2cf9a", (u+w-3, y-8, 2, 2))
    image.fill("#8d8f8a", (x-half, y, half*2+1, 1))
    # The roof rises along a shallow curve towards the drive and overhangs it.
    for row in range(deep+4):
        t = row/(deep+3)
        lift = 16+round(5*math.sin(math.pi*(.25+.55*t)))
        color = tone(BLACK, 1.0+.55*math.sin(math.pi*t))
        image.fill(color, (x-half-3, y+2-row-lift, half*2+7, 1))
    front = y+2-16-round(5*math.sin(math.pi*.25))
    image.fill(BLACK, (x-half-3, front+1, half*2+7, 2))
    image.fill("#6d7375", (x-half-3, front, half*2+7, 1))
    for u in range(x-half+3, x+half, 8):
        for row in range(front-34, front-1, 1):
            if image.get_at((u, row)).a == 255:
                image.fill(BLACK_LIGHT, (u, row, 1, 1))


def _barrier(image, x, y, rng):
    """A teal cabinet with its red and white arm raised."""
    image.fill("#d2b04f", (x-5, y, 11, 2))
    image.fill(TEAL, (x-3, y-13, 7, 14))
    image.fill(TEAL_LIGHT, (x-3, y-13, 2, 14))
    image.fill("#2e6f70", (x-3, y-14, 7, 1))
    image.fill("#e5e6df", (x, y-10, 2, 2))
    for k in range(30):
        color = "#c4484a" if k//4 % 2 == 0 else "#f1efe6"
        image.fill(color, (x+4+k//10, y-10-k, 2, 1))


def _watchtower(image, x, y, rng):
    """The black timber lookout of the indigenous garden, open on all sides."""
    pygame.draw.ellipse(image, SHADOW, (x-13, y-7, 30, 10))
    for dx, foot in ((-9, y-7), (9, y-7), (-10, y), (10, y)):
        pygame.draw.line(image, WOOD, (x+dx, foot), (x+dx*.8, y-46), 2)
        pygame.draw.line(image, WOOD_LIGHT, (x+dx-1, foot), (x+dx*.8-1, y-46), 1)
    for row in (y-14, y-28):                         # Landings, then braces.
        image.fill(WOOD, (x-10, row, 21, 3))
        image.fill(WOOD_LIGHT, (x-10, row, 21, 1))
    pygame.draw.line(image, WOOD_LIGHT, (x-9, y-2), (x+8, y-13))
    pygame.draw.line(image, WOOD, (x+8, y-16), (x-8, y-27), 2)
    pygame.draw.line(image, WOOD_LIGHT, (x-5, y-15), (x+5, y-27), 1)
    for u in range(x-9, x+10, 3):                    # The railing of the top deck.
        image.fill(WOOD, (u, y-36, 1, 8))
    image.fill(WOOD_LIGHT, (x-9, y-37, 19, 1))
    pygame.draw.polygon(image, WOOD, [(x-14, y-45), (x+14, y-45), (x+8, y-54), (x-8, y-54)])
    pygame.draw.polygon(image, "#51473f", [(x-12, y-47), (x+12, y-47), (x+7, y-54), (x-7, y-54)])
    for u in range(x-9, x+10, 4):
        pygame.draw.line(image, WOOD, (u, y-47), (x+(u-x)*.6, y-54))


def _garden_hut(image, x, y, rng):
    """A small white hut with a black, single-pitched roof."""
    image.fill(SHADOW, (x-12, y-10, 28, 12))
    image.fill("#d5d2c7", (x-13, y-13, 26, 14))
    for _ in range(26):
        image.fill(rng.choice(("#c3c0b4", "#e3e1d8", "#aeb09f")), (x-13+rng.randrange(24), y-12+rng.randrange(12), 2, 1))
    image.fill("#3b3c3a", (x-4, y-10, 8, 11))
    for u in (x-4, x-1, x+2):
        image.fill("#7d8c8b", (u, y-9, 2, 7))
    pygame.draw.polygon(image, BLACK, [(x-16, y-12), (x+15, y-14), (x+15, y-27), (x-16, y-24)])
    for u in range(x-13, x+14, 5):
        pygame.draw.line(image, BLACK_LIGHT, (u, y-13), (u, y-24))
    pygame.draw.line(image, "#63686a", (x-16, y-12), (x+15, y-14))


def _mosaic_drum(image, x, y, rng):
    """The raised dish of blue and white mosaic, and the dark stele at its middle."""
    radius, rise = 19, 6
    cy = y-radius
    pygame.draw.circle(image, SHADOW, (x+2, cy+2), radius+1)
    for lift in range(rise):
        pygame.draw.circle(image, tone("#a39a86", .78+.05*lift), (x, cy-lift), radius)
    pygame.draw.circle(image, "#c6bda7", (x, cy-rise), radius)
    pygame.draw.circle(image, "#e4e9e6", (x, cy-rise), radius-2)
    blues = ("#8fb4d6", "#6b93c6", "#5a72b4", "#a9c8dd", "#4c5a9c")
    for _ in range(520):
        angle, r = rng.uniform(0, math.tau), (radius-3)*math.sqrt(rng.random())
        share = r/(radius-3)
        if rng.random() < .18+.75*share**2.5:
            color = rng.choice(blues)
        else:
            color = rng.choice(("#f3f4ee", "#dfe7e6", "#e9ddd6", "#cfdfe6"))
        image.fill(color, (round(x+r*math.cos(angle)), round(cy-rise+r*math.sin(angle)), rng.choice((1, 2)), 1))
    foot = cy-rise+2
    image.fill("#2f3a3f", (x-1, foot-14, 4, 15))
    image.fill("#55666c", (x-1, foot-14, 1, 15))
    pygame.draw.polygon(image, "#3d4a50", [(x-2, foot-13), (x, foot-19), (x+3, foot-16), (x+3, foot-12)])


def _lamp(post, light):
    def draw(image, x, y, rng):
        """An old-fashioned lantern on a slim post."""
        pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
        image.fill(tone(post, .8), (x-2, y-3, 5, 4))
        image.fill(post, (x-1, y-30, 2, 30))
        image.fill(tone(post, 1.35), (x-1, y-30, 1, 28))
        image.fill(post, (x-4, y-31, 8, 1))
        image.fill(light, (x-3, y-38, 6, 7))
        image.fill("#fff6d6", (x-2, y-37, 2, 4))
        image.fill(post, (x-4, y-39, 8, 2))
        image.fill(post, (x-1, y-41, 2, 2))
    return draw


def _yellow_post(image, x, y, rng):
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
    image.fill("#a9822a", (x-1, y-11, 4, 12))
    image.fill("#e0b43c", (x-1, y-11, 2, 12))
    for lift in (4, 8):
        image.fill("#33332f", (x-1, y-lift, 4, 2))


def _stone_table(image, x, y, rng):
    """A round table of washed stone between its stools."""
    pygame.draw.ellipse(image, SHADOW, (x-13, y-9, 28, 12))
    for dx, dy in ((-10, -7), (10, -7), (-9, 0), (9, 0)):
        image.fill("#7d7a71", (x+dx-3, y+dy-4, 6, 5))
        pygame.draw.ellipse(image, "#b5b1a6", (x+dx-3, y+dy-6, 6, 4))
    image.fill("#7f7c73", (x-2, y-10, 5, 9))
    pygame.draw.ellipse(image, "#8c897f", (x-8, y-14, 17, 8))
    pygame.draw.ellipse(image, "#c3bfb4", (x-8, y-15, 17, 8))
    for _ in range(9):
        image.fill("#a29e93", (x+rng.randint(-5, 5), y-12+rng.randint(-1, 1), 1, 1))


def _gate_model(image, x, y, rng):
    """The white model of the old second gate in its green glass case."""
    image.fill(SHADOW, (x-19, y-5, 42, 7))
    image.fill("#8b8d86", (x-20, y-3, 40, 4))
    image.fill((134, 176, 158, 120), (x-19, y-30, 38, 27))
    for left, w in ((-11, 6), (5, 6)):               # Three arches under a stepped cornice.
        image.fill("#d9dcda", (x+left, y-17, w, 14))
        image.fill("#5f7f78", (x+left+2, y-11, 2, 8))
    image.fill("#eef0ec", (x-6, y-21, 12, 18))
    image.fill("#5f7f78", (x-2, y-14, 5, 11))
    image.fill("#eef0ec", (x-12, y-19, 24, 2))
    image.fill("#f7f8f4", (x-7, y-23, 14, 2))
    image.fill("#c4c8c5", (x-3, y-18, 7, 1))
    for u in (x-20, x+18):
        image.fill("#7f948b", (u, y-31, 2, 29))
    image.fill("#c5d6cb", (x-20, y-32, 40, 2))
    image.fill((214, 236, 224, 150), (x-16, y-29, 2, 24))


def _glass_booth(image, x, y, rng):
    """The green glass lift head that rises from the square."""
    image.fill(SHADOW, (x-9, y-4, 22, 6))
    image.fill("#6f9e87", (x-9, y-24, 18, 25))
    image.fill("#8fbda3", (x-9, y-24, 9, 25))
    image.fill("#c2dccb", (x-7, y-22, 2, 20))
    for u in (x-9, x-1, x+8):
        image.fill("#4f7465", (u, y-24, 1, 25))
    image.fill("#dfe7df", (x-10, y-26, 20, 2))
    image.fill("#54776a", (x-9, y-12, 18, 1))


def _sculpture(image, x, y, rng):
    """An abstract sculpture of folded orange steel."""
    pygame.draw.ellipse(image, SHADOW, (x-13, y-5, 28, 9))
    image.fill("#9a978c", (x-10, y-2, 21, 3))
    pygame.draw.polygon(image, "#a94f27", [(x-8, y-2), (x+2, y-26), (x+6, y-24), (x-1, y-2)])
    pygame.draw.polygon(image, "#d9743a", [(x-8, y-2), (x+2, y-26), (x+3, y-22), (x-4, y-2)])
    pygame.draw.polygon(image, "#c4602e", [(x+1, y-2), (x-8, y-19), (x-4, y-21), (x+9, y-2)])
    pygame.draw.polygon(image, "#ea8f52", [(x+1, y-2), (x-8, y-19), (x-6, y-19), (x+4, y-2)])


def _fire_sign(image, x, y, rng):
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
    image.fill("#85898a", (x-1, y-22, 2, 23))
    image.fill("#b8403c", (x-5, y-29, 10, 10))
    image.fill("#f3efe6", (x-3, y-27, 6, 2))
    image.fill("#f3efe6", (x-3, y-23, 6, 1))


def _bollard_lamp(image, x, y, rng):
    pygame.draw.ellipse(image, SHADOW, (x-3, y-1, 8, 3))
    image.fill(BLACK, (x-1, y-10, 4, 11))
    image.fill(BLACK_LIGHT, (x-1, y-10, 1, 11))
    image.fill("#efe9cf", (x-1, y-9, 4, 2))


def _mirror(image, x, y, rng):
    """A convex traffic mirror on a pole set in a lump of concrete."""
    pygame.draw.ellipse(image, SHADOW, (x-5, y-2, 12, 5))
    pygame.draw.ellipse(image, "#a7a59b", (x-4, y-3, 9, 5))
    image.fill("#8c9292", (x, y-24, 2, 22))
    pygame.draw.circle(image, "#c66f33", (x+1, y-27), 6)
    pygame.draw.circle(image, "#a9c0c6", (x+1, y-27), 4)
    image.fill("#dfeaea", (x-1, y-30, 2, 2))


def _cabinet(image, x, y, rng):
    """The teal switch box of the campus grid."""
    image.fill(SHADOW, (x-5, y-2, 14, 5))
    image.fill("#8f8d84", (x-6, y-1, 13, 3))
    image.fill("#4d8b87", (x-5, y-15, 11, 15))
    image.fill("#68a7a1", (x-5, y-15, 11, 2))
    image.fill("#3a6f6c", (x, y-13, 1, 12))
    image.fill("#dcd36a", (x-3, y-10, 2, 2))


def _map_board(image, x, y, rng):
    """清齋's plan of its five entrances, below a red no-parking sign."""
    pygame.draw.ellipse(image, SHADOW, (x-10, y-2, 23, 5))
    for u in (x-6, x+5):
        image.fill("#8b9092", (u, y-20, 2, 21))
    image.fill("#eceadf", (x-10, y-20, 21, 13))
    for u, v, color in ((-7, 5, "#d98a4b"), (-3, 3, "#58a9d6"), (2, 4, "#e2a0b8"), (3, 7, "#a893cc"), (7, 3, "#94cbb0")):
        image.fill(color, (x+u, y-20+v, 4, 2))
    image.fill("#a9adb8", (x-8, y-10, 17, 1))
    image.fill("#bb3e3e", (x-10, y-26, 21, 5))
    image.fill("#f3e8e2", (x-7, y-24, 15, 1))


def _barbecue(image, x, y, rng):
    """A dark hipped roof over the grill and its benches, open on all sides."""
    pygame.draw.polygon(image, SHADOW, [(x-20, y-7), (x+3, y+2), (x+24, y-8), (x+2, y-17)])
    pygame.draw.polygon(image, "#a08b6c", [(x-19, y-9), (x, y-1), (x+19, y-9), (x, y-17)])    # Timber deck.
    for k in range(1, 6):
        pygame.draw.line(image, "#836f54", (x-19+k*3, y-9+k*1.3), (x+k*3, y-17+k*1.3))
    image.fill("#77736a", (x-5, y-13, 11, 7))
    image.fill("#2f3133", (x-4, y-14, 9, 2))
    for u, foot in ((x-17, y-9), (x, y-2), (x+16, y-9)):
        image.fill(WOOD, (u, foot-17, 2, 17))
        image.fill(WOOD_LIGHT, (u, foot-17, 1, 17))
    peak = x, y-41
    pygame.draw.polygon(image, "#3c3f40", [(x-23, y-25), (x, y-16), peak])
    pygame.draw.polygon(image, "#2f3233", [(x+23, y-25), (x, y-16), peak])
    for k in range(1, 6):
        pygame.draw.line(image, "#53575a", (x-23+k*4, y-25+k*1.6), peak)
        pygame.draw.line(image, "#434749", (x+23-k*4, y-25+k*1.6), peak)
    pygame.draw.lines(image, "#6b6f70", False, [(x-23, y-25), (x, y-16), (x+23, y-25)])


def _slat_hut(image, x, y, rng):
    """The brown slatted enclosure tucked against the great banyan."""
    pygame.draw.polygon(image, SHADOW, [(x-13, y-3), (x+2, y+3), (x+18, y-5), (x+3, y-10)])
    for u in range(-12, 1):
        foot = y-4+round((u+12)*.42)
        image.fill("#6b3f33" if u % 3 else "#3d2620", (x+u, foot-16, 1, 16))
    for u in range(1, 15):
        foot = y+1-round(u*.45)
        image.fill("#824c3c" if u % 3 else "#46291f", (x+u, foot-16, 1, 16))
    pygame.draw.polygon(image, "#4b4a45", [(x-14, y-20), (x+1, y-13), (x+17, y-21), (x+2, y-28)])
    pygame.draw.lines(image, "#7b7a72", False, [(x-14, y-20), (x+1, y-13), (x+17, y-21)])


def _folded_colours(image, x, y, rng):
    """The low folded sculpture on the lawn of 清齋: orange, red, yellow and blue."""
    pygame.draw.ellipse(image, SHADOW, (x-16, y-4, 35, 8))
    pygame.draw.polygon(image, "#e0702f", [(x-15, y-1), (x+15, y-1), (x+9, y-7), (x-9, y-8)])
    pygame.draw.polygon(image, "#f08f49", [(x-9, y-8), (x+9, y-7), (x+3, y-10)])
    pygame.draw.polygon(image, "#c63d3a", [(x-9, y-6), (x-4, y-18), (x, y-6)])
    pygame.draw.polygon(image, "#e9c43e", [(x-3, y-7), (x+2, y-16), (x+6, y-7)])
    pygame.draw.polygon(image, "#3d72b4", [(x+4, y-6), (x+9, y-15), (x+12, y-5)])


def _south_booth(image, x, y, rng):
    """The south gate's booth: glass below a white oval canopy."""
    pygame.draw.ellipse(image, SHADOW, (x-15, y-20, 34, 24))
    pygame.draw.ellipse(image, "#8f8d86", (x-13, y-16, 27, 18))
    for u in range(-11, 12):                         # A drum of windows between pale posts.
        foot = y-7+round(7*math.sqrt(max(0, 1-(u/12)**2)))
        image.fill("#cfccc2", (x+u, foot-4, 1, 5))
        image.fill("#5b747c" if u % 6 else "#e4e2da", (x+u, foot-13, 1, 9))
        if u % 6 == 2:
            image.fill("#a5bcc0", (x+u, foot-12, 1, 4))
    for lift, color in ((15, "#a9a79f"), (16, "#c4c2b9"), (17, "#dedcd3")):
        pygame.draw.ellipse(image, color, (x-17, y-9-lift-9, 35, 24))
    pygame.draw.ellipse(image, "#f1efe7", (x-16, y-36, 33, 22))
    pygame.draw.ellipse(image, "#dad7cc", (x-10, y-32, 21, 13), 1)
    image.fill("#fbfaf4", (x-9, y-34, 12, 1))


def _name_wall(image, x, y, rng):
    """The purple wall with the university's name beside the south gate."""
    image.fill(SHADOW, (x-30, y-2, 64, 4))
    image.fill("#b9b6ab", (x-31, y-3, 62, 4))
    image.fill("#4b2c66", (x-30, y-15, 60, 12))
    image.fill("#66417f", (x-30, y-16, 60, 2))
    for k in range(6):                               # Six characters, then the crest.
        u = x-17+k*7
        for dx, dy, w, h in (((0, 0, 5, 1), (2, 0, 1, 6), (0, 3, 5, 1)), ((0, 0, 1, 6), (0, 2, 5, 1), (4, 0, 1, 6)),
                             ((0, 0, 5, 1), (0, 5, 5, 1), (1, 0, 1, 6), (3, 2, 1, 3)))[k % 3]:
            image.fill("#e9e3ee", (u+dx, y-12+dy, w, h))
    pygame.draw.circle(image, "#e9e3ee", (x-24, y-9), 3)
    pygame.draw.circle(image, "#4b2c66", (x-24, y-9), 1)
    for u in range(x-31, x+31, 3):
        image.fill(HEDGE[1], (u, y-2-rng.randint(0, 1), 3, 4))
        image.fill(rng.choice(HEDGE[2:]), (u, y-3, 2, 1))


def _leaf_sculpture(image, x, y, rng):
    """葉子: two great ovals of rusty mesh that lean apart on the lawn."""
    pygame.draw.ellipse(image, SHADOW, (x-22, y-7, 50, 11))
    for side, cx in ((-1, x-11), (1, x+11)):
        lean = math.radians(9*side)
        cy = y-27
        for v in range(-27, 28):
            for u in range(-13, 14):
                if (u/13)**2+(v/27)**2 > 1:
                    continue
                px, py = round(cx+u*math.cos(lean)-v*math.sin(lean)), round(cy+u*math.sin(lean)+v*math.cos(lean))
                rim = (u/13)**2+(v/27)**2 > .82
                weave = (u*2+v) % 7 == 0 or (u-v*2) % 9 == 0 or rng.random() < .22
                shade = "#6a4038" if rim else "#7d5149" if v > 6 else "#6d5a66"
                if rim or weave:
                    image.fill(shade if u*side < 5 else "#8f655a", (px, py, 1, 1))
                elif not image.get_at((px, py)).a:
                    image.set_at((px, py), (92, 74, 82, 95))
    image.fill("#4d302b", (x-3, y-4, 7, 4))


def _go_stele(image, x, y, rng):
    """A timber panel of 奕園 with its famous game in a black disc, on granite."""
    pygame.draw.ellipse(image, SHADOW, (x-8, y-3, 20, 6))
    pygame.draw.polygon(image, "#b9b8b3", [(x-8, y), (x+7, y), (x+4, y-5), (x-5, y-5)])
    pygame.draw.polygon(image, "#dddcd6", [(x-8, y), (x-1, y), (x-2, y-5), (x-5, y-5)])
    image.fill("#3e4245", (x-5, y-9, 11, 5))
    image.fill("#8b5a3c", (x-5, y-26, 11, 17))
    image.fill("#a9724e", (x-5, y-26, 3, 17))
    image.fill("#c08a63", (x-5, y-26, 11, 1))
    pygame.draw.circle(image, "#1e2022", (x-1, y-21), 3)
    image.fill("#dfe3e2", (x-2, y-22, 2, 1))
    image.fill("#dfe3e2", (x-1, y-20, 1, 1))
    for row in range(y-24, y-11, 4):
        image.fill("#2c2320", (x+3, row, 2, 3))


def _garden_stone(image, x, y, rng):
    """The pink granite marker and the ribbed ball where the walk of 奕園 begins."""
    pygame.draw.ellipse(image, SHADOW, (x-14, y-3, 32, 7))
    pygame.draw.polygon(image, "#b57f74", [(x-14, y), (x+3, y), (x-1, y-15), (x-8, y-15)])
    pygame.draw.polygon(image, "#d3a093", [(x-14, y), (x-5, y), (x-5, y-15), (x-8, y-15)])
    image.fill("#5b3a36", (x-7, y-11, 3, 3))
    image.fill("#5b3a36", (x-7, y-6, 3, 3))
    pygame.draw.circle(image, "#4a4c4e", (x+9, y-6), 7)
    for k in (-4, -1, 2, 5):
        pygame.draw.line(image, "#8d9092", (x+9+k, y-6-round(math.sqrt(max(0, 44-k*k)))), (x+7+k, y-1), 1)


def _yellow_board(image, x, y, rng):
    """荷塘 written on a yellow board below a dark rail."""
    pygame.draw.ellipse(image, SHADOW, (x-11, y-2, 25, 5))
    for u in (x-10, x+9):
        image.fill("#33322f", (u, y-17, 2, 18))
    image.fill("#e2a53a", (x-9, y-16, 18, 9))
    image.fill("#f0bd58", (x-9, y-16, 18, 1))
    for u in (x-5, x+2):
        image.fill("#4d3a22", (u, y-14, 4, 1))
        image.fill("#4d3a22", (u+1, y-15, 1, 4))
    image.fill("#8a6a2c", (x-7, y-9, 14, 1))
    image.fill("#2b2a28", (x-11, y-18, 23, 2))


def _trail_map(image, x, y, rng):
    """The tall green plan of the paths round 相思湖."""
    pygame.draw.ellipse(image, SHADOW, (x-8, y-2, 20, 5))
    image.fill("#a5a298", (x-7, y-3, 15, 4))
    image.fill("#2d7a45", (x-6, y-29, 13, 27))
    image.fill("#43975c", (x-6, y-29, 3, 27))
    image.fill("#b8c95e", (x-3, y-24, 8, 15))
    for u, v in ((-1, 3), (1, 5), (0, 7), (2, 9), (1, 11)):
        image.fill("#5d8a4b", (x+u, y-24+v, 2, 2))
    image.fill("#e9efe0", (x-3, y-27, 8, 1))


def _street_lamp(image, x, y, rng):
    """A tall grey lamp whose arm bends over the road."""
    pygame.draw.ellipse(image, SHADOW, (x-4, y-2, 10, 4))
    image.fill("#a9a9a4", (x-3, y-5, 6, 6))
    image.fill("#c3c3bd", (x-3, y-5, 2, 6))
    image.fill("#7f8588", (x-1, y-50, 2, 46))
    image.fill("#a9afb1", (x-1, y-50, 1, 44))
    pygame.draw.lines(image, "#8b9194", False, [(x, y-50), (x+3, y-55), (x+9, y-57)], 2)
    image.fill("#5f6568", (x+8, y-58, 7, 3))
    image.fill("#f2ecd2", (x+9, y-55, 5, 1))


def _folded_pavilion(image, x, y, rng):
    """The white, sharply folded roof over the benches in 梅園."""
    pygame.draw.polygon(image, SHADOW, [(x-22, y-5), (x+2, y+2), (x+26, y-6), (x+2, y-13)])
    pygame.draw.polygon(image, "#a9a79e", [(x-19, y-6), (x, y), (x+19, y-6), (x, y-12)])
    for u, foot in ((x-15, y-6), (x-1, y-1), (x+13, y-6)):
        image.fill("#c9c7be", (u, foot-15, 3, 15))
        image.fill("#ecebe3", (u, foot-15, 1, 15))
    image.fill("#8b6b50", (x-8, y-6, 16, 2))
    pygame.draw.polygon(image, "#d9d7cd", [(x-26, y-21), (x+1, y-12), (x+1, y-31)])
    pygame.draw.polygon(image, "#f4f2ea", [(x-26, y-21), (x+1, y-31), (x-3, y-24)])
    pygame.draw.polygon(image, "#c2bfb4", [(x+26, y-25), (x+1, y-12), (x+1, y-31)])
    pygame.draw.polygon(image, "#e6e4da", [(x+26, y-25), (x+1, y-31), (x+5, y-23)])
    pygame.draw.lines(image, "#9d9a8f", False, [(x-26, y-21), (x+1, y-12), (x+26, y-25)])


def _stone_pillar(image, x, y, rng):
    """A square gatepost of grey washed stone."""
    pygame.draw.ellipse(image, SHADOW, (x-5, y-2, 14, 5))
    image.fill("#85837c", (x-4, y-22, 9, 23))
    image.fill("#a19f97", (x-4, y-22, 5, 23))
    for _ in range(34):
        image.fill(rng.choice(("#76746d", "#b2b0a7", "#93918a")), (x-4+rng.randrange(9), y-21+rng.randrange(21), 1, 1))
    image.fill("#bcbab0", (x-4, y-23, 9, 2))


def _concrete_bench(image, x, y, rng):
    """A low concrete bench on two feet."""
    image.fill(SHADOW, (x-11, y-1, 25, 3))
    for u in (x-9, x+6):
        image.fill("#8d8a80", (u, y-5, 4, 6))
    image.fill("#a5a298", (x-12, y-7, 24, 3))
    image.fill("#c8c5ba", (x-12, y-8, 24, 2))


def _shrine(image, x, y, rng):
    """The little red-roofed shrine of the earth god among the trees."""
    image.fill(SHADOW, (x-13, y-3, 30, 6))
    image.fill("#a39f94", (x-13, y-3, 26, 4))
    image.fill("#c6543f", (x-9, y-15, 18, 12))
    image.fill("#dfd5bf", (x-9, y-15, 3, 12))
    image.fill("#dfd5bf", (x+6, y-15, 3, 12))
    image.fill("#3a221d", (x-4, y-12, 8, 9))
    image.fill("#e8b04a", (x-1, y-9, 2, 4))
    pygame.draw.polygon(image, "#9c3a30", [(x-15, y-15), (x+15, y-15), (x+9, y-23), (x-9, y-23)])
    for u in range(x-11, x+12, 3):
        pygame.draw.line(image, "#bf5a45", (u, y-16), (x+(u-x)*.7, y-22))
    pygame.draw.lines(image, "#d98a4c", False, [(x-16, y-17), (x-13, y-15), (x+13, y-15), (x+16, y-17)])
    pygame.draw.lines(image, "#d98a4c", False, [(x-11, y-26), (x-8, y-23), (x+8, y-23), (x+11, y-26)], 2)


OBJECTS = {
    "南門警衛亭": (42, 46, _south_booth),
    "南門校名牆": (70, 24, _name_wall),
    "葉子雕塑": (64, 68, _leaf_sculpture),
    "棋譜碑": (24, 34, _go_stele),
    "奕園石標": (38, 24, _garden_stone),
    "荷塘告示牌": (30, 26, _yellow_board),
    "湖區路線圖": (26, 38, _trail_map),
    "高桿路燈": (34, 66, _street_lamp),
    "梅園涼亭": (58, 40, _folded_pavilion),
    "石門柱": (18, 32, _stone_pillar),
    "水泥長椅": (30, 16, _concrete_bench),
    "土地公廟": (36, 34, _shrine),
    "短柱燈": (12, 16, _bollard_lamp),
    "反射鏡": (18, 38, _mirror),
    "配電箱": (20, 20, _cabinet),
    "棟別圖牌": (28, 32, _map_board),
    "烤肉亭": (52, 48, _barbecue),
    "榕樹下木柵屋": (38, 34, _slat_hut),
    "彩色雕塑": (38, 24, _folded_colours),
    "復古路燈": (16, 48, _lamp("#2b2d2e", "#e9d9a4")),
    "紫紅路燈": (16, 48, _lamp("#7c3a55", "#efe3c2")),
    "黃色防撞桿": (12, 18, _yellow_post),
    "石桌椅": (34, 26, _stone_table),
    "二校門模型": (48, 40, _gate_model),
    "玻璃梯廳": (30, 34, _glass_booth),
    "橘色雕塑": (34, 36, _sculpture),
    "消防標示": (16, 34, _fire_sign),
    "矮柱": (12, 14, _bollard),
    "旗桿": (30, 84, _flagpole),
    "校名立柱": (36, 60, _name_pillar),
    "大門警衛亭": (46, 64, _booth),
    "柵欄機": (24, 48, _barrier),
    "竹屋瞭望台": (34, 64, _watchtower),
    "竹屋小屋": (40, 34, _garden_hut),
    "化工館馬賽克圓盤": (48, 62, _mosaic_drum),
    **stadium_art.OBJECTS,
}


# -- Rows of vehicles -------------------------------------------------------

PAINTS = ("#3c4247", "#8d3f3f", "#4c6a8c", "#d0d0c8", "#5e6266", "#2d3135", "#7d8a55")


def _scooter(image, x, y, rng):
    """A parked scooter seen from its tail, five pixels wide."""
    paint = rng.choice(PAINTS)
    image.fill("#1f2224", (x-1, y-3, 2, 4))
    image.fill(paint, (x-2, y-7, 4, 5))
    image.fill(tone(paint, 1.3), (x-2, y-7, 1, 4))
    image.fill("#23272a", (x-2, y-9, 4, 2))
    image.fill("#b04545", (x-1, y-4, 2, 1))
    image.fill("#54595c", (x-3, y-10, 6, 1))


def _shed(shape):
    """Scooters under an olive barrel vault on cream posts, along the stroke."""
    a, b = (pygame.Vector2(p)*ART_SCALE for p in (shape.lines[0][0][0], shape.lines[0][0][-1]))
    if a.y > b.y:
        a, b = b, a
    rng = Random(seed_for(shape.id))
    half, eave, crown = 9, 12, 5
    rows = round(b.y-a.y)
    if rows < 8 or abs(b.x-a.x) > rows*.5:           # Only sheds that run up the screen are known.
        return []
    lift = [eave+round(crown*math.sqrt(1-(x/(half+.5))**2)) for x in range(-half, half+1)]
    props = []
    slab = 3
    for start in range(0, rows, slab):
        # Each slice sorts at its own ground row, like the roofs of the buildings.
        stop = min(rows, start+slab)
        last = stop == rows
        image = pygame.Surface((half*2+5, slab+eave+crown+3), pygame.SRCALPHA)
        middle = round(a.x+(b.x-a.x)*start/rows)
        base = image.get_height()-1
        if last:                                     # The open end shows what stands inside.
            image.fill((24, 28, 26, 150), (2, base-eave-1, half*2+1, eave+1))
            for x in (6, 12, 18):
                _scooter(image, x, base, rng)
            image.fill(FRAME, (2, base-eave, 2, eave+1))
            image.fill(FRAME, (half*2+1, base-eave, 2, eave+1))
        for k, x in enumerate(range(2, half*2+3)):
            t = (k-half)/half
            band = any((start+j) % 16 == 0 for j in range(stop-start)) or last and stop-start < 2
            color = FRAME if band else tone(OLIVE, 1.16-.34*(t+.35)**2-.16*max(0, t))
            top = base-lift[k]-(stop-start)+1
            image.fill(color, (x, top, 1, stop-start+1))
            if last:
                image.fill(FRAME, (x, base-lift[k]+1, 1, 2))
        if not last and start % 16 < slab:           # A post on the side that faces the lane.
            image.fill(FRAME, (half*2+2, base-eave+1, 1, eave))
        foot = a.y+stop
        rect = image.get_rect(topleft=(middle-half-2, round(foot)-base))
        props.append(Prop(image, rect, foot/ART_SCALE, "street", ("street", shape.id)))
    return props


def _youbike(shape):
    """Docks with yellow and white bicycles, and the station's sign."""
    a, b = (pygame.Vector2(p)*ART_SCALE for p in (shape.lines[0][0][0], shape.lines[0][0][-1]))
    if a.x > b.x:
        a, b = b, a
    rng = Random(seed_for(shape.id))
    props = []
    count = max(2, round(a.distance_to(b)/7))
    for k in range(count):
        p = a.lerp(b, (k+.5)/count)
        image = pygame.Surface((12, 22), pygame.SRCALPHA)
        x, y = 6, 19
        image.fill("#6e7473", (x-2, y-5, 2, 6))
        image.fill("#d8dad5", (x-2, y-6, 2, 2))
        if rng.random() < .75:
            image.fill("#24282a", (x+1, y-5, 2, 7))
            image.fill("#24282a", (x+1, y-16, 2, 5))
            image.fill("#efeee6", (x, y-12, 4, 8))
            image.fill("#e8b93b", (x, y-12, 1, 8))
            image.fill("#e8b93b", (x+3, y-7, 1, 3))
            image.fill("#3d4244", (x-1, y-14, 6, 1))
            image.fill("#2b2f31", (x, y-6, 3, 1))
        rect = image.get_rect(topleft=(round(p.x)-x, round(p.y)-y))
        props.append(Prop(image, rect, p.y/ART_SCALE, "street", ("street", shape.id, k)))
    sign = pygame.Surface((14, 40), pygame.SRCALPHA)
    sign.fill("#7c8281", (4, 8, 6, 30))
    sign.fill("#e8b93b", (2, 2, 10, 13))
    sign.fill("#f8f5e8", (3, 9, 8, 5))
    sign.fill("#3e4345", (5, 4, 4, 1))
    sign.fill("#3e4345", (4, 6, 2, 2))
    sign.fill("#3e4345", (8, 6, 2, 2))
    sign.fill("#9ba09d", (4, 16, 1, 22))
    rect = sign.get_rect(topleft=(round(a.x)-13, round(a.y)-37))
    props.append(Prop(sign, rect, a.y/ART_SCALE, "street", ("street", shape.id, "sign")))
    return props


def _bicycles(shape):
    """A rack of parked bicycles seen from behind, one every three pixels or so."""
    a, b = (pygame.Vector2(p)*ART_SCALE for p in (shape.lines[0][0][0], shape.lines[0][0][-1]))
    rng = Random(seed_for(shape.id))
    count = max(2, round(a.distance_to(b)/6))
    props = []
    for k in range(count):
        p = a.lerp(b, (k+.5)/count)
        image = pygame.Surface((10, 18), pygame.SRCALPHA)
        x, y = 5, 15
        image.fill("#9da09d", (x-3, y-6, 1, 7))
        image.fill("#9da09d", (x+3, y-6, 1, 7))
        image.fill("#b9bcb8", (x-3, y-7, 7, 1))
        if rng.random() < .8:
            paint = rng.choice(("#4d6f92", "#a14743", "#d3d0c4", "#4f7a58", "#3a3d40", "#c79b3e"))
            image.fill("#24282a", (x, y-5, 1, 6))
            image.fill("#24282a", (x, y-13, 1, 4))
            image.fill(paint, (x, y-10, 1, 6))
            image.fill(tone(paint, 1.2), (x-1, y-8, 1, 3))
            image.fill("#2c2f31", (x-1, y-11, 3, 1))
            image.fill("#6b6f70", (x-2, y-13, 5, 1))
        rect = image.get_rect(topleft=(round(p.x)-x, round(p.y)-y))
        props.append(Prop(image, rect, p.y/ART_SCALE, "street", ("street", shape.id, k)))
    return props


ROWS = {"機車棚": _shed, "YouBike 站": _youbike, "腳踏車架": _bicycles, **stadium_art.LONG,
        **dict.fromkeys(traffic_light_art.POSTS, traffic_light_art.signal_post)}
NAMES = frozenset(SECTIONS) | frozenset(OBJECTS) | frozenset(ROWS)


def street_props(shape):
    """Artwork for a named barrier; [] leaves any other one to the wooden fence."""
    if not shape.lines:
        return []
    if shape.name in SECTIONS:
        return fence_props(shape, SECTIONS[shape.name])
    if shape.name in OBJECTS:
        return [_stand(shape, *OBJECTS[shape.name])]
    if shape.name in ROWS:
        return ROWS[shape.name](shape)
    return []
