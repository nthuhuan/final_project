"""蒙民偉樓 (the student activity centre): white mosaic wings round a steel grid.

Exterior photos on its Google Maps place page (the court by day, the north
end with the scooter racks, the grid from below), the court by night at
https://www.dcard.tw/f/nthu/p/257737825, the campus map's own photo at
https://campusmap.cc.nthu.edu.tw/tour/spring28.jpg and the satellite view at
24.79351, 120.99193.

Five storeys of small white mosaic tile under an unusually tall blank
parapet. Each wing ends in two chamfered blank fins either side of a deep
slot of windows and air conditioners. Every storey of the north end has nine
recessed windows over a sunk spandrel; its ground floor is blank panels.

The court between the wings opens to the south-west on the map. A faceted bay
bulges from its back wall: glass on the fifth floor over a white bowl, ribbon
windows in its shade and the blue entrance at its foot. In front of it stands
the building's signature, a free-standing steel grid that fades from blue at
the ground through sea green to gold and orange along the top, with a railed
gangway over the door. 蒙民偉樓 reads down a gold panel between orange steel
columns on a concrete block at the mouth of the court.

The grid, the sign and the steps stand on the open court outside the traced
outline, so they carry no collision of their own.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 12
FLOORS = 5
PARAPET = 12
HEIGHT = PARAPET + FLOORS*STOREY
BAY = FLOORS*STOREY   # The faceted bay stops at the fifth floor's ceiling.
PORCH = 13            # The back door's canopy, one storey high.
GRID = 23             # The steel grid's distance from the court's back wall.
GRID_TOP = BAY + 2
GRID_LOW = 4*STOREY + 2  # Its first bay, against the south wing, stops lower.
GRID_BAYS = 9
GANGWAY = STOREY + 1
MOUTH = 56            # Depth of the court, to the tips of the wings.
RAMP = 44             # Along the court's mouth, between the steps and the sign.

TILE = "#dcddd7"
TILE_LIGHT = "#eeeee8"
JOINT = "#d2d4cd"
SLAB = "#c2c6c5"
COPING = "#f6f6f0"
RECESS = "#8d9497"
REVEAL = "#b3b8b8"
STAIN = "#c4c6c1"
GLASS = "#3d4a52"
GLASS_DARK = "#262e34"
GLASS_LIGHT = "#8aa3ad"
FRAME = "#1f262a"
BLINDS = ("#a99d7f", "#8f8a78", "#b5b09b", "#74818a")
BARS = "#a7adab"
LOUVRE = "#e6e7e2"
AC = "#f1f1ec"
AC_SHADE = "#9fa4a3"
FAN = "#646c6f"
BOWL_SHADE = "#a4aaab"
SOFFIT = "#697175"
DOOR_BLUE = "#274f8f"
DOOR_LIGHT = "#4c7fc0"
LED = "#ff4d3d"
WARM = "#f1d9a0"

ORANGE = "#f07f1e"
GOLD = "#e3ac34"
SEA = "#83c6ae"
BLUE = "#4d9fd2"
RAIL = "#d8dddc"
RAIL_SHADE = "#8c9698"

PANEL = "#d9b531"
PANEL_LIGHT = "#eccf5c"
PANEL_DARK = "#a8831f"
COLUMN_LIGHT = "#ffa245"
COLUMN_DARK = "#b9560f"
LETTER = "#33301f"
BLOCK = "#8f9290"
BLOCK_LIGHT = "#b0b3af"
BLOCK_DARK = "#676b6a"

PAVING = "#bcbcb2"
PAVING_JOINT = "#aaaaa1"
TREAD = "#cbcac0"
RISER = "#84857e"
BRICK = "#a8583f"
BRICK_LIGHT = "#c67a5b"
BRICK_DARK = "#7c3d2e"
LEAVES = ("#47703d", "#5f8a48", "#8a3f48", "#345a38", "#a65058")
GRASS = ("#8fa35c", "#9fb168", "#7f9552", "#a9a867")

DECK = "#9d9a85"
DECK_TONES = ("#a9a690", "#8f8c77", "#a39d80", "#8b8d78")
DECK_WALL = "#b4b5ab"
DECK_SHADE = "#7c7a69"
TANK = "#e9ebe8"
TANK_SHADE = "#a3a9aa"

# 蒙民偉樓 from 11-pixel MingLiU, trimmed to its strokes.
_GLYPHS = (
    ("..#....#..",
     "####..####",
     "..#....#..",
     "##########",
     "#........#",
     ".########.",
     "...#.#.#..",
     ".##.###...",
     "...#.#.#..",
     ".##.##..##"),
    (".########.",
     ".#......#.",
     ".########.",
     ".#...#....",
     ".#...#....",
     ".#########",
     ".#...#....",
     ".#....#..#",
     ".#.##..#.#",
     ".##.....##"),
    ("..#..#....",
     "..#######.",
     ".#...#..#.",
     ".#.#######",
     "##..#...#.",
     ".#..#...#.",
     ".#.#######",
     ".#..#.#...",
     ".#..######",
     ".#....#..."),
    (".#..#####.",
     ".#..#.#.#.",
     "##########",
     ".#..#.#.#.",
     ".##.#####.",
     "##..#.#.#.",
     "##.#######",
     ".#...#.#..",
     ".#....###.",
     ".#.###..#."),
)

# Corners of the traced outline in native pixels from the footprint's
# top-left. Followed from "west" in this order, south faces run left to right.
_CORNERS = {
    "west": (0.0, 65.2), "south_chin": (13.8, 81.0), "south_slot": (19.0, 77.0),
    "south_lip": (25.5, 84.5), "south_turn": (20.2, 88.8), "south_tip": (31.2, 102.8),
    "court_south": (75.2, 68.0), "bay_south": (96.0, 92.5), "bay_north": (122.5, 127.2),
    "court_north": (144.5, 154.8), "north_tip": (103.2, 190.0), "north_chin": (115.5, 204.2),
    "north_slot": (122.0, 199.0), "north_lip": (127.5, 205.5), "north_turn": (122.8, 210.0),
    "north": (135.8, 224.5), "back": (213.0, 161.0), "porch_north": (164.8, 91.2),
    "porch_south": (133.0, 63.6), "head": (79.5, 0.8),
}
# Visible faces of the main block, named after the corner they start from.
_FACES = {
    "west": "fin", "south_chin": "slot", "south_slot": "plain", "south_turn": "fin",
    "south_tip": "wing", "court_south": "pairs", "bay_south": "plain", "bay_north": "wide",
    "north_tip": "fin", "north_chin": "slot", "north_slot": "plain", "north_turn": "niche",
    "north": "end",
}


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _mix(a, b, t):
    a, b = pygame.Color(a), pygame.Color(b)
    t = max(0, min(1, t))
    return tuple(round(p+(q-p)*t) for p, q in zip(a[:3], b[:3]))


def _face_tone(a, b):
    """The court front takes the light; faces turned to the north-east dim."""
    normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
    return 1.0-.19*max(0, normal.x)-.02*max(0, -normal.x)


def _top(floor):
    """Texture row of the slab over ``floor``; floor 0 is the ground floor."""
    return PARAPET+(FLOORS-1-floor)*STOREY


# --- Wall textures: one column per screen pixel, row 0 at the coping. ---

def _mosaic(image, x0, x1, top, bottom, tone):
    """Small square tiles: a faint joint every third row, crossed by short
    uprights that shift each course so the sheared wall never looks ribbed."""
    image.fill(_tone(TILE, tone), (x0, top, x1-x0, bottom-top))
    joint = _tone(JOINT, tone)
    for y in range(top, bottom):
        if y % 3 == 2:
            image.fill(joint, (x0, y, x1-x0, 1))
            continue
        for x in range(x0, x1):
            if (x*3+(y//3)*5) % 11 == 0:
                image.set_at((x, y), joint)


def _finish(image, tone, rng, streaks=True):
    """Coping, rain streaks below it and the damp foot of the wall."""
    width, height = image.get_size()
    if streaks:
        for _ in range(width//6):
            x = rng.randrange(width)
            for y in range(2, 2+rng.randint(3, PARAPET-1)):
                if image.get_at((x, y))[:3] in (_tone(TILE, tone), _tone(JOINT, tone)):
                    image.set_at((x, y), _tone(STAIN, tone))
    image.fill(_tone(COPING, tone), (0, 0, width, 1))
    image.fill(_tone(TILE_LIGHT, tone), (0, 1, width, 1))
    image.fill(_tone(SLAB, tone*.9), (0, height-1, width, 1))


def _condenser(image, x, y, tone):
    image.fill(_tone(AC, tone), (x, y, 4, 3))
    image.fill(_tone(FAN, tone), (x+1, y+1, 2, 1))
    image.fill(_tone(AC_SHADE, tone), (x, y+3, 4, 1))


def _window(image, x, width, floor, tone, rng, *, ac=0.0, bars=False, tall=False):
    """A dark aluminium slider set deep in the wall over a sunk spandrel."""
    top = _top(floor)
    foot = top+(11 if tall else 8)
    image.fill(_tone(RECESS, tone), (x, top+1, width, 1))  # Shade under the head.
    image.fill(_tone(GLASS, tone), (x, top+2, width, foot-top-2))
    image.fill(_tone(GLASS_DARK, tone), (x, top+2, width, 1))
    if rng.random() < .3:
        image.fill(_tone(rng.choice(BLINDS), tone), (x+1, top+3, width-1, 2))
    elif rng.random() < .5:
        image.fill(_tone(GLASS_LIGHT, tone*.8), (x, top+3, 1, 2))
    image.fill(_tone(FRAME, tone), (x, top+5, width, 1))
    if bars:
        for c in range(x, x+width, 2):
            image.fill(_tone(BARS, tone), (c, top+2, 1, foot-top-2))
        image.fill(_tone(BARS, tone), (x, top+5, width, 1))
    if tall:
        return
    image.fill(_tone(TILE_LIGHT, tone), (x, foot, width, 1))
    image.fill(_tone(REVEAL, tone*.92), (x, foot+2, width, 1))
    if rng.random() < ac:
        _condenser(image, x, foot, tone)


def _fin(width, tone, rng, niche=False):
    """A blank mosaic fin with both outer corners chamfered off."""
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    _mosaic(image, 0, 2, 0, HEIGHT, tone*1.05)
    _mosaic(image, width-3, width, 0, HEIGHT, tone*.88)
    if niche:
        _niche(image, 0, max(3, width-5), tone, rng)
    _finish(image, tone, rng)
    return image


def _niche(image, x0, x1, tone, rng):
    """The ground-floor niche under its long concrete shelf."""
    top = _top(0)
    image.fill(_tone(COPING, tone), (x0, top-1, x1-x0, 1))
    image.fill(_tone(SLAB, tone), (x0, top, x1-x0, 1))
    image.fill(_tone(REVEAL, tone*.9), (x0, top+1, x1-x0, 8))
    image.fill(_tone(GLASS_DARK, tone), (x0+1, top+2, max(1, (x1-x0)//2), 6))
    image.fill(_tone(WARM, tone*.9), (x0+1, top+5, max(1, (x1-x0)//2), 2))
    image.fill(_tone(TILE_LIGHT, tone), (x0, top+9, x1-x0, 1))


def _slot(width, tone, rng):
    """The shaded slot between two fins: a window and a condenser per floor.

    Its back wall is lost behind the nearer fin, so the cheek that does face
    the viewer carries the windows."""
    image = pygame.Surface((width, HEIGHT))
    shade = tone*.8
    _mosaic(image, 0, width, 0, HEIGHT, shade)
    for floor in range(1, FLOORS):
        _window(image, 0, width, floor, shade, rng)
        if floor in (1, 2, 4):
            _condenser(image, 0, _top(floor)+8, tone*.96)
    _niche(image, 0, width, tone*.9, rng)
    _finish(image, shade, rng, streaks=False)
    return image


def _wing(width, tone, rng):
    """The south wing's court side: a chamfered corner, then five bays."""
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    _mosaic(image, 0, 4, 0, HEIGHT, tone*1.1)
    bays, start = 5, 6
    for k in range(bays):
        x = start+round(k*(width-start)/bays)
        size = round((width-start)/bays)-2
        for floor in range(2, FLOORS):
            _window(image, x, size, floor, tone, rng, ac=.55)
        _window(image, x, size, 1, tone, rng, bars=True)
        # Tall ground-floor lights over white louvred doors.
        _window(image, x, size, 0, tone, rng, tall=True)
        if k % 2:
            for y in range(_top(0)+6, _top(0)+11):
                image.fill(_tone(LOUVRE, tone*(1 if y % 2 else .82)), (x, y, size, 1))
    _finish(image, tone, rng)
    return image


def _pairs(width, tone, rng):
    """Left of the bay: two narrow lights on every floor."""
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    for x in (2, 8):
        if x+4 > width:
            continue
        for floor in range(FLOORS):
            _window(image, x, 4, floor, tone, rng, ac=.2 if floor else 0, tall=floor == 0)
    _finish(image, tone, rng)
    return image


def _wide(width, tone, rng):
    """Right of the bay: a blank panel, then one broad window per floor."""
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    size = min(8, width-8)
    if size >= 3:
        for floor in range(FLOORS):
            _window(image, width-size-5, size, floor, tone, rng,
                    ac=.6 if floor > 1 else 0, bars=floor == 1, tall=floor == 0)
    _finish(image, tone, rng)
    return image


def _end(width, tone, rng):
    """The north end: nine windows a floor over blank ground-floor panels."""
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    _mosaic(image, 0, 4, 0, HEIGHT, tone*1.1)
    _mosaic(image, width-4, width, 0, HEIGHT, tone*.93)
    columns, first, last = 9, 6, width-6
    for k in range(columns):
        x0 = first+round(k*(last-first)/columns)
        x1 = first+round((k+1)*(last-first)/columns)
        size = max(3, x1-x0-2)
        for floor in range(1, FLOORS):
            _window(image, x0, size, floor, tone, rng, ac=.28)
        top = _top(0)
        image.fill(_tone(RECESS, tone*1.1), (x0, top+1, size, 1))
        image.fill(_tone(SLAB, tone*1.02), (x0, top+2, size, 7))
        image.fill(_tone(TILE_LIGHT, tone), (x0+size-1, top+1, 1, 8))
        image.fill(_tone(GLASS_DARK, tone), (x0, top+10, size, 1))  # Cellar lights.
        if k in (0, 2, 3, 5):
            _condenser(image, x0+min(0, size-4), top+2, tone)
    _finish(image, tone, rng)
    return image


def _plain(width, tone, rng):
    image = pygame.Surface((width, HEIGHT))
    _mosaic(image, 0, width, 0, HEIGHT, tone)
    _finish(image, tone, rng)
    return image


_TEXTURES = {
    "fin": _fin, "slot": _slot, "wing": _wing, "pairs": _pairs, "wide": _wide, "end": _end,
    "plain": _plain, "niche": lambda width, tone, rng: _fin(width, tone, rng, niche=True),
}


def _bay(width, tone, rng):
    """One facet of the bay, BAY rows tall: glass over a white bowl, ribbon
    windows in its shade and the blue entrance screen on the ground floor."""
    image = pygame.Surface((width, BAY))
    _mosaic(image, 0, width, 0, BAY, tone)

    def row(color, top, height=1):
        image.fill(_tone(color, tone), (0, top, width, height))

    row(COPING, 0)
    # Fifth floor: tall panes between dark mullions at each facet's edge.
    row(FRAME, 3)
    row(GLASS, 4, 7)
    row(GLASS_LIGHT, 5)
    row(GLASS_DARK, 9, 2)
    for x in range(0, width):
        if (x*2+5) % 7 < 2:
            image.set_at((x, 6), _tone(GLASS_LIGHT, tone))
    image.fill(_tone(FRAME, tone), (0, 3, 1, 8))
    row(TILE_LIGHT, 11)
    # Fourth floor: the bowl turns under into shade.
    for k, y in enumerate(range(18, 22)):
        row(_mix(TILE, BOWL_SHADE, (k+1)/4), y)
    row(SOFFIT, 22, 2)
    # Third and second floors: ribbon windows set back below the bowl.
    for top, shade in ((24, .86), (36, .94)):
        image.fill(_tone(GLASS_DARK, tone*shade), (0, top, width, 2))
        image.fill(_tone(GLASS, tone*shade), (0, top+2, width, 4))
        image.fill(_tone(GLASS_LIGHT, tone*shade*.9), (width//2, top+3, 1, 2))
        for x in range(0, width, 4):
            image.fill(_tone(FRAME, tone), (x, top, 1, 6))
        image.fill(_tone(TILE_LIGHT, tone*shade), (0, top+6, width, 1))
        _mosaic(image, 0, width, top+7, top+12, tone*shade)
    # The entrance: a blue steel screen, lit inside, with a red LED ticker.
    top = BAY-STOREY
    row(SOFFIT, top, 1)
    row(FRAME, top+1, 2)
    for x in range(1, width-1):
        if rng.random() < .75:
            image.set_at((x, top+2), pygame.Color(LED))
    row(GLASS, top+3, 8)
    row(WARM, top+4, 2)
    row(GLASS_DARK, top+6)
    for x in range(0, width, 3):
        image.fill(_tone(DOOR_BLUE, tone), (x, top+3, 1, 8))
    row(DOOR_LIGHT, top+3)
    row(DOOR_BLUE, top+8)
    row(SLAB, BAY-1)
    return image


# --- Outline ---

def _canonical(rings):
    """Find the named corners whatever the path's start or winding.

    Returns the ring as a list from "west" and {name: index}, or None."""
    if not rings:
        return None
    ring = [pygame.Vector2(p) for p in max(rings, key=len)]
    found = {}
    for name, corner in _CORNERS.items():
        index = min(range(len(ring)), key=lambda i: ring[i].distance_squared_to(corner))
        if ring[index].distance_to(corner) > 1.5:
            return None
        found[name] = index
    size, start = len(ring), found["west"]
    if (found["south_chin"]-start) % size != 1:
        ring.reverse()
        found = {name: size-1-i for name, i in found.items()}
        start = found["west"]
    ring = ring[start:]+ring[:start]
    found = {name: (i-start) % size for name, i in found.items()}
    order = [found[name] for name in _CORNERS]
    # Only the bay and the rounded back porch have points between corners.
    gaps = {name: b-a for name, a, b in zip(_CORNERS, order, order[1:])}
    if order != sorted(order) or any(gaps[name] != 1 for name in _FACES if name != "bay_south"):
        return None
    return ring, found


def _split(mask, ring, corner):
    """The tall block, the lower bay and the low back porch as masks."""
    parts = []
    for first, last in (("bay_south", "bay_north"), ("porch_north", "porch_south")):
        area = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(area, "white", ring[corner[first]:corner[last]+1])
        parts.append(mask.overlap_mask(pygame.mask.from_surface(area), (0, 0)))
    bay, porch = parts
    main = mask.copy()
    main.erase(bay, (0, 0))
    main.erase(porch, (0, 0))
    # Raster crumbs along the two chords belong with the low part beside them.
    body = main.connected_component()
    main.erase(body, (0, 0))
    for crumb in main.connected_components():
        box = crumb.get_bounding_rects()[0].inflate(4, 4)
        near = min(parts, key=lambda part: -part.overlap_area(
            pygame.Mask(box.size, fill=True), box.topleft))
        near.draw(crumb, (0, 0))
    return body, bay, porch


# --- Roofs ---

def _erode(mask, radius=1):
    for _ in range(radius):
        inner = mask.copy()
        for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            inner = inner.overlap_mask(mask, offset)
        mask = inner
    return mask


def _main_roof(main, ring, corner, rng):
    """A weathered deck sunk behind the white parapet, with the plant on it."""
    roof = pygame.Surface(main.get_size(), pygame.SRCALPHA)
    inside = _erode(main, 3)
    deck = inside.overlap_mask(inside, (0, 5))  # The deck lies five pixels down.
    w, h = roof.get_size()
    plant = pygame.Surface((w, h), pygame.SRCALPHA)
    plant.fill(DECK)
    for _ in range(w*h//14):
        plant.fill(rng.choice(DECK_TONES), (rng.randrange(w), rng.randrange(h), rng.randint(1, 4), 1))
    along = (ring[corner["court_north"]]-ring[corner["court_south"]]).normalize()
    out = pygame.Vector2(-along.y, along.x)
    head = ring[corner["head"]]

    def at(v, d, z=0):
        p = head+along*v+out*d
        return p.x, p.y+5-z

    for v in range(14, 210, 17):
        pygame.draw.line(plant, "#938f79", at(v, 2), at(v, 98))
    # Damp moss along the shaded foot of the parapets.
    for _ in range(46):
        x, y = at(rng.uniform(4, 205), rng.uniform(3, 96))
        pygame.draw.ellipse(plant, rng.choice(("#85876a", "#8f8b70", "#7d8265")),
                            (x-4, y-2, rng.randint(5, 10), rng.randint(2, 4)))

    def curb(v0, v1, d0, d1, rise):
        """A low white upstand around a sunken light well."""
        shadow = [at(v0, d0), at(v1+3, d0), at(v1+3, d1), at(v0, d1+1)]
        pygame.draw.polygon(plant, DECK_SHADE, shadow)
        base = [at(v0, d0), at(v1, d0), at(v1, d1), at(v0, d1)]
        top = [at(v0, d0, rise), at(v1, d0, rise), at(v1, d1, rise), at(v0, d1, rise)]
        pygame.draw.polygon(plant, "#c3c5bf", [top[0], top[1], base[1], base[2], base[3], top[3]])
        pygame.draw.polygon(plant, "#aaaca5", [top[1], base[1], base[2], top[2]])
        pygame.draw.polygon(plant, COPING, top)
        pygame.draw.polygon(plant, "#6f6e60", [at(v0+2.5, d0+2.5, rise), at(v1-2.5, d0+2.5, rise),
                                               at(v1-2.5, d1-2.5, rise), at(v0+2.5, d1-2.5, rise)])
        pygame.draw.polygon(plant, "#8d8b78", [at(v0+5, d0+3.5, rise-1), at(v1-3, d0+3.5, rise-1),
                                               at(v1-3, d1-3, rise-1), at(v0+5, d1-3, rise-1)])

    curb(55, 84, 14, 35, 4)
    curb(125, 153, 12, 35, 4)
    # Two stainless water tanks between the light wells.
    for v in (95, 111):
        x, y = (round(c) for c in at(v, 19))
        pygame.draw.ellipse(plant, DECK_SHADE, (x-4, y-3, 14, 8))
        pygame.draw.rect(plant, TANK_SHADE, (x-6, y-9, 12, 9))
        pygame.draw.ellipse(plant, TANK_SHADE, (x-6, y-4, 12, 7))
        pygame.draw.rect(plant, TANK, (x-5, y-9, 4, 10))
        pygame.draw.rect(plant, "#c6cbcb", (x-1, y-9, 3, 11))
        pygame.draw.ellipse(plant, "#d3d8d7", (x-6, y-13, 12, 8))
        pygame.draw.ellipse(plant, COPING, (x-4, y-12, 6, 4))
    # The round pier over the south wing, by the astronomy club's deck.
    x, y = (round(c) for c in at(20, 26))
    pygame.draw.ellipse(plant, DECK_SHADE, (x-6, y-4, 16, 11))
    pygame.draw.ellipse(plant, "#b9bbb4", (x-8, y-5, 15, 11))
    pygame.draw.ellipse(plant, COPING, (x-8, y-8, 15, 11))
    pygame.draw.ellipse(plant, "#83816e", (x-5, y-6, 9, 7))

    main.to_surface(roof, setcolor=COPING, unsetcolor=None)
    inside.to_surface(roof, setcolor=DECK_WALL, unsetcolor=None)
    _erode(inside).to_surface(roof, setcolor="#a5a69c", unsetcolor=None)
    deck.to_surface(roof, setsurface=plant, setcolor=None, unsetcolor=None)
    # The parapet's shadow on the deck, and a crisp outer arris.
    shade = deck.copy()
    shade.erase(deck, (0, 1))
    shade.to_surface(roof, setcolor=DECK_SHADE, unsetcolor=None)
    rim = main.copy()
    rim.erase(_erode(main), (0, 0))
    rim.to_surface(roof, setcolor="#d3d6d2", unsetcolor=None)
    return roof


def _low_roof(mask, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    mask.to_surface(roof, setcolor="#d3d6d2", unsetcolor=None)
    _erode(mask).to_surface(roof, setcolor=COPING, unsetcolor=None)
    inner = _erode(mask, 3)
    inner.to_surface(roof, setcolor="#adac9f", unsetcolor=None)
    box = inner.get_bounding_rects()
    for rect in box:
        for _ in range(rect.w*rect.h//12):
            p = rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom)
            if inner.get_at(p):
                roof.set_at(p, pygame.Color(rng.choice(("#9f9e90", "#b9b8ab"))))
    return roof


# --- The steel grid and the sign ---

def _steel(u, z):
    """Paint of the grid at ``u`` (0 to 1 from the south wing) and height z."""
    low = _mix(BLUE, SEA, (z-STOREY)/(GRID_TOP-1.7*STOREY))
    if u < .38:
        warm = ORANGE
    elif u < .6:
        warm = GOLD
    else:
        return low
    if u < .09:
        return low
    return _mix(low, warm, (z-(GRID_TOP-15))/4)


def _sign():
    """The gold panel between orange steel columns on its concrete block."""
    glyph_w, pitch = len(_GLYPHS[0][0]), len(_GLYPHS[0])+1
    panel = len(_GLYPHS)*pitch+4
    block, gap = 11, 4
    width = glyph_w+14
    image = pygame.Surface((width, panel+gap+block), pygame.SRCALPHA)
    foot = image.get_height()
    # Two tiers of rough concrete.
    image.fill(BLOCK_DARK, (0, foot-5, width, 5))
    image.fill(BLOCK, (0, foot-5, width-5, 5))
    image.fill(BLOCK_LIGHT, (0, foot-6, width, 1))
    image.fill(BLOCK_DARK, (2, foot-block, width-4, 5))
    image.fill(BLOCK, (2, foot-block, width-8, 5))
    image.fill(BLOCK_LIGHT, (2, foot-block, width-4, 1))
    rng = Random(7)
    for _ in range(26):
        x, y = rng.randrange(3, width-6), rng.randrange(foot-block+1, foot)
        if image.get_at((x, y))[:3] == pygame.Color(BLOCK)[:3]:
            image.set_at((x, y), pygame.Color(rng.choice(("#858886", "#9b9e9b", "#7b7f7d"))))
    # The panel hangs clear of the block; a shorter column shows beneath it.
    left = (width-glyph_w)//2-1
    image.fill(COLUMN_DARK, (width//2-1, 8, 3, foot-block-8))
    image.fill(PANEL, (left, 1, glyph_w+2, panel-1))
    image.fill(PANEL_LIGHT, (left, 1, glyph_w+2, 1))
    image.fill(PANEL_DARK, (left, panel-1, glyph_w+2, 1))
    for x, top in ((left-5, 2), (left-2, 0), (left+glyph_w+2, 3)):
        image.fill(ORANGE, (x, top, 3, foot-block-top))
        image.fill(COLUMN_LIGHT, (x, top, 1, foot-block-top))
        image.fill(COLUMN_DARK, (x+2, top, 1, foot-block-top))
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    image.set_at((left+1+x, 3+g*pitch+y), pygame.Color(LETTER))
    return image


def mong_props(shape, rings, mask):
    found = _canonical(rings)
    if found is None:
        return []
    ring, corner = found
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    building = ("building", shape.id)
    props = []

    def emit(image, x, y, foot, kind="building-wall", occluder=building):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, occluder))

    main, bay, porch = _split(mask, ring, corner)

    def walls(part, faces, height):
        """Stand textures on every bottom pixel of ``part``, each taking the
        column of the face whose ground line passes closest."""
        bottom = part.copy()
        bottom.erase(part, (0, -1))
        columns = {}
        w, h = part.get_size()
        for x in range(w):
            for y in range(h):
                if not bottom.get_at((x, y)):
                    continue
                best = None
                for index, (a, b, texture) in enumerate(faces):
                    x0, width = round(a.x), texture.get_width()
                    i = min(width-1, max(0, x-x0))
                    foot = a.y+(b.y-a.y)*(i+.5)/width
                    cost = abs(foot-(y+1))+3*abs(x-x0-i)
                    if best is None or cost < best[0]:
                        best = (cost, index, i)
                columns.setdefault(best[1], []).append((x, y+1, best[2]))
        for index, cells in sorted(columns.items()):
            texture = faces[index][2]
            groups = [[cells[0]]]
            for cell in cells[1:]:
                last = groups[-1][-1]
                if cell[0] == last[0]+1 and abs(cell[1]-last[1]) <= 3 and len(groups[-1]) < 4:
                    groups[-1].append(cell)
                else:
                    groups.append([cell])
            for group in groups:
                left = group[0][0]
                top = min(foot for _, foot, _ in group)-height
                low = max(foot for _, foot, _ in group)
                strip = pygame.Surface((group[-1][0]-left+1, low-top), pygame.SRCALPHA)
                for x, foot, i in group:
                    strip.blit(texture, (x-left, foot-height-top), (i, 0, 1, height))
                # A recessed wall never paints through the raised roof.
                visible = pygame.mask.from_surface(strip)
                visible.erase(main, (-left, -(top+HEIGHT)))
                if visible.count():
                    visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
                    emit(strip, left, top, group[len(group)//2][1])

    def facade(a, b, build, name):
        width = max(1, round(b.x)-round(a.x))
        return a, b, build(width, _face_tone(a, b), Random(seed_for((shape.id, name))))

    names = list(_CORNERS)
    walls(main, [facade(ring[corner[name]], ring[corner[names[names.index(name)+1]]],
                        _TEXTURES[kind], name) for name, kind in _FACES.items()], HEIGHT)
    facets = ring[corner["bay_south"]:corner["bay_north"]+1]
    walls(bay, [facade(a, b, _bay, f"bay-{round(a.x)}") for a, b in zip(facets, facets[1:])
                if round(b.x) > round(a.x)], BAY)

    def roof(image, height):
        for y in range(0, image.get_height(), 3):
            row = image.subsurface((0, y, image.get_width(), min(3, image.get_height()-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y+box.y-height, y+box.bottom, "building-roof")

    roof(_main_roof(main, ring, corner, Random(seed_for((shape.id, "roof")))), HEIGHT)
    roof(_low_roof(bay, Random(seed_for((shape.id, "bay-roof")))), BAY)
    roof(_low_roof(porch, Random(seed_for((shape.id, "porch")))), PORCH)

    # Everything in the court is drawn in plan coordinates: u along the back
    # wall from the south wing, d out from it and z up.
    base, end = ring[corner["court_south"]], ring[corner["court_north"]]
    length = base.distance_to(end)
    along = (end-base)/length
    out = pygame.Vector2(-along.y, along.x)
    pad, lift = 24, HEIGHT+24
    w, h = mask.get_size()
    ink = pygame.Surface((w+2*pad, h+lift+pad), pygame.SRCALPHA)

    def ground(u, d):
        return base+along*u+out*d

    def point(u, d, z=0):
        p = ground(u, d)
        return math.floor(p.x+pad+.5), math.floor(p.y-z+lift+.5)

    def quad(color, *corners):
        pygame.draw.polygon(ink, color, [point(*c) for c in corners])

    def line(color, a, b, width=1):
        pygame.draw.line(ink, color, point(*a), point(*b), width)

    def beam(color, a, b):
        """A line whose steep run on screen stays joined from pixel to pixel."""
        (x0, y0), (x1, y1) = point(*a), point(*b)
        for x in range(x0, x1+1):
            ya = y0+(y1-y0)*(x-x0)/max(1, x1-x0)
            yb = y0+(y1-y0)*(min(x1, x+1)-x0)/max(1, x1-x0)
            ink.fill(color, (x, round(ya), 1, max(1, round(yb)-round(ya))))

    def flush(occluder, kind, foot_of, step=3):
        """Cut the canvas into columns, each sorted at its own ground line."""
        box = ink.get_bounding_rect()
        for x in range(box.left, box.right, step):
            col = pygame.Rect(x, box.top, min(step, box.right-x), box.h)
            rect = ink.subsurface(col).get_bounding_rect().move(col.topleft)
            if rect:
                emit(ink.subsurface(rect).copy(), rect.x-pad, rect.y-lift,
                     foot_of(rect.centerx-pad), kind, occluder)
        ink.fill((0, 0, 0, 0), box)

    def foot_line(d, nudge=0.0):
        a, b = ground(0, d), ground(length, d)
        return lambda x: a.y+(b.y-a.y)*max(0, min(1, (x-a.x)/(b.x-a.x)))+nudge

    _court(shape, mask, ink, point, quad, line, emit, pad, lift, length)

    # Brick planters under the south wing's louvred doors.
    planter = Random(seed_for((shape.id, "planter")))
    for d0, d1 in ((27, 35), (38, 49)):
        quad(BRICK_DARK, (5, d0, 0), (5, d1, 0), (5, d1, 4), (5, d0, 4))
        quad(BRICK, (0, d1, 0), (5, d1, 0), (5, d1, 4), (0, d1, 4))
        quad(BRICK_LIGHT, (0, d0, 4), (5, d0, 4), (5, d1, 4), (0, d1, 4))
        for _ in range(round((d1-d0)*4)):
            x, y = point(planter.uniform(1, 4.5), planter.uniform(d0+1, d1-1), 4+planter.uniform(0, 7))
            ink.fill(planter.choice(LEAVES), (x, y, planter.randint(1, 2), planter.randint(1, 2)))
        near = ground(5, d1).y
        flush(("mong-planter", shape.id, d0), "building-garden", lambda x, y=near: y)

    steel = ("mong-grid", shape.id)
    posts = [length*k/GRID_BAYS for k in range(GRID_BAYS+1)]

    def height_at(u):
        return GRID_LOW if u < posts[1]-.1 else GRID_TOP

    # Gratings and their rails hang behind the grid, over the door and the top.
    for z, depth, color, first in ((GANGWAY, 6, "#5f8fa8", 1), (GRID_TOP, 8, None, 1)):
        u0, u1 = posts[first], length
        if color:
            quad(color, (u0, GRID, z), (u1, GRID, z), (u1, GRID-depth, z), (u0, GRID-depth, z))
        for k in range(first, len(posts)):
            for u in (posts[k], (posts[k]+posts[min(k+1, GRID_BAYS)])/2):
                line(_steel(u/length, z), (u, GRID, z), (u, GRID-depth, z))
        rail = GRID-depth if z == GRID_TOP else GRID
        for u in posts[first:]:
            line(RAIL_SHADE, (u, rail, z), (u, rail, z+4))
        beam(RAIL, (u0, rail, z+5), (u1, rail, z+5))
        flush(steel, "building-grid", foot_line(GRID, -1))

    # The grid itself: beams first, posts across them.
    for z in range(GANGWAY-6, GRID_TOP+1, 8):
        for k in range(GRID_BAYS):
            u0, u1 = posts[k], posts[k+1]
            if z > height_at(u0):
                continue
            beam(_steel((u0+u1)/2/length, z), (u0, GRID, z), (u1, GRID, z))
    for k in range(GRID_BAYS):
        u0, u1, z = posts[k], posts[k+1], height_at(posts[k])
        color = _steel((u0+u1)/2/length, z)
        beam(_tone(color, .72), (u0, GRID, z-1), (u1, GRID, z-1))
        beam(color, (u0, GRID, z), (u1, GRID, z))
        beam(color, (u0, GRID, z+1), (u1, GRID, z+1))
        # The gangway's deep channel over the door.
        beam(_tone(BLUE, .72), (u0, GRID, GANGWAY-2), (u1, GRID, GANGWAY-2))
        beam(BLUE, (u0, GRID, GANGWAY-1), (u1, GRID, GANGWAY-1))
        beam(BLUE, (u0, GRID, GANGWAY), (u1, GRID, GANGWAY))
    for k, u in enumerate(posts):
        top = height_at(u) if k else GRID_LOW
        for z in range(0, top, 2):
            color = _steel((u+.5)/length, z)
            x, y = point(u, GRID, z)
            ink.fill(color, (x, y-2, 1, 3))
            ink.fill(_tone(color, .68), (x+1, y-2, 1, 3))
    flush(steel, "building-grid", foot_line(GRID))

    # Stainless handrails down both sides of the ramp.
    for u in (RAMP-1, RAMP+11):
        a, b = MOUTH-9, MOUTH+6
        for d in (a, (a+b)/2, b):
            line(RAIL_SHADE, (u, d, 0), (u, d, 5))
        line(RAIL, (u, a, 6), (u, b, 6))
        near, far = ground(u, b), ground(u, a)
        flush(("mong-rail", shape.id, u), "building-garden",
              lambda x, p=near, q=far: p.y+(q.y-p.y)*max(0, min(1, (x-p.x)/(q.x-p.x))))

    # The sign, upright at the mouth of the court beside the ramp.
    sign = _sign()
    spot = ground(84, MOUTH+6)
    emit(sign, round(spot.x)-sign.get_width()//2, round(spot.y)-sign.get_height()+2, spot.y+1,
         "building-sign", ("mong-sign", shape.id))
    return props


def _court(shape, mask, ink, point, quad, line, emit, pad, lift, length):
    """Flat paving, steps, ramp and grass at the mouth of the court.

    All of it lies on the ground: sorted at its far edge, it stays behind
    every wall, post and walker standing on it and never fades for them."""
    rng = Random(seed_for((shape.id, "court")))
    steps = MOUTH-8
    quad(PAVING, (0, 0), (length, 0), (length, steps), (0, steps))
    for d in range(6, steps, 7):
        line(PAVING_JOINT, (0, d), (length, d))
    for u in range(8, round(length), 9):
        line(PAVING_JOINT, (u, 0), (u, steps))
    for k in range(4):
        d = steps+k*3
        quad(_tone(TREAD, 1-.03*k), (6, d), (RAMP-2, d), (RAMP-2, d+3.4), (6, d+3.4))
    for k in range(1, 5):
        d = steps+k*3
        quad(RISER, (6, d-.6), (RAMP-2, d-.6), (RAMP-2, d+.6), (6, d+.6))
    quad("#d3d2c8", (RAMP, steps-2), (RAMP+10, steps-2), (RAMP+10, steps+14), (RAMP, steps+14))
    for u in (RAMP-1, RAMP+11):
        line(BLOCK, (u, steps-2), (u, steps+14), 2)
        line(BLOCK_LIGHT, (u, steps-2), (u, steps+14))
    # A patch of thin grass runs from the sign to the north wing.
    quad(GRASS[0], (RAMP+24, 34), (length, 34), (length, steps+16), (RAMP+24, steps+16))
    quad(BLOCK_LIGHT, (RAMP+22, 33), (RAMP+24, 33), (RAMP+24, steps+16), (RAMP+22, steps+16))
    for _ in range(230):
        x, y = point(rng.uniform(RAMP+26, length-1), rng.uniform(35, steps+15))
        ink.fill(rng.choice(GRASS[1:]), (x, y, rng.randint(1, 2), 1))
    box = ink.get_bounding_rect()
    open_ground = pygame.mask.Mask(ink.get_size(), fill=True)
    open_ground.erase(mask, (pad, lift))
    open_ground.to_surface(ink, setcolor=None, unsetcolor=(0, 0, 0, 0))
    emit(ink.subsurface(box).copy(), box.x-pad, box.y-lift, box.y-lift-1,
         "building-ground", ("mong-court", shape.id))
    ink.fill((0, 0, 0, 0), box)
