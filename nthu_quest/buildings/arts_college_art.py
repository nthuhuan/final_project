"""藝術學院大樓: a white ring of fins floating over a terracotta box.

References:
- Photo spheres by a visitor on Google Maps, 2026, from the road at about
  24.7874 N, 120.9882 E: the curved upper floors between two white slabs, the pale
  fins and dark glass, the open stair, the deep void below with its bronze ceiling,
  and the terracotta box with tall fins on a grey concrete base.
- The university's news photographs, https://www.nthu.edu.tw/hotNews/content/1197
  (topping-out, 22 November 2024, from the air) for the court, the concrete stair
  towers and the steel bridge between the wings.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the plan: the
  round hall in the near left wing, the straight wing across the court, the link.

map.svg turns the campus so that real north-east faces the viewer. The road, real
east, runs along the left; the long front on the right is real north. The site was
still fenced when it was photographed: the north front and the finished roofs are
drawn after the parts that do show. 美齋 stands outside this footprint.

Places are given in art pixels on the footprint, x to the right and y towards the
viewer, as building_art._rings traces it.
"""
import math

import pygame

from ..art_types import ART_SCALE
from ..block_art import BlockBuilding, facing_edges, same_outline, tiles


# Traced corners from building_art._rings.
OUTLINE = (
    (158.9, 1.2), (201.3, 60.6), (168.1, 87.5), (251.5, 190.8), (159.6, 260.0), (113.7, 204.9), (105.2, 212.0),
    (86.8, 185.8), (35.9, 229.6), (.5, 238.8), (19.6, 306.0), (35.2, 301.8), (49.0, 331.5), (39.4, 337.8),
    (68.4, 379.2), (76.2, 374.2), (94.2, 398.6), (107.3, 402.5), (94.9, 411.7), (145.1, 475.4), (418.4, 259.7),
    (377.8, 207.7), (365.4, 217.3), (345.2, 192.9), (380.6, 164.6), (310.2, 104.5), (241.6, 10.4), (220.8, 29.9),
)
LEFT, RIGHT, DEPTH = OUTLINE[19], OUTLINE[20], 400

# The round hall, read off the orthophoto.
HALL = (135, 327), 84
HALL_EDGE = (159.6, 260), (190, 263), (210, 288), (219, 320), (216, 352), (204, 382), (200, 432.2)
WING_EDGE = (251.5, 190.8), (350.1, 313.6)     # Where the straight wing meets the link.
BOX_FROM = 322        # South of this the ring floats over a void; north of it stands the box.

# Heights in art pixels.
RING_TOP = 50
RING_FLOOR = 31       # Underside of the lower white slab.
SLAB = 4
WING_TOP = 44
LINK_TOP = 34
STOREY = 11
BASE = 4

SLAB_WHITE = "#eceae3"
SLAB_LIGHT = "#f8f7f2"
SLAB_SHADE = "#aeb0ac"
FIN = "#dcddd8"
FIN_SHADE = "#a4a9ab"
GLASS = ("#33434f", "#3d5160", "#2b3843")
GLASS_LIGHT = "#7f9fb4"
TERRACOTTA = "#a3583f"
TERRACOTTA_LIGHT = "#bd6f52"
TERRACOTTA_SHADE = "#7b3f2e"
VOID = "#241f1d"
BRONZE = ("#5b4431", "#7d5c3c", "#9b7546")
PILLAR = "#d6d5cd"
RAIL = "#9aa3a5"
CONCRETE = ("#b6b5ad", "#aeada5", "#c3c2ba", "#9c9b93")
CONCRETE_SHADE = "#83827b"

ROOF = "#c4c3bb"
ROOF_FLECKS = ("#cdccc5", "#bab9b1", "#d5d4cd", "#acaba3")
WING_ROOF = "#adada8"
WING_FLECKS = ("#b8b8b2", "#a1a19c", "#c2c1ba", "#95958f")
JOINT = "#a3a29a"
RIM = "#f4f3ed"
INNER = "#8f8f89"
STEEL = "#8c969b"
STEEL_LIGHT = "#c2cacc"
SKY_GLASS = ("#6d8d98", "#5d7c88", "#84a3ab")
TERRACE = "#c9b79a"
TERRACE_ROW = "#b8a587"
MACHINE = "#d9dad5"
MACHINE_SHADE = "#989c9b"
GREEN = ("#4d8043", "#719f50", "#35603a", "#97bd63")


def arts_college_props(shape, rings, mask):
    """Build the college on its traced outline; [] for any other outline."""
    return _ArtsCollege(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _ring(wall, width, rng, start, stair):
    """The two upper floors: glass behind fins, between two white slabs."""
    top, floor = 0, RING_TOP-RING_FLOOR
    wall.fill(GLASS[0], (0, top, width, floor))
    for x in range(width):
        if (x+start) % 4 == 1:
            wall.fill(rng.choice(GLASS), (x, SLAB+1, 3, floor-2*SLAB))
        if rng.random() < .3:
            wall.fill(GLASS_LIGHT, (x, rng.choice((SLAB+2, SLAB+8)), 1, 2))
    middle = (floor+1)//2
    wall.fill(FIN_SHADE, (0, middle, width, 1))
    if stair and width > 12:                           # An open stair climbs behind the edge.
        for x in range(width):
            y = middle+3-round(5*x/width)
            wall.fill(VOID, (x, y+1, 1, 3))
            wall.fill(RAIL, (x, y, 1, 1))
    for x in range(width):
        if (x+start) % 4 == 0:
            wall.fill(FIN, (x, SLAB, 1, floor-2*SLAB+1))
            if x+1 < width:
                wall.fill(FIN_SHADE, (x+1, SLAB, 1, floor-2*SLAB+1))
    for y in (0, floor-SLAB+1):
        wall.fill(SLAB_WHITE, (0, y, width, SLAB-1))
        wall.fill(SLAB_LIGHT, (0, y, width, 1))
        wall.fill(SLAB_SHADE, (0, y+SLAB-1, width, 1))


def _ring_wall(style, start=0):
    """The ring over the terracotta box, or over the void beside it."""
    def texture(width, rng):
        wall = pygame.Surface((width, RING_TOP), pygame.SRCALPHA)
        _ring(wall, width, rng, start, style == "void")
        y0, tall = RING_TOP-RING_FLOOR, RING_FLOOR
        if style == "void":
            wall.fill(VOID, (0, y0, width, tall))
            for k, color in enumerate(reversed(BRONZE)):       # The curved ceiling catches some light.
                wall.fill(color, (0, y0+k*2, width, 2))
            for _ in range(width//3):
                wall.fill(BRONZE[2], (rng.randrange(width), y0+rng.randint(1, 7), 1, 2))
            for x in range(3, width, 17):
                wall.fill(PILLAR, (x, y0+3, 3, tall-3))
                wall.fill(CONCRETE_SHADE, (x+3, y0+3, 1, tall-3))
            for k in range(4):                                 # Broad steps up to the court.
                wall.fill(CONCRETE[k % 2 and 3], (0, RING_TOP-1-2*k, width, 2))
            wall.fill(RAIL, (0, RING_TOP-13, width, 1))
            return wall
        wall.fill(TERRACOTTA_SHADE, (0, y0, width, tall))
        wall.fill(VOID, (0, y0, width, 2))                     # Shade under the slab.
        for x in range(width):
            step = (x+start) % 7
            if step in (3, 4, 5):
                color = rng.choice(GLASS) if step == 3 else GLASS[1]
                wall.fill(color, (x, y0+5, 1, 8))
                wall.fill(color, (x, y0+15, 1, tall-15-BASE-2))
                if step == 4:
                    wall.fill(GLASS_LIGHT, (x, y0+6, 1, 3))
                    wall.fill(GLASS_LIGHT, (x, y0+17, 1, 3))
            elif step in (0, 1):
                wall.fill(TERRACOTTA_LIGHT if step == 0 else TERRACOTTA, (x, y0+2, 1, tall-BASE-2))
        wall.fill(TERRACOTTA, (0, y0+2, width, 2))
        wall.fill(TERRACOTTA_LIGHT, (0, y0+2, width, 1))
        wall.fill(TERRACOTTA, (0, RING_TOP-BASE-2, width, 2))
        wall.blit(tiles(width, BASE, rng, CONCRETE, 7), (0, RING_TOP-BASE))
        wall.fill(CONCRETE_SHADE, (0, RING_TOP-1, width, 1))
        return wall
    return texture


def _wing_wall(tall, door=False):
    """Fair-faced concrete with bays of tall windows and white blades."""
    def texture(width, rng):
        wall = tiles(width, tall, rng, CONCRETE, 16)
        floors = max(1, (tall-4)//STOREY)
        for floor in range(floors):
            y = tall-floor*STOREY-STOREY+1
            for x in range(3, width-5, 9):
                if (x//9+floor) % 5 == 4:              # A blind panel here and there.
                    continue
                wall.fill(GLASS[2], (x, y, 6, 8))
                wall.fill(rng.choice(GLASS), (x+1, y+1, 4, 7))
                wall.fill(GLASS_LIGHT, (x+1, y+1, 2, 2))
                wall.fill(FIN, (x+6, y, 1, 8))
            wall.fill(CONCRETE[2], (0, y+8, width, 1))
            wall.fill(CONCRETE[3], (0, y+9, width, 1))
        if door:
            x = width//2-6
            wall.fill(TERRACOTTA, (x, tall-13, 14, 13))
            wall.fill(TERRACOTTA_LIGHT, (x, tall-13, 14, 1))
            wall.fill(VOID, (x+2, tall-10, 10, 10))
            wall.fill(GLASS[1], (x+3, tall-9, 8, 9))
            wall.fill(FIN, (x+7, tall-9, 1, 9))
        wall.fill(SLAB_LIGHT, (0, 0, width, 1))
        wall.fill(SLAB_WHITE, (0, 1, width, 2))
        wall.fill(SLAB_SHADE, (0, 3, width, 1))
        wall.fill(CONCRETE_SHADE, (0, tall-1, width, 1))
        return wall
    return texture


def _link_wall(width, rng):
    """The glazed link: tall panes in a white frame over a terracotta plinth."""
    tall = LINK_TOP
    wall = pygame.Surface((width, tall), pygame.SRCALPHA)
    wall.fill(GLASS[0])
    for x in range(0, width, 6):
        for y in range(4, tall-8, 9):
            wall.fill(rng.choice(GLASS), (x+1, y, 5, 8))
            wall.fill(GLASS_LIGHT, (x+1, y+rng.randint(0, 4), 2, 1))
        wall.fill(FIN, (x, 3, 1, tall-9))
    for y in (12, 21):
        wall.fill(FIN_SHADE, (0, y, width, 1))
    wall.fill(TERRACOTTA, (0, tall-8, width, 7))
    wall.fill(TERRACOTTA_LIGHT, (0, tall-8, width, 1))
    for x in range(8, width-6, 19):
        wall.fill(VOID, (x, tall-6, 8, 5))
    wall.fill(SLAB_LIGHT, (0, 0, width, 1))
    wall.fill(SLAB_WHITE, (0, 1, width, 2))
    wall.fill(SLAB_SHADE, (0, 3, width, 1))
    wall.fill(CONCRETE_SHADE, (0, tall-1, width, 1))
    return wall


# -- The building -----------------------------------------------------------

class _ArtsCollege(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, LEFT, RIGHT, DEPTH, RING_TOP+16)
        self.ring = [(pygame.Vector2(p)-shape.bounds.topleft)*ART_SCALE for p in shape.polygons[0]]
        spots = lambda *places: [self.plan(p) for p in places]
        self.roofs = self.share(
            hall=spots((90, 170), (113.7, 204.9), *HALL_EDGE, (206, 445), (140, 500), (-20, 500), (-20, 170)),
            link=spots(WING_EDGE[0], WING_EDGE[1], (360, 326), (190, 460), (150, 262)),
            wing=())

    def heights(self):
        tops = {"hall": RING_TOP, "link": LINK_TOP, "wing": WING_TOP}
        return [(roof, tops[name]) for name, roof in self.roofs.items()]

    def spot(self, x, y, z=0):
        return self.canvas.point(*self.plan((x, y)), z)

    def quad(self, color, *places):
        pygame.draw.polygon(self.canvas.ink, color, [self.spot(*p) for p in places])

    def line(self, color, a, b, width=1):
        pygame.draw.line(self.canvas.ink, color, self.spot(*a), self.spot(*b), width)

    def wall(self, a, b, texture, height, light=1.0, base=0):
        self.stand(self.plan((a[0]-.8, a[1])), self.plan((b[0]+.8, b[1])), texture, height, light, base)

    def split(self, x):
        """A place on the long north front."""
        (x0, y0), (x1, y1) = LEFT, RIGHT
        return x, y0+(y1-y0)*(x-x0)/(x1-x0)

    def build(self):
        self.hall()
        self.link()
        self.wing()
        self.seal([(self.roofs["hall"], RING_TOP)], CONCRETE_SHADE)
        self.seal(self.heights(), CONCRETE[1])
        return self.canvas.props

    def block(self, x, y, w, d, z, tall, front=CONCRETE[1], top=ROOF_FLECKS[2], louvre=False):
        """A box on a roof, square with the north front."""
        a, b = self.plan((x, y))
        self.box(a, a+w, b, b+d, z, tall, top, front, JOINT)
        c = self.canvas
        c.line(RIM, (a, b, z+tall), (a+w, b, z+tall))
        if louvre:
            for k in range(2, tall-1, 2):
                c.line(MACHINE_SHADE, (a+3, b, z+k), (a+w-3, b, z+k))
        self.emit(c.flush_object, a, b, "building-roof")

    def hall(self):
        """The near left wing, whose upper floors curve along the road."""
        c, z, roof = self.canvas, RING_TOP, self.roofs["hall"]
        self.block(66, 262, 40, 22, z, 10, louvre=True)
        self.block(112, 246, 16, 14, z, 7)
        for x, y in ((66, 300), (74, 312), (82, 324)):
            self.block(x, y, 9, 6, z, 4, MACHINE_SHADE, MACHINE)
        self.deck(roof, z, ROOF, ROOF_FLECKS, 30)
        (x0, y0), radius = HALL
        circle = lambda r, a: (x0+r*math.cos(math.radians(a)), y0+r*math.sin(math.radians(a)), z)
        for a in range(0, 360, 6):                     # The round hall's own parapet.
            p, q = circle(radius-12, a), circle(radius-12, a+6)
            self.line(INNER, (p[0], p[1]+1, z), (q[0], q[1]+1, z))
            self.line(RIM, p, q)
        for a in range(0, 360, 30):
            self.line(JOINT, circle(24, a), circle(radius-14, a))
        for r, color in ((22, INNER), (20, SKY_GLASS[0]), (13, SKY_GLASS[1]), (7, SKY_GLASS[2])):
            pygame.draw.polygon(c.ink, color, [self.spot(*circle(r, a)) for a in range(0, 360, 15)])
        for a in range(0, 360, 45):
            self.line(STEEL_LIGHT, circle(7, a), circle(20, a))
        self.roofline(roof, z, RIM, INNER, width=2)
        self.emit(c.flush_roof, z)
        self.wall(LEFT, self.split(201), _ring_wall("box"), RING_TOP)
        start = 0
        for a, b in facing_edges(self.ring):
            if b.x > 146 or min(a.y, b.y) < 220:
                continue
            style = "box" if (a.y+b.y)/2 > BOX_FROM else "void"
            self.wall(a, b, _ring_wall(style, start), RING_TOP, .88 if (b-a).normalize().y > .3 else 1.0)
            start += round(b.x-a.x)
        # Above the link the ring turns the corner into the court.
        curve = HALL_EDGE[3:][::-1]
        for a, b in zip(curve, curve[1:]):
            self.wall(a, b, lambda w, rng: _ring_wall("box")(w, rng).subsurface((0, 0, w, RING_TOP-LINK_TOP)),
                      RING_TOP, .8, LINK_TOP)

    def link(self):
        """The lower piece across the court, with a glass roof on steel trusses."""
        c, z, roof = self.canvas, LINK_TOP, self.roofs["link"]
        for x, y in ((236, 390), (336, 311)):
            self.tree(*self.plan((x, y)), z, 11, ("arts", x))
            self.emit(c.flush_object, *self.plan((x, y)), "building-roof")
        self.deck(roof, z, TERRACE, (TERRACE_ROW, "#d4c4a9"), 26)
        along, inward = self.along, self.inward
        for k in range(0, 200, 6):                     # Boards laid square with the front.
            p = pygame.Vector2(self.split(190))+inward*k
            self.line(TERRACE_ROW, (*p, z), (*(p+along*190), z))
        # The skylight stands between the round hall and the straight wing.
        origin = pygame.Vector2(self.split(246))+inward*26
        place = lambda i, j: tuple(origin+along*i+inward*j)
        wide, deep = 84, 90
        self.quad(INNER, *((*place(i, j), z) for i, j in ((-2, -2), (wide+2, -2), (wide+2, deep+2), (-2, deep+2))))
        for i in range(0, wide, 12):
            for j in range(0, deep-1, 10):
                self.quad(SKY_GLASS[(i//12+j//10*2) % 3], *((*place(i+a, j+b), z+2)
                                                           for a, b in ((0, 0), (12, 0), (12, 10), (0, 10))))
        for i in range(0, wide+1, 12):
            self.line(STEEL_LIGHT, (*place(i, 0), z+2), (*place(i, deep), z+2))
        for j in range(0, deep+1, 10):
            self.line(STEEL, (*place(0, j), z+2), (*place(wide, j), z+2))
        for i in (-16, wide+7):                        # Planters on both sides of it.
            self.quad(CONCRETE[2], *((*place(i+a, b), z+1) for a, b in ((0, 0), (7, 0), (7, deep), (0, deep))))
            for j in range(3, deep, 3):
                u, v = self.spot(*place(i+3.5+self.rng.uniform(-1, 1), j), z+3)
                c.ink.fill(self.rng.choice(GREEN), (u-2, v-1, 4, 2))
                c.ink.fill(GREEN[1], (u-1, v-2, 2, 1))
        self.roofline(roof, z, RIM, INNER, self.roofs["hall"], self.roofs["wing"], width=2)
        self.emit(c.flush_roof, z)
        self.wall(self.split(199), self.split(351), _link_wall, z)

    def wing(self):
        """The straight wing on the far side of the court."""
        c, z, roof = self.canvas, WING_TOP, self.roofs["wing"]
        self.block(330, 246, 26, 18, z, 8, louvre=True)
        self.block(202, 62, 22, 20, z, 9)
        for x, y in ((262, 124), (272, 137), (282, 150), (292, 163)):
            self.block(x, y, 9, 6, z, 4, MACHINE_SHADE, MACHINE)
        self.deck(roof, z, WING_ROOF, WING_FLECKS, 24)
        across = pygame.Vector2(WING_EDGE[1])-pygame.Vector2(WING_EDGE[0])
        across.normalize_ip()
        start = pygame.Vector2(200, 20)
        for k in (28, 62):
            p = start+self.along*k
            self.line(JOINT, (*p, z), (*(p+across*330), z))
        for k in range(20, 330, 32):
            p = pygame.Vector2(OUTLINE[0])+across*k
            self.line(JOINT, (*(p-self.along*30), z), (*(p+self.along*120), z))
        self.roofline(roof, z, RIM, INNER, width=2)
        self.emit(c.flush_roof, z)
        self.wall(self.split(350), RIGHT, _wing_wall(z), z)
        self.wall(*WING_EDGE, _wing_wall(z-LINK_TOP), z, .84, LINK_TOP)
        for a, b in facing_edges(self.ring):
            if a.x > 340 and b.y < 200:                # A recess in the far side.
                self.wall(a, b, _wing_wall(z), z, .94)
            elif a.y < 100 and a.x > 100:              # The two fronts on the court.
                self.wall(a, b, _wing_wall(z, b.x > 230), z, .86)
