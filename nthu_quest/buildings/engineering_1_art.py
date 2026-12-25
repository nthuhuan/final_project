"""工程一館: nine tiled storeys around a brick platform shared with 科儀中心.

References:
- The university's campus map photograph (工程一館, https://campusmap.cc.nthu.edu.tw),
  which shows the whole north-east front across the lawn.
- Google Street View, July 2017: the platform at 24.79479 N, 120.99636 E and
  24.79476 N, 120.99609 E, the lawn road at 24.79526 N, 120.99601 E and
  24.79540 N, 120.99612 E, and the south-west road at 24.79446 N, 120.99581 E;
  and visitors' photo spheres on the platform from 2026.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for every roof.

map.svg turns the campus so that real north-east faces the viewer:
- Seen from the left, the front runs from the pale south-east stair end along a
  lower wing with ribbon windows, past the light grey lift shaft that stands out
  above the roofs, to the taller north block, whose corner overhangs a
  two-storey portico.
- Rose tiles carry a thin pale band on every floor. Each window is split by a
  concrete shelf: the air conditioners sit in the dark slot above it, and teal
  panes slide below.
- The south-west wing runs away from the viewer. Where it meets the long wing, a
  round pavilion opens on the platform. That side is hidden by nine storeys, so
  the pavilion gets its own occluder and stays visible when the building fades.

Plan x runs along the north-east front from its south-east end, d runs into the
building, both in art pixels from the near-left corner.
"""
import math

import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, air_conditioner, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (366.5, 26.5), (373.5, 298.0), (3.0, 303.5), (0.5, 249.5), (10.0, 249.5), (6.5, 217.5),
    (210.5, 213.5), (213.0, 220.5), (217.5, 220.5), (217.0, 205.5), (222.0, 189.5), (236.0, 173.0),
    (256.5, 157.0), (276.0, 148.0), (288.0, 149.0), (288.5, 13.0), (327.0, 1.5), (328.0, 26.0),
)

# Plan stations read off the orthophoto.
STAIR = 28, 54        # The south-east stair end: its width and its depth.
SHAFT = 253, 291, 43  # The lift shaft from x to x, and its depth.
CORNER = 350          # The north block's light corner strip starts here.
PORTICO = 334, 8      # The open corner below it, and how deep it goes.
BLOCK = 83            # Depth of the north block.
COURT = 288           # The south-west wing starts here.
TAIL = 272            # ... and its lower end block here.
WELL = 334, 366, 198, 266
RADIUS = 70           # The pavilion's curve around the inner corner,
CANOPY = 12           # ... and the width of its glass ring.

# Heights in art pixels.
STOREY = 9
WING = 9*STOREY+3
BLOCK_TOP = WING+8
SHAFT_TOP = WING+14
STAIR_TOP = WING+4
TAIL_TOP = WING-4
TERRACE = WING-11     # The floor of the sunken roof terrace.
PORTICO_TOP = 2*STOREY
PAVILION = 22

ROSE = ("#b3938a", "#aa8a81", "#c2a49b", "#98786f")
GREY = ("#c6c1b7", "#bdb8ae", "#d3cec4", "#a9a49a")
ROSE_BAND = "#d8c4ba"
GREY_BAND = "#b59a90"
CONCRETE = "#aaa59c"
SHELF = "#d5d0c5"
SILL = "#857c76"
SLOT = "#3b4143"
TEAL = ("#7fa5a3", "#8fb5b1", "#6d9493", "#5f8587")
TEAL_FRAME = "#48605f"
GLINT = "#c3dcd8"
CURTAIN = ("#c4c5b8", "#d6d4c5")
LOUVRE = "#e6e4dc"
LOUVRE_ROW = "#b9b7ae"
RED_FRAME = "#9c4a41"
DARK = "#2b3235"

ROOF = "#5d5c61"
ROOF_FLECKS = ("#67666b", "#545358", "#62605f", "#6f6d6d")
STAINS = ("#6e6b68", "#757068")
WET = ("#4f4f55", "#4a4a50")
RIM = "#dcd4c5"
RIM_SHADE = "#8c867d"
PALE_SLAB = "#dcc8be"
PALE_FRONT = "#a8968b"
PIPE = "#74b5ab"
PIPE_LIGHT = "#9ad2c8"
PIPE_SHADE = "#3c4b4c"
TANK = "#d9dcc4"
TANK_SHADE = "#a6aa92"
PATCH = "#4fb45f"
PATCH_LIGHT = "#7fd084"
TERRACOTTA = "#a65d4d"
TERRACOTTA_FLECKS = ("#b56c5a", "#965243", "#ad6655")
LEAVES = ("#4f7444", "#70904f", "#36532f", "#93aa5f")
GARDEN = "#55724a"
SILVER = "#ccd6d8"
SILVER_SHADE = "#8d9b9f"
CANOPY_GLASS = ("#9db8bd", "#89a8ae")


def engineering_1_props(shape, rings, mask):
    """Build 工程一館 on its outline; [] if the footprint has changed."""
    return _Engineering(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _floors(height):
    """The first texture row of every storey, from the ground up."""
    return [height-(k+1)*STOREY for k in range(9)]


def _panes(wall, x, y, w, rng, rows=2):
    """Teal sliding leaves below the shelf, now and then with a curtain."""
    wall.fill(TEAL_FRAME, (x, y, w, rows))
    for left in range(x, x+w, 5):
        leaf = min(4, x+w-left)
        wall.fill(rng.choice(TEAL), (left, y, leaf, rows))
        chance = rng.random()
        if chance < .16:
            wall.fill(rng.choice(CURTAIN), (left, y, leaf, rows))
        elif chance < .5:
            wall.fill(GLINT, (left, y, min(2, leaf), 1))


def _window(wall, x, y, w, rng, cooler=.4):
    """One storey's opening, from its dark slot down to the sill."""
    wall.fill(CONCRETE, (x-1, y+2, w+2, 6))
    wall.fill(SLOT, (x, y+3, w, 1))
    wall.fill(SHELF, (x-1, y+4, w+2, 1))
    _panes(wall, x, y+5, w, rng)
    wall.fill(SILL, (x-1, y+7, w+2, 1))
    for left in range(x+1, x+w-4, 8):
        if rng.random() < cooler:
            air_conditioner(wall, left+rng.randint(0, 2), y+2)


def _crown(wall, rows):
    """The blank parapet: a pale coping above one dark joint."""
    width = wall.get_width()
    wall.fill(RIM, (0, 0, width, 1))
    wall.fill(tone(RIM_SHADE, 1.1), (0, rows, width, 1))


def _wing_front(width, rng):
    """Ribbon windows between rose piers; louvres screen the lowest floor."""
    wall = tiles(width, WING, rng, ROSE, 34)
    bays = 7
    for floor, y in enumerate(_floors(WING)):
        wall.fill(ROSE_BAND, (0, y, width, 1))
        for k in range(bays):
            left, right = round(width*k/bays)+3, round(width*(k+1)/bays)-3
            _window(wall, left, y, right-left, rng)
            if floor:
                continue
            for x in range(left, right-6, 14):     # White louvres and a door or two.
                wall.fill(LOUVRE, (x, y+3, 7, 5))
                for row in (4, 6):
                    wall.fill(LOUVRE_ROW, (x, y+row, 7, 1))
    for x in (round(width*3/bays), round(width*5/bays)):
        wall.fill(ROSE[3], (x, 1, 1, WING-1))      # Expansion joints.
    wall.fill(tone(ROSE[3], .8), (width-3, WING-SHAFT_TOP+16, 3, WING))     # The shaft's shade.
    _crown(wall, 2)
    wall.fill(tone(ROSE[3], .85), (0, WING-1, width, 1))
    return wall


def _stair_front(width, rng):
    """The pale stair end: a landing window between every two floors."""
    wall = tiles(width, STAIR_TOP, rng, GREY, 34)
    for floor, y in enumerate(_floors(STAIR_TOP)):
        wall.fill(GREY_BAND, (0, y, width, 1))
        _window(wall, 4, y, 8, rng, .2)
        if floor:                                  # The stair's own lights sit half a floor lower.
            wall.fill(CONCRETE, (width-10, y+5, 6, 5))
            wall.fill(DARK, (width-9, y+6, 4, 3))
            wall.fill(TEAL[2], (width-9, y+6, 2, 2))
    wall.fill(DARK, (width-11, STAIR_TOP-8, 7, 8))
    wall.fill(TEAL[3], (width-10, STAIR_TOP-7, 2, 7))
    wall.fill(TEAL[2], (width-7, STAIR_TOP-7, 2, 7))
    wall.fill(GREY[3], (width-1, 0, 1, STAIR_TOP))
    _crown(wall, 3)
    wall.fill(GREY[3], (0, STAIR_TOP-1, width, 1))
    return wall


def _shaft_front(width, rng):
    """The lift shaft: plain light tiles, thin rose bands and narrow lights."""
    wall = tiles(width, SHAFT_TOP, rng, GREY, 34)
    middle = width//2
    for y in _floors(SHAFT_TOP):
        wall.fill(GREY_BAND, (0, y, width, 1))
        wall.fill(GREY_BAND, (0, y+2, width, 1))
        wall.fill(CONCRETE, (middle+6, y+3, 5, 5))
        wall.fill(SLOT, (middle+7, y+3, 3, 4))
        wall.fill(TEAL[1], (middle+7, y+5, 2, 2))
    wall.fill(GREY[3], (middle, 5, 1, SHAFT_TOP-5))
    wall.fill(GREY[2], (middle+1, 5, 1, SHAFT_TOP-5))
    wall.fill(GREY[2], (0, 0, 2, SHAFT_TOP))       # It stands proud of both neighbours.
    wall.fill(GREY[3], (width-1, 0, 1, SHAFT_TOP))
    _crown(wall, 4)
    wall.fill(GREY[3], (0, SHAFT_TOP-1, width, 1))
    return wall


def _block_front(width, rng):
    """The north block's grid of windows and its pale overhanging corner."""
    wall = tiles(width, BLOCK_TOP, rng, ROSE, 34)
    at = lambda x: round((x-SHAFT[1])*width/(370.5-SHAFT[1]))
    corner = at(CORNER)
    wall.blit(tiles(width-corner, BLOCK_TOP, rng, GREY, 34), (corner, 0))
    for y in _floors(BLOCK_TOP):
        wall.fill(ROSE_BAND, (0, y, corner, 1))
        wall.fill(GREY_BAND, (corner, y, width-corner, 1))
        for k in range(4):
            _window(wall, 3+round(k*(corner-2)/4), y, 10, rng, .35)
        _window(wall, corner+5, y, width-corner-10, rng, .5)
    wall.fill(ROSE_BAND, (0, 5, corner, 1))
    wall.fill(GREY_BAND, (corner, 5, width-corner, 1))
    wall.fill(GREY[3], (corner, 1, 1, BLOCK_TOP))
    wall.fill(tone(ROSE[3], .9), (0, 1, 1, BLOCK_TOP))
    _crown(wall, 3)
    wall.fill(tone(ROSE[3], .85), (0, BLOCK_TOP-1, width, 1))
    left, top = at(PORTICO[0]), BLOCK_TOP-PORTICO_TOP
    wall.fill((0, 0, 0, 0), (left, top, width-left, PORTICO_TOP))
    wall.fill(SHELF, (left-1, top-2, width-left+1, 1))           # The portico's concrete beam,
    wall.fill(CONCRETE, (left-1, top-1, width-left+1, 1))
    for x in (left-2, width-5):                                  # ... and its white-tiled columns.
        wall.fill(GREY[2], (x, top, 5, PORTICO_TOP))
        wall.fill(GREY[3], (x+4, top, 1, PORTICO_TOP))
        for y in range(top+3, BLOCK_TOP, 4):
            wall.fill(GREY[1], (x, y, 4, 1))
    return wall


def _portico_back(width, rng):
    """Red-framed glazing behind the columns."""
    wall = tiles(width, PORTICO_TOP, rng, ROSE, 30)
    wall.fill(RED_FRAME, (2, PORTICO_TOP-14, width-4, 14))
    for x in range(3, width-3, 5):
        for y, h in ((PORTICO_TOP-13, 4), (PORTICO_TOP-8, 8)):
            wall.fill(rng.choice(("#4b5c5d", "#5a6e6e", "#42514f")), (x, y, 4, h))
            wall.fill("#8fa9a8", (x, y, 1, 2))
    return wall


def _plain(colors, height):
    """A blank side wall with its floor bands, too steep for any window."""
    def wall(width, rng):
        image = tiles(width, height, rng, colors, 40)
        for y in range(height-STOREY, 0, -STOREY):
            image.fill(GREY_BAND if colors is GREY else ROSE_BAND, (0, y, width, 1))
        image.fill(RIM, (0, 0, width, 1))
        return image
    return wall


# -- The building -----------------------------------------------------------

class _Engineering(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[2], OUTLINE[1], 300, SHAFT_TOP+20)
        self.corners = [self.plan(p) for p in OUTLINE]
        (stair, deep), (x0, x1, back) = STAIR, SHAFT
        w0, w1, d0, d1 = WELL
        self.roofs = self.share(
            pavilion=((209, 79.8), (216, 79.6), (x0, 81.8), (COURT, BLOCK), (COURT, 160), (200, 160), (200, 88), (209, 88)),
            stair=((-9, -6), (stair, -6), (stair, deep), (-9, deep)),
            shaft=((x0, -6), (x1, -6), (x1, back), (x0, back)),
            block=((x0, -6), (385, -6), (385, BLOCK), (x0, BLOCK)),
            well=((w0, d0), (w1, d0), (w1, d1), (w0, d1)),
            tail=((280, TAIL), (385, TAIL), (385, 310), (280, 310)),
            side=((COURT-6, BLOCK), (385, BLOCK), (385, TAIL), (COURT-6, TAIL)),
            wing=())

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.stair_end()
        self.shaft()
        self.north_block()
        self.long_wing()
        self.side_wing()
        self.seal(self.heights(), GREY[1])
        self.pavilion()
        return self.canvas.props

    def heights(self):
        tops = {"stair": STAIR_TOP, "shaft": SHAFT_TOP, "block": BLOCK_TOP, "wing": WING, "side": WING,
                "well": TERRACE, "tail": TAIL_TOP}
        return [(self.roofs[name], z) for name, z in tops.items()]

    # -- The front

    def stair_end(self):
        c, roof, z = self.canvas, self.roofs["stair"], STAIR_TOP
        self.deck(roof, z, ROOF, ROOF_FLECKS)
        self.blotch(14, 30, z, 6, STAINS, 30)
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.slab(RIM, 2, STAIR[0]-2, 36, 38, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[3], (0, 0), _plain(GREY, z), z)
        self.stand((0, 0), (STAIR[0], 0), _stair_front, z)

    def shaft(self):
        c, roof, z, (x0, x1, back) = self.canvas, self.roofs["shaft"], SHAFT_TOP, SHAFT
        self.deck(roof, z, ROOF, ROOF_FLECKS)
        self.blotch(270, 22, z, 7, STAINS, 34)
        self.roofline(roof, z, RIM, RIM_SHADE)
        self.box(x1-14, x1-7, 12, 18, z, 4, PALE_SLAB, PALE_FRONT)
        self.emit(c.flush_roof, z)
        self.stand((x0, 0), (x1, 0), _shaft_front, z)
        self.stand((x0, back), (x0, 0), _plain(GREY, z), z, .95)

    def north_block(self):
        c, roof, z = self.canvas, self.roofs["block"], BLOCK_TOP
        x0, x1, back = SHAFT
        self.deck(roof, z, ROOF, ROOF_FLECKS)
        self.blotch(318, 34, z, 11, STAINS, 80)
        self.blotch(300, 66, z, 9, WET, 60)
        self.slab(WET[0], x1, x1+5, 0, back, z)    # Shade beside the shaft.
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["shaft"])
        self.slab(RIM, x1+20, x1+22, 2, BLOCK-2, z)
        self.box(341, 362, 12, 44, z, 6, PALE_SLAB, PALE_FRONT, WET[1])    # The stair house.
        self.slab(tone(PALE_SLAB, .93), 344, 359, 16, 40, z+6)
        for x, d in ((300, 16), (304, 60), (330, 66)):
            self.unit(x, d, z)
        self.emit(c.flush_roof, z)
        end, (left, deep) = self.width, PORTICO
        self.stand((x1, 0), (end, 0), _block_front, z, .98)
        self.slab("#a39a90", left, end, 0, deep+1, 0)
        for x in range(round(left)+5, round(end), 7):
            c.line("#8d847b", (x, 0, 0), (x, deep, 0))
        self.emit(c.flush_wall, (left, 0), (end, 0))
        self.stand((left, deep), (end, deep), _portico_back, PORTICO_TOP, .82)
        self.stand((x0, BLOCK), (x0, back), _plain(GREY, z), z, .95)

    def long_wing(self):
        """Cooling plant on a dark roof, joined by teal pipes."""
        c, roof, z = self.canvas, self.roofs["wing"], WING
        self.deck(roof, z, ROOF, ROOF_FLECKS)
        for x, d, size, colors, count in ((60, 60, 12, STAINS, 80), (120, 66, 10, WET, 60), (205, 62, 12, STAINS, 80),
                                          (45, 20, 8, WET, 50), (160, 8, 9, STAINS, 40)):
            self.blotch(x, d, z, size, colors, count)
        self.slab(WET[1], SHAFT[0]-5, SHAFT[0], 0, SHAFT[2], z)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["stair"], self.roofs["shaft"], self.roofs["block"])
        for x in (238, 201, 162, 125, 88, 48, 16):     # Units along the court edge,
            self.unit(x, 74, z, 8)
        for a, b in (((249, 48.5), (33, 45)), ((249, 52.5), (33, 49)), ((201, 47), (201, 30)), ((149, 46), (149, 30)),
                     ((66, 46), (66, 30))):
            self.pipe(a, b, z)
        for x, d in ((245, 24), (110, 26)):            # ... water tanks,
            self.tank(x, d, z)
        for x in (224, 195, 168, 141, 84):             # ... and the cooling towers.
            self.cooler(x, 22, z)
        for x, d in ((50, 22), (36, 30)):
            self.unit(x, d, z)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[5], self.corners[4], _plain(GREY, z), z, .95)
        self.stand((STAIR[0], 0), (SHAFT[0], 0), _wing_front, z)

    def pipe(self, a, b, z):
        c = self.canvas
        c.line(PIPE_SHADE, (*a, z-1), (*b, z-1))
        c.line(PIPE, (*a, z+1), (*b, z+1))
        if a[1] < b[1]+5 and abs(a[0]-b[0]) > 9:
            c.line(PIPE_LIGHT, (*a, z+2), (*b, z+2))
        else:
            c.line(PIPE_LIGHT, (a[0]-1, a[1], z+1), (b[0]-1, b[1], z+1))

    def cooler(self, x, d, z):
        """A white cooling tower with a black fan in its lid."""
        self.box(x-8, x+8, d-6, d+6, z, 7, AC, AC_SHADE, WET[1])
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z+7)
        pygame.draw.ellipse(ink, AC_SHADE, (u-6, v-5, 12, 10))
        pygame.draw.ellipse(ink, AC_FAN, (u-5, v-4, 10, 8))
        ink.fill("#7b8285", (u-4, v, 8, 1))
        ink.fill("#7b8285", (u, v-3, 1, 6))
        for k in range(-6, 7, 3):
            p = self.canvas.point(x+k, d-6, z+3)
            ink.fill("#86837a", (*p, 1, 3))

    def tank(self, x, d, z):
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, z)
        pygame.draw.ellipse(ink, WET[1], (u-4, v-3, 12, 8))
        for k in range(9):
            pygame.draw.ellipse(ink, TANK_SHADE if k < 8 else TANK, (u-5, v-4-k, 10, 7))
            ink.fill(TANK, (u-4, v-1-k, 3, 1))
        ink.fill(TANK_SHADE, (u-1, v-10, 2, 1))

    # -- Away from the front

    def side_wing(self):
        """The south-west wing with its sunken terrace, and its lower tail."""
        c, z, well = self.canvas, WING, self.roofs["well"]
        roof, tail = self.roofs["side"], self.roofs["tail"]
        self.deck(roof, z, ROOF, ROOF_FLECKS)
        for x, d, size, colors, count in ((318, 130, 14, STAINS, 130), (345, 165, 12, WET, 90), (310, 220, 9, STAINS, 60),
                                          (322, 178, 8, ("#8a857c", "#7d786f"), 50)):
            self.blotch(x, d, z, size, colors, count)
        # The terrace is left out of this roof, so it gets a coping of its own.
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["block"], tail)
        self.slab(RIM, COURT+2, 368, 186, 188, z)
        self.slab(RIM_SHADE, COURT+2, 368, 185, 186, z)
        for x, d in ((331, 124), (333, 161)):          # Two bright green covers.
            self.slab(PATCH, x-11, x+11, d-4, d+4, z)
            self.slab(PATCH_LIGHT, x-10, x+10, d+1, d+3, z)
        for d in (97, 139, 150, 191, 202, 244, 253):
            self.unit(COURT+4, d, z, 7)
        hole = pygame.Mask(c.ink.get_size())       # Keep paint and plant off the terrace.
        hole.draw(well, (round(c.offset.x), round(c.offset.y)-z))
        hole.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.emit(c.flush_roof, z)
        self.stand(self.corners[15], self.corners[14], _plain(GREY, z), z, .95)
        self.terrace()
        z = TAIL_TOP
        self.deck(tail, z, ROOF, ROOF_FLECKS)
        self.blotch(308, 284, z, 6, STAINS, 30)
        self.roofline(tail, z, RIM, RIM_SHADE, roof)
        self.emit(c.flush_roof, z)

    def terrace(self):
        """Red tiles and potted plants in a well below the roof."""
        c, z, well, (w0, w1, d0, d1) = self.canvas, TERRACE, self.roofs["well"], WELL
        self.deck(well, z, TERRACOTTA, TERRACOTTA_FLECKS, 9)
        for d in range(round(d0)+8, round(d1), 8):
            c.line("#8f4e40", (w0, d, z), (w1, d, z))
        c.clip(well, z)
        for x, d, size in ((340, 254, 9), (349, 260, 8), (359, 252, 10), (341, 236, 7), (360, 232, 8), (350, 222, 7)):
            self.shrub(x, d, size, z, LEAVES)
        self.emit(c.flush_roof, z)
        self.stand((w0, d1), (w1+1, d1), lambda w, rng: tiles(w, WING, rng, GREY, 30), WING, .9, TERRACE)

    def pavilion(self):
        """The round entrance hall on the platform: a glass ring about plants.

        Nine storeys stand in front of it, so it keeps clear of the building's
        own cut-outs and fades separately.
        """
        c, roof = self.canvas, self.roofs["pavilion"]
        cover, occluder = self.cover, c.occluder
        self.cover, c.occluder = pygame.Mask(c.ink.get_size()), ("pavilion", occluder[1])
        centre, z = (COURT, BLOCK), PAVILION
        for x, d, size in ((243, 92, 8), (262, 94, 10), (279, 97, 9), (252, 103, 9), (270, 106, 10), (261, 114, 9),
                           (280, 118, 8)):
            self.shrub(x, d, size, z, LEAVES)
            self.emit(c.flush_object, x, d)
        self.deck(roof, z, "#7f7b74", ("#8a867e", "#757169"), 12)
        ring = lambda radius, degrees: (centre[0]+radius*math.cos(math.radians(degrees)),
                                        centre[1]+radius*math.sin(math.radians(degrees)))
        inner = [ring(RADIUS-CANOPY-3, a) for a in range(86, 186, 4)]
        c.face(GARDEN, *[(x, d, z) for x, d in inner], (*centre, z))
        for _ in range(260):                           # Ground cover, and a path to the doors.
            angle, radius = self.rng.uniform(88, 182), self.rng.uniform(4, RADIUS-CANOPY-5)
            c.ink.fill(self.rng.choice(LEAVES[:3]), (*c.point(*ring(radius, angle), z), self.rng.randint(1, 3), 1))
        c.face("#a39d92", *[(*ring(r, a), z) for r, a in ((4, 120), (RADIUS-CANOPY-3, 130), (RADIUS-CANOPY-3, 138), (4, 160))])
        for k in range(0, 100, 5):                     # Silver louvres fan out across the glass.
            a, b = 84+k, 89+k
            c.face(CANOPY_GLASS[k//5 % 2], *[(*ring(r, t), z) for r, t in
                   ((RADIUS+2, a), (RADIUS+2, b), (RADIUS-CANOPY, b), (RADIUS-CANOPY, a))])
            c.line(SILVER, (*ring(RADIUS+2, a), z), (*ring(RADIUS-CANOPY, a), z))
        for radius, color in ((RADIUS-CANOPY-1, SILVER_SHADE), (RADIUS-CANOPY, SILVER), (RADIUS-CANOPY/2, SILVER),
                              (RADIUS+1, SILVER), (RADIUS, SILVER)):
            for a in range(84, 186, 3):
                c.line(color, (*ring(radius, a), z), (*ring(radius, a+3), z))
        c.clip(roof, z)
        self.emit(c.flush_roof, z)
        self.cover, c.occluder = cover, occluder
