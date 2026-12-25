"""新齋 (Dormitory Hsin): eight storeys of rose tile between white pilasters.

Exterior references from the NTHU Student Housing Division:
https://sthousing.site.nthu.edu.tw/p/404-1254-13727.php?Lang=zh-tw

Slender towers of dusty-rose tile, each face split by off-white tiled
pilasters into two columns of windows with hanging air conditioners. Dark
balcony slots separate the towers. The white stair core facing the forest
path carries a round "moon" window, stacked balconies, a small crowning
emblem and the columned back-door portico lettered 新齋.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 10
FLOORS = 8
PARAPET = 4
HEIGHT = PARAPET + FLOORS*STOREY + 2
CROWN = 9  # The white core rises above the parapet.
TOTAL = HEIGHT + CROWN

ROSE = "#b98a83"
ROSE_LIGHT = "#cfa29a"
ROSE_DARK = "#9d716d"
WHITE = "#e9e4d7"
WHITE_LIGHT = "#f8f4e9"
WHITE_SHADE = "#bdb5a7"
GLASS = "#56676d"
GLASS_LIGHT = "#8aa1a4"
GLASS_DARK = "#33393c"
CONDENSER = "#efeee6"
VOID = "#3f3334"
BALCONY = "#a47c77"
BRICK = "#a2503e"
BRICK_DARK = "#7b382c"
BRICK_LIGHT = "#c06b53"
LETTER = "#4d3f2e"
CONCRETE = "#c4bfb5"

# 新 / 齋 from 11-pixel MingLiU, hand-cleaned at ten pixels square.
_GLYPHS = (
    ("..#.....##",
     "#####.##..",
     ".#.#..#...",
     "#####.####",
     "..#...#.#.",
     "#####.#.#.",
     "..#...#.#.",
     ".##.#.#.#.",
     "#.#..#..#.",
     "..#.#...#."),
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


def _tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def _floor_top(floor):
    """Texture row of a storey's ceiling; floor 0 is the ground floor."""
    return CROWN + PARAPET + (FLOORS-1-floor)*STOREY


def _tower(image, x0, x1, tone, rng):
    width = x1-x0
    rose, light, dark = (_tone(c, tone) for c in (ROSE, ROSE_LIGHT, ROSE_DARK))
    white, white_shade = _tone(WHITE, tone), _tone(WHITE_SHADE, tone)
    image.fill(rose, (x0, CROWN, width, HEIGHT-2))
    for _ in range(width*6):
        x, y = rng.randrange(x0, x1), rng.randrange(CROWN+1, CROWN+HEIGHT-4)
        image.fill(rng.choice((light, dark)), (x, y, min(2, x1-x), 1))
    corner = 2 if width >= 7 else 1
    piers = [(x0, x0+corner), (x1-corner, x1)]
    windows = []
    if width >= 15:
        middle = x0+width//2
        piers.append((middle-1, middle+1))
        windows = [(x0+corner, middle-1), (middle+1, x1-corner)]
    elif width >= 8:
        windows = [(x0+corner, x1-corner)]
    for floor in range(FLOORS):
        top = _floor_top(floor)
        for index, (left, right) in enumerate(windows):
            span = right-left
            if span < 3:
                continue
            if floor == 0:
                # Tall ground-floor glazing above the brick plinth.
                image.fill(GLASS_DARK, (left, top+1, span, 6))
                image.fill(_tone(GLASS, tone), (left+1, top+2, span-2, 4))
                image.fill(_tone(GLASS_LIGHT, tone), (left+1, top+2, span-2, 1))
                if span >= 5:
                    image.fill(GLASS_DARK, (left+span//2, top+2, 1, 4))
                continue
            inset = 1 if span >= 5 else 0
            image.fill(GLASS_DARK, (left+inset, top+2, span-2*inset, 6))
            image.fill(_tone(GLASS, tone), (left+inset, top+3, span-2*inset, 3))
            image.fill(_tone(GLASS_LIGHT, tone), (left+inset, top+3, max(1, span//2-inset), 1))
            image.fill(light, (left, top+8, span, 1))
            # Window air conditioners sit low in one half of every window.
            side = (floor+index+rng.randrange(2)) % 2
            unit = min(3, span-1)
            ux = left+inset if side else right-inset-unit
            image.fill(_tone(CONDENSER, tone), (ux, top+6, unit, 2))
            image.fill(_tone("#9b8d89", tone), (ux, top+8, unit, 1))
            image.fill(_tone("#c9c8c0", tone), (ux+unit-1, top+6, 1, 2))
        # Small square vent holes left in the rose tile.
        if not windows and floor and floor % 2:
            image.fill(_tone("#6d5150", tone), (x0+width//2, top+4, 1, 1))
    for left, right in piers:
        image.fill(white, (left, CROWN, right-left, HEIGHT-5))
        image.fill(_tone(WHITE_LIGHT, tone), (left, CROWN, 1, HEIGHT-5))
        if right-left > 1:
            image.fill(white_shade, (right-1, CROWN+1, 1, HEIGHT-6))
        for y in range(CROWN+3, CROWN+HEIGHT-5, 3):
            image.fill(_tone("#d8d1c3", tone), (left+1 if right-left > 2 else left, y, 1, 1))
    image.fill(_tone(WHITE_LIGHT, tone), (x0, CROWN, width, 1))
    image.fill(dark, (x0, CROWN+PARAPET-1, width, 1))


def _recess(image, x0, x1, tone, rng):
    """Deep balcony slots between the towers, open to each corridor."""
    width = x1-x0
    rose, light = _tone(BALCONY, tone), _tone(ROSE_LIGHT, tone)
    image.fill(_tone(VOID, tone), (x0, CROWN, width, HEIGHT-2))
    image.fill(_tone(ROSE, tone), (x0, CROWN, width, PARAPET))
    image.fill(_tone(WHITE_LIGHT, tone), (x0, CROWN, width, 1))
    for floor in range(FLOORS):
        top = _floor_top(floor)
        if floor:
            image.fill(rose, (x0, top+6, width, 4))
            image.fill(light, (x0, top+6, width, 1))
            image.fill(_tone("#7d5c59", tone), (x0, top+9, width, 1))
        for x in range(x0+2, x1-1, 4):
            if rng.randrange(3):
                lit = floor and rng.random() < .25
                image.fill(_tone("#e8cf91" if lit else "#5a4a4b", tone), (x, top+2, 2, 4))
    # The neighboring tower shades one side of the slot.
    image.fill(_tone("#2b2324", tone), (x0, CROWN+PARAPET, 1, HEIGHT-PARAPET-2))
    if width >= 20:
        for left in (x0, x1-2):
            image.fill(_tone(WHITE, tone), (left, CROWN, 2, HEIGHT-5))
            image.fill(_tone(WHITE_LIGHT, tone), (left, CROWN, 1, HEIGHT-5))


def _core(image, x0, x1, tone, rng):
    """White stair core: crown, balconies, moon window and back-door portico."""
    width = x1-x0
    center = x0+width//2
    white, light, shade = (_tone(c, tone) for c in (WHITE, WHITE_LIGHT, WHITE_SHADE))
    image.fill(white, (x0, CROWN, width, HEIGHT-2))
    for y in range(CROWN+2, CROWN+HEIGHT-2, 3):
        image.fill(_tone("#ddd6c8", tone), (x0+1, y, width-2, 1))
    for x in range(x0+2, x1-1, 3):
        image.fill(_tone("#e0dacd", tone), (x, CROWN, 1, HEIGHT-2))
    # A stepped pediment with a small round emblem.
    for row in range(CROWN):
        half = round((width//2-2)*(row+3)/(CROWN+2))
        image.fill(white, (center-half, row, 2*half+1, 1))
        image.fill(light, (center-half, row, 1, 1))
        image.fill(shade, (center+half, row, 1, 1))
    image.fill(light, (center-1, 0, 3, 1))
    pygame.draw.circle(image, shade, (center, CROWN-3), 3)
    pygame.draw.circle(image, _tone("#7e6a5d", tone), (center, CROWN-3), 2)
    image.set_at((center, CROWN-4), light)
    image.fill(shade, (x0, CROWN-1, width, 1))
    # Stacked balconies under the crown.
    for floor in (7, 6):
        top = _floor_top(floor)
        image.fill(_tone(VOID, tone), (x0+3, top+1, width-6, 6))
        image.fill(_tone(BALCONY, tone), (x0+3, top+6, width-6, 3))
        image.fill(_tone(ROSE_LIGHT, tone), (x0+3, top+6, width-6, 1))
        image.fill(shade, (x0+3, top+1, width-6, 1))
    image.fill(light, (x0, CROWN, 1, HEIGHT-2))
    image.fill(shade, (x1-1, CROWN, 1, HEIGHT-2))
    # Porch of four square white columns around the lettered door frame.
    beam, ground = _floor_top(0)-2, CROWN+HEIGHT-2
    image.fill(light, (x0, beam, width, 2))
    image.fill(shade, (x0, beam+2, width, 1))
    if width >= 19:
        door = (center-4, center+5)
        span = door[1]-door[0]
        image.fill(_tone("#2e2a2b", tone), (x0, beam+3, width, ground-beam-3))
        # Timber slats of the porch ceiling.
        for x in range(x0+1, x1-1, 2):
            image.fill(_tone("#7a5a43", tone), (x, beam+3, 1, 2))
        image.fill(white, (door[0], beam+3, span, ground-beam-3))
        image.fill(_tone("#c9c3b5", tone), (door[0]+1, beam+5, span-2, ground-beam-5))
        image.fill(_tone("#4d6064", tone), (door[0]+2, beam+6, span-4, ground-beam-6))
        image.fill(_tone("#7f9a9a", tone), (door[0]+2, beam+6, span-4, 1))
        image.fill(_tone("#c9c3b5", tone), (center, beam+6, 1, ground-beam-6))
        for x in (door[0]+1, door[1]-2):
            image.set_at((x, beam+4), "#f3d98f")
        for x in (x0, door[0]-2, door[1], x1-2):
            image.fill(white, (x, beam, 2, ground-beam))
            image.fill(light, (x, beam, 1, ground-beam))
    # Two shallow steps up to the door.
    image.fill(_tone("#9c988f", tone), (x0, ground, width, 2))
    image.fill(_tone("#d4d0c4", tone), (x0, ground, width, 1))


def _sliver(image, x0, x1, tone, rng):
    """End walls seen almost edge-on."""
    width = x1-x0
    image.fill(_tone(ROSE_DARK, tone*.9), (x0, CROWN, width, HEIGHT-2))
    image.fill(_tone(WHITE_SHADE, tone), (x0, CROWN, 1, HEIGHT-5))
    for floor in range(1, FLOORS):
        if width >= 3:
            image.fill(_tone("#e3ddd2", tone), (x0+1, _floor_top(floor)+6, width-1, 2))


def _plinth(image, x0, x1, tone):
    """Red brick base under the ground floor, interrupted by the portico."""
    top = CROWN+HEIGHT-5
    image.fill(_tone(BRICK, tone), (x0, top, x1-x0, 3))
    for y in (top, top+2):
        for x in range(x0+(y-top), x1, 3):
            image.fill(_tone(BRICK_DARK, tone), (x, y, 1, 1))
    image.fill(_tone(BRICK_LIGHT, tone), (x0, top, x1-x0, 1))
    image.fill(_tone("#5d4a46", tone), (x0, CROWN+HEIGHT-2, x1-x0, 2))


_MODULES = {"tower": _tower, "recess": _recess, "core": _core, "sliver": _sliver}


def _split(width, parts):
    """Lay modules out across a face: fixed widths, the towers share the rest
    (a face without towers stretches its last module)."""
    fixed = sum(size for kind, size in parts if kind != "tower")
    towers = [i for i, (kind, _) in enumerate(parts) if kind == "tower"] or [len(parts)-1]
    spare = width-fixed
    layout, x = [], 0
    for i, (kind, size) in enumerate(parts):
        if i in towers:
            rank = towers.index(i)
            size = spare*(rank+1)//len(towers)-spare*rank//len(towers)
        layout.append((kind, x, x+size))
        x += size
    return layout


# Facade programmes by edge, counted from the long southeast front.
_PROGRAMS = {
    0: (("tower", 0), ("recess", 8), ("tower", 0), ("core", 25),
        ("tower", 0), ("recess", 8), ("tower", 0)),
    26: (("tower", 0), ("recess", 8), ("tower", 0), ("recess", 8), ("tower", 0)),
    28: (("recess", 0),),
}


def _facade(index, width, tone, rng):
    image = pygame.Surface((width, TOTAL), pygame.SRCALPHA)
    parts = _PROGRAMS.get(index, (("tower", 0),) if width >= 8 else (("sliver", 0),))
    layout = _split(width, parts)
    for kind, x0, x1 in layout:
        _MODULES[kind](image, x0, x1, tone, rng)
    for kind, x0, x1 in layout:
        if kind == "core" and width >= 19:
            if x0:
                _plinth(image, 0, x0, tone)
            _plinth(image, x1, width, tone)
            break
    else:
        _plinth(image, 0, width, tone)
    return image, layout


def _ornaments(wall, feet, top, center, tone):
    """The moon window and 新齋 lettering on the white core.

    Both are sheared less than the diagonal wall, so the round opening and
    the two glyphs stay legible rather than collapsing into slanted bars."""
    slope = (feet[-1]-feet[0])/max(1, len(feet)-1)*.4
    origin = feet[center]-top-TOTAL

    def put(dx, row, color):
        wall.set_at((center+dx, origin+row+round(dx*slope)), color)

    # The round opening looks through to the balconies behind it.
    middle, radius = _floor_top(4)+1, 5
    for dy in range(-radius-2, radius+3):
        for dx in range(-radius-2, radius+3):
            distance = (dx*dx+dy*dy)**.5
            if distance <= radius:
                color = BALCONY if (dy+radius) % 3 == 2 else "#382d2e"
            elif distance <= radius+1.2:
                color = WHITE_SHADE if dx+dy > 0 else WHITE_LIGHT
            elif distance <= radius+2.2 and dx+dy > 2:
                color = WHITE_SHADE
            else:
                continue
            put(dx, middle+dy, _tone(color, tone))
    for g, glyph in enumerate(_GLYPHS):
        for y, row in enumerate(glyph):
            for x, bit in enumerate(row):
                if bit == "#":
                    put(x-5, _floor_top(2)-6+g*11+y, LETTER)


def _normalized(rings):
    """The single traced ring, wound so south faces run left to right,
    starting at the long southeast front. None if the footprint changed."""
    if len(rings) != 1 or len(rings[0]) != 30:
        return None
    ring = list(rings[0])
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) > 0:
        ring.reverse()
    start = max(range(len(ring)), key=lambda i: ring[i].distance_to(ring[(i+1) % len(ring)]))
    ring = ring[start:]+ring[:start]
    for i, (x, y) in ((0, (134, 228)), (1, (239, 138)), (16, (95, 144)),
                      (26, (9, 224)), (27, (80, 229)), (28, (82, 209))):
        if ring[i].distance_to((x, y)) > 3:
            return None
    return ring


def _erode(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _box(roof, base, height, walls, cap, trim):
    """A rooftop stair hall or plant room drawn into the flat roof.

    ``base`` runs clockwise on screen, so its south faces run leftwards."""
    raised = [p-pygame.Vector2(0, height) for p in base]
    pygame.draw.polygon(roof, "#8f8a84", [p+pygame.Vector2(3, 2) for p in base])
    for a, b, c, d in zip(base, base[1:]+base[:1], raised[1:]+raised[:1], raised):
        if (b-a).x < 0:
            pygame.draw.polygon(roof, walls, [a, b, c, d])
            pygame.draw.line(roof, trim, d, c)
    pygame.draw.polygon(roof, "#8b8781", [p+pygame.Vector2(1, 1) for p in raised])
    pygame.draw.polygon(roof, cap, raised)
    pygame.draw.lines(roof, trim, True, raised)


def _roof(mask, ring, layout, rng):
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill(CONCRETE)
    a, b = ring[0], ring[1]
    length = a.distance_to(b)
    along = (b-a)/length
    inward = pygame.Vector2(along.y, -along.x)

    def slab(u, v):
        return a+along*u+inward*v

    # Waterproofing seams follow the long slab.
    for v in range(6, 110, 9):
        pygame.draw.line(roof, "#b2ada3", slab(-120, v), slab(length+40, v))
    for u in range(-120, round(length)+40, 11):
        pygame.draw.line(roof, "#b5b0a6", slab(u, 0), slab(u, 110))
    w, h = roof.get_size()
    for _ in range(w*h//30):
        x, y = rng.randrange(w), rng.randrange(h)
        roof.fill(rng.choice(("#cfcac0", "#aea99f")), (x, y, rng.randint(1, 2), 1))
    # Coping, inner parapet shadow and the drained roof plane.
    eroded = mask
    for color in ("#f3eee0", "#d9d2c4", "#8f8a84"):
        inner = _erode(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner
    # Lower roofs over the balcony slots continue the facade recesses.
    width = round(b.x)-round(a.x)
    for kind, x0, x1 in layout:
        if kind != "recess":
            continue
        u0, u1 = x0/width*length, x1/width*length
        pygame.draw.polygon(roof, "#8f8a84", [slab(u0, 0), slab(u1, 0), slab(u1, 9), slab(u0, 9)])
        pygame.draw.polygon(roof, "#9e9993", [slab(u0+1, 0), slab(u1-1, 0), slab(u1-1, 7), slab(u0+1, 7)])
        pygame.draw.line(roof, "#706b67", slab(u0, 9), slab(u1, 9))
    # The white core's stair hall, then plant rooms on the two end blocks.
    middle = length/2
    _box(roof, [slab(middle-9, 22), slab(middle+9, 22), slab(middle+9, 9), slab(middle-9, 9)],
         8, WHITE, "#cfcabd", WHITE_SHADE)
    west = (ring[21]+ring[27])/2
    north = (ring[4]+ring[10])/2
    for center, size in ((west, (16, 12)), (north, (18, 13))):
        x, y = round(center.x-size[0]/2), round(center.y-size[1]/2)
        _box(roof, [pygame.Vector2(x, y), pygame.Vector2(x+size[0], y),
                    pygame.Vector2(x+size[0], y+size[1]), pygame.Vector2(x, y+size[1])],
             7, ROSE_DARK, "#c9c4b8", WHITE)
    # Stainless water tanks on the north block.
    for i in range(3):
        x, y = round(north.x-12+i*9), round(north.y-22)
        pygame.draw.ellipse(roof, "#6f716f", (x, y+2, 8, 6))
        roof.fill("#a9aeab", (x, y-2, 8, 6))
        pygame.draw.ellipse(roof, "#d8dcd8", (x, y-5, 8, 6))
        pygame.draw.ellipse(roof, "#f4f6f1", (x+2, y-4, 3, 2))
    roof.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def hsin_dorm_props(shape, rings, mask):
    ring = _normalized(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []

    def emit(image, x, y, foot, kind):
        rect = image.get_rect(topleft=(round(origin.x+x), round(origin.y+y)))
        props.append(Prop(image, rect, (origin.y+foot)/ART_SCALE, kind, ("building", shape.id)))

    front = None
    for index, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        x0, x1 = round(a.x), round(b.x)
        if x1 <= x0:
            continue
        width = x1-x0
        normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
        tone = 1-.08*max(0, normal.x)-.16*max(0, -normal.x)
        texture, layout = _facade(index, width, tone, rng)
        if index == 0:
            front = layout
        feet = [round(a.y+(b.y-a.y)*(i+.5)/width) for i in range(width)]
        top = min(feet)-TOTAL
        wall = pygame.Surface((width, max(feet)-top), pygame.SRCALPHA)
        for i, foot in enumerate(feet):
            wall.blit(texture, (i, foot-TOTAL-top), (i, 0, 1, TOTAL))
        for kind, left, right in layout:
            if kind == "core":
                _ornaments(wall, feet, top, left+(right-left)//2, tone)
        # Short strips sort against walkers at each column's own foot.
        for left in range(0, width, 4):
            strip = pygame.Rect(left, 0, min(4, width-left), wall.get_height())
            box = wall.subsurface(strip).get_bounding_rect().move(strip.topleft)
            if box:
                emit(wall.subsurface(box).copy(), x0+box.x, top+box.y,
                     feet[left+strip.width//2], "building-wall")
    roof = _roof(mask, ring, front, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")
    return props
