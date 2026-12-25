"""科儀中心 (貴重儀器中心): a low brick house with a garden on its roof.

References:
- Google Street View, July 2017, from the platform it shares with 工程一館
  (24.79479 N, 120.99636 E and 24.79476 N, 120.99609 E), and visitors' photo
  spheres from 2026: the platform at 24.79474 N, 120.99653 E and 24.79464 N,
  120.99669 E, the south-west road at 24.79464 N, 120.99602 E and the lane behind
  it at 24.79445 N, 120.99662 E.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.

map.svg turns the campus so that the platform side, real north-east, faces the
viewer and the lane side, real south-east, shows as a steep sliver on the left:
- Red-brown brick with pale bands. Next to the platform a single storey has three
  groups of windows in grey frames, below a railing and the trees of the roof
  garden. The taller part on the left has the entrance, set back behind a brick
  pier, under large windows.
- At the north corner, a brick portal frames the stairs to the roof garden, and a
  pale terrace runs back from it along the side.
- On the lane side a floor more is in view, with a shutter door under a small
  round awning.

Plan x runs along the platform from the east corner, d runs into the building,
both in art pixels.
"""
import math

import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, air_conditioner, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = ((0.0, 48.5), (224.5, 1.0), (258.5, 158.5), (30.0, 204.5))

# Plan stations read off the orthophoto.
TALL = 92             # The three-storey part ends here,
STRIP = 190           # ... the roof garden here, and the pale terrace at the corner.
ENTRANCE = 60, 86, 7  # The recess from x to x, and its depth.
PORTAL = 199, 226, 6  # The frame around the garden stairs, and its thickness.
RISE = 34             # The stairs reach the terrace this far in.
RECESS = 8, 37, 16, 76           # Air conditioners in a well of the tall roof.
HOUSE = 4, 45, 82, 158           # The roof house, parted by a wall
PARTY = 119                      # ... at this depth.

# Heights in art pixels.
GARDEN = 19
TERRACE = 13
MAIN = 34
PENTHOUSE = MAIN+10
WELL = MAIN-7
FRAME = 27
DOOR_TOP = 14

BRICK = ("#a06f61", "#94655a", "#b78676", "#7c5248")
BAND = "#cdae9e"
COPING = "#d9c3b5"
COPING_SHADE = "#8d6a5e"
FRAME_GREY = "#a9aba8"
GLASS = ("#4c5c62", "#5d7076", "#43535a")
GLINT = "#9fb9bf"
CURTAIN = "#c3c4b7"
LOUVRE = "#e4e2da"
LOUVRE_ROW = "#b7b5ac"
DARK = "#2d3033"
STEEL = "#dfe4e4"
STEEL_SHADE = "#8c9496"
SHUTTER = "#c9ccca"
SHUTTER_ROW = "#a7abaa"
AWNING = "#7d8f97"

ROOF = "#8a7061"
ROOF_FLECKS = ("#957a6a", "#7f6759", "#917567", "#9b8271")
STAINS = ("#75604f", "#6d5a4c")
MOSS = ("#7c7b57", "#6f6f4e")
PINK = "#d5b9ab"
PINK_FLECKS = ("#dfc6b9", "#caac9d", "#d0b3a4", "#e3cfc4")
PINK_STAIN = ("#b99d90", "#a98f83", "#c9a293")
GRASS = "#7d8a52"
GRASS_FLECKS = ("#8d995c", "#6d7b48", "#98a066", "#76734c", "#86804f")
PATH = "#77736a"
PATH_FLECKS = ("#827e74", "#6b675f")
TILE = "#b0604f"
TILE_FLECKS = ("#bd705d", "#a25545", "#b86857")
STEP = "#c98f7d"
STEP_LIGHT = "#e6c5b4"
STEP_SHADE = "#8a5a4c"
LEAVES = ("#4f7444", "#70904f", "#36532f", "#93aa5f")

TREES = (             # (x, d, crown) in the roof garden, nearest first.
    (113, 18, 10), (186, 22, 8), (131, 38, 8), (114, 51, 11), (103, 68, 9), (112, 86, 11),
    (151, 107, 8), (106, 112, 10), (185, 123, 9), (106, 131, 11), (124, 143, 9),
)


def instrument_center_props(shape, rings, mask):
    """Build 科儀中心 on its outline; [] if the footprint has changed."""
    return _Center(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _brick(width, height, rng, bands=()):
    """Long bricks with pale bands, given as heights above the pavement."""
    wall = tiles(width, height, rng, BRICK, 22)
    for z in bands:
        wall.fill(BAND, (0, height-z, width, 1))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(COPING_SHADE, (0, 1, width, 1))
    wall.fill(BRICK[3], (0, height-1, width, 1))
    return wall


def _glazing(wall, x, y, w, h, rng, leaf=5):
    """Grey-framed lights with a curtain or some sky in a few of them."""
    wall.fill(FRAME_GREY, (x, y, w, h))
    for left in range(x+1, x+w-1, leaf):
        span = min(leaf-1, x+w-1-left)
        wall.fill(rng.choice(GLASS), (left, y+1, span, h-2))
        chance = rng.random()
        if chance < .2:
            wall.fill(CURTAIN, (left, y+1, span, (h-2)//2))
        elif chance < .6:
            wall.fill(GLINT, (left, y+1, max(1, span//2), 1))
    wall.fill(BRICK[3], (x, y+h, w, 1))


def _garden_front(width, rng):
    """The storey on the platform: three groups of windows over louvres."""
    wall = _brick(width, GARDEN, rng, (GARDEN-4, 3))
    for k in range(3):
        x = 5+round(k*(width-4)/3)
        w = round((width-4)/3)-7
        _glazing(wall, x, 5, w, 8, rng)
        wall.fill(FRAME_GREY, (x, 8, w, 1))
        for left, span in ((x+1, 9), (x+w-8, 7)):      # White louvres under the lights.
            wall.fill(LOUVRE, (left, 11, span, 4))
            for row in (12, 14):
                wall.fill(LOUVRE_ROW, (left, row, span, 1))
        air_conditioner(wall, x+w//2-2, 10, 3)
    return wall


def _tall_front(width, rng):
    """Two storeys of windows beside the deep entrance and its brick pier."""
    wall = _brick(width, MAIN, rng, (MAIN-4, 18, 16, 3))
    at = lambda x: round(x*width/TALL)
    left, right, _ = ENTRANCE
    _glazing(wall, at(6), 6, at(27)-at(6), 9, rng)
    _glazing(wall, at(32), 6, at(53)-at(32), 9, rng)
    _glazing(wall, at(left)+1, 6, at(right)-at(left)-2, 9, rng, 6)
    _glazing(wall, at(6), 21, at(27)-at(6), 7, rng)
    _glazing(wall, at(32), 21, at(53)-at(32), 7, rng)
    for x, y in ((12, 13), (40, 13), (20, 26)):
        air_conditioner(wall, at(x), y, 3)
    wall.fill((0, 0, 0, 0), (at(left), MAIN-DOOR_TOP, at(right)-at(left), DOOR_TOP))
    wall.fill(BAND, (at(left), MAIN-DOOR_TOP-1, at(right)-at(left), 1))
    wall.fill(BRICK[2], (at(right), 2, 2, MAIN-3))     # The tall pier catches the light.
    wall.fill(BRICK[3], (width-1, 2, 1, MAIN-3))
    wall.fill(BRICK[3], (at(left)-1, MAIN-DOOR_TOP, 1, DOOR_TOP-1))
    return wall


def _doors(width, rng):
    """Glazed double doors at the back of the recess."""
    wall = _brick(width, DOOR_TOP, rng)
    wall.fill(FRAME_GREY, (3, 2, width-6, DOOR_TOP-2))
    for x in range(4, width-4, 4):
        wall.fill(rng.choice(GLASS), (x, 3, 3, 2))
        wall.fill(rng.choice(GLASS), (x, 6, 3, DOOR_TOP-6))
        wall.fill(GLINT, (x, 6, 1, 3))
    return wall


def _lane_side(width, rng):
    """The steep south-east side: few, plain openings on three floors."""
    wall = _brick(width, MAIN, rng, (MAIN-4, 23, 12))
    for x in (4, 10, 16, 23):
        for y in (5, 15):
            wall.fill(FRAME_GREY, (x-1, y, 5, 6))
            wall.fill(GLASS[0], (x, y+1, 3, 4))
            wall.fill(GLASS[1], (x, y+1, 1, 4))
    for x in (4, 23):
        wall.fill(FRAME_GREY, (x-1, MAIN-9, 5, 5))
        wall.fill(GLASS[0], (x, MAIN-8, 3, 3))
    wall.fill(SHUTTER, (11, MAIN-9, 7, 9))
    for row in range(MAIN-8, MAIN, 2):
        wall.fill(SHUTTER_ROW, (11, row, 7, 1))
    return wall


# -- The building -----------------------------------------------------------

class _Center(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[3], OUTLINE[2], 163, PENTHOUSE+30)
        w0, w1, d0, d1 = RECESS
        self.roofs = self.share(
            well=((w0, d0), (w1, d0), (w1, d1), (w0, d1)),
            house=self.rectangle(HOUSE),
            tall=((-9, -6), (TALL, -6), (TALL, 180), (-9, 180)),
            stairs=((PORTAL[0], -6), (PORTAL[1], -6), (PORTAL[1], RISE), (PORTAL[0], RISE)),
            strip=((STRIP, -6), (250, -6), (250, 180), (STRIP, 180)),
            garden=())

    @staticmethod
    def rectangle(box):
        x0, x1, d0, d1 = box
        return (x0, d0), (x1, d0), (x1, d1), (x0, d1)

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.awning()
        self.portal()
        self.trees()
        self.penthouse()
        self.tall_part()
        self.garden()
        self.terrace()
        self.seal(self.heights(), BRICK[0])
        return self.canvas.props

    def heights(self):
        tops = {"well": WELL, "house": PENTHOUSE, "tall": MAIN, "garden": GARDEN, "strip": TERRACE}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def railing(self, a, b, z, height=4):
        """Thin steel posts under a handrail."""
        c, count = self.canvas, max(1, round(math.dist(a, b)/5))
        for k in range(count+1):
            x, d = a[0]+(b[0]-a[0])*k/count, a[1]+(b[1]-a[1])*k/count
            c.line(STEEL_SHADE, (x, d, z), (x, d, z+height-1))
        c.line(STEEL, (*a, z+height), (*b, z+height))

    # -- The tall part

    def awning(self):
        """A small round hood over the shutter on the lane side."""
        c, d0, d1 = self.canvas, 58, 76
        rows = [(-5*math.sin(math.pi*k/6), 12-3*math.cos(math.pi*k/6)) for k in range(4)]
        for (x0, z0), (x1, z1) in zip(rows, rows[1:]):
            c.face(AWNING, (x0, d1, z0+4), (x0, d0, z0+4), (x1, d0, z1+1), (x1, d1, z1+1))
        c.line(tone(AWNING, 1.3), (0, d1, 15), (0, d0, 15))
        c.line(tone(AWNING, .7), (-5, d1, 13), (-5, d0, 13))
        self.emit(c.flush_wall, (0, d1), (0, d0))

    def tall_part(self):
        c, roof, z = self.canvas, self.roofs["tall"], MAIN
        self.deck(roof, z, ROOF, ROOF_FLECKS, 12)
        for x, d, size, colors, count in ((66, 60, 13, STAINS, 110), (70, 120, 11, STAINS, 90), (62, 24, 8, MOSS, 46),
                                          (76, 92, 8, ROOF_FLECKS[-1:], 50), (68, 146, 7, MOSS, 40)):
            self.blotch(x, d, z, size, colors, count)
        self.slab(STAINS[1], HOUSE[1], HOUSE[1]+6, HOUSE[2], HOUSE[3], z)      # The house's shade.
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["house"])
        self.emit(c.flush_roof, z)
        self.plant()
        left, right, deep = ENTRANCE
        self.stand(self.plan(OUTLINE[0]), (0, 0), _lane_side, z, .92)
        self.stand((0, 0), (TALL, 0), _tall_front, z)
        c.face(tone(BRICK[0], .72), (right, deep, 0), (right, 0, 0), (right, 0, DOOR_TOP), (right, deep, DOOR_TOP))
        for k in range(3):                             # Steps up to the doors.
            self.slab(STEP_LIGHT, left, right, k*2, deep, k+1)
            c.line(STEP_SHADE, (left, k*2, k), (right, k*2, k))
        self.emit(c.flush_wall, (left, 0), (right, 0))
        self.stand((left, deep), (right, deep), _doors, DOOR_TOP, .8)

    def plant(self):
        """The well of air conditioners near the east corner."""
        c, roof, z, (x0, x1, d0, d1) = self.canvas, self.roofs["well"], WELL, RECESS
        self.deck(roof, z, "#8f8c86", ("#9a9791", "#827f79"), 10)
        c.clip(roof, z)
        for d in (d0+5, d0+17, d0+29, d0+41):
            for x in (x0+4, x0+17):
                self.box(x, x+9, d, d+6, z, 5, AC, AC_SHADE, "#6f6c67")
                u, v = c.point(x+4.5, d+3, z+5)
                pygame.draw.ellipse(c.ink, AC_FAN, (u-2, v-1, 5, 3))
        self.emit(c.flush_roof, z)
        for a, b, light in (((x0, d1), (x1, d1), .85), ((x1, d1), (x1, d0), .78)):
            self.stand(a, b, lambda w, rng: _brick(w, MAIN, rng), MAIN, light, WELL)

    def penthouse(self):
        """A roof house with red tiles on one half and plant on the other."""
        c, roof, z, (x0, x1, d0, d1) = self.canvas, self.roofs["house"], PENTHOUSE, HOUSE
        self.deck(roof, z, TILE, TILE_FLECKS, 9)
        self.slab("#8d8a84", x0, x1, PARTY, d1, z)
        self.roofline(roof, z, COPING, COPING_SHADE)
        self.slab(COPING, x0, x1, PARTY-1, PARTY+1, z)
        self.box(x0+10, x0+26, PARTY+10, PARTY+24, z, 6, AC, AC_SHADE, "#6f6c67")
        u, v = c.point(x0+18, PARTY+17, z+6)
        pygame.draw.ellipse(c.ink, AC_FAN, (u-5, v-3, 10, 7))
        c.ink.fill("#7b8285", (u-4, v, 8, 1))
        self.emit(c.flush_roof, z)
        self.stand((x0, d1), (x0, d0), lambda w, rng: _brick(w, z, rng), z, .92, MAIN)
        self.stand((x0, d0), (x1, d0), self.house_front, z, 1, MAIN)

    @staticmethod
    def house_front(width, rng):
        wall = _brick(width, PENTHOUSE, rng)
        wall.fill(DARK, (7, 4, 5, 6))
        wall.fill("#8f9c9f", (8, 5, 3, 5))
        _glazing(wall, 20, 4, 14, 4, rng)
        return wall

    # -- The garden and its stairs

    def trees(self):
        c = self.canvas
        for k, (x, d, size) in enumerate(TREES):
            self.tree(x, d, GARDEN, size, ("instrument-garden", k))
            self.emit(c.flush_object, x, d)

    def garden(self):
        """Grass and a dark path up on the low roof, behind a railing."""
        c, roof, z, rng = self.canvas, self.roofs["garden"], GARDEN, self.rng
        self.railing((TALL+1, 1), (STRIP, 1), z)
        self.emit(c.flush_wall, (TALL, 0), (STRIP, 0))
        self.deck(roof, z, GRASS, GRASS_FLECKS, 7)
        for x, d, size in ((140, 70, 12), (124, 110, 10), (176, 60, 8), (120, 30, 8)):
            self.blotch(x, d, z, size, GRASS_FLECKS[3:], 60)
        self.slab(PATH, 157, 170, 12, 158, z)
        self.slab(PATH, 96, 170, 8, 14, z)
        for _ in range(240):
            c.ink.fill(rng.choice(PATH_FLECKS), (*c.point(rng.uniform(158, 169), rng.uniform(10, 156), z), rng.randint(1, 3), 1))
        for x in (156, 170):
            c.line("#9c968a", (x, 14, z), (x, 158, z))
        for x, d, size in ((145, 24, 6), (141, 56, 7), (176, 90, 7), (178, 44, 6), (136, 92, 7), (148, 136, 7), (177, 146, 6),
                           (99, 46, 6), (128, 122, 6)):
            self.shrub(x, d, size, z, LEAVES)
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["tall"], self.roofs["house"])
        self.emit(c.flush_roof, z)
        self.stand((TALL, 0), (STRIP, 0), _garden_front, z)
        # Beyond the strip, the garden's own wall rises above the terrace, out of sight.

    def portal(self):
        """The brick frame at the north corner."""
        c, (x0, x1, thick) = self.canvas, PORTAL
        low, near, far = FRAME-6, x0-6, self.width
        for a, b, z0, z1 in ((near, x0, 0, FRAME), (x1, far, 0, FRAME), (x0, x1, low, FRAME)):
            width = max(1, c.span((a, 0), (b, 0)))
            wall = tiles(width, z1-z0, self.rng, BRICK, 22)
            if z0 == 0:
                wall.fill(BRICK[3], (0, z1-1, width, 1))
            c.sheet(wall, (a, 0), (b, 0), z1)
        c.line(BAND, (near, 0, FRAME-4), (far, 0, FRAME-4))
        c.line(BRICK[3], (x0, 0, low), (x1, 0, low))
        for x in (x0-1, far-1):
            c.line(BRICK[3], (x, 0, 1), (x, 0, FRAME-1))
        self.slab(COPING, near, far, 0, thick, FRAME)
        self.slab(tone(COPING, .93), near+2, far-2, 2, thick-1, FRAME)
        self.emit(c.flush_wall, (near, 0), (far, 0))

    def terrace(self):
        """The pale strip along the side, reached through the portal."""
        c, roof, z, (x0, x1, _) = self.canvas, self.roofs["strip"], TERRACE, PORTAL
        self.flight()
        self.emit(c.flush_wall, (x0, 0), (x1, 0))
        self.deck(roof, z, PINK, PINK_FLECKS, 9)
        for x, d, size, count in ((212, 70, 9, 60), (205, 120, 8, 50), (222, 100, 6, 30), (210, 148, 6, 30)):
            self.blotch(x, d, z, size, PINK_STAIN, count)
        for d in range(44, 160, 12):
            c.line(PINK_STAIN[2], (STRIP, d, z), (233, d, z))
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["garden"], self.roofs["stairs"])
        self.slab(COPING_SHADE, STRIP, STRIP+1, 0, 163, z)
        self.emit(c.flush_roof, z)
        for a, b in ((STRIP, x0), (x1, self.width)):
            self.stand((a, 0), (b, 0), lambda w, rng: _brick(w, TERRACE, rng, (TERRACE-4, 3)), z)

    def flight(self, treads=8):
        """Pink-nosed steps that climb away from the viewer inside the frame."""
        c, (x0, x1, _) = self.canvas, PORTAL
        run = RISE/treads
        for k in reversed(range(treads)):
            low, high = TERRACE*k/treads, TERRACE*(k+1)/treads
            self.slab(STEP, x0, x1, k*run, (k+1)*run, high)
            c.face(STEP_SHADE, (x0, k*run, low-1), (x1, k*run, low-1), (x1, k*run, high), (x0, k*run, high))
            c.line(STEP_LIGHT, (x0, k*run, high), (x1, k*run, high))
