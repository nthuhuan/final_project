"""The old two-storey staff houses of the west yard: 西院宿舍35 and 教職員單身宿舍32-34.

References:
- Google Street View from the lane south of No. 35, at about 24.7977 N, 120.9915 E:
  rough grey cement, strip windows behind diagonal lattice grilles, a recessed
  entrance with glass doors and a blue number plate, white downpipes.
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roofs. No. 35
  is white with worn patches beside a dark wing in a white parapet. Of Nos. 32-34
  the left house has a dark roof with steel tanks and a white stairhead, a small
  one has a pitched roof of red tile, and the rest are dark and white by turns.

map.svg turns the campus so that real north-east faces the viewer, so these are
the backs of the houses. Trees hide them in every photograph; the drawn walls
follow the photographed fronts.
"""
import pygame

from ..block_art import air_conditioner, same_outline, tiles
from ..plan_canvas import tone
from ..yard_art import DARK_FLECKS, LEAVES, STREAK, YardHouse


# Traced corners from building_art._rings.
HOUSE_35 = (
    (56.6, 52.5), (54.6, 36.3), (6.5, 41.9), (3.7, 18.2), (10.2, 17.7), (2.3, 9.9), (1.6, 3.2), (12.2, 2.3),
    (15.9, 6.4), (64.5, .7), (65.4, 6.7), (106.2, 1.8), (108.2, 14.2), (111.9, 13.8), (114.0, 30.1), (95.8, 31.9),
    (97.0, 40.0), (68.2, 43.7), (69.3, 51.8),
)
HOUSES_32 = (
    (158.5, 170.0), (197.2, 152.2), (182.2, 117.0), (166.0, 124.0), (159.8, 106.5), (228.5, 80.5), (222.5, 63.2),
    (228.2, 61.0), (233.8, 74.5), (257.0, 64.8), (243.5, 30.2), (220.5, 39.0), (224.8, 52.0), (219.5, 54.0),
    (213.5, 37.2), (202.0, 41.2), (194.8, 19.8), (140.0, 38.8), (149.8, 64.5), (144.2, 66.8), (138.2, 51.8),
    (115.0, 61.8), (90.8, .2), (21.5, 26.5), (28.0, 44.2), (21.8, 46.8), (16.5, 34.0), (.8, 40.0), (15.8, 76.8),
    (31.0, 70.0), (25.0, 55.5), (31.0, 53.0), (37.8, 69.2), (90.5, 48.2), (94.8, 57.5), (101.8, 54.5),
    (105.8, 64.2), (76.8, 76.2), (93.8, 114.8), (128.8, 99.8), (140.0, 125.2), (154.8, 119.0), (158.2, 127.2),
    (142.0, 134.8),
)

STOREY = 10
TOP = 2*STOREY+2
TILE_RISE = 7

CEMENT = ("#a8a59b", "#a09d93", "#b6b3a8", "#918e85")
COPING = "#cfccc1"
FOOT = "#77746b"
FRAME = "#5f6562"
GLASS = ("#46545a", "#526268", "#3d494f")
LATTICE = "#d9dbd3"
SILL = "#c7c4b8"
PIPE = "#e9e8e0"
PIPE_SHADE = "#8d8b83"
DOOR_GLASS = "#7d9a9e"
PLATE = "#2f66b0"
DARK_GAP = "#3a3b3a"

WHITE = "#e8e6df"
WHITE_FLECKS = ("#f3f1eb", "#dad7ce", "#d2cec3")
DARK = "#5f6163"
TILE = "#b9593f"
TILE_ROW = "#9c4632"
TILE_FLECKS = ("#c96a4d", "#a84d38", "#d67f5f", "#8c3f2e")
TILE_RIDGE = "#d98a6c"


def west_house_props(shape, rings, mask):
    """Draw 西院宿舍35 or Nos. 32-34; [] if the footprint matches neither."""
    for outline, block in ((HOUSE_35, _House35), (HOUSES_32, _Houses32)):
        if same_outline(rings, outline):
            return block(shape, mask).build()
    return []


# -- Elevations -------------------------------------------------------------

def _lattice(wall, x, y, w, h, rng):
    """A strip window behind a grille of crossed diagonal bars."""
    wall.fill(FRAME, (x, y, w, h))
    for left in range(x+1, x+w-1, 5):
        wall.fill(rng.choice(GLASS), (left, y+1, min(4, x+w-1-left), h-2))
    for i in range(1, w-1):
        for j in range(1, h-1):
            if (i+j) % 4 == 0 or (i-j) % 4 == 0:
                wall.set_at((x+i, y+j), pygame.Color(LATTICE))
    wall.fill(SILL, (x-1, y+h, w+2, 1))


def _cement(door=False, unit=False):
    """Two floors of rough cement; narrow walls have a downpipe and no window."""
    def texture(width, rng):
        wall = tiles(width, TOP, rng, CEMENT, 9)
        for _ in range(width//4):
            wall.fill(STREAK, (rng.randrange(width), 1, 1, rng.randint(3, 9)))
        wall.fill(CEMENT[3], (0, TOP-STOREY-1, width, 1))
        if width >= 11:
            count = max(1, width//24)
            for floor in range(2):
                y = TOP-floor*STOREY-9
                for k in range(count):
                    left, right = round(width*k/count)+3, round(width*(k+1)/count)-3
                    if door and floor == 0 and k == 0:
                        x = (left+right)//2-4
                        wall.fill(DARK_GAP, (x-1, y-1, 9, 10))
                        wall.fill(DOOR_GLASS, (x, y+1, 7, 8))
                        wall.fill(LATTICE, (x+3, y+1, 1, 8))
                        wall.fill(GLASS[0], (x+1, y+5, 5, 3))
                        wall.fill(PLATE, (min(width-3, x+9), y+1, 3, 2))
                        continue
                    _lattice(wall, left, y, right-left, 6, rng)
            if unit:
                air_conditioner(wall, width-8, TOP-STOREY+1, 3)
        x = width-2 if width > 5 else width//2
        wall.fill(PIPE, (x, 2, 1, TOP-3))
        if x+1 < width:
            wall.fill(PIPE_SHADE, (x+1, 2, 1, TOP-3))
        wall.fill(COPING, (0, 0, width, 1))
        wall.fill(STREAK, (0, 1, width, 1))
        wall.fill(FOOT, (0, TOP-2, width, 2))
        return wall
    return texture


# -- The houses -------------------------------------------------------------

class _Old(YardHouse):
    TOP = TOP
    ROOM = TILE_RISE+12
    SEAL = CEMENT[1]
    DOORS = UNITS = ()    # Walls with a door or an outdoor unit, by their left corner.

    def wall(self, index, a, b):
        near = lambda corners: any(a.distance_to(p) < 2 for p in corners)
        return _cement(near(self.DOORS), near(self.UNITS))


class _House35(_Old):
    OUTLINE = HOUSE_35
    DOORS = (HOUSE_35[0],)
    UNITS = (HOUSE_35[17],)

    def __init__(self, shape, mask):
        super().__init__(shape, mask, (6.5, 41.9), (114.0, 29.4), 40)

    def build(self):
        c = self.canvas
        for x, size in ((14, 9), (33, 7), (84, 8)):
            y = 42.4-.116*x+(4 if x > 60 else 0)
            self.shrub(*self.plan((x, y)), size, 0, LEAVES)
            self.emit(c.flush_object, *self.plan((x, y)))
        self.head(80, 17, 12, 9, 5, "#c9c7bd", WHITE)
        self.patch(((-5, -5), (66, -5), (72, 60), (-5, 60)), WHITE, WHITE_FLECKS)
        self.patch(((66, -5), (120, -5), (120, 60), (72, 60)), DARK, DARK_FLECKS, 9)
        for x, y, spread, count in ((22, 14, 4, 20), (36, 25, 4, 24), (49, 12, 3, 15), (14, 31, 3, 12), (60, 40, 3, 10)):
            self.wear(x, y, spread, count)
        self.kerb((66.5, 5), (71, 43))
        self.kerb((97, 6), (100, 32))
        return self.finish()


class _Houses32(_Old):
    OUTLINE = HOUSES_32
    DOORS = HOUSES_32[33-1], HOUSES_32[43], HOUSES_32[38]
    UNITS = HOUSES_32[28], HOUSES_32[4]
    TILED = (76.8, 76.2), (93.8, 114.8), (128.8, 99.8), (111.8, 61.6)     # Around the red roof.

    def __init__(self, shape, mask):
        super().__init__(shape, mask, (.8, 180), (257, 83.2), 200)

    def build(self):
        self.red_roof()
        for x, y in ((30, 34), (97, 30)):              # The left house.
            self.tank(x, y)
        self.head(43, 45, 24, 8, 4, "#cfcdc3", WHITE)
        self.head(150, 60, 9, 7, 4, "#a9a79e", "#c9c6bb")
        self.head(174, 146, 10, 8, 4, "#a9a79e", "#c9c6bb")
        self.tank(238, 48, 3, 4)
        # Roofs of different ages, from the left house to the right one.
        self.canvas.stamp(self.mask, TOP, DARK)
        self.scatter(self.mask, TOP, DARK_FLECKS, 9)
        self.patch(((120, 62), (142, 52), (152, 78), (131, 88)), WHITE, WHITE_FLECKS)
        self.patch(((166, 62), (206, 47), (220, 82), (178, 98)), WHITE, WHITE_FLECKS)
        self.patch(((140, 134), (166, 122), (178, 158), (156, 172)), "#93948f", ("#9f9f99", "#868780"))
        for x, y, spread, count in ((186, 74, 5, 22), (204, 66, 3, 12), (136, 72, 3, 12)):
            self.wear(x, y, spread, count)
        for a, b in (((116, 62), (131, 98)), ((160, 106), (143, 64)), ((203, 42), (221, 83)), ((94, 48), (112, 61)),
                     ((160, 124), (182, 116))):
            self.kerb(a, b)
        self.quad(DARK_FLECKS[1], (52, 24), (76, 15), (80, 24), (56, 33))
        return self.finish()

    def red_roof(self):
        """The one pitched roof, with its ridge running away from the viewer."""
        c = self.canvas
        far_left, near_left, near_right, far_right = (self.plan(p) for p in self.TILED)
        mid = lambda p, q: ((p[0]+q[0])/2, (p[1]+q[1])/2, TOP+TILE_RISE)
        near, far = mid(near_left, near_right), mid(far_left, far_right)
        up = lambda p: (*p, TOP)
        for low, light in (((up(near_left), up(far_left)), 1.05), ((up(near_right), up(far_right)), .84)):
            self.pitch(low, (near, far), tone(TILE, light), tone(TILE_ROW, light), 3, TILE_FLECKS, 8)
        c.line(TILE_RIDGE, near, far)
        c.face(tone(CEMENT[0], .96), up(near_left), up(near_right), (*near[:2], near[2]-1))
        c.line(TILE_ROW, up(near_left), near)
        c.line(TILE_ROW, near, up(near_right))
        u, v = c.point(near[0], near[1], TOP+3)
        c.ink.fill(DARK_GAP, (u-1, v-1, 3, 2))
        self.emit(c.flush_roof, TOP)
