"""創新育成中心（舊）: an L of rose tile under a patchwork roof of cream and peach.

References:
- The university's campus map photograph (創新育成中心（舊),
  https://campusmap.cc.nthu.edu.tw/tour/spring59.jpg): the entrance.
- Google Street View, July 2017, from the lawn road at 24.79546 N, 120.99617 E,
  for the long side behind the banyans, and a visitor's photo sphere by the
  scooter sheds at about 24.79487 N, 120.99700 E for the white stair block.
- The NLSC orthophotos (wmts.nlsc.gov.tw): PHOTO2, marked 2024, for every roof,
  and PHOTO2015 to PHOTO2025 to check them.

map.svg turns the campus so that real north-east faces the viewer:
- Two wings meet at the far right corner under pitched metal roofs. Cream and
  peach sheets alternate in uneven stripes, and white gutters edge the court.
- Three storeys of rose tile: dark piers frame a paler panel with one window on
  each floor, and a concrete ledge runs below the top floor.
- The left end is a taller white block with ceramic screens and barred windows,
  under a white flat roof with rust stains. A sunken strip full of water tanks
  parts it from the metal roofs.
- The entrance is on the long side, real north-west, which is seen edge-on. Its
  concrete canopy and the posts that rise past it still show beside the wall,
  drawn narrower than they are to keep clear of the path.

No photograph shows the walls around the court. They repeat the bays of the long
side, with the outdoor units and downpipes that the orthophotos show there.

Places are given in art pixels on the footprint, x to the right and y towards the
viewer, as building_art._rings traces it.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, air_conditioner, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = (
    (1.2, 4.1), (204.2, 0.5), (207.7, 196.4), (139.5, 196.1), (140.2, 70.2), (53.2, 69.8),
    (53.2, 77.3), (38.7, 77.6), (38.7, 70.9), (1.6, 73.0),
)
LEFT, RIGHT, DEPTH = (1.5, 195.5), (207.7, 196.4), 196     # The frame of the plan.

# Stations read off the orthophoto.
WHITE = 53.2          # The white block ends here,
STRIP = 73            # ... and the water tanks here.
RIDGE = 173.6, 34     # The ridges cross at this point.
HATCH = 17, 45        # A rusty hatch on the white roof.
KERB = 29             # A kerb across it.
SMALL_TANKS = (63, 9), (63, 16), (63, 23)
BIG_TANKS = (64.5, 42), (64.5, 57)
CANOPY = 41, 66       # The entrance canopy on the long side, from y to y.
SIDE_DOOR = 148, 160  # A second door, of which only the slab before it shows.
SIDE_UNITS = 84, 98   # Outdoor units on that side.
REACH = 9             # Everything there stays this close to the wall.

# Peach sheets on each slope, from x to x or from y to y; the rest is cream.
BACK_PEACH = (83, 103), (108.5, 110), (115.5, 121.5), (125, 134), (145.5, 146.5), (158, 210)
FRONT_PEACH = (73, 121.5), (125, 139.5)
SIDE_PEACH = ((66, 80), (86.5, 91), (95, 99.5), (104, 106.5), (111, 112.5), (117, 120), (134.5, 143),
              (147, 152), (163.5, 165.5), (177, 181), (188.5, 196))

# Heights in art pixels.
STOREY = 13
EAVE = 3*STOREY+1
RISE = 9              # From the eaves to the ridge.
STRIP_TOP = 35
WHITE_TOP = 49
LEDGE = 2*STOREY+1
HOOD = 16             # Top of the canopy.
OVERHANG = 2

ROSE = ("#b7857f", "#ad7a75", "#c5958e", "#9c6b67")
PANEL = ("#d5aea5", "#cba299", "#e0beb5", "#bd948c")
ROSE_EDGE = "#8f605d"
LEDGE_LIGHT = "#cfc3b6"
LEDGE_SHADE = "#6f5350"
SILL = "#e2cfc5"
FRAME = "#3a3b3d"
GLASS = ("#4d5b5e", "#5d6d6f", "#435053")
GLASS_LIGHT = "#90a6a6"
BLIND = "#cfd6d0"
FOOT = "#8d7a72"
PIPE = "#ece8de"
PIPE_SHADE = "#b5a8a0"

PLASTER = ("#dfe1de", "#d9dbd8", "#e9ebe8", "#c9ccca")
PLASTER_SHADE = "#a7acad"
SCREEN = "#f4f4ee"
BARS = "#d5d8d3"
METER = "#c2c5c1"

CREAM = "#e9dfb6"
PEACH = "#e2b78d"
WEATHER = (255, 250, 225, 70), (255, 250, 225, 40), (120, 84, 48, 36)      # Laid over either color.
RIDGE_CAP = "#f6efd2"
GUTTER = "#f0eee4"
GUTTER_SHADE = "#a39c8b"
VALLEY = "#a3916c"

WHITE_ROOF = "#eceae4"
WHITE_FLECKS = ("#f5f4ef", "#e2dfd8", "#dedad1")
WHITE_RIM = "#faf9f5"
WHITE_INNER = "#b9b8b2"
RUST = ("#a5806a", "#b8937c", "#c9ab97", "#8b6555")
DECK = "#6b6966"
DECK_FLECKS = ("#757370", "#605e5c", "#7e7a73")
DECK_RIM = "#b3aea5"
STEEL = ("#c9cfcf", "#eef2f1", "#8a9395")
TAN = ("#d3bd95", "#e9d8b5", "#a18c69")

CONCRETE = "#c2bcae"
CONCRETE_TOP = "#d3cdbf"
CONCRETE_FLECKS = ("#ded9cc", "#bfb9ab", "#aaa496")
CONCRETE_DARK = "#4c4944"
POST = "#e3dfd4"
POST_SHADE = "#8b867b"
PAVING = "#d0ccc2"
WALK = "#a9685c"
WALK_ROW = "#955a50"


def old_incubation_props(shape, rings, mask):
    """Build 創新育成中心（舊） on its outline; [] if the footprint has changed."""
    return _OldCentre(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _window(wall, x, y, w, h, rng, blinds):
    """A dark frame with two sliding lights, and blinds behind some of them."""
    wall.fill(FRAME, (x, y, w, h))
    half = (w-1)//2
    for left, wide in ((x+1, half-1), (x+half+1, w-half-2)):
        wall.fill(rng.choice(GLASS), (left, y+1, wide, h-1))
        if rng.random() < blinds:
            for k in range(0, wide, 2):
                wall.fill(BLIND, (left+k, y+1, 1, h-2))
        else:
            wall.fill(GLASS_LIGHT, (left, y+1, wide, 1))
    wall.fill(SILL, (x-1, y+h, w+2, 1))


def _bays(count, units=(), pipes=()):
    """A tiled front of ``count`` bays, dark piers around paler panels."""
    def texture(width, rng):
        wall = tiles(width, EAVE, rng, ROSE, 20)
        row = lambda z: EAVE-z
        for bay in range(count):
            left, right = round(width*bay/count)+3, round(width*(bay+1)/count)-3
            w = right-left
            wall.blit(tiles(w, EAVE-3, rng, PANEL, 14), (left, 2))
            wall.fill(ROSE_EDGE, (left-1, 2, 1, EAVE-3))
            for floor, blinds in enumerate((.75, .2, .45)):
                foot = floor*STOREY
                _window(wall, left+1, row(foot+11), w-2, 7, rng, blinds)
            if bay in units:
                floor = units[bay]
                air_conditioner(wall, left+(w-4)//2, row(floor*STOREY+4), 3)
                wall.fill(LEDGE_SHADE, (left+(w-4)//2, row(floor*STOREY+1), 4, 1))
        wall.fill(LEDGE_LIGHT, (0, row(LEDGE), width, 2))          # The ledge below the top floor.
        wall.fill(LEDGE_SHADE, (0, row(LEDGE-2), width, 1))
        wall.fill(ROSE[3], (0, 0, width, 2))                       # Shade under the eaves,
        wall.fill(FOOT, (0, EAVE-1, width, 1))                     # ... and dirt at the foot.
        for share in pipes:
            x = round(share*(width-2))
            wall.fill(PIPE, (x, 1, 1, EAVE-1))
            wall.fill(PIPE_SHADE, (x+1, 1, 1, EAVE-1))
        return wall
    return texture


def _strip_front(width, rng):
    """The narrow wall in front of the water tanks: one blind bay and its pipes."""
    wall = tiles(width, STRIP_TOP, rng, ROSE, 20)
    wall.fill(LEDGE_LIGHT, (0, 0, width, 1))
    wall.fill(LEDGE_SHADE, (0, 1, width, 1))
    for x in (4, 7, 13):
        wall.fill(PIPE, (x, 0, 1, STRIP_TOP))
        wall.fill(PIPE_SHADE, (x+1, 0, 1, STRIP_TOP))
    wall.fill(FOOT, (0, STRIP_TOP-1, width, 1))
    return wall


def _screen(wall, x, y, w, h):
    """A ceramic screen: staggered slots in a white frame."""
    wall.fill(SCREEN, (x, y, w, h))
    for j in range(1, h-1):
        for i in range(1+j % 2, w-1, 2):
            wall.fill(GLASS[0], (x+i, y+j, 1, 1))


def _barred(wall, x, y, w, h):
    wall.fill(PLASTER_SHADE, (x-1, y-1, w+2, h+2))
    wall.fill(GLASS[2], (x, y, w, h))
    for k in range(0, w, 2):
        wall.fill(BARS, (x+k, y, 1, h))
    wall.fill(SCREEN, (x-1, y+h, w+2, 1))


def _plaster_front(width, rng):
    """White plaster with a screen and a barred window on every floor."""
    wall = tiles(width, WHITE_TOP, rng, PLASTER, 40)
    for floor in range(4):
        y = WHITE_TOP-floor*12-10
        if width < 20:                                 # The shaft beside the tanks.
            _screen(wall, 3, y, 8, 7)
            continue
        _screen(wall, 4, y, 7, 7)
        _barred(wall, 14, y, 9, 6)
        if floor % 2 == 0:
            air_conditioner(wall, 28, y+3, 3)
    if width >= 20:
        for x in (2, 25, 34):
            wall.fill(SCREEN, (x, 0, 1, WHITE_TOP))
            wall.fill(PLASTER_SHADE, (x+1, 0, 1, WHITE_TOP))
        wall.fill(METER, (28, WHITE_TOP-9, 4, 5))
        wall.fill(PLASTER_SHADE, (28, WHITE_TOP-7, 4, 1))
    wall.fill(PLASTER_SHADE, (0, 1, width, 1))
    wall.fill(PLASTER_SHADE, (0, WHITE_TOP-2, width, 2))
    return wall


# -- The building -----------------------------------------------------------

class _OldCentre(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, LEFT, RIGHT, DEPTH, WHITE_TOP+14)
        spot = lambda *corners: [self.plan(p) for p in corners]
        self.roofs = self.share(
            white=spot((-5, -5), (WHITE, -5), (WHITE, 90), (-5, 90)),
            strip=spot((WHITE-3, -5), (STRIP, -5), (STRIP, 90), (WHITE-3, 90)),
            metal=())

    def heights(self):
        tops = {"white": WHITE_TOP, "strip": STRIP_TOP, "metal": EAVE}
        return [(roof, tops[name]) for name, roof in self.roofs.items()]

    def spot(self, x, y, z=0):
        """Canvas pixel of a place on the footprint."""
        return self.canvas.point(*self.plan((x, y)), z)

    def side(self, y, out=0):
        """A place ``out`` pixels beside the long wall on the right."""
        (x0, y0), (x1, y1) = OUTLINE[1:3]
        return x0+(x1-x0)*(y-y0)/(y1-y0)+out, y

    def quad(self, color, *places):
        pygame.draw.polygon(self.canvas.ink, color, [self.spot(*p) for p in places])

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.metal_roof()
        self.arm_end()
        self.white_block()
        self.water_tanks()
        self.court_wall()
        self.long_side()
        self.seal([(self.roofs["white"], WHITE_TOP)], PLASTER[1])
        self.seal(self.heights(), ROSE[1])
        return self.canvas.props

    # -- The metal roofs

    def slope(self, corners, light, sheets=(), upright=True):
        """One pitched face with its stripes, ribs and a few weathered spots.

        ``sheets`` run along x if ``upright``, or else along y.
        """
        c, rng = self.canvas, self.rng
        size = c.ink.get_size()
        outline = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.polygon(outline, "white", [self.spot(*p) for p in corners])
        face = pygame.mask.from_surface(outline)
        paint = pygame.Surface(size, pygame.SRCALPHA)
        paint.fill(tone(CREAM, light))
        # Each stripe leans with the slope: its eaves end lies lower than the ridge.
        low, high = (corners[0], corners[1]), (corners[3], corners[2])

        def across(line, value):
            (x0, y0, z0), (x1, y1, z1) = line
            t = (value-x0)/(x1-x0) if upright else (value-y0)/(y1-y0)
            return self.spot(x0+(x1-x0)*t, y0+(y1-y0)*t, z0+(z1-z0)*t)

        for a, b in sheets:
            pygame.draw.polygon(paint, tone(PEACH, light),
                                [across(low, a), across(low, b), across(high, b), across(high, a)])
        ribs = pygame.Surface(size, pygame.SRCALPHA)
        start, stop, step, dark = (70, 214, 4, 34) if upright else (0, 200, 7, 20)
        for value in range(start, stop, step):
            pygame.draw.line(ribs, (96, 70, 40, dark), across(low, value), across(high, value))
        box = face.get_bounding_rects()[0]
        for _ in range(face.count()//60):
            ribs.fill(rng.choice(WEATHER), (rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom),
                                            rng.randint(1, 4), 1))
        paint.blit(ribs, (0, 0))
        c.ink.blit(face.to_surface(setsurface=paint, unsetcolor=(0, 0, 0, 0)), (0, 0))

    def metal_roof(self):
        """Two gables that meet at a hip on the outside and a valley on the court."""
        o, top = OVERHANG, EAVE+RISE
        back = (STRIP, 1.2, EAVE), (OUTLINE[1][0]+o, OUTLINE[1][1]-1.6, EAVE)
        valley = OUTLINE[4][0]-o, OUTLINE[4][1]+o, EAVE
        front = (STRIP, 69.9+o, EAVE), valley
        near_right = OUTLINE[2][0]+o, OUTLINE[2][1]+o, EAVE
        near_left = OUTLINE[3][0]-o, OUTLINE[3][1]+o, EAVE
        cross = (*RIDGE, top)
        west, near = (STRIP, 36.3, top), (RIDGE[0], near_left[1], top)
        self.slope((*back, cross, west), .94, BACK_PEACH)
        self.slope((*front, cross, west), 1.02, FRONT_PEACH)
        self.slope((back[1], near_right, near, cross), .9, upright=False)
        self.slope((valley, near_left, near, cross), 1.0, SIDE_PEACH, upright=False)
        ink = self.canvas.ink
        line = lambda color, a, b, width=1: pygame.draw.line(ink, color, self.spot(*a), self.spot(*b), width)
        drop = lambda p: (p[0], p[1], p[2]-1)
        line(VALLEY, valley, cross)
        line(tone(CREAM, .8), back[1], cross)
        for a, b in ((west, cross), (cross, near)):
            line(tone(CREAM, .78), drop(a), drop(b))
            line(RIDGE_CAP, a, b)
        line(tone(CREAM, .74), back[1], near_right)
        for a, b in ((front[0], valley), (valley, near_left)):     # White gutters round the court,
            line(GUTTER_SHADE, drop(a), drop(b))
            line(GUTTER, a, b)
        for a, b in ((near_left, near), (near, near_right)):       # ... and trim along the gable.
            line(GUTTER_SHADE, drop(a), drop(b))
            line(GUTTER, a, b)
        self.emit(self.canvas.flush_roof, EAVE)

    # -- The walls

    def between(self, a, b, texture, height, light=1.0):
        """A wall from a to b, with a spare column where the outline rounds up."""
        self.stand(self.plan((a[0]-1, a[1])), self.plan(b), texture, height, light)

    def arm_end(self):
        """The near end of the long wing, with sheet metal in its gable."""
        c, (a, b) = self.canvas, (OUTLINE[3], OUTLINE[2])
        self.quad(tone(CREAM, .8), (*a, EAVE-1), (*b, EAVE-1), (RIDGE[0], a[1], EAVE+RISE-1))
        for x in range(round(a[0])+4, round(b[0]), 4):
            rise = RISE*(1-abs(x-RIDGE[0])/(b[0]-RIDGE[0]))-1
            if rise > 1:
                pygame.draw.line(c.ink, tone(CREAM, .7), self.spot(x, a[1], EAVE), self.spot(x, a[1], EAVE+rise))
        u, v = self.spot(RIDGE[0], a[1], EAVE+4)
        c.ink.fill(FRAME, (u-3, v, 6, 3))                          # A louvre in the gable.
        c.ink.fill(GLASS_LIGHT, (u-3, v+1, 6, 1))
        self.emit(c.flush_wall, self.plan(a), self.plan(b))
        self.between(a, b, _bays(4, {0: 1, 2: 0}, (0, 1)), EAVE)

    def court_wall(self):
        """The back wing seen across the court, and the wall below the tanks."""
        left, right = OUTLINE[5], OUTLINE[4]
        middle = STRIP, left[1]+(right[1]-left[1])*(STRIP-left[0])/(right[0]-left[0])
        self.between(middle, right, _bays(4, {0: 1, 1: 0, 2: 1, 3: 1}, (0, .5)), EAVE, .95)
        self.between(left, middle, _strip_front, STRIP_TOP, .88)

    # -- The white end

    def white_block(self):
        c, z, roof = self.canvas, WHITE_TOP, self.roofs["white"]
        self.deck(roof, z, WHITE_ROOF, WHITE_FLECKS, 16)
        rng = self.rng
        for x, y, spread, count in ((*HATCH, 3, 34), (9, 14, 4, 16), (17, 58, 3, 9), (44, 7, 3, 6), (26, 31, 7, 9)):
            for _ in range(count):
                u, v = self.spot(rng.gauss(x, spread), rng.gauss(y, spread*.7), z)
                c.ink.fill(rng.choice(RUST[1:3]), (u, v, rng.randint(1, 3), 1))
        c.clip(roof, z)
        x, y = HATCH
        self.quad(RUST[1], (x-5, y-4, z), (x+5, y-4, z), (x+5, y+3, z), (x-5, y+3, z))
        self.quad(RUST[3], (x-3, y-2, z), (x+4, y-2, z), (x+4, y+2, z), (x-3, y+2, z))
        line = lambda color, a, b: pygame.draw.line(c.ink, color, self.spot(*a, z), self.spot(*b, z))
        for a, b in (((3, KERB), (52, KERB)), ((9, KERB+2), (9, 62)), ((27, KERB+2), (27, 50)), ((15, 6), (15, KERB))):
            line(WHITE_INNER, (a[0]+(a[1] != b[1]), a[1]+(a[1] == b[1])), (b[0]+(a[1] != b[1]), b[1]+(a[1] == b[1])))
            line(WHITE_RIM, a, b)
        for x, y in ((6, 13), (10, 13), (6, 19), (10, 19)):        # Stumps on the far corner.
            u, v = self.spot(x, y, z)
            c.ink.fill(WHITE_INNER, (u, v-1, 2, 3))
            c.ink.fill(WHITE_RIM, (u, v-2, 2, 1))
        self.roofline(roof, z, WHITE_RIM, WHITE_INNER, width=1)
        self.emit(c.flush_roof, z)
        self.between(OUTLINE[7], OUTLINE[6], _plaster_front, WHITE_TOP)
        self.between(OUTLINE[9], OUTLINE[8], _plaster_front, WHITE_TOP, .93)

    def tank(self, x, y, radius, tall, colors):
        """A round tank with a domed lid, lit from the left."""
        ink, (u, v) = self.canvas.ink, self.spot(x, y, STRIP_TOP)
        base, light, dark = colors
        wide, flat = 2*radius, radius+2
        pygame.draw.ellipse(ink, DECK_FLECKS[1], (u-radius+1, v-flat//2, wide+2, flat))
        for k in range(tall):
            pygame.draw.ellipse(ink, dark, (u-radius, v-flat//2-k, wide, flat))
            ink.fill(base, (u-radius+1, v-k, radius, 1))
        pygame.draw.ellipse(ink, base, (u-radius, v-flat//2-tall, wide, flat))
        ink.fill(light, (u-radius//2-1, v-tall-1, max(2, radius-1), 1))
        self.emit(self.canvas.flush_object, *self.plan((x, y)), "building-roof")

    def water_tanks(self):
        """The sunken strip between the white block and the metal roof."""
        for places, args in ((BIG_TANKS, (6, 6, TAN)), (SMALL_TANKS, (3, 4, STEEL))):
            for x, y in sorted(places, key=lambda p: -p[1]):
                self.tank(x, y, *args)
        c, z, roof = self.canvas, STRIP_TOP, self.roofs["strip"]
        self.deck(roof, z, DECK, DECK_FLECKS, 14)
        for a, b in (((56, 31), (71, 34)), ((57, 5), (57, 66)), ((70, 34), (70, 64))):
            pygame.draw.line(c.ink, DECK_FLECKS[1], self.spot(*a, z-1), self.spot(*b, z-1))
            pygame.draw.line(c.ink, STEEL[0], self.spot(*a, z), self.spot(*b, z))
        self.roofline(roof, z, DECK_RIM, DECK_FLECKS[1], self.roofs["white"], self.roofs["metal"], width=1)
        self.emit(c.flush_roof, z)

    # -- What shows of the long side

    def long_side(self):
        """The entrance canopy, two outdoor units and the slab by the other door."""
        c = self.canvas
        a, b = SIDE_DOOR
        self.quad(PAVING, (*self.side(a), 0), (*self.side(a, REACH-2), 0), (*self.side(b, REACH-2), 0), (*self.side(b), 0))
        pygame.draw.line(c.ink, CONCRETE_DARK, self.spot(*self.side(b)), self.spot(*self.side(b, REACH-2)))
        self.emit(c.flush_object, *self.plan(self.side(a)))
        for y in sorted(SIDE_UNITS, reverse=True):
            u, v = self.spot(*self.side(y, 3))
            c.ink.fill(AC, (u, v-6, 5, 2))
            c.ink.fill(AC_SHADE, (u, v-4, 5, 4))
            c.ink.fill(AC_FAN, (u+1, v-3, 3, 2))
            c.ink.fill(CONCRETE_DARK, (u, v, 5, 1))
            self.emit(c.flush_object, *self.plan(self.side(y)))
        self.canopy()

    def canopy(self):
        """A slab on concrete posts that stand outside it and rise past its edge."""
        c, rng, (far, near), out = self.canvas, self.rng, CANOPY, REACH-2
        for y in (near-2, far+3):
            u, v = self.spot(*self.side(y, out))
            c.ink.fill(POST, (u, v-HOOD-3, 1, HOOD+4))
            c.ink.fill(POST_SHADE, (u+1, v-HOOD-3, 1, HOOD+4))
            self.emit(c.flush_object, *self.plan(self.side(y)))
        self.quad(CONCRETE_TOP, (*self.side(far), HOOD), (*self.side(far, out), HOOD),
                  (*self.side(near, out), HOOD), (*self.side(near), HOOD))
        for y in range(far+2, near, 4):                # Its beams print through the top.
            pygame.draw.line(c.ink, CONCRETE_FLECKS[1], self.spot(*self.side(y), HOOD), self.spot(*self.side(y, out-1), HOOD))
        for _ in range(26):
            u, v = self.spot(*self.side(rng.uniform(far+1, near-1), rng.uniform(1, out-3)), HOOD)
            c.ink.fill(rng.choice(CONCRETE_FLECKS), (u, v, rng.randint(1, 2), 1))
        (u, v), (end, _) = self.spot(*self.side(near), HOOD), self.spot(*self.side(near, out), HOOD)
        c.ink.fill(CONCRETE, (u, v, end-u, 2))
        c.ink.fill(CONCRETE_DARK, (u, v+2, end-u, 2))
        for x in range(u+1, end, 2):                   # The row of beam ends under its edge.
            c.ink.fill(CONCRETE, (x, v+2, 1, 2))
        self.emit(c.flush_object, *self.plan(self.side(near)))
        # The pale floor under it, and the brick walk that passes by.
        for color, a, b in ((WALK, near, near+10), (WALK, far-HOOD-6, far), (PAVING, far, near)):
            self.quad(color, (*self.side(a), 0), (*self.side(a, out), 0), (*self.side(b, out), 0), (*self.side(b), 0))
            for y in range(a+1, b, 2) if color == WALK else ():
                pygame.draw.line(c.ink, WALK_ROW, self.spot(*self.side(y)), self.spot(*self.side(y, out)))
        self.quad(tone(PAVING, .62), (*self.side(far), 0), (*self.side(far, out), 0),
                  (*self.side(near-3, out), 0), (*self.side(near-3), 0))
        self.emit(c.flush_object, *self.plan(self.side(far-HOOD-6)))
