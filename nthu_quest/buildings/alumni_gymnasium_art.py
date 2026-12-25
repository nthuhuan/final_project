"""國立清華大學校友體育館 (2012, AMBi Studio) beside the baseball field.

Photographs the model follows:
- Entrance block and the side seen across the baseball field:
  https://attractions.site.nthu.edu.tw/p/16-1515-187038.php?Lang=en
  https://campusmap.cc.nthu.edu.tw/tour/E06Alumni/E06A.jpg
  https://alumni.site.nthu.edu.tw/p/404-1346-115105.php?Lang=zh-tw
- Court hall from inside (north clerestory, floor-level glazing, roof frames):
  https://www.ta-mag.net/ta/News.php?id=255
- Roof: NLSC PHOTO2 orthophoto (2024).

map.svg turns the campus so that the real east side, along the baseball field,
faces the lower left and the real north end faces the lower right. The main
entrance looks south, away from the camera; only its brown louvred corner comes
round into view. Plan x runs north along the east side, d runs west into the
building. Golden figs hide the lowest storey of the east side in every picture
and no photograph shows the north end, so those parts are inferred from the
interior views.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


# Roof heights above the pavement, in native art pixels.
BLOCK = 64     # Entrance block with the building's name.
STAIR = 55     # White roofs of the stair core behind it.
COURT = 36     # Sunken light court at the south-west corner.
HALL = 47      # Gutter line of the badminton hall.
RIDGE = 10     # Rise of each north light above the gutter line.

# Plan positions measured from the orthophoto.
JOINT = 80     # Entrance block to the south, hall to the north.
CORE = 75      # West edge of the tall block.
COURT_END = 22
SPINE = 54.5   # Catwalk along the middle of the hall roof.
LIGHTS = 10    # North lights, counted southwards from FIRST_LIGHT.
FIRST_LIGHT = 380
PITCH = 27.9
SWEEP = 8      # The chevrons trail south towards the gutters.

# The brown corner that wraps round from the entrance front.
WRAP = 25      # Its length along the east side.
WRAP_OUT = 8
WRAP_TOP = 40
WRAP_LOUVRE = 34
WRAP_SILL = 22
WRAP_FOOT = 15

# Traced corners from building_art._rings: real south-east, north-east,
# north-west and south-west.
OUTLINE = ((0, 73), (260, 368), (347, 300), (82, 1))
LENGTH = pygame.Vector2(OUTLINE[0]).distance_to(OUTLINE[1])

SIDING = "#b9bac5"         # Grey-lavender horizontal metal boards.
SIDING_GROOVE = "#a6a7b5"
SIDING_LIGHT = "#cbccd5"
COPING = "#dfdee6"
LETTER = "#54373a"
BROWN = "#7a6d66"          # Brown boards of the entrance box.
BROWN_LIGHT = "#958780"
BROWN_GROOVE = "#5f544f"
LOUVRE = "#2c2b2e"
LOUVRE_SLAT = "#82766e"
FASCIA = "#57545a"         # Dark panels below the hall gutter.
PANEL = "#757072"          # Piers between the strip windows.
GLASS = "#1b222c"
GLASS_SKY = "#5f7886"
FRAME = "#34363c"
BRACE = "#b9bec4"          # Steel bracing seen through the windows.
CORRUGATED = "#b9a7a5"     # Pink-grey corrugated metal.
CORRUGATED_DARK = "#9f8e8d"
CORRUGATED_LIGHT = "#cbbab7"
STEEL = "#3d444b"
STEEL_LIGHT = "#8e989d"
CURTAIN = "#d3ccb6"
CONCRETE = "#9c9a94"
CONCRETE_DARK = "#7d7b77"
ROOF = "#b9a9a6"           # Pinkish metal sheets of the north lights.
ROOF_SHADE = "#a89896"
GUTTER = "#ecebe9"
RIDGE_WALK = "#eadccf"
SKYLIGHT = "#33414b"
SKYLIGHT_SKY = "#8fb0b8"
SOLAR = "#343d4d"
SOLAR_LIGHT = "#4d5c74"
SOLAR_GRID = "#77849a"
DECK = "#85827b"           # Weathered deck of the entrance block.
WHITE_ROOF = "#e9e5dd"
PAVERS = ("#b98f7d", "#9c7f72", "#cdb59c", "#a99a8e")
LEAVES = ("#4f7036", "#6d8a3c", "#8fa544", "#b7bb4f", "#d3cd63")

# 校友體育館, the calligraphic sign reduced to eight by ten pixels a letter.
SIGN = (
    (".#...#..", ".#.#####", "###.....", ".#..#.#.", ".#.#...#",
     "###.#.#.", ".#...#..", ".#...#..", ".#..#.#.", ".#.#...#"),
    ("..#.....", "########", "..#.....", "..#.....", "..#####.",
     ".##...#.", ".#.#.#..", ".#..#...", "#..#.#..", "#.#...##"),
    ("###.#.#.", "#.######", "###.#.#.", "#.#.###.", "###.....",
     "#.#.####", "###.#..#", "#.#.####", "#.#..##.", "#.######"),
    ("...#....", "########", "..#..#..", ".######.", "......#.",
     ".######.", ".#....#.", ".######.", ".#....#.", ".#...##."),
    ("..#...#.", ".#.#####", "####...#", "#.#.###.", "###.#.#.",
     "#.#.###.", "###.#...", "#...####", "#.#.#..#", "##.#####"),
)


def alumni_gymnasium_props(shape, rings, mask):
    """Build the gym on its traced quadrilateral; [] for any other outline."""
    if len(rings) != 1 or len(rings[0]) != 4:
        return []
    ring = [min(rings[0], key=lambda p, c=corner: p.distance_to(c)) for corner in OUTLINE]
    if any(p.distance_to(c) > 2.5 for p, c in zip(ring, OUTLINE)):
        return []
    return _Gymnasium(shape, ring, mask).build()


# ---------------------------------------------------------------------------
# Elevations. One texture column is one screen column of the sloping wall.
# ---------------------------------------------------------------------------

def _boards(wall, color, groove, rect, pitch=4):
    """Horizontal cladding boards; only their joints show at this scale."""
    x, y, w, h = rect
    wall.fill(color, rect)
    for row in range(y+pitch-1, y+h, pitch):
        wall.fill(groove, (x, row, w, 1))


def _corrugated(wall, rect):
    x, y, w, h = rect
    wall.fill(CORRUGATED, rect)
    for u in range(x, x+w):
        if (u-x) % 3 == 2:
            wall.fill(CORRUGATED_DARK, (u, y, 1, h))
        elif (u-x) % 6 == 0:
            wall.fill(CORRUGATED_LIGHT, (u, y, 1, h))


def _window(wall, rect, sky=True, brace=0):
    """A dark framed light, with the hall's bracing behind the glass."""
    x, y, w, h = rect
    wall.fill(FRAME, rect)
    wall.fill(GLASS, (x+1, y+1, w-2, h-2))
    if sky:
        for i in range(w-2):
            wall.fill(GLASS_SKY, (x+1+i, y+1, 1, 1+(i*3+x) % 3))
    if brace:
        for i in range(w-2):
            column = x+1+i if brace > 0 else x+w-2-i
            wall.set_at((column, y+1+round(i*(h-3)/(w-3))), pygame.Color(BRACE))


def _block_east(width):
    """Entrance block: the name, two dark windows, portholes and the stair."""
    wall = pygame.Surface((width, BLOCK), pygame.SRCALPHA)
    _boards(wall, SIDING, SIDING_GROOVE, (0, 0, width, BLOCK))
    # The boards bend round the south-east corner.
    wall.fill(tone(SIDING, 1.12), (0, 2, 1, BLOCK-2))
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(SIDING_GROOVE, (0, 2, width, 1))
    wall.fill(tone(SIDING, .8), (width-1, 2, 1, BLOCK-2))

    for x in (25, 38):
        _window(wall, (x, 27, 10, 7), sky=False)
        wall.fill(FASCIA, (x+1, 28, 3, 5))
        wall.fill(SIDING_LIGHT, (x, 34, 10, 1))

    # Curtained bow window and brown wall underneath the brown corner.
    foot = BLOCK-WRAP_FOOT
    _boards(wall, tone(BROWN, .8), BROWN_GROOVE, (0, foot, 17, WRAP_FOOT))
    wall.fill(FRAME, (2, foot+1, 12, 10))
    for x in (3, 7, 11):
        wall.fill(CURTAIN, (x, foot+2, 3, 8))
        wall.fill(tone(CURTAIN, .84), (x+1, foot+2, 1, 8))
    # Ground-floor window, then the steel stair down to the courts.
    _window(wall, (20, 45, 7, 8))
    wall.fill(SIDING_LIGHT, (20, 53, 7, 1))
    wall.fill(FRAME, (31, 41, 5, 9))
    wall.fill(GLASS_SKY, (32, 42, 3, 3))
    for x in range(29, width-2):
        step = 50+max(0, x-37)*10//(width-40)
        wall.fill(tone(SIDING, .74), (x, step+2, 1, BLOCK-step-2))
        wall.fill(STEEL, (x, step, 1, 2))
        wall.fill(FRAME, (x, step-5, 1, 1))
        if (x-29) % 4 == 0:
            wall.fill(STEEL, (x, step-4, 1, 4))
    for x in (29, 37):
        wall.fill(STEEL, (x, 52, 1, BLOCK-52))
    wall.fill(CONCRETE, (17, BLOCK-3, width-17, 3))
    wall.fill(CONCRETE_DARK, (17, BLOCK-1, width-17, 1))
    return wall


def _above_hall(width, height):
    """Boards of the entrance block that rise over the hall roof."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    _boards(wall, SIDING, SIDING_GROOVE, (0, 0, width, height))
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(SIDING_GROOVE, (0, height-1, width, 1))
    return shade(wall, .84)


def _hall_head(wall, width):
    """White gutter edge and the jointed dark fascia under it."""
    wall.fill(GUTTER, (0, 0, width, 2))
    wall.fill(FRAME, (0, 2, width, 1))
    wall.fill(FASCIA, (0, 3, width, 4))
    for x in range(8, width, 9):
        wall.fill(FRAME, (x, 3, 1, 4))
    wall.fill(PANEL, (0, 7, width, 10))


def _hall_east(width, rng):
    """Strip windows over corrugated metal, with glazed doors at court level."""
    wall = pygame.Surface((width, HALL), pygame.SRCALPHA)
    _hall_head(wall, width)
    _corrugated(wall, (0, 18, width, HALL-18))
    wall.fill(CORRUGATED_LIGHT, (0, 17, width, 1))
    bay = PITCH*width/(LENGTH-JOINT)
    for i in range(round(width/bay)):
        x = round(i*bay)
        # One single and one double light in every structural bay.
        _window(wall, (x+2, 8, 4, 8))
        _window(wall, (x+8, 8, 9, 8), brace=(1, -1, 0)[rng.randrange(3)])
        wall.fill(FRAME, (x+12, 8, 1, 8))
        # Ventilation louvres that draw cool air from under the figs.
        wall.fill(FASCIA, (x+2, 29, 14, 2))
        wall.fill(LOUVRE_SLAT, (x+2, 30, 14, 1))
        for u in (x+2, x+7, x+12):
            _window(wall, (u, 32, 5, 11))
            wall.fill(FRAME, (u, 35, 5, 1))
        wall.fill(CORRUGATED_DARK, (x, 18, 1, HALL-18))
    wall.fill(CONCRETE, (0, HALL-4, width, 4))
    wall.fill(CONCRETE_DARK, (0, HALL-1, width, 1))
    return wall


def _hall_north(width):
    """End wall with the five-light clerestory over the scoreboard."""
    wall = pygame.Surface((width, HALL), pygame.SRCALPHA)
    _hall_head(wall, width)
    _corrugated(wall, (0, 7, width, HALL-7))
    left = width//2-22
    for i in range(5):
        _window(wall, (left+9*i, 8, 9, 7), brace=-1 if i % 2 else 1)
    wall.fill(CORRUGATED_LIGHT, (left-1, 15, 47, 1))
    wall.fill(CORRUGATED_DARK, (0, 24, width, 1))
    # Fire exit, its lamp, and the louvres at court level.
    door = width//2-5
    wall.fill(FRAME, (door, 31, 10, 13))
    for x in (door+1, door+5):
        wall.fill(STEEL_LIGHT, (x, 32, 4, 12))
        wall.fill(GLASS, (x+1, 33, 2, 4))
    wall.fill("#e8d79a", (door+4, 28, 2, 1))
    for x in (8, width-22):
        _window(wall, (x, 33, 14, 8))
        wall.fill(FRAME, (x+6, 33, 1, 8))
    wall.fill(CONCRETE, (0, HALL-4, width, 4))
    wall.fill(FRAME, (door, HALL-4, 10, 3))
    wall.fill(CONCRETE_DARK, (0, HALL-1, width, 1))
    return shade(wall, .84)


class _Gymnasium:
    def __init__(self, shape, ring, mask):
        self.canvas = PlanCanvas(shape, ring, headroom=BLOCK+28)
        self.rng = Random(seed_for((shape.id, "alumni-gymnasium")))
        self.front, self.depth = self.canvas.width, self.canvas.length
        # Every footprint pixel belongs to exactly one roof.
        self.block = self.zone(mask, (-3, -3), (JOINT, CORE))
        self.court = self.zone(mask, (-3, CORE), (COURT_END, self.depth+3))
        self.core = self.zone(mask, (COURT_END, CORE), (JOINT, self.depth+3))
        self.court.erase(self.block, (0, 0))
        for taken in (self.block, self.court):
            self.core.erase(taken, (0, 0))
        self.hall = mask.copy()
        for taken in (self.block, self.court, self.core):
            self.hall.erase(taken, (0, 0))

    def zone(self, mask, near, far):
        c = self.canvas
        surface = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(surface, "#ffffff", [
            c.at(x, d)-c.offset for x, d in (near, (far[0], near[1]), far, (near[0], far[1]))])
        return mask.overlap_mask(pygame.mask.from_surface(surface), (0, 0))

    def build(self):
        self.ground()
        self.entrance_block()
        self.brown_corner()
        self.hall_walls()
        self.hall_roof()
        self.figs()
        return self.canvas.props

    def box(self, x, d, w, h, z, rise, top, side):
        """A small roof fixture: its lit top and its two visible sides."""
        c = self.canvas
        c.face(side, (x, d, z), (x+w, d, z), (x+w, d, z+rise), (x, d, z+rise))
        c.face(tone(side, .82), (x+w, d, z), (x+w, d+h, z), (x+w, d+h, z+rise), (x+w, d, z+rise))
        c.face(top, (x, d, z+rise), (x+w, d, z+rise), (x+w, d+h, z+rise), (x, d+h, z+rise))

    def ground(self):
        """Striped entrance paving by the corner, and the fig bed by the hall."""
        c, rng = self.canvas, self.rng
        for i, d in enumerate(range(-15, 0, 3)):
            for j, x in enumerate(range(1-(i % 2)*3, 34, 7)):
                near, far = max(1, x), min(34, x+7)
                c.face(tone(PAVERS[(i*2+j*3) % 4], rng.uniform(.96, 1.04)),
                       (near, d), (far, d), (far, d+3), (near, d+3))
        c.line(CONCRETE, (1, -15), (34, -15))
        c.line(CONCRETE, (34, -15), (34, 0))
        c.flush_object(0, 0, "building-ground")
        c.face("#6f6149", (JOINT+3, -7), (self.front-3, -7), (self.front-3, 0), (JOINT+3, 0))
        for _ in range(420):
            c.ink.set_at(c.point(rng.uniform(JOINT+4, self.front-4), rng.uniform(-6.5, -.5)),
                         pygame.Color(rng.choice(("#5d5140", "#85765a", "#6f7c43", "#8f9350"))))
        c.line("#b5b2a8", (JOINT+3, -7), (self.front-3, -7))
        c.flush_object(JOINT+3, 0, "building-ground")

    # -- Entrance block ------------------------------------------------------

    def entrance_block(self):
        c = self.canvas
        self.light_court()
        self.stair_core()
        start, end = (0, 0), (JOINT, 0)
        c.sheet(_block_east(c.span(start, end)), start, end, BLOCK)
        start, end = (JOINT, 0), (JOINT, CORE)
        c.sheet(_above_hall(c.span(start, end), BLOCK-HALL), start, end, BLOCK)
        c.erase(self.block, BLOCK)
        self.lettering()
        c.flush_wall((0, 0), (JOINT, 0), (JOINT, CORE))
        self.block_roof()

    def lettering(self):
        """校友體育館 and the round windows, upright on the stepping wall.

        Shearing them with the boards would make the strokes unreadable.
        """
        c, columns = self.canvas, self.canvas.span((0, 0), (JOINT, 0))

        def at(column, z):
            return c.point(column*JOINT/columns, 0, z)

        left = (columns-len(SIGN)*9+1)//2
        for i, glyph in enumerate(SIGN):
            u, v = at(left+9*i+4, BLOCK-9)
            for y, row in enumerate(glyph):
                for x, bit in enumerate(row):
                    if bit == "#":
                        c.ink.set_at((u-4+x, v+y), pygame.Color(LETTER))
        for column, z in ((21, 37), (48, 27)):
            u, v = at(column, z)
            c.ink.fill(WHITE_ROOF, (u-1, v-2, 2, 4))
            c.ink.fill(WHITE_ROOF, (u-2, v-1, 4, 2))
            c.ink.fill(GLASS, (u-1, v-1, 2, 2))

    def light_court(self):
        """Open court behind the louvred south-west corner."""
        c, z = self.canvas, COURT
        c.stamp(self.court, z, SIDING)
        c.face("#3e4347", (3, CORE+4, z), (COURT_END-3, CORE+4, z),
               (COURT_END-3, self.depth-4, z), (3, self.depth-4, z))
        c.clip(self.court, z)
        c.stamp(rim(self.court, 0, 1), z, COPING)
        c.flush_roof(z)

    def stair_core(self):
        c, z = self.canvas, STAIR
        start, end = (JOINT, CORE), (JOINT, self.depth)
        c.sheet(_above_hall(c.span(start, end), STAIR-HALL), start, end, STAIR)
        c.erase(self.core, STAIR)
        c.flush_wall(start, end)
        c.stamp(self.core, z, WHITE_ROOF)
        for d in range(CORE+8, round(self.depth), 8):
            c.line("#dad5cb", (COURT_END, d, z), (JOINT, d, z))
        # Drain between the two white roofs, and an access hatch.
        c.face("#77706c", (54, CORE, z), (58, CORE, z), (58, self.depth, z), (54, self.depth, z))
        self.box(42, 90, 7, 5, z, 3, "#b9b8b3", "#8f8f8c")
        c.clip(self.core, z)
        c.stamp(rim(self.core, 1, 2), z, "#bdb8b0")
        c.stamp(rim(self.core, 0, 1), z, COPING)
        c.flush_roof(z)

    def block_roof(self):
        """Weathered deck, three rows of solar panels, ducts and an aerial."""
        c, rng, z = self.canvas, self.rng, BLOCK
        c.stamp(self.block, z, DECK)
        for x in range(8, JOINT, 12):
            c.line(tone(DECK, .93), (x, 0, z), (x, CORE, z))
        for d in range(12, CORE, 16):
            c.line(tone(DECK, .95), (0, d, z), (JOINT, d, z))
        for _ in range(260):
            c.ink.fill(tone(DECK, rng.choice((.88, .94, 1.07, 1.13))),
                       (*c.point(rng.uniform(3, JOINT-3), rng.uniform(3, CORE-3), z), rng.choice((1, 2)), 1))
        for x in (19, 35, 51):
            c.face("#5b5a57", (x-1, 6, z), (x+11, 6, z), (x+11, 61, z), (x-1, 61, z))
            for low, high in ((7, 32), (35, 60)):
                # Racks tilt south, so the far edge of each row is the low one.
                c.face(SOLAR, (x, low, z+1), (x+9, low, z+4), (x+9, high, z+4), (x, high, z+1))
                for d in range(low, high+1, 5):
                    c.line(SOLAR_GRID, (x, d, z+1), (x+9, d, z+4))
                c.line(SOLAR_LIGHT, (x+4, low, z+2), (x+4, high, z+2))
                c.line(SOLAR_GRID, (x+9, low, z+4), (x+9, high, z+4))
        for d in (63, 69):
            self.box(65, d, 10, 3, z, 5, "#f4efe6", "#b4aea6")
        c.clip(self.block, z)
        c.stamp(rim(self.block, 1, 3), z, "#6b6a6b")
        c.stamp(rim(self.block, 0, 1), z, COPING)
        c.flush_roof(z)
        u, v = c.point(75, 8, z)
        c.ink.fill("#767b82", (u, v-19, 1, 19))
        c.ink.fill("#b9bec4", (u, v-19, 1, 5))
        c.ink.fill("#5a5f66", (u-1, v-1, 3, 2))
        c.flush_object(JOINT, 0)

    def brown_corner(self):
        """Louvred terrace of the entrance box on its round column."""
        c = self.canvas
        path = (0, -WRAP_OUT), (WRAP, -WRAP_OUT), (WRAP, 0)
        u, v = c.point(4, -5)
        c.ink.fill("#847c76", (u-1, v-WRAP_FOOT, 4, WRAP_FOOT))
        c.ink.fill("#b7aca2", (u, v-WRAP_FOOT, 1, WRAP_FOOT))
        c.ink.fill(CONCRETE, (u-2, v-1, 6, 2))
        # Ledge behind the sill, then the recessed louvres above it.
        c.face(BROWN_LIGHT, (0, -WRAP_OUT, WRAP_SILL), (WRAP, -WRAP_OUT, WRAP_SILL),
               (WRAP, 0, WRAP_SILL), (0, 0, WRAP_SILL))
        for start, end, dim in (((0, -5), (WRAP, -5), 1), ((WRAP, -5), (WRAP, 0), .82)):
            screen = pygame.Surface((c.span(start, end), WRAP_LOUVRE-WRAP_SILL), pygame.SRCALPHA)
            screen.fill(LOUVRE)
            for y in range(1, screen.get_height(), 3):
                screen.fill(LOUVRE_SLAT, (0, y, screen.get_width(), 1))
            screen.fill(BROWN_LIGHT, (0, 0, 1, screen.get_height()))
            c.sheet(shade(screen, dim), start, end, WRAP_LOUVRE)
        for top, bottom in ((WRAP_SILL, WRAP_FOOT), (WRAP_TOP, WRAP_LOUVRE)):
            for start, end, dim in ((path[0], path[1], 1), (path[1], path[2], .82)):
                band = pygame.Surface((c.span(start, end), top-bottom), pygame.SRCALPHA)
                _boards(band, BROWN, BROWN_GROOVE, band.get_rect(), 3)
                if dim == 1:
                    # The bands turn the corner in a smooth curve.
                    band.fill(BROWN_LIGHT, (1, 0, 2, band.get_height()))
                c.sheet(shade(band, dim), start, end, top)
        c.face(tone(BROWN_LIGHT, 1.12), (0, -WRAP_OUT, WRAP_TOP), (WRAP, -WRAP_OUT, WRAP_TOP),
               (WRAP, 0, WRAP_TOP), (0, 0, WRAP_TOP))
        c.line(COPING, (0, -WRAP_OUT, WRAP_TOP), (WRAP, -WRAP_OUT, WRAP_TOP))
        c.line(COPING, (WRAP, -WRAP_OUT, WRAP_TOP), (WRAP, 0, WRAP_TOP))
        c.erase(self.block, BLOCK)
        c.flush_wall(*path)

    # -- Badminton hall ------------------------------------------------------

    def hall_walls(self):
        c = self.canvas
        start, end = (JOINT, 0), (self.front, 0)
        c.sheet(_hall_east(c.span(start, end), self.rng), start, end, HALL)
        start, end = end, (self.front, self.depth)
        c.sheet(_hall_north(c.span(start, end)), start, end, HALL)
        c.erase(self.hall, HALL)
        c.flush_wall((JOINT, 0), (self.front, 0), (self.front, self.depth))

    def hall_roof(self):
        c, z = self.canvas, HALL
        c.stamp(self.hall, z, ROOF)
        c.face(ROOF_SHADE, (JOINT, SPINE, z), (self.front, SPINE, z),
               (self.front, self.depth, z), (JOINT, self.depth, z))
        c.face(tone(RIDGE_WALK, .96), (JOINT, SPINE-2, z), (self.front, SPINE-2, z),
               (self.front, SPINE+2, z), (JOINT, SPINE+2, z))
        # The entrance block shades the first sheets of the hall roof.
        c.face(tone(ROOF, .84), (JOINT, 0, z), (JOINT+7, 0, z), (JOINT+7, SPINE, z), (JOINT, SPINE, z))
        c.face(tone(ROOF_SHADE, .84), (JOINT, SPINE, z), (JOINT+7, SPINE, z),
               (JOINT+7, self.depth, z), (JOINT, self.depth, z))
        for index in reversed(range(LIGHTS)):
            self.north_light(FIRST_LIGHT-PITCH*index)
        # White box gutters run the full length of both long sides.
        for near, far in ((-3, 3), (self.depth-3, self.depth+3)):
            c.face(GUTTER, (JOINT, near, z), (self.front, near, z), (self.front, far, z), (JOINT, far, z))
        for d in (4, self.depth-4):
            c.line("#8d8180", (JOINT, d, z), (self.front, d, z))
        c.line("#d8d2cf", (self.front-1, 0, z), (self.front-1, self.depth, z))
        c.clip(self.hall, z)
        c.flush_roof(z)

    def north_light(self, crest):
        """One chevron: two tilted sheets with solar panels, then its glazing."""
        c, z = self.canvas, HALL
        south = crest-PITCH
        for gutter, color in ((self.depth-3, ROOF_SHADE), (3, ROOF)):
            def at(u, v):
                """u climbs from the valley to the crest; v runs to the gutter."""
                d = SPINE+(gutter-SPINE)*v
                return south+PITCH*u-SWEEP*v, d, z+RIDGE*u*(1-v)

            def sheet(color, u0, u1, v0, v1):
                c.face(color, at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1))

            sheet(color, 0, 1, 0, 1)
            sheet(tone(color, 1.07), .55, 1, 0, 1)
            for v in (.2, .4, .6, .8):
                c.line(tone(color, .95), at(0, v), at(1, v))
            c.line(tone(color, .86), at(0, 0), at(0, 1))
            self.solar(at, sheet)
            # Vertical glazing under the crest faces north, towards the camera.
            foot = [(crest-SWEEP*v, SPINE+(gutter-SPINE)*v, z) for v in (0, 1)]
            c.face(SKYLIGHT, foot[0], at(1, 0), foot[1])
            for v in (.12, .24, .36, .48, .6, .72):
                x, d, top = at(1, v)
                c.line(SKYLIGHT_SKY, (x, d, z+1), (x, d, max(z+1, top-2)))
            c.line(GUTTER, at(1, 0), at(1, 1))
        # Catwalk over the crest, ending in a white framed gable.
        c.face(RIDGE_WALK, (south, SPINE-3, z), (crest, SPINE-3, z+RIDGE),
               (crest, SPINE+3, z+RIDGE), (south, SPINE+3, z))
        c.line(tone(RIDGE_WALK, .86), (south, SPINE, z), (crest, SPINE, z+RIDGE))
        c.face("#f6f1eb", (crest, SPINE-3, z), (crest, SPINE+3, z),
               (crest, SPINE+3, z+RIDGE), (crest, SPINE-3, z+RIDGE))
        c.line(SKYLIGHT, (crest, SPINE-1, z+1), (crest, SPINE-1, z+RIDGE-2))
        c.line(SKYLIGHT, (crest, SPINE+1.5, z+1), (crest, SPINE+1.5, z+RIDGE-2))

    def solar(self, at, sheet):
        """Stepped panel groups fitted to the triangular sheets."""
        c = self.canvas
        for u0, u1, v0, v1, cells in ((.80, .93, .09, .40, 3), (.52, .76, .09, .66, 5),
                                      (.55, .72, .66, .82, 1), (.40, .52, .28, .60, 3)):
            sheet(tone(ROOF, .72), u0-.04, u1, v0, v1)
            sheet(SOLAR, u0, u1, v0, v1)
            if u1-u0 > .2:
                sheet(SOLAR_LIGHT, u0+.14, u1, v0, v1)
                c.line(SOLAR_GRID, at((u0+u1)/2, v0), at((u0+u1)/2, v1))
            for i in range(cells+1):
                v = v0+(v1-v0)*i/cells
                c.line(SOLAR_GRID, at(u0, v), at(u1, v))

    def figs(self):
        """The eighteen golden figs the architects kept beside the hall."""
        c, rng = self.canvas, self.rng
        step = (self.front-JOINT-16)/18
        for i in range(18):
            x = JOINT+8+step*(i+.5)
            u, v = c.point(x, -4)
            c.ink.fill("#6f5a41", (u-1, v-4, 2, 5))
            tall, wide = rng.randint(8, 12), rng.choice((5, 5, 6))
            for row in range(tall):
                half = round(wide*(1-((row-tall*.42)/(tall*.62))**2)**.5) if row else 3
                c.ink.fill(LEAVES[min(3, row*4//tall)], (u-half, v-3-row, 2*half, 1))
            for _ in range(30):
                row = rng.randrange(tall)
                c.ink.fill(LEAVES[max(0, min(4, row*5//tall+rng.randint(-1, 1)))],
                           (u+rng.randint(-wide, wide-2), v-3-row, rng.choice((1, 2)), 1))
            c.flush_object(x, -4)
