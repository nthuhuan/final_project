"""President Mei Yiqi's tomb, looking up the avenue towards the inscribed wall.

Chang Chang-hua's 1962 design is all straight lines: a white panel floating
on a dark plinth, two lower wing walls parallel to the avenue, and a marble
slab above a sunken pit, reached over paving stones set in grass.

https://nchdb.boch.gov.tw/city/HCCG/assets/overview/commemorativeBuilding/20211207000002
https://attractions.site.nthu.edu.tw/p/406-1515-186932,r11.php?Lang=zh-tw
https://commons.wikimedia.org/wiki/Category:Tomb_of_Mei_Yiqi
"""
from functools import lru_cache
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .vegetation_art import make_texture

# The plan is authored in art pixels, u along the wall and v from the hill
# towards the avenue, then follows the rotation of the SVG rectangle.
PLAN = (358, 293)
AXIS = 186  # The avenue meets the rectangle slightly east of its middle.

WALL_V = 64
WALL_HALF = 86
WALL_HEIGHT = 50
PLINTH = 8
WING_U = 100        # Distance of each wing wall from the axis.
WING_HEIGHT = 24
WING_FRONT = 172
RETURN_LENGTH = 40
PIT = (AXIS-57, 91, AXIS+57, 161)
SLAB = (AXIS-32, 99, AXIS+32, 146)
SLAB_LIFT = 8
PLAZA_FRONT = 262
STEPS_HALF = 34

WHITE = "#ebe7da"
LIGHT = "#fff8e6"
GOLD = "#e2b34a"

# The inscription runs right to left, so the panel reads 育作昭勳 from the left.
_LETTERS = {
    "育": (0x020, 0x7ff, 0x088, 0x1fc, 0x002, 0x3fe, 0x202, 0x3fe, 0x202, 0x3fe, 0x202, 0x20c),
    "作": (0x120, 0x120, 0x27f, 0x250, 0x690, 0x21e, 0x210, 0x210, 0x21e, 0x210, 0x210, 0x210),
    "昭": (0x03f, 0x791, 0x491, 0x4a1, 0x4a6, 0x780, 0x4bf, 0x4a1, 0x4a1, 0x7a1, 0x4bf, 0x021),
    "勳": (0x3c4, 0x084, 0x7f4, 0x2af, 0x3e5, 0x085, 0x3e5, 0x085, 0x7f5, 0x005, 0x555, 0x55b),
}


class _Plan:
    """Map plan art pixels onto the local image of the authored rectangle."""

    def __init__(self, frame):
        self.frame = frame

    def __call__(self, u, v, lift=0):
        point = self.frame(u/PLAN[0], v/PLAN[1])
        return pygame.Vector2(point.x, point.y-lift)

    def box(self, u0, v0, u1, v1, lift=0):
        return [self(u, v, lift) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]

    def face(self, u0, u1, v, height, lift=0):
        """A wall facing the avenue, standing on the line at v."""
        return [self(u0, v, lift+height), self(u1, v, lift+height), self(u1, v, lift), self(u0, v, lift)]


def _speckle(image, polygon, rng, density, colors, sizes=(1, 1, 2)):
    """Scatter grain inside a polygon without smoothing its edges."""
    xs, ys = [p[0] for p in polygon], [p[1] for p in polygon]
    box = pygame.Rect(math.floor(min(xs)), math.floor(min(ys)),
                      math.ceil(max(xs))-math.floor(min(xs))+1,
                      math.ceil(max(ys))-math.floor(min(ys))+1)
    stencil = pygame.Surface(box.size, pygame.SRCALPHA)
    pygame.draw.polygon(stencil, "white", [pygame.Vector2(p)-box.topleft for p in polygon])
    layer = pygame.Surface(box.size, pygame.SRCALPHA)
    for _ in range(round(box.w*box.h*density)):
        layer.fill(rng.choice(colors), (rng.randrange(box.w), rng.randrange(box.h), rng.choice(sizes), 1))
    layer.blit(stencil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(layer, box)


def _shadow(image, points, alpha):
    layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(layer, (33, 42, 34, alpha), points)
    image.blit(layer, (0, 0))


def _litter(image, plan, rng):
    """Russet needles gather under the two juniper banks."""
    for left, right in ((AXIS-WING_U-64, AXIS-WING_U-3), (AXIS+WING_U+5, AXIS+WING_U+58)):
        for _ in range(150):
            u, v = rng.uniform(left, right), rng.uniform(22, WING_FRONT+12)
            x, y = plan(u, v)
            for _ in range(rng.randint(8, 22)):
                image.fill(rng.choice(("#8d7a55", "#9c875e", "#7d6d4d", "#a9936a", "#87895a")),
                           (round(x+rng.gauss(0, 5)), round(y+rng.gauss(0, 3)), rng.choice((1, 2, 3)), 1))


def _paving(image, plan, rng):
    """Dark aggregate slabs whose joints are wide enough for turf."""
    joints = "#889a5b"
    front = plan.box(22, WING_FRONT+4, 350, PLAZA_FRONT)
    court = plan.box(AXIS-WING_U, WALL_V, AXIS+WING_U, WING_FRONT+5)
    for area in (court, front):
        pygame.draw.polygon(image, joints, area)
    for area in (court, front):
        _speckle(image, area, rng, .30, ("#77894f", "#93a565", "#a3b171", "#7f9156", "#99a168"), (1, 2, 3))
    # Break the two outer edges up, so the court grows out of the lawn.
    for u in (22, 350):
        for _ in range(130):
            x, y = plan(u+rng.gauss(0, 4), rng.uniform(WING_FRONT+4, PLAZA_FRONT))
            image.fill(rng.choice(("#95a171", joints, "#a5b47c", "#819362")),
                       (round(x), round(y), rng.choice((2, 3, 4)), rng.choice((1, 2))))
    stones = []
    for row in range(6):
        bottom = PLAZA_FRONT-2-row*17
        for column in range(-7, 7):
            left = AXIS+column*26+2
            edge = (24, 350) if row < 5 else (AXIS-WING_U+2, AXIS+WING_U-2)
            if edge[0] <= left and left+22 <= edge[1]:
                stones.append((left, bottom-13, left+22, bottom))
    # Single slabs continue beside the planting beds towards the hill steps.
    for side in (-1, 1):
        for row in range(5):
            bottom = PIT[3]-4-row*18
            stones.append((AXIS+side*91-7, bottom-13, AXIS+side*91+6, bottom))
    for left, top, right, bottom in stones:
        base = rng.choice(("#8b8880", "#918e85", "#85837c", "#97938a", "#8d8b85"))
        stone = plan.box(left, top, right, bottom)
        pygame.draw.polygon(image, base, stone)
        _speckle(image, stone, rng, .20, ("#9f9c91", "#7a7872", "#a8a497", "#706f6a"))
        pygame.draw.line(image, "#aba89b", stone[0], stone[1])
        pygame.draw.line(image, "#615f59", stone[3], stone[2])
        pygame.draw.line(image, "#75736c", stone[1], stone[2])
        # Turf creeps over the worn edges and rounds off the corners.
        for corner in stone:
            if rng.random() < .75:
                image.fill(joints, (round(corner.x)-1, round(corner.y)-1, 2, 2))
        for _ in range(5):
            edge = rng.randrange(4)
            point = stone[edge].lerp(stone[(edge+1) % 4], rng.random())
            image.fill(rng.choice(("#8ea35d", "#7d8f55")),
                       (round(point.x)-1, round(point.y)-1, rng.choice((2, 3)), rng.choice((1, 2))))


def _planting_beds(image, plan, rng):
    """Bare, needle-strewn soil under the shrubs around the pit."""
    u0, v0, u1, v1 = PIT
    for left, top, right, bottom in ((u0-28, v0-4, u0, v1), (u1, v0-4, u1+28, v1), (u0-26, 70, u1+26, v0)):
        for _ in range(70):
            x, y = plan(rng.uniform(left+4, right-2), rng.uniform(top+3, bottom-3))
            for _ in range(12):
                image.fill(rng.choice(("#7f7150", "#8f7f59", "#6f6548", "#9a8a61", "#7c8650")),
                           (round(x+rng.gauss(0, 3)), round(y+rng.gauss(0, 1.6)), rng.choice((1, 2, 3)), 1))


def _front_steps(image, plan, rng):
    """A low retaining edge and the broad flight down to the avenue."""
    for u0, u1 in ((20, AXIS-STEPS_HALF), (AXIS+STEPS_HALF, 352)):
        pygame.draw.polygon(image, "#6c6e68", plan.box(u0, PLAZA_FRONT+3, u1, PLAZA_FRONT+11))
        _speckle(image, plan.box(u0, PLAZA_FRONT+3, u1, PLAZA_FRONT+11), rng, .22,
                 ("#5c5f5a", "#7d7e75", "#888779"))
        pygame.draw.polygon(image, "#b6b3a4", plan.box(u0, PLAZA_FRONT, u1, PLAZA_FRONT+3))
        pygame.draw.line(image, "#cfcab8", plan(u0, PLAZA_FRONT), plan(u1, PLAZA_FRONT))
        _shadow(image, plan.box(u0, PLAZA_FRONT+11, u1, PLAZA_FRONT+14), 70)
        for u in range(u0+24, u1-8, 24):
            pygame.draw.line(image, "#565954", plan(u, PLAZA_FRONT), plan(u, PLAZA_FRONT+11))
    depth = (PLAN[1]-PLAZA_FRONT)/5
    left, right = AXIS-STEPS_HALF, AXIS+STEPS_HALF
    for index in range(5):
        v = PLAZA_FRONT+index*depth
        tread = plan.box(left, v, right, v+depth+1)
        pygame.draw.polygon(image, ("#b2afa1", "#aaa89b")[index % 2], tread)
        _speckle(image, tread, rng, .12, ("#9d9b8f", "#bfbbab", "#8b8c81"))
        pygame.draw.line(image, "#cdc9b8", plan(left, v), plan(right, v))
        pygame.draw.polygon(image, "#70736c", plan.box(left, v+depth-2, right, v+depth))
    for u in (left, right-3):
        pygame.draw.polygon(image, "#c2beae", plan.box(u, PLAZA_FRONT, u+3, PLAN[1]))
        pygame.draw.line(image, "#7a7c74", plan(u+3, PLAZA_FRONT), plan(u+3, PLAN[1]))


def _hill_steps(image, plan, rng):
    """The narrow flights squeezed between the panel and each wing wall."""
    for u0, u1 in ((AXIS-WING_U+1, AXIS-WALL_HALF-1), (AXIS+WALL_HALF+1, AXIS+WING_U-1)):
        for index in range(7):
            v = WALL_V+2-index*5
            pygame.draw.polygon(image, "#a3a295", plan.box(u0, v-5, u1, v))
            pygame.draw.polygon(image, "#5f635f", plan.box(u0, v-2, u1, v))
            pygame.draw.line(image, "#bdb9a9", plan(u0, v-5), plan(u1, v-5))
        _speckle(image, plan.box(u0, WALL_V-33, u1, WALL_V+2), rng, .08, ("#7f8174", "#75855a"))


def _pit(image, plan, rng):
    """The sunken grave pit, its coping, and the marble slab set over it."""
    u0, v0, u1, v1 = PIT
    _shadow(image, plan.box(u0-2, v0+2, u1+2, v1+6), 60)
    pygame.draw.polygon(image, "#8d8c81", plan.box(u0, v0+3, u1, v1+3))
    pygame.draw.polygon(image, "#c6c1b2", plan.box(u0, v0, u1, v1))
    _speckle(image, plan.box(u0, v0, u1, v1), rng, .10, ("#b4b0a2", "#d5d0bf", "#a5a397"))
    hole = plan.box(u0+6, v0+5, u1-6, v1-6)
    pygame.draw.lines(image, "#e2dcc9", True, plan.box(u0, v0, u1, v1-1))
    # Looking down from the avenue reveals the far wall, the west wall and a
    # strip of the floor. Everything stays clipped to the opening itself.
    well = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(well, "#3c4342", hole)
    far = [plan(u0+6, v0+5), plan(u1-6, v0+5), plan(u1-6, v0+5, -13), plan(u0+6, v0+5, -13)]
    west = [plan(u0+6, v0+5), plan(u0+6, v1-6), plan(u0+6, v1-6, -13), plan(u0+6, v0+5, -13)]
    pygame.draw.polygon(well, "#6f736d", far)
    pygame.draw.polygon(well, "#858880", west)
    for lift, color in ((-1, "#565b58"), (-13, "#2f3736")):
        pygame.draw.line(well, color, plan(u0+6, v0+5, lift), plan(u1-6, v0+5, lift))
    for u in range(u0+20, u1-6, 14):
        pygame.draw.line(well, "#5b605c", plan(u, v0+5), plan(u, v0+5, -13))
    _speckle(well, hole, rng, .07, ("#4c5450", "#5d6254", "#333a39", "#6d6a50"))
    stencil = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(stencil, "white", hole)
    well.blit(stencil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(well, (0, 0))

    left, top, right, bottom = SLAB
    _shadow(image, plan.box(left+4, bottom-2, right+5, bottom+8), 90)
    # A recessed base keeps the thin marble plate floating above the pit.
    pygame.draw.polygon(image, "#61665f", plan.face(left+4, right-4, bottom-2, SLAB_LIFT+3, -3))
    pygame.draw.polygon(image, "#2b3231", plan.face(left+4, right-4, bottom-2, 2, SLAB_LIFT-4))
    side = [plan(right, top, SLAB_LIFT), plan(right, bottom, SLAB_LIFT),
            plan(right, bottom, SLAB_LIFT-3), plan(right, top, SLAB_LIFT-3)]
    pygame.draw.polygon(image, "#465a51", side)
    third = (right-left)/3
    for index, color in enumerate(("#36504a", "#a3966f", "#3d5c54")):
        pygame.draw.polygon(image, color, plan.face(left+index*third, left+(index+1)*third,
                                                    bottom, 3, SLAB_LIFT-3))
    for row in range(3):
        for column in range(3):
            u, v = left+column*third, top+row*(bottom-top)/3
            stone = plan.box(u, v, u+third, v+(bottom-top)/3, SLAB_LIFT)
            pygame.draw.polygon(image, rng.choice(("#b2bab0", "#a9b4aa", "#b9bcae")), stone)
            _speckle(image, stone, rng, .16, ("#9eaba1", "#c5c8b9", "#93a69d", "#bcb7a2"), (1, 2, 3, 4))
            # Slanting green veins continue irregularly across the marble.
            for _ in range(2):
                x = rng.uniform(u+3, u+third-8)
                y = rng.uniform(v+4, v+(bottom-top)/3-3)
                vein = [plan(x+i*3, y-i*rng.uniform(.4, 1.6), SLAB_LIFT) for i in range(3)]
                pygame.draw.lines(image, "#8ba096", False, vein)
    for index in (1, 2):
        u, v = left+index*third, top+index*(bottom-top)/3
        pygame.draw.line(image, "#78867e", plan(u, top, SLAB_LIFT), plan(u, bottom-1, SLAB_LIFT))
        pygame.draw.line(image, "#78867e", plan(left, v, SLAB_LIFT), plan(right, v, SLAB_LIFT))
    pygame.draw.line(image, "#dfe1d0", plan(left, top, SLAB_LIFT), plan(right, top, SLAB_LIFT))
    pygame.draw.line(image, "#d2d6c6", plan(left, top, SLAB_LIFT), plan(left, bottom-1, SLAB_LIFT))
    # Engraved gold: one row of large characters on the axis, smaller columns
    # beside it, and the brass studs on the outer stones.
    for v in range(top+5, bottom-4, 6):
        x, y = map(round, plan(AXIS, v, SLAB_LIFT))
        for dy, row in enumerate(rng.choice(((2, 7, 2, 5), (7, 2, 7, 2), (5, 7, 2, 7), (7, 5, 7, 4)))):
            for dx in range(3):
                if row & (4 >> dx):
                    image.set_at((x+dx-1, y+dy-2), pygame.Color("#c99a35" if dy % 2 else "#e2b955"))
    for u in (AXIS-15, AXIS-12, AXIS+13, AXIS+16):
        for v in range(top+6, bottom-13, 3):
            x, y = plan(u, v, SLAB_LIFT)
            image.set_at((round(x), round(y)), pygame.Color("#c3a45c"))
    for u in (left+8, right-9):
        for v in (top+8, top+24, bottom-8):
            x, y = plan(u, v, SLAB_LIFT)
            image.fill("#a88b5f", (round(x), round(y), 2, 2))


def _flower_bed(image, plan, rng):
    """A turf planter closes the pit; visitors leave white flowers there."""
    u0, v0, u1, v1 = AXIS-42, PIT[3]+3, AXIS+42, PIT[3]+14
    pygame.draw.polygon(image, "#86867b", plan.box(u0, v0+2, u1, v1+3))
    pygame.draw.polygon(image, "#cfcaba", plan.box(u0, v0, u1, v1))
    bed = plan.box(u0+3, v0+2, u1-3, v1-3)
    pygame.draw.polygon(image, "#6f8449", bed)
    _speckle(image, bed, rng, .40, ("#8fa75c", "#5f7541", "#a6b76a"), (1, 2))
    x, y = map(round, plan(AXIS, v0+6))
    pygame.draw.polygon(image, "#5d7a4d", [(x-5, y+4), (x+1, y-1), (x+6, y+4), (x+1, y+6)])
    for dx, dy in ((-5, -1), (-2, -3), (1, -4), (4, -2), (0, 0), (-3, 1), (3, 1)):
        image.fill("#d5cfc4", (x+dx, y+dy+1, 3, 2))
        image.fill("#fffaf0", (x+dx, y+dy, 2, 2))


def mei_ground(shape, frame):
    """Paint every flat or sunken surface, matching the surrounding lawn."""
    plan = _Plan(frame)
    rng = Random(seed_for((shape.id, "mei-ground")))
    image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), pygame.SRCALPHA)
    # Use the campus-wide turf grid so no border betrays the source rectangle.
    turf = make_texture("lawn")
    width, height = turf.get_size()
    for y in range(-(shape.bounds.y*ART_SCALE) % height-height, image.get_height(), height):
        for x in range(-(shape.bounds.x*ART_SCALE) % width-width, image.get_width(), width):
            image.blit(turf, (x, y))
    _litter(image, plan, rng)
    _paving(image, plan, rng)
    _front_steps(image, plan, rng)
    _hill_steps(image, plan, rng)
    _shadow(image, plan.box(AXIS-WALL_HALF+2, WALL_V-1, AXIS+WALL_HALF+2, WALL_V+5), 80)
    _shadow(image, plan.box(AXIS-WING_U, WALL_V, AXIS-WING_U+4, WING_FRONT+2), 70)
    _planting_beds(image, plan, rng)
    _pit(image, plan, rng)
    _flower_bed(image, plan, rng)
    for u, v, size in _shrub_sites():
        x, y = plan(u, v)
        layer = pygame.Surface((size+10, 9), pygame.SRCALPHA)
        pygame.draw.ellipse(layer, (35, 44, 33, 90), layer.get_rect())
        image.blit(layer, (round(x)-size//2-3, round(y)-5))
    return image


# Raised fixtures -----------------------------------------------------------

def _plaques(width):
    """Centre columns of the four slate plaques on a panel of this width."""
    return [round(width*(.3125+index*.1235)) for index in range(4)]


def _panel(width):
    """The floating white panel with its inscription and dark recessed plinth."""
    wall = pygame.Surface((width, WALL_HEIGHT), pygame.SRCALPHA)
    foot = WALL_HEIGHT-PLINTH
    wall.fill("#676b68", (4, foot, width-8, PLINTH))
    wall.fill("#2f3637", (4, foot, width-8, 2))
    for x in range(4, width-4):
        if (x*7) % 13 < 4:
            wall.fill("#737772", (x, foot+3+x % 3, 2, 1))
    for x in range(20, width-6, 18):
        wall.fill("#555a58", (x, foot+2, 1, PLINTH-2))
    wall.fill(WHITE, (0, 0, width, foot))
    wall.fill("#f6f1e3", (0, 1, width, 3))
    wall.fill("#ddd9cb", (0, foot-5, width, 5))
    wall.fill("#b9bab0", (0, foot-1, width, 1))
    # Rain marks and hairline render joints, quieter than the lettering.
    for index in range(1, 6):
        wall.fill("#dfdbce", (round(width*index/6), 3, 1, foot-4))
    rng = Random(seed_for("mei-panel"))
    for _ in range(width//7):
        x = rng.randrange(1, width-2)
        wall.fill("#ddd9cc", (x, 1, 1, rng.randint(3, 9)))
    for center in _plaques(width):
        plaque = pygame.Rect(center-8, 5, 16, 18)
        wall.fill("#c3c2b6", plaque.move(1, 1))
        wall.fill("#4a5153", plaque)
        wall.fill("#5b6264", plaque.inflate(-2, -2))
        wall.fill("#858b89", (plaque.x, plaque.y, plaque.w, 1))
    # Small stacked plates: dedication at right, signature and red seal at left.
    for center, count in ((round(width*.21), 6), (round(width*.784), 6)):
        for row in range(count):
            y = 5+row*4
            wall.fill("#666c6c", (center-2, y, 4, 3))
            wall.fill("#b5ac8a", (center-1, y+1, 2, 1))
    wall.fill("#a8463a", (round(width*.21)-1, 26, 2, 1))
    # The biographical stele under the four characters.
    stele = pygame.Rect(round(width*.4975)-7, 26, 14, 12)
    wall.fill("#c6c4b8", stele.move(1, 1))
    wall.fill("#5f6669", stele)
    wall.fill("#7f878a", stele.inflate(-2, -2))
    for x in range(stele.x+2, stele.right-2, 2):
        for y in range(stele.y+3, stele.bottom-2, 2):
            wall.fill("#9ba19f" if rng.random() < .6 else "#747c7f", (x, y, 1, 1))
    wall.fill("#a8463a", (stele.centerx, stele.y+1, 1, 1))
    return wall


def _columns(shape, image, origin, foot_at, kind, group, step=6):
    """Cut a projected wall into ground-depth columns that fade as one."""
    props = []
    for x in range(0, image.get_width(), step):
        strip = image.subsurface((x, 0, min(step, image.get_width()-x), image.get_height()))
        bounds = strip.get_bounding_rect()
        if not bounds.w or not bounds.h:
            continue
        rect = bounds.move(origin.x+x+shape.bounds.x*ART_SCALE, origin.y+shape.bounds.y*ART_SCALE)
        depth = shape.bounds.y+foot_at(origin.x+x+strip.get_width()/2)/ART_SCALE
        props.append(Prop(strip.subsurface(bounds).copy(), rect, depth, kind, group))
    return props


def _canvas(points):
    left, top = math.floor(min(p.x for p in points))-2, math.floor(min(p.y for p in points))-2
    right, bottom = math.ceil(max(p.x for p in points))+3, math.ceil(max(p.y for p in points))+3
    return pygame.Surface((right-left, bottom-top), pygame.SRCALPHA), pygame.Rect(left, top, right-left, bottom-top)


def _main_wall(shape, plan):
    a, b = plan(AXIS-WALL_HALF, WALL_V), plan(AXIS+WALL_HALF, WALL_V)
    left, width = round(a.x), round(b.x)-round(a.x)
    slope = (b.y-a.y)/width
    panel = _panel(width)
    thickness = 5
    top = math.floor(min(a.y, b.y))-WALL_HEIGHT-thickness-1
    image = pygame.Surface((width, math.ceil(max(a.y, b.y))-top+1), pygame.SRCALPHA)
    for x in range(width):
        y = round(a.y+slope*(x+.5))-WALL_HEIGHT-top
        # The sunlit upper edge shows the thickness of the panel.
        image.fill("#d9d6c8", (x, y-thickness, 1, 1))
        image.fill(LIGHT, (x, y-thickness+1, 1, thickness))
        image.blit(panel, (x, y), (x, 0, 1, WALL_HEIGHT))
    # Keep each character level on its slanting plaque: shearing the strokes
    # by single pixels would close the narrow gaps between them.
    for center, char in zip(_plaques(width), "育作昭勳"):
        y = round(a.y+slope*center)-WALL_HEIGHT-top+8
        for row, bits in enumerate(_LETTERS[char]):
            for bit in range(11):
                if bits & (1 << (10-bit)):
                    image.set_at((center-5+bit, y+row), pygame.Color("#f4cf6a" if row < 5 else GOLD))
    return _columns(shape, image, pygame.Rect(left, top, 0, 0), lambda x: a.y+slope*(x-a.x),
                    "memorial-wall", ("special-wall", shape.id))


def _wing_wall(shape, plan, side):
    """A wing wall parallel to the axis and its short return at the front."""
    inner = AXIS+side*WING_U
    outer = inner+side*5
    west, east = min(inner, outer), max(inner, outer)
    group = ("special-wall", shape.id, "west" if side < 0 else "east")
    h = WING_HEIGHT
    # The camera sees the east side of both walls: the court side of the
    # west wing and the shaded, planted side of the east wing.
    back, front = plan(east, WALL_V), plan(east, WING_FRONT)
    image, rect = _canvas([back, front, plan(west, WALL_V, h), plan(west, WING_FRONT, h)])

    def local(u, v, lift=0):
        return plan(u, v, lift)-rect.topleft

    color, seam, base = (("#e0dccf", "#cfccbf", "#878b84") if side < 0 else
                         ("#b9beb3", "#a7ada3", "#767d75"))
    pygame.draw.polygon(image, color, [local(east, WALL_V, h), local(east, WING_FRONT, h),
                                       local(east, WING_FRONT), local(east, WALL_V)])
    for v in range(WALL_V+18, WING_FRONT, 18):
        pygame.draw.line(image, seam, local(east, v, h), local(east, v, 3))
    pygame.draw.polygon(image, base, [local(east, WALL_V, 3), local(east, WING_FRONT, 3),
                                      local(east, WING_FRONT), local(east, WALL_V)])
    pygame.draw.polygon(image, LIGHT, [local(west, WALL_V, h), local(east, WALL_V, h),
                                       local(east, WING_FRONT, h), local(west, WING_FRONT, h)])
    pygame.draw.line(image, "#cfcdc0", local(west, WALL_V, h), local(west, WING_FRONT, h))

    def foot(x):
        fraction = (x-front.x)/(back.x-front.x) if abs(back.x-front.x) > .1 else 0
        return front.lerp(back, max(0, min(1, fraction))).y

    props = _columns(shape, image, rect, foot, "memorial-wing", group, 2)

    far = inner+side*RETURN_LENGTH
    u0, u1 = min(inner, far), max(inner, far)
    corner, end = plan(u0, WING_FRONT), plan(u1, WING_FRONT)
    image, rect = _canvas([corner, end, plan(u0, WING_FRONT-5, h), plan(u1, WING_FRONT-5, h)])
    pygame.draw.polygon(image, WHITE, [p-rect.topleft for p in plan.face(u0, u1, WING_FRONT, h)])
    for u in range(round(u0)+14, round(u1), 14):
        pygame.draw.line(image, "#dad6c9", local(u, WING_FRONT, h), local(u, WING_FRONT, 4))
    pygame.draw.polygon(image, "#80847d", [p-rect.topleft for p in plan.face(u0, u1, WING_FRONT, 4)])
    pygame.draw.polygon(image, LIGHT, [p-rect.topleft for p in plan.box(u0, WING_FRONT-5, u1, WING_FRONT, h)])
    pygame.draw.line(image, "#cfcdc0", local(u0, WING_FRONT-5, h), local(u1, WING_FRONT-5, h))
    slope = (end.y-corner.y)/(end.x-corner.x)
    props += _columns(shape, image, rect, lambda x: corner.y+slope*(x-corner.x)+.2, "memorial-wing", group)
    return props


JUNIPER = ("#21372f", "#305240", "#436b4b", "#5d8353", "#7f9d5e", "#a0b270")


@lru_cache(maxsize=64)
def _juniper(variant, width, height, bare=0):
    """A dragon juniper: upswept, twisting tufts over several bent stems.

    ``bare`` lifts the skirt by that many pixels to show more of the stems,
    and loosens the boughs of these older, open-grown trees.
    """
    rng = Random(seed_for(("juniper", variant)))
    image = pygame.Surface((width+6, height+6), pygame.SRCALPHA)
    middle, ground = image.get_width()//2, height+2
    pygame.draw.ellipse(image, (35, 44, 33, 85), (3, ground-3, width, 7))
    stems = ((-2, -5, -7), (0, 1, 0), (2, 4, 8))
    if bare:
        stems = tuple((foot, knee+rng.randint(-2, 2), round(top*rng.uniform(1.1, 1.7))) for foot, knee, top in stems)
    for foot, knee, top in stems:
        points = [(middle+foot, ground), (middle+knee, ground-7-bare//2),
                  (middle+top, ground-height*.36-bare)]
        pygame.draw.lines(image, "#3d3129", False, points, 4)
        pygame.draw.lines(image, "#8a664b", False, [(x-1, y) for x, y in points], 1)
    twist = rng.choice((-1, 1))
    crown = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    tufts = []
    rows = max(5, round(height/9.5))
    for row in range(rows):
        t = row/(rows-1)
        half = (width/2-5)*min(1, .05+1.2*t**.8)*(1 if t < .85 else .8)
        y = 13+t*(height-28-bare)
        count = 1+round(half/5.2)
        if bare and 0 < row:
            half *= rng.uniform(.82, 1.16)
        for index in range(count):
            side = index/(count-1)*2-1 if count > 1 else 0
            tuft = (middle+side*half*rng.uniform(.86, 1.12), y+abs(side)*3+rng.uniform(-2.5, 2.5),
                    rng.uniform(5, 7), side, t)
            if bare and t > .3:
                # Some boughs droop, some reach up, and a few outer ones are gone.
                if abs(side) > .6 and rng.random() < .22:
                    continue
                # Keep every bough, outline included, inside the sprite.
                reach = tuft[2]*1.4+2
                tuft = (max(reach, min(image.get_width()-reach, tuft[0])),
                        tuft[1]+rng.uniform(-5, 5-9*(t > .9)*abs(side)), *tuft[2:])
            tufts.append(tuft)

    def flame(x, y, r, color, side, rise):
        tip = x+side*r*.5+twist*r*.35
        pygame.draw.polygon(crown, color, [(x-r*.75, y+r*.8), (x-r, y), (x-r*.7, y-r*.7), (tip, y-r*rise),
                                           (x+r*.75, y-r*.55), (x+r, y+r*.2), (x+r*.6, y+r*.9)])

    for x, y, r, side, _ in tufts:
        flame(x, y, r+1.2, JUNIPER[0], side, 2.0)
    for x, y, r, side, t in tufts:
        # Light falls from the upper left. Crowns stay bright at the top and
        # sink into shade at the skirt, which keeps crowded trees legible.
        glow = 2.5-1.5*t-1.15*side+rng.uniform(-.45, .45)
        flame(x+.8, y+1.4, r*.95, JUNIPER[0], side, 1.7)
        flame(x, y, r*.92, JUNIPER[1 if glow < 2.2 else 2], side, 1.9)
        if glow > .6:
            flame(x-.8, y-.6, r*.62, JUNIPER[2 if glow < 2.2 else 3], side, 2.3)
        if glow > 1.5:
            flame(x-1.4, y-1.6, r*.36, JUNIPER[3 if glow < 2.6 else 4], side, 2.8)
        if glow > 2.7:
            crown.fill(JUNIPER[5], (round(x-2), round(y-r*.8), 1, 3))
    mask = pygame.mask.from_surface(crown)
    for _ in range(width*height//34):
        x, y = rng.randrange(crown.get_width()), rng.randrange(2, crown.get_height())
        if mask.get_at((x, y)) and mask.get_at((x, y-2)):
            crown.fill(rng.choice(JUNIPER[1:4]), (x, y-2, 1, 2))
    image.blit(crown, (0, 0))
    return image


@lru_cache(maxsize=64)
def _clipped_shrub(variant, width, height):
    """A shrub kept in a round, finely needled dome."""
    rng = Random(seed_for(("clipped-shrub", variant)))
    image = pygame.Surface((width+2, height+3), pygame.SRCALPHA)
    body = pygame.Rect(1, 1, width, height)
    colors = ("#2b4231", "#3f6140", "#587c47", "#7d9a55", "#a3b76a")
    round_part = min(height, width)
    pygame.draw.ellipse(image, colors[0], (1, 1, width, round_part))
    if height > round_part:
        pygame.draw.rect(image, colors[0], (1, 1+round_part//2, width, height-round_part))
        pygame.draw.ellipse(image, colors[0], (1, 1+height-round_part, width, round_part))
    mask = pygame.mask.from_surface(image)
    for _ in range(width*height//3):
        x, y = rng.randrange(1, width), rng.randrange(1, height)
        if not mask.get_at((x, y)):
            continue
        # Shade the needles as a ball lit from the upper left.
        dx, dy = (x-width*.40)/(width*.62), (y-round_part*.30)/(round_part*.75)
        level = 3.6-2.6*math.hypot(dx, dy)+rng.uniform(-.8, .8)
        image.fill(colors[max(0, min(4, round(level)))], (x, y, rng.choice((1, 1, 2)), rng.choice((1, 2))))
    for _ in range(width//3):
        x = rng.randrange(2, width-1)
        edge = next((y for y in range(body.h) if mask.get_at((x, y))), 1)
        image.fill(rng.choice(colors[1:4]), (x, max(0, edge-1), 1, 2))
    stencil = mask.copy()
    stencil.draw(mask, (0, -1))
    image.blit(stencil.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)), (0, 0),
               special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _planted(shape, plan, u, v, image, kind, sink=2):
    x, y = plan(u, v)
    rect = image.get_rect(midbottom=(round(x)+shape.bounds.x*ART_SCALE,
                                     round(y)+sink+shape.bounds.y*ART_SCALE))
    return Prop(image, rect, shape.bounds.y+y/ART_SCALE, kind)


def _shrub_sites():
    """Clipped shrubs line the wall and both sides of the pit: (u, v, size)."""
    sites = [(AXIS+offset, 79, 17) for offset in (-66, -42, -14, 14, 42, 66)]
    for side in (-1, 1):
        sites += [(AXIS+side*(69+index % 2*3), v, size) for index, (v, size)
                  in enumerate(((97, 19), (112, 20), (128, 22), (146, 25)))]
        sites += [(AXIS+side*offset, 283, 15) for offset in (106, 122, 138)]
    return sites


def _lamp(shape, plan, u, v, *, red):
    root = plan(u, v)
    image = pygame.Surface((11, 43), pygame.SRCALPHA)
    post, light = ("#6d3b34", "#a35a4b") if red else ("#2c3536", "#5d6a69")
    pygame.draw.ellipse(image, (35, 44, 33, 80), (0, 38, 11, 5))
    image.fill(post, (4, 12, 3, 28))
    image.fill(light, (4, 12, 1, 27))
    image.fill(post, (3, 35, 5, 6))
    image.fill(light, (3, 35, 1, 5))
    image.fill(post, (2, 4, 7, 9))
    image.fill("#e9e2c2", (3, 5, 5, 6))
    image.fill("#fffbe4", (4, 5, 2, 6))
    pygame.draw.polygon(image, post, [(1, 4), (5, 0), (9, 4)])
    image.fill(light, (4, 1, 1, 2))
    rect = image.get_rect(midbottom=(round(root.x)+shape.bounds.x*ART_SCALE,
                                     round(root.y)+2+shape.bounds.y*ART_SCALE))
    return Prop(image, rect, shape.bounds.y+root.y/ART_SCALE, "memorial-lamp")


def _handrail(shape, plan):
    """The steel rail beside the avenue steps, one post per prop."""
    props = []
    u = AXIS-STEPS_HALF+5
    posts = [plan(u, v) for v in (PLAZA_FRONT-2, PLAZA_FRONT+9, PLAZA_FRONT+20, PLAN[1]-2)]
    for a, b in zip(posts, posts[1:]):
        image, rect = _canvas([a, b, a-(0, 17), b-(0, 17)])
        a, b = a-rect.topleft, b-rect.topleft
        for lift, color in ((15, "#e6e9e0"), (14, "#7f8a8a"), (8, "#a9b2af")):
            pygame.draw.line(image, color, a-(0, lift), b-(0, lift))
        for point in (a, b):
            image.fill("#7f8a8a", (round(point.x), round(point.y)-15, 2, 16))
            image.fill("#dfe3da", (round(point.x), round(point.y)-15, 1, 15))
        depth = shape.bounds.y+(rect.y+b.y)/ART_SCALE
        props.append(Prop(image, rect.move(shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE),
                          depth, "memorial-rail", ("special-rail", shape.id)))
    return props


def mei_props(shape, frame):
    """Walls, junipers and clipped shrubs, each sorted by its ground point."""
    plan = _Plan(frame)
    props = _main_wall(shape, plan)
    for side in (-1, 1):
        props += _wing_wall(shape, plan, side)
    # Rounded shrubs and two taller junipers stand on the bank behind the wall.
    for index, offset in enumerate((-72, -49, -26, -3, 20, 43, 66)):
        props.append(_planted(shape, plan, AXIS+offset, 50-index % 2*3,
                              _clipped_shrub(index, 25, 51+index % 3*3), "memorial-shrub"))
    for index, (offset, width, height) in enumerate(((-38, 34, 78), (36, 36, 84), (-84, 28, 62), (88, 30, 64))):
        props.append(_planted(shape, plan, AXIS+offset, 30, _juniper(40+index, width, height), "memorial-cypress"))
    # Staggered banks outside both wing walls, then a pair framing the steps.
    sites = []
    for near, far, side in ((123, 150, -1), (131, 158, 1)):
        sites += [(AXIS+side*near, v) for v in (38, 69, 100, 131, 160)]
        sites += [(AXIS+side*far, v) for v in (22, 53, 84, 115, 146)]
        sites += [(AXIS+side*(far-4), 181)]
    for index, (u, v) in enumerate(sites):
        rng = Random(seed_for(("mei-juniper-site", index)))
        sprite = _juniper(index, rng.randrange(27, 34), rng.randrange(50, 66))
        props.append(_planted(shape, plan, u+rng.randint(-2, 2), v+rng.randint(-3, 3), sprite, "memorial-cypress"))
    for index, side in enumerate((-1, 1)):
        props.append(_planted(shape, plan, AXIS+side*74, 283, _juniper(30+index, 33, 60+index*4), "memorial-cypress"))
    for index, (u, v, size) in enumerate(_shrub_sites()):
        props.append(_planted(shape, plan, u, v, _clipped_shrub(10+index % 9, size, round(size*.86)),
                              "memorial-shrub"))
    props.append(_lamp(shape, plan, AXIS-WALL_HALF-7, 34, red=True))
    for u in (AXIS-45, AXIS+45):
        props.append(_lamp(shape, plan, u, PLAZA_FRONT-4, red=False))
    props += _handrail(shape, plan)
    return props


def juniper_tree(shape):
    """An old juniper on the footpoint of one tree in the map's 龍柏 layer."""
    rng = Random(seed_for((shape.id, "mei-avenue")))
    image = _juniper(60+rng.randrange(20), rng.randrange(38, 45), rng.randrange(66, 79), 7)
    x, y = shape.bounds.centerx, shape.bounds.bottom-max(1, shape.bounds.height*.10)
    rect = image.get_rect(midbottom=(round(x*ART_SCALE), round(y*ART_SCALE)+4))
    return Prop(image, rect, float(y), shape.kind)
