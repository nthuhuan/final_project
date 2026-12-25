"""The builders' offices: 宏亮美術館工務所 and 藝術學院工務所.

References:
- The university's news photograph of the topping-out, 22 November 2024
  (https://www.nthu.edu.tw/hotNews/content/1197), taken from the air: white panel
  huts of two floors under pale green gables beside the college of arts.
- A visitor's photo sphere on the great lawn at about 24.7871 N, 120.9890 E for
  the same kind of hut beside 宏亮美術館.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for every roof.

map.svg turns the campus so that real north-east faces the viewer. No photograph
shows doors and windows closely; they follow the usual pattern of these huts.
"""
import pygame

from ..block_art import BlockBuilding, air_conditioner, assemble


# Traced corners of each part, from its own top left corner.
ARTS = (76.5, .2), (.8, 56.8), (40.4, 110.5), (76.5, 85.1), (60.9, 65.3), (102.0, 31.3)
MUSEUM = ((65.0, 1.5), (2.1, 2.2), (.7, 57.7), (29.7, 58.8), (29.0, 118.9), (42.1, 118.9), (41.3, 140.1),
          (66.1, 140.8))
STORE = (36.7, .7), (.6, 2.8), (2.0, 38.9), (7.7, 38.9), (7.7, 69.7), (30.3, 69.7), (29.3, 37.8), (38.4, 37.5)

STOREY = 11
TWO = 2*STOREY+1
ONE = STOREY+1
RISE = 5

ROOF = "#bfd6c4"
ROOF_RIB = "#a3bfab"
ROOF_FLECKS = ("#cde1d1", "#b0c9b6", "#a9c0ad")
RIDGE = "#e3efe4"
FASCIA = "#8fae9b"
CANVAS = "#d8d3c4"
CANVAS_FLECKS = ("#e3dfd2", "#c8c2b1", "#bbb4a2")
CANVAS_RIM = "#efece2"
STEEL_ROOF = "#aeb4b3"
STEEL_FLECKS = ("#bcc2c0", "#9da4a3", "#a08c78")

PANEL = "#e8eae6"
PANEL_LOW = "#dcdfdb"
JOINT = "#c3c9c8"
RAIL = "#6d8fa3"
SHADOW = "#a3aaaa"
FRAME = "#7d8788"
GLASS = ("#5b7078", "#6b828a", "#4f636b")
GLASS_LIGHT = "#a9bfc3"
DOOR = "#7c97a5"
FOOT = "#8f8b82"
CONTAINER = ("#4f7f97", "#46718a", "#5f91a9")


def site_office_props(shape, rings, mask):
    """Draw the huts of one site; [] if any outline has changed."""
    return assemble(shape, ((ARTS, _Arts), (MUSEUM, _Museum), (STORE, _Store)))


def _panels(floors, door=None, units=()):
    """White sandwich panels between steel rails, with sliding windows."""
    tall = floors*STOREY+1

    def texture(width, rng):
        wall = pygame.Surface((width, tall), pygame.SRCALPHA)
        wall.fill(PANEL)
        for floor in range(floors):
            foot = tall-floor*STOREY
            wall.fill(PANEL_LOW, (0, foot-4, width, 3))
        for x in range(0, width, 5):
            wall.fill(JOINT, (x, 0, 1, tall))
        for floor in range(floors):
            foot = tall-floor*STOREY
            wall.fill(RAIL, (0, foot-1, width, 1))
            for k, x in enumerate(range(3, width-6, 11)):
                if floor == 0 and k == door:
                    wall.fill(FRAME, (x, foot-9, 5, 8))
                    wall.fill(DOOR, (x+1, foot-8, 3, 7))
                    continue
                wall.fill(FRAME, (x, foot-8, 7, 5))
                wall.fill(rng.choice(GLASS), (x+1, foot-7, 5, 3))
                wall.fill(GLASS_LIGHT, (x+1, foot-7, 2, 1))
                wall.fill(FRAME, (x+3, foot-7, 1, 3))
                if (floor, k) in units:
                    air_conditioner(wall, x+1, foot-3)
        wall.fill(SHADOW, (0, 0, width, 1))
        wall.fill(FOOT, (0, tall-1, width, 1))
        return wall
    return texture


def _container(width, rng):
    """The ribbed side of a blue container."""
    wall = pygame.Surface((width, ONE), pygame.SRCALPHA)
    wall.fill(CONTAINER[0])
    for x in range(0, width, 2):
        wall.fill(CONTAINER[1], (x, 1, 1, ONE-2))
    wall.fill(CONTAINER[2], (0, 0, width, 1))
    wall.fill(FRAME, (width//2-2, 3, 5, ONE-4))
    wall.fill(DOOR, (width//2-1, 4, 3, ONE-5))
    wall.fill(FOOT, (0, ONE-1, width, 1))
    return wall


class _Hut(BlockBuilding):
    TOPS = {}

    def heights(self):
        return [(roof, self.TOPS[name]) for name, roof in self.roofs.items()]

    def spot(self, *places):
        return [self.plan(p) for p in places]

    def green(self, x0, x1, d0, d1, eave, across=False):
        self.gable(x0, x1, d0, d1, eave, RISE, ROOF, ROOF_RIB, RIDGE, across, flecks=ROOF_FLECKS, share=30, step=5)

    def gable_end(self, x0, x1, d, eave):
        """The white triangle over a wall whose roof runs back from the viewer."""
        c, mid = self.canvas, (x0+x1)/2
        c.face(PANEL_LOW, (x0, d, eave-1), (x1, d, eave-1), (mid, d, eave+RISE-1))
        c.line(FASCIA, (x0, d, eave), (mid, d, eave+RISE))
        c.line(FASCIA, (mid, d, eave+RISE), (x1, d, eave))
        self.emit(c.flush_wall, (x0, d), (x1, d))

    def finish(self):
        self.seal(self.heights(), PANEL_LOW)
        return self.canvas.props


class _Arts(_Hut):
    """An L of two huts, each with two floors, at the corner of the site."""
    TOPS = {"near": TWO+2, "far": TWO}

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ARTS[2], ARTS[3], 70, TWO+RISE+8)
        self.roofs = self.share(near=((-9, -9), (43, -9), (43, 90), (-9, 90)), far=())

    def build(self):
        c, z = self.canvas, TWO+2
        w = 43
        self.green(-2.5, w+1, -1, 69, z, across=True)
        c.line(FASCIA, (-2.5, -1, z), (-2.5, 69, z))
        self.emit(c.flush_roof, z)
        self.gable_end(-1, w, 0, z)
        wall = _panels(2, 2, ((1, 0), (0, 1)))
        self.stand((0, 0), (w+1, 0), self.raised(wall), z)
        self.stand(self.plan(ARTS[1]), (0, 0), self.raised(_panels(2, 1, ((1, 2), (1, 4), (0, 3)))), z, .86)
        a, b = self.spot(ARTS[4], ARTS[5])
        self.green(w-1, b[0]+1.5, a[1]-1, 70, TWO)
        c.line(FASCIA, (w-1, a[1]-1.6, TWO), (b[0]+1.5, a[1]-1.6, TWO))
        self.emit(c.flush_roof, TWO)
        self.stand(a, b, _panels(2, 0, ((1, 1), (1, 3))), TWO)
        return self.finish()

    @staticmethod
    def raised(texture):
        """The near hut stands two pixels higher, on a steel base."""
        def on_base(width, rng):
            face = texture(width, rng)
            wall = pygame.Surface((width, TWO+2), pygame.SRCALPHA)
            wall.fill(FOOT)
            wall.blit(face, (0, 0))
            return wall
        return on_base


class _Museum(_Hut):
    """Two green huts side by side and a canvas shelter in front of them."""
    TOPS = {"shelter": ONE, "low": ONE, "tall": TWO}

    def __init__(self, shape, mask):
        super().__init__(shape, mask, (1, 140.5), (66, 140.5), 139, TWO+RISE+8)
        spot = lambda *places: self.spot(*places)
        self.roofs = self.share(
            shelter=spot((35, 118.5), (80, 118.5), (80, 150), (35, 150)),
            low=spot((-9, -9), (29.5, -9), (29.5, 70), (-9, 70)),
            tall=())

    def build(self):
        c = self.canvas
        self.deck(self.roofs["shelter"], ONE, CANVAS, CANVAS_FLECKS, 14)
        (x0, d0), (x1, _) = self.spot(MUSEUM[6], MUSEUM[7])
        for k in range(1, 4):
            c.line(CANVAS_FLECKS[2], (x0+(x1-x0)*k/4, d0, ONE), (x0+(x1-x0)*k/4, d0+24, ONE))
        self.roofline(self.roofs["shelter"], ONE, CANVAS_RIM, CANVAS_FLECKS[2], self.roofs["tall"], width=1)
        self.emit(c.flush_roof, ONE)
        self.stand(*self.spot((MUSEUM[6][0]-2, MUSEUM[6][1]), (MUSEUM[7][0]+2, MUSEUM[7][1])), _container, ONE)
        (a, d), _ = self.spot(MUSEUM[4], MUSEUM[5])
        self.green(a-1, 66, d-1, 139.5, TWO, across=True)
        self.emit(c.flush_roof, TWO)
        self.gable_end(a, 65, d, TWO)
        self.stand((a, d), (65, d), _panels(2, 0, ((1, 1),)), TWO)
        (e, f), (g, h) = self.spot(MUSEUM[2], MUSEUM[3])
        self.green(e-1.5, g+1, f-1, 139.5, ONE, across=True)
        self.emit(c.flush_roof, ONE)
        self.gable_end(e, g, f, ONE)
        self.stand((e, f), (g+1, h), _panels(1, 1), ONE)
        return self.finish()


class _Store(_Hut):
    """A small store with a green roof and a container in front of it."""
    TOPS = {"box": ONE-1, "hut": ONE+1}

    def __init__(self, shape, mask):
        super().__init__(shape, mask, (1, 70), (38, 70), 70, ONE+RISE+8)
        self.roofs = self.share(box=self.spot((3, 39), (34, 38), (34, 80), (3, 80)), hut=())

    def build(self):
        c, box = self.canvas, self.roofs["box"]
        self.deck(box, ONE-1, STEEL_ROOF, STEEL_FLECKS, 12)
        for y in range(43, 70, 4):
            a, b = self.spot((8, y), (30, y))
            c.line(STEEL_FLECKS[1], (*a, ONE-1), (*b, ONE-1))
        self.roofline(box, ONE-1, STEEL_FLECKS[0], STEEL_FLECKS[1], width=1)
        self.emit(c.flush_roof, ONE-1)
        self.stand(*self.spot((STORE[4][0]-2, STORE[4][1]), (STORE[5][0]+2, STORE[5][1])), lambda w, r: _container(w, r).subsurface((0, 1, w, ONE-1)), ONE-1)
        (a, d), (b, e) = self.spot(STORE[2], STORE[7])
        self.green(a-1.5, b+1, d-1, 69.5, ONE+1)
        c.line(FASCIA, (a-1.5, d-1.6, ONE+1), (b+1, d-1.6, ONE+1))
        self.emit(c.flush_roof, ONE+1)
        self.stand((a, d), (b, e), lambda w, r: _Arts.raised(_panels(1, 0))(w, r).subsurface((0, 0, w, ONE+1)), ONE+1)
        return self.finish()
