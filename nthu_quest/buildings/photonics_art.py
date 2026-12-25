"""高能光電實驗室: a four-storey frame of bare concrete with red balcony rails.

References:
- The university's campus map photograph (marker 70, 光電研究中心-高能光電實驗室,
  https://campusmap.cc.nthu.edu.tw), taken from the north-west corner in 2009.
- Visitors' photo spheres on Google Maps from 2026: the car park side at
  24.78840 N, 120.99198 E and 24.78849 N, 120.99169 E, the north end from
  24.78886 N, 120.99185 E and the west lane at 24.78890 N, 120.99167 E.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.

map.svg turns the campus so that real east faces the lower left and real north
the lower right:
- The long east side stands a few metres from 加速器館, so photographs only catch
  it from its ends. Those show the depth of its balconies and their red barred
  rails; the bays behind them follow the west side, which has the same balconies
  in white: brick between concrete piers on the ground floor, a row of large
  windows above it and two storeys of balconies under a deep eave.
- The north end is a grid of piers and beams around blank panels, with brick
  below. Open stairs with black rails climb in a slim tower beside the taller
  north-east block, and again at the far corner.
- On the roof stand the block, the stair house with its open concrete frame, a
  round water tank and some plant.

The lean-to along the east side lies outside the traced footprint and is left out.

Plan x runs north along the east side and d runs west into the building, both in
art pixels from the south-east corner.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, air_conditioner, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (42.5, 1.0), (53.5, 14.5), (70.0, 1.5), (151.0, 102.0), (143.0, 108.0), (147.0, 113.5), (136.0, 122.5),
    (141.5, 129.0), (132.0, 137.0), (126.0, 129.5), (89.0, 158.5), (5.5, 53.0), (13.0, 47.5), (0.5, 31.5),
)

# Plan stations read off the orthophoto.
END = 134.5           # The north wall.
RECESS = 3            # The east wall stands this far behind the balcony rails,
EAVE_DEPTH = 7        # ... and the parapet behind the edge of the eave.
BLOCK = 95, 42        # The north-east block starts at this x and ends at this depth.
STAIR = 47, 59.4      # The stair tower on the north end, from d to d.
SETBACK = 3.5         # ... whose closed top reaches this far back over the roof.
WEST = 73.5           # The far stairs and the western eave start here.
TOWER = 25, 60, 42    # The stair house from x to x, and where it starts.
WELL = 28, 39, 45, 60 # The opening in its roof frame.
BAYS = 5

# Heights in art pixels.
STOREY = 14
EAVE = 4*STOREY
ROOF = EAVE+3
BLOCK_TOP = ROOF+10
TOWER_TOP = ROOF+13
STAIR_TOP = ROOF+15
SHED = 12
SLAB = 3              # The edge of a balcony floor,
RAIL = 5              # ... and the rail on it.

CONCRETE = "#aaa69c"
CONCRETE_LIGHT = "#bdb9ae"
CONCRETE_SHADE = "#8f8b82"
STREAK = "#807c74"
PANEL = "#b3afa6"
RECESSED = "#7a776f"
UNDERSIDE = "#5a5853"
VOID = "#45464a"
BRICK = ("#a65a46", "#96503f", "#b56a54", "#83443a")
RED = "#c4384a"
RED_LIGHT = "#df5f6b"
RED_SHADE = "#8f2634"
IRON = "#2a2d2e"
RAILING = "#5f6a66"
FLIGHT = "#a19d93"
FRAME = "#c9c8c0"
GLASS = ("#4e5f66", "#5c7078", "#43535a")
GLINT = "#a5bfc8"
CURTAIN = "#c2c4ba"
DOOR = "#d8d8d0"
SHUTTER = "#b5b0a3"
SHUTTER_ROW = "#8e897d"
PAVING = "#8f8a7f"

DECK = "#a39b8f"
DECK_FLECKS = ("#aca498", "#99917f", "#9a9287", "#b2ab9f")
STAINS = ("#968e82", "#857e73", "#9a9286")
BLOCK_DECK = "#958c82"
BLOCK_FLECKS = ("#9d948a", "#8a8177", "#918880")
RIM = "#cdc8bc"
RIM_SHADE = "#827d74"
EAVE_DECK = "#7d7870"
EAVE_FLECKS = ("#87827a", "#726d66", "#8a6a5e")
PIPE = "#7a4a40"
TANK = "#e6e6e0"
TANK_SHADE = "#a5a7a4"
SOLAR = "#3f4a63"
SOLAR_LINE = "#7d88a0"


def photonics_props(shape, rings, mask):
    """Build 高能光電實驗室 on its outline; [] if the footprint has changed."""
    return _Laboratory(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _concrete(width, height, rng, base=CONCRETE):
    """Board-marked concrete: soft flecks and a few dark runs of rain."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    flecks = tone(base, 1.06), tone(base, .94), tone(base, .92)
    for _ in range(width*height//14):
        wall.fill(rng.choice(flecks), (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    return wall


def _streaks(wall, x, y, w, rows, rng):
    """Rain marks that hang from a beam."""
    for _ in range(max(1, w//4)):
        wall.fill(tone(STREAK, rng.uniform(1, 1.2)), (x+rng.randrange(w), y, 1, rng.randint(1, rows)))


def _brick(wall, x, y, w, h, rng):
    wall.fill(BRICK[0], (x, y, w, h))
    for row in range(y+1, y+h, 2):
        wall.fill(BRICK[1], (x, row, w, 1))
    for _ in range(w*h//7):
        wall.fill(rng.choice(BRICK[2:]), (x+rng.randrange(w), y+rng.randrange(h), 1, 1))


def _panes(wall, x, y, w, h, rng, leaf=4):
    """Tall sliding leaves in a pale frame."""
    wall.fill(FRAME, (x, y, w, h))
    for left in range(x, x+w, leaf):
        width = min(leaf-1, x+w-left)
        wall.fill(rng.choice(GLASS), (left, y+1, width, h-1))
        chance = rng.random()
        if chance < .2:
            wall.fill(CURTAIN, (left, y+1, width, h-1))
        elif chance < .7:
            wall.fill(GLINT, (left, y+1, 1, h//2))


def _bays(width):
    """The clear opening of each bay, between two-column piers."""
    for k in range(BAYS):
        left, right = round(k*(width-2)/BAYS)+2, round((k+1)*(width-2)/BAYS)
        yield k, left, right-left


def _east_wall(width, rng):
    """The wall behind the balconies, from the brick base to the eave."""
    wall = _concrete(width, EAVE, rng)
    floor = lambda k: EAVE-k*STOREY                     # The row a storey stands on.
    for k, x, w in _bays(width):
        for storey in (2, 3):                           # Balcony doors in the shade.
            y = floor(storey)
            wall.fill(RECESSED, (x, y-STOREY, w, STOREY))
            wall.fill(UNDERSIDE, (x, y-STOREY, w, 5))
            _panes(wall, x+1+(k+storey) % 2, y-8, w-3, 8, rng)
        y = floor(1)                                    # Large windows, set deep in the frame.
        wall.fill(UNDERSIDE, (x, y-STOREY, w, STOREY-1))
        _panes(wall, x+1, y-10, w-1, 9, rng, 5)
        wall.fill(CONCRETE_LIGHT, (x, y-1, w, 1))
        y = floor(0)
        wall.fill(UNDERSIDE, (x, y-STOREY+3, w, STOREY-3))
        _brick(wall, x+1, y-STOREY+4, w-1, STOREY-4, rng)
        if k == 1:                                      # A white door,
            wall.fill(DOOR, (x+w-5, y-9, 4, 9))
            wall.fill(IRON, (x+w-3, y-5, 1, 1))
        elif k == 2:                                    # ... a roller shutter
            wall.fill(SHUTTER, (x+1, y-9, w-1, 9))
            for row in range(y-8, y, 2):
                wall.fill(SHUTTER_ROW, (x+1, row, w-1, 1))
        elif k == 3:                                    # ... and a small high window.
            wall.fill("#4d6660", (x+w-6, y-9, 4, 2))
    beam = floor(1)
    wall.fill(CONCRETE_LIGHT, (0, beam, width, 1))
    wall.fill(CONCRETE_SHADE, (0, beam+2, width, 1))
    _streaks(wall, 0, beam+1, width, 2, rng)
    return wall


def _rail(width, rng):
    """Red bars above the pale edge of a balcony floor."""
    rail = pygame.Surface((width, RAIL+SLAB), pygame.SRCALPHA)
    for row, color in enumerate((RED_LIGHT, RED, RED_SHADE, RED, RED_SHADE)):
        rail.fill(color, (0, row, width, 1))
    for x in range(0, width, 7):
        rail.fill(RED_SHADE, (x, 1, 1, RAIL-1))
    rail.fill(CONCRETE_LIGHT, (0, RAIL, width, 1))
    rail.fill(CONCRETE, (0, RAIL+1, width, 1))
    rail.fill(CONCRETE_SHADE, (0, RAIL+2, width, SLAB-2))
    return rail


def _edge(width, rng):
    """The front of the eave."""
    edge = _concrete(width, SLAB, rng, CONCRETE_LIGHT)
    edge.fill(RIM, (0, 0, width, 1))
    _streaks(edge, 0, 1, width, 2, rng)
    return edge


def _parapet(width, rng):
    wall = _concrete(width, ROOF-EAVE, rng)
    wall.fill(RIM, (0, 0, width, 1))
    _streaks(wall, 0, 1, width, 2, rng)
    return wall


def _panels(wall, spans, height, rng):
    """Beams at every floor and blank panels set back between the piers."""
    for storey in range(1, 4):
        y = height-(storey+1)*STOREY-(ROOF-EAVE if storey == 3 else 0)
        top = y+3+(ROOF-EAVE if storey == 3 else 0)
        foot = height-storey*STOREY
        for x, w in spans:
            wall.fill(PANEL, (x, top, w, foot-top))
            wall.fill(UNDERSIDE, (x, top, w, 1))
            wall.fill(CONCRETE_SHADE, (x, top+1, w, 1))
            wall.fill(CONCRETE_SHADE, (x, top, 1, foot-top))
            _streaks(wall, x, top+2, w, 5, rng)
        wall.fill(CONCRETE_LIGHT, (0, foot, wall.get_width(), 1))
        wall.fill(CONCRETE_SHADE, (0, foot+2, wall.get_width(), 1))


def _north_wall(width, rng):
    """Two blank bays below the north-east block."""
    wall = _concrete(width, ROOF, rng)
    middle = width//2
    spans = (3, middle-4), (middle+1, width-middle-3)
    _panels(wall, spans, ROOF, rng)
    (x, w), (x1, w1) = spans
    y = ROOF-STOREY+3
    wall.fill(UNDERSIDE, (x, y, w, 1))
    _brick(wall, x, y+1, w, STOREY-4, rng)
    wall.fill(VOID, (x1, y, w1, STOREY-3))              # The way in, beside more brick.
    _brick(wall, x1+w1//2, y+1, w1-w1//2, STOREY-4, rng)
    wall.fill(VOID, (x1+w1//2-3, ROOF-2*STOREY+5, 4, 8))        # A slim window over it.
    wall.fill(GLASS[1], (x1+w1//2-2, ROOF-2*STOREY+6, 2, 6))
    wall.fill(CONCRETE_LIGHT, (0, 0, 2, ROOF))
    return wall


def _far_bay(width, rng):
    """The single blank bay beyond the stair tower."""
    wall = _concrete(width, ROOF, rng)
    spans = ((1, width-3),)
    _panels(wall, spans, ROOF, rng)
    y = ROOF-STOREY+3
    wall.fill(UNDERSIDE, (1, y, width-3, 1))
    _brick(wall, 1, y+1, width-3, STOREY-4, rng)
    wall.fill(RIM, (0, 0, width, 1))
    return wall


def _stairs(height, solid, coolers=False):
    """Open stairs: a landing, black rails and a flight in every storey."""
    def wall(width, rng):
        image = _concrete(width, height, rng)
        image.fill(RIM, (0, 0, width, 1))
        for storey in range(4):
            foot = height-storey*STOREY
            top = max(solid, foot-STOREY)
            image.fill(VOID, (1, top, width-2, foot-top))
            for k in range(width-2):                    # The flight climbs to the next landing.
                y = foot-3-round(k*(STOREY-6)/max(1, width-3))
                if y >= top:
                    image.fill(FLIGHT, (1+k, y, 1, min(2, foot-y)))
            if storey:
                image.fill(CONCRETE_LIGHT, (0, foot-1, width, 1))
                image.fill(CONCRETE_SHADE, (0, foot, width, 1))
                image.fill(IRON, (0, foot-6, width, 1))             # A rail on slim posts.
                for x in range(0, width, 3):
                    image.fill(IRON, (x, foot-6, 1, 5))
        if coolers:
            air_conditioner(image, width-6, height-STOREY-5, 3)
            air_conditioner(image, 2, height-5, 5)
        return image
    return wall


def _blank(height, rows=0):
    """A plain concrete wall that tops out in a pale coping."""
    def wall(width, rng):
        image = _concrete(width, height, rng)
        for y in range(rows, height, STOREY) if rows else ():
            image.fill(CONCRETE_SHADE, (0, y, width, 1))
        _streaks(image, 0, 1, width, max(2, height//2), rng)
        image.fill(RIM, (0, 0, width, 1))
        return image
    return wall


def _tower_front(width, rng):
    """The stair house, half of it only a frame around its open top."""
    height = TOWER_TOP-ROOF
    wall = _blank(height)(width, rng)
    at = lambda x: round((x-TOWER[0])*width/(TOWER[1]-TOWER[0]))
    left, right = at(WELL[0]), at(WELL[1])
    for y, h in ((3, 3), (8, height-8)):
        wall.fill(UNDERSIDE, (left, y, right-left, h))
        wall.fill(CONCRETE_SHADE, (left+1, y+1, right-left-1, h-1))
    wall.fill(CONCRETE_LIGHT, (left, 7, right-left, 1))
    wall.fill(CONCRETE_SHADE, (right+1, 1, 1, height-1))
    return wall


def _tower_side(width, rng):
    height = TOWER_TOP-ROOF
    wall = _blank(height)(width, rng)
    wall.fill("#6f7d78", (6, height-8, 5, 8))
    wall.fill(IRON, (9, height-4, 1, 1))
    wall.fill(VOID, (width-12, 4, 6, 3))
    wall.fill(CONCRETE_LIGHT, (width-13, 7, 8, 1))
    return wall


def _shed_front(width, rng):
    """Brick and a mesh gate below the solar roof."""
    wall = _concrete(width, SHED, rng)
    _brick(wall, 0, 3, width, SHED-3, rng)
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Laboratory(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[11], OUTLINE[10], 84, STAIR_TOP+12)
        self.corners = [pygame.Vector2(self.plan(p)) for p in OUTLINE]
        far = 200
        x, back = BLOCK
        left, right, front = TOWER
        self.roofs = self.share(
            shed=((-far, -far), (-.2, -far), (-.2, far), (-far, far)),
            stair=((END-SETBACK, STAIR[0]), (far, STAIR[0]), (far, STAIR[1]), (END-SETBACK, STAIR[1])),
            eave=((-far, -far), (far, -far), (far, EAVE_DEPTH), (-far, EAVE_DEPTH)),
            block=((x, 0), (far, 0), (far, back), (x, back)),
            tower=((left, front), (right, front), (right, far), (left, far)),
            west=((right, WEST), (far, WEST), (far, far), (right, far)),
            main=())

    def heights(self):
        tops = {"shed": SHED, "stair": STAIR_TOP, "eave": EAVE, "block": BLOCK_TOP, "tower": TOWER_TOP,
                "west": EAVE, "main": ROOF}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.stair_tower()
        self.eave()
        self.balconies()
        self.north_end()
        self.block()
        self.stair_house()
        self.main_roof()
        self.east_side()
        self.shed()
        self.seal(self.heights(), CONCRETE_SHADE)
        return self.canvas.props

    def strip(self, texture, a, b, z):
        """A narrow band on a wall that has nothing of its own above or below."""
        c = self.canvas
        c.sheet(texture(max(1, c.span(a, b)), self.rng), a, b, z)
        self.emit(c.flush_wall, a, b)

    # -- Pieces

    def stair_tower(self):
        c, roof, z = self.canvas, self.roofs["stair"], STAIR_TOP
        self.deck(roof, z, BLOCK_DECK, BLOCK_FLECKS, 8)
        self.roofline(roof, z, RIM, RIM_SHADE, width=1)
        self.emit(c.flush_roof, z)
        box = STAIR_TOP-ROOF+2                          # The box on top is closed, the flights are open.
        east, near, far = self.corners[9], self.corners[8], self.corners[7]
        self.stand(near, far, _stairs(z, box), z, .92)
        self.stand(east, near, _stairs(z, box), z)
        self.stand((END-SETBACK, STAIR[0]), east, _blank(z-ROOF), z, 1, ROOF)

    def eave(self):
        """A weathered slab that shelters the balconies, below the parapet."""
        c, roof = self.canvas, self.roofs["eave"]
        self.strip(_edge, (0, 0), (END, 0), EAVE)
        self.strip(_edge, (END, 0), (END, RECESS), EAVE)
        self.deck(roof, EAVE, EAVE_DECK, EAVE_FLECKS, 7)
        c.line(RIM, (0, .6, EAVE), (END, .6, EAVE))
        c.clip(roof, EAVE)
        self.emit(c.flush_roof, EAVE)

    def balconies(self):
        for storey in (3, 2):
            z = storey*STOREY
            self.strip(_rail, (0, 0), (END, 0), z+RAIL)
            self.strip(_rail, (END, 0), (END, RECESS), z+RAIL)
        for storey in (3, 2):
            z = storey*STOREY
            self.slab(PAVING, 0, END, 0, RECESS+1, z)
            self.emit(self.canvas.flush_wall, (0, 0), (END, 0))

    def north_end(self):
        beyond = pygame.Vector2(0, 1.3)                 # Close the last column at each corner.
        self.stand((END, RECESS), (END, EAVE_DEPTH), _blank(EAVE, STOREY), EAVE, .92)
        self.stand((END, EAVE_DEPTH), self.corners[9], _north_wall, ROOF, .92)
        self.stand(self.corners[6], self.corners[5]+beyond, _far_bay, ROOF, .92)
        self.stand(self.corners[4], self.corners[3]+beyond, _stairs(EAVE, 3, True), EAVE, .9)

    def block(self):
        c, roof, z, (x, back) = self.canvas, self.roofs["block"], BLOCK_TOP, BLOCK
        self.deck(roof, z, BLOCK_DECK, BLOCK_FLECKS)
        self.blotch(112, 22, z, 9, STAINS, 50)
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.emit(c.flush_roof, z)
        rows = BLOCK_TOP-ROOF
        self.stand((x, EAVE_DEPTH), (END, EAVE_DEPTH), _blank(BLOCK_TOP-EAVE), z, 1, EAVE)
        self.stand((END, EAVE_DEPTH), (END, back), _blank(rows), z, .92, ROOF)

    def stair_house(self):
        c, roof, z = self.canvas, self.roofs["tower"], TOWER_TOP
        x0, x1, front = TOWER
        w0, w1, d0, d1 = WELL
        self.deck(roof, z, DECK, DECK_FLECKS)
        self.blotch(46, 66, z, 7, STAINS, 40)
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.slab(RIM, w0-1, w1+1, d0-1, d1+1, z)
        self.slab(UNDERSIDE, w0, w1, d0, d1, z)
        self.slab(CONCRETE_SHADE, w0+3, w1, d0, d1-5, z)
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.stand((x0, front), (x1, front), _tower_front, z, 1, ROOF)
        self.stand((x1, front), (x1, WEST), _tower_side, z, .92, ROOF)
        self.stand((x1, WEST), (x1, WEST+11), _blank(z-EAVE), z, .92, EAVE)      # Down to the lower eave.

    def main_roof(self):
        """Stained concrete with a water tank, plant and an iron rail."""
        c, z = self.canvas, ROOF
        roof, west = self.roofs["main"], self.roofs["west"]
        x, back = BLOCK
        c.line(RAILING, (1, EAVE_DEPTH, z+4), (x-1, EAVE_DEPTH, z+4))       # The rail on the parapet.
        for k in range(1, x, 8):
            c.line(RAILING, (k, EAVE_DEPTH, z), (k, EAVE_DEPTH, z+4))
        self.emit(c.flush_wall, (0, EAVE_DEPTH), (x, EAVE_DEPTH))
        self.stand((0, EAVE_DEPTH), (x, EAVE_DEPTH), _parapet, z, 1, EAVE)
        self.deck(roof, z, DECK, DECK_FLECKS)
        for u, d, size, count in ((70, 25, 11, 60), (75, 60, 9, 35), (110, 58, 9, 35), (16, 60, 6, 20), (45, 30, 7, 20)):
            self.blotch(u, d, z, size, STAINS, count)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["block"], self.roofs["tower"], self.roofs["stair"])
        for a, b in (((61, 69), (85, 69)), ((85, 69), (85, 22))):
            c.line(STAINS[1], (a[0], a[1]-1, z), (b[0], b[1]-1, z))
            c.line(PIPE, (*a, z+1), (*b, z+1))
        self.tank(112, 63, z, 5, 8)
        for d in (57, 43, 33):                          # Plant on plinths beside the pipe,
            self.box(78, 83, d-4, d+4, z, 3, "#c4b9a6", "#93897a", STAINS[1])
        self.box(27, 38, 31, 39, z, 5, AC, AC_SHADE, STAINS[1])
        for u in (29, 33):
            c.ink.fill(AC_FAN, (*c.point(u+1, 31, z+3), 2, 1))
        self.box(12, 32, 13, 26, z, 3, "#cfd6cd", "#969d95", STAINS[1])     # ... and a pale canopy.
        self.tank(90, 17, z, 3, 5)
        self.emit(c.flush_roof, z)
        self.deck(west, EAVE, EAVE_DECK, EAVE_FLECKS, 7)
        c.clip(west, EAVE)
        self.emit(c.flush_roof, EAVE)

    def tank(self, x, d, z, radius, tall):
        """A round steel tank with a shaded side and a hatch."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        wide, deep = 2*radius, max(4, radius*3//2)
        pygame.draw.ellipse(ink, STAINS[1], (u-radius+1, v-deep//2+1, wide+3, deep+1))
        for k in range(tall):
            pygame.draw.ellipse(ink, TANK_SHADE, (u-radius, v-deep//2-k, wide, deep))
            ink.fill(TANK, (u-radius+1, v-k, radius, 1))
        pygame.draw.ellipse(ink, TANK, (u-radius, v-deep//2-tall, wide, deep))
        if radius > 3:
            pygame.draw.ellipse(ink, TANK_SHADE, (u-2, v-tall-1, 4, 3))

    def east_side(self):
        """The shaded wall under the balconies and its paved foot."""
        c = self.canvas
        self.stand((0, RECESS), (END, RECESS), _east_wall, EAVE)
        # The end pier wraps round the south corner, seen past the balconies.
        self.strip(_blank(EAVE, STOREY), (-4, RECESS), (0, RECESS), EAVE)
        foot = self.zone((-1, -9), (END+9, -9), (END+9, RECESS+1), (-1, RECESS+1))
        for z, color in ((0, PAVING), (1, tone(PAVING, 1.1))):
            c.stamp(foot, z, color)
        self.emit(c.flush_wall, (0, 0), (END, 0))

    def shed(self):
        """The low southern annexe with solar panels, mostly out of sight."""
        c, roof, z = self.canvas, self.roofs["shed"], SHED
        self.deck(roof, z, DECK, DECK_FLECKS)
        self.slab(SOLAR, -19, -1, 10, 34, z)
        for d in range(10, 35, 6):
            c.line(SOLAR_LINE, (-19, d, z), (-1, d, z))
        for x in range(-19, 0, 6):
            c.line(SOLAR_LINE, (x, 10, z), (x, 34, z))
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[13], self.corners[12], _shed_front, z)
