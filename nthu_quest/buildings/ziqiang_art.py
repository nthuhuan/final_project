"""自強樓: a stepped three-storey faculty residence of bare grey cement.

References:
- Google Street View, 2017: the lane beside 西院 60 (24.79711 N, 120.99155 E) for
  the north side and the campus road (24.79709 N, 120.99215 E) for the east end.
- Visitors' photo spheres on Google Maps from 2026, taken on the campus road at
  24.79724 N, 120.99202 E and on 西院路, where the name hangs over the passage.
- The NLSC orthophotos (wmts.nlsc.gov.tw, PHOTO2 marked 2024, and PHOTO2020) for
  every roof.

map.svg turns the campus so that real east faces the lower left and real north
the lower right, so the named south side stays out of sight:
- The north side folds in and out. Long bands of windows run round its corners,
  and on the projecting stairs they climb with the flights. The folds that face
  north-west, one of them with the back door, are seen edge-on and stay bare.
- The east end has a scooter shed below its window bands, two short windows on a
  return wall, and tall fins that flare out over an open garage.
- White coating covers the middle and eastern roofs; the west wing is still dark.
  The middle block is the tallest, beside a lower bay over the passage.

No photograph shows the middle of the north side. It repeats the window bands
around it, with the far mouth of the passage that opens on 西院路.

Plan x runs west along the north wall and d runs south into the building, both
in art pixels from the north-east corner.
"""
import pygame

from ..block_art import AC, BlockBuilding, air_conditioner, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (158.0, 0.0), (178.0, 25.0), (165.0, 33.0), (163.0, 44.0), (152.5, 50.0), (152.0, 62.0), (130.0, 75.5),
    (113.0, 65.0), (89.0, 80.0), (88.5, 91.5), (74.5, 101.5), (70.5, 106.5), (68.5, 117.0), (62.5, 122.0),
    (69.0, 132.0), (67.0, 153.0), (43.0, 170.0), (27.0, 146.0), (18.0, 151.0), (1.5, 127.0), (26.0, 111.5),
    (20.0, 104.0), (44.5, 89.0), (38.0, 81.0), (63.5, 64.0), (58.0, 56.0), (102.5, 26.0), (107.0, 34.0),
)

# Plan stations read off the orthophotos.
FIN_LINE = .8, 28.8   # The fins lie east of this x and south of this d.
BAY = 78, 93, 55      # The lower bay over the passage: from x to x, south of d.
WEST = 132            # The dark west wing starts here.
STAIR = 125.5, 43     # The stair block starts at this x and ends at this d.

# Heights in art pixels.
STOREY = 14
ROOF = 3*STOREY+4
FIN_TOP = ROOF-3
BAY_TOP = ROOF+3
STAIR_TOP = ROOF+6
TALL_TOP = ROOF+9
SHED = 12             # The scooter shed's roof, where it meets the wall.
SHED_DEPTH = 7

CEMENT = "#a3a09b"
CEMENT_EAST = "#9d9ea5"             # The east end is painted a cooler grey.
CEMENT_LIGHT = "#bebbb5"
CEMENT_SHADE = "#83817f"
STREAK = "#75736f"
RIM = "#c9c7c0"
RIM_SHADE = "#8a8883"
FRAME = "#dcdcd4"
GLASS = ("#4c5c60", "#5a6c70", "#415055")
GLINT = "#9fb6bb"
CURTAIN = "#b9bcae"
VOID = "#33353a"
LATTICE = "#7c6d5c"
PIPE = "#565a63"
DOOR = "#e6e5dc"
LAMP = "#dfe2dc"
FLOOR = "#a5845f"

WHITE = "#e8e6df"
WHITE_FLECKS = ("#f2f0ea", "#dedbd3", "#d5d2cb")
RUST = ("#cdb5aa", "#bfa59b", "#d8c8bf")
DARK = "#74757a"
DARK_FLECKS = ("#7e7f84", "#6a6b71", "#808085")
PALE = ("#8d8f91", "#979a9a", "#84878a")
STAIR_DECK = "#5f5d60"
STAIR_FLECKS = ("#68666a", "#575558", "#6d6a6b")
FIN_DECK = "#8d8c89"
FIN_FLECKS = ("#979692", "#82817e")
UNIT_TOP = "#c3c8c5"
UNIT_SIDE = "#8d9292"
MOSS = ("#7d8469", "#8a9076")

SHED_ROOF = "#8b857c"
SHED_RIB = "#6f695f"
SHED_EDGE = "#b8b2a6"
POST = "#c9ccca"
SCOOTERS = ("#d9dcdc", "#a93d3f", "#3f6fa3", "#e3ddc9", "#4a4d52")
TYRE = "#26282b"
SHRUB = ("#55733f", "#6d8c4a", "#34502f", "#8aa65a")


def ziqiang_props(shape, rings, mask):
    """Build 自強樓 on its outline; [] if the footprint has changed."""
    return _Residence(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _cement(width, height, rng, base=CEMENT):
    """Weathered cement below a pale coping, with rain marks under it."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    flecks = tone(base, 1.05), tone(base, .95), tone(base, .92)
    for _ in range(width*height//13):
        wall.fill(rng.choice(flecks), (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    for _ in range(max(1, width//4)):
        wall.fill(tone(STREAK, rng.uniform(1.05, 1.25)), (rng.randrange(width), 1, 1, rng.randint(2, 6)))
    wall.fill(RIM, (0, 0, width, 1))
    return wall


def _pane(wall, x, y, h, rng):
    """One column of glass between its pale head and sill."""
    wall.fill(FRAME, (x, y, 1, h))
    wall.fill(rng.choice(GLASS), (x, y+1, 1, h-2))
    chance = rng.random()
    if chance < .2:
        wall.fill(CURTAIN, (x, y+1, 1, h-2))
    elif chance < .45:
        wall.fill(GLINT, (x, y+1, 1, 1))


def _band(wall, x, w, y, rng, h=6, drop=lambda k: 0):
    """A run of windows; ``drop`` lowers column k where it follows the stairs."""
    for k in range(w):
        top = y+drop(k)
        if k % 4 == 3 and k < w-1:
            wall.fill(FRAME, (x+k, top, 1, h))
        else:
            _pane(wall, x+k, top, h, rng)


def _row(height, storey):
    """Where the windows of a storey start on a wall of this height."""
    return height-(storey+1)*STOREY+3


def _pipe(wall, x, top=1):
    wall.fill(PIPE, (x, top, 1, wall.get_height()-top))


def _plain(height, base=CEMENT):
    """A blank wall with a faint joint at every floor."""
    def wall(width, rng):
        image = _cement(width, height, rng, base)
        for y in range(height-STOREY, 6, -STOREY):
            image.fill(tone(base, .9), (0, y, width, 1))
        return image
    return wall


def _edge_on(height, base=CEMENT):
    """A fold seen almost along its own face: a column or two of bare wall."""
    def wall(width, rng):
        image = _cement(width, height, rng, base)
        image.fill(base, (0, 0, width, 1))
        return image
    return wall


def _folds(height, floors=(0, 1, 2)):
    """A fold of the north side, its window bands running from corner to corner."""
    def wall(width, rng):
        image = _cement(width, height, rng)
        for storey in floors:
            _band(image, 0, width, _row(height, storey), rng)
        return image
    return wall


def _stair_wall(width, rng):
    """Bands that level out at the landing and climb with the flights."""
    height = STAIR_TOP
    wall = _cement(width, height, rng)
    landing = width*2//5                                # Level to the west, down to the east.
    for storey in (1, 2):
        drop = lambda k: max(0, round((width-landing-k)*STOREY*.72/(width-landing)))
        _band(wall, 1, width-1, _row(height, storey), rng, 5, drop)
    _band(wall, width-landing-2, landing+2, _row(height, 0), rng, 5)
    _pipe(wall, width-landing-1)
    _pipe(wall, width-1)
    return wall


def _west_wall(width, rng):
    """A short band under the roof and a pierced block window by the ground."""
    wall = _cement(width, ROOF, rng)
    _band(wall, 1, width-6, _row(ROOF, 2), rng, 5)
    x, y = width-8, ROOF-9
    wall.fill(FRAME, (x-1, y-1, 6, 5))
    for row in range(3):
        for k in range(4):
            wall.fill(LATTICE if (row+k) % 2 else VOID, (x+k, y+row, 1, 1))
    wall.fill(CEMENT_LIGHT, (width-3, 1, 1, ROOF-1))
    return wall


def _middle_wall(width, rng):
    """The tallest block: three bands below a deep parapet."""
    wall = _cement(width, TALL_TOP, rng)
    for storey in range(3):
        _band(wall, 1, width-2, _row(TALL_TOP, storey), rng)
    air_conditioner(wall, width//2, TALL_TOP-STOREY-4, 3)
    wall.fill(CEMENT_LIGHT, (0, TALL_TOP-STOREY-1, width, 1))
    return wall


def _passage(height):
    """Window bands over the open way through to 西院路."""
    def wall(width, rng):
        image = _cement(width, height, rng)
        for storey in (1, 2):
            _band(image, 0, width, _row(height, storey), rng)
        y = height-STOREY+3
        image.fill(VOID, (0, y, width, STOREY-3))
        image.fill(FLOOR, (0, height-2, width, 2))
        image.fill(CEMENT_LIGHT, (0, y-1, width, 1))
        for x in range(width-1, -1, -6):
            image.fill(CEMENT, (x, y, 1, STOREY-3))
        return image
    return wall


def _north_east_wall(width, rng):
    """A nearly blank wall: two small windows, a lamp, and a white side door."""
    wall = _cement(width, ROOF, rng, CEMENT_EAST)
    wall.fill(tone(CEMENT_EAST, .86), (0, ROOF-STOREY-2, width, 1))
    _pipe(wall, width//4)
    for storey in (1, 2):
        _band(wall, width*7//10, 3, _row(ROOF, storey)+1, rng, 4)
    x, y = width//4, ROOF-STOREY-8                      # The lamp reaches out from its box on the pipe.
    wall.fill(CEMENT_LIGHT, (x-1, y+3, 2, 3))
    for k in range(4):
        wall.fill(PIPE, (x+1+k, y+2-k//2, 1, 1))
    wall.fill(LAMP, (x+4, y, 3, 1))
    _band(wall, width//2, 3, ROOF-10, rng, 6)
    wall.fill(DOOR, (width-6, ROOF-10, 4, 10))
    wall.fill(PIPE, (width-3, ROOF-5, 1, 1))
    wall.fill(CEMENT_LIGHT, (width-7, ROOF-1, 6, 1))
    return wall


def _east_wall(width, rng):
    """Two bands of windows over the scooter shed, drain pipes by the corner."""
    wall = _cement(width, ROOF, rng, CEMENT_EAST)
    for storey in (1, 2):
        _band(wall, 1, width*2//3, _row(ROOF, storey), rng)
    wall.fill(FRAME, (width-4, _row(ROOF, 1), 2, 3))    # The bathroom window.
    wall.fill(GLASS[0], (width-4, _row(ROOF, 1)+1, 2, 1))
    wall.fill(tone(CEMENT_EAST, .82), (0, ROOF-STOREY-2, width, 1))
    _pipe(wall, width-1)
    shade = tone(CEMENT_EAST, .66)                      # The shed keeps the foot of the wall dark.
    wall.fill(shade, (0, ROOF-SHED, width-2, SHED))
    return wall


def _return_wall(width, rng):
    """The return beside the fins, with a short window on both upper floors."""
    wall = _cement(width, ROOF, rng, CEMENT_EAST)
    for storey in (1, 2):
        _band(wall, width//2-1, 4, _row(ROOF, storey), rng, 4)
    return wall


def _fins(width, rng):
    """Three fins that flare towards the foot, carried over the open garage."""
    wall = _cement(width, FIN_TOP, rng, CEMENT_EAST)
    floor = FIN_TOP-STOREY+1
    pitch = width/3
    for k in range(3):
        for y in range(1, floor):
            flare = round(2*(1-y/floor))                # The slot narrows as the fin flares.
            right = round((k+1)*pitch)
            slot = 1+flare
            wall.fill(CEMENT_SHADE, (right-slot, y, slot, 1))
            wall.fill(tone(CEMENT_EAST, 1.14), (round(k*pitch), y, 1, 1))
    wall.fill(CEMENT_LIGHT, (0, floor, width, 1))
    wall.fill(VOID, (0, floor+1, width, FIN_TOP-floor-1))
    for x in (0, width-2):
        wall.fill(CEMENT_EAST, (x, floor+1, 2, FIN_TOP-floor-1))
    for x in range(3, width-4, 3):                      # Parked scooters in the shade.
        wall.fill(tone(rng.choice(SCOOTERS), .8), (x, FIN_TOP-4, 2, 2))
        wall.fill(TYRE, (x, FIN_TOP-2, 1, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Residence(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[16], OUTLINE[15], 84, TALL_TOP+6)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far = 300
        (fx, fd), (b0, b1, bd), (sx, sd) = FIN_LINE, BAY, STAIR
        self.roofs = self.share(
            stair=((sx-10, -far), (far, -far), (far, 25), (155, 30), (155, sd), (sx, sd), (116, sd+2)),
            west=((WEST, -far), (far, -far), (far, far), (WEST, far)),
            fins=((-far, fd), (fx, fd), (fx, far), (-far, far)),
            bay=((b0, bd), (b1, bd), (b1, far), (b0, far)),
            tall=((b0, -far), (far, -far), (far, far), (b0, far)),
            east=())

    def heights(self):
        tops = {"stair": STAIR_TOP, "west": ROOF, "fins": FIN_TOP, "bay": BAY_TOP, "tall": TALL_TOP, "east": ROOF}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.shed()
        self.east_wing()
        self.fins()
        self.middle()
        self.bay()
        self.stairs()
        self.west_wing()
        self.seal(self.heights(), CEMENT_SHADE)
        return self.canvas.props

    def side(self, left, right, texture, height, light=1.0):
        """A wall between two traced corners, from left to right on screen."""
        self.stand(self.corners[left], self.corners[right], texture, height, light)

    # -- Pieces

    def shed(self):
        """A ribbed lean-to on thin posts with scooters below it."""
        c, out = self.canvas, -SHED_DEPTH
        near, far = 2, FIN_LINE[1]-3
        low = SHED-2
        c.face(SHED_ROOF, (out, far, low), (out, near, low), (0, near, SHED), (0, far, SHED))
        for k in range(1, 6):
            d = near+(far-near)*k/6
            c.line(SHED_RIB, (out, d, low), (0, d, SHED))
        c.line(SHED_EDGE, (out, far, low), (out, near, low))
        for d in (near, (near+far)/2, far):
            c.line(POST, (out, d, 0), (out, d, low-1))
        for k, color in enumerate(SCOOTERS):            # Handlebar, body and wheels.
            u, v = c.point(out+2.5, far-2.5-k*4.7)
            c.ink.fill(TYRE, (u-1, v-1, 1, 1))
            c.ink.fill(TYRE, (u+1, v, 1, 1))
            c.ink.fill(color, (u-1, v-3, 2, 2))
            c.ink.fill(TYRE, (u, v-4, 2, 1))
        self.emit(c.flush_wall, (out, far), (out, near))

    def east_wing(self):
        c, roof, z = self.canvas, self.roofs["east"], ROOF
        self.deck(roof, z, WHITE, WHITE_FLECKS, 16)
        for x, d, size, count in ((35, 52, 3, 26), (12, 47, 3, 12), (70, 58, 3, 14), (30, 4, 4, 12), (52, 37, 3, 16)):
            self.blotch(x, d, z, size, RUST, count)
        self.box(14, 18, 24, 28, z, 3, UNIT_TOP, UNIT_SIDE, RUST[1])
        self.box(62, 68, 46, 49, z, 3, UNIT_TOP, UNIT_SIDE, RUST[1])
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["tall"], self.roofs["bay"])
        self.emit(c.flush_roof, z)
        for left, right in ((21, 20), (23, 22)):        # The steps of the south side, just past the roof.
            self.side(left, right, _plain(z), z, .88)
        self.side(17, 16, _east_wall, z, .88)
        self.side(16, 15, _north_east_wall, z)
        self.side(15, 14, _edge_on(z, CEMENT_EAST), z)
        self.side(13, 12, _folds(z), z)
        self.side(12, 11, _edge_on(z), z)
        self.side(11, 10, _folds(z), z)
        a, b = self.corners[10], self.corners[9]        # The passage lies partly below the tall roof.
        cut = a.lerp(b, (BAY[0]-a.x)/(b.x-a.x))
        self.stand(a, cut, _passage(z), z)
        self.cut = cut

    def fins(self):
        c, roof, z = self.canvas, self.roofs["fins"], FIN_TOP
        self.deck(roof, z, FIN_DECK, FIN_FLECKS, 9)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["east"], width=1)
        self.emit(c.flush_roof, z)
        self.side(18, 17, _return_wall, z, .97)
        self.side(19, 18, _fins, z, .9)
        x, d = FIN_LINE
        self.stand((x, self.corners[19].y), (x, d), _plain(ROOF-FIN_TOP, CEMENT_EAST), ROOF, .88, FIN_TOP)

    def middle(self):
        """The tallest roof, white between its walls, with units by the west edge."""
        c, roof, z = self.canvas, self.roofs["tall"], TALL_TOP
        self.deck(roof, z, WHITE, WHITE_FLECKS, 16)
        for x, d, size, count in ((112, 71, 3, 14), (108, 49, 4, 16), (127, 60, 3, 16)):
            self.blotch(x, d, z, size, RUST, count)
        self.slab(RUST[2], 123.5, 130, 45, 82, z)
        for d in (78, 68, 58, 48):
            self.box(125, 129, d-2, d+2, z, 3, AC, UNIT_SIDE, RUST[1])
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.emit(c.flush_roof, z)
        self.stand(self.cut, self.corners[9], _passage(z), z)
        self.side(9, 8, _edge_on(z), z)
        self.side(8, 7, _middle_wall, z)
        self.stand(self.corners[7], (WEST, STAIR[1]), _plain(z-STAIR_TOP), z, 1, STAIR_TOP)
        x0, x1, d = BAY                                 # Steps down to the bay and the east wing.
        self.stand((x0, d), (x0, self.cut.y), _plain(z-ROOF), z, .88, ROOF)
        self.stand((x1, 84), (x1, d), _plain(z-BAY_TOP), z, .88, BAY_TOP)

    def bay(self):
        c, roof, z = self.canvas, self.roofs["bay"], BAY_TOP
        self.deck(roof, z, WHITE, WHITE_FLECKS, 16)
        self.blotch(87, 72, z, 3, RUST, 34)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["tall"], width=1)
        self.emit(c.flush_roof, z)
        self.side(25, 24, _plain(z), z, .88)
        self.stand((BAY[0], 84), (BAY[0], BAY[2]), _plain(z-ROOF), z, .88, ROOF)

    def stairs(self):
        c, roof, z = self.canvas, self.roofs["stair"], STAIR_TOP
        self.deck(roof, z, STAIR_DECK, STAIR_FLECKS, 7)
        self.roofline(roof, z, RIM_SHADE, STAIR_DECK, width=1)
        self.box(135, 139, 33, 37, z, 2, WHITE, RIM_SHADE, "#454447")      # The roof hatch.
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.side(6, 5, _stair_wall, z)
        self.side(5, 4, _edge_on(z), z)
        self.side(7, 6, _plain(z), z, .88)

    def west_wing(self):
        c, roof, z = self.canvas, self.roofs["west"], ROOF
        self.deck(roof, z, DARK, DARK_FLECKS, 8)
        self.blotch(151, 47, z, 5, PALE, 60)
        self.blotch(183, 55, z, 5, PALE, 30)
        self.blotch(142, 50, z, 3, MOSS, 16)
        self.slab("#92917f", 170, 174, 60, 65, z)
        for x in (150, 168):                            # Seams between the sheets of felt.
            c.line(DARK_FLECKS[1], (x, 36, z), (x, 72, z))
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["stair"])
        self.emit(c.flush_roof, z)
        self.shrubs()
        self.side(4, 3, _folds(z), z)
        self.side(3, 2, _edge_on(z), z)
        self.side(2, 1, _west_wall, z)

    def shrubs(self):
        """Low growth along the foot of the west wing."""
        for x, d, size in ((174, 38, 6), (185, 38, 7), (191, 37, 6)):
            self.shrub(x, d, size, 0, SHRUB)
        self.emit(self.canvas.flush_wall, self.corners[2], self.corners[1])
