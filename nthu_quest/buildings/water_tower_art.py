"""學齋水塔: a concrete tank held above the trees on four braced legs.

References:
- A visitor's photo sphere on Google Maps by the path below 學齋, at about
  24.79004 N, 120.9935 E: tapered legs that lean inwards, level ring beams,
  diagonal braces, the low wall and the white cabinet at the foot.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the top: dark
  grey slabs, two white hatches and a ledge with two long slots.

map.svg turns the campus so that real north-east faces the viewer. Grass and
trees show between the legs, so nothing is drawn there. Heights are estimated
from the photograph.
"""
import pygame

from ..block_art import BlockBuilding, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = (21.5, 1.0), (1.0, 38.5), (39.5, 57.0), (58.0, 20.0)
LEFT, RIGHT, DEPTH = OUTLINE[1], OUTLINE[2], 41.4

FLOOR, TOP = 48, 66   # The tank's floor and its roof.
FOOT, HEAD = 2.5, 9   # How far the legs stand inside the outline, below and above.
BEAMS = 16, 32
LEDGE = 9             # The slotted ledge along the real south-east side.
HATCHES = (LEDGE+7, 34), (36, 6)

CONCRETE = ("#aaa79c", "#a29f94", "#bab7ab", "#8f8c82")
STAIN = "#7d7b72"
RIM = "#c4c1b5"
LIGHT = "#c0bdb0"
BODY = "#a5a297"
SHADE = "#77756c"
BACK = .72            # The far side of the frame lies in the tank's shadow.
DECK = "#66686b"
DECK_FLECKS = ("#6f7174", "#5c5e61", "#787a79")
JOINT = "#585a5e"
SLOT = "#33363a"
HATCH = "#e9e8df"
HATCH_SHADE = "#a5a59c"
CABINET = "#e4e5df"
LEAVES = ("#4d8043", "#719f50", "#35603a", "#97bd63")


def water_tower_props(shape, rings, mask):
    """Build the tower on its traced outline; [] for any other outline."""
    return _Tower(shape, mask).build() if same_outline(rings, OUTLINE) else []


def _tank_wall(width, rng):
    """Bare concrete with a coping, one pour joint and rain streaks."""
    tall = TOP-FLOOR
    wall = tiles(width, tall, rng, CONCRETE, 18)
    for _ in range(width//2):
        x, length = rng.randrange(width), rng.randint(3, tall-3)
        for y in range(3, length):
            if rng.random() < .8:
                wall.set_at((x, y), tone(wall.get_at((x, y)), .84))
    wall.fill(RIM, (0, 0, width, 2))
    wall.fill(STAIN, (0, 2, width, 1))
    wall.fill(CONCRETE[3], (0, tall//2+1, width, 1))
    wall.fill(STAIN, (0, tall-2, width, 2))
    return wall


class _Tower(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, LEFT, RIGHT, DEPTH, TOP+12)
        self.depth = DEPTH

    def build(self):
        self.top()
        w, d = self.width, self.depth
        self.stand((0, 0), (w, 0), _tank_wall, TOP, 1.0, FLOOR)
        self.stand((w, 0), (w, d), _tank_wall, TOP, .8, FLOOR)
        self.base()
        corners = (0, 0), (1, 0), (1, 1), (0, 1)
        self.leg(1, 0)
        self.side(corners[0], corners[1])
        self.side(corners[1], corners[2])
        self.leg(0, 0)
        self.leg(1, 1)
        self.side(corners[0], corners[3], BACK)
        self.side(corners[3], corners[2], BACK)
        self.leg(0, 1, BACK)
        return self.canvas.props

    def top(self):
        c, z, w, d = self.canvas, TOP, self.width, self.depth
        for x, y in sorted(HATCHES, key=lambda p: p[1]):
            self.box(x-3, x+3, y-3, y+3, z, 3, HATCH, HATCH_SHADE, JOINT)
            self.emit(c.flush_object, x, y, "building-roof")
        self.deck(self.mask, z, DECK, DECK_FLECKS, 14)
        for k in range(1, 4):
            c.line(JOINT, (LEDGE, d*k/4, z), (w, d*k/4, z))
        for x in range(LEDGE+8, round(w), 9):
            c.line(JOINT, (x, 0, z), (x, d, z))
        for a, b in ((3, d/2-2), (d/2+2, d-4)):
            self.slab(SLOT, 3, 6, a, b, z)
        c.line(CONCRETE[2], (LEDGE, 1, z), (LEDGE, d-1, z))
        self.roofline(self.mask, z, RIM, STAIN)
        self.emit(c.flush_roof, z)

    # -- The frame

    def station(self, i, j, z):
        """The middle of a leg at height z: legs lean in as they rise."""
        gap = FOOT+(HEAD-FOOT)*z/FLOOR
        return gap+(self.width-2*gap)*i, gap+(self.depth-2*gap)*j, z

    def bar(self, a, b, width, light=1.0):
        """A beam or brace, lit along its upper edge."""
        ink = self.canvas.ink
        (x0, y0), (x1, y1) = self.canvas.point(*a), self.canvas.point(*b)
        pygame.draw.line(ink, tone(SHADE, light), (x0, y0+1), (x1, y1+1), width)
        pygame.draw.line(ink, tone(BODY, light), (x0, y0), (x1, y1), width)
        if width > 1:
            pygame.draw.line(ink, tone(LIGHT, light), (x0, y0-1), (x1, y1-1))

    def leg(self, i, j, light=1.0):
        c = self.canvas
        (x0, y0), (x1, y1) = c.point(*self.station(i, j, 0)), c.point(*self.station(i, j, FLOOR+3))
        for y in range(y1, y0+1):
            t = (y-y1)/(y0-y1)
            wide, u = 4+round(2*t), round(x1+(x0-x1)*t)
            c.ink.fill(tone(BODY, light), (u-wide//2, y, wide, 1))
            c.ink.fill(tone(LIGHT, light), (u-wide//2, y, 2, 1))
            c.ink.fill(tone(SHADE, light), (u-wide//2+wide-1, y, 1, 1))
            if self.rng.random() < .18:
                c.ink.fill(tone(STAIN, light), (u+self.rng.randint(-1, 1), y, 1, 1))
        self.emit(c.flush_object, *self.station(i, j, 0)[:2])

    def side(self, a, b, light=.94):
        """Ring beams and crossed braces between two legs."""
        levels = (0, *BEAMS, FLOOR+1)
        for z in BEAMS:
            self.bar(self.station(*a, z), self.station(*b, z), 3, light)
        for low, high in zip(levels, levels[1:]):
            self.bar(self.station(*a, low), self.station(*b, high), 1, light)
            self.bar(self.station(*b, low), self.station(*a, high), 1, light)
        mid = [(p+q)/2 for p, q in zip(self.station(*a, 0), self.station(*b, 0))]
        self.emit(self.canvas.flush_object, *mid[:2])

    def base(self):
        """The low wall at the foot, the white cabinet and a few bushes."""
        c, w, d = self.canvas, self.width, self.depth
        for x, y, size in ((w-9, 2, 9), (5, 3, 8)):
            self.shrub(x, y, size, 0, LEAVES)
            self.emit(c.flush_object, x, y)
        self.box(16, 22, 4, 8, 0, 9, CABINET, CABINET)
        for z in (3, 6):
            c.line(HATCH_SHADE, (17, 4, z), (20, 4, z))
        self.emit(c.flush_object, 19, 4)
        for a, b in (((6, 1.5), (w-4, 1.5)), ((w-1.5, 4), (w-1.5, d-5))):
            c.face(CONCRETE[1], (*a, 0), (*b, 0), (*b, 4), (*a, 4))
            c.line(RIM, (*a, 4), (*b, 4))
            self.emit(c.flush_wall, a, b)
