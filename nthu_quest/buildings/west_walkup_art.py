"""The cement walk-ups of the west yard: 西院宿舍51-57 and 西院宿舍52-58.

References:
- Google Street View, 2017, from the lane between the two buildings: 24.79744 N,
  120.99092 E, 24.79741 N, 120.99123 E and 24.79739 N, 120.99141 E.
- A visitor's photo sphere on Google Maps from 2026, taken on 西院路 at about
  24.79760 N, 120.99147 E, for the side of Nos. 51-57 that looks on the road.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roofs.

Each building is a pair of blocks, and each block is two flats a floor beside a
recessed stair. Three storeys of grey cement turn their corners in a curve that
carries deep balconies, some of them glazed in. The other windows are punched,
with a black louvre below each cooler. The stairs end in a small dark roof with
steel tanks, between two roofs that were last coated at different times.

map.svg turns the campus so that real north faces the lower right and real east
the lower left, so the balconies show on the north walls.
"""
import pygame

from ..block_art import assemble
from ..plan_canvas import tone
from ..yard_art import VOID, YardHouse, bars, cooler, pipe, plaster, streaks, window


# Traced corners of each block from its own top-left corner, in building_art._rings pixels.
BLOCK_52 = (
    (60.1, .9), (37.5, 16.8), (39.9, 28.8), (.3, 56.4), (30.7, 97.4), (71.4, 69.1), (67.2, 61.3), (78.1, 54.3),
    (93.7, 71.2), (131.9, 41.5), (102.2, 3.0), (76.0, 20.7),
)
BLOCK_56 = (
    (60.5, .1), (37.9, 16.0), (40.3, 28.0), (.8, 55.6), (31.2, 96.6), (71.8, 68.3), (67.6, 60.5), (78.5, 53.4),
    (94.1, 70.4), (132.3, 40.7), (102.6, 2.2), (76.4, 19.9),
)
BLOCK_51 = (
    (82.0, 1.5), (42.2, 33.8), (55.5, 49.0), (47.8, 55.2), (38.2, 53.5), (.5, 83.0), (29.0, 120.0), (67.5, 91.2),
    (73.0, 97.0), (96.5, 79.8), (82.8, 63.0), (110.5, 39.0),
)
BLOCK_55 = (
    (101.7, 1.4), (63.5, 30.2), (62.7, 39.8), (54.7, 45.7), (43.3, 29.0), (1.9, 59.0), (30.8, 96.2), (61.1, 75.7),
    (73.7, 93.3), (96.5, 75.0), (92.4, 68.2), (130.1, 38.5),
)

STOREY = 13
PARAPET = 4
TOP = 3*STOREY+PARAPET

CEMENT = ("#a09f9b", "#989793", "#adaca7", "#8a8985")
BLUE = ("#949ba6", "#8c939e", "#a0a7b1", "#7e8590")           # The curved corners were painted cooler.
COPING = "#c2c0b8"
FOOT = "#6f6e69"
FRAME = "#3f4240"
WHITE_FRAME = "#dcdcd4"
SILL = "#bdbbb3"
LOUVRE = "#2e3133"
LOUVRE_SLAT = "#53585a"
GRILLE = "#8d8c85"
LIP = "#c6c4bc"
DOOR = "#c9b88e"
PLATE = "#b13a31"

WHITE = "#e9e5dc"
WHITE_FLECKS = ("#f3f0e8", "#dcd6ca", "#d3c8b9")
WORN = ("#c9b7a4", "#b9a696", "#a8a097")
GREY = "#a7b0b7"
GREY_FLECKS = ("#b2babf", "#99a2a9", "#8c959c")
SLATE = "#585c62"
SLATE_FLECKS = ("#62666c", "#4e5258", "#6c6f73")
STAIR = "#77777a"
STAIR_FLECKS = ("#818184", "#6b6b6e", "#8b8985")
HATCH = "#efe9da"
HATCH_SIDE = "#b8b2a4"


def west_walkup_props(shape, rings, mask):
    """Draw 西院宿舍51-57 or 西院宿舍52-58; [] if a block's outline has changed."""
    return assemble(shape, ((BLOCK_52, _Block52), (BLOCK_56, _Block56), (BLOCK_51, _Block51), (BLOCK_55, _Block55)))


# -- Elevations -------------------------------------------------------------

def _row(floor):
    """The top row of the windows on a floor, counted from the ground."""
    return TOP-(floor+1)*STOREY+3


def _curve(wall, x, w, left):
    """Paint and shade the last columns of a wall as a rounded corner."""
    height = wall.get_height()
    for k in range(w):
        turn = (w-1-k if left else k)/w                         # 0 on the flat wall, 1 round the corner.
        light = 1.04-.34*turn if not left else .80+.24*(1-turn)
        value = tuple(min(255, round(255*light)) for _ in range(3))
        column = pygame.Rect(x+k, 1, 1, height-3)
        wall.fill((*value, 255), column, special_flags=pygame.BLEND_RGBA_MULT)


def _balcony(wall, x, w, floor, rng, glazed):
    """An opening in the curved corner behind a solid parapet, or its glazing."""
    y = _row(floor)-1
    if glazed:
        window(wall, x, y, w, 7, rng, WHITE_FRAME, SILL)
        return
    wall.fill(VOID, (x, y, w, 5))
    wall.fill(tone(VOID, 1.5), (x+1, y+2, w-2, 2))
    window(wall, x+w//2-1, y+1, max(4, w//2), 4, rng, FRAME)
    wall.fill(tone(CEMENT[3], .8), (x, y, w, 1))
    wall.fill(LIP, (x, y+5, w, 1))
    streaks(wall, x, y+6, w, 4, rng)
    if rng.random() < .4:                                       # Pots along the parapet.
        for k in range(1, w-1, 2):
            wall.fill(rng.choice(("#5b8145", "#7a9c52", "#46683a")), (x+k, y+4, 1, 1))


def _front(curved, glazed=()):
    """The long wall of a flat; ``curved`` names the end that turns the corner."""
    def texture(width, rng):
        wall = plaster(width, TOP, rng, CEMENT, COPING, FOOT, 11)
        bay = min(14, width//2)
        left = curved == "left"
        start = 0 if left else width-bay
        wall.blit(plaster(bay, TOP, rng, BLUE, COPING, FOOT, 11), (start, 0))
        for floor in range(3):
            y = _row(floor)
            if floor:
                _balcony(wall, start+2, bay-3, floor, rng, floor in glazed)
            else:                                               # The ground floor is glazed and barred.
                window(wall, start+2, y, bay-3, 6, rng, FRAME, SILL)
                bars(wall, start+2, y, bay-3, 6, GRILLE, 2)
            x, end = (bay+1, width-1) if left else (2, start-1)
            while end-x >= 5:
                w = min(6, end-x)
                window(wall, x, y, w, 6, rng, FRAME, SILL)
                if not floor:
                    bars(wall, x, y, w, 6, GRILLE, 2)
                x += w+2
                if end-x >= 5:                                  # A cooler over its louvred box.
                    cooler(wall, x, y)
                    wall.fill(LOUVRE, (x, y+3, 4, 4))
                    wall.fill(LOUVRE_SLAT, (x, y+4, 4, 1))
                    wall.fill(LOUVRE_SLAT, (x, y+6, 4, 1))
                    x += 6
            wall.fill(tone(CEMENT[3], .95), (0, TOP-(floor+1)*STOREY, width, 1))
        _curve(wall, start, bay, left)
        return wall
    return texture


def _end(width, rng):
    """A nearly blank end wall with old rain marks."""
    wall = plaster(width, TOP, rng, CEMENT, COPING, FOOT, 11, 20)
    for floor in range(3):
        wall.fill(tone(CEMENT[3], .97), (0, TOP-(floor+1)*STOREY, width, 1))
        if width > 18:
            window(wall, width*3//5, _row(floor)+1, 4, 5, rng, FRAME, SILL)
    if width > 18:
        pipe(wall, width-4, "#c4c3bc")
        cooler(wall, width//4, _row(1)+3)
    return wall


def _stair(width, rng):
    """The recessed stair: a door at the foot and a small window on each landing."""
    wall = plaster(width, TOP, rng, tuple(tone(c, .9) for c in CEMENT), COPING, FOOT, 11)
    if width >= 7:
        for floor in (1, 2):
            window(wall, width//2-2, _row(floor)+1, 5, 5, rng, FRAME, SILL)
        wall.fill(SILL, (width//2-3, TOP-13, 7, 1))
        wall.fill(VOID, (width//2-2, TOP-11, 5, 10))
        wall.fill(DOOR, (width//2-1, TOP-9, 3, 8))
        wall.fill(PLATE, (width//2, TOP-7, 1, 2))
    return wall


# -- The blocks -------------------------------------------------------------

class _Block(YardHouse):
    TOP = TOP
    SEAL = CEMENT[1]
    FRONTS = {}           # Curved end and glazed floors of each long wall, by its left corner.
    HATCHES = TANKS = ()
    LEFT = RIGHT = ()     # Colour, flecks and worn colours of the two flats' roofs.
    SPLIT = ()            # The dark roof over the stair, corner by corner.
    AXIS = 4, 9           # Outline corners whose line runs along the block.

    def __init__(self, shape, mask):
        a, b = (self.OUTLINE[i] for i in self.AXIS)
        super().__init__(shape, mask, a, b, 60)

    def wall(self, index, a, b):
        if index in self.FRONTS:
            return _front(*self.FRONTS[index])
        return _end if (b-a).normalize().y > .3 else _stair

    def build(self):
        for x, y in self.TANKS:
            self.tank(x, y, 4, 4)
        for x, y in self.HATCHES:
            self.head(x, y, 6, 6, 4, HATCH_SIDE, HATCH, "#8d8a80")
        (left, left_flecks), (right, right_flecks) = self.LEFT, self.RIGHT
        self.canvas.stamp(self.mask, TOP, left)
        self.scatter(self.mask, TOP, left_flecks, 10)
        a, b, c, d = self.SPLIT
        far = pygame.Vector2(200, 0)
        ends = 2*a-b, 2*b-a                                     # The line of the kerb, run past both walls.
        self.patch((*ends, ends[1]+far, ends[0]+far), right, right_flecks, 10)
        self.patch((a, b, c, d), STAIR, STAIR_FLECKS, 8)
        self.details()
        self.kerb(a, b)
        self.kerb(d, c)
        return self.finish(width=2)

    def details(self):
        pass


def _places(*points):
    return tuple(pygame.Vector2(p) for p in points)


class _Block52(_Block):
    OUTLINE = BLOCK_52
    FRONTS = {4: ("right", ()), 8: ("left", ())}
    SPLIT = _places((55, 5), (87, 52), (76, 58), (42, 20))
    LEFT = WHITE, WHITE_FLECKS
    RIGHT = WHITE, WHITE_FLECKS
    TANKS = (62, 32),

    def details(self):
        for x, y, spread, count in ((26, 68, 6, 30), (50, 60, 5, 16), (100, 32, 6, 26), (114, 42, 3, 10)):
            self.wear(x, y, spread, count, WORN)


class _Block56(_Block):
    OUTLINE = BLOCK_56
    FRONTS = {4: ("right", (1,)), 8: ("left", (2,))}
    SPLIT = _places((58, 6), (87, 50), (76, 58), (42, 22))
    LEFT = WHITE, WHITE_FLECKS
    RIGHT = GREY, GREY_FLECKS
    TANKS = (66, 40), (60, 28)
    HATCHES = (100, 32),

    def details(self):
        self.patch(((40, 46), (56, 36), (70, 56), (54, 66)), "#cbbcab", WORN)      # Bare screed by the stair.
        self.wear(24, 66, 7, 36, WORN)
        self.wear(98, 22, 4, 16, SLATE_FLECKS)


class _Block51(_Block):
    OUTLINE = BLOCK_51
    AXIS = 6, 9
    FRONTS = {6: ("right", (1, 2)), 10: ("left", ())}
    SPLIT = _places((58, 34), (86, 72), (74, 84), (48, 54))
    LEFT = WHITE, WHITE_FLECKS
    RIGHT = GREY, GREY_FLECKS
    TANKS = (70, 62),
    HATCHES = (78, 28),

    def details(self):
        self.patch(((92, 58), (112, 40), (102, 26), (82, 46)), WHITE, WHITE_FLECKS)
        self.wear(78, 26, 6, 18, SLATE_FLECKS)
        self.wear(30, 92, 7, 16, WORN)


class _Block55(_Block):
    OUTLINE = BLOCK_55
    AXIS = 6, 11
    FRONTS = {6: ("right", ()), 10: ("left", (1, 2))}
    SPLIT = _places((62, 34), (90, 74), (76, 84), (50, 44))
    LEFT = WHITE, WHITE_FLECKS
    RIGHT = WHITE, WHITE_FLECKS
    TANKS = (76, 58), (70, 48)
    HATCHES = (94, 36),

    def details(self):
        self.patch(((74, 34), (100, 13), (118, 38), (92, 58)), SLATE, SLATE_FLECKS)     # Felt inside a white border.
        self.wear(24, 66, 5, 10, WORN)
