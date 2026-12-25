"""國立清華大學王默人周安儀文學館 (NTHU Literature Museum, 田中央聯合建築師事務所, 2024).

Exterior photographs, aerials and drawings followed:
- NTHU Secretariat inauguration photos (2024-06-27), day and night views of the
  prow and the lake-side front: https://www.nthu.edu.tw/hotNews/content/1181
- 建築師雜誌 2025-10 drone view, materials (鋼構、杉木模紋清水混凝土、洗石子) and the
  14.75 m height: https://www.twarchitect.org.tw/works/清華大學王默人周安儀文學館/
- 《實構築》 drone view, passage, berm and west-end photographs:
  https://archi-tec.com.tw/2025/02/清華大學王默人周安儀文學館/
- NTHU Library "清華建築新美學" site plan and aerial rendering:
  https://www.lib.nthu.edu.tw/events/2022/architecture/literature.html
- Satellite view of the folded roof (24.7908°N, 120.9901°E).

map.svg turns this corner of the campus about 133° clockwise from true north, so
the two fronts people photograph both look at the game camera:
- lower left: the real east prow over the car park, with stacked curved
  terraces, the pale ribbon that sweeps down to both slopes, and the big stair;
- lower right: the real north front towards 相思湖, with its long dark window
  and the glazed doors in the passage below;
- bottom: the planted mound between the two mouths of that passage;
- right: the real west flank, a row of washed-stone fins.

The map only traces an ellipse here, which matches the real 28 x 25 m roof. The
footprint is convex, so the whole building sorts at the ellipse's middle row:
anyone on the near side stands below that row, anyone on the far side above it.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..plan_canvas import tone


SIZE = (162, 150)         # The traced ellipse's box, in native art pixels.
MARGIN = 4
HEADROOM = 64             # Roof above the far edge of the ellipse.

# Heights above the pavement, in native art pixels.
PASSAGE = 13              # Underside of the first floor.
SECOND = 32               # Second floor terrace, on top of the sweeping ribbon.
THIRD = 45                # Third floor terrace.
EAVE = 61
CREST = 80                # Where the ridge peaks, just behind the prow.

# Washed-stone (洗石子) walls.
STONE = "#9da19b"
STONE_LIGHT = "#b7bab1"
STONE_DARK = "#7c827f"
STONE_DEEP = "#5d6566"
# Smooth slab edges and cedar-board-marked concrete.
SLAB = "#d3d2c6"
SLAB_LIGHT = "#e6e4d8"
SLAB_SHADE = "#aeaea4"
DECK = "#b2b4ab"
DECK_SHADE = "#93988f"
BOARD = "#c0b79f"
BOARD_LIGHT = "#d5ccb2"
BOARD_DARK = "#9a917b"
# The folded roof: the plane away from the light is the larger one.
ROOF_SUN = "#c9cbc3"
ROOF_SUN_LOW = "#d8d9d0"
ROOF_SHADE = "#9fa6a5"
ROOF_LOW = "#b0b6b3"
ROOF_RIDGE = "#ecebe1"
ROOF_JOINT = "#8a9292"
FASCIA = "#d9dad1"
FASCIA_DARK = "#6b7475"
# Openings.
FRAME = "#cdd2a2"         # Pale yellow-green window frames.
BLACK = "#2a3236"
GLASS = "#3b5357"
GLASS_DEEP = "#2c3f45"
GLASS_SKY = "#8db0ad"
GLASS_WARM = "#e2cf94"
STEEL = "#394348"
STEEL_LIGHT = "#5d6a6f"
TIMBER = "#b98b59"
TIMBER_LIGHT = "#d0a570"
# Bamboo-like blue-green railings and the solar panels.
REED = "#6f9c8e"
REED_LIGHT = "#a5c8b6"
SOLAR = "#2f618f"
SOLAR_LIGHT = "#7fb2d3"
# The hillside.
GRASS = "#7c8c4b"
GRASS_LIGHT = "#9aa65c"
GRASS_DARK = "#5c7040"
SOIL = "#ab9263"
PAVING = "#b4b1a5"
PAVING_LIGHT = "#c8c5b9"
PAVING_DARK = "#96948a"
COBBLE = "#cdc0a0"
COBBLE_LIGHT = "#e3d8ba"
COBBLE_DARK = "#83785f"
LEAF = "#6f8b45"
LEAF_LIGHT = "#a3b55c"
LEAF_DARK = "#4b6638"
LEAF_RED = "#b5603f"
BARK = "#6d5a45"
STAKE = "#33322f"


def _curve(points, steps=8):
    """A smooth open plan curve (Catmull-Rom) through a few hand-set points."""
    points = [pygame.Vector2(p) for p in points]
    ends = [points[0]*2-points[1], *points, points[-1]*2-points[-2]]
    result = []
    for p, a, b, q in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            t = i/steps
            result.append(((a*2)+(b-p)*t+(p*2-a*5+b*4-q)*t*t+(a*3-p-b*3+q)*t*t*t)/2)
    return result+[points[-1]]


class _Model:
    """Oblique drawing on the plan: x right, y towards the camera, z up."""

    def __init__(self, identifier):
        self.ink = pygame.Surface((SIZE[0]+2*MARGIN, SIZE[1]+HEADROOM+MARGIN), pygame.SRCALPHA)
        self.rng = Random(seed_for((identifier, "literature")))

    def at(self, x, y, z=0):
        return round(x+MARGIN), round(y+HEADROOM-z)

    def face(self, color, *points):
        pygame.draw.polygon(self.ink, color, [self.at(*p) for p in points])

    def line(self, color, a, b, width=1):
        pygame.draw.line(self.ink, color, self.at(*a), self.at(*b), width)

    def dot(self, color, x, y, z=0, size=(1, 1)):
        self.ink.fill(color, (self.at(x, y, z), size))

    def level(self, color, path, z):
        self.pebbled(color, *[(p[0], p[1], z) for p in path], amount=.06)

    @staticmethod
    def columns(path):
        """Yield (x, far y, near y, distance along the path) left to right."""
        walked, stops = 0, []
        for a, b in zip(path, path[1:]):
            stops.append((a[0], a[1], walked))
            walked += pygame.Vector2(a).distance_to(b)
        stops.append((path[-1][0], path[-1][1], walked))

        def locate(x):
            for a, b in zip(stops, stops[1:]):
                if x <= b[0]:
                    t = max(0, (x-a[0])/(b[0]-a[0]))
                    return a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t
            return stops[-1][1:]

        for x in range(round(stops[0][0]), round(stops[-1][0])):
            (y0, _), (y1, _) = locate(x), locate(x+1)
            yield x, min(y0, y1), max(y0, y1), locate(x+.5)[1]

    def wall(self, path, top, texture):
        """Stand a flat elevation on a left-to-right plan path.

        ``texture`` maps distance along the wall to its own columns, so panes
        narrow where the curved front turns away.
        """
        for x, far, near, along in self.columns(path):
            source = min(texture.get_width()-1, int(along))
            for y in range(round(far), max(round(far)+1, round(near))):
                self.ink.blit(texture, self.at(x, y, top), (source, 0, 1, texture.get_height()))

    def band(self, path, low, high, side, rim, under):
        """A solid slab edge; ``low`` and ``high`` may vary along the path."""
        total = _length(path)
        for x, far, near, along in self.columns(path):
            z0, z1 = (f(along/total) if callable(f) else f for f in (low, high))
            left, upper = self.at(x, far, z1)
            edge = max(upper+1, self.at(x, near, z1)[1])
            lower = self.at(x, near, z0)[1]
            for row in range(upper, lower):
                color = rim if row < edge else under if row >= lower-1 else side
                if color == side and self.rng.random() < .14:
                    color = tone(side, self.rng.choice((.93, 1.05)))
                self.ink.set_at((left, row), color)

    def pebbled(self, color, *points, amount=.12, spread=(.95, 1.04)):
        """A washed-stone plate: a flat plane with single quiet pebbles."""
        corners = [self.at(*p) for p in points]
        box = pygame.draw.polygon(self.ink, color, corners)
        image = pygame.Surface(box.size, pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [(x-box.x, y-box.y) for x, y in corners])
        for _ in range(round(box.w*box.h*amount)):
            x, y = self.rng.randrange(box.w), self.rng.randrange(box.h)
            if image.get_at((x, y)).a:
                self.ink.set_at((box.x+x, box.y+y), tone(color, self.rng.choice(spread)))

    def block(self, x, y, w, d, z, height, top, front, side):
        """A small upright box whose near face looks at the camera."""
        self.face(front, (x, y+d, z), (x+w-1, y+d, z), (x+w-1, y+d, z+height), (x, y+d, z+height))
        self.face(top, (x, y, z+height), (x+w-1, y, z+height), (x+w-1, y+d, z+height), (x, y+d, z+height))
        self.line(side, (x+w-1, y+d, z), (x+w-1, y+d, z+height-1))

    def sapling(self, x, y, height, leaves):
        """A young tree held by the dark tripod stakes seen in every photo."""
        for dx in (-3, 3):
            self.line(STAKE, (x+dx, y+1, 0), (x-dx*.3, y, height*.55))
        self.line(BARK, (x, y, 0), (x, y, height))
        for dz in range(-4, 5):
            for dx in range(-5, 6):
                if dx*dx/25+dz*dz/17 <= 1 and self.rng.random() < .72:
                    lit = dz-dx*.5+self.rng.uniform(-2, 2)
                    self.dot(leaves[1] if lit > 2 else leaves[2] if lit < -1.5 else leaves[0], x+dx, y, height+dz)

    def shrub(self, x, y, radius, z=0):
        """A rounded clump: dark underside, mid green lobes and a few lit leaves."""
        left, foot = self.at(x, y, z)
        lobes = [(0, 0, radius)]
        if radius > 3:
            lobes = [(-radius//2, 1, radius-2), (radius//2, 1, radius-2), (0, -radius//3, radius-1)]
        for color, shift in ((LEAF_DARK, 1), (LEAF, 0)):
            for dx, dy, r in lobes:
                pygame.draw.circle(self.ink, color, (left+dx, foot-radius+dy+shift), r)
        for _ in range(radius*radius//2):
            dx, dy = self.rng.randrange(-radius, radius), self.rng.randrange(-radius, radius//2+1)
            if dx*dx+dy*dy < radius*radius*.5:
                self.ink.fill(LEAF_LIGHT if dy-dx*.3 < 0 else LEAF_DARK, (left+dx, foot-radius+dy, 2, 1))

    def cobbles(self, path, height):
        """Low gabion edge of pale river stones."""
        for x, far, near, _ in self.columns(path):
            left, upper = self.at(x, far, height)
            foot = self.at(x, near, 0)[1]
            for row in range(upper, foot):
                # Three-pixel stones in staggered courses that follow the wall.
                course, across = divmod(foot-row-1, 2)
                joint = across == 0 and course or (x+course*2) % 3 == 0 and self.rng.random() < .8
                self.ink.set_at((left, row), pygame.Color(
                    COBBLE_LIGHT if row == upper or self.rng.random() < .2 else
                    COBBLE_DARK if joint and self.rng.random() < .75 else COBBLE))


def _sheet(width, height, color):
    image = pygame.Surface((max(1, math.ceil(width)), height), pygame.SRCALPHA)
    image.fill(color)
    return image


def _length(path):
    return sum(pygame.Vector2(a).distance_to(b) for a, b in zip(path, path[1:]))


def _stone(width, height, rng, color=STONE):
    wall = _sheet(width, height, color)
    for _ in range(wall.get_width()*height//7):
        x, y = rng.randrange(wall.get_width()), rng.randrange(height)
        wall.set_at((x, y), tone(color, rng.choice((.9, .94, 1.07))))
    return wall


def _window(wall, rect, rng, *, pane=5, transom=None, frame=FRAME, glass=GLASS, warm=.0):
    """Framed glazing: sky in the upper lights, the darker room below."""
    rect = pygame.Rect(rect)
    wall.fill(glass, rect)
    for x in range(rect.x, rect.right, pane):
        wide = min(pane, rect.right-x)
        if rng.random() < .55:
            wall.fill(GLASS_SKY, (x, rect.y, wide, 2))
        if rng.random() < .5:
            wall.fill(GLASS_DEEP, (x, rect.y+rect.h//2+1, wide, rect.h-rect.h//2-1))
        if rng.random() < warm:
            wall.fill(GLASS_WARM, (x+1, rect.bottom-4, max(1, wide-2), 3))
    if transom is not None:
        wall.fill(frame, (rect.x, rect.y+transom, rect.w, 1))
    for x in range(rect.x, rect.right, pane):
        wall.fill(frame, (x, rect.y, 1, rect.h))
    wall.fill(frame, (rect.right-1, rect.y, 1, rect.h))
    wall.fill(frame, (rect.x, rect.y, rect.w, 1))
    wall.fill(frame, (rect.x, rect.bottom-1, rect.w, 1))


# ---------------------------------------------------------------------------
# Plan of each level, from the hillside on the left round the prow to the
# north-west corner. Every path runs left to right, as ``columns`` requires.
# ---------------------------------------------------------------------------

def _path(*points, then=()):
    return [tuple(p) for p in _curve(points)]+list(then)


FOOT = _path((21, 88), (25, 102), (36, 113), (52, 118), then=[(125, 113)])
FLANK = [(125, 113), (150, 66)]
RIBBON = _path((4, 62), (7, 82), (15, 103), (32, 118), (54, 124), then=[(70, 124)])
LEDGE = [(70, 122), (127, 116)]
GLAZED = _path((18, 80), (22, 97), (33, 110), (51, 116), then=[(125, 113)])
TERRACE = _path((20, 76), (23, 94), (32, 108), (46, 115), (62, 117))
CABIN = _path((26, 80), (29, 96), (39, 108), (54, 113), then=[(125, 112)])
RAMP = ((64, 121, SECOND-1), (80, 131, 13))


def _site(m, mask):
    """Hillside and pebble paving: everything that lies flat on the ground."""
    rng = m.rng
    ground = mask.to_surface(setcolor=pygame.Color(GRASS), unsetcolor=(0, 0, 0, 0))
    paving = pygame.Surface(ground.get_size(), pygame.SRCALPHA)
    # Washed pebbles run from the car park through the passage to the lake.
    pygame.draw.polygon(paving, "white", [(30, 104), (44, 150), (126, 150), (136, 122), (124, 104)])
    for y in range(ground.get_height()):
        for x in range(ground.get_width()):
            if not mask.get_at((x, y)):
                continue
            if paving.get_at((x, y)).a:
                color = rng.choice((PAVING_LIGHT, PAVING_DARK)) if rng.random() < .1 else PAVING
            else:
                pick = rng.random()
                color = (GRASS_LIGHT if pick < .07 else GRASS_DARK if pick < .16 else
                         SOIL if pick < .19 else GRASS)
            ground.set_at((x, y), color)
    m.ink.blit(ground, (MARGIN, HEADROOM))


def _hillside(m):
    """The real south slope: planted ground and low trees behind the terraces."""
    for x, y, radius, z in ((26, 34, 7, 34), (17, 42, 8, 32), (9, 52, 7, 26), (6, 66, 5, 20)):
        m.shrub(x, y, radius, z)


def _passage(m):
    """The mine-like passage: dark depth, warm timber and the lake-side doors."""
    rng = m.rng
    wall = _sheet(_length(FOOT), PASSAGE, BLACK)
    right = wall.get_width()
    for x0, x1 in ((30, 38), (44, 53)):
        wall.fill(TIMBER, (x0, 3, x1-x0, PASSAGE-3))
        for x in range(x0, x1, 2):
            wall.fill(TIMBER_LIGHT, (x, 4, 1, PASSAGE-5))
    # Cedar-board-marked concrete either side of the glazed doors.
    edge = right-27
    wall.fill(BOARD, (edge, 2, 27, PASSAGE-2))
    for y in range(4, PASSAGE, 2):
        wall.fill(BOARD_DARK, (edge, y, 27, 1))
    for _ in range(24):
        wall.set_at((edge+rng.randrange(27), rng.randrange(2, PASSAGE)), pygame.Color(BOARD_LIGHT))
    wall.fill(BLACK, (edge+3, 3, 14, PASSAGE-3))
    for x in range(edge+4, edge+16, 4):
        wall.fill(GLASS_SKY, (x, 4, 3, 2))
        wall.fill(GLASS, (x, 7, 3, PASSAGE-7))
    wall.fill(GLASS_WARM, (edge+8, 8, 3, 3))
    wall.fill(BOARD_LIGHT, (edge, 0, 27, 3))
    wall.fill(BLACK, (0, 0, edge, 3))
    m.wall(FOOT, PASSAGE, wall)


def _first_floor(m):
    """Small prow windows under the ribbon and the long dark lake window."""
    rng = m.rng
    height = SECOND-PASSAGE
    wall = _stone(_length(FOOT), height, rng)
    right = wall.get_width()
    for x in (26, 38, 50):
        _window(wall, (x, height-8, 5, 6), rng, pane=4, frame=SLAB, warm=.9)
    _window(wall, (right-42, 4, 31, 9), rng, pane=5, transom=4, frame=STEEL_LIGHT, glass=GLASS_DEEP)
    _window(wall, (right-9, 4, 8, 6), rng, pane=4, frame=STEEL_LIGHT, glass=GLASS_DEEP)
    wall.fill(tone(STONE, .78), (0, 0, right, 4))
    wall.fill(STONE_DARK, (right-44, 0, 1, height))
    wall.fill(STEEL, (0, height-2, right-27, 2))
    wall.fill(STONE_DARK, (right-27, height-1, 27, 1))
    m.wall(FOOT, SECOND, wall)


def _flank(m):
    """The real west side: tall curved fins between two pale slabs."""
    rng = m.rng
    wall = _sheet(_length(FLANK), EAVE, GLASS_DEEP)
    width = wall.get_width()
    floors = ((0, EAVE-THIRD), (EAVE-THIRD, THIRD-SECOND), (EAVE-SECOND, SECOND))
    for floor, (top, tall) in enumerate(floors):
        for x in range(0, width, 8):
            wall.fill(GLASS_SKY if floor < 2 and rng.random() < .6 else GLASS, (x+5, top+tall//3, 3, 4))
            wall.fill(STONE_LIGHT, (x, top, 3, tall))
            wall.fill(STONE, (x+2, top, 1, tall))
            wall.fill(STONE_DEEP, (x+3, top, 1, tall))
            # The lowest fins bow outwards like the ribs of a hull.
            if floor == 2:
                wall.fill(STONE, (x+3, top+tall//3, 1, tall))
        if floor:
            wall.fill(SLAB_SHADE, (0, top-1, width, 3))
            wall.fill(STONE_DEEP, (0, top+2, width, 1))
    wall.fill(STONE_DEEP, (0, 0, width, 3))
    m.wall(FLANK, EAVE, wall)


def _ribbon(m):
    """The concrete band that bows round the prow and dips to the left slope."""
    def drop(t):
        return 14*max(0, 1-t/.3)**1.5

    inner = [(70, 110), (40, 60), (10, 48)]
    m.level(DECK, RIBBON+inner, SECOND)
    m.band(RIBBON, lambda t: SECOND-8-drop(t), lambda t: SECOND-drop(t)*.5, SLAB, SLAB_LIGHT, STONE_DARK)
    for x, _, near, along in m.columns(RIBBON):
        left, low = m.at(x, near, SECOND-8-drop(along/_length(RIBBON)))
        m.ink.fill(SLAB_SHADE, (left, low-4, 1, 2))
        m.ink.fill(STONE, (left, low-2, 1, 1))
    m.level(DECK, LEDGE+[(125, 113), (70, 100)], SECOND)
    m.band(LEDGE, SECOND-3, SECOND+1, SLAB, SLAB_LIGHT, STONE_DARK)


def _second_floor(m):
    """Curved glazing round the prow, then the corner bay over the lake side."""
    rng = m.rng
    height = THIRD-SECOND
    wall = _stone(_length(GLAZED), height, rng)
    right = wall.get_width()
    _window(wall, (8, 2, 26, height-3), rng, pane=5, transom=5, warm=.25)
    _window(wall, (37, 2, 25, height-3), rng, pane=5, transom=5, warm=.25)
    wall.fill(STONE_LIGHT, (34, 0, 3, height))
    wall.fill(STONE_DARK, (62, 0, 1, height))
    _window(wall, (right-57, 5, 7, 6), rng, pane=3)
    _window(wall, (right-43, 5, 16, height-6), rng, pane=4, transom=3)
    # A raking slab climbs to the glazed corner bay above the lake.
    for x in range(right-47, right):
        rise = round((right-x)*.16)
        wall.fill(tone(STONE, .8), (x, 0, 1, rise))
        wall.fill(BOARD_LIGHT, (x, rise, 1, 2))
        wall.fill(BOARD_DARK, (x, rise+2, 1, 1))
    _window(wall, (right-21, 4, 20, height-5), rng, pane=5, transom=4, warm=.3)
    m.wall(GLAZED, THIRD, wall)


def _third_floor(m):
    """The glazed cabin set back behind its railed terrace."""
    rng = m.rng
    m.level(DECK, TERRACE+[(125, 114), (110, 60), (60, 40), (25, 40)], THIRD)
    # Slab edge and thin steel railing of the curved terrace.
    m.band([(61, 116), (125, 114)], THIRD-2, THIRD+2, SLAB, SLAB_LIGHT, STONE_DARK)
    m.band(TERRACE, THIRD-3, THIRD+1, SLAB, SLAB_LIGHT, STONE_DARK)
    height = EAVE+8-THIRD
    wall = _stone(_length(CABIN), height, rng)
    right = wall.get_width()
    wall.fill(STEEL, (0, 0, right, 8))      # The raised gable's steel soffit.
    for x in range(3, right, 6):
        wall.fill(STEEL_LIGHT, (x, 0, 1, 8))
    _window(wall, (13, 9, 28, height-12), rng, pane=6, transom=5, glass=GLASS_DEEP, warm=.35)
    wall.fill(SLAB, (12, height-3, 30, 2))
    _window(wall, (right-56, 8, 25, height-11), rng, pane=5, transom=5, warm=.2)
    _window(wall, (right-27, 8, 25, height-11), rng, pane=5, transom=5, warm=.2)
    for x in (right-60, right-31):
        wall.fill(STONE_LIGHT, (x, 4, 3, height-4))
        wall.fill(STONE_DARK, (x+3, 4, 1, height-4))
    wall.fill(SLAB, (right-56, height-3, 25, 2))
    wall.fill(SLAB, (right-27, height-3, 27, 2))
    m.wall(CABIN, EAVE+8, wall)
    for index, (x, _, near, _) in enumerate(m.columns(TERRACE)):
        left, top = m.at(x, near, THIRD+5)
        m.ink.set_at((left, top), pygame.Color(REED_LIGHT))
        if index % 3 == 0:
            m.ink.fill(REED, (left, top+1, 1, 4))


def _flight(m, low, high, width, count):
    """Level treads: a light edge over a darker riser, nearest step last."""
    low, high = pygame.Vector3(low), pygame.Vector3(high)
    m.face(SLAB, low, high, high+(width, 0, 0), low+(width, 0, 0))
    for i in range(count, 0, -1):
        p, q = low.lerp(high, (i-1)/count), low.lerp(high, i/count)
        m.face(SLAB, (q.x, q.y, q.z), (q.x+width, q.y, q.z), (p.x+width, p.y, q.z), (p.x, p.y, q.z))
        m.face(STONE_DARK, (p.x, p.y, q.z-1), (p.x+width, p.y, q.z-1), (p.x+width, p.y, p.z), (p.x, p.y, p.z))
        m.line(SLAB_LIGHT, (p.x, p.y, q.z), (p.x+width, p.y, q.z))
    return low, high


def _terraces(m):
    """The outdoor flight between the open decks on the real south-east side."""
    # Railed far edge of the upper terrace, where the hill reaches it.
    for i in range(0, 33, 4):
        m.line(REED, (24-i*.1, 42+i, THIRD), (24-i*.1, 42+i, THIRD+4))
    m.line(REED_LIGHT, (24, 42, THIRD+5), (21, 74, THIRD+5))
    low, high = (10, 88, SECOND), (12, 64, THIRD)
    m.face(SLAB, (12, 54, THIRD), (24, 54, THIRD), (22, 66, THIRD), (12, 66, THIRD))
    m.band([(12, 66), (21, 66)], THIRD-3, THIRD, SLAB, SLAB_LIGHT, STONE_DARK)
    low, high = _flight(m, low, high, 8, 9)
    for shift in (0, 8):
        a, b = low+(shift, 0, 0), high+(shift, 0, 0)
        m.line(REED_LIGHT, a+(0, 0, 5), b+(0, 0, 5))
        for i in range(0, 10, 3):
            p = a.lerp(b, i/9)
            m.line(REED, p, p+(0, 0, 4))


def _roof(m):
    """Folded washed-stone plates on one ridge, around a sunken plant deck."""
    west, crest, tip = (139, 34, 74), (62, 88, CREST), (27, 114, 70)
    e, d, s = (115, 8, EAVE), (58, 8, EAVE-1), (31, 30, EAVE-3)

    def fascia(*points, deep=3):
        for a, b in zip(points, points[1:]):
            for k in range(deep, -1, -1):
                m.line(FASCIA_DARK if k == deep else FASCIA, (a[0], a[1], a[2]-k), (b[0], b[1], b[2]-k))

    # Sunken deck with the pebbled flue wall, condensers, tank and ladder.
    m.pebbled(DECK_SHADE, (40, 34, 50), (66, 40, 50), (82, 70, 50), (56, 88, 50), (30, 94, 50), (24, 66, 50))
    m.face(STONE_DEEP, (42, 44, 50), (66, 50, 50), (66, 50, 60), (42, 44, 58))
    for x in (46, 53, 60):
        m.block(x, 48, 6, 3, 50, 6, SLAB_LIGHT, SLAB, SLAB_SHADE)
        m.dot(STONE_DARK, x+2, 51, 54, (2, 2))
    m.block(29, 56, 11, 7, 50, 12, SLAB, STONE, STONE_DARK)
    m.line(SLAB_LIGHT, (29, 56, 62), (39, 56, 62))
    m.block(45, 68, 7, 6, 50, 6, SLAB_LIGHT, SLAB, SLAB_SHADE)
    m.block(30, 78, 9, 5, 50, 3, SLAB, SLAB_SHADE, STONE_DARK)

    # Far sunlit plates.
    inner, notch = (66, 50, 66), (46, 46, 62)
    m.pebbled(ROOF_SUN, west, e, d, (74, 36, 66), inner, (86, 71, 78.5))
    m.pebbled(ROOF_SUN_LOW, d, s, notch, inner, (74, 36, 66))
    m.line(tone(ROOF_SUN, .9), d, (74, 36, 66))
    m.line(tone(ROOF_SUN, .9), (74, 36, 66), inner)
    fascia(s, notch, inner)
    # The prow's sunlit half with the solar panels beside the crest.
    m.pebbled(ROOF_SUN, crest, (86, 71, 78.5), (70, 58, 70), (48, 72, 68), (25, 100, 63), tip)
    fascia((70, 58, 70), (48, 72, 68), (25, 100, 63))
    fascia((25, 100, 63), tip)
    # The wide shaded plate and the flatter leaves stepping along its eaves.
    k1, k2, k3, k4, k5 = (60, 112, 66), (97, 108, 66), (122, 101, 66), (135, 80, 65.5), (148, 56, 65)
    m.pebbled(ROOF_SHADE, west, crest, tip, k1, k2, k3, k4, k5)
    leaves = (
        (1.04, tip, k1, (62, 117, 61), (33, 117, 65)),
        (.97, k1, k2, (99, 114, 62), (63, 115, 62)),
        (1.04, k2, k3, (129, 112, 61), (100, 115, 61)),
        (.93, k3, k4, (144, 85, 61), (129, 112, 61)),
        (1.0, k4, k5, (156, 60, EAVE), (144, 85, 61)),
        (.93, k5, west, (149, 40, 66), (156, 60, EAVE)),
    )
    for amount, *leaf in leaves:
        m.pebbled(tone(ROOF_LOW, amount), *leaf)
    for a, b in ((tip, k1), (k1, k2), (k2, k3), (k3, k4), (k4, k5)):
        m.line(ROOF_JOINT, a, b)
    for points in (((33, 117, 65), (62, 117, 61)), ((63, 115, 62), (99, 114, 62)), ((100, 115, 61), (129, 112, 61)),
                   ((129, 112, 61), (144, 85, 61)), ((144, 85, 61), (156, 60, EAVE)), (tip, (33, 117, 65))):
        fascia(*points)
    # Maintenance railing above the fold, as in the drone photographs.
    last = None
    for t in range(0, 8):
        p = pygame.Vector3(64, 104, 71).lerp((118, 88, 70), t/7)
        m.line(REED, p, p+(0, 0, 3))
        if last:
            m.line(REED_LIGHT, last+(0, 0, 3), p+(0, 0, 3))
        last = p
    # Pebble joints run down each slope; the ridge is the brightest line.
    for t, edge in ((.3, k4), (.55, k3), (.8, k2)):
        m.line(tone(ROOF_SHADE, .94), pygame.Vector3(west).lerp(crest, t), edge)
    for t in (.3, .62):
        a, b = pygame.Vector3(west).lerp((86, 71, 78.5), t), pygame.Vector3(e).lerp(d, t)
        m.line(tone(ROOF_SUN, .94), a, b)
    for points in ((west, crest), (crest, tip)):
        m.line(ROOF_RIDGE, *points, width=2)
    m.line(FASCIA, west, (149, 40, 66))
    m.line(FASCIA, (149, 40, 66), (156, 60, EAVE))
    for points in ((west, e), (e, d), (d, s), ((86, 71, 78.5), (70, 58, 70)), ((70, 58, 70), (48, 72, 68)),
                   ((48, 72, 68), (25, 100, 63))):
        m.line(ROOF_RIDGE, *points)
    # Two rows of panels follow the slope just below the crest.
    corner, along, down = pygame.Vector3(59, 85, 79), pygame.Vector3(20, -14.5, -.5), pygame.Vector3(-8, -8, -4.5)
    m.face(SOLAR, corner, corner+along, corner+along+down, corner+down)
    for i in range(6):
        m.line(SOLAR_LIGHT, corner+along*(i/5), corner+along*(i/5)+down)
    for t in (0, .5, 1):
        m.line(SOLAR_LIGHT, corner+down*t, corner+down*t+along)


def _columns(m):
    """Dark steel columns carry the first floor over the passage mouth."""
    for x, lean in ((45, 0), (57, 0), (65, 3)):
        for shift, color in ((0, STEEL_LIGHT), (1, STEEL), (2, STEEL)):
            m.line(color, (x+shift, 121, 0), (x+shift+lean, 121, PASSAGE))


def _mound(m):
    """The planted berm between the passage mouths, with the ramp off the ribbon."""
    # Cedar-board-marked concrete cheeks curve out from under the building.
    left = ((70, 121), (64, 128), (65, 139), (72, 138), (73, 130), (77, 122))
    right = ((101, 118), (109, 126), (107, 138), (100, 137), (99, 129), (96, 120))
    heights = (0, 0, 0, 6, 12, 14)
    m.face(BOARD_DARK, *[(*p, z) for p, z in zip(left, heights)])
    m.face(BOARD, *[(*p, z) for p, z in zip(right, heights)])
    for t in (.2, .4, .6, .8):
        for side, color in ((left, BOARD), (right, BOARD_LIGHT)):
            low = [pygame.Vector3(*p, z) for p, z in zip(side[:3], heights[:3])]
            high = [pygame.Vector3(*p, z) for p, z in zip(side[:2:-1], heights[:2:-1])]
            points = [a.lerp(b, t) for a, b in zip(low, high)]
            m.line(color, points[0], points[1])
            m.line(color, points[1], points[2])
    m.face(GRASS, (77, 122, 14), (96, 120, 14), (99, 129, 12), (100, 137, 6), (107, 138, 5),
           (86, 146, 5), (65, 139, 5), (72, 138, 6), (73, 130, 12))
    box = pygame.Rect(m.at(72, 126, 14), (28, 28))
    for _ in range(150):
        x, y = m.rng.randrange(box.x, box.right), m.rng.randrange(box.y, box.bottom)
        if m.ink.get_at((x, y)) == pygame.Color(GRASS):
            m.ink.set_at((x, y), m.rng.choice([pygame.Color(c) for c in (GRASS_LIGHT, GRASS_DARK, SOIL, SOIL)]))
    m.cobbles([(65, 139), (74, 144), (86, 147), (98, 144), (107, 138)], 5)
    # The path from the ribbon lands here between bamboo-like railings.
    a, b = (pygame.Vector3(p) for p in RAMP)
    m.face(STONE_DARK, a, b, b+(0, 0, -1), a+(0, 0, -5))
    m.face(SLAB, a, b, b+(11, 0, 0), a+(11, 0, 0))
    m.face(DECK, b, b+(11, 0, 0), b+(17, 6, -5), b+(9, 8, -6))
    m.line(SLAB_LIGHT, a, b)
    for shift in (11, 0):
        for i in range(12):
            p = a.lerp(b, i/11)+(shift, 0, 0)
            m.line(REED_LIGHT if i % 3 == 0 else REED, p, p+(0, 0, m.rng.choice((4, 5, 6))))
    m.sapling(99, 133, 15, (LEAF, LEAF_LIGHT, LEAF_DARK))


def _stair(m):
    """The big stair from the car park to the slope under the ribbon."""
    low, high, width = (33, 133, 0), (12, 103, PASSAGE+1), 13
    # Its washed-stone cheek faces the road.
    m.pebbled(STONE, low, high, (high[0], high[1], 0))
    low, high = _flight(m, low, high, width, 12)
    m.line(SLAB_LIGHT, low, high)
    for shift in (0, width):
        for i in range(19):
            p = low.lerp(high, i/18)+(shift, 0, 0)
            m.line(REED_LIGHT if i % 3 == 0 else REED, p, p+(0, 0, m.rng.choice((4, 5, 6, 7))))


def _planting(m):
    """River-stone edging and the staked saplings around the building."""
    m.cobbles([(3, 88), (7, 100), (15, 113), (26, 125), (35, 132)], 5)
    m.cobbles([(124, 131), (136, 123), (147, 112), (155, 98), (159, 84)], 4)
    greens = (LEAF, LEAF_LIGHT, LEAF_DARK)
    for x, y, radius in ((40, 137, 2), (136, 119, 2), (147, 106, 2), (152, 78, 3), (8, 94, 3)):
        m.shrub(x, y, radius)
    m.sapling(52, 137, 17, greens)
    m.sapling(143, 112, 15, greens)
    m.sapling(153, 92, 13, (LEAF_RED, tone(LEAF_RED, 1.25), tone(LEAF_RED, .75)))


def literature_props(shape, rings, mask):
    """Return the museum as one sorted picture, or nothing for another outline."""
    if len(rings) != 1 or not _is_ellipse(rings[0]):
        return []
    m = _Model(shape.id)
    _site(m, mask)
    _passage(m)
    _first_floor(m)
    _columns(m)
    _ribbon(m)
    _second_floor(m)
    _third_floor(m)
    _terraces(m)
    _hillside(m)
    _flank(m)
    _roof(m)
    _mound(m)
    _stair(m)
    _planting(m)
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE-(MARGIN, HEADROOM)
    box = m.ink.get_bounding_rect()
    return [Prop(m.ink.subsurface(box).copy(), box.move(round(origin.x), round(origin.y)),
                 shape.bounds.centery, "building-wall", ("building", shape.id))]


def _is_ellipse(ring, radii=(79.5, 73.5), tolerance=1.5):
    """The artwork is fitted to the traced ellipse, so verify that outline."""
    xs, ys = [p.x for p in ring], [p.y for p in ring]
    center = pygame.Vector2((min(xs)+max(xs))/2, (min(ys)+max(ys))/2)
    if len(ring) < 24 or any(abs(max(v)-min(v)-2*r) > tolerance for v, r in zip((xs, ys), radii)):
        return False
    return all(abs(math.hypot((p.x-center.x)/radii[0], (p.y-center.y)/radii[1])-1)*radii[1] <= tolerance
               for p in ring)
