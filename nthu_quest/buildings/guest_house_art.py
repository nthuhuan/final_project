"""清華會館: a stepped guest house of grey concrete under brick-red roof decks.

References:
- Google Street View, April 2026, at 24.79818 N, 120.99180 E (yaw 255), which
  looks over the roofs of 光復路二段155巷 at the back and the east end. This is
  the side the game shows.
- Google Street View, July 2017, at 24.79773 N, 120.99128 E and 24.79779 N,
  120.99108 E: the foot of the east end and its steps, and the front.
- The university's campus map photograph (清華會館, https://campusmap.cc.nthu.edu.tw)
  and a visitor's photograph from July 2020: the sign and the doves in front.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.
  Its outline matches the traced footprint within a metre.

map.svg turns the campus so that real north faces the lower right and real east
the lower left, which leaves the street front out of sight:
- The heights climb inwards. From the elevation angles in the 2026 photograph
  the end wings have six storeys, the shoulders seven, the long red terrace
  eight and the two bays at the back nine, below a white lift house with rails.
- Each bay has two glazed corner rooms at the top and open balconies below.
  A deep slot with the tall stair windows parts the two bays.
- Seams mark every window head and sill on the bare concrete. A yellow gas pipe
  climbs the east end.
- Trees hide the lowest floors at the back in every photograph; the barred
  windows there repeat the ones on the other sides.
- The timber sign wall and the flock of white doves stand on the street side.
  They get their own occluder, like the pavilion of 工程一館, and show when the
  building fades. The sign is turned round so that it reads from the viewer's
  side, and stands closer to the wall than it does in reality.

Plan x runs west along the back and d runs south into the building, both in art
pixels from the north-east corner.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (27.8, 122.06), (58.4, 109.16), (61.9, 116.23), (133.9, 86.18), (130.3, 79.1), (160.7, 66.55),
    (151.4, 46.05), (158.8, 42.7), (143.4, 6.45), (135.1, 9.45), (131.9, 0.97), (110.0, 10.16),
    (112.7, 15.82), (40.0, 45.52), (37.9, 40.39), (0.4, 56.48),
)

# Plan stations read off the orthophoto.
BAY = 33.4, 111.4     # The two bays stand out between these stations,
SLOT = 65.5, 80.5     # ... parted by the stair slot,
SLOT_DEPTH = 4.5
BAY_DEPTH = 18
TOWER = 48, 98, -3.5, 34       # The lift house: x to x, d to d,
PERGOLA = 49                   # ... and the glazed frame behind it, to this d.
TERRACE = 38, 33, 59           # The terrace narrows at this x beyond this d, and ends here.
WINGS = 20, 126                # The end wings lie outside these stations.
SIGN = 41.5, 99, 74            # The sign wall: x to x, and its d.
DOVES = 113, 71

# Heights in art pixels.
STOREY = 10
PLINTH = 2
PARAPET = 4


def level(storeys):
    """The top of the parapet above so many storeys."""
    return PLINTH+storeys*STOREY+PARAPET


WING_TOP, SHOULDER_TOP, TERRACE_TOP = level(6), level(7), level(8)
BAY_TOP = level(9)-1
TOWER_TOP = BAY_TOP+12
PERGOLA_TOP = TOWER_TOP-3
RAIL = 5
SIGN_TOP = 17
DOVES_TOP = 34

CONCRETE = "#a19e95"
BAY_CONCRETE = "#b8b5ac"      # The bays are paler than the walls beside them.
RIM = "#c9c5b9"
RIM_SHADE = "#837f76"
UNDERSIDE = "#5f5d58"
VOID = "#3f4245"
FRAME = "#e6e5de"
GLASS = ("#5d6d74", "#6c7d83", "#52616a")
GLINT = "#a9bfc6"
CURTAIN = "#c3c5ba"
GRID_GLASS = "#7fa3a4"
STAIR_GLASS = ("#4d5046", "#57584a", "#474b45")
MULLION = "#8d8357"
BALCONY = "#c0bdb3"
STEEL = "#b9bfbd"
STEEL_SHADE = "#88908f"
YELLOW = "#c9a233"
YELLOW_SHADE = "#9c7f33"
DRAIN = "#8b887f"
DOOR = "#dfe3df"

DECK = "#c9796a"
DECK_FLECKS = ("#d08575", "#c07163", "#c8806f", "#b96d60")
DECK_STAINS = ("#b56c60", "#a9675c", "#bd7a6b")
GREEN = "#5b7466"
GREEN_FLECKS = ("#647e6f", "#536b5e", "#5f7869")
WHITE = "#e2dccf"
WHITE_FLECKS = ("#ebe6da", "#d5cec0", "#dad4c6", "#cbc3b4")
WHITE_STAINS = ("#c5bdae", "#b8b0a2", "#cfc7b9")
SKYLIGHT = ("#93a69c", "#879a92", "#a0b2a8")
PAVING = "#9b978d"
LEAVES = ("#4d6b3d", "#64824a", "#38512f", "#7d985a")

TIMBER = "#7a4a3a"
TIMBER_SHADE = "#5d382d"
TIMBER_LIGHT = "#8d5a47"
LETTER = "#e4e5e0"
LETTER_SHADE = "#3f2822"
DOVE = "#f4f5f2"
DOVE_SHADE = "#bcc4c8"


def guest_house_props(shape, rings, mask):
    """Build 清華會館 on its outline; [] if the footprint has changed."""
    return _GuestHouse(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _foot(height, storey):
    """The row a storey stands on, on a wall that ends at the pavement."""
    return height-PLINTH-storey*STOREY


def _concrete(width, height, rng, base=CONCRETE, ground=0):
    """Bare concrete with a seam at every window head and sill.

    ``height`` counts from the pavement; the wall itself starts at ``ground``.
    """
    rows = height-ground
    wall = pygame.Surface((width, rows), pygame.SRCALPHA)
    wall.fill(base)
    flecks = tone(base, 1.05), tone(base, .95), tone(base, .92)
    for _ in range(width*rows//13):
        wall.fill(rng.choice(flecks), (rng.randrange(width), rng.randrange(rows), rng.randint(1, 3), 1))
    for storey in range(10):
        foot = _foot(height, storey)
        for y, amount in ((foot-3, .87), (foot-9, .91)):
            if y > PARAPET:
                wall.fill(tone(base, amount), (0, y, width, 1))
    for _ in range(max(1, width//4)):                   # Rain runs down from the coping.
        wall.fill(tone(base, rng.uniform(.8, .9)), (rng.randrange(width), 2, 1, rng.randint(3, 9)))
    wall.fill(RIM, (0, 0, width, 2))
    wall.fill(RIM_SHADE, (0, 2, width, 1))
    return wall


def _window(wall, x, y, w, h, rng, leaf=2):
    """Sliding leaves in a white frame, over a sill that leaves a stain."""
    base = wall.get_at((x, min(wall.get_height()-1, y+h+1)))
    wall.fill(tone(base, .84), (x, y+h, w, 1))
    wall.fill(FRAME, (x, y, w, h))
    for left in range(x+1, x+w-1, leaf+1):
        wide = min(leaf, x+w-1-left)
        wall.fill(rng.choice(GLASS), (left, y+1, wide, h-2))
        chance = rng.random()
        if chance < .3:
            wall.fill(CURTAIN, (left, y+1, 1, h-2))
        elif chance < .75:
            wall.fill(GLINT, (left, y+1, 1, h//2-1))


def _small_window(wall, x, y, rng):
    """Four panes behind a white cross."""
    _window(wall, x, y, 5, 6, rng, 1)
    wall.fill(FRAME, (x, y+3, 5, 1))


def _tall_pane(wall, x, y, h, rng):
    """A window on a wall so steep that only three columns of it show."""
    wall.fill(FRAME, (x, y, 3, h))
    wall.fill(rng.choice(GLASS), (x+1, y+1, 1, h-2))
    wall.fill(rng.choice((GLASS[2], GLINT, CURTAIN)), (x+2, y+1, 1, h-2))


def _barred(wall, x, y, w, h):
    """A ground-floor window behind a white grid."""
    wall.fill(FRAME, (x, y, w, h))
    for left in range(x+1, x+w-1, 2):
        for top in range(y+1, y+h-1, 2):
            wall.fill(GRID_GLASS, (left, top, 1, 1))


def _loggia(wall, x, foot, w, rng, cooler=None):
    """An open balcony: shade, a thin rail and a pale concrete front."""
    top = foot-STOREY
    wall.fill(VOID, (x, top+1, w, 5))
    wall.fill(UNDERSIDE, (x, top+1, w, 1))
    wall.fill("#565b5e", (x+w//2, top+2, max(1, w//4), 4))          # The door behind,
    if cooler is not None:                                          # ... and the outdoor units.
        wall.fill(AC, (x+cooler, top+2, 3, 2))
        wall.fill(AC_FAN, (x+cooler+1, top+3, 1, 1))
        wall.fill(AC_SHADE, (x+cooler, top+4, 3, 1))
    wall.fill(STEEL, (x, top+5, w, 1))
    wall.fill(BALCONY, (x, top+6, w, 4))
    wall.fill(tone(BALCONY, .86), (x, top+9, w, 1))


def _flank_front(mirrored=False):
    """The wall beside a bay: a column of windows, a drain and shaded balconies."""
    def wall(width, rng):
        height = TERRACE_TOP
        image = _concrete(width, height, rng)
        for storey in range(8):
            foot = _foot(height, storey)
            if storey:
                _window(image, 9, foot-9, 7, 6, rng)
                _loggia(image, width-5, foot, 5, rng, 0 if storey % 3 else None)
            else:
                _barred(image, 8, foot-9, 9, 7)
        image.fill(DRAIN, (width-7, 3, 1, height-3))
        return pygame.transform.flip(image, True, False) if mirrored else image
    return wall


def _bay_front(width, rng):
    """The eastern bay: glazed corner rooms, open balconies and small windows."""
    height = BAY_TOP
    wall = _concrete(width, height, rng, BAY_CONCRETE)
    for storey in range(9):
        foot = _foot(height, storey)
        if storey >= 7:
            _window(wall, 0, foot-9, 13, 6, rng, 3)
        elif storey:
            _loggia(wall, 0, foot, 13, rng, 1+storey % 3)
        else:
            _barred(wall, 1, foot-9, 11, 7)
        if 0 < storey < 8:
            _small_window(wall, 20, foot-9, rng)
    return wall


def _west_bay_front(width, rng):
    """The western bay: small corner windows, and balconies at the far side."""
    height = BAY_TOP
    wall = _concrete(width, height, rng, BAY_CONCRETE)
    for storey in range(9):
        foot = _foot(height, storey)
        if 0 < storey < 8:
            _small_window(wall, 0, foot-9, rng)
        if storey >= 7:
            _window(wall, 13, foot-9, 10, 6, rng)
        elif storey:
            _loggia(wall, 12, foot, 12, rng, 1+(storey+1) % 3)
        else:
            _barred(wall, 13, foot-9, 9, 7)
    return wall


def _bay_side(corner):
    """The narrow return of a bay; ``corner`` rooms carry their glass round it."""
    def wall(width, rng):
        height = BAY_TOP
        image = _concrete(width, height, rng, BAY_CONCRETE)
        for storey in range(1, 9):
            y = _foot(height, storey)-9
            if corner and storey < 7:
                image.fill(VOID, (0, y, width, 6))
                image.fill(STEEL, (0, y+4, width, 1))
            elif corner or storey < 8:
                image.fill(FRAME, (0, y, width, 6))
                image.fill(GLASS[0], (0, y+1, max(1, width-1), 4))
        return image
    return wall


def _stair_wall(width, rng):
    """The back of the slot: tall stair windows with yellowed mullions."""
    height = TOWER_TOP
    wall = _concrete(width, height, rng, tone(CONCRETE, .86))
    for storey in range(1, 9):
        foot = _foot(height, storey)
        for x in range(3, width-3):
            wall.fill(rng.choice(STAIR_GLASS), (x, foot-9, 1, 8))
        for x in range(3, width-2, 3):
            wall.fill(MULLION, (x, foot-9, 1, 8))
        wall.fill(DRAIN, (2, foot-1, width-4, 1))
    foot = _foot(height, 0)                             # A back door under a small slab.
    wall.fill(RIM, (2, foot-10, width-4, 2))
    wall.fill(VOID, (3, foot-8, width-6, 8))
    wall.fill(DOOR, (4, foot-7, 3, 7))
    wall.fill(GLASS[1], (5, foot-6, 1, 3))
    return wall


def _tower_wall(window=None):
    """The lift house, with one little window."""
    def wall(width, rng):
        image = _concrete(width, TOWER_TOP, rng, tone(CONCRETE, .97), BAY_TOP)
        if window is not None:
            x = round(window*width)
            image.fill(FRAME, (x, 5, 4, 5))
            image.fill(GLASS[2], (x+1, 6, 2, 3))
        return image
    return wall


def _east_end(width, rng):
    """The six-storey end: stair windows, a stack of coolers and a gas pipe."""
    height = WING_TOP
    wall = _concrete(width, height, rng)
    for storey in range(6):
        foot = _foot(height, storey)
        if storey:
            _tall_pane(wall, 5, foot-9, 7, rng)
        else:                                           # The door at the top of the steps.
            wall.fill(DOOR, (5, foot-10, 4, 8))
            wall.fill(GRID_GLASS, (6, foot-9, 1, 6))
            wall.fill(GRID_GLASS, (8, foot-9, 1, 6))
        wall.fill(VOID, (9, foot-8, 3, 5))
        wall.fill(AC, (9, foot-7, 2, 2))
        wall.fill(AC_SHADE, (9, foot-5, 2, 1))
        wall.fill(BALCONY, (9, foot-3, 3, 2))
        wall.fill(YELLOW_SHADE, (13, foot-8, 1, 6))
    return wall


def _east_flank(width, rng):
    """The eight-storey corner: folded windows and the long yellow pipe."""
    height = TERRACE_TOP
    wall = _concrete(width, height, rng)
    for storey in range(1, 8):
        foot = _foot(height, storey)
        _tall_pane(wall, 2, foot-9, 5, rng)
    wall.fill(tone(CONCRETE, .82), (6, 3, 1, height-3))
    wall.fill(YELLOW, (9, 3, 1, height-3))
    for storey in range(8):
        wall.fill(YELLOW_SHADE, (9, _foot(height, storey)-5, 1, 1))
    return wall


def _step_wall(height, ground, cooler=False, base=CONCRETE):
    """A plain wall that rises from a lower roof."""
    def wall(width, rng):
        image = _concrete(width, height, rng, base, ground)
        if cooler and image.get_height() > 8:
            image.fill(AC, (width-5, 5, 3, 3))
            image.fill(AC_FAN, (width-4, 6, 1, 1))
            image.fill(AC_SHADE, (width-5, 8, 3, 1))
        return image
    return wall


def _pergola_side(width, rng):
    """White posts around open shade."""
    wall = pygame.Surface((width, PERGOLA_TOP-TERRACE_TOP), pygame.SRCALPHA)
    wall.fill(UNDERSIDE)
    wall.fill(WHITE, (0, 0, width, 3))
    for x in range(0, width, 4):
        wall.fill(WHITE_STAINS[0], (x, 3, 1, wall.get_height()-3))
    return wall


def _sign_wall(width, rng):
    """Timber slats, dark between the boards."""
    wall = pygame.Surface((width, SIGN_TOP), pygame.SRCALPHA)
    wall.fill(TIMBER)
    for y in range(1, SIGN_TOP, 2):
        wall.fill(TIMBER_SHADE, (0, y, width, 1))
    for _ in range(width):
        wall.fill(TIMBER_LIGHT, (rng.randrange(width), rng.randrange(0, SIGN_TOP, 2), rng.randint(2, 5), 1))
    wall.fill(TIMBER_LIGHT, (0, 0, width, 1))
    return wall


# The name on the sign as bitmaps, independent of system fonts.
GLYPHS = (
    (1040, 766, 16, 1148, 528, 511, 126, 578, 638, 1090, 1158),              # 清
    (260, 2015, 260, 1022, 292, 1967, 292, 2047, 32, 1022, 32),              # 華
    (112, 136, 372, 1539, 1022, 682, 1022, 260, 508, 260, 508),              # 會
    (776, 1215, 833, 2046, 1186, 1982, 1184, 1982, 1314, 1442, 1727),        # 館
)

# A dove in flight, seen from three sides: # is lit and - is shaded.
BIRDS = (
    ("#...##", ".####-", "..##-.", ".#-..."),
    ("##...", ".##-#", "..##.", "..-#."),
    (".#..#", "####-", ".-##.", "...-."),
)


# -- The building -----------------------------------------------------------

class _GuestHouse(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[0], OUTLINE[5], 71, TOWER_TOP+RAIL+4)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far = 200
        left, right = BAY
        s0, s1 = SLOT
        t0, t1, near, back = TOWER
        x, deep, end = TERRACE
        self.roofs = self.share(
            slot=((s0, -far), (s1, -far), (s1, SLOT_DEPTH), (s0, SLOT_DEPTH)),
            tower=((t0, near), (t1, near), (t1, back), (t0, back)),
            pergola=((t0, back), (t1, back), (t1, PERGOLA), (t0, PERGOLA)),
            bay=((left, -far), (s0, -far), (s0, BAY_DEPTH), (left, BAY_DEPTH)),
            west_bay=((s1, -far), (right, -far), (right, BAY_DEPTH), (s1, BAY_DEPTH)),
            garden=((right, -far), (far, -far), (far, deep), (right, deep)),
            terrace=((-far, -far), (right, -far), (right, end), (x, end), (x, deep), (-far, deep)),
            shoulder=((WINGS[0], 0), (WINGS[1], 0), (WINGS[1], far), (WINGS[0], far)),
            wings=())

    def heights(self):
        tops = {"slot": PLINTH, "tower": TOWER_TOP, "pergola": PERGOLA_TOP, "bay": BAY_TOP, "west_bay": BAY_TOP,
                "garden": TERRACE_TOP, "terrace": TERRACE_TOP, "shoulder": SHOULDER_TOP, "wings": WING_TOP}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.steps()
        self.planting()
        self.bays()
        self.slot()
        self.flanks()
        self.lift_house()
        self.terraces()
        self.south_side()
        self.seal(self.heights(), tone(CONCRETE, .85))
        self.forecourt()
        return self.canvas.props

    # -- Beside the walls

    def steps(self):
        """The concrete stair up to the east door, with its steel rail."""
        c = self.canvas
        for k in range(4):                              # From the landing down to the street.
            self.box(-6, -.5, 47+3*k, 50+3*k, 0, 4-k, RIM, RIM_SHADE)
        self.box(-6, -.5, 40, 47, 0, 5, RIM, RIM_SHADE)
        for a, b in (((-6, 40, 10), (-6, 47, 10)), ((-6, 47, 10), (-6, 58, 5))):
            c.line(STEEL, a, b)
        for d, z in ((40, 5), (47, 5), (58, 0)):
            c.line(STEEL_SHADE, (-6, d, z), (-6, d, z+5))
        self.emit(c.flush_wall, (-6, 59), (-6, 40))

    def planting(self):
        """Low shrubs along the back, where the wood comes up to the wall."""
        c = self.canvas
        for x, d, size in ((4, -3, 8), (24, -3, 9), (30, -4, 7), (49, -11, 8), (56, -11, 9), (86, -11, 8),
                           (106, -11, 9), (118, -3, 8), (139, -3, 9)):
            self.shrub(x, d, size, 0, LEAVES)
            self.emit(c.flush_object, x, d)

    # -- Pieces

    def bays(self):
        """Two nine-storey bays under flat eaves."""
        c, z = self.canvas, BAY_TOP
        (left, right), (s0, s1) = BAY, SLOT
        near = self.corners[2].y
        for name, a, b, front, corner in (("bay", left, s0, _bay_front, True),
                                          ("west_bay", s1, right, _west_bay_front, False)):
            roof = self.roofs[name]
            self.deck(roof, z, WHITE, WHITE_FLECKS, 12)
            if corner:
                self.slab(DECK, a+3, a+11, near+5, 8, z)
                self.blotch(a+8, 4, z, 4, DECK_STAINS, 12)
            else:
                self.slab(DECK, b-9, b-3, near+5, 8, z)
            self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["tower"], self.roofs["slot"])
            self.emit(c.flush_roof, z)
            self.stand((a, near), (b, near), front, z, .95)
            self.stand((a, 0 if corner else SLOT_DEPTH), (a, near), _bay_side(corner), z)
        # Above the terrace the eastern bay shows its whole side.
        self.stand((left, BAY_DEPTH), (left, 0), _step_wall(z, TERRACE_TOP, base=BAY_CONCRETE), z, 1, TERRACE_TOP)

    def slot(self):
        c, roof, (s0, s1) = self.canvas, self.roofs["slot"], SLOT
        near = self.corners[2].y
        c.stamp(roof, PLINTH, PAVING)
        self.scatter(roof, PLINTH, (tone(PAVING, 1.08), tone(PAVING, .9)), 8)
        self.emit(c.flush_roof, PLINTH)
        self.stand((s0, near), (s1, near), lambda w, rng: _plain(w, PLINTH, RIM_SHADE), PLINTH, .95)
        self.stand((s0, SLOT_DEPTH), (s1, SLOT_DEPTH), _stair_wall, TOWER_TOP, .82)

    def flanks(self):
        """The eight-storey walls on either side of the bays."""
        beyond = pygame.Vector2(1.3, 0)                 # Close the last column at the corners.
        self.stand((0, 0), self.corners[1]+beyond, _flank_front(), TERRACE_TOP, .95)
        self.stand((0, TERRACE[1]), (0, 0), _east_flank, TERRACE_TOP)
        self.stand(self.corners[4], self.corners[5], _flank_front(True), TERRACE_TOP, .95)
        self.stand(self.corners[6], self.corners[7], _step_wall(TERRACE_TOP, 0), TERRACE_TOP, .95)

    def rail(self, z, *path):
        """Steel bars along the edge of a roof."""
        c = self.canvas
        for a, b in zip(path, path[1:]):
            a, b = pygame.Vector2(a), pygame.Vector2(b)
            count = max(1, round(a.distance_to(b)/3))
            for k in range(count+1):
                p = a.lerp(b, k/count)
                c.line(STEEL_SHADE, (*p, z), (*p, z+RAIL-1))
            c.line(STEEL, (*a, z+RAIL), (*b, z+RAIL))

    def lift_house(self):
        """White waterproofing round the slot, railed along its edges."""
        c, roof, z = self.canvas, self.roofs["tower"], TOWER_TOP
        x0, x1, near, back = TOWER
        s0, s1 = SLOT
        edge = near+1
        for path in (((x0+1, back), (x0+1, edge), (s0-1, edge), (s0-1, SLOT_DEPTH+1), (s1+1, SLOT_DEPTH+1),
                      (s1+1, edge), (x1-1, edge)),):
            self.rail(z, *path)
        self.emit(c.flush_wall, (x0, near), (x1, near))
        self.deck(roof, z, WHITE, WHITE_FLECKS, 14)
        for x, d, size, count in ((57, 20, 5, 30), (88, 24, 6, 34), (74, 26, 7, 30), (90, 6, 4, 16)):
            self.blotch(x, d, z, size, WHITE_STAINS, count)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["pergola"], width=1)
        self.emit(c.flush_roof, z)
        self.stand((x0, near), (s0, near), _tower_wall(.6), z, .93, BAY_TOP)
        self.stand((s1, near), (x1, near), _tower_wall(.35), z, .93, BAY_TOP)
        self.stand((s1, SLOT_DEPTH), (s1, near), _tower_wall(), z, 1, BAY_TOP)
        self.stand((x0, BAY_DEPTH), (x0, near), _tower_wall(), z, 1, BAY_TOP)
        self.stand((x0, back), (x0, BAY_DEPTH), _step_wall(z, TERRACE_TOP, True), z, 1, TERRACE_TOP)
        roof, z = self.roofs["pergola"], PERGOLA_TOP    # The frame behind, with its skylights.
        c.stamp(roof, z, WHITE)
        for a, b in ((51, 63), (83, 95)):
            self.slab(SKYLIGHT[0], a, b, back+2, PERGOLA-2, z)
            for x in range(a+3, b, 3):
                c.line(SKYLIGHT[x % 2+1], (x, back+2, z), (x, PERGOLA-2, z))
        for a, b in ((65, 71), (75, 81)):
            self.slab(DECK, a, b, back+5, PERGOLA-4, z)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.stand((x0, PERGOLA), (x0, back), _pergola_side, z, 1, TERRACE_TOP)

    def terraces(self):
        """The long red terrace, and the green deck over the west flank."""
        c, z = self.canvas, TERRACE_TOP
        roof, garden = self.roofs["terrace"], self.roofs["garden"]
        self.deck(roof, z, DECK, DECK_FLECKS)
        for x, d, size, count in ((9, 10, 5, 26), (26, 24, 6, 24), (14, 27, 5, 16), (43, 40, 4, 16), (104, 40, 4, 16)):
            self.blotch(x, d, z, size, DECK_STAINS, count)
        higher = [self.roofs[name] for name in ("bay", "west_bay", "tower", "pergola", "garden")]
        self.roofline(roof, z, RIM, RIM_SHADE, *higher)
        self.box(23, 28, 25, 30, z, 3, RIM, RIM_SHADE, DECK_STAINS[1])      # The hatch,
        self.unit(6, 3, z)                                                  # ... and coolers by the parapet.
        self.unit(17, 3, z, 5)
        self.emit(c.flush_roof, z)
        self.deck(garden, z, GREEN, GREEN_FLECKS)
        self.roofline(garden, z, RIM, RIM_SHADE, self.roofs["west_bay"], self.roofs["terrace"])
        self.box(118, 123, 26, 31, z, 3, RIM, RIM_SHADE, GREEN_FLECKS[1])
        self.unit(133, 3, z)
        self.emit(c.flush_roof, z)
        x, deep, end = TERRACE
        self.stand((x, end), (x, deep), _step_wall(z, SHOULDER_TOP), z, 1, SHOULDER_TOP)

    def south_side(self):
        """Shoulders and end wings, stepping down to the street."""
        c = self.canvas
        shoulder, wings = self.roofs["shoulder"], self.roofs["wings"]
        for roof, z, higher in ((shoulder, SHOULDER_TOP, ("terrace", "garden")),
                                (wings, WING_TOP, ("shoulder", "terrace", "garden"))):
            self.deck(roof, z, DECK, DECK_FLECKS)
            if roof is wings:
                self.blotch(10, 50, z, 6, DECK_STAINS, 30)
                self.blotch(135, 52, z, 6, DECK_STAINS, 24)
                self.slab(PAVING, 1, 14, 35, 40, z)     # The low roof over the east stairs.
            else:
                self.blotch(29, 52, z, 5, DECK_STAINS, 24)
            self.roofline(roof, z, RIM, RIM_SHADE, *(self.roofs[name] for name in higher))
            if roof is wings:
                c.line(RIM_SHADE, (2, 64, z), (18, 64, z))
                c.line(RIM, (2, 65, z), (18, 65, z))
            self.emit(c.flush_roof, z)
        self.stand((WINGS[0], 71), (WINGS[0], TERRACE[1]), _step_wall(SHOULDER_TOP, WING_TOP, True), SHOULDER_TOP, 1, WING_TOP)
        self.stand(self.corners[15], (0, TERRACE[1]), _east_end, WING_TOP)

    def forecourt(self):
        """The timber sign wall and the flock of doves on the street side.

        Nine storeys stand in front of them, so they keep clear of the
        building's own cut-outs and fade separately.
        """
        c = self.canvas
        cover, occluder = self.cover, c.occluder
        self.cover, c.occluder = pygame.Mask(c.ink.get_size()), ("forecourt", occluder[1])
        x0, x1, d = SIGN
        for x in range(int(x0)+4, int(x1), 8):
            self.shrub(x, d-3, 6, 0, LEAVES)
            self.emit(c.flush_object, x, d-3)
        c.sheet(_sign_wall(c.span((x0, d), (x1, d)), self.rng), (x0, d), (x1, d), SIGN_TOP)
        step = (x1-x0-2)/len(GLYPHS)
        for k, glyph in enumerate(GLYPHS):
            u, v = c.point(x0+1+(k+.5)*step, d, SIGN_TOP/2+1)
            for color, shift in ((LETTER_SHADE, 1), (LETTER, 0)):
                for row, bits in enumerate(glyph):
                    for col in range(11):
                        if bits & (1024 >> col):
                            c.ink.set_at((u-5+col+shift, v-5+row+shift), color)
        self.emit(c.flush_wall, (x0, d), (x1, d))
        self.doves(*DOVES)
        self.emit(c.flush_object, *DOVES)
        self.cover, c.occluder = cover, occluder

    def doves(self, x, d):
        """White birds that rise in a spiral from three slim legs."""
        c, ink = self.canvas, self.canvas.ink
        u, v = c.point(x, d)
        for foot in (-4, 0, 4):
            pygame.draw.line(ink, STEEL, (u+foot, v), (u, v-13))
        pygame.draw.line(ink, STEEL_SHADE, (u, v-13), (u, v-DOVES_TOP+6))
        for k, (a, b) in enumerate(((-9, 13), (-3, 12), (3, 14), (-12, 18), (-6, 19), (1, 19), (6, 18), (-8, 24),
                                    (-1, 25), (5, 24), (9, 27), (-4, 29), (2, 31), (8, 33))):
            for row, line in enumerate(BIRDS[k % 3]):
                for col, mark in enumerate(line):
                    if mark != ".":
                        ink.set_at((u+a+col, v-b+row), DOVE if mark == "#" else DOVE_SHADE)


def _plain(width, height, color):
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(color)
    return wall
