"""工科館: a long white slab with a three-bay portico of black glass (1985).

Photographs of the portico and wings by the university:
https://attractions.site.nthu.edu.tw/p/16-1515-186986.php?Lang=en
Both ends were studied in Google Street View (August 2017), from the road at
24.79115 N, 120.99151 E and the car park at 24.79104 N, 120.99036 E. The roof
follows the NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2). The department's floor
plans give the bays: https://ess.site.nthu.edu.tw/p/412-1351-3591.php?Lang=zh-tw

map.svg turns the campus so that real north faces the lower right and real
east faces the lower left, which leaves two sides in view:
- The north front, to the right. No photograph of it was found behind its trees,
  but the plans make it the twin of the photographed south front. The lobby has
  doors on both sides, the top floor has a balcony on both sides, and the same
  three bays sit back between the wings. So it is drawn like the south front,
  with the stair core that the plans show behind its middle bay. The conifers,
  the name board and the rubble slope are borrowed from the south side.
- The east end, to the left: two blank towers, each with one stack of slot
  windows near its outer corner. The side door lies deep between them under a
  concrete canopy, with steps, a ramp with steel rails and a dark red lamp.

The hill climbs two storeys from east to west. The lowest floor of the west
wing is therefore earth, held back by a rubble slope in the photographs. The
map is flat, so the storey that shows only beside the east door is left out.

Plan x runs west along the north front and d runs south into the building.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


PARAPET = 10          # The tall blank band above the top windows.
STOREY = 11
FLOORS = 4
PLINTH = 2
HEIGHT = PARAPET+FLOORS*STOREY+PLINTH
LAP = 2               # Spare rows of wall that tuck under the roof's edge.
CROWN = 8             # Headroom for the roof railing.
SUNK = 3              # The white deck lies this far below its parapet.
NORTH_LIGHT = .95     # The north front turns a little away from the light.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (1.1, 302.2), (22.0, 326.2), (33.9, 317.2), (47.2, 334.4), (36.6, 343.9), (59.1, 370.4),
    (421.1, 70.6), (399.3, 45.0), (388.5, 53.9), (374.5, 37.1), (385.0, 28.2), (362.1, 1.3),
)
# Stations along the north front, scaled from the plan of the third floor.
EAST_WING = (31, 152)
WEST_WING = (309, 438)
BAYS = ((152, 188), (197, 264), (273, 309))
WINDOWS = 14          # In each wing, on each floor.
RECESS = 4            # Depth of the glass hall behind its piers.
BALCONY = PARAPET+9   # Rows down to the balcony's slab, and to the glass below.
HALL = BALCONY+4
CORE = 27             # Length of the grey-roofed tower at each corner.
BANK = 6              # Reach of the rubble slope; a walker keeps 10 away.

TILE = "#e8e5db"
TILE_JOINT = "#dfdbd0"
TILE_LIGHT = "#f6f4ec"
TILE_SHADE = "#c9c5ba"
STAIN = "#d4cfc3"
FOOT = "#a9a498"
SOFFIT = "#8f8b81"
GLASS = "#3d474a"
GLASS_DARK = "#24292b"
GLASS_SKY = "#62757b"
FRAME = "#57524b"
BLINDS = ("#a39c8c", "#8a8577", "#b7af9c")
AC = "#f4f4ee"
AC_SHADE = "#a9aca6"
FAN = "#5b6263"

HALL_GLASS = "#1f2324"
HALL_PANE = "#2b3234"
HALL_SKY = "#46545a"
MULLION = "#4f4940"
TRANSOM = "#38342f"
LANDING = "#8a816e"
DOOR = "#b9b4a4"
LAMPLIGHT = "#e6cf8f"
PAVING = "#c9bda9"
TREAD = "#ded5c5"
RISER = "#9d9382"
RAILING = "#33312e"
PLANT = "#7fa052"

LEAVES = ("#2f5233", "#3f6b3f", "#244028", "#5b8a4e")
GRASSES = ("#7c9a4c", "#93ad5c", "#678341")
RUBBLE = "#69635a"
STONES = ("#8d8678", "#7b7467", "#9c9586", "#6c665a", "#a59d8c")
SIGN = "#23292b"
SIGN_EDGE = "#4b5456"
SIGN_TEXT = "#d9d5c3"

CONCRETE = "#cdc9be"
CONCRETE_DARK = "#8e8a80"
GRANITE = "#86857f"
STEEL = "#dfe4e3"
STEEL_DARK = "#8b9291"
LAMP = "#713039"
LAMP_GLASS = "#f0e3b6"
NOTICES = ("#e7c64a", "#f3f1e6", "#cfd6d4")

COPING = "#f8f5ec"
DECK = "#eeebe2"
DECK_SEAM = "#e0dcd1"
DECK_FLECKS = ("#f7f4ec", "#e5e1d6", "#eae3d6")
DECK_PATCH = "#d9e4e3"
DECK_STAINS = ("#d3cdc0", "#b7b0a2")
PARAPET_INSIDE = "#d8bf9b"       # The inner face of the parapet is painted tan.
PARAPET_RIB = "#f1e4cd"
LID = "#b1aa9f"
LID_DARK = "#8f887d"
LID_LIGHT = "#c6bfb3"
VENT = "#4c4a46"


# 工科館 on the name board: only the weight of each character at this size.
NAME = (("###", ".#.", "###"), ("##.", "###", "#.#"), (".##", "###", "##."))


def ess_hall_props(shape, rings, mask):
    """Build 工科館 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = []
    for corner in OUTLINE:
        point = min(rings[0], key=lambda p: p.distance_to(corner))
        if point.distance_to(corner) > 1.5:
            return []
        corners.append(point)
    return _Hall(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _tiles(width, height, rng):
    """Small white mosaic tile, streaked by the rain below its coping."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(TILE)
    for y in range(2, height, 3):
        wall.fill(TILE_JOINT, (0, y, width, 1))
    for _ in range(width//7):
        wall.fill(STAIN, (rng.randrange(width), 1, 1, rng.randint(2, PARAPET-2)))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_SHADE, (0, height-PLINTH, width, 1))
    wall.fill(FOOT, (0, height-1, width, 1))
    return wall


def _slot(wall, x, top, rng, *, unit=False):
    """A tall narrow window of seven rows in its deep reveal, over a thick sill."""
    wall.fill(GLASS, (x, top, 3, 7))
    wall.fill(GLASS_DARK, (x, top, 3, 1))
    wall.fill(FRAME, (x, top+4, 3, 1))
    if rng.random() < .35:
        wall.fill(GLASS_SKY, (x+rng.randrange(2), top+1, 1, 2))
    elif rng.random() < .5:
        wall.fill(rng.choice(BLINDS), (x, top+1, 3, rng.choice((1, 2, 2))))
    wall.fill(TILE_LIGHT, (x+3, top, 1, 7))      # The reveal that faces the sun.
    wall.fill(COPING, (x-1, top+7, 5, 1))
    wall.fill(SOFFIT, (x, top+8, 4, 1))
    if unit:
        wall.fill(AC, (x, top+4, 4, 3))
        wall.fill(FAN, (x+1, top+5, 1, 1))
        wall.fill(AC_SHADE, (x+3, top+4, 1, 3))


def _wing(width, rng, floors=FLOORS):
    """Rows of slot windows; the rubble slope hides any floor left out."""
    wall = _tiles(width, HEIGHT, rng)
    for floor in range(floors):
        for k in range(WINDOWS):
            x = round((k+.5)*width/WINDOWS)-2
            _slot(wall, x, PARAPET+floor*STOREY, rng, unit=rng.random() < .16)
    return wall


def _tower(width, rng, at):
    """The blank end of the building with one stack of slots."""
    wall = _tiles(width, HEIGHT, rng)
    for floor in range(FLOORS):
        _slot(wall, round(width*at)-2, PARAPET+floor*STOREY, rng, unit=floor == 2)
    return wall


def _frame(width, bays, rng):
    """The portico's concrete frame, with each bay's balcony and a clear hall."""
    wall = _tiles(width, HEIGHT, rng)
    for left, right in bays:
        span = right-left
        # Balcony: shaded windows behind a thin dark rail.
        wall.fill(GLASS, (left, PARAPET, span, BALCONY-PARAPET))
        wall.fill(GLASS_DARK, (left, PARAPET, span, 2))
        for x in range(left+2, right-3, 4):
            wall.fill(FRAME, (x, PARAPET+2, 1, 5))
            if rng.random() < .35:
                wall.fill(rng.choice((GLASS_SKY, *BLINDS)), (x+1, PARAPET+2, 2, rng.choice((1, 2, 3))))
        wall.fill(SOFFIT, (left, BALCONY-2, span, 2))
        wall.fill(RAILING, (left, BALCONY-3, span, 1))
        for x in range(left, right, 3):
            wall.fill(RAILING, (x, BALCONY-3, 1, 3))
        wall.fill(TILE_LIGHT, (right-1, PARAPET+1, 1, BALCONY-PARAPET-1))
        wall.fill(COPING, (left, BALCONY, span, 1))
        wall.fill(TILE, (left, BALCONY+1, span, HALL-BALCONY-1))
        wall.fill((0, 0, 0, 0), (left, HALL, span, HEIGHT-HALL))
    # Planters stand on the last balcony, as in the photographs.
    left, right = bays[-1]
    for x in range(left+span//2, right-3, 3):
        wall.fill(PLANT, (x, BALCONY-3, 2, 2))
        wall.fill(LEAVES[1], (x+1, BALCONY-2, 1, 1))
    return wall


def _curtain(width, height, rng, *, lobby=False):
    """Three storeys of black glass in a bronze grid, with the lobby behind."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(HALL_GLASS)
    for y in range(1, height, 4):
        for x in range(1, width, 4):
            if rng.random() < .4:
                wall.fill(HALL_PANE, (x, y, 3, 3))
            if rng.random() < (.3 if y < height//2 else .1):
                wall.fill(HALL_SKY, (x+rng.randrange(2), y, 2, rng.choice((1, 2))))
    if lobby:
        middle, step = width//2, height//2+4
        for i in range(14):
            wall.fill(LANDING, (middle-7+i, step+i//2, 1, 1))
    for y in range(0, height, 4):
        wall.fill(TRANSOM, (0, y, width, 1))
    # The corridor rails on the middle floor read as pale lines through the glass.
    for y in (height//2, height//2+2):
        wall.fill(LANDING, (1, y, width-2, 1))
    for x in range(0, width, 4):
        wall.fill(MULLION, (x, 0, 1, height))
    for at in (.2, .4, .6, .8) if lobby else (.3, .7):
        wall.fill(AC_SHADE, (round(width*at), height//3, 2, 1))
    if lobby:
        for at in (.22, .78):     # A pair of doors on either side of the stair.
            x = round(width*at)-3
            wall.fill(DOOR, (x, height-8, 7, 8))
            wall.fill(HALL_PANE, (x+1, height-7, 2, 7))
            wall.fill(HALL_PANE, (x+4, height-7, 2, 7))
            wall.fill(LAMPLIGHT, (x+1, height-7, 5, 1))
    return wall


def _lapped(wall):
    """Repeat the coping above the wall so no gap opens under the roof."""
    width, height = wall.get_size()
    image = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        image.blit(wall, (0, y), (0, 0, width, 1))
    image.blit(wall, (0, LAP))
    return image


def _conifer(image, x, foot, height, rng):
    """One of the dark junipers clipped to a column before the side bays."""
    for row in range(height):
        half = min(3, 1+row//4) if row < height-3 else 2
        y = foot-height+row
        image.fill(LEAVES[0], (x-half, y, 2*half+1, 1))
        image.fill(LEAVES[2], (x+half-1, y, 2, 1))
        if rng.random() < .75:
            image.fill(LEAVES[1], (x-half+rng.randrange(half+1), y, rng.choice((1, 2)), 1))
        if rng.random() < .35:
            image.fill(LEAVES[3], (x-half+rng.randrange(half+1), y, 1, 1))


# -- The building -----------------------------------------------------------

class _Hall:
    def __init__(self, shape, corners, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "ess-hall")))
        near, west = corners[5], corners[6]
        along = (west-near).normalize()
        inward = pygame.Vector2(along.y, -along.x)
        depth = max((p-near).dot(inward) for p in corners)
        self.canvas = PlanCanvas(shape, (near, west, west+inward*depth, near+inward*depth),
                                 headroom=HEIGHT+CROWN)
        self.corner = [pygame.Vector2((p-near).dot(along), (p-near).dot(inward)) for p in corners]
        self.walls = []

    def build(self):
        self.north_front()
        self.east_end()
        self.settle()
        self.roof()
        self.railing()
        return self.canvas.props

    # -- Walls --------------------------------------------------------------

    def keep(self, *path):
        """Lift the ink off the canvas as one wall standing on ``path``."""
        ink = self.canvas.ink
        box = ink.get_bounding_rect()
        self.walls.append((box, ink.subsurface(box).copy(), path))
        ink.fill(0, box)

    def settle(self):
        """Trim each wall by the roof and the walls before it, nearest first."""
        c = self.canvas
        cover = pygame.Mask(c.ink.get_size())
        for box, art, path in sorted(self.walls, key=lambda wall: -sum(c.at(*p).y for p in wall[2])/len(wall[2])):
            c.ink.blit(art, box)
            c.erase(self.mask, HEIGHT)
            ink = pygame.mask.from_surface(c.ink)
            cover.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
            cover.draw(ink, (0, 0))
            c.flush_wall(*path)

    def stand(self, a, b, texture, light=1.0):
        """``texture`` is called with the wall's width in screen columns."""
        wall = _lapped(texture(self.canvas.span(a, b)))
        self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, HEIGHT+LAP)

    def north_front(self):
        rng, length = self.rng, self.corner[6].x
        (e0, e1), (w0, w1) = EAST_WING, WEST_WING
        self.portico(e1, w0)
        for a, b, texture in (
                (0, e0, lambda w: _tiles(w, HEIGHT, rng)),
                (e0, e1, lambda w: _wing(w, rng)),
                (w0, w1, lambda w: _wing(w, rng, FLOORS-1)),
                (w1, length, lambda w: _tiles(w, HEIGHT, rng))):
            self.stand((a, 0), (b, 0), texture, NORTH_LIGHT)
        self.bank(w0+4, length-3)
        for (x0, x1), heights in zip(BAYS[::2], ((17, 21, 18), (18, 20, 16))):
            for k, height in enumerate(heights):
                x, y = self.canvas.point(x0+(x1-x0)*(.24+.26*k), -2)
                _conifer(self.canvas.ink, x, y, height, rng)
        self.keep((0, 0), (length, 0))
        # Past the near tower, the far one shows its top across the west porch.
        far = self.corner[9:11]
        self.stand(*far, lambda w: _tiles(w, HEIGHT, rng), NORTH_LIGHT*.9)
        self.keep(*far)

    def portico(self, x0, x1):
        """Glass halls set back behind piers that line up with both wings."""
        c, rng = self.canvas, self.rng
        top = HEIGHT-HALL
        for k, (a, b) in enumerate(BAYS):
            # Back the whole flight of steps, so rounding leaves no pinholes in it.
            c.face(PAVING, (a, 0, 0), (b, 0, 0), (b, RECESS, RECESS), (a, RECESS, RECESS))
            c.line(PAVING, (a, 0, 0), (b, 0, 0), 2)
            glass = _curtain(c.span((a, RECESS), (b, RECESS)), top+1, rng, lobby=k == 1)
            c.sheet(glass, (a, RECESS), (b, RECESS), top+3)
            for d in range(3):                   # Steps run from pier to pier.
                c.line(RISER, (a, d, d), (b, d, d))
                c.line(TREAD, (a, d+.6, d+1), (b, d+.6, d+1))
            # The pier beyond each bay catches the light. It stands free of the
            # glass but for a beam at each floor, with a dark gap between beams.
            c.face(TILE_LIGHT, (b, 0, 2), (b, RECESS, 2), (b, RECESS, top+3), (b, 0, top))
            for floor in range(3):
                z = 3+floor*STOREY
                c.line(SOFFIT, (b, RECESS*.6, z), (b, RECESS*.6, min(top, z+STOREY-4)))
        start, columns = c.point(x0, 0)[0], c.span((x0, 0), (x1, 0))
        bays = [(c.point(a, 0)[0]-start, c.point(b, 0)[0]-start) for a, b in BAYS]
        bays[0], bays[-1] = (1, bays[0][1]), (bays[-1][0], columns-1)
        self.stand((x0, 0), (x1, 0), lambda w: _frame(w, bays, rng), NORTH_LIGHT)

    def bank(self, x0, x1):
        """The rubble slope that stands in for the west wing's lowest floor."""
        c, rng = self.canvas, self.rng
        top = STOREY+PLINTH-1
        c.face(RUBBLE, (x0, -BANK, 0), (x1, -BANK, 0), (x1, 0, top), (x0, 0, top))
        left, right = c.point(x0, 0)[0], c.point(x1, 0)[0]
        courses = 10
        for t in range(courses):
            d, z = -BANK+BANK*t/courses, top*t/courses
            x = x0+rng.random()*3
            while x < x1-3:
                stone = rng.choice((2, 3, 3, 4))
                u, v = c.point(x, d, z)
                c.ink.fill(rng.choice(STONES), (u, v-1, min(stone, 3), rng.choice((1, 2))))
                x += stone+1.5
        c.face(tone(STONES[2], 1.08), (x0, 0, 0), (x0, -BANK, 0), (x0, 0, top))
        c.line(STONES[3], (x0, -BANK, 0), (x0, 0, top))
        # Grass along the crest, with a few shrubs against the wall.
        for u in range(left, right):
            x = x0+(x1-x0)*(u-left)/(right-left)
            _, v = c.point(x, 0, top)
            c.ink.fill(rng.choice(GRASSES), (u, v-rng.choice((1, 1, 2)), 1, 3))
        for x in range(round(x0)+10, round(x1)-6, 17):
            u, v = c.point(x+rng.randrange(6), -1, top)
            size = rng.choice((5, 6, 7))
            pygame.draw.ellipse(c.ink, LEAVES[2], (u-size//2, v-4, size+1, 6))
            pygame.draw.ellipse(c.ink, LEAVES[1], (u-size//2, v-4, size, 4))
            c.ink.fill(LEAVES[3], (u-1, v-4, 2, 1))
        # The black name board at the foot of the slope, beside the portico.
        a, b, foot = x0+4, x0+24, -BANK-1
        c.face(SIGN, (a, foot, 1), (b, foot, 1), (b, foot, 7), (a, foot, 7))
        c.line(SIGN_EDGE, (a, foot, 7), (b, foot, 7))
        for k, glyph in enumerate(NAME):
            u, v = c.point(a+2.5+5.6*k, foot, 5)
            for row, bits in enumerate(glyph):
                for column, dot in enumerate(bits):
                    if dot == "#":
                        c.ink.fill(SIGN_TEXT, (u+column, v+row, 1, 1))

    def east_end(self):
        v, rng = self.corner, self.rng
        self.stand(v[4], v[5], lambda w: _tower(w, rng, .74))
        self.keep(v[4], v[5])
        self.ramp()
        self.stand(v[0], v[1], lambda w: _tower(w, rng, .34))
        self.notices()
        self.keep(v[0], v[1])
        self.porch()

    def notices(self):
        """Papers taped up beside the steps."""
        c, d = self.canvas, self.corner[1].y
        for k, color in enumerate(NOTICES):
            u, w = c.point(0, d+4+3*k, 9-k % 2)
            c.ink.fill(color, (u, w, 2, 2))

    def porch(self):
        """The side door, deep between the towers under its canopy."""
        c, rng, v = self.canvas, self.rng, self.corner

        def blank(w):
            wall = _tiles(w, HEIGHT, rng)
            for floor in range(FLOORS-1):     # A slit of a vent on each floor.
                wall.fill(GLASS, (w//2, PARAPET+floor*STOREY+1, 1, 4))
            return wall

        def windows(w):
            wall = _tiles(w, HEIGHT, rng)
            for floor in range(FLOORS):
                wall.fill(GLASS_DARK, (0, PARAPET+floor*STOREY, w, 6))
                wall.fill(COPING, (0, PARAPET+floor*STOREY+6, w, 1))
            return wall

        back, side = v[3], v[1]
        # Back the whole slot first, so rounding leaves no pinholes in it.
        c.face(CONCRETE_DARK, (v[4].x, v[4].y, 0), (*side, 0), (*v[2], 0), (*back, 0))
        self.stand(v[1], v[2], blank, NORTH_LIGHT*.9)
        self.stand(v[2], v[3], windows)
        # Broad steps climb to the platform before the door.
        d0, d1 = v[4].y, v[1].y
        for k in range(4):
            x, z = .5+2*k, k
            c.face(TREAD, (x, d0, z), (x, d1, z), (back.x, d1, z), (back.x, d0, z))
            c.line(RISER, (x, d0, z), (x, d1, z))
        c.face(tone(PAVING, .62), (8, d0, 4), (8, d1, 4), (back.x, d1, 4), (back.x, d0, 4))
        self.keep(v[1], v[2], v[3])
        # The canopy's slab spans from one tower to the other.
        low, high = STOREY+3, STOREY+8
        # Its shade swallows the doors, where one tube light burns.
        c.face(HALL_GLASS, (5, d1, 7), (5, d0, 7), (5, d0, low), (5, d1, low))
        c.line(MULLION, (5, (d0+d1)/2+4, 7), (5, (d0+d1)/2+4, low))
        c.line(LAMPLIGHT, (5, d1-5, low-4), (5, d1-11, low-4))
        c.face(CONCRETE, (1, d0, high), (1, d1, high), (back.x, d1, high), (back.x, d0, high))
        c.line(CONCRETE_DARK, (back.x, d0, high), (back.x, d1, high))
        c.face(TILE_LIGHT, (1, d1, high), (1, d0, high), (1, d0, low), (1, d1, low))
        c.line(COPING, (1, d1, high), (1, d0, high))
        c.line(SOFFIT, (1, d1, low), (1, d0, low))
        self.keep((1, d1), (1, d0))

    def ramp(self):
        """A granite ramp with steel rails along the foot of the near tower."""
        c, d0, d1 = self.canvas, self.corner[4].y, 11
        x = -6
        c.face(CONCRETE, (-1, d0, 4), (x, d0, 4), (x, d1, 0), (-1, d1, 0))
        c.face(GRANITE, (x, d0, 0), (x, d0, 4), (x, d1, 1), (x, d1, 0))
        for rise, color in ((8, STEEL), (5, STEEL_DARK)):
            c.line(color, (x, d0, 4+rise), (x, d1, rise))
        for k in range(5):
            d, z = d0+(d1-d0)*k/4, 4*(1-k/4)
            c.line(STEEL, (x, d, z), (x, d, z+8))
        self.lamp(-7, d0-5)
        self.keep((x, d0+5), (x, d1-2))

    def lamp(self, x, d):
        """A dark red post with a four-sided lantern."""
        c = self.canvas
        u, v = c.point(x, d)
        c.ink.fill(LAMP, (u, v-16, 1, 16))
        c.ink.fill(LAMP, (u-1, v-1, 3, 1))
        c.ink.fill(LAMP, (u-1, v-17, 3, 1))
        c.ink.fill(LAMP_GLASS, (u-1, v-20, 3, 3))
        c.ink.fill(LAMP, (u+1, v-20, 1, 3))
        c.ink.fill(LAMP, (u-2, v-21, 5, 1))
        c.ink.fill(LAMP, (u-1, v-22, 3, 1))

    # -- Roof ---------------------------------------------------------------

    def patch(self, color, x0, x1, d0, d1, z=HEIGHT-SUNK):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def roof(self):
        c, v, rng = self.canvas, self.corner, self.rng
        z, deck = HEIGHT, HEIGHT-SUNK
        length, depth = v[6].x, c.length
        east, west, back = CORE, length-CORE, depth-3
        c.stamp(self.mask, z, COPING)
        # The white deck fills everything between the four grey corners.
        plates = ((east, west, 0, back), (v[2].x+3, east, v[4].y+2, v[1].y-2),
                  (west, v[8].x-3, v[7].y+2, back))
        for plate in plates:
            self.patch(DECK, *plate)
        for x in range(east+14, round(west), 17):
            c.line(DECK_SEAM, (x, 0, deck), (x, back, deck))
        for _ in range(900):
            x, d = rng.uniform(east, west), rng.uniform(0, back)
            c.ink.fill(rng.choice(DECK_FLECKS), (*c.point(x, d, deck), rng.randint(1, 4), 1))
        # An expansion joint, a resurfaced strip and the stains of old puddles.
        c.line(DECK_STAINS[1], (247, 0, deck), (247, back, deck))
        self.patch(DECK_PATCH, 418, 435, 3, 52)
        self.patch("#e4ebe7", west, v[8].x-3, v[7].y+4, v[9].y+6)
        for x, d, size in ((399, 17, 5), (402, 33, 4), (140, 37, 3), (146, 74, 7), (33, 70, 6)):
            u, w = c.point(x, d, deck)
            blot = pygame.Rect(0, 0, size+2, size//2+2)
            blot.center = u, w
            pygame.draw.ellipse(c.ink, DECK_STAINS[0], blot.move(-1, 0))
            pygame.draw.ellipse(c.ink, DECK_STAINS[1], blot.inflate(-2, -1))
            for _ in range(size*2):
                c.ink.fill(DECK_STAINS[0], (round(u+rng.gauss(0, size)), round(w+rng.gauss(0, size*.6)), 1, 1))
        self.parapets(east, west, back, deck)
        self.lids(east, west, back)
        c.clip(self.mask, z)
        # With no outer inset rim() trims the mask it is given, so lend it a copy.
        c.stamp(rim(self.mask.copy(), 0, 2), z, COPING)
        c.stamp(rim(self.mask.copy(), 0, 1), z, TILE_LIGHT)
        c.clip(self.mask, z)
        c.flush_roof(z)

    def parapets(self, east, west, back, deck):
        """Inner faces of the far parapets, tan with pale ribs, and the near coping."""
        c, v = self.canvas, self.corner
        turn = v[8].x-3
        for a, b in (((east, back), (turn, back)), ((turn, v[7].y+2), (turn, back)),
                     ((west, 2), (west, v[7].y+2))):
            c.face(PARAPET_INSIDE, (*a, deck), (*b, deck), (*b, HEIGHT), (*a, HEIGHT))
            a, b = pygame.Vector2(a), pygame.Vector2(b)
            for k in range(1, round(a.distance_to(b)/9)):
                foot = a.lerp(b, k*9/a.distance_to(b))
                c.line(PARAPET_RIB, (*foot, deck), (*foot, HEIGHT))
        for x in (east, west):
            c.line(COPING, (x, 0, HEIGHT), (x, v[4].y+1, HEIGHT), 2)
        c.line(PARAPET_RIB, (east, 4, HEIGHT), (west, 4, HEIGHT))
        c.face(COPING, (east, 0, HEIGHT), (west, 0, HEIGHT), (west, 3, HEIGHT), (east, 3, HEIGHT))

    def lids(self, east, west, back):
        """Grey slabs over the stair towers and washrooms at the four corners."""
        c, v, rng = self.canvas, self.corner, self.rng
        length = v[6].x
        for x0, x1, d0, d1, vent in (
                (2, east-1, 2, v[4].y-1, True), (west+1, length-2, 2, v[7].y-1, True),
                (1, east-1, v[1].y+2, back+1, False), (v[8].x, length-2, v[9].y+2, back+1, False)):
            color = LID if vent else tone(LID, .93)
            self.patch(color, x0, x1, d0, d1, HEIGHT)
            for _ in range(round((x1-x0)*(d1-d0)/16)):
                u, w = c.point(rng.uniform(x0, x1), rng.uniform(d0, d1), HEIGHT)
                c.ink.fill(rng.choice((LID_LIGHT, LID_DARK, color)), (u, w, 2, 1))
            c.line(LID_DARK, (x0, d1, HEIGHT), (x1, d1, HEIGHT))
            if vent:
                middle, d = (x0+x1)/2, d0+(d1-d0)*.7
                c.line(LID_LIGHT, (middle-7, d-2, HEIGHT), (middle+7, d-2, HEIGHT), 2)
                c.line(VENT, (middle-7, d, HEIGHT), (middle+7, d, HEIGHT), 2)

    def railing(self):
        """The dark fence round the far west corner of the roof."""
        c, v = self.canvas, self.corner
        corner = pygame.Vector2(v[11].x-1, v[11].y-2)
        for a, b in (((corner.x-34, corner.y), corner), (corner, (corner.x, v[10].y+2))):
            a, b = pygame.Vector2(a), pygame.Vector2(b)
            for z in (3, 5):
                c.line(RAILING if z == 5 else FRAME, (*a, HEIGHT+z), (*b, HEIGHT+z))
            posts = round(a.distance_to(b)/5)
            for k in range(posts+1):
                foot = a.lerp(b, k/posts)
                c.line(RAILING, (*foot, HEIGHT), (*foot, HEIGHT+5))
            c.flush_object(*a.lerp(b, .5), "building-fixture")
