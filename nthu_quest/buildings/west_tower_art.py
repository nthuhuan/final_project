"""The towers of the west yard: 西院宿舍17-20, 西院宿舍59-62 and 西院宿舍63-66.

References:
- Google Street View, 2017. Nos. 17-20: the turning circle at 24.79734 N,
  120.99016 E and 24.79718 N, 120.99033 E. Nos. 59-62: 西院路 at 24.79743 N,
  120.99175 E, and the lanes at 24.79739 N, 120.99141 E and 24.79706 N,
  120.99146 E. Nos. 63-66 and their carport: the first of those points.
- A visitor's photo sphere on Google Maps from 2026, on 西院路 at 24.79759 N,
  120.99184 E, for the upper floors of Nos. 63-66.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roofs.

map.svg turns the campus so that real north faces the lower right and real east
the lower left.
- Nos. 17-20 have a white frame of deep balconies on the entrance side, between
  grey tiled piers with one tiny stair window a floor; the north side has two
  stacks of balconies with rounded parapets.
- Nos. 59-62 have shallow piers with a pair of windows between them, a ribbed
  shaft with round vents in the middle of the road side, garages at its foot,
  and curved glass bays at the corners.
- Nos. 63-66 set each window beside a blank grey panel. A curved concrete
  carport runs along the road.

No photograph shows the river side of Nos. 63-66 up close; it repeats the panels
of the side towards the road.
"""
import pygame

from ..block_art import same_outline, tiles
from ..plan_canvas import tone
from ..yard_art import VOID, YardHouse, bars, cooler, pipe, plaster, streaks, window


# Traced corners from building_art._rings, in order along each outline.
TOWER_17 = (
    (91.2, .5), (63.6, 22.8), (57.4, 15.5), (45.4, 25.7), (51.3, 32.6), (41.2, 40.8), (35.5, 34.0), (23.5, 44.2),
    (29.0, 50.7), (1.3, 73.0), (7.3, 80.2), (16.6, 73.2), (16.3, 90.0), (50.6, 132.0), (65.5, 135.3), (58.3, 141.2),
    (64.3, 148.3), (92.0, 125.0), (98.1, 132.3), (110.1, 122.1), (104.0, 114.9), (114.0, 106.5), (120.1, 113.7),
    (132.1, 103.6), (126.0, 96.4), (154.2, 72.8), (147.3, 64.8), (139.2, 71.3), (139.6, 56.0), (106.4, 17.8),
    (89.2, 16.1), (98.0, 8.6),
)
TOWER_59 = (
    (97.5, .8), (106.8, 12.5), (112.6, 8.4), (119.4, 17.5), (113.9, 21.9), (126.2, 38.2), (111.0, 49.1),
    (126.5, 70.8), (141.1, 60.2), (151.4, 74.0), (156.6, 70.1), (165.2, 80.9), (160.1, 85.2), (169.8, 97.1),
    (116.5, 132.0), (124.8, 143.5), (79.1, 174.5), (65.2, 154.0), (58.5, 158.2), (48.6, 143.0), (54.9, 139.0),
    (46.1, 125.6), (61.2, 116.2), (56.6, 108.9), (69.4, 100.8), (73.5, 106.5), (80.4, 102.1), (66.9, 79.4),
    (57.8, 85.2), (61.9, 91.8), (47.0, 101.4), (43.0, 95.4), (27.2, 107.4), (17.2, 93.4), (11.4, 97.1), (3.4, 84.8),
    (8.9, 81.0), (.5, 68.8),
)
TOWER_63 = (
    (.1, 61.2), (22.5, 110.5), (27.8, 108.4), (31.7, 116.5), (25.9, 119.7), (49.9, 169.5), (93.7, 150.8),
    (89.5, 143.0), (95.5, 140.2), (83.0, 114.0), (77.1, 116.7), (74.7, 110.8), (98.7, 100.4), (102.1, 107.1),
    (95.9, 110.0), (106.7, 134.5), (111.4, 132.6), (116.4, 142.0), (163.0, 119.5), (148.4, 89.3), (154.4, 90.3),
    (161.5, 95.3), (169.6, 104.7), (174.9, 110.1), (177.5, 110.3), (184.4, 96.5), (195.6, 78.0), (214.7, 56.4),
    (224.9, 50.4), (242.8, 45.8), (263.3, 44.4), (270.7, 45.3), (270.7, 12.9), (257.8, 12.7), (239.8, 14.7),
    (218.0, 20.2), (200.5, 29.5), (188.7, 40.7), (173.6, 56.6), (169.1, 58.0), (155.4, 53.0), (142.0, 50.0),
    (132.3, 54.1), (127.3, 40.3), (157.9, 29.2), (147.0, 1.2), (117.1, 12.4), (112.1, 10.1), (84.7, 19.8),
    (81.5, 25.5), (69.5, 29.7), (72.7, 41.6), (68.6, 43.1), (77.7, 68.1), (85.6, 64.7), (88.3, 70.7), (61.9, 82.0),
    (59.5, 75.5), (66.2, 72.8), (56.3, 47.9), (49.2, 50.6), (45.0, 40.3), (11.7, 52.9),
)

STOREY = 10
PARAPET = 4
CARPORT = 12

TILE = ("#c6c4bf", "#bebcb7", "#d2d0cb", "#aeaca7")
TILE_DIM = ("#b3b0a9", "#aaa7a0", "#bebbb4", "#9b9891")
FRESH = ("#fafafa", "#f4f4f5", "#ffffff", "#dcdde0")          # The frame has new paint.
WHITE = ("#e4e4e3", "#dcdcdb", "#eeeeed", "#c9c9c8")
CREAM = ("#dedad2", "#d6d2ca", "#e8e5de", "#c4c0b8")
RECESS = ("#c9c8c5", "#c1c0bd", "#d0cfcc", "#b3b2af")
PANEL = "#a9abac"
PANEL_SHADE = "#8f9192"
COPING = "#efeee9"
JOINT = "#aaa8a2"
FOOT = "#85837d"
FRAME = "#4d4a48"
GRILLE = "#cfcbb8"
SILL = "#e9e8e4"
VENT = "#4c4e50"
SHUTTER = "#c8b98f"
SHUTTER_SLAT = "#a5976f"
CANOPY = "#8f8a82"
CONCRETE = ("#97938a", "#8e8a82", "#a39f96", "#7f7b74")
CARS = ("#c9cccd", "#8b2f33", "#3b5f8a", "#e2e1dc", "#5a5e62")
TYRE = "#242628"
WINDSCREEN = "#26313a"

SAND = "#b7afa3"
SAND_FLECKS = ("#c1b9ad", "#aca498", "#a39b8f")
GREY = "#8f8c87"
GREY_FLECKS = ("#999691", "#85827d", "#7b7874")
SEAM = "#bdbab3"
SHAFT = "#6b635c"
HATCH = "#efe3cb"
HATCH_SIDE = "#b9ae99"
GLAZING = "#b9c6bb"
GLAZING_FLECKS = ("#cdd8cd", "#a5b4a9", "#93a499")
BLUE = "#8d99a6"
BLUE_FLECKS = ("#97a3af", "#828e9b", "#7a8591")
COATED = "#efe7db"
COATED_FLECKS = ("#f6f0e6", "#e2d8ca")
STAIN = ("#626a72", "#6e767e", "#575f67")


def west_tower_props(shape, rings, mask):
    """Draw one of the three towers; [] if the footprint matches none of them."""
    for outline, block in ((TOWER_17, _Tower17), (TOWER_59, _Tower59), (TOWER_63, _Tower63)):
        if same_outline(rings, outline):
            return block(shape, mask).build()
    return []


# -- Elevations -------------------------------------------------------------

def _rows(top, floors, first=0):
    """(floor, top row of its windows) from the ground up."""
    return [(floor, top-(floor+1)*STOREY+2) for floor in range(first, floors)]


def _plain(top, colors, holes=False):
    """A blank tiled wall, with one tiny window a floor if it has ``holes``."""
    def texture(width, rng):
        wall = plaster(width, top, rng, colors, COPING, FOOT, 24, 10)
        for y in range(top-3*STOREY, 6, -3*STOREY):
            wall.fill(colors[3], (0, y, width, 1))
        if holes and width > 5:
            for _, y in _rows(top, (top-PARAPET)//STOREY, 1):
                wall.fill(VENT, (width//2, y+1, 2, 2))
        return wall
    return texture


def _stack(top, floors, rounded=False):
    """Balconies one above another, their parapets shaded round if ``rounded``."""
    def texture(width, rng):
        wall = plaster(width, top, rng, WHITE, COPING, FOOT, 34, 5)
        for floor, y in _rows(top, floors):
            wall.fill(VOID, (0 if rounded else 1, y-1, width if rounded else width-2, 5))
            if width > 6:
                window(wall, 2, y, width-4, 4, rng, FRAME)
            wall.fill(SILL, (0, y+4, width, 1))
            streaks(wall, 1, y+5, width-2, 3, rng, WHITE[3])
        if rounded:
            for k in range(width):                              # Darker where the parapet turns away.
                turn = abs(2*k-width+1)/width
                value = round(255*(1.04-.3*turn*turn)) if turn > .37 else 255
                wall.fill((value, value, value, 255), (k, 1, 1, top-3), special_flags=pygame.BLEND_RGBA_MULT)
        return wall
    return texture


def _glass_bay(top, floors):
    """A curved bay of glass between white bands."""
    def texture(width, rng):
        wall = plaster(width, top, rng, WHITE, COPING, FOOT, 34, 4)
        for floor, y in _rows(top, floors):
            window(wall, 0, y-1, width, 7, rng, FRAME, leaf=2)
            wall.fill(WHITE[3], (0, y+3, width, 1))             # The railing across the glass.
            wall.fill(SILL, (0, y+6, width, 1))
        for k in range(width):
            value = round(255*(.76+.24*min(1, 2.2*(k+1)/width, 3*(width-k)/width)))
            wall.fill((value, value, value, 255), (k, 1, 1, top-3), special_flags=pygame.BLEND_RGBA_MULT)
        return wall
    return texture


def _garage(wall, x, w, top, rng, shutter):
    y = top-STOREY+1
    if shutter:
        wall.fill(SHUTTER, (x, y, w, STOREY-2))
        for row in range(y+1, top-1, 2):
            wall.fill(SHUTTER_SLAT, (x, row, w, 1))
    else:
        wall.fill(VOID, (x, y, w, STOREY-2))
        for k in range(x+1, x+w-3, 4):                          # Scooters parked in the shade.
            wall.fill(tone(rng.choice(CARS), .85), (k, top-5, 2, 2))
            wall.fill(TYRE, (k, top-3, 1, 1))
            wall.fill(TYRE, (k+2, top-3, 1, 1))


# Nos. 17-20 ----------------------------------------------------------------

TOP_17 = 8*STOREY+PARAPET


def _entrance_side(width, rng):
    """The white frame of balconies between tiled piers."""
    top = TOP_17
    wall = plaster(width, top, rng, TILE_DIM, COPING, FOOT, 20, 10)
    side = (width-19)//2
    for _, y in _rows(top, 8, 1):
        wall.fill(VENT, (1, y+1, 1, 2))                         # Stair windows.
        wall.fill(VENT, (width-2, y+1, 1, 2))
        for x in (side-5, width-side+1):
            window(wall, x, y, 4, 5, rng, FRAME)
            if rng.random() < .4:
                cooler(wall, x, y+4)
    wall.blit(tiles(19, top-1, rng, FRESH, 40), (side, 1))
    for floor, y in _rows(top, 8):
        for x in (side+2, side+11):
            wall.fill(VOID, (x, y-1, 6, 7 if floor else 9))
            if not floor:
                continue
            wall.fill(FRESH[3], (x, y+3, 6, 3))                 # The parapet inside the frame.
            wall.fill(PANEL_SHADE, (x, y-1, 1, 7))
            if rng.random() < .3:
                bars(wall, x, y-1, 6, 4, GRILLE)
            elif rng.random() < .5:
                wall.fill(rng.choice(("#5e6b70", "#717d80")), (x+2, y, 3, 2))
    wall.fill(FOOT, (0, top-1, width, 1))
    return wall


def _north_side(width, rng):
    """Tiled wall with one column of windows and a cooler here and there."""
    top = TOP_17
    wall = plaster(width, top, rng, TILE, COPING, FOOT, 20, 12)
    for floor, y in _rows(top, 8):
        window(wall, width//2-4, y, 8, 5, rng, FRAME, SILL)
        if not floor:
            bars(wall, width//2-4, y, 8, 5, GRILLE)
        elif rng.random() < .45:
            cooler(wall, width//2+5, y+2)
    for y in range(top-3*STOREY, 6, -3*STOREY):
        wall.fill(JOINT, (0, y, width, 1))
    pipe(wall, 2, "#dddbd6")
    return wall


class _Tower17(YardHouse):
    OUTLINE = TOWER_17
    TOP = TOP_17
    SEAL = TILE[1]
    REACH = 1.4           # One pier ends in a wall seen exactly edge-on.

    def __init__(self, shape, mask):
        super().__init__(shape, mask, TOWER_17[16], TOWER_17[25], 116)

    def wall(self, index, a, b):
        if index == 12:
            return _entrance_side
        if index in (16, 24):
            return _north_side
        if index in (18, 22):
            return _stack(TOP_17, 8, rounded=True)
        if index == 20:
            return _stack(TOP_17, 8)
        return _plain(TOP_17, TILE, index in (13, 15, 9))

    def build(self):
        c, z, middle = self.canvas, TOP_17, self.width/2
        x0, x1, d0, d1 = middle-32, middle+30, 43, 62           # The glazed light over the hall.
        for x in (x0, x1-13):                                   # White beams at both ends of it.
            for k in range(3):
                self.box(x+1+4*k, x+3+4*k, d0+1, d1-1, z, 4, HATCH, HATCH_SIDE)
        self.box(x0+14, x1-14, d0, d1, z, 5, GLAZING, HATCH_SIDE, SAND_FLECKS[2])
        for k in range(1, 6):
            x = x0+14+k*(x1-x0-28)/6
            c.line(GLAZING_FLECKS[0], (x, d0, z+5), (x, d1, z+5))
        for _ in range(26):
            x, d = self.rng.uniform(x0+15, x1-18), self.rng.uniform(d0+1, d1-1)
            c.ink.fill(self.rng.choice(GLAZING_FLECKS), (*c.point(x, d, z+5), 3, 1))
        self.emit(c.flush_object, middle, d0, "building-roof")
        self.deck(self.mask, z, SAND, SAND_FLECKS, 12)
        for a, b in ((middle-28, middle-8), (middle+4, middle+24)):         # Two long kerbs behind it.
            self.slab(HATCH_SIDE, a, b, 74, 77, z)
            c.line(COPING, (a, 77, z), (b, 77, z))
        self.wear(38, 100, 5, 20, (SAND_FLECKS[2], COATED_FLECKS[1]))
        return self.finish(COPING, JOINT, 2)


# Nos. 59-62 ----------------------------------------------------------------

TOP_59 = 9*STOREY+PARAPET


def _road_side(shaft):
    """Piers, paired windows and balconies; ``shaft`` names the ribbed end."""
    def texture(width, rng):
        top = TOP_59
        wall = plaster(width, top, rng, WHITE, COPING, FOOT, 34, 8)
        ribs = 7
        left = shaft == "left"
        start = 0 if left else width-ribs
        for k in range(ribs):
            wall.fill(WHITE[3] if k % 3 == 1 else WHITE[2], (start+k, 2, 1, top-4))
        for _, y in _rows(top, 9, 1):
            wall.fill(VENT, (start+2, y+4, 1, 1))
            wall.fill(VENT, (start+5, y+4, 1, 1))
        balcony = ribs+1 if left else width-ribs-12             # Beside the shaft.
        x, columns = (balcony+12, []) if left else (1, [])
        end = width-1 if left else balcony-1
        count = max(1, (end-x)//9)
        columns = [x+round(k*(end-x)/count) for k in range(count)]
        for left_edge in columns:
            wall.blit(tiles(8, top-STOREY-5, rng, RECESS, 40), (left_edge, 4))
        for floor, y in _rows(top, 9):
            if not floor:
                _garage(wall, balcony, 11, top, rng, True)
                for k in columns:
                    _garage(wall, k, 8, top, rng, False)
                continue
            for k in columns:
                window(wall, k+1, y, 6, 5, rng, FRAME, SILL)
                if rng.random() < .2:
                    cooler(wall, k+4, y+4)
            wall.fill(VOID, (balcony, y-1, 11, 6))
            if rng.random() < .55:
                window(wall, balcony, y-1, 11, 6, rng, FRAME)
            wall.fill(WHITE[2], (balcony, y+5, 11, 1))
            if rng.random() < .5:
                cooler(wall, balcony+2, y+4)
                cooler(wall, balcony+6, y+4)
        if not left:                                            # The corrugated canopy over the scooters.
            wall.fill(CANOPY, (0, top-STOREY-1, balcony+8, 2))
            for k in range(0, balcony+8, 2):
                wall.fill(tone(CANOPY, .82), (k, top-STOREY-1, 1, 2))
        wall.fill(FOOT, (0, top-1, width, 1))
        return wall
    return texture


def _slits(top, floors):
    """Tall narrow windows down a white wall."""
    def texture(width, rng):
        wall = plaster(width, top, rng, WHITE, COPING, FOOT, 34, 12)
        if width > 6:
            for floor, y in _rows(top, floors):
                window(wall, width//2-1, y-1, 3, 7, rng, FRAME)
                if floor and rng.random() < .3:
                    cooler(wall, 1, y+2)
        return wall
    return texture


class _Tower59(YardHouse):
    OUTLINE = TOWER_59
    TOP = TOP_59
    SEAL = WHITE[1]

    def __init__(self, shape, mask):
        super().__init__(shape, mask, TOWER_59[16], TOWER_59[13], 140)

    def wall(self, index, a, b):
        if index == 16:
            return _road_side("right")
        if index == 14:
            return _road_side("left")
        if index in (19, 33, 35):
            return _glass_bay(TOP_59, 9)
        if index in (17, 21, 27, 32, 30, 37):
            return _slits(TOP_59, 9)
        return _plain(TOP_59, WHITE)

    def build(self):
        c, z = self.canvas, TOP_59
        self.head(104, 90, 32, 26, 7, "#8a827a", SHAFT, GREY_FLECKS[2])
        for x, y in ((71, 141), (131, 100), (106, 48), (45, 83)):
            self.head(x, y, 9, 7, 3, HATCH_SIDE, HATCH, GREY_FLECKS[2])
        self.deck(self.mask, z, GREY, GREY_FLECKS, 9)
        for a, b in (((62, 122), (112, 88)), ((90, 150), (152, 108)), ((30, 82), (108, 26)), ((112, 128), (138, 88)),
                     ((60, 60), (76, 84))):
            pygame.draw.line(c.ink, SEAM, self.spot(*a), self.spot(*b))
        self.quad(tone(GREY, .6), (84, 98), (96, 90), (103, 100), (91, 108))    # The light well beside the lifts.
        return self.finish(COPING, JOINT, 3)


# Nos. 63-66 ----------------------------------------------------------------

TOP_63 = 9*STOREY+PARAPET


def _panels(width, rng):
    """Windows by turns with blank grey panels, over the garage."""
    top = TOP_63
    wall = plaster(width, top, rng, CREAM, COPING, FOOT, 26, 8)
    count = max(1, round(width/15))
    for k in range(count):
        x, end = round(k*width/count)+1, round((k+1)*width/count)
        w = max(4, (end-x)*5//9)
        for floor, y in _rows(top, 9):
            if not floor:
                _garage(wall, x, end-x-1, top, rng, False)
                continue
            window(wall, x, y, w, 6, rng, FRAME, SILL)
            if rng.random() < .25:
                bars(wall, x, y, w, 6, GRILLE)
            panel = end-x-w-2
            if panel > 1:
                wall.fill(PANEL, (x+w+1, y, panel, 7))
                wall.fill(PANEL_SHADE, (x+w+1, y, panel, 1))
            if rng.random() < .3:
                cooler(wall, x+w-2, y+4)
    wall.fill(CONCRETE[0], (0, top-STOREY-1, width, 2))
    wall.fill(FOOT, (0, top-1, width, 1))
    return wall


class _Tower63(YardHouse):
    OUTLINE = TOWER_63
    TOP = TOP_63
    SEAL = CREAM[1]
    CARPORT_EDGES = range(19, 32)

    def __init__(self, shape, mask):
        super().__init__(shape, mask, TOWER_63[5], TOWER_63[18], 140)
        carport = self.zone(*(self.plan(p) for p in ((132.3, 54.1), (148.4, 89.3), (164, 122), (300, 122), (300, -20),
                                                     (160, 40))))
        tower = mask.copy()
        tower.erase(carport, (0, 0))
        self.roofs = {"tower": tower, "carport": carport}

    def heights(self):
        return [(self.roofs["tower"], TOP_63), (self.roofs["carport"], CARPORT)]

    def height(self, index, a, b):
        return CARPORT if index in self.CARPORT_EDGES else self.TOP

    def wall(self, index, a, b):
        if index in self.CARPORT_EDGES:
            return self.bay
        return _panels if b.x-a.x > 14 or index == 14 else _plain(TOP_63, CREAM)

    @staticmethod
    def bay(width, rng):
        """One bay of the carport: a deep concrete edge, a post and a parked car."""
        wall = pygame.Surface((width, CARPORT), pygame.SRCALPHA)
        wall.fill(VOID)
        if width > 6:
            color, long = rng.choice(CARS), min(8, width-3)
            x = (width-long)//2+1
            wall.fill(tone(color, .9), (x, CARPORT-4, long, 2))
            wall.fill(color, (x+1, CARPORT-6, long-3, 2))
            wall.fill(WINDSCREEN, (x+2, CARPORT-5, long-5, 1))
            for k in (x+1, x+long-2):
                wall.fill(TYRE, (k, CARPORT-2, 1, 1))
        wall.fill(CONCRETE[2], (0, 0, width, 1))
        wall.blit(tiles(width, 3, rng, CONCRETE, 8), (0, 1))
        wall.fill(CONCRETE[2], (0, 4, 2, CARPORT-4))
        wall.fill(FOOT, (0, CARPORT-1, width, 1))
        return wall

    def build(self):
        c, z, tower, carport = self.canvas, TOP_63, self.roofs["tower"], self.roofs["carport"]
        self.head(86, 88, 16, 12, 5, HATCH_SIDE, "#c9c0ae", BLUE_FLECKS[2])     # The lift shaft in the link.
        self.tank(56, 62, 3, 3)
        self.deck(tower, z, BLUE, BLUE_FLECKS, 10)
        self.patch(((96, 84), (136, 66), (180, 120), (112, 150)), COATED, COATED_FLECKS, 10)
        self.patch(((68, 84), (112, 64), (120, 84), (76, 106)), "#a9a294", ("#b4ad9f", "#9d9688"), 10)
        for x, y, spread, count in ((30, 78, 4, 18), (52, 112, 6, 34), (66, 138, 5, 18), (104, 34, 6, 26), (126, 22, 4, 12)):
            self.wear(x, y, spread, count, STAIN)
        c.clip(tower, z)
        self.roofline(tower, z, COPING, JOINT, width=2)
        self.emit(c.flush_roof, z)
        self.walls()
        self.deck(carport, CARPORT, CONCRETE[0], CONCRETE, 8)
        self.roofline(carport, CARPORT, CONCRETE[2], CONCRETE[3], tower, width=1)
        self.emit(c.flush_roof, CARPORT)
        self.seal(self.heights(), self.SEAL)
        return c.props
