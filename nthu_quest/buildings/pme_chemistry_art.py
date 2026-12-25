"""動機化學實驗館: two parallel brick wings and the stair tower that joins them.

References:
- Visitors' photo spheres on Google Maps: March 2020 at 24.79684 N, 120.99564 E
  (the lawn before the north-east front, with the building's name board) and
  2026 at 24.79700 N, 120.99542 E (the same front from its other end),
  24.79674 N, 120.99583 E (the east corner), 24.79633 N, 120.99548 E (the white
  south-east end) and 24.79655 N, 120.99510 E (the south-west side).
- The campus map's own photograph (tour/spring05.jpg) for the split gables.
- The NLSC orthophotos (wmts.nlsc.gov.tw, PHOTO2 and the 2017 to 2023 layers)
  for the roofs and the sheds between the wings.

map.svg turns the campus so that real north faces the lower right, which puts
the north-east front before the viewer:
- Three storeys of dusty pink brick under three gables, each split by a gap that
  is one window wide. The outer slopes come down at both ends of the wing. Rust
  shows on the double doors, and a redder brick porch stands below the middle gap.
- A later single-storey annex in front of the right half, with a latticed gate,
  under dark, red and blue sheets.
- The dark roof: exhaust pipes behind every gable, sheets over its right end.
- The stair tower on the link, and low sheds to either side of it.
- The rear wing: two storeys with a pale, stained roof, a white joint across it,
  round ventilators, and exhaust pipes bent over its whitewashed end.

The ends of both wings run straight away from the viewer, so they are not seen.
Plan x runs along the front and d back into the building, both in art pixels
from the near-left corner.
"""
import pygame

from ..block_art import BlockBuilding, air_conditioner, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (251.0, 0.9), (254.9, 78.3), (161.6, 81.1), (162.3, 95.3), (251.4, 92.8), (255.6, 169.2),
    (249.3, 169.2), (250.0, 184.4), (142.1, 189.7), (141.8, 174.1), (5.7, 176.9), (5.7, 99.9),
    (107.1, 97.7), (106.4, 82.2), (4.2, 82.5), (1.8, 3.0),
)

# Heights in art pixels.
STOREY = 11
HEIGHT = 3*STOREY+4                # The front wing's roof,
CREST = HEIGHT+9                   # ... its gables
EAVE = HEIGHT-5                    # ... and the foot of the slopes at its ends.
SECOND = 2*STOREY+2                # Terraces level with the second floor's ceiling.
ANNEX = 12
SHED = 11
REAR = 28
LANDING, CORE = HEIGHT+5, HEIGHT+11      # The two halves of the stair tower.

# Plan stations, read off the orthophoto and the street views.
WING = 250                         # Length of the front.
END = 13                           # Width of the sloping ends.
GAPS = (31, 125, 219)              # Middles of the three split gables,
GAP = 17                           # ... half the width of a gap
GABLE_D = 14                       # ... and how far the gables run back.
PIPE_X = 137                       # The downpipe where the annex begins.
SPILL = 2                          # The drawn footprint reaches past its traced corners.
BACK = 43                          # The front wing's back wall, away from the link.
PORCH = 109, 136

BRICK = ("#ad908c", "#a08380", "#bfa49e", "#8b6e6c")
PORCH_BRICK = ("#aa7f79", "#9a706b", "#bb918a", "#835d5a")
JOINT = "#8b6e6c"
SHADE = "#927673"
COPING = "#d6bdb2"
COPING_SHADE = "#a68a83"
SLOPE = "#c09b95"
SLOPE_ROW = "#b28c87"
HOLE = "#2f2c2f"
GLASS = ("#4a5357", "#59646a", "#3d4549")
GLINT = "#92a7aa"
CURTAIN = "#c0b99c"
FRAME = "#cbc8bd"
AWNING = "#5b5254"
RUST = "#874a34"
RUST_LIGHT = "#a8634a"
RUST_DARK = "#5d3428"
PIPE = "#dcdcd4"
PIPE_SHADE = "#a3a49e"
IRON = "#6f8a92"
GATE = "#b89d74"
GATE_LIGHT = "#cfb68b"
CONCRETE = "#a79f97"

DECK = "#57555b"
DECK_FLECKS = ("#605e63", "#4e4c52", "#6a676a")
SHADOW = "#434147"
EDGE = "#7a6765"
PALE = "#a3a09e"
PALE_FLECKS = ("#a9a6a4", "#9d9a98", "#96938f", "#aeaba6")
STAINS = ("#928d8a", "#8a8481", "#978b85")
PIPELINE = "#96706a"
WHITE = "#ebe9df"
WHITE_SIDE = "#bab8af"
SKYLIGHT = "#d3dfe0"
CREAM = "#e3ddc0"
CREAM_SIDE = "#b4ad92"
DOME = "#dfe2df"
RED_SHEET = "#b3484a"
RED_TILE = "#a9605a"
BLUE_SHEET = "#4470ae"
GRAY_SHEET = "#a7b0b0"
GREEN_SHEET = "#c3cda6"
RUST_SHEET = "#93665d"
BOARD = "#25272d"
CHALK = "#e6e6e0"

# White exhaust pipes and ventilators on the roofs, as (x, d).
PLANTS = ((52, 24), (102, 22), (148, 22), (197, 22))
DOMES = ((42, 167), (42, 160), (35, 140), (38, 122), (38, 114), (143, 164), (146, 156), (143, 147))
TOWERS = ((55, 64), (112, 120), (128, 138), (188, 197))          # Along the far edge.


def pme_chemistry_props(shape, rings, mask):
    """Build 動機化學實驗館; [] if its footprint has changed."""
    return _Lab(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def gables():
    """(outer foot, outer end, inner end) of each half gable, from left to right."""
    result = []
    for middle in GAPS:
        for side in (-1, 1):
            inner = middle+side*GAP
            end = inner+side*11
            foot = end+side*8
            if not 0 <= foot <= WING:                # The slopes at both ends of the wing.
                foot = 0 if side < 0 else WING
                end = foot-side*10
            result.append((foot, end, inner))
    return result


def skyline(x):
    """How high the front wall reaches at plan station x."""
    for foot, end, inner in gables():
        low = EAVE if foot in (0, WING) else HEIGHT
        if min(end, inner) <= x <= max(end, inner):
            return CREST
        if min(foot, end) <= x <= max(foot, end):
            return round(low+(CREST-low)*abs(x-foot)/abs(end-foot))
    return HEIGHT


def window(wall, x, y, w, h, rng, awning=False):
    """A dark fanlight over sliding panes, on a pale sill."""
    wall.fill(HOLE, (x, y, w, h))
    for left in range(x, x+w-1, 3):
        span = min(2, x+w-left)
        wall.fill(rng.choice(GLASS), (left, y+3, span, h-3))
        roll = rng.random()
        if roll < .25:
            wall.fill(CURTAIN, (left, y+3, span, h-4))
        elif roll < .6:
            wall.fill(GLINT, (left, y+3, 1, 2))
        if left+2 < x+w:
            wall.fill(FRAME, (left+2, y+3, 1, h-3))
    wall.fill(FRAME, (x, y+2, w, 1))
    wall.fill(BRICK[2], (x-1, y+h, w+2, 1))
    if awning:
        wall.fill(AWNING, (x-1, y-1, w+2, 2))


def rust_door(wall, x, w, h, rng):
    """Steel leaves whose paint has mostly turned to rust."""
    top = wall.get_height()-h
    wall.fill(RUST_DARK, (x-1, top-1, w+2, h+1))
    for left in range(x, x+w, 4):
        wall.fill(RUST, (left, top, min(3, x+w-left), h-1))
        for _ in range(3):
            wall.fill(rng.choice((RUST_LIGHT, RUST_DARK)),
                      (left+rng.randrange(2), top+rng.randrange(h-2), 1, rng.randint(1, 2)))
    wall.fill(CONCRETE, (x-1, wall.get_height()-1, w+2, 1))


def front(rng):
    """The whole north-east elevation, its top row at the gables' height."""
    wall = tiles(WING, CREST, rng, BRICK, 24)
    row = lambda z: CREST-z
    second, third = row(2*STOREY)+2, row(3*STOREY)+1
    for middle in GAPS:
        left = middle-GAP
        for x in range(max(0, left), min(WING, middle+GAP)):         # The bay in the gap is set back.
            for y in range(row(HEIGHT), row(STOREY)):
                wall.set_at((x, y), tone(wall.get_at((x, y)), .93))
        wall.fill(SHADE, (left, row(HEIGHT), 1, 2*STOREY+4))
        window(wall, middle-6, third, 13, 7, rng)
        window(wall, middle-6, second, 13, 7, rng, awning=True)
        for side in (-1, 1):                         # The storey below each gable juts out.
            x0, x1 = sorted((middle+side*GAP, middle+side*(GAP+13)))
            x0, x1 = max(0, x0), min(WING, x1)
            wall.fill(COPING, (x0, row(2*STOREY), x1-x0, 1))
            wall.fill(BRICK[2], (x0, row(2*STOREY)+1, 1, STOREY-1))
            wall.fill(JOINT, (x1-1, row(2*STOREY)+1, 1, STOREY-1))
            center = (x0+x1)//2
            window(wall, center-4, third, 8, 7, rng)
            window(wall, center-3, second, 6, 7, rng)
    for x in (68, 81, 163, 176):                     # Wider windows between the gables.
        window(wall, x, third, 10, 7, rng)
        window(wall, x, second, 10, 7, rng)

    # The ground floor, as far as the annex.
    rust_door(wall, 5, 7, 8, rng)
    window(wall, 26, row(9), 10, 6, rng)
    rust_door(wall, 49, 11, 9, rng)
    window(wall, 67, row(9), 11, 6, rng)
    window(wall, 82, row(9), 9, 6, rng)
    for x in (45, 63):                               # Round exhausts in concrete panels.
        wall.fill(CONCRETE, (x-1, row(10), 3, 3))
        wall.fill(HOLE, (x, row(9), 1, 1))
    wall.fill(JOINT, (79, row(HEIGHT)+1, 1, HEIGHT-1))
    wall.fill(PIPE, (80, row(10), 1, 9))
    wall.fill(PIPE, (80, row(10), 3, 1))
    wall.fill(HOLE, (99, row(8), 6, 8))
    x0, x1 = PORCH                                   # Redder piers around the dark porch.
    porch = tiles(x1-x0, 15, rng, PORCH_BRICK, 20)
    for left in (4, 16):
        porch.fill(HOLE, (left, 5, 8, 10))
        porch.fill(tone(GLASS[0], .8), (left+2, 8, 4, 5))
        porch.fill(CONCRETE, (left, 14, 8, 1))
    porch.fill(PORCH_BRICK[2], (0, 0, x1-x0, 1))
    wall.blit(porch, (x0, CREST-15))

    for x, y in ((6, 1), (51, 1), (68, 1), (84, 1), (142, 1), (146, 1), (195, 1), (241, 1)):
        air_conditioner(wall, x, row(STOREY)-1-y, 3)
    wall.fill(PIPE, (150, row(STOREY)-6, 4, 6))      # A tall double unit.
    wall.fill(HOLE, (151, row(STOREY)-5, 1, 1))
    wall.fill(HOLE, (151, row(STOREY)-2, 1, 1))
    for x in (161, 170, 174):                        # Exhausts bent up from the annex.
        wall.fill(PIPE, (x, second+1, 2, 9))
        wall.fill(PIPE_SHADE, (x+1, second+2, 1, 8))
    for x in (65, 163):                              # ... and over the parapet.
        wall.fill(PIPE, (x, row(HEIGHT)-3, 2, 6))
        wall.fill(PIPE_SHADE, (x+1, row(HEIGHT)-2, 1, 5))
    wall.fill(PIPE_SHADE, (PIPE_X, row(HEIGHT)+1, 1, HEIGHT-1))
    for x in range(WING):                            # Cut the skyline and cap it.
        top = row(skyline(x))
        wall.fill((0, 0, 0, 0), (x, 0, 1, top if x not in (65, 66, 163, 164) else top-3))
        if x not in (65, 66, 163, 164):
            wall.fill(COPING, (x, top, 1, 1))
    wall.fill(JOINT, (0, CREST-1, PORCH[0], 1))
    return wall


def annex_front(width, rng):
    """The annex: patched brick, a latticed gate and a unit on a bracket."""
    wall = tiles(width, ANNEX, rng, PORCH_BRICK, 20)
    wall.fill(AWNING, (0, 0, width, 1))
    wall.fill(CONCRETE, (0, 1, 40, 1))
    wall.fill(HOLE, (20, 2, 15, ANNEX-2))
    for x in range(20, 35, 2):
        wall.fill(GATE, (x, 2, 1, ANNEX-3))
    for y in (2, 5, 8, ANNEX-1):
        wall.fill(GATE_LIGHT, (20, y, 15, 1))
    for x in (20, 27, 34):
        wall.fill(GATE_LIGHT, (x, 2, 1, ANNEX-2))
    air_conditioner(wall, 47, 3, 3)
    for x in (42, 74, 79, 95):
        wall.fill(PORCH_BRICK[3], (x, 1, 1, ANNEX-1))
    wall.fill(HOLE, (58, 1, 26, 1))                  # The gap below the loose sheets.
    wall.fill(PORCH_BRICK[3], (0, ANNEX-1, width, 1))
    return wall


def rear_front(width, rng):
    """Two storeys of brick across the yard, with small windows and units."""
    wall = tiles(width, REAR, rng, BRICK, 24)
    wall.fill(COPING, (0, 0, width, 1))
    for k, x in enumerate(range(6, width-8, 13)):
        for y in (5, 17):
            window(wall, x, y, 7 if k % 3 else 5, 7, rng)
            if rng.random() < .3:
                air_conditioner(wall, x+1, y+7, 3)
    for x in range(17, width-4, 39):
        wall.fill(PIPE, (x, 1, 1, REAR-5))
    wall.fill(JOINT, (0, REAR-1, width, 1))
    return wall


def plain(height):
    """Bare brick for the tower and the edges of the low roofs."""
    def wall(width, rng):
        face = tiles(width, height, rng, BRICK, 20)
        face.fill(COPING, (0, 0, width, 1))
        return face
    return wall


# -- The building -----------------------------------------------------------

class _Lab(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[10], OUTLINE[5], 180, CREST+24)
        bend, right = self.plan(OUTLINE[9]), self.plan(OUTLINE[6])
        rear = [self.plan(OUTLINE[k]) for k in (14, 13, 2, 1)]
        self.roofs = self.share(
            annex=((bend[0]-.6, bend[1]), right, (270, right[1]), (270, -30), (bend[0]-.6, -30)),
            # A little nearer than its walls, to take in the last row of the outline.
            rear=((-9, rear[0][1]-3), (rear[1][0], rear[1][1]-3), rear[1], rear[2], (rear[2][0], rear[2][1]-3),
                  (270, rear[3][1]-3), (270, 200), (-9, 200)),
            core=((131, 41), (149, 41), (149, 77), (155, 77), (160, 82), (160, 100), (131, 100)),
            landing=((117, 41), (131, 41), (131, 100), (117, 100)),
            walk=((104, 54), (117, 54), (117, 100), (98, 100), (98, 77), (104, 77)),
            west=((-9, -9), (END, -9), (END, BACK), (-9, BACK)),
            east=((WING-END, -9), (270, -9), (270, BACK), (WING-END, BACK)),
            terrace=((-9, BACK), (76, BACK), (76, 54), (-9, 54)),
            lean_to=((174, BACK), (270, BACK), (270, 54), (174, 54)),
            sheds=((-9, 54), (104, 54), (104, 90), (-9, 90)),
            yard=((149, 54), (270, 54), (270, 100), (149, 100)),
            main=())

    def heights(self):
        tops = {"annex": ANNEX, "rear": REAR, "core": CORE, "landing": LANDING, "walk": SECOND, "west": EAVE,
                "east": EAVE, "terrace": SECOND, "lean_to": SECOND, "sheds": SHED, "yard": SHED, "main": HEIGHT}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def corner_at(self, index):
        return self.plan(OUTLINE[index])

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.name_board()
        self.annex()
        self.front_wall()
        self.crests()
        self.front_roof()
        self.tower()
        self.low_roofs()
        self.rear_wing()
        self.seal(self.heights(), BRICK[0])
        return self.canvas.props

    def front_d(self, x):
        """The traced front bends a little where the annex begins."""
        bend = self.corner_at(9)
        return bend[1]*(x/bend[0] if x < bend[0] else (WING-x)/(WING-bend[0]))

    # -- The front

    def name_board(self):
        """The black board on two posts: 動機化學實驗館, with its English name."""
        c, x0, x1, d = self.canvas, 62, 85, -7
        for x in (x0, x1):
            c.line(BOARD, (x, d, 0), (x, d, 11))
        c.line(BOARD, (x0, d, 11), (x1, d, 11))
        left, top = c.point(x0, d, 9)
        c.ink.fill(BOARD, (left, top, x1-x0+1, 7))
        for k in range(7):
            c.ink.fill(CHALK, (left+2+3*k, top+1, 2, 2))
        c.ink.fill(tone(CHALK, .6), (left+5, top+4, 14, 1))
        self.emit(c.flush_object, (x0+x1)/2, d)

    def annex(self):
        c, z, roof = self.canvas, ANNEX, self.roofs["annex"]
        left, right = self.corner_at(8), self.corner_at(7)
        self.deck(roof, z, AWNING, (tone(AWNING, 1.12), tone(AWNING, .88)), 9)
        self.sheet(RED_SHEET, 136, 162, -17, -5, z)
        self.sheet(tone(RED_SHEET, .86), 174, 181, -8, -2, z)
        self.sheet(BLUE_SHEET, 211, 229, -16, -1, z)
        self.sheet(GRAY_SHEET, 231, 246, -16, -1, z)
        for x in (185, 200):                         # Squat exhaust cowls.
            self.box(x, x+3, -9, -6, z, 3, PIPE, PIPE_SHADE)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.stand((left[0]-SPILL, left[1]), right, annex_front, z)

    def sheet(self, color, x0, x1, d0, d1, z, step=3):
        """Corrugated sheets that drain towards the viewer."""
        self.slab(color, x0, x1, d0, d1, z)
        for x in range(round(x0)+step, round(x1), step):
            self.canvas.line(tone(color, .9), (x, d0, z), (x, d1, z))
        self.canvas.line(tone(color, .75), (x0, d0, z), (x1, d0, z))

    def front_wall(self):
        face, bend = front(self.rng), self.corner_at(9)
        def part(start, base):
            def crop(width, rng):
                wall = pygame.Surface((width, CREST-base), pygame.SRCALPHA)
                for x in range(width):               # The last columns repeat past either end.
                    wall.blit(face, (x, 0), (max(0, min(WING-1, start+x)), 0, 1, CREST-base))
                return wall
            return crop
        self.stand((-SPILL, 0), (bend[0], bend[1]-.6), part(-SPILL, 0), CREST)
        self.stand(bend, (WING, 0), part(round(bend[0]), ANNEX), CREST, 1, ANNEX)
        self.stand(self.corner_at(6), (WING, 0), plain(ANNEX), ANNEX, .95)       # Beyond the annex.

    def crests(self):
        """The gables run back over the roof as short pink-tiled saddles."""
        c = self.canvas
        for foot, end, inner in gables():
            near = self.front_d(max(0, min(WING, inner)))
            if foot in (0, WING):
                continue
            far = near+GABLE_D
            c.face(SLOPE, (foot, near, HEIGHT), (end, near, CREST), (end, far, CREST), (foot, far, HEIGHT))
            for t in (.33, .66):
                x, z = foot+(end-foot)*t, HEIGHT+(CREST-HEIGHT)*t
                c.line(SLOPE_ROW, (x, near, z), (x, far, z))
            self.slab(COPING, min(end, inner), max(end, inner), near, far, CREST)
            self.slab(SLOPE, min(end, inner)+2, max(end, inner)-2, near+2, far-1, CREST)
            self.emit(c.flush_wall, (min(foot, inner), near), (max(foot, inner), near))
        for foot, inner, side in ((0, END, 1), (WING, WING-END, -1)):       # The sloping ends.
            crest = HEIGHT+3
            self.slab(COPING, *sorted((foot+side*10, inner+side)), 0, 8, CREST)
            c.face(SLOPE, (foot-2*side, 0, EAVE), (inner, 0, crest), (inner, BACK, crest), (foot-2*side, BACK, EAVE))
            c.clip(self.columns(), 0)
            for t in (.2, .4, .6, .8):
                x, z = foot+(inner-foot)*t, EAVE+(crest-EAVE)*t
                c.line(SLOPE_ROW, (x, 0, z), (x, BACK, z))
            for t in (.35, .62):                     # The small window in four panes.
                for d in (19, 23):
                    x, z = foot+(inner-foot)*t, EAVE+(crest-EAVE)*t
                    c.ink.fill(HOLE, (*c.point(x, d, z), 2, 3))
            c.line(COPING, (inner, 0, crest), (inner, BACK, crest))
            c.line(COPING, (foot, 0, EAVE), (foot, BACK, EAVE))
            c.line(COPING, (foot, BACK, EAVE), (inner, BACK, crest))
            self.emit(c.flush_wall, (min(foot, inner), 0), (max(foot, inner), 0))

    def columns(self):
        """The outline drawn out upwards, to trim the edges of the ends."""
        result = self.mask.copy()
        for y in range(1, CREST+BACK):
            result.draw(self.mask, (0, -y))
        return result

    def railing(self, a, b, z, height=4, gap=5):
        """Thin posts under a handrail, along the front's direction."""
        c, count = self.canvas, max(1, round(abs(b[0]-a[0])/gap))
        for k in range(count+1):
            x, d = a[0]+(b[0]-a[0])*k/count, a[1]+(b[1]-a[1])*k/count
            c.line(IRON, (x, d, z), (x, d, z+height))
        c.line(tone(IRON, 1.15), (*a, z+height), (*b, z+height))

    def front_roof(self):
        c, roof, z = self.canvas, self.roofs["main"], HEIGHT
        halves = gables()
        for (_, _, a), (_, _, b) in zip(halves[::2], halves[1::2]):          # Rails across the gaps,
            self.railing((a+1, 2), (b-1, 2), z)
            self.emit(c.flush_wall, (a, 2), (b, 2))
        for (a, _, _), (b, _, _) in zip(halves[1:-1:2], halves[2::2]):       # ... and between gables.
            self.railing((a+1, 2), (b-1, 2), z)
            self.emit(c.flush_wall, (a, 2), (b, 2))

        self.deck(roof, z, DECK, DECK_FLECKS, 12)
        self.blotch(120, 34, z, 9, (tone(DECK, 1.25), "#6d655f"), 70)
        self.blotch(70, 28, z, 8, DECK_FLECKS, 40)
        self.roofline(roof, z, COPING_SHADE, EDGE, self.roofs["west"], self.roofs["east"], self.roofs["core"],
                      self.roofs["landing"], width=1)
        for x, d in ((20, 9), (20, 28)):             # White pipes in the left corner.
            c.line(PIPE, (x, d, z+2), (x, d+9, z+2), 2)
            c.line(PIPE, (x-4, d, z+2), (x, d, z+2), 2)
        c.line(PIPE_SHADE, (163, 5, z), (163, 25, z))
        c.line(PIPE_SHADE, (76, 16, z), (76, 41, z))
        self.sheet(GRAY_SHEET, 211, 224, 5, 41, z+2)
        self.sheet(CREAM, 225, 236, 3, 41, z+3, 5)
        for x, d in ((112, 26), (121, 30), (132, 24), (158, 12), (88, 12)):
            self.unit(x, d, z)
        for x, d in PLANTS:
            self.exhausts(x, d, z)
        self.emit(c.flush_roof, z)

    def exhausts(self, x, d, z):
        """Pipes that rise behind a gable and bend away over the roof."""
        c, rng = self.canvas, self.rng
        self.slab(SHADOW, x-8, x+9, d-4, d+2, z)
        for dx, lean in ((-6, -3), (-1, 0), (4, 3)):
            reach = rng.randint(5, 9)
            for color, shift, up in ((SHADOW, 1, 0), (PIPE_SHADE, 1, 2), (PIPE, 0, 3)):
                c.line(color, (x+dx+shift, d-3, z+up), (x+dx+shift, d+reach-3, z+up))
                c.line(color, (x+dx+shift, d+reach-3, z+up), (x+dx+shift+lean, d+reach, z+up))
        self.unit(x-7, d-4, z)
        self.unit(x+1, d-4, z)

    # -- The link and the low roofs

    def tower(self):
        c = self.canvas
        for name, z, x0, x1 in (("core", CORE, 131, 149), ("landing", LANDING, 117, 131)):
            roof = self.roofs[name]
            self.deck(roof, z, DECK, DECK_FLECKS, 12)
            self.roofline(roof, z, COPING, COPING_SHADE)
            if name == "core":
                self.dome(138, 80, z)
                self.dome(133, 60, z)
                self.unit(139, 56, z)
            self.emit(c.flush_roof, z)
            self.stand((x0, 41), (x1, 41), plain(z-HEIGHT), z, .95, HEIGHT)

    def low_roofs(self):
        """What the front wing leaves in sight of the terraces and sheds."""
        c, roofs = self.canvas, self.roofs
        self.deck(roofs["walk"], SECOND, SLOPE, (SLOPE_ROW, tone(SLOPE, 1.06)), 9)
        self.roofline(roofs["walk"], SECOND, COPING, COPING_SHADE, width=1)
        self.emit(c.flush_roof, SECOND)
        self.railing((1, 53), (75, 53), SECOND)
        self.emit(c.flush_wall, (1, 53), (75, 53))
        self.deck(roofs["terrace"], SECOND, RED_TILE, (tone(RED_TILE, 1.1), tone(RED_TILE, .9)), 9)
        self.deck(roofs["lean_to"], SECOND, WHITE, (WHITE_SIDE, tone(WHITE, .93)), 14)
        self.emit(c.flush_roof, SECOND)
        self.sheet(RED_TILE, -3, 57, 54, 80, SHED, 6)
        self.sheet(GRAY_SHEET, 57, 106, 54, 80, SHED)
        c.clip(roofs["sheds"], SHED)
        self.emit(c.flush_roof, SHED)
        self.slab(DECK, 145, 190, 54, 95, SHED)
        self.sheet(RUST_SHEET, 188, 210, 54, 80, SHED)
        self.sheet(GREEN_SHEET, 210, 256, 54, 80, SHED, 4)
        c.clip(roofs["yard"], SHED)
        self.emit(c.flush_roof, SHED)

    # -- The rear wing

    def rear_wing(self):
        c, roof, z, rng = self.canvas, self.roofs["rear"], REAR, self.rng
        self.deck(roof, z, PALE, PALE_FLECKS, 16)
        for x, d, size, count in ((70, 160, 14, 90), (100, 120, 13, 80), (30, 130, 10, 50), (180, 150, 15, 90),
                                  (215, 125, 12, 70), (165, 118, 9, 50), (120, 100, 7, 50)):
            self.blotch(x, d, z, size, STAINS, count)
        for x in range(50, 240, 24):                 # Mends in the waterproofing.
            c.line(PALE_FLECKS[1], (x+rng.randint(-3, 3), 104, z), (x, 166, z))
        for a, b in (((76, 152), (243, 152)), ((76, 152), (76, 140)), ((45, 140), (76, 140)), ((174, 152), (174, 128)),
                     ((199, 152), (199, 122)), ((241, 152), (241, 118)), ((48, 157), (130, 157))):
            c.line(PIPELINE, (*a, z), (*b, z))
        self.slab(PALE_FLECKS[2], 137, 139, 96, 172, z)
        self.slab(WHITE, 133, 137, 94, 172, z)       # The joint between the two halves.
        self.roofline(roof, z, COPING_SHADE, tone(PALE, .82), self.roofs["core"], self.roofs["landing"], width=1)
        left = self.corner_at(14)[0]
        c.line(WHITE, (left+1, 96, z), (left+1, 173, z), 2)      # The whitewashed end.
        for x0, x1 in TOWERS:                        # Brick piers above the south-west side.
            self.box(x0, x1, 168, 173, z, 5, COPING, BRICK[0], STAINS[1])
        self.box(12, 40, 98, 110, z, 4, SKYLIGHT, WHITE_SIDE, STAINS[1])
        c.line(WHITE_SIDE, (30, 98, z+4), (30, 110, z+4))
        self.box(138, 142, 98, 118, z, 3, WHITE, WHITE_SIDE, STAINS[1])
        self.box(194, 217, 98, 110, z, 4, CREAM, CREAM_SIDE, STAINS[1])
        self.duct_tree(z)
        for d in (141, 144, 147, 150, 117, 120, 123):            # Bent over the end wall.
            self.duct((left-2, d), (left+13, d), z)
        for d in (143, 119):
            self.box(left+10, left+14, d-2, d+9, z, 4, WHITE, WHITE_SIDE, STAINS[1])
        for x in (170, 175, 187, 191, 222, 227):
            self.duct((x, 95), (x, 95+rng.randint(9, 15)), z)
        for x in (201, 206, 211):
            self.duct((x, 158), (x, 170), z)
        for x, d in sorted(DOMES, key=lambda p: -p[1]):
            self.dome(x, d, z)
        self.emit(c.flush_roof, z)
        self.railing((70, 173), (108, 173), z)
        self.railing((142, 173), (184, 173), z)
        self.emit(c.flush_roof, z)
        near = [self.corner_at(k) for k in (14, 13, 2, 1)]
        end = self.corner_at(15)
        self.stand((end[0]-SPILL, end[1]), (near[0][0]-1, near[0][1]), lambda w, rng: self.whitewash(w), z)
        a, b = ((x, d-.8) for x, d in near[:2])      # Down to the last row of the outline.
        self.stand(a, b, rear_front, z, .92)
        self.stand(near[1], near[2], plain(z), z, .85)
        self.stand(near[2], (near[3][0]+SPILL, near[3][1]-.6), rear_front, z, .92)

    @staticmethod
    def whitewash(width):
        wall = pygame.Surface((width, REAR), pygame.SRCALPHA)
        wall.fill(WHITE)
        wall.fill(WHITE_SIDE, (0, REAR//2, width, 1))
        return wall

    def duct(self, a, b, z):
        """One pale pipe held just above the roof."""
        self.canvas.line(STAINS[1], (a[0]+1, a[1]-1, z), (b[0]+1, b[1]-1, z))
        self.canvas.line(PIPE_SHADE, (*a, z+2), (*b, z+2))
        self.canvas.line(WHITE, (*a, z+3), (*b, z+3))

    def duct_tree(self, z):
        """The branching exhaust near the middle of the roof."""
        for a, b in (((78, 112), (78, 131)), ((66, 114), (78, 114)), ((78, 111), (90, 111)), ((66, 98), (66, 114)),
                     ((70, 96), (70, 114)), ((85, 96), (85, 111)), ((90, 96), (90, 111)), ((63, 98), (63, 118))):
            self.duct(a, b, z)
        self.box(75, 81, 129, 134, z, 4, WHITE, WHITE_SIDE, STAINS[1])

    def dome(self, x, d, z):
        """A round spinning ventilator."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        pygame.draw.ellipse(ink, STAINS[1], (u-1, v-1, 7, 3))
        pygame.draw.ellipse(ink, PIPE_SHADE, (u-2, v-5, 6, 6))
        pygame.draw.ellipse(ink, DOME, (u-2, v-5, 5, 4))
        ink.fill("#ffffff", (u-1, v-4, 1, 1))
