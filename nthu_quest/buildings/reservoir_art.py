"""The campus reservoirs: 清華大學配水池, 齋區配水池 and 儒齋蓄水池.

References:
- Photo spheres by visitors on Google Maps beside 齋丘 (about 24.7910 N,
  120.9947 E): the square tank's peeling white paint, its dark coping, the pipes
  and ladder at one corner, and the round tank's weathered wall and red door.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for every roof:
  清華大學配水池 is bright green with worn seams and brown stains; the square tank
  is dark with leaf litter and a pipe that crosses it.

map.svg turns the campus so that real north-east faces the viewer. No picture
shows 儒齋蓄水池 below its trees. The NLSC map draws it as an open round pool, so
it is a low concrete ring with green water here.
"""
import math

import pygame

from ..block_art import BlockBuilding, assemble, tiles
from ..plan_canvas import inset, tone


def _circle(center, radius, count=68):
    return tuple((center[0]+radius*math.cos(i*math.tau/count), center[1]+radius*math.sin(i*math.tau/count))
                 for i in range(count))


# Traced corners of each part, from its own top left corner.
CAMPUS = (163.1, 1.3), (1.2, 97.4), (55.7, 183.0), (219.7, 88.9)
SQUARE = (114.8, .8), (1.2, 74.5), (77.2, 186.8), (193.8, 111.0)
ROUND_CENTER, ROUND_RADIUS = (42.05, 41.7), 41.2
POOL_CENTER, POOL_RADIUS = (24.0, 23.2), 23.0
ROUND = _circle(ROUND_CENTER, ROUND_RADIUS)
POOL = _circle(POOL_CENTER, POOL_RADIUS, 40)

CAMPUS_TOP = 13
SQUARE_TOP = 13
ROUND_TOP = 11
POOL_TOP = 6
WATER = 3

GREEN = "#6fc263"
GREEN_FLECKS = ("#7acc6d", "#65b75a", "#84cf74", "#5dae55")
WORN = ("#b9c866", "#c7cf7d", "#a4c062", "#93b65c")
STAINS = ("#6f6d45", "#5c5a3d", "#857d4f")
GREEN_RIM = "#4f7f52"
GREEN_INNER = "#3f6a45"
TAN = ("#c3b799", "#bab08f", "#cfc5a9", "#a2977b")
TAN_STAIN = "#8c836b"

PAINT = ("#d3d2c6", "#cbcabe", "#e2e1d6", "#b7b6aa")
BARE = ("#8d9085", "#7b8176", "#9ea093", "#6d7469")
COPING = "#5b5c56"
COPING_LIGHT = "#83847b"
DARK = "#54565a"
DARK_FLECKS = ("#5d5f62", "#4b4d51", "#666763", "#58544d")
LITTER = ("#7b5a42", "#8d6b4c", "#6a4c3a", "#97785a")
PIPE = "#7d4f3c"
PIPE_LIGHT = "#a37257"
HATCH = "#d8d5c8"
HATCH_SHADE = "#99968a"

WEATHERED = ("#85867c", "#7c7d73", "#96978b", "#686a61")
ROUND_RIM = "#a5a598"
DOOR = "#8d3b2f"
DOOR_LIGHT = "#ad5342"
MARKER = "#eceae0"
STEEL = "#c7cbc8"
BLUE = "#3f76a8"
RUST = "#93412f"

POND = ("#4f7a5a", "#5b8965", "#6d9b70", "#446c51")
LEAVES = ("#4d8043", "#719f50", "#35603a", "#97bd63")


def reservoir_props(shape, rings, mask):
    """Draw the traced reservoirs of one shape; [] if any outline has changed."""
    return assemble(shape, ((CAMPUS, _Campus), (SQUARE, _Square), (ROUND, _Round), (POOL, _Pool)))


# -- Elevations -------------------------------------------------------------

def _tan_wall(width, rng):
    """Tan render with buttress joints, damp at the foot and a green lip."""
    wall = tiles(width, CAMPUS_TOP, rng, TAN, 24)
    for x in range(9, width, 18):
        wall.fill(TAN[3], (x, 1, 1, CAMPUS_TOP))
        wall.fill(TAN[2], (x+1, 1, 1, CAMPUS_TOP))
    for _ in range(width//4):
        x = rng.randrange(width)
        wall.fill(TAN_STAIN, (x, 2, 1, rng.randint(1, 5)))
    for x in range(width):
        wall.fill(TAN_STAIN, (x, CAMPUS_TOP-rng.randint(1, 2), 1, 2))
    wall.fill(GREEN_INNER, (0, 0, width, 1))
    return wall


def _peeling_wall(width, rng):
    """White paint that has come off in wide patches, darkest near the ground."""
    tall = SQUARE_TOP
    wall = tiles(width, tall, rng, PAINT, 20)
    for _ in range(width//5):
        x, y = rng.randrange(width), 2+min(tall-3, abs(round(rng.gauss(tall-3, 4)-2)))
        w = rng.randint(3, 11)
        for row in range(rng.randint(2, 4)):
            wall.fill(rng.choice(BARE[:3]), (x+rng.randint(-1, 1), min(tall-1, y+row), w-row, 1))
    for _ in range(width//3):
        wall.fill(rng.choice(BARE), (rng.randrange(width), 2, 1, rng.randint(2, 6)))
    for x in range(width):
        wall.fill(BARE[3], (x, tall-rng.randint(1, 2), 1, 2))
    wall.fill(COPING_LIGHT, (0, 0, width, 1))
    wall.fill(COPING, (0, 1, width, 1))
    return wall


# -- Square tanks -----------------------------------------------------------

class _Tank(BlockBuilding):
    """A covered tank: the long side and its left end face the viewer."""
    OUTLINE = ()
    HEIGHT = 0

    def __init__(self, shape, mask):
        far, _, left, right = self.OUTLINE
        depth = pygame.Vector2(left).distance_to(self.OUTLINE[1])
        super().__init__(shape, mask, left, right, depth, self.HEIGHT+14)
        self.depth = depth
        self.roofs = {"roof": mask}

    def heights(self):
        return [(roof, self.HEIGHT) for roof in self.roofs.values()]

    def walls(self, texture, light):
        self.stand((0, 0), (self.width, 0), texture, self.HEIGHT)
        self.stand((-1.4, self.depth), (-1.4, 0), texture, self.HEIGHT, light)

    def hatch(self, x, d, size=5):
        """A vent with a little pitched lid."""
        z = self.HEIGHT
        self.box(x, x+size, d, d+size, z, 3, HATCH, HATCH_SHADE, tone(DARK, .8))
        self.canvas.line(MARKER, (x, d+size/2, z+4), (x+size, d+size/2, z+4))
        self.emit(self.canvas.flush_object, x, d, "building-roof")

    def speckle(self, x, d, spread, colors, count):
        """A stain wider than it is deep, painted before the roof is trimmed."""
        for _ in range(count):
            u, v = self.canvas.point(self.rng.gauss(x, spread), self.rng.gauss(d, spread*.7), self.HEIGHT)
            self.canvas.ink.fill(self.rng.choice(colors), (u, v, self.rng.randint(1, 4), 1))


class _Campus(_Tank):
    OUTLINE = CAMPUS
    HEIGHT = CAMPUS_TOP

    def build(self):
        c, rng, z, w, d = self.canvas, self.rng, self.HEIGHT, self.width, self.depth
        for x, y in ((8, 6), (13, 12), (w-16, 5), (w*.38, d-9)):
            self.hatch(x, y, 4)
        self.deck(self.mask, z, GREEN, GREEN_FLECKS, 26)
        # The coating has worn along its seams, most of all in the left half.
        for _ in range(46):
            x, y = rng.gauss(w*.42, w*.15), rng.uniform(4, d-4)
            for _ in range(rng.randint(2, 6)):
                step = rng.choice(((5, 0), (0, 5), (4, 3), (-4, 3)))
                c.line(rng.choice(WORN), (x, y, z), (x+step[0], y+step[1], z))
                x, y = x+step[0], y+step[1]
        for x in range(24, round(w), 24):
            c.line(GREEN_FLECKS[1], (x, 2, z), (x, d-2, z))
        for x, y, spread, count in ((20, d-20, 5, 70), (34, d-13, 3, 26), (w-18, d-26, 4, 34), (w*.7, 14, 3, 14)):
            self.speckle(x, y, spread, STAINS, count)
        self.roofline(self.mask, z, GREEN_RIM, GREEN_INNER, width=2)
        self.emit(c.flush_roof, z)
        self.walls(_tan_wall, .86)
        self.seal(self.heights(), TAN[1])
        return c.props


class _Square(_Tank):
    OUTLINE = SQUARE
    HEIGHT = SQUARE_TOP

    def build(self):
        c, rng, z, w, d = self.canvas, self.rng, self.HEIGHT, self.width, self.depth
        self.pipes()
        for x, y in ((9, 8), (w-15, 9), (w*.36, d-22), (w-13, d-14), (w*.5, d*.42)):
            self.hatch(x, y)
        self.deck(self.mask, z, DARK, DARK_FLECKS, 16)
        for x, y, spread, count in ((w*.52, d*.55, 15, 330), (w*.2, 14, 13, 150), (w*.62, 10, 16, 150),
                                    (w-9, d*.5, 7, 90)):
            self.speckle(x, y, spread, LITTER, count)
        for k in range(1, 5):
            c.line(DARK_FLECKS[1], (w*k/5, 2, z), (w*k/5, d-2, z))
        # One pipe runs across the whole roof.
        a, b = (w*.3, 3), (w*.74, d-4)
        c.line(DARK_FLECKS[1], (*a, z-1), (*b, z-1), 2)
        c.line(PIPE, (*a, z+1), (*b, z+1), 2)
        c.line(PIPE_LIGHT, (*a, z+2), (*b, z+2))
        self.roofline(self.mask, z, COPING_LIGHT, COPING, width=2)
        self.emit(c.flush_roof, z)
        self.walls(_peeling_wall, .84)
        self.seal(self.heights(), PAINT[1])
        return c.props

    def pipes(self):
        """Blue and rust-red mains and a steel ladder at the near left corner."""
        c, z = self.canvas, self.HEIGHT
        for x, color in ((6, BLUE), (10, RUST), (13, RUST)):
            u, v = c.point(x, -1)
            c.ink.fill(color, (u, v-9, 2, 9))
            c.ink.fill(tone(color, 1.35), (u, v-9, 1, 9))
            c.ink.fill(tone(color, .7), (u-1, v-5, 4, 1))
        self.emit(c.flush_object, 6, 0)
        for x in (20, 24):
            c.line(STEEL, (x, -1, 0), (x, -1, z+4))
        for k in range(2, z+3, 3):
            c.line(STEEL, (20, -1, k), (24, -1, k))
        self.emit(c.flush_object, 20, 0)


# -- Round tanks ------------------------------------------------------------

class _Drum(BlockBuilding):
    """Stations are measured from the near left of the circle's square."""
    CENTER, RADIUS, HEIGHT = (0, 0), 0, 0

    def __init__(self, shape, mask):
        (x, y), r = self.CENTER, self.RADIUS
        super().__init__(shape, mask, (x-r, y+r), (x+r, y+r), 2*r, self.HEIGHT+18)
        self.roofs = {"roof": mask}

    def heights(self):
        return [(roof, self.HEIGHT) for roof in self.roofs.values()]

    def rim_at(self, angle, radius=None):
        """A place on the circle; 0 is right and 90 is nearest the viewer."""
        r = self.RADIUS if radius is None else radius
        a = math.radians(angle)
        return self.RADIUS+r*math.cos(a), self.RADIUS-r*math.sin(a)

    def curved_wall(self, texture):
        """Bend an elevation round the near half, one screen column at a time."""
        c, h = self.canvas, self.HEIGHT
        left, top = round(c.offset.x), round(c.offset.y)
        width, height = self.mask.get_size()
        face = texture(round(math.pi*self.RADIUS), self.rng)
        for x in range(width):
            column = [y for y in range(height) if self.mask.get_at((x, y))]
            if not column:
                continue
            across = max(-1, min(1, (x-self.CENTER[0])/self.RADIUS))
            t = 1-math.acos(across)/math.pi
            source = min(face.get_width()-1, int(t*face.get_width()))
            foot = top+max(column)+1
            c.ink.blit(face, (left+x, foot-h), (source, 0, 1, h))
            light = round(255*(1-.26*max(0, across)-.08*max(0, -across)))
            c.ink.fill((light, light, light), (left+x, foot-h, 1, h), pygame.BLEND_RGB_MULT)
        path = [self.rim_at(a) for a in range(180, -1, -12)]
        self.emit(c.flush_wall, *path)


class _Round(_Drum):
    CENTER, RADIUS, HEIGHT = ROUND_CENTER, ROUND_RADIUS, ROUND_TOP

    def build(self):
        c, rng, z, r = self.canvas, self.rng, self.HEIGHT, self.RADIUS
        for angle, size in ((133, 9), (152, 8), (60, 8), (38, 9)):
            x, d = self.rim_at(angle, r-1)
            self.shrub(x, d, size, 0, LEAVES)
            self.emit(c.flush_object, x, d)
        # A white horseshoe of masonry stands on the roof.
        u, v = c.point(r*1.42, r*.86, z)
        for color, lift in ((HATCH_SHADE, 0), (HATCH_SHADE, 1), (MARKER, 2)):
            pygame.draw.ellipse(c.ink, color, (u-6, v-6-lift, 13, 9))
        pygame.draw.ellipse(c.ink, DARK_FLECKS[1], (u-3, v-6, 7, 5))
        c.ink.fill(DARK_FLECKS[1], (u-6, v-3, 5, 3))
        self.emit(c.flush_object, r*1.42, r*.8, "building-roof")
        self.deck(self.mask, z, DARK, DARK_FLECKS, 14)
        for x, y, spread, count in ((r*.7, r*.6, 11, 110), (r*1.2, r*1.4, 10, 80), (r*.5, r*1.3, 7, 40)):
            for _ in range(count):
                c.ink.fill(rng.choice(LITTER), (*c.point(rng.gauss(x, spread), rng.gauss(y, spread), z), rng.randint(1, 3), 1))
        for angle in range(0, 180, 45):                # Pour joints of the cover.
            c.line(DARK_FLECKS[1], (*self.rim_at(angle, r-4), z), (*self.rim_at(angle+180, r-4), z))
        self.roofline(self.mask, z, ROUND_RIM, COPING, width=2)
        self.emit(c.flush_roof, z)
        self.curved_wall(self.wall)
        self.seal(self.heights(), WEATHERED[1])
        return c.props

    @staticmethod
    def wall(width, rng):
        """Dark weathered concrete under an overhanging rim, with a red door."""
        tall = ROUND_TOP
        wall = tiles(width, tall, rng, WEATHERED, 12)
        for _ in range(width//2):
            wall.fill(rng.choice((WEATHERED[3], BARE[1])), (rng.randrange(width), 3, 1, rng.randint(2, 6)))
        wall.fill(ROUND_RIM, (0, 0, width, 2))
        wall.fill(tone(WEATHERED[3], .7), (0, 2, width, 1))
        door = width*9//20
        wall.fill(tone(DOOR, .6), (door-1, 3, 7, tall-3))
        wall.fill(DOOR, (door, 4, 5, tall-4))
        wall.fill(DOOR_LIGHT, (door, 4, 2, tall-5))
        return wall


class _Pool(_Drum):
    CENTER, RADIUS, HEIGHT = POOL_CENTER, POOL_RADIUS, POOL_TOP

    def build(self):
        c, rng, z = self.canvas, self.rng, self.HEIGHT
        ring, water = self.mask.copy(), inset(self.mask, 4)
        ring.erase(water, (0, 0))
        c.stamp(self.mask, z, POND[0])
        self.scatter(self.mask, z, POND[1:], 9)
        for _ in range(9):                             # Fallen leaves drift on the water.
            u, v = c.point(rng.uniform(12, 36), rng.uniform(12, 36), z)
            c.ink.fill(rng.choice(LEAVES), (u, v, 2, 1))
        for x, d in ((15, 30), (25, 21), (18, 15)):
            u, v = c.point(x, d, z)
            c.ink.fill("#a9c9ae", (u, v, rng.randint(3, 6), 1))
        # The inside of the far wall shows above the water.
        shore = water.copy()
        shore.erase(water, (0, z-WATER))
        c.stamp(shore, z, WEATHERED[3])
        c.stamp(ring, z, WEATHERED[2])
        self.scatter(ring, z, (ROUND_RIM, WEATHERED[0], PAINT[3]), 5)
        c.clip(self.mask, z)
        self.emit(c.flush_roof, z)
        self.curved_wall(self.wall)
        self.seal(self.heights(), WEATHERED[1])
        return c.props

    @staticmethod
    def wall(width, rng):
        wall = tiles(width, POOL_TOP, rng, WEATHERED, 9)
        wall.fill(ROUND_RIM, (0, 0, width, 1))
        for x in range(width):
            wall.fill(rng.choice((BARE[1], LEAVES[2], WEATHERED[3])), (x, POOL_TOP-1, 1, 1))
        return wall
