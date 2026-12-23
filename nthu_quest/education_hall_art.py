"""教育館: the 1973 Engineering Building I, seen from its rear car park.

Front and corner photos, and the building's history:
https://attractions.site.nthu.edu.tw/p/16-1515-186971.php?Lang=en
Rear and south-west corner: Google Street View, July 2017, and a visitor's
panorama of the car park, 2026. Roof: Google satellite view.

The campus map's south is roughly the real north-east, so the sign and the
entrance porch are on the hidden side and the game looks at the back. Three
storeys of rough grey render and smooth pale bands run between pilasters with
white downpipes, under a deep concrete eave on projecting beams. The top floor
sits behind white bars and the ground-floor condensers stand on the paving.
A flat canopy, twice as wide as the cream lobby beneath it, shelters a pair of
brick-red doors.

An open concrete stair with blue railings climbs the west side to a corrugated
shelter on the roof. The roof has a glazed atrium with brown slatted panels in
pale paths around it, two ribbed sheds, a stair hut and a white water tank.
East of the hall are a lean-to and the 陽光走廊 pavilion, both one storey high.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


EAVE = 4
STOREY = 16           # Pale band 4, window 6, rough spandrel 5, slab groove 1.
FLOORS = 3
HEIGHT = EAVE + FLOORS*STOREY
BAY = 16
PILASTER = 2
RAIL = 5              # The steel railing standing on the roof edge.
CANOPY = 20           # Top of the porch canopy, level with the first slab.
SLAB = 4              # Its thickness, and that of the eave.
LOBBY = 20            # Width of the enclosed lobby under the canopy.
LANDINGS = (14, 30, 46)
STAIR = LANDINGS[-1]
SHELTER = HEIGHT+10   # Corrugated sheet over the head of the open stair.
LOW = 15              # The one-storey pavilion and lean-tos.

BAND = "#dad7ca"
BAND_SHADE = "#bbb8ab"
RENDER = "#a8a597"
RENDER_LIGHT = "#b9b6a7"
RENDER_DARK = "#928f82"
GROOVE = "#767469"
PILLAR = "#cdcabd"
PILLAR_SHADE = "#8d8a7e"
PIPE = "#f1efe7"
CONCRETE = "#e2dfd4"
CONCRETE_LIGHT = "#f2f0e6"
CONCRETE_SHADE = "#b3b0a3"
STAIN = "#918e82"
SOFFIT = "#55554f"
FRAME = "#ecebe4"
GLASS = "#3d4b50"
GLASS_DARK = "#2b3639"
GLASS_LIGHT = "#7f979b"
CURTAINS = ("#b9b29b", "#8d9c97", "#c9c3b0", "#75868a")
BAR = "#d3d4cd"
AC = "#efefe8"
AC_SHADE = "#a3a59e"
FAN = "#686f70"
BRICK = "#a35f4c"
BRICK_LIGHT = "#bd7a63"
BRICK_DARK = "#7c4438"
HEDGE = ("#4d6a3c", "#5f7a3e", "#7f924c", "#425c37")
HEDGE_RED = "#93563f"
SIGN = "#2d62ad"
SIGN_TEXT = "#dfe9f4"
LOBBY_WALL = "#cbc1a6"
LOBBY_SHADE = "#a69d85"
DOOR = "#8b3a33"
DOOR_DARK = "#63272a"
DOOR_LIGHT = "#b45a4b"
BLUE = "#31508f"
BLUE_LIGHT = "#5674b1"
BLUE_DARK = "#223660"
VOID = "#43474a"
TREAD = "#8f8f87"
ROOF = "#c6c1b3"
ROOF_LIGHT = "#d3cfc2"
ROOF_STAIN = "#aca798"
ROOF_SHADOW = "#8f8b7f"
RAILING = "#6b8083"
RAILING_LIGHT = "#a8b9b7"
PANEL = "#70574a"
PANEL_LIGHT = "#8c7161"
PANEL_DARK = "#4d3c35"
STEEL = "#5a6064"
SKYLIGHT = "#24363c"
SKYLIGHT_LIGHT = "#37505a"
SKYLIGHT_GLINT = "#6d8b92"
SHED = "#7b6052"
SHED_LIGHT = "#937668"
SHED_DARK = "#56433a"
DECK = "#a89e8f"
DECK_LIGHT = "#bab1a2"
DECK_DARK = "#7f776b"
SHEET = "#ddd2bb"
SHEET_SHADE = "#b9ad95"
AWNING = "#5c6364"
AWNING_LIGHT = "#757d7d"
PAVILION = "#cfccc0"
PAVILION_WALL = "#e2ddcf"

# Corners of the traced outline in native pixels from the footprint's top-left.
_LANDMARKS = {
    "nw": (10.5, 7.5), "ne": (216, .5), "se": (227, 231), "sw": (19, 236.5),
    "stair_n": (1, 146.5), "stair_s": (1, 202.5), "stair_se": (17.5, 202), "stair_ne": (15.5, 146.5),
    "porch_nw": (105, 233.5), "porch_sw": (106, 258), "porch_se": (141, 257), "porch_ne": (140.5, 231.5),
    "lean_nw": (217.5, 58.5), "lean_ne": (229.5, 57.5), "lean_se": (234, 144), "lean_sw": (221, 144),
    "store_nw": (222.5, 156), "store_ne": (230, 156.5), "store_se": (230.5, 169.5), "store_sw": (217, 171),
    "pavilion_nw": (235, 149), "pavilion_sw": (239.2, 222.2),
    "pavilion_se": (271, 219), "pavilion_ne": (266.2, 148.2),
}
# Each low neighbour, and the way every one of its corners moves outwards from
# the hall, so that rounding never leaves the hall a fringe of its pixels.
_PARTS = {
    "stair": {"n": (-3, -3), "s": (-3, 3), "se": (0, 3), "ne": (0, -3)},
    "porch": {"nw": (-3, 2), "sw": (-3, 3), "se": (3, 3), "ne": (3, 2)},
    "lean": {"nw": (0, -3), "ne": (3, -3), "se": (3, 3), "sw": (0, 3)},
    "store": {"nw": (0, -3), "ne": (3, -3), "se": (3, 3), "sw": (0, 3)},
    "pavilion": {"nw": (-3, -3), "sw": (-3, 3), "se": (3, 3), "ne": (3, -3)},
}


def _corners(rings):
    """Named corners of the traced outline, or None if the map has changed."""
    points = [p for ring in rings for p in ring]
    if len(rings) != 2 or not points:
        return None
    found = {}
    for name, target in _LANDMARKS.items():
        nearest = min(points, key=lambda p: p.distance_squared_to(target))
        if nearest.distance_to(target) > 2:
            return None
        found[name] = nearest
    return found


def _parts(corner, footprint):
    """Split the footprint into the three-storey hall and its low neighbours."""
    parts, hall = {}, footprint.copy()
    for part, moves in _PARTS.items():
        outline = [corner[f"{part}_{name}"]+pygame.Vector2(move) for name, move in moves.items()]
        stencil = pygame.Surface(footprint.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(stencil, "white", outline)
        parts[part] = hall.overlap_mask(pygame.mask.from_surface(stencil), (0, 0))
        hall.erase(parts[part], (0, 0))
    # Behind the porch the rear wall keeps the ground line it has either side.
    porch = parts["porch"]
    box = porch.get_bounding_rects()[0]
    for beside, columns in ((box.left-1, range(box.left, box.centerx)),
                            (box.right, range(box.centerx, box.right))):
        ground = max(y for y in range(hall.get_size()[1]) if hall.get_at((beside, y)))
        for x in columns:
            for y in range(ground-6, ground+7):
                if footprint.get_at((x, y)):
                    hall.set_at((x, y), y <= ground)
                    porch.set_at((x, y), y > ground)
    parts["hall"] = hall
    # The eave runs straight past the recess in the east wall.
    stencil = pygame.Surface(footprint.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(stencil, "white", [
        corner["lean_sw"]-pygame.Vector2(6, 4), corner["lean_sw"]-pygame.Vector2(0, 4),
        corner["se"]-pygame.Vector2(1, 30), corner["se"]-pygame.Vector2(12, 30)])
    parts["roof"] = hall.copy()
    parts["roof"].draw(pygame.mask.from_surface(stencil), (0, 0))
    return parts


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _speckle(image, rect, colors, rng, share):
    rect = pygame.Rect(rect)
    for _ in range(round(rect.w*rect.h*share)):
        image.fill(rng.choice(colors), (rng.randrange(rect.left, rect.right),
                                        rng.randrange(rect.top, rect.bottom), rng.randint(1, 2), 1))


# --- The rear wall ---------------------------------------------------------

def _slider(image, x, y, rng):
    """Four sliding panes in white aluminium, curtains drawn behind some."""
    image.fill(FRAME, (x, y, 13, 6))
    for pane in range(4):
        left = x+1+pane*3
        image.fill(GLASS, (left, y+1, 2, 4))
        image.fill(GLASS_DARK, (left, y+1, 2, 1))
        if rng.random() < .4:
            image.fill(rng.choice(CURTAINS), (left+rng.randrange(2), y+2, 1, 3))
        elif rng.random() < .5:
            image.set_at((left, y+2), GLASS_LIGHT)


def _barred(image, x, y):
    """The same window behind a security grille of white steel bars."""
    image.fill(GLASS_DARK, (x, y, 13, 6))
    image.fill(GLASS, (x, y+3, 13, 2))
    for column in range(x, x+13, 2):
        image.fill(BAR, (column, y, 1, 6))
    image.fill(BAR, (x, y, 13, 1))
    image.fill(BAND_SHADE, (x, y+5, 13, 1))


def _condenser(image, x, y, bracket=False):
    image.fill(AC, (x, y, 6, 4))
    image.fill(AC_SHADE, (x+5, y, 1, 4))
    image.fill(FAN, (x+1, y+1, 2, 2))
    image.set_at((x+1, y+1), AC_SHADE)
    image.fill(RENDER_DARK if bracket else GROOVE, (x, y+4, 6, 1))


def _planter(image, x0, x1, rng):
    """A clipped hedge in a low red-brick planter, by the west corner."""
    for x in range(x0, x1):
        top = HEIGHT-7-(x//3 % 2)-(x//7 % 2)
        for y in range(top, HEIGHT-3):
            image.set_at((x, y), rng.choice(HEDGE[1:3] if y == top else HEDGE))
        if rng.random() < .12:
            image.set_at((x, top+1), HEDGE_RED)
    image.fill(BRICK_LIGHT, (x0, HEIGHT-3, x1-x0, 1))
    image.fill(BRICK, (x0, HEIGHT-2, x1-x0, 2))
    for y in (HEIGHT-2, HEIGHT-1):
        for x in range(x0+(y % 2)*2, x1, 4):
            image.set_at((x, y), BRICK_DARK)


def _parking_sign(image, x):
    """The blue car-park notice on its two posts."""
    y = HEIGHT-14
    image.fill(STEEL, (x+1, y+6, 1, 8))
    image.fill(STEEL, (x+7, y+6, 1, 8))
    image.fill(SIGN, (x, y, 9, 7))
    for row, columns in ((1, (1, 2, 4, 5, 7)), (3, (1, 3, 4, 6, 7)), (5, (2, 3, 4, 5, 6))):
        for column in columns:
            image.set_at((x+column, y+row), SIGN_TEXT)


def _rear(width, porch, rng):
    """The south wall; ``porch`` is the column range shaded by its canopy."""
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    bays = max(1, round(width/BAY))
    edges = [round(i*width/bays) for i in range(bays+1)]
    planter = edges[4]
    for floor in range(FLOORS):
        top = EAVE+floor*STOREY
        image.fill(BAND, (0, top, width, 4))
        image.fill(BAND_SHADE, (0, top, width, 1))
        image.fill(RENDER, (0, top+4, width, 11))
        _speckle(image, (0, top+10, width, 5), (RENDER_LIGHT, RENDER_DARK, RENDER), rng, .4)
        image.fill(RENDER_LIGHT, (0, top+10, width, 1))
        image.fill(GROOVE, (0, top+15, width, 1))
        for bay, left in enumerate(edges[:-1]):
            x = left+PILASTER+(edges[bay+1]-left-PILASTER-13)//2
            if floor == 0 or bay < 4:
                _barred(image, x, top+4)
            else:
                _slider(image, x, top+4, rng)
            # Rain streaks down the rough render from the window corners.
            for column in (x, x+12):
                if rng.random() < .5:
                    image.fill(RENDER_DARK, (column, top+10, 1, rng.randint(2, 5)))
    for bay, left in enumerate(edges):
        x = min(left, width-PILASTER)
        image.fill(PILLAR, (x, EAVE, PILASTER, HEIGHT-EAVE))
        image.fill(PILLAR_SHADE, (x+PILASTER-1, EAVE, 1, HEIGHT-EAVE))
        if bay % 2 == 0:
            image.fill(PIPE, (x, EAVE+3, 1, HEIGHT-EAVE-3))
            for y in range(EAVE+8, HEIGHT-2, 11):
                image.set_at((x, y), PILLAR_SHADE)
    # The eave overhangs: its fascia, its deep shadow and the beams beneath.
    image.fill(CONCRETE, (0, 0, width, EAVE))
    image.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    image.fill(CONCRETE_SHADE, (0, EAVE-1, width, 1))
    for _ in range(width//9):
        image.fill(rng.choice((CONCRETE_SHADE, STAIN)), (rng.randrange(width), 1, 1, rng.randint(1, 2)))
    image.fill(SOFFIT, (0, EAVE, width, 3))
    image.fill(_tone(BAND, .72), (0, EAVE+3, width, 1))
    for left in edges:
        x = min(max(0, left-1), width-3)
        image.fill(BAND_SHADE, (x, EAVE, 3, 2))
        image.fill(CONCRETE_LIGHT, (x, EAVE, 3, 1))
    # A condenser or two per floor on brackets, and a row along the paving.
    for bay, left in enumerate(edges[:-1]):
        x = left+PILASTER+rng.randrange(1, 7)
        if rng.random() < .3:
            _condenser(image, x, EAVE+STOREY+11, bracket=True)
        if left >= planter and not porch[0]-7 < x < porch[1] and rng.random() < .85:
            _condenser(image, x, HEIGHT-5)
    _planter(image, 0, planter-3, rng)
    _parking_sign(image, edges[2]+6)
    _parking_sign(image, edges[3]+2)
    shade = pygame.Surface((porch[1]-porch[0], CANOPY-SLAB))
    shade.fill((150, 152, 160))
    image.blit(shade, (porch[0], HEIGHT-CANOPY+SLAB), special_flags=pygame.BLEND_RGB_MULT)
    return image


def _flank():
    """One shaded column of the side walls, whose slight slant shows a sliver."""
    image = pygame.Surface((1, HEIGHT), pygame.SRCALPHA)
    image.fill(_tone(RENDER, .78))
    for floor in range(FLOORS):
        top = EAVE+floor*STOREY
        image.fill(_tone(BAND, .78), (0, top, 1, 4))
        image.fill(GLASS, (0, top+4, 1, 6))
        image.fill(_tone(GROOVE, .85), (0, top+15, 1, 1))
    image.fill(CONCRETE_SHADE, (0, 0, 1, EAVE))
    image.fill(SOFFIT, (0, EAVE, 1, 3))
    return image


# --- The porch, the open stair and the low neighbours ----------------------

def _lobby():
    """The cream lobby: one barred window and a pair of brick-red doors."""
    height = CANOPY-SLAB
    image = pygame.Surface((LOBBY, height), pygame.SRCALPHA)
    image.fill(LOBBY_WALL)
    image.fill(LOBBY_SHADE, (0, 0, LOBBY, 3))
    image.fill(_tone(LOBBY_SHADE, .8), (0, 0, LOBBY, 1))
    image.fill(_tone(LOBBY_WALL, 1.08), (0, 3, 1, height-3))
    image.fill(LOBBY_SHADE, (LOBBY-1, 0, 1, height))
    image.fill(STAIN, (0, height-1, LOBBY, 1))
    image.fill(FRAME, (2, 5, 7, 6))
    image.fill(GLASS_DARK, (3, 6, 5, 4))
    for x in (4, 6):
        image.fill(BAR, (x, 6, 1, 4))
    image.fill(DOOR_DARK, (11, 5, 8, height-5))
    for x in (12, 15):
        image.fill(DOOR, (x, 6, 3, height-6))
        image.fill(DOOR_LIGHT, (x, 6, 1, 4))
    image.set_at((14, 11), SHEET)
    image.set_at((15, 11), SHEET)
    return image


def _canopy_top(mask, rng):
    image = mask.to_surface(setcolor=pygame.Color("#b5b1a3"), unsetcolor=(0, 0, 0, 0))
    box = image.get_bounding_rect()
    for _ in range(26):
        x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
        image.fill(rng.choice(("#a39f91", "#c2beb0", "#98968a")), (x, y, rng.randint(1, 4), 1))
    _rim(image, mask, (CONCRETE_LIGHT, "#9d998b"))
    return image


def _slab(width, height, face=CONCRETE):
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    image.fill(face)
    image.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    image.fill(STAIN, (0, height-1, width, 1))
    for x in range(5, width, 11):
        image.fill(CONCRETE_SHADE, (x, 1, 1, height-2))
    return image


def _railing(image, x0, x1, foot, height=6):
    image.fill(BLUE_LIGHT, (x0, foot-height, x1-x0, 1))
    for x in range(x0, x1, 3):
        image.fill(BLUE, (x, foot-height+1, 1, height-1))
    image.fill(BLUE_DARK, (x0, foot-1, x1-x0, 1))


def _stair_end(width):
    """South end of the stair: three landings cantilevered from one column."""
    height = STAIR+6
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    column = width//2
    floor = height
    for landing in LANDINGS:
        top = height-landing
        soffit = top+3
        image.fill(VOID, (0, soffit, width, floor-soffit))
        # Treads of the far flight climb on the right, in shade.
        for step, y in enumerate(range(floor-2, soffit+2, -2)):
            image.fill(TREAD, (column+2, y, max(1, width-column-3-step//2), 1))
        # The white underside of the near flight slopes down on the left.
        pygame.draw.polygon(image, BAND, ((0, soffit), (column, soffit), (1, floor-1), (0, floor-1)))
        pygame.draw.line(image, BAND_SHADE, (column, soffit), (1, floor-1))
        image.fill(PILLAR, (column, soffit, 2, floor-soffit))
        image.fill(PILLAR_SHADE, (column+1, soffit, 1, floor-soffit))
        floor = top
    for landing in LANDINGS:
        top = height-landing
        image.blit(_slab(width, 3), (0, top))
        _railing(image, 0, width, top)
    return image


def _stair_top(mask):
    """Looking down the stairwell: two flights either side of the column."""
    image = mask.to_surface(setcolor=pygame.Color(CONCRETE_SHADE), unsetcolor=(0, 0, 0, 0))
    box = image.get_bounding_rect()
    middle = box.left+box.w//2
    for y in range(box.top+6, box.bottom-13):
        depth = (y-box.top-6)/max(1, box.h-19)
        image.fill(_tone(TREAD, 1.25-.35*depth) if y % 3 else GROOVE, (box.left+1, y, middle-box.left-1, 1))
        image.fill(_tone(VOID, 1.5-.8*depth) if y % 3 else SOFFIT, (middle+1, y, box.right-middle-1, 1))
    image.fill(CONCRETE, (middle, box.top+6, 1, box.h-19))
    # The fin wall that closes the far end.
    image.fill(CONCRETE, (box.left, box.top, box.w, 4))
    image.fill(CONCRETE_SHADE, (box.left, box.top+4, box.w, 2))
    for y in range(box.top+4, box.bottom):
        image.set_at((box.left, y), BLUE if y % 3 else BLUE_LIGHT)
    mask.to_surface(image, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return image


def _shelter(width, depth):
    """Pale corrugated sheet on blue steel over the head of the stair."""
    image = pygame.Surface((width, depth), pygame.SRCALPHA)
    image.fill(SHEET)
    for x in range(2, width, 3):
        image.fill(SHEET_SHADE, (x, 0, 1, depth))
    image.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    image.fill(BLUE, (0, depth-2, width, 1))
    image.fill(BLUE_DARK, (0, depth-1, width, 1))
    return image


def _low_roof(mask, base, light, dark, pitch=4):
    image = mask.to_surface(setcolor=pygame.Color(base), unsetcolor=(0, 0, 0, 0))
    box = image.get_bounding_rect()
    for y in range(box.top+3, box.bottom, pitch):
        image.fill(dark, (box.left, y, box.w, 1))
        image.fill(light, (box.left, y+1, box.w, 1))
    mask.to_surface(image, setcolor=None, unsetcolor=(0, 0, 0, 0))
    _rim(image, mask, (light, dark))
    return image


def _pavilion_wall(width):
    """White wall with one dark window, and a red shutter between brick piers."""
    image = pygame.Surface((width, LOW), pygame.SRCALPHA)
    image.fill(PAVILION_WALL)
    image.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    image.fill(CONCRETE_SHADE, (0, 1, width, 2))
    image.fill(FRAME, (2, 5, 7, 6))
    image.fill(GLASS_DARK, (3, 6, 5, 4))
    image.fill(GLASS_LIGHT, (3, 6, 1, 1))
    image.fill(FRAME, (5, 6, 1, 4))
    image.fill(DOOR_DARK, (15, 3, width-15, LOW-3))
    for y in range(4, LOW, 2):
        image.fill(DOOR, (15, y, width-15, 1))
    for x in (14, width-4):
        image.fill(BRICK, (x, 2, 4, LOW-2))
        image.fill(BRICK_LIGHT, (x, 2, 1, LOW-2))
        for y in range(3, LOW, 2):
            image.set_at((x+1+(y//2) % 2, y), BRICK_DARK)
    image.fill(STAIN, (0, LOW-1, width, 1))
    return image


def _lean_wall(width, rng):
    image = pygame.Surface((width, LOW), pygame.SRCALPHA)
    image.fill(BRICK)
    for y in range(LOW):
        for x in range((y % 2)*2, width, 4):
            image.set_at((x, y), BRICK_LIGHT if rng.random() < .4 else BRICK_DARK)
    image.fill(AWNING_LIGHT, (0, 0, width, 1))
    image.fill(AWNING, (0, 1, width, 2))
    image.fill(SOFFIT, (0, 3, width, 1))
    if width >= 8:
        _condenser(image, width-7, LOW-5)
    return image


# --- The roof --------------------------------------------------------------

def _rim(image, mask, colors):
    """Trace concentric one-pixel lines inside the edge of ``mask``."""
    for color in colors:
        inner = mask.copy()
        for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            inner = inner.overlap_mask(mask, offset)
        rim = mask.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(image, setcolor=pygame.Color(color), unsetcolor=None)
        mask = inner


def _block(image, rect, rise, top, light, face):
    """A box standing on the roof; ``rect`` is its plan. Returns its top."""
    rect = pygame.Rect(rect)
    image.fill(ROOF_SHADOW, (rect.right, rect.top-rise//2, rise//2+1, rect.h+rise//2+1))
    image.fill(ROOF_SHADOW, (rect.left+2, rect.bottom, rect.w+rise//2-1, 2))
    image.fill(face, (rect.left, rect.bottom-rise, rect.w, rise))
    lid = rect.move(0, -rise)
    image.fill(top, lid)
    image.fill(light, (lid.left, lid.top, lid.w, 1))
    image.fill(light, (lid.left, lid.top, 1, lid.h))
    return lid


def _ribbed(image, lid, light, dark, pitch=4):
    for x in range(lid.left+pitch, lid.right-1, pitch):
        image.fill(dark, (x, lid.top+1, 1, lid.h-1))
        image.fill(light, (x+1, lid.top+1, 1, lid.h-1))


def _slats(image, rect):
    """A bay of brown slats in a steel surround, split by its middle joint."""
    rect = pygame.Rect(rect)
    image.fill(ROOF_SHADOW, rect.move(1, 1))
    image.fill(PANEL, rect)
    for y in range(rect.top+1, rect.bottom, 3):
        image.fill(PANEL_LIGHT, (rect.left, y, rect.w, 1))
        image.fill(PANEL_DARK, (rect.left, y+1, rect.w, 1))
    image.fill(PANEL_DARK, (rect.centerx, rect.top, 1, rect.h))
    pygame.draw.rect(image, STEEL, rect, 1)


def _atrium(image, rect):
    """The dark glazed lantern over the central atrium, in a white curb."""
    lid = _block(image, rect, 7, SKYLIGHT, CONCRETE_LIGHT, CONCRETE)
    image.fill(CONCRETE, lid)
    image.fill(CONCRETE_LIGHT, (lid.left, lid.top, lid.w, 1))
    glass = lid.inflate(-4, -4)
    image.fill(SKYLIGHT, glass)
    image.fill(SKYLIGHT_LIGHT, (glass.left, glass.top, glass.w//2, glass.h))
    for y in range(glass.top+7, glass.bottom, 8):
        image.fill(STEEL, (glass.left, y, glass.w, 1))
    for x in (glass.left+glass.w//4, glass.left+3*glass.w//4):
        image.fill(_tone(STEEL, .75), (x, glass.top, 1, glass.h))
    image.fill(GLASS_LIGHT, (glass.centerx, glass.top, 1, glass.h))
    # Sky slides across the panes in short diagonal glints.
    for x, y, length in ((3, 12, 6), (5, 14, 4), (6, 43, 7), (8, 45, 4), (21, 28, 5)):
        for i in range(length):
            p = glass.left+x+i, glass.top+y-i
            if glass.collidepoint(p):
                image.set_at(p, SKYLIGHT_GLINT)
    image.fill(SKYLIGHT, (lid.left+2, lid.bottom+2, lid.w-4, 3))
    for x in range(lid.left+8, lid.right-2, 8):
        image.fill(CONCRETE, (x, lid.bottom+2, 1, 3))


def _tank(image, x, y):
    """The round white water tank beside the stair hut."""
    pygame.draw.ellipse(image, ROOF_SHADOW, (x-5, y-4, 18, 9))
    image.fill(AC_SHADE, (x-6, y-12, 13, 12))
    image.fill(AC, (x-5, y-12, 8, 12))
    pygame.draw.ellipse(image, AC_SHADE, (x-6, y-4, 13, 7))
    pygame.draw.ellipse(image, AC, (x-5, y-4, 8, 6))
    pygame.draw.ellipse(image, CONCRETE_LIGHT, (x-6, y-16, 13, 8))
    pygame.draw.ellipse(image, "#ffffff", (x-4, y-15, 7, 4))
    image.fill(AC_SHADE, (x-6, y-7, 13, 1))


def _roof_machine(image, x, y):
    image.fill(ROOF_SHADOW, (x+1, y, 9, 2))
    image.fill(AC_SHADE, (x, y-3, 8, 4))
    image.fill(AC, (x, y-8, 8, 5))
    image.fill(FAN, (x+1, y-7, 3, 3))
    image.set_at((x+2, y-6), AC_SHADE)
    image.fill(FAN, (x+5, y-7, 2, 3))


def _roof(mask, corner, pad, rng):
    """The raised roof, with ``pad`` spare rows above for the far railing."""
    w, h = mask.get_size()
    image = pygame.Surface((w, h+pad), pygame.SRCALPHA)
    covered = pygame.Mask((w, h+pad))
    covered.draw(mask, (0, pad))
    covered.to_surface(image, setcolor=pygame.Color(ROOF), unsetcolor=None)
    area = pygame.Rect(0, pad, w, h)
    _speckle(image, area, (ROOF_LIGHT, "#bab5a6", "#c0bbad"), rng, .06)
    for _ in range(24):
        # Ponding stains, darkest against the curb.
        x, y = rng.randrange(14, 218), rng.randrange(pad+8, pad+228)
        wide, tall = rng.randint(8, 24), rng.randint(3, 8)
        pygame.draw.ellipse(image, ROOF_STAIN if rng.random() < .4 else "#bbb6a7",
                            (x-wide//2, y-tall//2, wide, tall))
    for y in range(pad+20, pad+230, 26):
        image.fill("#b8b3a5", (0, y, w, 1))
    for x in range(30, 226, 26):
        image.fill("#b8b3a5", (x, pad, 1, h))

    def at(u, v):
        """Roof position from fractions along and down the hall."""
        top = corner["nw"].lerp(corner["ne"], u)
        bottom = corner["sw"].lerp(corner["se"], u)
        p = top.lerp(bottom, v)
        return round(p.x), round(p.y)+pad

    def plan(u0, v0, u1, v1):
        x0, y0 = at(u0, v0)
        x1, y1 = at(u1, v1)
        return pygame.Rect(x0, y0, x1-x0, y1-y0)

    # Slatted panels either side of the atrium and along its south.
    for row in range(5):
        v = .285+row*.094
        for u in (.165, .277, .605, .717) if row < 4 else (.165, .277, .387, .497, .605, .717):
            _slats(image, (*at(u, v), 20, 18))
    # Their steel frame runs on past the panels.
    for u in (.153, .828):
        pygame.draw.line(image, STEEL, at(u, .265), at(u, .765))
    for v in (.27, .758):
        pygame.draw.line(image, STEEL, at(.145, v), at(.836, v))
    _tank(image, *at(.27, .2))
    lid = _block(image, plan(.35, .12, .53, .235), 11, DECK, DECK_LIGHT, BAND_SHADE)
    _speckle(image, lid.inflate(-2, -2), (DECK_DARK, DECK_LIGHT), rng, .08)
    door = lid.centerx-3, lid.bottom+2
    image.fill(GLASS_DARK, (*door, 6, 9))
    image.fill(FRAME, (door[0], door[1], 6, 1))
    _atrium(image, plan(.405, .295, .575, .605))

    shed = _block(image, plan(.18, .80, .47, .95), 7, DECK, DECK_LIGHT, DECK_DARK)
    _ribbed(image, shed, DECK_LIGHT, "#978e80", 5)
    image.fill(PANEL, (shed.right-9, shed.top+3, 6, shed.h-6))
    for y in range(shed.top+4, shed.bottom-4, 2):
        image.fill(PANEL_DARK, (shed.right-9, y, 6, 1))
    shed = _block(image, plan(.67, .805, .885, .96), 9, SHED, SHED_LIGHT, SHED_DARK)
    _ribbed(image, shed, SHED_LIGHT, SHED_DARK)
    hatch = pygame.Rect(shed.centerx-8, shed.top+10, 15, 8)
    image.fill(SHED_DARK, hatch)
    image.fill(PANEL_DARK, hatch.inflate(-2, -2))
    for x in range(shed.left+6, shed.right-5, 11):
        image.fill(GLASS, (x, shed.bottom+2, 6, 4))
        image.fill(FRAME, (x, shed.bottom+2, 6, 1))

    for u, v in ((.93, .13), (.93, .2), (.83, .17), (.925, .86), (.925, .93), (.07, .34), (.565, .93)):
        _roof_machine(image, *at(u, v))
    # An extractor cowl on the east side.
    x, y = at(.925, .63)
    pygame.draw.circle(image, ROOF_SHADOW, (x+2, y+2), 5)
    pygame.draw.circle(image, STEEL, (x, y), 5)
    pygame.draw.circle(image, GLASS_DARK, (x, y), 3)
    image.set_at((x-1, y-1), GLASS_LIGHT)

    covered.to_surface(image, setcolor=None, unsetcolor=(0, 0, 0, 0))
    _rim(image, covered, (CONCRETE_LIGHT, CONCRETE, CONCRETE, CONCRETE_SHADE, "#a09c8f"))

    # The steel railing stands on the eave all the way round.
    def rail(a, b):
        for x in range(round(a.x), round(b.x)+1):
            foot = round(a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x))+pad-1
            image.set_at((x, foot-RAIL), RAILING)
            image.set_at((x, foot-2), RAILING_LIGHT)
            if (x-round(a.x)) % 4 == 0:
                image.fill(RAILING, (x, foot-RAIL, 1, RAIL))

    for a, b in ((corner["nw"], corner["sw"]), (corner["ne"], corner["lean_nw"]),
                 (corner["lean_nw"], corner["lean_sw"]), (corner["lean_sw"], corner["se"])):
        for y in range(round(a.y)+pad-RAIL, round(b.y)+pad-RAIL):
            x = round(a.x+(b.x-a.x)*(y+RAIL-pad-a.y)/(b.y-a.y))
            x += 1 if a.x < w/2 else -2
            image.set_at((x, y), RAILING if y % 4 else RAILING_LIGHT)
    north = corner["ne"]-pygame.Vector2(1, 0)
    rail(corner["nw"]+pygame.Vector2(1, 1), north+pygame.Vector2(0, 1))
    south = corner["sw"]+pygame.Vector2(1, 0)
    rail(south, corner["se"]-pygame.Vector2(1, 0))
    # A notice board is wired to the rail above the porch.
    x = round(corner["porch_nw"].x)+13
    y = round(south.y+(corner["se"].y-south.y)*(x-south.x)/(corner["se"].x-south.x))+pad-1
    image.fill(GLASS_LIGHT, (x, y-RAIL, 12, 4))
    image.fill("#b9cbd0", (x+1, y-RAIL+1, 10, 2))
    return image


# --- Assembly --------------------------------------------------------------

def education_hall_props(shape, rings, mask):
    corner = _corners(rings)
    if corner is None:
        return []
    parts = _parts(corner, mask)
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def rng(label):
        return Random(seed_for((shape.id, label)))

    def emit(image, x, y, foot, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    def deck(image, height, pad=0):
        """Raise a plan by ``height`` in strips sorted by their own rows."""
        for y in range(0, image.get_height(), 3):
            row = image.subsurface((0, y, image.get_width(), min(3, image.get_height()-y)))
            box = row.get_bounding_rect()
            if box:
                emit(row.subsurface(box).copy(), box.x, y+box.y-pad-height, y+box.bottom-pad,
                     "building-roof")

    def stand(part, texture, height, left, hidden=None, flank=None, front=0):
        """Stand ``texture`` on every bottom pixel of a part, so its walls
        follow the map's own mask. ``hidden`` erases what a roof covers, and
        ``flank`` is the side wall for feet further back than ``front``."""
        bottom = part.copy()
        bottom.erase(part, (0, -1))
        cells = sorted({(x, y+1) for box in bottom.get_bounding_rects()
                        for y in range(box.top, box.bottom) for x in range(box.left, box.right)
                        if bottom.get_at((x, y))}, key=lambda cell: (cell[1] < front, cell))
        groups = []
        for cell in cells:
            last = groups[-1][-1] if groups else None
            if last and cell[0] == last[0]+1 and abs(cell[1]-last[1]) <= 3 and len(groups[-1]) < 4:
                groups[-1].append(cell)
            else:
                groups.append([cell])
        for group in groups:
            x0 = group[0][0]
            top, low = min(y for _, y in group), max(y for _, y in group)
            strip = pygame.Surface((len(group), low-top+texture.get_height()), pygame.SRCALPHA)
            for x, foot in group:
                wall = flank if foot < front else texture
                column = min(wall.get_width()-1, max(0, x-left))
                strip.blit(wall, (x-x0, foot-top), (column, 0, 1, wall.get_height()))
            y0 = top-height
            if hidden is not None:
                visible = pygame.mask.from_surface(strip)
                visible.erase(hidden, (-x0, -y0-HEIGHT))
                if not visible.count():
                    continue
                visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, x0, y0, group[len(group)//2][1])

    hall = parts["hall"]
    left, right = round(corner["sw"].x), round(corner["se"].x)
    porch = round(corner["porch_nw"].x), round(corner["porch_se"].x)+1
    rear = _rear(right-left+1, (porch[0]-left, porch[1]-left), rng("rear"))
    stand(hall, rear, HEIGHT, left, hidden=parts["roof"], flank=_flank(), front=226)
    pad = RAIL+3
    deck(_roof(parts["roof"], corner, pad, rng("roof")), HEIGHT, pad)

    # The porch: shaded paving, the lobby, and the canopy over both.
    canopy = parts["porch"]
    foot = round(corner["porch_sw"].y)
    emit(canopy.to_surface(setcolor=(44, 46, 52, 130), unsetcolor=(0, 0, 0, 0)), 0, 0, foot-20)
    emit(_lobby(), round((porch[0]+porch[1]-LOBBY)/2), foot-3-(CANOPY-SLAB), foot-3)
    stand(canopy, _slab(porch[1]-porch[0], SLAB), CANOPY, porch[0])
    deck(_canopy_top(canopy, rng("canopy")), CANOPY)
    # Security cameras hang from both corners of the canopy.
    for x in (porch[0], porch[1]-3):
        camera = pygame.Surface((3, 2), pygame.SRCALPHA)
        camera.fill(AC)
        camera.fill(GLASS_DARK, (1, 1, 2, 1))
        emit(camera, x, foot-CANOPY+SLAB, foot+1)

    # The open stair, and the sheet roof that follows it onto the main roof.
    stair = parts["stair"]
    box = stair.get_bounding_rects()[0]
    stand(stair, _stair_end(box.w), STAIR+6, box.left)
    deck(_stair_top(stair), STAIR)
    sheet = _shelter(46, 17)
    front = box.top+40
    for y in range(0, sheet.get_height(), 3):
        strip = sheet.subsurface((0, y, sheet.get_width(), min(3, sheet.get_height()-y))).copy()
        emit(strip, box.left-1, front-sheet.get_height()+y-SHELTER, front-sheet.get_height()+y+strip.get_height(),
             "building-roof")
    for x, base in ((box.left, STAIR), (box.right-3, STAIR), (box.left+30, HEIGHT), (box.left+43, HEIGHT)):
        post = pygame.Surface((1, SHELTER-base))
        post.fill(BLUE)
        emit(post, x, front-SHELTER, front+1)

    for name, wall, colors in (
            ("lean", _lean_wall, (AWNING, AWNING_LIGHT, "#474d4e")),
            ("store", _lean_wall, (AWNING, AWNING_LIGHT, "#474d4e")),
            ("pavilion", lambda width, _: _pavilion_wall(width), (PAVILION, CONCRETE, "#b6b3a7"))):
        part = parts[name]
        if not part.count():
            continue
        x = part.get_bounding_rects()[0].left
        width = part.get_bounding_rects()[0].w
        start = round(corner[name+"_sw"].x)
        stand(part, wall(max(4, width-(start-x)), rng(name)), LOW, start)
        deck(_low_roof(part, *colors), LOW)
    return props
