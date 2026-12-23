"""國立清華大學學生閱讀活動室, the glass pavilion between 明齋 and the food court.

References (Google Maps photospheres, 2026-02, taken on the road to the east
and beside 明齋's wine-red stair; Street View of 2017 still shows a paved
plaza here, so the pavilion is newer than those images):
- A single tall storey under one thin, flat, dark slab roof with a pale metal
  edge, carried clear of the glass on charcoal steel columns.
- East front from south to north: a grey fair-faced concrete wall, a deep dark
  entrance recess, gridded full-height glazing with one transom on a low white
  concrete upstand, then a pale end column and an open cantilevered porch.
- Salmon paving and steel hoop racks outside the entrance, a planting bed with
  thin many-stemmed trees along the glass, and a hedge with a low concrete
  planter wall at the north end.

Trees hide the north side and the roof in every available picture. The north
glazing repeats the east bays, and the roof seams, drains and fallen leaves
are stylised for the overhead view.

map.svg turns the campus so that the real east front faces the lower left and
the real north side faces the lower right. Plan x runs north along the front,
d runs west into the building.
"""
from random import Random

import pygame

from .art_types import seed_for
from .plan_canvas import PlanCanvas, rim, shade, tone


HEIGHT = 29   # Top of the roof slab, in native art pixels.
SLAB = 4
WALL = HEIGHT-SLAB
UPSTAND = 4
GLASS = 4     # The front glazing stands back behind the columns.
RECESS = 6    # The entrance doors stand a little farther in again.
PORCH = 9     # Depth of the covered strip along the north side.

# Traced corners from building_art._rings: real south-east, north-east,
# north-west and south-west.
OUTLINE = ((0.5, 51.8), (49.5, 109.5), (105.2, 56.8), (59.2, 1.0))

STEEL = "#3a454b"
STEEL_LIGHT = "#6d7b80"
EDGE = "#c3cac7"
FASCIA = "#4c575c"
SOFFIT = "#262d31"
PANE = "#22323a"
PANE_LIGHT = "#385460"
REFLECTION = "#6f949c"
MULLION = "#566469"
LAMP = "#e8c98a"
CONCRETE = "#9a9b95"
CONCRETE_LIGHT = "#b4b5ae"
WHITE = "#e2e1d8"
FLOOR = "#a9a69b"
ROOF = "#67706f"
ROOF_LIGHT = "#747e7c"
ROOF_SEAM = "#586160"
PAVER = "#bf8f85"
PAVER_PALE = "#b3a59c"
SOIL = "#86745a"
LEAVES = ("#6f9a4c", "#8db45c", "#557f42", "#a5c26c")


def reading_room_props(shape, rings, mask):
    """Build the pavilion on its traced quadrilateral; [] for any other outline."""
    if len(rings) != 1 or len(rings[0]) != 4:
        return []
    ring = [min(rings[0], key=lambda p, c=corner: p.distance_to(c)) for corner in OUTLINE]
    if any(p.distance_to(c) > 2.5 for p, c in zip(ring, OUTLINE)):
        return []
    return _Pavilion(shape, ring, mask).build()


def _glazing(width, rng, posts):
    """Dark gridded curtain wall with sky reflections and a few room lamps."""
    wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
    wall.fill(PANE)
    foot = WALL-UPSTAND
    # Reading tables and shelves stay faint behind the tinted glass.
    wall.fill("#2d3c3f", (0, foot-6, width, 6))
    for x in range(1, width, 3):
        wall.fill(rng.choice(("#4d4436", "#3f4a48", "#5a4c39")), (x, foot-rng.choice((3, 4)), 2, 2))
    for x in range(3, width, 9):
        wall.fill(LAMP, (x, 6, 2, 1))
        wall.set_at((x, 7), pygame.Color("#8a7c5c"))
    # Slanted reflections of the trees and sky.
    for start in range(-4, width, 11):
        for y in range(3, foot):
            for i in range(3):
                x = start+i+(foot-y)//3
                if 0 <= x < width:
                    wall.set_at((x, y), tone(PANE_LIGHT, 1 if i else 1.2))
    for x in range(0, width, 4):
        wall.fill(MULLION, (x, 2, 1, foot-2))
    wall.fill(MULLION, (0, 12, width, 1))
    for x in range(2, width, 8):
        wall.fill(REFLECTION, (x, 13, 1, 2))
    wall.fill(SOFFIT, (0, 0, width, 3))
    wall.fill(WHITE, (0, foot, width, UPSTAND))
    wall.fill("#f4f3ea", (0, foot, width, 1))
    wall.fill("#b9b8ae", (0, WALL-1, width, 1))
    for x in range(2, width, 9):
        wall.fill("#cdccc2", (x, foot+1, 1, UPSTAND-1))
    for x in posts:
        wall.fill(STEEL, (round(x), 0, 2, foot))
    return wall


def _slab_edge(width):
    """Dark roof fascia; the pale metal trim belongs to the roof outline.

    One spare row tucks under that trim where the traced edge steps by two.
    """
    edge = pygame.Surface((width, SLAB+1), pygame.SRCALPHA)
    edge.fill(FASCIA)
    edge.fill("#5f6b70", (0, 2, width, 1))
    edge.fill(SOFFIT, (0, SLAB, width, 1))
    return edge


class _Pavilion:
    def __init__(self, shape, ring, mask):
        self.mask = mask
        self.canvas = PlanCanvas(shape, ring, headroom=HEIGHT+8)
        self.rng = Random(seed_for((shape.id, "reading-room")))
        self.front, self.depth = self.canvas.width, self.canvas.length

    def build(self):
        self.forecourt()
        self.walls()
        self.roof()
        self.planting()
        return self.canvas.props

    def forecourt(self):
        """Salmon paving by the entrance and the bed below the glazing."""
        c, rng = self.canvas, self.rng
        for i, x in enumerate(range(-3, 27, 3)):
            for j, d in enumerate(range(-12, 0, 3)):
                color = PAVER if (i+j) % 3 else PAVER_PALE
                c.face(tone(color, rng.uniform(.95, 1.04)), (x, d), (x+3, d), (x+3, d+3), (x, d+3))
        for x in range(-3, 28, 3):
            c.line("#a77f76", (x, -12), (x, 0))
        c.line("#8d8378", (-3, -12), (27, -12))
        front = self.front
        c.face(SOIL, (27, 0), (front-2, 0), (front-2, -6), (27, -6))
        for _ in range(150):
            x, d = rng.uniform(28, front-3), rng.uniform(-5.5, -.5)
            c.ink.set_at(c.point(x, d), pygame.Color(rng.choice(
                ("#758650", "#8f9c5c", "#6b5d48", "#9c8a68", "#63744a"))))
        c.line("#cfcbbf", (27, -6), (front-2, -6))
        c.line("#8f8b80", (27, -7), (front-2, -7))
        c.line("#cfcbbf", (27, -1), (27, -6))
        # Lies flat, so it sorts behind anyone standing on it.
        c.flush_object(0, 0, "building-ground")

    def walls(self):
        c, rng = self.canvas, self.rng
        front, depth = self.front, self.depth
        north = front-PORCH
        c.face(FLOOR, (0, 0), (front, 0), (front, GLASS), (0, GLASS))
        c.face(FLOOR, (north, 0), (front, 0), (front, depth), (north, depth))
        # The slab keeps the floor next to the glass in shadow.
        c.line("#7e7c74", (0, GLASS-1), (north, GLASS-1), 2)
        c.line("#7e7c74", (north+1, GLASS), (north+1, depth), 3)

        # North glazing, in shade, with a column at every third bay.
        start, end = (north, GLASS), (north, depth-2)
        width = c.span(start, end)
        c.sheet(shade(_glazing(width, rng, [width*i/4 for i in range(1, 4)]+[width-2]), .86),
                start, end, WALL)

        # Entrance recess: dark floor, glass doors and the wall returning in.
        c.face("#66635c", (8, 1), (21, 1), (21, RECESS), (8, RECESS))
        width = c.span((8, RECESS), (21, RECESS))
        doors = pygame.Surface((width, WALL), pygame.SRCALPHA)
        doors.fill("#1b2226")
        doors.fill("#3d5259", (1, 8, width-1, WALL-9))
        doors.fill("#587680", (width-4, 9, 1, WALL-11))
        doors.fill(MULLION, (1, 7, width-1, 1))
        doors.fill(MULLION, (width-3, 7, 1, WALL-7))
        doors.fill("#e3e6e0", (width-4, 15, 1, 4))
        c.sheet(doors, (8, RECESS), (21, RECESS), WALL)
        c.face(tone(CONCRETE, .58), (8, 1), (8, RECESS), (8, RECESS, WALL), (8, 1, WALL))

        start, end = (21, GLASS), (north, GLASS)
        c.sheet(_glazing(c.span(start, end), rng, ()), start, end, WALL)

        # Fair-faced concrete end wall with its formwork joints.
        width = c.span((0, 1), (8, 1))
        wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
        wall.fill(CONCRETE)
        wall.fill(CONCRETE_LIGHT, (0, 0, 1, WALL))
        for y in (6, 12, 18):
            wall.fill("#83847f", (0, y, width, 1))
        for _ in range(16):
            x, y = rng.randrange(width), rng.randrange(WALL)
            wall.set_at((x, y), tone(wall.get_at((x, y)), rng.choice((.93, 1.06))))
        wall.fill(tone(CONCRETE, .7), (0, 0, width, 2))
        wall.fill("#394247", (width-3, 13, 2, 2))
        c.sheet(wall, (0, 1), (8, 1), WALL)

        # Planter wall and hedge closing the north porch.
        for d in range(4, round(depth)-22, 2):
            u, v = c.point(front-3, d)
            c.ink.fill("#2f4c33", (u-2, v-5, 5, 5))
            c.ink.fill("#47703d", (u-2, v-7, 5, 3))
            for _ in range(5):
                c.ink.set_at((u+rng.randint(-2, 2), v-rng.randint(5, 7)), pygame.Color(rng.choice(LEAVES)))
            c.ink.set_at((u+rng.randint(-2, 2), v-rng.randint(1, 4)), pygame.Color("#416339"))
        c.face("#bdb9ad", (north+1, 1), (front-1, 1), (front-1, 1, 5), (north+1, 1, 5))
        c.face("#8f8c83", (front-1, 1), (front-1, 6), (front-1, 6, 5), (front-1, 1, 5))
        c.line("#dcd9ce", (north+1, 1, 5), (front-1, 1, 5))

        # Charcoal columns stand outside the glass; the last one is pale.
        for x, dark, light in ((21.5, STEEL, STEEL_LIGHT), (43, STEEL, STEEL_LIGHT),
                               (north-1, "#8e9693", "#d4d9d4")):
            u, v = c.point(x, 1)
            c.ink.fill(dark, (u, v-WALL, 3, WALL))
            c.ink.fill(light, (u, v-WALL, 1, WALL))
            c.ink.fill("#8a887f", (u-1, v-1, 5, 2))

        c.sheet(_slab_edge(c.span((0, 0), (front, 0))), (0, 0), (front, 0), HEIGHT+1)
        c.sheet(shade(_slab_edge(c.span((front, 0), (front, depth))), .86),
                (front, 0), (front, depth), HEIGHT+1)
        c.erase(self.mask, HEIGHT)
        c.flush_wall((0, 0), (front, 0), (front, depth))

    def roof(self):
        c, rng = self.canvas, self.rng
        z = HEIGHT
        c.stamp(self.mask, z, ROOF)
        for x in range(5, round(self.front), 6):
            c.line(ROOF_LIGHT, (x+1.7, 0, z), (x+1.7, self.depth, z))
            c.line(ROOF_SEAM, (x, 0, z), (x, self.depth, z))
        for d in (26, 52):
            c.line("#5e6766", (0, d, z), (self.front, d, z))
        for x, d in ((8, 70), (38, 70), (68, 70)):
            u, v = c.point(x, d, z)
            c.ink.fill("#4b555a", (u-2, v-1, 4, 2))
            c.ink.fill("#2f373b", (u-1, v, 2, 1))
        # Leaves gather where the old plaza trees lean over the slab.
        for _ in range(95):
            x = rng.uniform(3, self.front-3)
            d = self.depth-3-abs(rng.gauss(0, 24)) if rng.random() < .7 else rng.uniform(3, self.depth-3)
            c.ink.fill(rng.choice(("#8c7c4f", "#a89258", "#6d7d4b", "#7f8b52", "#5b6463")),
                       (*c.point(x, d, z), rng.choice((1, 2)), 1))
        c.clip(self.mask, z)
        c.stamp(rim(self.mask, 1, 3), z, "#505957")
        c.stamp(rim(self.mask, 0, 1), z, EDGE)
        c.flush_roof(z)

    def planting(self):
        """Thin many-stemmed trees in the bed, and the hoop racks beside it."""
        c, rng = self.canvas, self.rng
        for x, spread in ((36, 8), (58, 7)):
            u, v = c.point(x, -3.5)
            pygame.draw.ellipse(c.ink, "#6b5f48", (u-3, v-1, 7, 2))
            crown, stems = [], []
            for side in (-1, -.35, .4, 1):
                knee = (u+round(side*spread*.45), v-rng.randint(8, 11))
                tip = (u+round(side*spread), v-rng.randint(18, 25))
                stems.append([(u, v), knee, tip])
                crown += [tip, (round((knee[0]+tip[0])/2), round((knee[1]+tip[1])/2)-1)]
            for color, shift in (("#4f4437", 1), ("#b09f85", 0)):
                for stem in stems:
                    pygame.draw.lines(c.ink, color, False, [(px+shift, py) for px, py in stem])
            for i, (tx, ty) in enumerate(crown):
                c.ink.fill("#4b7239", (tx-2, ty, 4, 1))
                for _ in range(5 if i % 2 == 0 else 2):
                    c.ink.fill(rng.choice(LEAVES), (tx+rng.randint(-3, 1), ty+rng.randint(-3, 0), 2, 1))
            c.flush_object(x, -3.5)
        for x in (2, 10, 18):
            a, b = c.point(x, -10), c.point(x+5, -10)
            for color, shift in (("#70787a", 1), ("#dde2de", 0)):
                pygame.draw.lines(c.ink, color, False,
                                  [(a[0]+shift, a[1]), (a[0]+shift, a[1]-5), (b[0]+shift, b[1]-5),
                                   (b[0]+shift, b[1])])
            c.flush_object(x+2, -10)
