"""The sports fields at the south-western edge of the campus.

References: the NLSC orthophoto (PHOTO2025, marked 2024) for the size, the
heading and the lines of every field, Google Street View of 2017 (the running
track, the baseball field and its lattice backstop) and visitors' photo spheres
of March and April 2026 (the green volleyball courts with their blue pads).

操場: eight lanes around a worn turf, with a red apron behind either goal line.
棒球場: turf, a round infield of red clay and a funnel of clay down to the plate.
排球場: one green slab with trimmed corners that carries three courts.
網球場: four blue courts on a green slab; the older court beside it is green on red.

The outline in map.svg only clips the paint. The lines are measured in world
units from the middle of the outline, so a field may be moved as a whole.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


TRACK = "#9d5549"
TRACK_LIGHT = "#b06a60"
TRACK_PALE = "#bd7b72"
LANE = "#d3a79b"
CHALK = "#e4dfd0"
TURF = "#6f955d"
TURF_FLECKS = ("#668b56", "#7a9f66", "#83a56d", "#628552")
BARE = ("#a59a78", "#b3a684", "#998f70", "#a8a07c")
CLAY = "#b56a55"
CLAY_FLECKS = ("#a95f4b", "#c07863", "#bd7460", "#a25a48")
CLAY_WORN = ("#a98f6c", "#b39b78", "#9c8a66")
COURT = "#6a9d80"
COURT_FLECKS = ("#62947a", "#74a68a", "#7fae94")
SLAB = "#6d906d"
SLAB_FLECKS = ("#668866", "#759876", "#7b9c7c")
BLUE = "#51688f"
BLUE_FLECKS = ("#4b6188", "#587097", "#5f779d")
RED_SLAB = "#a65f5a"
RED_FLECKS = ("#9b5752", "#b06b65", "#b77770")
OLD_COURT = "#7d9677"

STADIUM = ("操場", "田徑場")
STRAIGHT = "跑道直道"
OLD_TENNIS = "紅色網球場"
FIELDS = frozenset(STADIUM) | {STRAIGHT, "排球場", "網球場", OLD_TENNIS, "棒球場"}

# The running track, in world units from its middle: u along it, v across.
LENGTH, WIDTH = 416.0, 216.0
LANES = 23.5            # Breadth of all eight lanes.
APRON = 124.0           # The red aprons begin this far from the middle.
PATCHES = (((-42, 11), 27, 24), ((-60, 34), 22, 9), ((-20, -26), 24, 8),
           ((61, -9), 30, 22), ((50, -44), 22, 8), ((64, 32), 24, 9))
GOALS = ((-115.5, 0, "v", 18), (117.5, 0, "v", 18), (-55, -76, "u", 9), (56, -78, "u", 9),
         (-59, 75, "u", 9), (59, 75, "u", 9))

# Courts: middle, heading in degrees, length and width.
VOLLEYBALL = tuple((x, y, -37.6, 42.0, 21.5) for x, y in ((-21.5, -26.8), (1.5, .6), (24.1, 28.6)))
TENNIS = tuple((x, y, 38.8, 56.0, 25.6) for x, y in ((25.4, -37.3), (2.8, -10.1), (-20.0, 17.4), (-42.0, 44.7)))
OLD_TENNIS_COURT = (-1.0, 1.0, 129.2, 54.6, 24.6)
# The baseball diamond from the middle of its outline to its plate.
PLATE = (0.0, 108.5)
BASE = 65.0             # Between two bases: ninety feet.


def _turned(degrees):
    return pygame.Vector2(1, 0).rotate(degrees)


def _middle(shape):
    return pygame.Vector2(shape.bounds.w, shape.bounds.h)*ART_SCALE/2


def _speckle(image, colors, density, rng, longest=2):
    width, height = image.get_size()
    for _ in range(width*height//density):
        image.fill(rng.choice(colors), (rng.randrange(width), rng.randrange(height), rng.randint(1, longest), 1))


def _patch(image, center, reach, colors, rng, along=(1, 0), dense=.9):
    """A soft-edged worn patch, thinning out towards its rim."""
    u = pygame.Vector2(along)
    v = u.rotate(90)
    long, wide = reach
    for _ in range(round(long*wide*dense)):
        p = center+u*rng.gauss(0, long*.42)+v*rng.gauss(0, wide*.42)
        image.fill(rng.choice(colors), (round(p.x), round(p.y), rng.randint(1, 4), rng.randint(1, 2)))


# -- The running track ------------------------------------------------------

def _track_frame(shape, p):
    """``at(u, v)`` in art pixels; the drawn outline may be of any size."""
    middle = p(.5, .5)
    a, b = p(1, .5)-p(0, .5), p(.5, 1)-p(.5, 0)
    if a.length() < b.length():
        a, b = b, a
    return lambda u, v: middle+a*(u/LENGTH)+b*(v/WIDTH)


def _oval(at, inset):
    half, radius = (LENGTH-WIDTH)/2, WIDTH/2-inset
    ring = []
    for end in (1, -1):
        for k in range(33):
            angle = math.pi*(k/32-.5)
            ring.append(at(end*(half+radius*math.cos(angle)), end*radius*math.sin(angle)))
    return ring


def _stadium(image, shape, p, rng):
    at = _track_frame(shape, p)
    image.fill(TRACK)
    pygame.draw.polygon(image, TRACK_LIGHT, _oval(at, 1.2))
    _speckle(image, (TRACK, "#a86257", "#b87268"), 9, rng, 3)
    for lane in range(1, 8):
        pygame.draw.lines(image, LANE, True, _oval(at, lane*LANES/8))
    pygame.draw.polygon(image, TRACK_PALE, _oval(at, LANES))

    # Everything inside the kerb is drawn apart, so that no patch spills over it.
    field = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    field.fill(TRACK_PALE)
    _speckle(field, ("#b57167", "#c6877e", "#c98d84"), 14, rng, 4)
    for end in (-1, 1):
        for _ in range(26):
            spot = at(end*rng.uniform(APRON+6, APRON+66), rng.uniform(-50, 50))
            _patch(field, spot, (rng.uniform(6, 15), rng.uniform(3, 7)), ("#cb938a", "#d09b92"), rng, dense=.35)
    turf = [at(-APRON, -WIDTH), at(APRON, -WIDTH), at(APRON, WIDTH), at(-APRON, WIDTH)]
    pygame.draw.polygon(field, TURF, turf)
    lawn = pygame.Mask(image.get_size())
    lawn.draw(pygame.mask.from_threshold(field, pygame.Color(TURF), (2, 2, 2, 255)), (0, 0))
    grass = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    grass.fill(TURF)
    _speckle(grass, TURF_FLECKS, 7, rng, 3)
    along = at(1, 0)-at(0, 0)
    scale = along.length()
    if scale:
        for (u, v), long, wide in PATCHES:
            for shade, share in ((("#80976a", "#8a9a6c"), 1.25), (BARE, .95)):
                _patch(grass, at(u, v), (long*scale*share, wide*scale*share), shade, rng,
                       along.normalize().rotate(90 if abs(v) > 20 else 0), .42)
    lawn.to_surface(field, setsurface=grass, unsetcolor=None)
    for u in (-APRON, APRON):
        pygame.draw.line(field, "#cfc7b2", at(u, -WIDTH), at(u, WIDTH), 1)
    inside = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(inside, "white", _oval(at, LANES))
    field.blit(inside, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(field, (0, 0))
    pygame.draw.lines(image, "#8f8a7a", True, _oval(at, LANES-.4))
    pygame.draw.lines(image, CHALK, True, _oval(at, LANES), 2)


def _straight(image, shape, p, rng):
    """Eight lanes that run on beyond the bends, for the sprints."""
    image.fill(TRACK_LIGHT)
    _speckle(image, (TRACK, "#a86257", "#b87268"), 9, rng, 3)
    for lane in range(1, 8):
        pygame.draw.line(image, LANE, p(0, lane/8), p(1, lane/8))
    for u in (.035, .955):
        pygame.draw.line(image, CHALK, p(u, 0), p(u, 1), 2)
    for v in (0, 1):
        pygame.draw.line(image, CHALK, p(0, v), p(1, v), 3)


# -- Courts -----------------------------------------------------------------

def _court_frame(shape, court):
    x, y, heading, length, width = court
    middle = _middle(shape)+pygame.Vector2(x, y)*ART_SCALE
    along = _turned(heading)*length*ART_SCALE
    across = _turned(heading+90)*width*ART_SCALE
    return lambda u, v: middle+along*(u-.5)+across*(v-.5)


def _ruled(image, q, color, *lines, width=1):
    for a, b in lines:
        pygame.draw.line(image, color, q(*a), q(*b), width)


OUTLINE = (((0, 0), (1, 0)), ((0, 1), (1, 1)), ((0, 0), (0, 1)), ((1, 0), (1, 1)))


def _volleyball(image, shape, rng):
    image.fill(COURT)
    _speckle(image, COURT_FLECKS, 8, rng, 3)
    for k, court in enumerate(VOLLEYBALL):
        q = _court_frame(shape, court)
        if k:                                        # Two of the courts are worn through to grey.
            for u, v in ((.3, .4), (.62, .55), (.5, .2), (.75, .8)):
                _patch(image, q(u, v), (22, 11), ("#93b19c", "#a3bca8", "#86a894"), rng, dense=.4)
        color = "#c9d3a0" if k == 0 else "#d5dccb"
        _ruled(image, q, color, *OUTLINE, ((.5, 0), (.5, 1)), ((1/3, 0), (1/3, 1)), ((2/3, 0), (2/3, 1)))


def _tennis_lines(image, q, color):
    single = 1.37/10.97
    service = 6.4/23.77
    _ruled(image, q, color, *OUTLINE, ((0, single), (1, single)), ((0, 1-single), (1, 1-single)),
           ((.5-service, single), (.5-service, 1-single)), ((.5+service, single), (.5+service, 1-single)),
           ((.5-service, .5), (.5+service, .5)))


def _tennis(image, shape, rng, courts, base, flecks, surface, surface_flecks, line):
    image.fill(base)
    _speckle(image, flecks, 8, rng, 3)
    for court in courts:
        q = _court_frame(shape, court)
        corners = [q(u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
        pygame.draw.polygon(image, surface, corners)
        for _ in range(420):
            p = q(rng.uniform(.01, .98), rng.uniform(.02, .98))
            image.fill(rng.choice(surface_flecks), (round(p.x), round(p.y), rng.randint(1, 3), 1))
        _tennis_lines(image, q, line)


# -- The baseball field -----------------------------------------------------

def _diamond(shape):
    """The plate and the two foul directions: towards third base and first base."""
    plate = _middle(shape)+pygame.Vector2(PLATE)*ART_SCALE
    return plate, _turned(-135.0), _turned(-45.0)


def _ballpark(image, shape, rng):
    plate, third, first = _diamond(shape)
    up = _turned(-90)
    base = BASE*ART_SCALE
    image.fill(TURF)
    _speckle(image, TURF_FLECKS, 7, rng, 3)
    for ring in range(9, 34):                        # The mower goes round the infield.
        radius = ring*18
        points = [plate+_turned(angle)*radius for angle in range(-142, -37, 2)]
        pygame.draw.lines(image, "#779c64" if ring % 2 else "#688d58", False, points, 5)
    _speckle(image, TURF_FLECKS, 16, rng, 3)
    for side, reach in ((third, 95), (first, 52)):   # Trodden earth beside the foul lines.
        for k in range(9):
            _patch(image, plate+side*(18+k*reach*2/9)+side.rotate(-90 if side is third else 90)*(26+k*3),
                   (34, 20), CLAY_WORN if side is third else CLAY_FLECKS, rng, dense=.5)
    mound = plate+up*18.44/.426*ART_SCALE
    clay = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(clay, CLAY, mound+up*12, round(29/.426*ART_SCALE*.86))
    pygame.draw.polygon(clay, CLAY, [mound+pygame.Vector2(-104, 40), mound+pygame.Vector2(104, 40),
                                     plate+pygame.Vector2(48, -22), plate+pygame.Vector2(44, 74),
                                     plate+pygame.Vector2(8, 92), plate+pygame.Vector2(-34, 70),
                                     plate+pygame.Vector2(-42, -20)])
    shown = pygame.mask.from_surface(clay)
    earth = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    earth.fill(CLAY)
    _speckle(earth, CLAY_FLECKS, 6, rng, 4)
    _patch(earth, mound+up*30, (100, 60), ("#a45c4b", "#9e5747"), rng, dense=.35)   # Damp in the middle.
    halo = pygame.Mask(image.get_size())
    for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (4, 4), (-4, 4)):
        halo.draw(shown, (dx, dy))
    halo.to_surface(image, setcolor="#a08a62", unsetcolor=None)
    shown.to_surface(image, setsurface=earth, unsetcolor=None)
    pygame.draw.ellipse(image, "#c98873", (mound.x-16, mound.y-11, 32, 22))
    image.fill(CHALK, (round(mound.x)-3, round(mound.y)-1, 6, 2))
    for side in (third, first):
        pygame.draw.line(image, CHALK, plate, plate+side*640, 2)
    for corner in (plate+third*base, plate+first*base, plate+(third+first)*base):
        image.fill("#f3efe2", (round(corner.x)-3, round(corner.y)-2, 6, 4))
    pygame.draw.polygon(image, "#f3efe2", [plate+pygame.Vector2(p) for p in ((-3, -3), (3, -3), (3, 0), (0, 3), (-3, 0))])
    for dx in (-13, 6):
        pygame.draw.rect(image, "#ddc8b4", (round(plate.x)+dx, round(plate.y)-9, 8, 17), 1)


def field_ground(shape, p):
    """The surface of one field in its local art bounds, before clipping."""
    image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), pygame.SRCALPHA)
    rng = Random(seed_for(shape.id))
    if shape.name in STADIUM:
        _stadium(image, shape, p, rng)
    elif shape.name == STRAIGHT:
        _straight(image, shape, p, rng)
    elif shape.name == "排球場":
        _volleyball(image, shape, rng)
    elif shape.name == "網球場":
        _tennis(image, shape, rng, TENNIS, SLAB, SLAB_FLECKS, BLUE, BLUE_FLECKS, "#dbe0dc")
    elif shape.name == OLD_TENNIS:
        _tennis(image, shape, rng, (OLD_TENNIS_COURT,), RED_SLAB, RED_FLECKS, OLD_COURT, ("#758e70", "#87a081"), "#d6dbc9")
    else:
        _ballpark(image, shape, rng)
    return image


# -- Nets and goals ---------------------------------------------------------

def _goal(shape, a, b, height, depth):
    """A white frame with a net that leans back from it by ``depth``."""
    points = [a, b, a+depth, b+depth]
    left = math.floor(min(q.x for q in points))-3
    top = math.floor(min(q.y for q in points))-height-3
    size = math.ceil(max(q.x for q in points))+4-left, math.ceil(max(q.y for q in points))+4-top
    image = pygame.Surface(size, pygame.SRCALPHA)
    origin = pygame.Vector2(left, top)
    a, b, c, d = a-origin, b-origin, b+depth-origin, a+depth-origin
    up = pygame.Vector2(0, -height)
    for quad in ((a+up, b+up, c, d), (a, a+up, d), (b, b+up, c)):
        pygame.draw.polygon(image, (222, 226, 218, 70), quad)
    count = max(2, round(a.distance_to(b)/5))
    for k in range(count+1):
        t = k/count
        pygame.draw.line(image, (228, 231, 224, 130), a.lerp(b, t)+up, d.lerp(c, t))
    pygame.draw.line(image, "#c9ccc4", d, c)
    for foot in (a, b):
        pygame.draw.line(image, "#f2f1ea", foot, foot+up, 2)
    pygame.draw.line(image, "#f8f7f1", a+up, b+up, 2)
    rect = image.get_rect(topleft=(shape.bounds.x*ART_SCALE+left, shape.bounds.y*ART_SCALE+top))
    foot = max(a.y, b.y)+origin.y
    return Prop(image, rect, shape.bounds.y+foot/ART_SCALE, "football-goal")


def field_props(shape, p, net):
    """What stands on a field; ``net(shape, a, b, height)`` hangs one between two feet."""
    props = []
    if shape.name in STADIUM:
        at = _track_frame(shape, p)
        for u, v, line, width in GOALS:
            step = (0, width/2) if line == "v" else (width/2, 0)
            a, b = at(u-step[0], v-step[1]), at(u+step[0], v+step[1])
            back = at(u*1.035, v)-at(u, v) if line == "v" else at(u, v*1.05)-at(u, v)
            props.append(_goal(shape, a, b, 13 if line == "v" else 8, back))
    elif shape.name == "排球場":
        for court in VOLLEYBALL:
            q = _court_frame(shape, court)
            a, b = q(.5, -.05), q(.5, 1.05)
            props.extend(net(shape, a, b, 15))
            props.extend(_pad(shape, foot) for foot in (a, b))
    elif shape.name in ("網球場", OLD_TENNIS):
        for court in TENNIS if shape.name == "網球場" else (OLD_TENNIS_COURT,):
            q = _court_frame(shape, court)
            props.extend(net(shape, q(.5, -.03), q(.5, 1.03), 7))
    return props


def _pad(shape, foot):
    """The blue cushion around the post of a volleyball net."""
    image = pygame.Surface((6, 16), pygame.SRCALPHA)
    image.fill((30, 38, 34, 70), (1, 14, 5, 2))
    image.fill("#25507f", (1, 1, 4, 14))
    image.fill("#3f78b4", (1, 1, 2, 14))
    rect = image.get_rect(midbottom=(round(shape.bounds.x*ART_SCALE+foot.x), round(shape.bounds.y*ART_SCALE+foot.y)+1))
    return Prop(image, rect, shape.bounds.y+foot.y/ART_SCALE+.1, "court-net")
