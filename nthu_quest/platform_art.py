"""The raised brick platform that joins 工程一館 and 科儀中心.

References: Google Street View, July 2017 (24.79479 N, 120.99636 E and 24.79476 N,
120.99609 E on the platform, 24.79464 N, 120.99602 E below the great stairs),
visitors' photo spheres from 2026, and the NLSC orthophoto (PHOTO2, marked 2024).

The two institutes meet on this platform, above what its skylight and vents
suggest is a basement: red brick panels between grey stripes, white-tiled
planters with benches around them, a great flight of steps up from the
south-west road and a narrow steel-railed one down to the lane behind. map.svg keeps the floor in the 特別渲染 layer, where it is
only drawn, and everything solid in 圍欄障壁, where it also blocks the way. A shape
gets its look from its name, so a moved one takes its artwork along.

The floor's features are placed in SVG units (two to an art pixel).
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .block_art import BlockBuilding
from .plan_canvas import tone
from .vegetation_art import fence_props


DECK = "工一科儀平台"
STAIRS = "工一科儀大階梯"
BACK_STAIRS = "工一科儀後側樓梯"
GROUNDS = DECK, STAIRS, BACK_STAIRS

PANEL = 19, 17        # Art pixels from stripe to stripe.
ORIGIN = 3411, 6830   # One crossing of the stripes, chosen so that planters sit in panels.

BRICK = "#b1786a"
BRICK_ROW = "#a76e60"
BRICK_FLECKS = ("#bd8678", "#a16a5c", "#b8806f", "#aa7163")
STRIPE = "#9a948b"
STRIPE_FLECKS = ("#a49e95", "#8f8980")
STAIN = ("#8d6257", "#83594f", "#97695d")
TREAD = "#c08a7b"
NOSING = "#e3c2b3"
RISER = "#84584d"
ASPHALT = "#77777b"
ASPHALT_FLECKS = ("#818185", "#6d6d72")
YELLOW = "#e0b84a"

WHITE = "#dedbd1"
WHITE_ROW = "#c9c5ba"
CAP = "#a7a49c"
CAP_LIGHT = "#c0bdb4"
WOOD = "#6f5039"
WOOD_LIGHT = "#94704f"
SOIL = "#6a5845"
LEAVES = ("#4f7444", "#70904f", "#36532f", "#93aa5f")
BLADE = ("#5f8a4c", "#7ca45a", "#44693a")
STEEL = "#e3e8e8"
STEEL_SHADE = "#8c9799"
GLASS = ("#8fb0b8", "#a9c6cb", "#7c9ea7")


def _blend(a, b, t):
    return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t


# -- The floor --------------------------------------------------------------

def platform_ground(shape):
    """The floor's surface in the local art bounds of one of its three parts."""
    image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE), pygame.SRCALPHA)
    left, top = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE
    rng = Random(seed_for(shape.id))
    at = lambda x, y: (x/2-left, y/2-top)
    _paving(image, left, top, rng, stripes=shape.name == DECK)
    if shape.name == DECK:
        for _ in range(170):                       # A stain that never washes out.
            x, y = at(rng.gauss(6893, 17), rng.gauss(13596, 12))
            image.fill(rng.choice(STAIN), (round(x), round(y), rng.randint(2, 5), 1))
        _corner_steps(image, at)
    elif shape.name == STAIRS:
        _great_stairs(image, at)
    else:
        _lane_stairs(image, at, rng)
    return image


def _paving(image, left, top, rng, stripes):
    """Running-bond brick; the grey stripes line up from part to part."""
    width, height = image.get_size()
    image.fill(BRICK)
    for y in range(height):
        row = y+top
        if row % 4 == 0:
            image.fill(BRICK_ROW, (0, y, width, 1))
        else:
            for x in range(-(left+row//4 % 2*4) % 8, width, 8):
                image.fill(BRICK_ROW, (x, y, 1, 1))
    for _ in range(width*height//22):
        image.fill(rng.choice(BRICK_FLECKS), (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    if not stripes:
        return
    bands = [pygame.Rect(x-1, 0, 3, height) for x in range((ORIGIN[0]-left) % PANEL[0], width+2, PANEL[0])]
    bands += [pygame.Rect(0, y-1, width, 3) for y in range((ORIGIN[1]-top) % PANEL[1], height+2, PANEL[1])]
    for band in bands:
        image.fill(STRIPE, band)
    for band in bands:
        for _ in range(band.w*band.h//9):
            image.fill(rng.choice(STRIPE_FLECKS), (band.x+rng.randrange(band.w), band.y+rng.randrange(band.h), 1, 1))


def _treads(image, near, far, count):
    """Steps between two polylines; ``near`` is the lower edge on screen."""
    for k in range(count):
        a = [_blend(p, q, k/count) for p, q in zip(near, far)]
        b = [_blend(p, q, (k+1)/count) for p, q in zip(near, far)]
        pygame.draw.polygon(image, tone(TREAD, 1-.02*(k % 2)), a+b[::-1])
    for k in range(count):
        a = [_blend(p, q, k/count) for p, q in zip(near, far)]
        pygame.draw.lines(image, RISER, False, a)
        pygame.draw.lines(image, NOSING, False, [(x, y-1) for x, y in a])


def _corner_steps(image, at):
    """Four low steps wrap the north corner of 科儀中心 below its entrance."""
    outer = [at(*p) for p in ((6976, 13428), (6981, 13522), (6736, 13569))]
    inner = [at(*p) for p in ((6926, 13428), (6932, 13512), (6736, 13549))]
    _treads(image, outer, inner, 4)


def _great_stairs(image, at):
    """The steps fall away from the viewer to a brick forecourt by the road."""
    near = [at(6850, 13430), at(7090, 13430)]
    far = [at(6850, 13307), at(7090, 13273)]
    _treads(image, near, far, 11)
    pygame.draw.line(image, RISER, *far)


def _lane_stairs(image, at, rng):
    """A landing, a narrow flight and the hatched bay at its foot."""
    pad = [at(*p) for p in ((6410, 13560), (6486, 13560), (6486, 13702), (6410, 13702))]
    pygame.draw.polygon(image, ASPHALT, pad)
    area = pygame.Rect(0, 0, round(pad[1][0]), round(pad[2][1]))
    for _ in range(max(0, area.w*area.h//14)):
        image.fill(rng.choice(ASPHALT_FLECKS), (rng.randrange(area.w), rng.randrange(area.h), rng.randint(1, 2), 1))
    frame = [at(*p) for p in ((6421, 13621), (6482, 13608), (6482, 13697), (6421, 13697))]
    hatching, inside = (pygame.Surface(image.get_size(), pygame.SRCALPHA) for _ in range(2))
    for y in range(13470, 13830, 28):              # Keep clear: yellow hatching.
        for slope in (1, -1):
            pygame.draw.line(hatching, YELLOW, at(6420, y), at(6484, y+slope*64))
    pygame.draw.polygon(inside, "white", frame)
    hatching.blit(inside, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(hatching, (0, 0))
    pygame.draw.lines(image, YELLOW, True, frame)
    near, far = [at(6486, 13694), at(6544, 13694)], [at(6486, 13594), at(6544, 13594)]
    pygame.draw.polygon(image, BRICK, [at(6486, 13560), at(6544, 13560), at(6544, 13600), at(6486, 13600)])
    _treads(image, near, far, 9)


# -- Everything solid -------------------------------------------------------

def platform_props(shape):
    """Artwork for the platform's own barriers; [] for any other shape."""
    if shape.name == "平台欄杆":
        return fence_props(shape, _steel_section)
    draw = FIXTURES.get(shape.name)
    if draw is None or not shape.lines:
        return []
    half, method = draw
    points = [pygame.Vector2(p)*ART_SCALE for p in (shape.lines[0][0][0], shape.lines[0][0][-1])]
    strip = _Strip(shape, *points, half)
    method(strip)
    return strip.canvas.props


def _steel_section(a, b, seed):
    """White tubes over a low tiled kerb, between two posts."""
    a, b = pygame.Vector2(a)*ART_SCALE, pygame.Vector2(b)*ART_SCALE
    left, top = math.floor(min(a.x, b.x))-2, math.floor(min(a.y, b.y))-13
    image = pygame.Surface((math.ceil(max(a.x, b.x))+3-left, math.ceil(max(a.y, b.y))+3-top), pygame.SRCALPHA)
    p = lambda point, lift=0: (round(point.x-left), round(point.y-top-lift))
    pygame.draw.line(image, WHITE_ROW, p(a), p(b), 3)
    pygame.draw.line(image, WHITE, p(a, 2), p(b, 2), 3)
    for point in (a, b):
        x, y = p(point, 3)
        pygame.draw.line(image, STEEL_SHADE, (x, y), (x, y-7))
    for lift in (6, 8):
        pygame.draw.line(image, STEEL_SHADE, p(a, lift), p(b, lift))
    pygame.draw.line(image, STEEL, p(a, 11), p(b, 11), 2)
    return Prop(image, image.get_rect(topleft=(left, top)), (a.y+b.y)/2/ART_SCALE, "圍欄障壁")


class _Strip(BlockBuilding):
    """A straight fixture along its collision stroke, whichever way that runs.

    Plan x always runs to the right and d away from the viewer, so a stroke up
    the screen becomes a narrow, deep strip.
    """

    def __init__(self, shape, a, b, half):
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        a, b = a-origin, b-origin
        self.deep = abs(b.y-a.y) > abs(b.x-a.x)
        if self.deep:
            if a.y < b.y:
                a, b = b, a
            side = (b-a).normalize().rotate(90)*half
            left, right, depth = a-side, a+side, a.distance_to(b)
        else:
            if a.x > b.x:
                a, b = b, a
            side = (b-a).normalize().rotate(-90)*half
            left, right, depth = a-side, b-side, 2*half
        super().__init__(shape, shape.mask.scale((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE)),
                         left, right, depth, 40)
        self.depth = depth
        self.canvas.occluder = ("platform", shape.id)

    # -- Shared parts

    def wall(self, height, base=0):
        """White tiles along the front, under the cap."""
        c, w = self.canvas, self.width
        c.face(WHITE, (0, 0, base), (w, 0, base), (w, 0, height), (0, 0, height))
        c.line(WHITE_ROW, (0, 0, base), (w, 0, base))
        for x in range(3, round(w), 3):
            c.line(WHITE_ROW, (x, 0, base), (x, 0, height-1))
        self.emit(c.flush_wall, (0, 0), (w, 0))

    def bed(self, height, plants):
        """A capped box of earth; ``plants`` draws from the nearest to the farthest."""
        c, w, d = self.canvas, self.width, self.depth
        self.wall(height)
        for x, at, draw in sorted(plants, key=lambda plant: plant[1]):
            draw(x, at, height)
            self.emit(c.flush_object, x, at, "platform")
        self.slab(CAP, 0, w, 0, d, height)
        c.line(CAP_LIGHT, (0, 0, height), (w, 0, height))
        self.slab(SOIL, 2, w-2, 2, d-2, height)
        for _ in range(round(w*d/5)):
            c.ink.fill(self.rng.choice((*LEAVES[:3], "#7d6a4d")),
                       (*c.point(self.rng.uniform(2, w-3), self.rng.uniform(2, d-3), height), self.rng.randint(1, 2), 1))
        self.emit(c.flush_roof, height)

    def grass(self, x, d, z):
        """A tuft of long narrow blades."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        for k in range(-4, 5):
            tip = u+k+(k > 0)-(k < 0), v-7+abs(k)+self.rng.randint(0, 2)
            pygame.draw.line(ink, BLADE[k % 3], (u+k//2, v), tip)

    def agave(self, x, d, z):
        """Stiff pale leaves in a rosette."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        for dx, dy, color in ((-5, -3, 2), (5, -3, 2), (-4, -6, 0), (4, -6, 0), (0, -8, 1), (-2, -7, 1), (2, -7, 1)):
            pygame.draw.line(ink, ("#7f9f86", "#a3bfa2", "#5d7c68")[color], (u, v-1), (u+dx, v+dy))

    def palm(self, x, d, z):
        """A slim trunk with drooping fronds."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        pygame.draw.line(ink, "#7b6650", (u, v), (u, v-13))
        pygame.draw.line(ink, "#9c866c", (u-1, v), (u-1, v-13))
        for dx, dy in ((-8, 2), (8, 2), (-7, -3), (7, -3), (-4, -7), (4, -7), (0, -8), (-3, 4), (3, 4)):
            tip, bend = (u+dx, v-14+dy), (u+dx//2, v-16+min(0, dy))
            pygame.draw.lines(ink, BLADE[0 if dy > -4 else 1], False, ((u, v-14), bend, tip), 2)
        ink.fill(BLADE[2], (u-1, v-15, 3, 2))

    def bush(self, size):
        return lambda x, d, z: self.shrub(x, d, size, z, LEAVES)

    # -- Fixtures

    def planter(self):
        """A square box with wooden benches and one plant of its own kind."""
        c, w, d = self.canvas, self.width, self.depth
        kind = self.rng.randrange(3)
        if kind == 0:
            self.tree(w/2, d/2, 5, 11, (c.occluder, "tree"))
        elif kind == 1:
            self.agave(w/2, d/2-1, 5)
        else:
            self.grass(w/2, d/2-1, 5)
        self.emit(c.flush_object, w/2, d/2, "platform")
        self.box(0, w, 0, d, 0, 5, CAP, WHITE)
        c.face(WOOD, (0, 0, 2), (w, 0, 2), (w, 0, 3), (0, 0, 3))      # The bench and its feet.
        c.line(WOOD_LIGHT, (0, 0, 3), (w, 0, 3))
        for x in (2, w-2):
            c.line(WHITE_ROW, (x, 0, 0), (x, 0, 1))
        self.slab(SOIL, 2, w-2, 2, d-2, 5)
        for _ in range(22):
            c.ink.fill(self.rng.choice(LEAVES), (*c.point(self.rng.uniform(2, w-3), self.rng.uniform(2, d-3), 5), 1, 1))
        if self.rng.random() < .5:                                    # A vent of the basement below.
            u, v = c.point(w-3, d-3, 5)
            c.ink.fill(WHITE_ROW, (u, v-5, 2, 6))
            c.ink.fill("#f4f3ee", (u-1, v-6, 3, 2))
        self.emit(c.flush_object, w/2, 0, "platform")

    def flower_bed(self):
        """The long beds along both wings: palms, bushes and snake plants."""
        long = self.depth if self.deep else self.width
        short = self.width if self.deep else self.depth
        plants = []
        for k in range(round(long/13)):
            along, across = 7+13*k+self.rng.uniform(-2, 2), short/2+self.rng.uniform(-1.5, 1.5)
            draw = (self.palm, self.bush(8), self.grass, self.bush(7), self.agave)[k % 5]
            if along < long-4:
                plants.append((across, along, draw) if self.deep else (along, across, draw))
        self.bed(4, plants)

    def stair_planter(self):
        """The white box that parts the great stairs."""
        plants = [(self.width/2, 5+8*k, (self.bush(9), self.grass)[k % 2]) for k in range(5)]
        self.bed(6, plants)

    def skylight(self):
        """A glass barrel vault over the basement."""
        c, w, d = self.canvas, self.width, self.depth
        arc = [(d/2-d/2*math.cos(math.pi*k/6), 2+4*math.sin(math.pi*k/6)) for k in range(7)]
        for k, (a, b) in enumerate(zip(arc, arc[1:])):
            c.face(GLASS[(0, 2, 0, 1, 1, 0)[k]], (0, *a), (w, *a), (w, *b), (0, *b))
        for x in [k*w/10 for k in range(11)]:
            for a, b in zip(arc, arc[1:]):
                c.line(STEEL, (x, *a), (x, *b))
        c.line(STEEL_SHADE, (0, d/2, 6), (w, d/2, 6))
        c.face(WHITE, (0, 0, 0), (w, 0, 0), (w, 0, 2), (0, 0, 2))
        c.line(WHITE_ROW, (0, 0, 0), (w, 0, 0))
        self.emit(c.flush_wall, (0, 0), (w, 0))

    def ramp(self):
        """A brick ramp up to the entrance between steel handrails."""
        c, w, d, top = self.canvas, self.width, self.depth, 4
        up = lambda x: top*(1-x/w)
        self.rails(0, up)                          # The near handrail hides the rest.
        self.emit(c.flush_wall, (0, 0), (w, 0))
        self.rails(d, up)
        c.face(TREAD, (0, 0, top), (w, 0, 0), (w, d, 0), (0, d, top))
        c.face(RISER, (0, 0, 0), (w, 0, 0), (0, 0, top))
        c.line(NOSING, (0, 0, top), (w, 0, 0))
        self.emit(c.flush_wall, (0, 0), (w, 0))

    def rails(self, d, up):
        c, w = self.canvas, self.width
        for k in range(9):
            x = w*k/8
            c.line(STEEL_SHADE, (x, d, up(x)), (x, d, up(x)+6))
        c.line(STEEL_SHADE, (0, d, up(0)+4), (w, d, up(w)+4))
        c.line(STEEL, (0, d, up(0)+7), (w, d, up(w)+7))

    def side_wall(self):
        """The tiled cheek of the great stairs."""
        c, w, d, height = self.canvas, self.width, self.depth, 6
        self.wall(height)
        self.slab(CAP, 0, w, 0, d, height)
        c.line(CAP_LIGHT, (0, 0, height), (0, d, height))
        self.emit(c.flush_roof, height)


# Half of each stroke's width in art pixels, and how to draw it.
FIXTURES = {
    "平台花台": (6, _Strip.planter),
    "平台花壇": (5.5, _Strip.flower_bed),
    "大階梯花台": (5.5, _Strip.stair_planter),
    "平台採光窗": (4, _Strip.skylight),
    "平台坡道": (4, _Strip.ramp),
    "大階梯側牆": (2.5, _Strip.side_wall),
}
