"""西院宿舍45-50: a five-storey slab of grey mosaic under a roof of solar panels.

References:
- Google Street View, 2017, from the turning circle north of the building, at
  24.79718 N, 120.99033 E and 24.79734 N, 120.99016 E.
- The NLSC orthophotos (wmts.nlsc.gov.tw): PHOTO2, marked 2024, for the solar
  roof and the stair heads behind it.

map.svg turns the campus so that real north faces the lower right, so the garden
side is in full view. Each of its six homes a floor has a narrow bay of windows
between two wide ones, where open balconies and glazed ones mix at random. Tall
piers painted a cool white part the homes. Green awnings and white grilles are
on the ground floor. The entrances and their three stair towers are on the far
side; only the tower heads show. No photograph shows the blank east end closely.

Plan x runs west along the garden side and d runs south into the building.
"""
from ..block_art import same_outline, tiles
from ..plan_canvas import tone
from ..solar_art import solar_canopy
from ..yard_art import VOID, YardHouse, bars, cooler, pipe, plaster, streaks, window


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (257.5, 1.5), (246.5, 10.7), (241.3, 4.7), (229.8, 14.7), (234.8, 20.4), (221.6, 31.4), (208.5, 16.0),
    (196.9, 25.9), (209.9, 41.2), (197.4, 51.7), (192.0, 45.6), (180.5, 55.6), (185.6, 61.5), (159.7, 83.1),
    (154.5, 77.2), (143.0, 87.2), (148.0, 92.9), (136.0, 102.9), (123.5, 88.3), (111.9, 98.2), (124.3, 112.7),
    (111.3, 123.5), (106.6, 118.2), (95.1, 128.2), (99.6, 133.3), (72.1, 156.2), (67.2, 150.6), (55.7, 160.6),
    (60.4, 166.0), (48.5, 175.9), (36.3, 161.5), (24.7, 171.4), (36.8, 185.7), (23.9, 196.5), (19.3, 191.2),
    (7.8, 201.2), (12.2, 206.3), (.5, 216.0), (30.0, 251.5), (289.5, 34.0),
)

HOMES = 6
STOREY = 13           # As high as 莊敬樓 next door.
PARAPET = 4
TOP = 5*STOREY+PARAPET
SOLAR_EAVE = TOP+2
SOLAR_RIDGE = TOP+7
SOLAR_X = 3, 335      # The panels, from end to end
SOLAR_D = 4, 23, 43   # ... and from eave to ridge to eave.
SOLAR_ROWS = 66
TOWERS = (47, 63), (161, 176.5), (272.5, 288)       # Stair towers from x to x,
TOWER_D = 53          # ... beyond this d.

MOSAIC = ("#aaa8a6", "#a19f9e", "#b7b5b2", "#92908f")
BACK = ("#9b9997", "#93918f", "#a5a3a1", "#858381")            # Recessed bays between the piers.
PIER = ("#d3d8e0", "#cbd1da", "#dde1e7", "#bcc3cd")
BLANK = ("#cfcfcc", "#c8c8c5", "#d8d8d5", "#b9b9b6")
COPING = "#d8d6d0"
LINTEL = "#c6c4c0"
FOOT = "#74736f"
FRAME = "#44474a"
WHITE_FRAME = "#dfe0da"
GRILLE = "#eceae2"
AWNING = "#4d8a72"
AWNING_LIGHT = "#7fb09a"
AWNING_GREY = "#a9b0ac"
RAILING = "#bab8b4"
GRASS = ("#5d7f43", "#739850")

DECK = "#9a968c"
DECK_FLECKS = ("#a39f95", "#8e8a80", "#aaa69b")
HEAD = "#e4dfd2"
HEAD_FLECKS = ("#eee9dd", "#d6d0c2")
WELL = "#4a4d50"


def west_slab_props(shape, rings, mask):
    """Build 西院宿舍45-50 on its outline; [] if the footprint has changed."""
    return _Slab(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _row(floor):
    """The top row of the windows on a floor, counted from the ground."""
    return TOP-(floor+1)*STOREY+3


def _wide_bay(wall, x, w, rng):
    """Balconies and glazed balconies above a barred ground-floor window."""
    top = PARAPET-1
    wall.blit(plaster(w, TOP-top, rng, MOSAIC, LINTEL, FOOT, 14), (x, top))
    for floor in range(5):
        y = _row(floor)
        if not floor:
            window(wall, x+1, y, w-2, 7, rng, WHITE_FRAME, LINTEL)
            if rng.random() < .5:
                bars(wall, x+1, y, w-2, 7, GRILLE)
            else:                                               # A scalloped awning over the window.
                color = AWNING if rng.random() < .7 else AWNING_GREY
                wall.fill(color, (x, y-2, w, 3))
                wall.fill(AWNING_LIGHT, (x, y-2, w, 1))
                for k in range(x+2, x+w, 3):
                    wall.fill(tone(color, .84), (k, y-1, 1, 2))
        elif rng.random() < .5:
            wall.fill(VOID, (x+1, y-1, w-2, 6))
            window(wall, x+2, y+1, w-4, 4, rng, FRAME)
            wall.fill(tone(VOID, .8), (x+1, y-1, w-2, 1))
            wall.fill(RAILING, (x, y+5, w, 1))
            if rng.random() < .3:
                cooler(wall, x+w-6, y)
            elif rng.random() < .4:                             # Plants on the parapet.
                for k in range(x+2, x+w-2, 2):
                    wall.fill(rng.choice(GRASS), (k, y+4, 1, 1))
        else:
            window(wall, x+1, y-1, w-2, 7, rng, FRAME, LINTEL)
            if rng.random() < .55:
                cooler(wall, x+rng.randint(2, w-6), y+4)
        streaks(wall, x+1, y+7, w-2, 4, rng)


def _narrow_bay(wall, x, w, rng):
    """One window a floor below a pale lintel, set back from the wide bays."""
    top = PARAPET+1
    wall.blit(tiles(w, TOP-top, rng, BACK, 14), (x, top))
    wall.fill(tone(BACK[3], .75), (x, top, 1, TOP-top))         # The shadow of the bay beside it.
    for floor in range(5):
        y = _row(floor)
        wall.fill(LINTEL, (x+1, y-2, w-1, 2))
        window(wall, x+1, y, w-2, 5, rng, FRAME)
        if not floor:
            bars(wall, x+1, y, w-2, 5, GRILLE)
        elif rng.random() < .25:
            cooler(wall, x+2, y+5)
    wall.fill(FOOT, (x, TOP-2, w, 2))


def _garden_side(width, rng):
    wall = plaster(width, TOP, rng, PIER, COPING, FOOT, 34)
    for k in range(HOMES):
        x, end = round(k*(width-4)/HOMES)+4, round((k+1)*(width-4)/HOMES)
        wide = (end-x-9)//2
        _wide_bay(wall, x, wide, rng)
        _narrow_bay(wall, x+wide, end-x-2*wide, rng)
        _wide_bay(wall, end-wide, wide, rng)
        pipe(wall, x-3, "#eef0f2", PARAPET)
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(tone(MOSAIC[3], .9), (0, 1, width, 1))
    return wall


def _end(width, rng):
    """The blank end: pale tiles, a painted strip and a few repairs."""
    wall = plaster(width, TOP, rng, BLANK, COPING, FOOT, 26, 20)
    wall.fill(PIER[0], (width-7, 2, 5, TOP-4))
    for _ in range(5):
        wall.fill(BLANK[3], (rng.randrange(1, width-12), rng.randrange(8, TOP-8), rng.randint(2, 5), 1))
    pipe(wall, 4, "#dcdcd8")
    return wall


def _tower(width, rng):
    return plaster(width, TOP, rng, MOSAIC, COPING, FOOT, 14)


# -- The building -----------------------------------------------------------

class _Slab(YardHouse):
    OUTLINE = OUTLINE
    TOP = TOP
    ROOM = SOLAR_RIDGE-TOP+6
    SEAL = MOSAIC[1]

    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[38], OUTLINE[39], 66)

    def wall(self, index, a, b):
        return {38: _garden_side, 37: _end}.get(index, _tower)

    def build(self):
        c, z = self.canvas, TOP
        solar_canopy(self, SOLAR_X, SOLAR_D, z, SOLAR_EAVE, SOLAR_RIDGE, SOLAR_ROWS)
        self.deck(self.mask, z, DECK, DECK_FLECKS)
        for x0, x1 in TOWERS:
            self.slab(HEAD, x0-6, x1+6, 47, 90, z)
            self.scatter(self.zone((x0-6, 47), (x1+6, 47), (x1+6, 90), (x0-6, 90)), z, HEAD_FLECKS, 12)
            self.slab(WELL, x0+4, x1-4, TOWER_D+1, TOWER_D+7, z)
        return self.finish(COPING, MOSAIC[3], 2)
