"""鴻齋 (Dormitory Hong): four eight-storey wings of pale tile in a pinwheel.

Exterior references from the NTHU Student Housing Division:
https://sthousing.site.nthu.edu.tw/p/406-1254-13737,r1577.php?Lang=zh-tw

Pale warm-grey tile with fine vertical joints and a thin ledge at every
floor; small windows, each with a hanging air conditioner. Every wing ends
in a block of stacked balcony "trays" whose parapets sit on sloped soffits,
beside a narrow end wall; the west wing's end carries 鴻齋 in navy letters.
The front wing's projecting entrance bay stacks a brown-framed stair window
above an arched canopy over the glass doors.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 9
FLOORS = 8
PARAPET = 4
PLINTH = 3
HEIGHT = PARAPET + FLOORS*STOREY + PLINTH

TILE = "#d6d0c3"
TILE_LIGHT = "#ebe6da"
TILE_SHADE = "#b4ad9f"
JOINT = "#cac4b6"
LEDGE = "#f3efe5"
LEDGE_SHADOW = "#aaa396"
GLASS = "#4f5d63"
GLASS_LIGHT = "#90a5a8"
GLASS_DARK = "#2e3438"
CURTAIN = "#cdbf9f"
FRAME = "#6a5444"
AC = "#f2f1eb"
AC_SHADE = "#b6b3aa"
VOID = "#5d5851"
VOID_DARK = "#3d3935"
SOFFIT = "#a39c8f"
SOFFIT_DARK = "#867f74"
LETTER = "#2e3754"
CONCRETE = "#bfbab0"
PLINTH_COLOR = "#a19b90"
LAUNDRY = ("#ece8dc", "#7c97b8", "#c7685b", "#e1c36a", "#8fae7d", "#d79ab0")

# 鴻 from 11-pixel MingLiU; 齋 as hand-cleaned for 新齋, ten pixels square.
_GLYPHS = (
    ("#.....#...",
     ".#...####.",
     "..####..#.",
     "#..#.####.",
     ".#.#.#..#.",
     "...#.#####",
     ".#.###....",
     "#.##.#####",
     "#....#.#.#",
     "#...#.#.##"),
    ("....#.....",
     "##########",
     ".#.#.##.#.",
     "#..##.#.#.",
     ".##.#.##.#",
     ".#......#.",
     ".########.",
     ".#...#..#.",
     ".#.#.##.#.",
     "#.#..#.##."),
)

# Edge lengths of one wing in art pixels, from the end wall beside its
# balcony block, wound so south faces run left to right; the outer long wall
# comes last. The front wing breaks that wall around its entrance bay.
_WING = (16.2, 10.2, 23.1, 10.4, 11.9, 21.1, 3.8, 8.3, 4.2, 18.8, 17.4, 16.4,
         16.8, 19.9, 4.4, 6.7, 4.4, 19.7, 14.9, 10.9, 20.6, 11.1, 12.5, 105.3)
_FRONT = _WING[:-1] + (45.2, 13.7, 15.4, 13.8, 44.7)
_WING_FACES = ("end", "tray_attached", "trays", "tray_outer", "rooms", "rooms",
               "plain", "plain", "plain", "rooms", "rooms", "rooms", "rooms",
               "rooms", "plain", "plain", "plain", "rooms", "rooms", "plain",
               "end", "plain", "plain", "rooms")
_FRONT_FACES = _WING_FACES[:-1] + ("rooms", "entry_side", "entry", "entry_side", "rooms")


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _floor_top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return PARAPET + (FLOORS-1-floor)*STOREY


def _tile(image, x0, x1, tone, rng, ledges=True):
    """Pale tile with vertical joints, a coping and a ledge at every floor."""
    width = x1-x0
    image.fill(_tone(TILE, tone), (x0, 0, width, HEIGHT))
    joint = _tone(JOINT, tone)
    for x in range(x0+1, x1, 3):
        image.fill(joint, (x, PARAPET, 1, HEIGHT-PARAPET-PLINTH))
    for _ in range(width*4):
        x, y = rng.randrange(x0, x1), rng.randrange(1, HEIGHT-PLINTH)
        image.set_at((x, y), _tone(rng.choice((TILE_LIGHT, TILE_SHADE)), tone))
    image.fill(_tone(LEDGE, tone), (x0, 0, width, 1))
    image.fill(_tone(TILE_SHADE, tone), (x0, PARAPET-1, width, 1))
    for floor in range(FLOORS if ledges else 0):
        top = _floor_top(floor)
        image.fill(_tone(LEDGE_SHADOW, tone), (x0, top, width, 1))
        image.fill(_tone(LEDGE, tone), (x0, top+STOREY-1, width, 1))
    _plinth(image, x0, x1, tone)


def _plinth(image, x0, x1, tone):
    top = HEIGHT-PLINTH
    image.fill(_tone(PLINTH_COLOR, tone), (x0, top, x1-x0, PLINTH))
    image.fill(_tone("#bdb7ab", tone), (x0, top, x1-x0, 1))
    image.fill(_tone("#7f796f", tone), (x0, HEIGHT-1, x1-x0, 1))


def _window(image, x, top, span, tone, rng):
    """A small sliding window: dark reveal, glass, curtain and sill."""
    image.fill(_tone(GLASS_DARK, tone), (x, top+2, span, 4))
    image.fill(_tone(GLASS, tone), (x, top+3, span, 2))
    image.fill(_tone(GLASS_LIGHT, tone), (x, top+3, max(1, span//2), 1))
    if rng.random() < .45:
        side = x if rng.random() < .5 else x+span-1
        image.fill(_tone(CURTAIN, tone), (side, top+3, 1, 2))
    image.fill(_tone(TILE_LIGHT, tone), (x, top+6, span, 1))


def _condenser(image, x, top, width, tone, row=3):
    """Window air conditioner: white casing with a grey grille and an
    underside in shadow, casting a line onto the tile below."""
    image.fill(_tone(AC, tone), (x, top+row, width, 2))
    image.fill(_tone(AC_SHADE, tone), (x+width-1, top+row, 1, 2))
    if width >= 3:
        image.set_at((x+1, top+row+1), _tone("#9a968e", tone))
    image.fill(_tone("#a9a59c", tone), (x, top+row+2, width, 1))
    image.fill(_tone("#857f75", tone), (x, top+row+3, width, 1))


def _rooms(image, x0, x1, tone, rng):
    """Bays of bedrooms: a window and its air conditioner between shallow piers."""
    _tile(image, x0, x1, tone, rng)
    width = x1-x0
    bays = max(1, round(width/9))
    for k in range(bays):
        bx0, bx1 = x0+k*width//bays, x0+(k+1)*width//bays
        span = bx1-bx0
        if span >= 4:
            image.fill(_tone(TILE_SHADE, tone), (bx1-1, PARAPET, 1, HEIGHT-PARAPET-PLINTH))
        flip = rng.random() < .5
        for floor in range(FLOORS):
            top = _floor_top(floor)
            if span >= 9:
                win, unit = (bx0+1, 3), (bx0+5, 3)
                if flip:
                    win, unit = (bx0+5, 3), (bx0+1, 3)
            elif span >= 4:
                win, unit = (bx0+1, span-2), None
            else:
                win, unit = (bx0, max(1, span-1)), None
            _window(image, win[0], top, win[1], tone, rng)
            if unit and floor and rng.random() < .85:
                _condenser(image, unit[0], top, unit[1], tone)


def _end(image, x0, x1, tone, rng, lettered=False):
    """Narrow end wall of flat tile: columns of small windows, each over an
    air conditioner. A lettered wall leaves its tile plain for 鴻齋."""
    _tile(image, x0, x1, tone, rng, ledges=False)
    width = x1-x0
    count = max(1, width//6)
    columns = [] if lettered else [x0+(2*c+1)*width//(2*count)-1 for c in range(count)]
    for x in columns:
        for floor in range(FLOORS):
            top = _floor_top(floor)
            image.fill(_tone(GLASS_DARK, tone), (x, top+1, 2, 4))
            image.fill(_tone(GLASS, tone), (x, top+2, 2, 2))
            image.set_at((x, top+2), _tone(GLASS_LIGHT, tone))
            image.fill(_tone(TILE_LIGHT, tone), (x, top+5, 2, 1))
            if floor and rng.random() < .8:
                _condenser(image, x, top, 2, tone, row=6)


def _recess(image, x0, x1, tone, rng):
    """Shaded balcony recess behind the trays: doors, laundry, deep shadow."""
    width = x1-x0
    image.fill(_tone(VOID, tone), (x0, PARAPET, width, HEIGHT-PARAPET-PLINTH))
    for floor in range(FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(VOID_DARK, tone), (x0, top, width, 2))
        for x in range(x0+2, x1-1, 5):
            image.fill(_tone("#77716a", tone), (x, top+2, 1, 5))
        if floor:
            for x in range(x0+1, x1-1):
                if rng.random() < .12:
                    image.fill(_tone(rng.choice(LAUNDRY), tone), (x, top+2, 1, rng.randint(1, 3)))
    image.fill(_tone(TILE, tone), (x0, 0, width, PARAPET))
    image.fill(_tone(LEDGE, tone), (x0, 0, width, 1))
    image.fill(_tone(TILE_SHADE, tone), (x0, PARAPET-1, width, 1))
    _plinth(image, x0, x1, tone)


def _trays(image, x0, x1, tone, rng):
    """Front of the balcony block: parapet trays on tapered soffits."""
    _recess(image, x0, x1, tone, rng)
    width = x1-x0
    for floor in range(1, FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(LEDGE, tone), (x0, top+5, width, 1))
        image.fill(_tone(TILE, tone), (x0, top+6, width, 3))
        for x in range(x0+1, x1, 3):
            image.set_at((x, top+7), _tone(JOINT, tone))
        image.fill(_tone(SOFFIT, tone), (x0+1, top+9, max(1, width-2), 1))
        image.fill(_tone(SOFFIT_DARK, tone), (x0+2, top+10, max(1, width-4), 1))
    # Square piers carry the lowest tray.
    for x in (x0, x1-2):
        image.fill(_tone(TILE, tone), (x, _floor_top(0)+2, 2, STOREY-2))
        image.fill(_tone(TILE_LIGHT, tone), (x, _floor_top(0)+2, 1, STOREY-2))
    image.fill(_tone(TILE_LIGHT, tone), (x0, 0, 1, HEIGHT-PLINTH))
    image.fill(_tone(TILE_SHADE, tone), (x1-1, PARAPET, 1, HEIGHT-PARAPET-PLINTH))


def _tray_side(image, x0, x1, tone, rng, outer_left):
    """Side of the balcony block: each tray's profile tapers from the wall
    to its outer lip, as the soffits do in the photographs."""
    _recess(image, x0, x1, tone, rng)
    width = x1-x0
    for floor in range(1, FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(LEDGE, tone), (x0, top+5, width, 1))
        image.fill(_tone(TILE, tone), (x0, top+6, width, 3))
        for c in range(width):
            reach = c if outer_left else width-1-c
            depth = round(3*reach/max(1, width-1))
            if depth:
                image.fill(_tone(SOFFIT, tone), (x0+c, top+9, 1, depth))
                image.set_at((x0+c, top+8+depth), _tone(SOFFIT_DARK, tone))
    wall = x1-1 if outer_left else x0
    image.fill(_tone(TILE, tone), (wall, 0, 1, HEIGHT-PLINTH))
    lip = x0 if outer_left else x1-1
    image.fill(_tone(TILE_LIGHT, tone), (lip, 0, 1, HEIGHT-PLINTH))


def _plain(image, x0, x1, tone, rng):
    """Short returns: tile with a vent slot on alternate floors."""
    _tile(image, x0, x1, tone, rng)
    width = x1-x0
    if width >= 3:
        for floor in range(1, FLOORS, 2):
            top = _floor_top(floor)
            image.fill(_tone(GLASS_DARK, tone), (x0+width//2, top+3, 1, 3))


def _entry(image, x0, x1, tone, rng):
    """Entrance bay: brown-framed stair windows over the arched canopy."""
    _tile(image, x0, x1, tone, rng)
    width = x1-x0
    center = x0+width//2
    glass = min(6, max(2, width-6))
    gx = center-glass//2
    for floor in range(1, FLOORS):
        top = _floor_top(floor)
        image.fill(_tone(FRAME, tone), (gx, top+1, glass, 7))
        image.fill(_tone(GLASS, tone), (gx+1, top+2, glass-2, 5))
        image.fill(_tone(GLASS_LIGHT, tone), (gx+1, top+2, glass-2, 1))
        image.fill(_tone(FRAME, tone), (center, top+2, 1, 5))
        image.fill(_tone(FRAME, tone), (gx+1, top+4, glass-2, 1))
    # Glass doors under a barrel-vault canopy on two slim posts.
    top = _floor_top(0)
    span = min(width, 14)
    cx0 = center-span//2
    ground = HEIGHT
    image.fill(_tone("#2c2b2a", tone), (cx0+1, top+3, span-2, ground-top-3))
    door = min(8, span-4)
    dx0 = center-door//2
    image.fill(_tone(GLASS, tone), (dx0, top+5, door, ground-top-7))
    image.fill(_tone(GLASS_LIGHT, tone), (dx0, top+5, door, 1))
    for x in (dx0, dx0+door//2, dx0+door-1):
        image.fill(_tone(FRAME, tone), (x, top+5, 1, ground-top-7))
    image.set_at((dx0+door//2-1, top+8), "#f1d58e")
    for c in range(span):
        u = (c+.5)/span*2-1
        rise = round(4*math.sqrt(max(0, 1-u*u)))
        y = top+4-rise
        image.fill(_tone("#f4f1e8", tone), (cx0+c, y, 1, top+6-y))
        image.set_at((cx0+c, y), _tone("#fffdf6", tone))
        image.set_at((cx0+c, top+5), _tone("#9d978b", tone))
    for x in (cx0+1, cx0+span-2):
        image.fill(_tone(TILE_LIGHT, tone), (x, top+6, 1, ground-top-8))
    # Two shallow steps out to the forecourt.
    image.fill(_tone("#9c988f", tone), (cx0, ground-2, span, 2))
    image.fill(_tone("#d4d0c4", tone), (cx0, ground-2, span, 1))


def _entry_side(image, x0, x1, tone, rng):
    _tile(image, x0, x1, tone, rng)
    width = x1-x0
    if width >= 3:
        x = x0+width//2-1
        for floor in range(1, FLOORS):
            top = _floor_top(floor)
            image.fill(_tone(GLASS_DARK, tone), (x, top+2, 2, 5))
            image.fill(_tone(GLASS, tone), (x, top+3, 2, 2))


def _facade(label, width, tone, rng, lettered=False):
    image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    if label == "rooms":
        _rooms(image, 0, width, tone, rng)
    elif label == "end":
        _end(image, 0, width, tone, rng, lettered)
    elif label == "trays":
        _trays(image, 0, width, tone, rng)
    elif label in ("tray_attached", "tray_outer"):
        _tray_side(image, 0, width, tone, rng, outer_left=label == "tray_outer")
    elif label == "entry":
        _entry(image, 0, width, tone, rng)
    elif label == "entry_side":
        _entry_side(image, 0, width, tone, rng)
    else:
        _plain(image, 0, width, tone, rng)
    return image


def _letters(wall, feet, top, center):
    """鴻齋 down the end wall, sheared less than the wall so it stays legible."""
    slope = (feet[-1]-feet[0])/max(1, len(feet)-1)*.4
    origin = feet[center]-top-HEIGHT
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    dx = x-5
                    wall.set_at((center+dx, origin+_floor_top(5)+1+g*18+y+round(dx*slope)),
                                LETTER)


def _canonical(ring):
    """Wind a wing so south faces run left to right and start it at the end
    wall beside the balcony block; None if it is not a 鴻齋 wing."""
    ring = list(ring)
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) > 0:
        ring.reverse()
    template = {len(_WING): _WING, len(_FRONT): _FRONT}.get(len(ring))
    if template is None:
        return None
    lengths = [a.distance_to(b) for a, b in zip(ring, ring[1:]+ring[:1])]
    for start in range(len(ring)):
        if all(abs(lengths[(start+i) % len(ring)]-t) < 1.5 for i, t in enumerate(template)):
            return ring[start:]+ring[:start]
    return None


def _normalized(rings):
    """Three plain wings and the front wing, in a stable order (west wing
    first, front wing last). None if the traced footprint changed."""
    if len(rings) != 4:
        return None
    wings = [_canonical(ring) for ring in rings]
    if any(wing is None for wing in wings):
        return None
    if sorted(len(wing) for wing in wings) != [len(_WING)]*3+[len(_FRONT)]:
        return None

    def centroid(wing):
        return sum(wing, pygame.Vector2())/len(wing)

    return sorted(wings, key=lambda wing: (len(wing), centroid(wing).x))


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _box(roof, base, height, walls, cap, trim):
    """A rooftop stair hall or tank stand drawn into the flat roof."""
    if sum(a.cross(b) for a, b in zip(base, base[1:]+base[:1])) > 0:
        base = base[::-1]
    raised = [p-pygame.Vector2(0, height) for p in base]
    pygame.draw.polygon(roof, "#8f8a84", [p+pygame.Vector2(3, 2) for p in base])
    for a, b, c, d in zip(base, base[1:]+base[:1], raised[1:]+raised[:1], raised):
        if b.x > a.x:
            normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
            pygame.draw.polygon(roof, _tone(walls, 1-.12*max(0, -normal.x)), [a, b, c, d])
            pygame.draw.line(roof, trim, d, c)
    pygame.draw.polygon(roof, cap, raised)
    pygame.draw.lines(roof, trim, True, raised)


def _roof(mask, wings, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(CONCRETE)
    front = wings[-1]
    along = (front[-1]-front[-5]).normalize()
    across = pygame.Vector2(-along.y, along.x)
    w, h = roof.get_size()
    reach = w+h
    # Waterproofing seams square to the wings.
    for v in range(-reach, reach, 10):
        pygame.draw.line(roof, "#aca79d", across*v-along*reach, across*v+along*reach)
        pygame.draw.line(roof, "#b1aca2", along*v-across*reach, along*v+across*reach)
    for _ in range(w*h//30):
        x, y = rng.randrange(w), rng.randrange(h)
        roof.fill(rng.choice(("#cbc6bc", "#a9a49a")), (x, y, rng.randint(1, 2), 1))
    eroded = mask
    for color in ("#f3eee0", "#d9d2c4", "#8f8a84"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    # A stair and lift hall rises over every balcony block.
    for wing in wings:
        v2, v3 = wing[2], wing[3]
        side = (v3-v2).normalize()
        inward = pygame.Vector2(side.y, -side.x)
        center = (v2+v3)/2+inward*13
        base = [center+side*sx+inward*sy for sx, sy in ((-8, -5), (8, -5), (8, 6), (-8, 6))]
        _box(roof, base, 7, TILE, "#cfcabd", TILE_SHADE)
    # Stainless water tanks on a stand above the entrance bay.
    bay = (front[-3]+front[-2])/2-across*28
    _box(roof, [bay+along*sx+across*sy for sx, sy in ((-11, -4), (11, -4), (11, 4), (-11, 4))],
         3, "#9c978d", "#b8b3a8", "#7f796f")
    for i in range(3):
        p = bay+along*(i-1)*7-pygame.Vector2(0, 3)
        x, y = round(p.x)-3, round(p.y)
        pygame.draw.ellipse(roof, "#6f716f", (x, y+1, 7, 5))
        roof.fill("#a9aeab", (x, y-3, 7, 5))
        pygame.draw.ellipse(roof, "#d8dcd8", (x, y-6, 7, 5))
        pygame.draw.ellipse(roof, "#f4f6f1", (x+1, y-5, 3, 2))
    roof.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def hong_dorm_props(shape, rings, mask):
    wings = _normalized(rings)
    if wings is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    for number, wing in enumerate(wings):
        faces = _FRONT_FACES if len(wing) == len(_FRONT) else _WING_FACES
        for index, (a, b) in enumerate(zip(wing, wing[1:]+wing[:1])):
            x0, x1 = round(a.x), round(b.x)
            if x1 <= x0:
                continue
            width = x1-x0
            normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
            tone = 1-.08*max(0, normal.x)-.16*max(0, -normal.x)
            # The balcony block stands in front of the end wall's far side,
            # so the letters centre on the part of the wall left in view.
            shown = min(x1, round(wing[2].x))-x0
            lettered = number == 0 and index == 0 and shown >= 10
            rng = Random(seed_for((shape.id, number, index)))
            texture = _facade(faces[index], width, tone, rng, lettered)
            feet = [round(a.y+(b.y-a.y)*(i+.5)/width) for i in range(width)]
            # One spare row laps the coping under the roof's rounded edge.
            top = min(feet)-HEIGHT-1
            wall = pygame.Surface((width, max(feet)-top), pygame.SRCALPHA)
            for i, foot in enumerate(feet):
                wall.blit(texture, (i, foot-HEIGHT-top), (i, 0, 1, HEIGHT))
                wall.blit(texture, (i, foot-HEIGHT-top-1), (i, 0, 1, 1))
            if lettered:
                _letters(wall, feet, top, shown//2)
            # Short strips sort against walkers at each column's own foot.
            for left in range(0, width, 4):
                strip = pygame.Rect(left, 0, min(4, width-left), wall.get_height())
                box = wall.subsurface(strip).get_bounding_rect().move(strip.topleft)
                if box:
                    emit(wall.subsurface(box).copy(), x0+box.x, top+box.y,
                         feet[left+strip.width//2], "building-wall")
    roof = _roof(mask, wings, Random(seed_for((shape.id, "roof"))))
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")
    return props
