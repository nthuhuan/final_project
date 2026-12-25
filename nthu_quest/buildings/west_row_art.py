"""The two-storey rows of the west yard: 西院宿舍1-16 and 西院宿舍26-32.

References:
- Google Street View, 2017: the road north of Nos. 1-4 (24.79804 N, 120.99019 E),
  the yard between Nos. 9-12 and 5-8 (24.79759 N, 120.98998 E), the turning circle
  with the end of Nos. 13-16 (24.79734 N, 120.99016 E), and for Nos. 26-32 the lane
  at 24.79746 N, 120.99073 E and the road at 24.79778 N, 120.99033 E.
- The NLSC orthophotos (wmts.nlsc.gov.tw, PHOTO2 marked 2024, and PHOTO2019) for
  the roofs, which trees partly hide.

Nos. 1-16 are four rows of white stucco and red brick below dark eaves, with
flower-pattern grilles; each row's roof was last repaired in a different colour.
Nos. 26-32 are two rows of bare cement with narrow fins between the windows and
a lean-to of corrugated iron along the foot. map.svg turns the campus so that
real north faces the lower right, so the blank east ends show on the left. No
photograph shows the lawn side of Nos. 25-28; it follows the row beside it.
"""
from ..block_art import assemble, tiles
from ..plan_canvas import tone
from ..yard_art import RIM, YardHouse, bars, cooler, pipe, plaster, streaks, window


# Traced corners of each row from its own top-left corner, in building_art._rings pixels.
ROW_13 = (75.5, 1.8), (.5, 65.2), (22.0, 91.5), (99.0, 28.0)
ROW_9 = (
    (95.0, .8), (85.0, 12.0), (80.8, 7.2), (1.8, 72.5), (26.0, 99.5), (102.8, 34.0), (99.5, 29.2), (111.8, 18.5),
)
ROW_5 = (133.0, .2), (87.0, 28.8), (0, 102.8), (22.2, 126.5), (107.8, 53.0), (141.2, 35.0)
ROW_1 = (
    (86.8, 1.0), (1.0, 74.2), (23.2, 101.0), (72.5, 59.2), (78.0, 65.2), (91.5, 54.8), (86.2, 48.2), (111.0, 27.5),
)
ROW_29 = (100.0, 1.4), (79.9, 17.3), (73.2, 9.1), (.3, 68.6), (29.0, 103.2), (121.3, 26.1)
ROW_25 = (
    (97.3, .5), (.8, 83.3), (13.2, 98.1), (29.1, 94.6), (34.7, 100.6), (60.9, 79.0), (55.2, 72.7), (61.6, 67.0),
    (57.0, 61.4), (65.8, 53.9), (70.1, 58.2), (75.4, 52.9), (81.1, 58.5), (109.0, 37.7), (102.3, 30.2), (109.0, 16.1),
)

STOREY = 11
EAVES = 3
TOP = 2*STOREY+EAVES

STUCCO = ("#e3e2dc", "#dddcd6", "#ecebe6", "#cbc9c1")
STUCCO_MARK = "#c3c2ba"
BRICK = ("#a5523d", "#964835", "#b5634c", "#8b4331")
EAVE = "#39433d"
EAVE_LIGHT = "#55625a"
SOFFIT = "#bdbbb2"
FOOT = "#8e8b82"
FRAME = "#4b4640"
GRILLE = "#d6d3c4"
DOOR = "#5c6468"
OLIVE = "#7d7a55"
PORCH = "#d9d6cb"

CEMENT = ("#97968f", "#8f8e87", "#a4a39b", "#807f79")
CEMENT_FIN = "#b1b0a8"
CEMENT_COPING = "#bbb9b0"
CEMENT_FOOT = "#6c6b65"
IRON = "#d5d6d1"
IRON_RIB = "#b0b2ae"
RUST = "#a8694a"
SHADE = "#3f4240"

CREAM = "#e6dfcf"
CREAM_FLECKS = ("#efe9db", "#d9d1bf", "#cfc3ad")
CREAM_WORN = ("#c39f82", "#b5907a", "#cdb79c")
BLUE_GREY = "#a3abb0"
BLUE_GREY_FLECKS = ("#adb5b9", "#979fa5", "#8b9398")
SLATE = "#77746f"
SLATE_FLECKS = ("#827f79", "#6c6965", "#8b877f", "#615f5c")
PATCHY = "#a9aba7"
PATCHY_FLECKS = ("#b8bab5", "#9a9d9a", "#8a8e8c")
DARK_PATCH = ("#5c6263", "#6a7071", "#727878")
MOSS = ("#6f7d4c", "#5f6f43", "#86905a")


def west_row_props(shape, rings, mask):
    """Draw 西院宿舍1-16 or 西院宿舍26-32; [] if a row's outline has changed."""
    return assemble(shape, ((ROW_13, _Row13), (ROW_9, _Row9), (ROW_5, _Row5), (ROW_1, _Row1),
                            (ROW_29, _Row29), (ROW_25, _Row25)))


# -- Elevations -------------------------------------------------------------

def _eaves(wall):
    width = wall.get_width()
    wall.fill(EAVE_LIGHT, (0, 0, width, 1))
    wall.fill(EAVE, (0, 1, width, 1))
    wall.fill(SOFFIT, (0, 2, width, 1))


def _homes(width, rng):
    """White stucco and brick by turns, each home with a grille and a door."""
    wall = plaster(width, TOP, rng, STUCCO, EAVE, FOOT, 40, 7)
    upper, lower = EAVES+2, EAVES+STOREY+1
    count = max(1, round(width/27))
    for k in range(count):
        x, end = round(k*width/count), round((k+1)*width/count)
        brick = x+9, end-x-9                                    # The rest of the home is stucco.
        wall.blit(tiles(brick[1], TOP-EAVES, rng, BRICK, 5), (brick[0], EAVES))
        window(wall, x+1, upper, 7, 6, rng, FRAME, STUCCO[2])
        window(wall, x+1, lower, 7, 6, rng, FRAME, STUCCO[2])
        bars(wall, x+1, lower, 7, 6, GRILLE)
        if rng.random() < .7:
            cooler(wall, x+4, upper+6)
        middle = brick[0]+brick[1]//2                           # A white strip with the door in it.
        wall.fill(STUCCO[1], (middle-2, EAVES, 5, TOP-EAVES-1))
        window(wall, middle-2, upper, 5, 5, rng, FRAME)
        wall.fill(DOOR, (middle-1, TOP-9, 3, 8))
        wall.fill(tone(DOOR, 1.3), (middle-1, TOP-9, 3, 1))
        wall.fill(EAVE, (middle-3, TOP-11, 7, 1))
        for y in (upper, lower):                                # Narrow windows in the brick.
            for left in (brick[0]+1, end-4):
                if middle-3 > left+2 or left > middle+2:
                    window(wall, left, y, 3, 5, rng, FRAME, BRICK[2])
    wall.fill(tone(STUCCO[3], .9), (0, EAVES+STOREY-1, width, 1))
    _eaves(wall)
    return wall


def _end(patch):
    """The blank stucco end of a row, with a pipe and one small window."""
    def texture(width, rng):
        wall = plaster(width, TOP, rng, STUCCO, EAVE, FOOT, 40, 9)
        streaks(wall, 0, EAVES+STOREY, width, 6, rng, STUCCO_MARK)
        if patch and width > 12:                                # Fresh render in another colour.
            wall.fill(OLIVE, (width//3, TOP-12, 7, 11))
        if width > 12:
            window(wall, width//4, EAVES+2, 5, 5, rng, FRAME, STUCCO[2])
            pipe(wall, width-4, "#c9c9c4", EAVES)
        _eaves(wall)
        return wall
    return texture


def _porch(width, rng):
    """The entrance built out from Nos. 1-4."""
    wall = plaster(width, TOP, rng, STUCCO, EAVE, FOOT, 40, 5)
    if width > 9:
        wall.fill(PORCH, (1, TOP-13, width-2, 2))
        wall.fill(DOOR, (width//2-2, TOP-10, 5, 9))
        wall.fill(tone(DOOR, 1.35), (width//2, TOP-9, 1, 8))
        window(wall, 2, EAVES+2, width-4, 5, rng, FRAME, STUCCO[2])
    _eaves(wall)
    return wall


def _cement_front(iron):
    """Windows between cement fins, over a lean-to where ``iron`` is set."""
    def texture(width, rng):
        wall = plaster(width, TOP, rng, CEMENT, CEMENT_COPING, CEMENT_FOOT)
        count = max(1, width//13)
        for k in range(count):
            x, end = round(k*width/count), round((k+1)*width/count)
            wall.fill(CEMENT[3], (x, 1, 1, TOP-2))
            wall.fill(CEMENT_FIN, (x+1, 1, 1, TOP-2))
            if end-x < 9:
                continue
            window(wall, x+3, 4, end-x-4, 6, rng, FRAME, CEMENT_FIN)
            if k % 3 == 1:
                cooler(wall, end-5, 7)
            window(wall, x+3, TOP-9, end-x-4, 6, rng, FRAME, CEMENT_FIN)
            bars(wall, x+3, TOP-9, end-x-4, 6, GRILLE, 3)
        if iron and width > 40:
            left, right = 3, width*3//4
            wall.fill(SHADE, (left, TOP-9, right-left, 8))
            for x in range(left+2, right-2, 7):                 # Screens and posts under the roof.
                wall.fill(CEMENT[1], (x, TOP-7, 3, 6))
                wall.fill(IRON_RIB, (x+4, TOP-9, 1, 8))
            for x in range(left, right):
                rusty = (x-left) % 34 > 24
                color = RUST if rusty else IRON
                wall.fill(color if x % 3 else tone(color, .84), (x, TOP-13, 1, 4))
            wall.fill(tone(IRON, .7), (left, TOP-9, right-left, 1))
        return wall
    return texture


def _cement_end(width, rng):
    wall = plaster(width, TOP, rng, CEMENT, CEMENT_COPING, CEMENT_FOOT, 10, 12)
    if width > 12:
        window(wall, width-9, 5, 5, 5, rng, FRAME, CEMENT_FIN)
        cooler(wall, width-9, 11)
        pipe(wall, 3, "#b9b8b0")
    return wall


# -- The rows ---------------------------------------------------------------

class _Row(YardHouse):
    TOP = TOP
    SEAL = STUCCO[1]
    OLIVE_PATCH = False

    def wall(self, index, a, b):
        if (b-a).normalize().y > .3:
            return _end(self.OLIVE_PATCH)
        return _homes if b.x-a.x > 20 else _porch

    def coat(self, color, flecks, share=10):
        self.canvas.stamp(self.mask, self.TOP, color)
        self.scatter(self.mask, self.TOP, flecks, share)

    def litter(self, x, y, spread, count):
        """Moss and fallen leaves below the trees."""
        self.wear(x, y, spread, count, MOSS)


class _Row13(_Row):
    OUTLINE = ROW_13

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_13[2], ROW_13[3], 36)

    def build(self):
        self.coat(PATCHY, PATCHY_FLECKS, 7)
        for x, y, spread, count in ((58, 34, 9, 40), (78, 20, 6, 22), (34, 56, 6, 18)):
            self.wear(x, y, spread, count, DARK_PATCH)
        for k in range(1, 8):                                   # Seams of the roofing sheets.
            x = self.width*k/8
            self.canvas.line(PATCHY_FLECKS[1], (x, 0, self.TOP), (x, 34, self.TOP))
        return self.finish(PATCHY_FLECKS[0], DARK_PATCH[1])


class _Row9(_Row):
    OUTLINE = ROW_9
    OLIVE_PATCH = True

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_9[4], ROW_9[5], 40)

    def build(self):
        self.head(46, 60, 7, 5, 3, "#a9a79e", "#c9c6bb")
        self.coat(SLATE, SLATE_FLECKS, 8)
        self.wear(24, 80, 7, 26, CREAM_WORN)
        self.quad(CREAM, ROW_9[3], (6, 77), (84, 12), ROW_9[2])     # New coating along the far parapet.
        self.litter(70, 50, 6, 26)
        return self.finish("#b9b4a8", SLATE_FLECKS[3])


class _Row5(_Row):
    OUTLINE = ROW_5

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_5[3], ROW_5[4], 44)

    def build(self):
        self.tank(50, 92, 3, 4)
        self.coat(BLUE_GREY, BLUE_GREY_FLECKS, 8)
        self.wear(76, 60, 7, 22, DARK_PATCH)
        self.litter(108, 32, 9, 60)
        self.litter(16, 108, 5, 22)
        return self.finish("#c5cacc", "#7e868b")


class _Row1(_Row):
    OUTLINE = ROW_1

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_1[2], ROW_1[7], 40)

    def build(self):
        self.coat(CREAM, CREAM_FLECKS, 9)
        for x, y, spread, count in ((52, 52, 5, 18), (80, 26, 5, 16), (30, 74, 5, 20)):
            self.wear(x, y, spread, count, CREAM_WORN)
        self.litter(12, 84, 5, 24)
        return self.finish(RIM, "#b9ae98")


class _CementRow(_Row):
    SEAL = CEMENT[1]
    LEAN_TO = True

    def wall(self, index, a, b):
        steep = (b-a).normalize().y > .3
        return _cement_end if steep else _cement_front(self.LEAN_TO)


class _Row29(_CementRow):
    OUTLINE = ROW_29

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_29[4], ROW_29[5], 48)

    def build(self):
        self.head(52, 40, 9, 6, 4, "#8f8e87", "#a9a79e")
        self.tank(80, 34, 3, 4)
        self.coat(BLUE_GREY, BLUE_GREY_FLECKS, 8)
        self.patch(((-4, 72), (30, 44), (62, 84), (28, 112)), CREAM, CREAM_FLECKS)
        self.wear(24, 72, 6, 24, CREAM_WORN)
        self.kerb((30, 44), (58, 80))
        self.litter(94, 26, 9, 60)
        self.litter(62, 60, 7, 26)
        return self.finish("#c9c7bd", "#7f7e78")


class _Row25(_CementRow):
    OUTLINE = ROW_25
    LEAN_TO = False

    def __init__(self, shape, mask):
        super().__init__(shape, mask, ROW_25[4], ROW_25[13], 50)

    def build(self):
        self.head(64, 36, 8, 5, 4, "#8f8e87", "#a9a79e")
        self.tank(30, 72, 3, 4)
        self.coat(SLATE, SLATE_FLECKS, 7)
        for x, y, spread, count in ((86, 28, 10, 70), (48, 58, 9, 50), (20, 86, 6, 26)):
            self.litter(x, y, spread, count)
        self.kerb((50, 41), (64, 58), "#a9a79e", "#5a5955")
        return self.finish("#b5b3aa", "#65645f")
