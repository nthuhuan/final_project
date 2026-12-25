"""君山音樂廳（聯電館）, the former 大禮堂: a white hall caught halfway through its rebuilding.

References:
- Google Street View, July 2017, from the car park in front of it (24.79365 N,
  120.99417 E and 24.79381 N, 120.99398 E) for every wall. The rebuilt hall is
  meant to look the same, as the pictures of the design at
  cac.site.nthu.edu.tw/p/406-1549-221,r11.php show.
- The NLSC orthophotos (wmts.nlsc.gov.tw): PHOTO2, marked 2024, for the state of
  the site, PHOTO2024 (2022) and PHOTO2017 (2016) for the roofs before.

map.svg traces what the demolition left: the stage and its roof are gone, while
the lobby, the terraces of seats and both side aisles still stand. It turns the
campus so that the car park side, real north-east, faces the viewer:
- A white wall carries the motto 自強不息 厚德載物 in black, right column first.
- Below it, a wide curved canopy covers steps, marble piers and glass doors. A
  thin lower canopy on round posts runs on to the left, past a ramp.
- On the right, a tall blank wall falls away from the entrance, cut by one row
  of narrow windows above the bicycle racks. A hedge stands beside the steps.
- Behind the motto, bare terraces step down to the pit where the stage was.

Plan x is the screen column on the footprint and d runs straight up the screen
from its nearest corner, both in art pixels. Stations are written as footprint
points and turned into (x, d) by ``at``.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, air_conditioner


# Traced corners from building_art._rings.
OUTLINE = (
    (175.57, 1.3), (163.54, 2.36), (167.79, 72.37), (148.7, 72.37), (133.14, 100.65), (78.69, 102.77), (60.66, 72.72),
    (46.17, 73.43), (43.34, 4.49), (32.38, 4.13), (25.66, 160.76), (8.58, 158.59), (1.23, 228.54), (63.14, 234.65),
    (62.43, 240.66), (109.45, 244.2), (156.12, 237.83), (152.58, 230.41), (178.75, 226.16), (233.19, 208.49),
    (213.04, 168.54), (173.44, 174.19), (174.5, 188.69), (146.22, 190.46), (140.92, 155.81), (166.37, 156.87),
    (165.67, 142.73), (188.65, 143.43))
SHED = (226.5, 120.0), (207.0, 122.75), (210.75, 151.62), (231.62, 149.25)
FOOT = 1              # The front walls start a row lower, to meet the pavement everywhere.
NEAR = 244.2          # The footprint row where d is zero.
SIZE = 233.19, 242.9

# Heights in art pixels.
LOW = 15              # The thin canopy on posts,
CANOPY = 22           # ... the curved one over the entrance,
LOBBY = 25            # ... and the roofs behind them.
OFFICE = 24
HALL = 58             # The ends of the wall with the motto; its middle is higher.
AISLE = 44
REAR = 32             # The aisles are lower beside the old stage.
SHED_TOP = 13

# Footprint columns and rows read off the orthophotos.
WALL = 46.3, 167.2, 149, 157.4        # The motto wall: x from, to, back and front.
CROWN = (46.3, HALL), (66, HALL+1), (86, HALL+2), (127, HALL+1), (147, HALL)
WING = (136, 36), (152.6, 35), (166, 34), (179, 33), (193, 32), (207, 31), (220, 30)
NECK = 189            # Behind this row, the lobby's low roof reaches the courtyard.
SLITS = 172, 231, 4   # Narrow windows from x to x, and their pitch.
MOTTO_X = 24, 38      # The left and right column on the wall.
MOTTO_TOP = 4
TERRACES = 15
STEP_DOWN = 5         # Each terrace is this deep,
TERRACE_TOP = 38      # ... from this height at the back
TERRACE_FALL = 2      # ... and this much lower than the last.

WHITE = "#dcddd8"
WHITE_LIGHT = "#eceeea"
WHITE_SHADE = "#c3c6c3"
STREAK = ("#d0d2ce", "#c9ccc8", "#d5d6d1")
RIM = "#f1f2ee"
RIM_SHADE = "#989e9f"
INK = "#24272a"
DARK = "#2f3638"
GLASS = ("#3f4d52", "#4b5b60", "#374449")
GLINT = "#8ea6ab"
CURTAIN = "#b9b096"
FRAME = "#d9d8cb"
SOFFIT = "#8b8d88"
MARBLE = ("#b9b1a0", "#a89f8d", "#cbc4b5")
STONE = "#a9aaa5"
STONE_LIGHT = "#c4c5bf"
STONE_SHADE = "#7f817d"
STEEL = "#e0e4e4"
HEDGE = ("#5b7d3d", "#7d9e4e", "#3b5a2c")
PLANTER = "#9b9c97"

ROOF = "#5d6163"
ROOF_FLECKS = ("#676b6c", "#54585a", "#6f7271", "#4e5254")
RIBS = "#a9b2b6"
RIB_FLECKS = ("#b4bcc0", "#9da7ac", "#c0c6c8")
RIB_LINE = "#828d93"
PANEL = "#8a8683"
PANEL_FLECKS = ("#938f8b", "#7f7b79", "#9b9793")
PANEL_LINE = "#6b6867"
CONCRETE = "#c1b7a9"
CONCRETE_FLECKS = ("#cbc2b5", "#b4a99b", "#a99e91")
TREAD = "#dfd4c8"
TREAD_FLECKS = ("#e9e0d5", "#d2c5b8", "#d8c4b8", "#c7baad")
RISER = "#a2968c"
RUBBLE = ("#c9c0b2", "#b3a999", "#ddd6ca", "#978d80")
MINT = "#c3d2bb"
MINT_FLECKS = ("#cfdcc7", "#b4c4ac")

# The motto in brush strokes, read downwards; the right column comes first.
MOTTO = {
    "自": ("...#...", ".#####.", ".#...#.", ".#####.", ".#...#.", ".#####."),
    "強": ("###.#..", "..#####", "###.#.#", "#..####", "###.#.#", "..##.##"),
    "不": ("#######", "...##..", "..##.#.", ".#.#..#", "#..#...", "...#..."),
    "息": ("..###..", "..#.#..", "..###..", "..###..", "#.#..#.", "#.####."),
    "厚": (".######", ".#.###.", ".#.###.", ".#..#..", "#.#####", "#...#.."),
    "德": (".#..#..", "#.#####", ".#.#.#.", "##.####", ".#..#.#", ".#.###."),
    "載": (".#..#.#", "######.", "###.#.#", "#.#.##.", "###.#..", ".#.#.##"),
    "物": ("#.#.#..", "###.###", ".#.#.##", "##.#.##", ".#..#.#", ".#.#.#."),
}
COLUMNS = "厚德載物", "自強不息"


def junshan_props(shape, rings, mask):
    """Build the hall on its outline; [] if the footprint has changed."""
    return _Hall(shape, mask).build() if _matches(rings) else []


def _matches(rings, tolerance=1.5):
    """Whether the hall and its shed are still traced as they were drawn here."""
    return (len(rings) == 2 and all(
        any(len(ring) == len(outline)
            and all(min(p.distance_to(corner) for p in ring) <= tolerance for corner in outline) for ring in rings)
        for outline in (OUTLINE, SHED)))


def at(x, y):
    """The plan station of a footprint point."""
    return x, NEAR-y


# -- Elevations -------------------------------------------------------------

def _plaster(width, height, rng, streaks=9):
    """White paint with rain streaks below a bright edge."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(WHITE)
    for _ in range(width//streaks):
        wall.fill(rng.choice(STREAK), (rng.randrange(width), rng.randrange(1, 4), 1, rng.randint(height//4, height)))
    for _ in range(width*height//90):
        wall.fill(rng.choice(STREAK+(WHITE_LIGHT,)), (rng.randrange(width), rng.randrange(height), rng.randint(1, 3), 1))
    wall.fill(WHITE_LIGHT, (0, 0, width, 1))
    return wall


def _motto_wall(width, rng):
    """The blank front of the hall with its eight black characters."""
    top = max(z for _, z in CROWN)
    wall = _plaster(width, top, rng)
    for x, column in zip(MOTTO_X, COLUMNS):
        for k, name in enumerate(column):
            for j, row in enumerate(MOTTO[name]):
                for i, bit in enumerate(row):
                    if bit == "#":
                        wall.fill(INK, (x+i, MOTTO_TOP+k*7+j, 1, 1))
    wall.fill(RIM, (width-24, 13, 4, 3))               # A floodlight on its bracket.
    wall.fill(RIM_SHADE, (width-20, 14, 2, 2))
    return wall


def _entrance(width, rng):
    """Steps, marble piers and doors in the shade of the curved canopy."""
    wall = pygame.Surface((width, CANOPY), pygame.SRCALPHA)
    wall.fill(MARBLE[0])
    for _ in range(width):
        wall.fill(rng.choice(MARBLE[1:]), (rng.randrange(width), rng.randrange(6, CANOPY), rng.randint(1, 3), 1))
    for x in range(20, width-22, 9):                   # Doors between the piers.
        wall.fill(FRAME, (x, 6, 6, CANOPY-6))
        for left in (x+1, x+4):
            wall.fill(rng.choice(GLASS), (left, 7, 2 if left == x+1 else 1, CANOPY-12))
        wall.fill(GLINT, (x+1, 9, 1, 3))
        wall.fill(FRAME, (x, 8, 6, 1))
    wall.fill(RIM, (0, 0, width, 1))
    wall.fill(WHITE, (0, 1, width, 2))
    wall.fill(WHITE_SHADE, (0, 3, width, 1))
    wall.fill(SOFFIT, (0, 4, width, 2))
    for x in range(12, width-8, 16):                   # Lamps in the soffit.
        wall.fill("#c9bd96", (x, 4, 4, 1))
    for k in range(3):
        y = CANOPY-6+2*k
        wall.fill(STONE_LIGHT, (0, y, width, 1))
        wall.fill(STONE_SHADE if k == 2 else STONE, (0, y+1, width, 1))
    return wall


def _gallery(width, rng):
    """The low canopy on posts, with glass doors at the far left and a ramp."""
    wall = pygame.Surface((width, LOW), pygame.SRCALPHA)
    wall.fill("#b3b6b3")
    wall.fill(FRAME, (0, 4, 19, LOW-4))
    for x in range(1, 18, 3):
        wall.fill(rng.choice(GLASS), (x, 5, 2, LOW-7))
        wall.fill(GLINT, (x, 5+x % 4, 1, 2))
    wall.fill(DARK, (width-20, 6, 9, 3))               # The notice board by the entrance.
    wall.fill(RIM, (0, 0, width, 1))
    wall.fill(WHITE, (0, 1, width, 1))
    wall.fill(SOFFIT, (0, 2, width, 2))
    for x in range(4, width, 15):
        wall.fill(WHITE_LIGHT, (x, 3, 2, LOW-3))
        wall.fill(WHITE_SHADE, (x+1, 3, 1, LOW-3))
    wall.fill(STONE_LIGHT, (0, LOW-4, width, 1))
    wall.fill(STONE, (0, LOW-3, width, 3))
    wall.fill(STONE_SHADE, (0, LOW-1, width, 1))
    wall.fill(STEEL, (width-33, LOW-7, 33, 1))         # The handrail of the ramp.
    for x in range(width-33, width, 6):
        wall.fill(STEEL, (x, LOW-7, 1, 4))
    return wall


def _office(width, rng):
    """The raised room behind the low canopy: high windows and coolers."""
    wall = _plaster(width, OFFICE, rng)
    for x in (4, 29):
        wall.fill(FRAME, (x, 3, 20, 4))
        for left in range(x+1, x+19, 3):
            wall.fill(rng.choice(GLASS), (left, 3, 2, 3))
            wall.fill(CURTAIN if rng.random() < .3 else GLINT, (left, 3, 1, 1))
    air_conditioner(wall, 25, 4, 3)
    air_conditioner(wall, width-5, 4, 3)
    return wall


def _wing(height, x0):
    """A stretch of the tall blank wall, from footprint column ``x0``."""
    def draw(width, rng):
        wall = _plaster(width, height, rng, 7)
        first, last, pitch = SLITS
        for k in range(first, last, pitch):
            x = k-round(x0)
            for column, color in ((x, DARK), (x+1, CURTAIN if rng.random() < .35 else GLASS[1])):
                if 0 <= column < width:
                    wall.fill(color, (column, height-18, 1, 8))
                    wall.fill(DARK, (column, height-14, 1, 1))
        wall.fill("#a4a7a4", (0, height-3, width, 3))   # The recessed plinth.
        for x in range(1, width, 4):                    # Bicycle racks.
            wall.fill(STEEL, (x, height-3, 2, 1))
        return wall
    return draw


def _aisle(height, streaks=5):
    """The old grey end of a side aisle."""
    def draw(width, rng):
        wall = _plaster(width, height, rng, streaks)
        wall.fill((226, 229, 229, 255), special_flags=pygame.BLEND_RGBA_MULT)
        for y in (6, 17):
            if width > 12:
                wall.fill(RIM_SHADE, (4, y, width-8, 5))
                for x in range(5, width-5, 3):
                    wall.fill(rng.choice(GLASS), (x, y+1, 2, 3))
        return wall
    return draw


def _shed_front(width, rng):
    wall = _plaster(width, SHED_TOP, rng)
    wall.fill("#8c9a94", (4, 4, 6, SHED_TOP-4))
    for y in range(5, SHED_TOP, 2):
        wall.fill("#a8b4ae", (4, y, 6, 1))
    wall.fill(GLASS[0], (14, 4, 4, 3))
    return wall


# -- The building -----------------------------------------------------------

class _Hall(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, (0, NEAR), (SIZE[0], NEAR), SIZE[1], HALL+20)
        left, right, back, front = WALL
        crown = {f"wall{k}": self.rows(x0, x1, back, front)
                 for k, (x0, x1) in enumerate(self.spans(CROWN, right+4))}
        wing = {f"wing{k}": ((x0, 262), (x1, 262), (x1, 156), (x0, 156)) for k, (x0, x1) in enumerate(self.spans(WING, 260))}
        self.tiers = [(back-STEP_DOWN*(k+1), back-STEP_DOWN*k, TERRACE_TOP-TERRACE_FALL*k) for k in range(TERRACES)]
        self.tiers[-1] = (68, *self.tiers[-1][1:])     # The last one ends at the pit.
        zones = {
            "shed": self.rows(200, 260, 110, 156),
            "left": ((25.8, 160.5), (left, 160.5), (left, 71), (20, 71), (20, 157), (25.8, 157)),
            "left_rear": self.rows(20, left, -10, 71),
            "right": self.rows(right, 192, 71, 149),
            "right_rear": self.rows(150, 192, -10, 71),
            **crown,
            "canopy": ((62.4, 222), (WING[0][0], 222), (WING[1][0], 236), (160, 236), (160, 260), (62.4, 260)),
            "office": ((10, 178), (68, 178), (66, 218), (9, 216)),
            "lobby": ((66, 222.5), (WING[0][0], 222.5), (WING[0][0], NECK), (150, NECK), (150, 156), (66, 156)),
            **wing,
            **{f"tier{k}": self.rows(left-4, right+4, y0, y1) for k, (y0, y1, _) in enumerate(self.tiers)},
            "gallery": ()}
        self.roofs = self.share(**{name: [at(*p) for p in corners] for name, corners in zones.items()})

    @staticmethod
    def spans(stations, end):
        starts = [x for x, _ in stations]
        return list(zip(starts, [*starts[1:], end]))

    @staticmethod
    def rows(x0, x1, y0, y1):
        return (x0, y1), (x1, y1), (x1, y0), (x0, y0)

    def heights(self):
        tops = {"shed": SHED_TOP, "left": AISLE, "left_rear": REAR, "right": AISLE, "right_rear": REAR,
                "canopy": CANOPY, "office": OFFICE, "lobby": LOBBY, "gallery": LOW}
        tops.update({f"wall{k}": z for k, (_, z) in enumerate(CROWN)})
        tops.update({f"wing{k}": z for k, (_, z) in enumerate(WING)})
        tops.update({f"tier{k}": z for k, (_, _, z) in enumerate(self.tiers)})
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.hedge()
        self.canopies()
        self.office()
        self.wing()
        self.lobby()
        self.shed()
        self.motto_wall()
        self.aisle("left", 24.4, 46, 160.8, 160.5)
        self.aisle("right", 166, 189.8, 142.7, 143.4)
        self.terraces()
        self.aisle("left_rear", 26, 46, None, None)
        self.aisle("right_rear", 164, 180, None, None)
        self.seal(self.heights(), WHITE_SHADE)
        return self.canvas.props

    # -- The front

    def hedge(self):
        """A planter of clipped green under its own small canopy."""
        c, rng = self.canvas, self.rng
        a, b = (154, 231.5), (172, 228.6)
        for x in range(154, 173):
            y = a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
            u, v = c.point(*at(x, y))
            c.ink.fill(PLANTER, (u, v-3, 1, 3))
            top = 9+rng.randint(0, 1)
            c.ink.fill(HEDGE[0], (u, v-top, 1, top-3))
            c.ink.fill(HEDGE[1], (u, v-top, 1, 1))
            for _ in range(2):
                c.ink.fill(rng.choice(HEDGE), (u, v-rng.randint(4, top), 1, 1))
            c.ink.fill(RIM, (u, v-16, 1, 1))
            c.ink.fill(WHITE, (u, v-15, 1, 1))
            c.ink.fill(SOFFIT, (u, v-14, 1, 1))
        self.emit(c.flush_wall, at(*a), at(*b))

    def canopies(self):
        c, roof = self.canvas, self.roofs["canopy"]
        self.deck(roof, CANOPY, RIBS, RIB_FLECKS, 14)
        for x in range(74, 156, 10):                   # Ribs fan out with the curve.
            lean = (x-105)*.05
            c.line(RIB_LINE, (*at(x-lean, 220), CANOPY), (*at(x+lean, 246), CANOPY))
        self.roofline(roof, CANOPY, RIM, RIM_SHADE, self.roofs["lobby"], self.roofs["wing0"], width=1)
        self.emit(c.flush_roof, CANOPY)
        front = [(x, y+FOOT) for x, y in OUTLINE[14:17]]
        whole = _entrance(round(front[-1][0]-front[0][0])+2, self.rng)
        for a, b in zip(front, front[1:]):
            offset = round(a[0]-front[0][0])
            self.stand(at(*a), at(*b), lambda w, rng: self.cut(whole, offset, w), CANOPY)
        roof = self.roofs["gallery"]
        self.deck(roof, LOW, ROOF, ROOF_FLECKS, 12)
        self.scatter(roof, LOW, RUBBLE, 90)
        self.roofline(roof, LOW, RIM, RIM_SHADE, self.roofs["office"], self.roofs["left"], self.roofs["canopy"],
                      self.roofs["lobby"], width=1)
        self.emit(c.flush_roof, LOW)
        (x0, y0), (x1, y1) = OUTLINE[12:14]
        self.stand(at(x0-1, y0+FOOT), at(x1, y1+FOOT), _gallery, LOW)

    @staticmethod
    def cut(whole, offset, width):
        piece = pygame.Surface((width, whole.get_height()), pygame.SRCALPHA)
        piece.blit(whole, (-offset, 0))
        if offset+width > whole.get_width():
            piece.blit(whole, (whole.get_width()-offset, 0), (whole.get_width()-1, 0, 1, whole.get_height()))
        return piece

    def office(self):
        c, roof = self.canvas, self.roofs["office"]
        self.deck(roof, OFFICE, ROOF, ROOF_FLECKS, 12)
        self.roofline(roof, OFFICE, RIM, RIM_SHADE)
        self.emit(c.flush_roof, OFFICE)
        self.stand(at(9, 216), at(66, 218), _office, OFFICE)

    def wing(self):
        """The tall wall falls by a pixel from each stretch to the next."""
        c, parts = self.canvas, [self.roofs[f"wing{k}"] for k in range(len(WING))]
        for (_, z), roof in zip(WING, parts):
            self.deck(roof, z, ROOF, ROOF_FLECKS, 12)
            self.roofline(roof, z, RIM, RIM_SHADE, *(part for part in parts if part is not roof))
            self.emit(c.flush_roof, z)
        ends = [WING[0][0], *OUTLINE[17][:1], *(x for x, _ in WING[2:]), SIZE[0]+1]
        for k, (x0, x1) in enumerate(zip(ends, ends[1:])):
            z = WING[k][1]
            # The first stretch runs back beside the canopy, turned from the light.
            a, b = ((x0, 222), (x1, 236)) if k == 0 else ((x0, self.front_row(x0)), (x1, self.front_row(x1)))
            self.stand(at(*a), at(*b), _wing(z, x0), z, .9 if k == 0 else 1.0)

    @staticmethod
    def front_row(x):
        """The footprint row of the wing's front wall in column ``x``."""
        a, b = OUTLINE[17:19] if x < OUTLINE[18][0] else OUTLINE[18:20]
        return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])

    def lobby(self):
        c, roof = self.canvas, self.roofs["lobby"]
        self.deck(roof, LOBBY, ROOF, ROOF_FLECKS, 12)
        for _ in range(260):                           # Rubble from the demolition.
            y = 157+abs(self.rng.gauss(0, 15))
            c.ink.fill(self.rng.choice(RUBBLE), (*c.point(*at(self.rng.uniform(68, 134), y), LOBBY), self.rng.randint(1, 3), 1))
        self.roofline(roof, LOBBY, RIM, RIM_SHADE, *(self.roofs[f"wall{k}"] for k in range(len(CROWN))))
        self.emit(c.flush_roof, LOBBY)
        self.stand(at(62.4, 222.5), at(WING[0][0], 222.5), lambda w, rng: _plaster(w, LOBBY, rng), LOBBY)

    def motto_wall(self):
        """One elevation, cut where its shallow crown steps by a pixel."""
        c, (left, right, _, front) = self.canvas, WALL
        whole = _motto_wall(round(right-left)+1, self.rng)
        for k, (x0, x1) in enumerate(self.spans(CROWN, right)):
            z = CROWN[k][1]
            self.deck(self.roofs[f"wall{k}"], z, WHITE_LIGHT, STREAK, 16)
            self.emit(c.flush_roof, z)
            part = self.cut(whole, round(x0-left), round(x1)-round(x0)+1)
            part = part.subsurface((0, part.get_height()-z, part.get_width(), z)).copy()
            part.fill(RIM, (0, 0, part.get_width(), 1))
            self.stand(at(x0, front), at(x1, front), lambda w, rng: self.cut(part, 0, w), z)

    # -- What the demolition left behind

    def aisle(self, name, x0, x1, y0, y1):
        c, roof = self.canvas, self.roofs[name]
        near = y0 is not None
        z, other = (AISLE, name+"_rear") if near else (REAR, name[:-5])
        west = name.startswith("left")
        self.deck(roof, z, PANEL, PANEL_FLECKS, 10)
        top, bottom = (72, 162) if near else (0, 82)
        for y in range(top+8, bottom, 20):
            c.line(PANEL_LINE, (*at(x0, y), z), (*at(x1, y), z))
        inner = (x0+2, x0+6) if west else (x0+1, x0+6)
        self.slab(CONCRETE, *inner, NEAR-bottom, NEAR-top, z)
        for y in range(top+3, bottom, 9):              # Bared frames along one edge.
            c.line(DARK if west else PANEL_LINE, (*at(inner[0]+1, y), z), (*at(inner[1]-1, y+(0 if west else 3)), z))
        self.roofline(roof, z, RIM if west else CONCRETE, RIM_SHADE, self.roofs[other], width=1)
        self.emit(c.flush_roof, z)
        if near:
            self.stand(at(x0-.4, y0), at(x1, y1), _aisle(z), z)
        elif not west:
            self.stand(at(162, 2), at(168, 73), _aisle(z), z, .85)

    def terraces(self):
        """Bare concrete steps from the back of the hall down to the pit."""
        c = self.canvas
        for k, (y0, y1, z) in enumerate(self.tiers):
            roof = self.roofs[f"tier{k}"]
            self.deck(roof, z, TREAD, TREAD_FLECKS, 9)
            for x, width in ((84, 5), (128, 4)):       # The gangways between the seats.
                self.slab(TREAD_FLECKS[3], x, x+width, NEAR-y1, NEAR-y0, z)
            c.line(RISER, (*at(40, y0+.5), z), (*at(172, y0+.5), z))
            c.clip(roof, z)
            self.emit(c.flush_roof, z)

    def shed(self):
        """The small plant room beside the hall, under pale green sheets."""
        c, roof = self.canvas, self.roofs["shed"]
        self.deck(roof, SHED_TOP, MINT, MINT_FLECKS, 12)
        for x in range(208, 236, 4):
            c.line(MINT_FLECKS[1], (*at(x, 118), SHED_TOP), (*at(x+4, 154), SHED_TOP))
        self.roofline(roof, SHED_TOP, RIM, RIM_SHADE, width=1)
        self.emit(c.flush_roof, SHED_TOP)
        self.box(214, 222, NEAR-143, NEAR-136, SHED_TOP, 4, AC, AC_SHADE)
        u, v = c.point(218, NEAR-139.5, SHED_TOP+4)
        c.ink.fill(AC_FAN, (u-1, v, 3, 2))
        self.emit(c.flush_object, 218, NEAR-143)
        self.stand(at(205.8, 122), at(*SHED[2]), lambda w, rng: _plaster(w, SHED_TOP, rng), SHED_TOP, .85)
        self.stand(at(*SHED[2]), at(*SHED[3]), _shed_front, SHED_TOP)
