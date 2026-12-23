"""清華名人堂 and the 百齡堂 restaurant (水漾餐廳), in native campus art pixels.

Photographs the model follows:
- 名人堂 from the road, with its curved white storeys, red-brown steel posts,
  louvre screen and ribbed concrete blade wall:
  https://attractions.site.nthu.edu.tw/p/16-1515-187045.php?Lang=en
- 百齡堂's restaurant front, with three glazed bays between grey-white brick
  piers under a folded white eave with a black edge:
  https://attractions.site.nthu.edu.tw/p/16-1515-186942.php?Lang=en
- Google Street View of the north-west corner (blade wall, round column, the
  hung steel-and-timber canopy) and Google satellite imagery for the roofs.

The campus map is turned about 147 degrees from north. The camera therefore
sees the real north side (lower right) and the restaurant's east front (lower
left); the curved south-west front faces away and only its posts, louvres and
parapet rise into view. The kitchen annex and the upper hall's north windows
are hidden by trees in every photograph, so those details are inferred.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


# Plan zones and the heights of their roofs.
KITCHEN, CAFE, HALL, MUSIC, BLADE, PLANT, EXHAUST = range(1, 8)
HEIGHTS = {KITCHEN: 18, CAFE: 32, HALL: 42, MUSIC: 58, BLADE: 53, PLANT: 47, EXHAUST: 24}
TOP = max(HEIGHTS.values())

# Local axes: u runs real-west from the restaurant front, v runs real-north.
JOINT_U = 80          # Party wall between 百齡堂 and the Hall of Fame.
CAFE_V = 63.4         # North wall of the restaurant, behind the kitchen.
MUSIC_BOX = (93, 5, 151, 47)
BLADE_U = 165
BLADE_V = 80
EAVE_SOFFIT = 26

# Traced corners, in native pixels from the footprint's top-left corner.
_CORNERS = {
    0: (1.8, 102.5), 1: (110.5, 8.6), -7: (199.2, 24.8), -6: (208.6, 34.8),
    -5: (116.7, 113.1), -4: (133.0, 133.2), -3: (82.4, 174.3),
    -2: (54.9, 142.4), -1: (42.1, 151.3),
}

WHITE = "#f6f4ea"          # Painted walls in the light (east).
WHITE_DIM = "#dcdbd0"
NORTH = "#cfd4d1"          # The same paint on the shaded north side.
NORTH_LIGHT = "#e6e9e3"
NORTH_DIM = "#a9b1b0"
INK = "#2b3439"
GLASS = "#4b646b"
GLASS_LIGHT = "#8eaaa9"
GLASS_SKY = "#bdd0c8"
BLIND = "#cdd5c2"          # Pale blinds behind the restaurant's transoms.
BLIND_DIM = "#b3bdac"
GLOW = "#f0c27a"           # Warm interior light.
LED = "#ffe9b0"
BRICK = "#cbc9bf"          # Grey-white brick piers.
BRICK_JOINT = "#a8a79f"
TRIM_BLACK = "#37383a"     # Black flashing along the restaurant eaves.
STEEL = "#4a3b37"          # Dark canopy steel.
POST = "#8c3b2c"           # Red-brown H-section posts.
POST_LIGHT = "#b55a42"
POST_DARK = "#5c2a24"
LOUVRE = "#54453f"
LOUVRE_LIGHT = "#8b7768"
SLAT = "#9a5b3d"           # Timber slats of the canopy.
CONCRETE = "#b9b7a9"       # Ribbed blade wall.
CONCRETE_LIGHT = "#dad8ca"
CONCRETE_DARK = "#8c8b80"
ROOF = "#d9d5c8"
ROOF_LIGHT = "#e7e3d7"
ROOF_DIM = "#c1bdb0"
COPING = "#faf8ee"
GRAVEL = "#cfccc0"
GRAVEL_LIGHT = "#e4e1d6"
GRAVEL_DARK = "#aba99e"
METAL = "#8b9699"
METAL_LIGHT = "#aeb8b8"
METAL_DARK = "#667275"
SHADOW = "#a5a49b"


def _canonical(rings):
    """Order the outline as se, curve..., nw tip, ..., ne; None if redrawn."""
    if len(rings) != 1 or len(rings[0]) != 31:
        return None
    ring = list(rings[0])
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) < 0:
        ring.reverse()
    first = min(range(len(ring)), key=lambda i: ring[i].distance_to(_CORNERS[0]))
    ring = ring[first:]+ring[:first]
    if any(ring[i].distance_to(corner) > 2.5 for i, corner in _CORNERS.items()):
        return None
    return ring


def _wall(width, height, color):
    """An upright elevation, and a painter measuring z up from the ground."""
    wall = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    wall.fill(color)

    def bar(color, x, z, w, h):
        wall.fill(color, (x, height-z-h, w, h))

    return wall, bar


# ---------------------------------------------------------------------------
# Elevations. One texture column is one screen column of the sloping wall.
# ---------------------------------------------------------------------------

def _glazing(bar, x, w, north, rng, door=False):
    """A restaurant bay: framed lights below a beam, blinds in the transom."""
    frame, dim, glass = ((NORTH_LIGHT, NORTH_DIM, "#3d5359") if north else
                         (WHITE, WHITE_DIM, GLASS))
    bar(frame, x, 1, w, 25)
    bar(glass, x+1, 3, w-2, 10)
    bar(INK, x+1, 3, w-2, 2)                       # Dining chairs and tables.
    for dx in range(rng.randrange(2), w-3, 4):
        bar(GLOW, x+1+dx, 8, 2, 2)                 # Pendant lamps and shelves.
    bar(GLASS_LIGHT, x+1, 12, w-2, 1)
    bar(BLIND_DIM if north else BLIND, x+1, 16, w-2, 8)
    bar(dim, x, 14, w, 1)
    bar(frame, x+1, 7, w-2, 1)
    for i in range(3, w-1, 3):
        bar(frame, x+i, 1, 1, 23)
    if door:
        middle = x+w//2
        bar(frame, middle-3, 1, 7, 13)
        for dx in (-2, 1):
            bar(glass, middle+dx, 3, 2, 10)
            bar(GLOW, middle+dx, 8, 2, 3)
            bar(frame, middle+dx, 7, 2, 1)
        bar(INK, middle, 5, 1, 4)


def _cafe_east(width, rng):
    """百齡堂's front: three glazed bays, the double door in the middle one."""
    wall, bar = _wall(width, HEIGHTS[CAFE], WHITE)
    piers = [(round(width*i/3)-(0 if i == 0 else 3 if i == 3 else 1), 3 if i in (0, 3) else 2)
             for i in range(4)]
    for (x, w), (end, _) in zip(piers, piers[1:]):
        _glazing(bar, x+w, end-x-w, False, rng, door=x not in (0, piers[2][0]))
    for index, (x, w) in enumerate(piers):
        bar(BRICK, x, 0, w, EAVE_SOFFIT)
        for z in range(1, EAVE_SOFFIT, 2):
            bar(BRICK_JOINT, x+(z//2) % w, z, 1, 1)
        if index in (1, 2):  # Black carriage lanterns beside the door.
            bar(INK, x, 13, 2, 4)
            bar(LED, x, 14, 1, 2)
    bar(SHADOW, 0, 0, width, 1)
    bar(LED, 0, 24, width, 1)   # The strip of lights under the eave.
    bar(WHITE_DIM, 0, 25, width, 1)
    return wall


def _cafe_north(width, rng):
    """The restaurant's short return, beside and above the kitchen roof."""
    wall, bar = _wall(width, HEIGHTS[CAFE], NORTH)
    for x in range(3, width-4, 12):
        _glazing(bar, x, min(10, width-x-1), True, rng)
    for x in range(0, width, 12):
        bar(BRICK_JOINT, x, 0, 2, EAVE_SOFFIT)
        for z in range(1, EAVE_SOFFIT, 2):
            bar(NORTH_DIM, x+(z//2) % 2, z, 1, 1)
    bar(NORTH_DIM, 0, 0, width, 1)
    bar("#8f9797", 0, 24, width, 2)
    bar(NORTH_LIGHT, 0, EAVE_SOFFIT, width, 5)
    bar(NORTH, 0, EAVE_SOFFIT, width, 1)
    bar(TRIM_BLACK, 0, HEIGHTS[CAFE]-1, width, 1)
    return wall


def _kitchen(width, north, rng):
    """Plain service wing: grilled windows, a steel door, vents and pipes."""
    base, light, dim = ((NORTH, NORTH_LIGHT, NORTH_DIM) if north else
                        ("#e6e4d9", WHITE, "#bdbbb0"))
    wall, bar = _wall(width, HEIGHTS[KITCHEN], base)
    bar(dim, 0, 0, width, 2)
    bar(METAL_DARK, 0, 16, width, 1)
    bar(METAL_LIGHT, 0, 17, width, 1)
    for x in range(4, width-7, 12):
        if x == 16 and north:
            bar(METAL_DARK, x, 1, 7, 12)
            bar(METAL, x+1, 1, 5, 11)
            bar(METAL_LIGHT, x+1, 8, 5, 1)
            bar(INK, x+5, 5, 1, 2)
            bar(light, x-1, 13, 9, 1)
            continue
        bar(light, x-1, 5, 8, 8)
        bar(GLASS, x, 6, 6, 6)
        bar(GLASS_LIGHT, x, 10, 6, 1)
        for dx in (1, 3, 5):
            bar("#b9c1bd", x+dx, 6, 1, 6)
        bar(dim, x-1, 4, 8, 1)
    if width > 34:
        bar("#eceee8", width-12, 2, 7, 5)     # Outdoor condenser.
        bar(METAL_DARK, width-11, 3, 3, 3)
        bar(METAL_LIGHT, width-3, 0, 1, 17)   # Downpipe.
    for _ in range(width):
        bar(rng.choice((light, dim)), rng.randrange(width), rng.randrange(2, 15), 1, 1)
    return wall


def _hall_north(width, rng):
    """名人堂 towards 綜二館: window bays, then the canopied corner door."""
    wall, bar = _wall(width, HEIGHTS[HALL], NORTH)
    corner = width-29
    # Ground floor: white pilasters between full-height glazing with a transom.
    bays = 3
    for i in range(bays):
        x, end = round(corner*i/bays), round(corner*(i+1)/bays)
        bar(NORTH_LIGHT, x, 0, 2, 20)
        left, w = x+2, end-x-2
        bar("#3d5359", left, 3, w, 15)
        bar("#56726a", left, 3, w, 3)              # The lawn, reflected.
        bar(GLASS_LIGHT, left, 14, w, 4)
        bar(NORTH_LIGHT, left, 12, w, 1)
        for x in (left+w//3, left+2*w//3):
            bar(NORTH_LIGHT, x, 3, 1, 15)
    bar(NORTH_DIM, 0, 0, width, 2)
    # First floor: slab edge, continuous windows and a thin dark eave.
    bar(NORTH_LIGHT, 0, 19, width, 3)
    bar(NORTH_DIM, 0, 18, width, 1)
    bar(GLASS, 2, 26, corner-3, 10)
    bar(GLASS_LIGHT, 2, 30, corner-3, 2)
    bar(GLASS_SKY, 2, 33, corner-3, 3)
    for x in range(2, corner, 5):
        bar(INK, x, 26, 1, 10)
    bar(INK, 2, 32, corner-3, 1)
    bar(NORTH_LIGHT, 1, 25, corner-1, 1)
    bar(NORTH_DIM, 1, 24, corner-1, 1)
    # Recessed corner door behind the round column, below the hung canopy.
    bar("#59646a", corner, 2, 29, 17)
    bar("#33464c", corner+2, 2, 12, 15)
    bar("#648084", corner+2, 8, 12, 3)
    for x in (corner+1, corner+7, corner+14):
        bar(NORTH_LIGHT, x, 2, 1, 15)
    bar("#8d9695", corner+15, 2, 4, 17)            # Fluted infill by the door.
    bar("#a7afac", corner+17, 2, 1, 17)
    column = corner+18
    for dx, color in enumerate((NORTH_DIM, NORTH_LIGHT, WHITE, WHITE, NORTH_LIGHT, NORTH_DIM)):
        bar(color, column+dx, 1, 1, 18)
    # Through the gap: two of the red-brown posts and the bright south walk.
    bar("#7f8d80", column+6, 1, width-column-6, 18)
    bar("#c9c5b4", column+6, 1, width-column-6, 4)
    bar(POST, column+7, 1, 1, 18)
    bar(POST, column+9, 1, 1, 18)
    # The corner's large dark-framed window and its projecting steel bars.
    x = corner+6
    bar(STEEL, x-1, 25, 13, 12)
    bar(GLASS, x, 26, 11, 10)
    bar(GLASS_LIGHT, x, 29, 11, 3)
    bar(GLASS_SKY, x, 33, 11, 3)
    bar(STEEL, x+5, 25, 1, 12)
    for z in (28, 35):
        bar(STEEL, x-3, z, 17, 1)
    bar(NORTH_DIM, 0, 39, width, 1)
    bar("#54595a", 0, 40, width, 2)
    for _ in range(width//2):
        bar(NORTH_DIM, rng.randrange(corner, width), rng.randrange(21, 25), 1, 1)
    return wall


def _blade(width, rng):
    """Freestanding fluted concrete slab with a smooth end and worn ribs."""
    height = HEIGHTS[BLADE]
    wall, bar = _wall(width, height, CONCRETE)
    for x in range(0, width, 3):
        bar(CONCRETE_DARK, x, 0, 1, height)
        bar(CONCRETE_LIGHT, x+1, 0, 1, height)
    for _ in range(width*height//12):
        bar(rng.choice((CONCRETE, CONCRETE_DARK, CONCRETE_LIGHT)),
            rng.randrange(width), rng.randrange(1, height-2), 1, rng.choice((1, 1, 2)))
    bar(CONCRETE_LIGHT, width-3, 0, 3, height)
    bar(COPING, width-1, 0, 1, height)
    bar("#77776f", 0, 0, width, 1)
    bar(CONCRETE_LIGHT, 0, height-1, width, 1)
    return wall


def _slits(width, north):
    """The tall music room, lit only by close groups of narrow slits."""
    base, light, dim = ((NORTH, NORTH_LIGHT, NORTH_DIM) if north else
                        (WHITE, COPING, WHITE_DIM))
    height = HEIGHTS[MUSIC]
    wall, bar = _wall(width, height, base)
    bar(light, 0, height-2, width, 2)
    bar(dim, 0, height-3, width, 1)
    bar(dim, 0, HEIGHTS[HALL], width, 2)
    groups = ((.12, .44), (.56, .88)) if north else ((.2, .8),)
    for start, stop in groups:
        left, right = round(width*start), round(width*stop)
        bar(dim, left-1, 47, right-left+1, 8)
        for x in range(left, right, 3):
            bar(light, x-1, 47, 1, 8)
            bar("#43565d", x, 47, 2, 7)
            bar(GLASS_LIGHT, x, 52, 2, 1)
        bar(light, left-1, 46, right-left+2, 1)
    return wall


def _terrace(width, rng):
    """名人堂's plain east wall above the restaurant and kitchen roofs."""
    wall, bar = _wall(width, HEIGHTS[HALL], WHITE)
    bar(WHITE_DIM, 0, HEIGHTS[CAFE], width, 1)
    bar(WHITE_DIM, 0, HEIGHTS[KITCHEN], width, 1)
    bar(COPING, 0, 40, width, 2)
    bar(WHITE_DIM, 0, 39, width, 1)
    for _ in range(width//2):
        bar(WHITE_DIM, rng.randrange(width), rng.randrange(20, 39), 1, rng.choice((1, 2, 3)))
    return wall


# ---------------------------------------------------------------------------
# The whole building
# ---------------------------------------------------------------------------

class _Hall:
    def __init__(self, shape, ring, mask):
        self.shape, self.ring, self.mask = shape, ring, mask
        self.origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        self.west = (ring[1]-ring[0]).normalize()
        self.north = self.west.rotate(90)
        self.props = []
        self.pad = 24
        width, height = mask.get_size()
        self.ink = pygame.Surface((width+2*self.pad, height+TOP+2*self.pad), pygame.SRCALPHA)

    def rng(self, part):
        return Random(seed_for((self.shape.id, part)))

    def ground(self, u, v):
        return self.ring[0]+self.west*u+self.north*v

    def local(self, x, y):
        p = pygame.Vector2(x+.5, y+.5)-self.ring[0]
        return p.dot(self.west), p.dot(self.north)

    def emit(self, image, x, y, foot, kind="building-wall"):
        box = image.get_bounding_rect()
        if box:
            rect = box.move(round(self.origin.x+x), round(self.origin.y+y))
            self.props.append(Prop(image.subsurface(box).copy(), rect,
                                   (self.origin.y+foot)/ART_SCALE, kind,
                                   ("building", self.shape.id)))

    # Raised details are drawn in (u, v, z), then cut into depth-sorted slices.
    def point(self, u, v, z=0):
        p = self.ground(u, v)
        return round(p.x)+self.pad, round(p.y-z)+self.pad+TOP

    def face(self, color, *corners):
        pygame.draw.polygon(self.ink, color, [self.point(*c) for c in corners])

    def line(self, color, a, b, width=1):
        pygame.draw.line(self.ink, color, self.point(*a), self.point(*b), width)

    def flush(self, a, b, step=5):
        """Cut the ink into columns sorted along the ground line from a to b."""
        a, b = self.ground(*a), self.ground(*b)
        bounds = self.ink.get_bounding_rect()
        for x in range(bounds.left, bounds.right, step):
            strip = self.ink.subsurface((x, bounds.top, min(step, bounds.right-x), bounds.h))
            t = 0 if a.x == b.x else (x+step/2-self.pad-a.x)/(b.x-a.x)
            self.emit(strip, x-self.pad, bounds.top-self.pad-TOP,
                      a.y+(b.y-a.y)*max(0, min(1, t)))
        self.ink.fill((0, 0, 0, 0), bounds)

    def zones(self):
        """Classify every footprint pixel; the zone decides its roof height."""
        width, height = self.mask.get_size()
        u0, v0, u1, v1 = MUSIC_BOX
        rows = []
        for y in range(height):
            row = [0]*width
            for x in range(width):
                if not self.mask.get_at((x, y)):
                    continue
                u, v = self.local(x, y)
                if u < JOINT_U or v > 86:
                    row[x] = (CAFE if v < CAFE_V else EXHAUST if 56 <= u < 68 and 86 <= v < 95
                              else KITCHEN)
                elif u >= BLADE_U and v >= BLADE_V:
                    row[x] = BLADE
                elif u0 <= u < u1 and v0 <= v < v1:
                    row[x] = MUSIC
                elif 96 <= u < 138 and 63 <= v < 71 and (u-96) % 11 < 8:
                    row[x] = PLANT
                else:
                    row[x] = HALL
            rows.append(row)
        return rows

    def plans(self):
        """One flat roof plan per level, so no colour bleeds across a step."""
        rng = self.rng("roof")
        plan = None

        def sheet(color):
            nonlocal plan
            plan = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
            plan.fill(color)
            return plan

        def spot(u, v):
            p = self.ground(u, v)
            return round(p.x), round(p.y)

        def slab(color, u0, v0, u1, v1):
            pygame.draw.polygon(plan, color, [spot(u0, v0), spot(u1, v0),
                                              spot(u1, v1), spot(u0, v1)])

        def seam(color, a, b, w=1):
            pygame.draw.line(plan, color, spot(*a), spot(*b), w)

        def speckle(colors, box, count):
            for _ in range(count):
                x, y = spot(rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]))
                plan.fill(rng.choice(colors), (x, y, rng.choice((1, 1, 2)), 1))

        # Hall: pale waterproofing with seams, stains and a timber roof deck.
        hall = sheet(ROOF)
        for u in range(94, 202, 14):
            seam(ROOF_DIM, (u, -4), (u, 90))
        for v in (24, 52, 72):
            seam(ROOF_DIM, (80, v), (204, v))
        speckle((ROOF_LIGHT, ROOF_DIM, "#d3c9b8"), (80, 0, 202, 84), 640)
        pygame.draw.lines(plan, SHADOW, False, self.ring[1:-5], 11)
        pygame.draw.lines(plan, ROOF_LIGHT, False, self.ring[1:-5], 9)
        pygame.draw.lines(plan, COPING, False, self.ring[1:-5], 6)
        seam(SHADOW, (80, 79), (BLADE_U, 79))
        seam(COPING, (80, 82), (BLADE_U, 82), 4)
        seam(COPING, (81, 0), (81, 84), 3)
        u0, v0, u1, v1 = MUSIC_BOX
        slab(SHADOW, u0+3, v1, u1+5, v1+8)        # Cast by the music room.
        slab(SHADOW, u1, v0+6, u1+5, v1+8)
        slab("#6e655b", 84, 57, 128, 62)          # Timber walkway.
        for u in range(84, 128, 3):
            seam("#8d8172", (u, 57), (u, 62))
        for u in range(96, 138, 11):              # Condensers' shadows.
            slab(SHADOW, u+1, 68, u+10, 74)
            slab("#dfe2dc", u, 63, u+8, 71)
            x, y = spot(u+4, 67)
            pygame.draw.circle(plan, METAL_DARK, (x, y), 3)
            pygame.draw.circle(plan, METAL_LIGHT, (x, y), 1)

        # The music room's own roof, with a white upstand all the way round.
        music = sheet("#e4e0d4")
        for u in range(u0+12, u1-4, 12):
            seam("#cfcbbe", (u, v0), (u, v1))
        seam("#cfcbbe", (u0, 26), (u1, 26))
        speckle((ROOF_LIGHT, "#d4d0c3"), (u0+2, v0+2, u1-2, v1-2), 150)
        seam(SHADOW, (u0+2, v0+4), (u1-2, v0+4))
        for a, b in (((u0, v0), (u1, v0)), ((u0, v1), (u1, v1)),
                     ((u0, v0), (u0, v1)), ((u1, v0), (u1, v1))):
            seam(COPING, a, b, 4)

        # Blade wall: a pale cap, darker along the side facing the roof.
        blade = sheet(CONCRETE_LIGHT)
        seam(CONCRETE_DARK, (BLADE_U, BLADE_V), (204, BLADE_V), 2)
        seam(COPING, (BLADE_U, 84), (204, 84), 2)

        # Restaurant: pale gravel inside the black edge of the folded eaves.
        cafe = sheet(GRAVEL)
        speckle((GRAVEL_LIGHT, GRAVEL_LIGHT, GRAVEL_DARK, "#b7b4a8"), (0, 0, 79, 63), 900)
        for u in (27, 53):
            seam(GRAVEL_DARK, (u, 0), (u, CAFE_V))
            seam(GRAVEL_LIGHT, (u+1, 0), (u+1, CAFE_V))
        slab(SHADOW, 75, 0, JOINT_U, CAFE_V)
        seam(TRIM_BLACK, (-1, CAFE_V-1), (JOINT_U, CAFE_V-1), 2)
        seam(COPING, (0, CAFE_V-4), (JOINT_U, CAFE_V-4), 2)
        for u, v in ((16, 44), (40, 18), (62, 42)):  # Drains and small vents.
            x, y = spot(u, v)
            pygame.draw.circle(plan, GRAVEL_DARK, (x+1, y+1), 3)
            pygame.draw.circle(plan, METAL_LIGHT, (x, y), 2)
            plan.set_at((x, y), INK)

        # Kitchen: standing-seam metal, with the higher wall's shadow on it.
        kitchen = sheet(METAL)
        for u in range(12, 80, 5):
            seam(METAL_DARK, (u, CAFE_V), (u, 116))
            seam(METAL_LIGHT, (u+1, CAFE_V), (u+1, 116))
        slab(METAL_DARK, 10, CAFE_V, JOINT_U, CAFE_V+8)
        slab(METAL_DARK, 56, 94, 72, 101)         # Extract fan and its shadow.
        slab("#d7dad4", 56, 86, 68, 95)
        slab(INK, 59, 88, 65, 93)
        for u in (60, 62, 64):
            seam(METAL_LIGHT, (u, 88), (u, 93))
        seam("#c5cbc7", (10, 107), (84, 107), 3)
        seam("#c5cbc7", (15, CAFE_V), (15, 112), 3)
        return {HALL: hall, PLANT: hall, MUSIC: music, BLADE: blade,
                CAFE: cafe, KITCHEN: kitchen, EXHAUST: kitchen}

    def volumes(self):
        """Project plan and elevations together, so height steps never gap."""
        ring = self.ring
        width, height = self.mask.get_size()
        zones = self.zones()
        plans = self.plans()
        left = {"cafe": ring[0].x, "ne": ring[-1].x, "east": ring[-2].x,
                "kitchen": ring[-3].x, "hall": ring[-5].x}
        rng = self.rng("walls")
        blade = round(self.ground(BLADE_U, 84).x)
        u0, v0, u1, v1 = MUSIC_BOX
        walls = {
            "cafe-east": (_cafe_east(round(left["ne"]-left["cafe"])+1, rng), left["cafe"]),
            "cafe-north": (_cafe_north(80, rng), left["ne"]),
            "kitchen-east": (_kitchen(round(left["kitchen"]-left["east"])+1, False, rng), left["east"]),
            "kitchen-north": (_kitchen(round(ring[-4].x-left["kitchen"])+2, True, rng), left["kitchen"]),
            "hall-north": (_hall_north(blade-round(left["hall"]), rng), left["hall"]),
            "blade": (_blade(width-blade, rng), blade),
            "hall-east": (_terrace(60, rng), self.ground(JOINT_U, 0).x),
            "music-north": (_slits(round((u1-u0)*self.west.x)+2, True), self.ground(u0, v1).x),
            "music-east": (_slits(round((v1-v0)*self.north.x)+2, False), self.ground(u0, v0).x),
        }

        def facing(zone, below, x, y):
            if zone == MUSIC:
                return "music-north" if self.local(x, y+1)[1] >= v1 else "music-east"
            if zone == CAFE:
                return "cafe-east" if below == 0 and x < left["ne"] else "cafe-north"
            if zone == KITCHEN:
                return "kitchen-east" if x < left["kitchen"] else "kitchen-north"
            if zone == HALL:
                return "hall-north" if below == 0 else "hall-east"
            return "blade" if zone == BLADE else "plant"

        for top in range(0, height, 3):
            rows = range(top, min(height, top+3))
            roof = pygame.Surface((width, TOP+3), pygame.SRCALPHA)
            wall = pygame.Surface((width, TOP+3), pygame.SRCALPHA)
            for y in rows:
                for x, zone in enumerate(zones[y]):
                    if not zone:
                        continue
                    raised = HEIGHTS[zone]
                    roof.set_at((x, y-top+TOP-raised), plans[zone].get_at((x, y)))
                    below = zones[y+1][x] if y+1 < height else 0
                    drop = raised-HEIGHTS.get(below, 0)
                    if drop <= 0:
                        continue
                    at = x, y-top+1+TOP-raised
                    name = facing(zone, below, x, y)
                    if name == "plant":  # Roof machinery: plain light casings.
                        wall.fill("#bcc3c0", (*at, 1, drop))
                        wall.set_at((x, at[1]+2), METAL_DARK)
                        continue
                    texture, start = walls[name]
                    column = max(0, min(texture.get_width()-1, round(x-start)))
                    wall.blit(texture, at, (column, texture.get_height()-raised, 1, drop))
            # Walls of the same rows stand in front of the roofs beside them.
            self.emit(roof, 0, top-TOP, rows[-1]+1, "building-roof")
            for box in pygame.mask.from_surface(wall).get_bounding_rects():
                self.emit(wall.subsurface(box), box.x, top-TOP+box.y, rows[-1]+1)

    def curved_front(self):
        """Posts and louvres of the far front, seen over the curved parapet."""
        curve = self.ring[1:-6]
        lengths = [0]
        for a, b in zip(curve, curve[1:]):
            lengths.append(lengths[-1]+a.distance_to(b))

        def along(distance, out):
            i = next(i for i in range(1, len(curve)) if lengths[i] >= distance or i == len(curve)-1)
            a, b = curve[i-1], curve[i]
            outward = (b-a).normalize().rotate(-90)
            return a.lerp(b, (distance-lengths[i-1])/a.distance_to(b))+outward*out

        def put(points, color, w=1, polygon=False):
            points = [(round(x)+self.pad, round(y)+self.pad+TOP) for x, y in points]
            if polygon:
                pygame.draw.polygon(self.ink, color, points)
            else:
                pygame.draw.lines(self.ink, color, False, points, w)

        total = lengths[-1]
        screen = [along(total*(.60+.39*i/24), 4) for i in range(25)]
        for z in range(28, 47):  # Horizontal aluminium blades with open gaps.
            if z % 3:
                put([p-(0, z) for p in screen], LOUVRE_LIGHT if z % 3 == 1 else LOUVRE)
        posts = [total*f for f in (.60, .70, .80, .90, .985)]+[total*f for f in (.16, .21, .26, .31)]
        for distance in posts:
            foot = along(distance, 5)
            for dx, color in ((-1, POST_LIGHT), (0, POST), (1, POST_DARK)):
                put([foot+(dx, -24), foot+(dx, -49)], color)
        far = min(p.y for p in curve)
        bounds = self.ink.get_bounding_rect()
        self.emit(self.ink.subsurface(bounds), bounds.x-self.pad, bounds.y-self.pad-TOP, far-3)
        self.ink.fill((0, 0, 0, 0))

    def eaves(self):
        """The restaurant's folded white eave: three stepped plates."""
        top = HEIGHTS[CAFE]
        # Far (south) overhang, mostly hidden behind its own roof.
        self.face(GRAVEL, (-2, -3, top), (JOINT_U, -3, top), (JOINT_U, 1, top), (-2, 1, top))
        self.line(TRIM_BLACK, (-2, -3, top), (JOINT_U, -3, top))
        self.flush((-2, -3), (JOINT_U, -3), step=12)
        for start, stop, out in ((-3, 21, 2), (21, 42, 2.7), (42, CAFE_V+3, 3.4)):
            self.face(GRAVEL_LIGHT, (2, start, top), (-out, start, top), (-out, stop, top), (2, stop, top))
            self.face(WHITE, (-out, start, EAVE_SOFFIT), (-out, stop, EAVE_SOFFIT),
                      (-out, stop, top), (-out, start, top))
            self.line(WHITE_DIM, (-out, start, EAVE_SOFFIT), (-out, stop, EAVE_SOFFIT))
            self.line(TRIM_BLACK, (-out, start, top), (-out, stop, top), 2)
            self.line(WHITE_DIM, (-out, start, EAVE_SOFFIT), (-out, start, top-1))
        # The last plate turns the corner above the short north return.
        edge = CAFE_V+3
        self.face(NORTH_LIGHT, (-3.4, edge, EAVE_SOFFIT), (13, edge, EAVE_SOFFIT), (13, edge, top), (-3.4, edge, top))
        self.face(GRAVEL_LIGHT, (-2, CAFE_V-1, top), (13, CAFE_V-1, top), (13, edge, top), (-2, edge, top))
        self.line(NORTH_DIM, (-3.4, edge, EAVE_SOFFIT), (13, edge, EAVE_SOFFIT))
        self.line(TRIM_BLACK, (-3.4, edge, top), (13, edge, top), 2)
        self.flush((-3.4, -3), (-3.4, edge))

    def roof_terrace(self):
        """Dark slatted screen and pale pickets on 名人堂's roof edge."""
        z = HEIGHTS[HALL]
        for v in range(2, 30, 3):
            self.line("#8f938e", (82, v, z), (82, v, z+6))
        self.line("#b9bbb3", (82, 2, z+6), (82, 29, z+6))
        self.face("#5a4037", (82, 30, z+1), (82, 74, z+1), (82, 74, z+8), (82, 30, z+8))
        for level, color in ((3, "#7b5646"), (6, "#7b5646"), (8, "#a0745b")):
            self.line(color, (82, 30, z+level), (82, 74, z+level))
        for v in (30, 44, 59, 74):
            self.line("#3f2f2a", (82, v, z), (82, v, z+8))
        self.flush((82, 2), (82, 74), step=4)

    def canopy(self):
        """Hung steel frame with timber slats over the north-west door."""
        z, v0, v1 = 20, 84, 92
        u0, u1 = 128, 160
        self.face((58, 44, 40, 150), (u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z))
        for v in (v0+1, v0+3, v0+5):
            self.line(SLAT, (u0, v, z), (u1, v, z))
        for u in (u0, u0+11, u0+21, u1):
            self.line(STEEL, (u, v0, z), (u, v1, z))
        self.line(STEEL, (u0, v1, z-1), (u1, v1, z-1), 2)
        self.line("#a98672", (u0, v1, z+1), (u1, v1, z+1))
        self.line(STEEL, (u1-3, v1, z+1), (u1-3, v0, z+15))  # Diagonal tie rod.
        self.flush((u0, v1), (u1, v1))
        # A shallow landing with one step up to the door.
        for v, top, color in ((89, 1, "#b9b6a9"), (87, 3, "#d5d2c5")):
            self.face("#8f8d82", (130, v, 0), (150, v, 0), (150, v, top), (130, v, top))
            self.face(color, (130, 84, top), (150, 84, top), (150, v, top), (130, v, top))
        self.flush((130, 85), (150, 85))

    def forecourt(self):
        """Bistro tables, chairs and pots kept close to the restaurant front."""
        rng = self.rng("forecourt")

        def finish(v, out):
            self.flush((-out, v), (-out, v), step=40)

        def pot(v, out, box, leaves):
            x, y = self.point(-out, v)
            pygame.draw.rect(self.ink, box, (x-2, y-3, 5, 3))
            pygame.draw.line(self.ink, "#8c867b", (x-2, y), (x+2, y))
            for _ in range(17):
                self.ink.fill(rng.choice(leaves), (x+rng.randint(-3, 2), y-rng.randint(4, 9), 2, 1))
            finish(v, out)

        green = ("#3f6b41", "#5f8f4b", "#86ad57", "#2f5237")
        pot(-1, 5, "#e8e6dc", green+("#d77f93",))
        for v in (11, 52):
            x, y = self.point(-6, v)
            for dx, dy in ((-6, 0), (5, 1)):           # Steel chairs.
                pygame.draw.line(self.ink, "#7d8789", (x+dx, y+dy), (x+dx, y+dy-5))
                pygame.draw.line(self.ink, "#c7cdca", (x+dx-1, y+dy-3), (x+dx+1, y+dy-3))
                self.ink.set_at((x+dx+1, y+dy-1), "#7d8789")
            pygame.draw.line(self.ink, INK, (x, y+1), (x, y-4))
            pygame.draw.line(self.ink, INK, (x-2, y+1), (x+2, y+1))
            pygame.draw.ellipse(self.ink, "#9aa19f", (x-4, y-6, 9, 4))
            pygame.draw.ellipse(self.ink, "#eeeee6", (x-4, y-7, 9, 4))
            finish(v+1, 6)
        pot(42, 4, "#a5563d", green)
        pot(CAFE_V+1, 5, "#a5563d", green+("#c9504a",))


def hall_of_fame_props(shape, rings, mask):
    """Both connected blocks on the unchanged 清華名人堂、餐廳 footprint."""
    ring = _canonical(rings)
    if ring is None:
        return []
    hall = _Hall(shape, ring, mask)
    hall.curved_front()
    hall.volumes()
    hall.roof_terrace()
    hall.eaves()
    hall.canopy()
    hall.forecourt()
    return hall.props
