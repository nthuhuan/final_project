"""清華實驗室: nine storeys of pink brick, louvres and teal glass (2018).

Photographs by the university and by the architects, J.C. Yang & Partners:
https://attractions.site.nthu.edu.tw/p/16-1515-187058.php?Lang=en
https://www.nthu.edu.tw/hotNews/content/636
https://www.twarchitect.org.tw/works/清華大學清華實驗室/
The brick base and the porch were checked in Google Street View (October 2026)
from the campus road. The roof plan follows the NLSC orthophoto
(wmts.nlsc.gov.tw, PHOTO2), which matches the traced outline once shifted.

map.svg turns the campus so that real north-east faces the viewer and real
south-east faces left. The two wings, the court between them and the stair
tower fill the traced rectangle; the stub at its lower right is the skybridge:
- The front wing carries six floors of louvres in a white frame, then a pink
  strip and the corner tower of teal glass. A white belt parts them from three
  floors of plum clinker brick. Below the tower the glass leans in towards a
  porch, whose white slab folds down to the ground like a stair.
- The south-east end, to the left: white walls with balconies and red window
  fins on either side of the pink stair tower.
- The court shows the back wing's window columns and the open galleries that
  join both wings. A terrace with a round light well lies beside it, level with
  the belt, and runs on as the bridge to 創新育成中心.
- The back wing's roof holds the fume scrubbers, fans, ducts and stacks.

Plan x runs north-west along the front and d runs south-west into the building.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


STOREY = 10
FLOORS = 6            # Louvred floors above the brick base.
EAVES = 4             # The white roof slab and the pink band below it.
BASE = 34             # Three floors of brick; the terrace lies on top of them.
HEIGHT = BASE+FLOORS*STOREY+EAVES
RISE = 14             # The stair tower above the other roofs.
BELT = 3              # The white band between brick and louvres.
PORCH = 13            # Top of the slab over the entrance.
RAIL = 5
LAP = 2               # Spare rows of wall that tuck under the roof's edge.

# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (227.0, 1.5), (0.5, 21.0), (15.0, 221.0), (267.1, 201.6), (264.1, 162.6),
    (241.5, 164.5), (241.5, 154.0), (232.0, 154.5), (227.0, 113.0), (237.0, 112.5),
)
# Plan stations, scaled from the orthophoto.
WING = 48             # Depth of the front wing.
END = 192             # Its glass end; the terrace lies beyond.
LOBE = (48, 74)       # The front wing's roof reaches back to the tower here.
TOWER = (58, 74, 138)
COURT = 92            # The back wing's front.
GALLERY = (166, 181)
TERRACE = 221         # The bridge starts here.
SPAN = 266            # It ends at the wall of 創新育成中心, past the outline.
WELL = (206, 62)
BRIDGE = 39

# Stations along the front.
FRAME = 4
LOUVRES = (17, 138)
BAYS = 8
GLASS = 151
PODIUM = 148
FOLD = 122            # The porch slab touches the ground here.
STEPS = (200, 227)

WHITE = "#f3f1ea"
WHITE_MID = "#dedcd3"
WHITE_DARK = "#b6b4ab"
PINK = "#c6a191"
PINK_JOINT = "#b99383"
PINK_LIGHT = "#d4b3a3"
PINK_DARK = "#9f7b6d"
BRICK = "#735450"
BRICKS = ("#5c4341", "#84635d", "#93736a", "#4f3a3b", "#6a4c4f", "#7c5a50")
LEDGE = "#e4e0d6"
WINDOW = "#2c3338"
WINDOW_LIT = "#6d7f86"
GRILLE = "#3f3936"
SLAT = "#a58272"
SLAT_LIGHT = "#b99685"
SLAT_GAP = "#6b5048"
STRIP = "#39404a"
BLIND = "#8b8d87"

TEAL = "#9fcbc8"
TEAL_LIGHT = "#c3e0da"
TEAL_DARK = "#7aaeb0"
PANES = ("#375f6c", "#2f5462", "#44707b", "#3c6672", "#274854")
PANE_SKY = "#7fa9b0"
MULLION = "#5d8990"
FIN = "#dfeae6"
PORCH_GLASS = "#232b2d"
PORCH_PANE = "#3b484a"
LAMPLIGHT = "#e8d59b"

FIN_RED = "#b8432f"
VOID = "#4a3b38"

TERRACOTTA = "#cda58f"
TERRACOTTA_JOINT = "#bb927d"
WELL_DARK = "#33373a"
PICKET = "#aeb1ac"
HANDRAIL = "#f0f0ea"
UNDERSIDE = "#8d8a81"

COPING = "#f6f4ee"
COPING_SHADE = "#bdbbb2"
DECK = "#c6c8c3"
DECK_FLECKS = ("#d0d2cc", "#bcbeb8", "#cbc9c0")
DECK_SEAM = "#b3b5af"
TOWER_DECK = "#8b8a84"
TOWER_FLECKS = ("#969590", "#807f79", "#8f8c84")
RED_DECK = "#a8635a"
PLANT = "#aeb5a9"
PLANT_LIGHT = "#d9ddd1"
PLANT_DARK = "#717a71"
DUCT = "#eef0e8"
DUCT_DARK = "#8f968c"
SHADOW = "#8f928c"
FAN = "#4f5a5a"
CREAM = "#e6dbc0"
CREAM_DARK = "#b9ac90"

PAVING = "#b9b7af"
PAVING_LIGHT = "#cfcdc4"
PAVING_SHADE = "#85847f"
KERB = "#a6a49b"
FLOWER = "#c8413a"
LEAVES = ("#3f6438", "#55803f", "#2d4a2e", "#76994d")
STONE = "#cfccc2"


def tsing_hua_lab_props(shape, rings, mask):
    """Build 清華實驗室 on its traced outline; [] if the footprint has changed."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corners = []
    for corner in OUTLINE:
        point = min(rings[0], key=lambda p: p.distance_to(corner))
        if point.distance_to(corner) > 1.5:
            return []
        corners.append(point)
    return _Lab(shape, corners, mask).build()


# -- Elevations -------------------------------------------------------------

def _sheet(width, height, color):
    image = pygame.Surface((max(1, width), height), pygame.SRCALPHA)
    image.fill(color)
    return image


def _pink(wall, rect, rng):
    """Pale pink brick laid in long thin courses."""
    rect = pygame.Rect(rect)
    wall.fill(PINK, rect)
    for y in range(rect.top+1, rect.bottom, 2):
        wall.fill(PINK_JOINT, (rect.x, y, rect.w, 1))
    for _ in range(rect.w*rect.h//24):
        wall.fill(rng.choice((PINK_LIGHT, PINK_JOINT)),
                  (rng.randrange(rect.x, rect.right), rng.randrange(rect.y, rect.bottom), 1, 1))


def _clinker(wall, rect, rng):
    """Burnt brick, no two alike, as on the lowest three floors."""
    rect = pygame.Rect(rect)
    wall.fill(BRICK, rect)
    for y in range(rect.top, rect.bottom):
        x = rect.left-rng.randrange(3)
        while x < rect.right:
            length = rng.choice((2, 3, 3))
            if rng.random() < .62:
                wall.fill(rng.choice(BRICKS), pygame.Rect(x, y, length, 1).clip(rect))
            x += length


def _base_window(wall, x, y, rng):
    """A grille for the air conditioning over a white ledge, then the window."""
    wall.fill(GRILLE, (x, y, 7, 2))
    wall.fill(LEDGE, (x, y+2, 7, 1))
    wall.fill(WINDOW, (x, y+3, 7, 3))
    if rng.random() < .7:
        wall.fill(rng.choice((WINDOW_LIT, BLIND)), (x+rng.choice((0, 4)), y+3, 3, 2))
    wall.fill(GRILLE, (x+3, y+3, 1, 3))


def _louvres(width, rng):
    """One floor of the front: a strip of windows, then louvres, then its slab."""
    wall = _sheet(width, STOREY, SLAT_GAP)
    for y in range(3, STOREY-1):
        wall.fill(SLAT if y % 2 else SLAT_GAP, (0, y, width, 1))
    for k in range(BAYS):
        left, right = round(k*width/BAYS), round((k+1)*width/BAYS)
        span = right-left
        wall.fill(STRIP, (left, 0, span, 3))
        for x in range(left+2, right-3, 4):
            if rng.random() < .45:
                wall.fill(rng.choice((WINDOW_LIT, BLIND, "#56616b")), (x, 1, 3, 1))
        # Through the slats, the window in the middle of each bay reads darker.
        middle = left+span//2-2
        for y in range(3, STOREY-1):
            wall.fill(tone(SLAT, .72) if y % 2 else WINDOW, (middle, y, 5, 1))
        wall.fill(SLAT_LIGHT, (left+1, 3, span-1, 1))
        wall.fill(PINK_DARK, (left, 0, 1, STOREY-1))
    wall.fill(WHITE, (0, STOREY-1, width, 1))
    return wall


def _glass(width, rng):
    """The corner tower: a pale teal band and tall panes on every floor."""
    wall = _sheet(width, FLOORS*STOREY, PANES[0])
    for floor in range(FLOORS):
        top = floor*STOREY
        for x in range(0, width, 4):
            wall.fill(rng.choice(PANES), (x, top+3, 4, STOREY-3))
            if rng.random() < .3:
                wall.fill(PANE_SKY, (x+1, top+rng.choice((3, 4, 6)), 2, rng.choice((2, 3))))
        wall.fill(TEAL, (0, top, width, 3))
        wall.fill(TEAL_LIGHT, (0, top, width, 1))
        wall.fill(TEAL_DARK, (0, top+2, width, 1))
        for x in range(0, width, 4):
            wall.fill(MULLION, (x, top+3, 1, STOREY-3))
    # White fins run the whole height and lean one way, then the other.
    for k, lean in enumerate((2, -2, 2, -1)):
        x = 4+k*round(width*.14)
        pygame.draw.line(wall, FIN, (x, 0), (x+lean, FLOORS*STOREY-1))
    wall.fill(TEAL_LIGHT, (width-1, 0, 1, FLOORS*STOREY))
    return wall


def _front(width, rng):
    """Everything above the belt, from the white frame to the glass corner."""
    wall = _sheet(width, HEIGHT-BASE, PINK)
    _pink(wall, (0, 0, width, HEIGHT-BASE), rng)
    left, right = LOUVRES
    for floor in range(FLOORS):
        top = EAVES+floor*STOREY
        wall.fill(WHITE, (FRAME, top+STOREY-1, GLASS-FRAME, 1))
        wall.blit(_louvres(right-left, rng), (left, top))
        wall.fill(WINDOW, (right+7, top+1, 2, 4))      # The slit by the glass.
    wall.blit(_glass(width-GLASS, rng), (GLASS, EAVES))
    wall.fill(PINK_DARK, (GLASS-1, EAVES, 1, FLOORS*STOREY))
    wall.fill(WHITE, (0, 0, FRAME, HEIGHT-BASE))
    wall.fill(WHITE_DARK, (FRAME-1, EAVES, 1, HEIGHT-BASE-EAVES))
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(PINK_DARK, (FRAME, 2, width-FRAME, 1))
    return wall


def _foot(width, rng):
    """The brick base, the leaning glass below the tower and the porch."""
    wall = _sheet(width, BASE, BRICK)
    _clinker(wall, (0, 0, width, BASE), rng)
    left, right = LOUVRES
    pitch = (right-left)/BAYS
    for floor in range(3):
        top = BELT+2+floor*9
        for k in range(-1, BAYS):
            x = round(left+k*pitch+pitch/2)-3
            if floor == 2 and x+7 > FOLD-2:     # The fold takes the last place.
                continue
            _base_window(wall, max(6, x), top, rng)
    # Leaning glass: its foot stands further in than its head.
    head, foot = BELT, BASE-PORCH
    for y in range(head, foot):
        start = PODIUM+round(4*(y-head)/(foot-head))
        wall.fill(PANES[2], (start, y, width-start, 1))
        wall.fill(BRICKS[3], (start-1, y, 1, 1))
    for x in range(PODIUM+4, width, 5):
        wall.fill(rng.choice(PANES), (x, head, 4, foot-head))
        if rng.random() < .6:
            wall.fill(PANE_SKY, (x+1, rng.randrange(head+1, foot-5), 2, rng.choice((3, 5))))
        lean = rng.choice((0, 1, 1, 2))
        pygame.draw.line(wall, FIN, (x-lean, head), (x, foot-1))
        pygame.draw.line(wall, MULLION, (x-lean+1, head), (x+1, foot-1))
    wall.fill(tone(PANES[4], .8), (PODIUM+1, head, width-PODIUM-1, 1))
    # The porch: dark doors between brick piers, in the shade of the slab.
    shelf = BASE-PORCH+3
    wall.fill(PORCH_GLASS, (PODIUM+14, shelf, width-PODIUM-14, PORCH-3))
    for x in range(PODIUM+16, width, 4):
        wall.fill(PORCH_PANE, (x, shelf+2, 2, PORCH-6))
        if rng.random() < .35:
            wall.fill(LAMPLIGHT, (x, shelf+2, 2, 1))
    for x in (PODIUM+12, PODIUM+38, width-6):
        _clinker(wall, (x, shelf, 5, PORCH-3), rng)
    wall.fill(tone(BRICK, .45), (PODIUM-8, shelf+3, 3, PORCH-6))
    for x in range(FOLD+12, width):
        wall.fill(tone(wall.get_at((x, shelf)), .6), (x, shelf, 1, 1))
        wall.fill(tone(wall.get_at((x, shelf+1)), .78), (x, shelf+1, 1, 1))
    # One white slab: level over the doors, then folded down to the ground.
    reach = PODIUM-FOLD
    for x in range(FOLD, width):
        y = foot if x >= PODIUM else foot+round((PODIUM-x)*(PORCH-1)/reach)
        wall.fill(WHITE, (x, y, 1, min(2, BASE-y)))
        if y+2 < BASE:
            wall.fill(WHITE_DARK, (x, y+2, 1, 1))
    wall.fill(WHITE, (0, 0, width, BELT))
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(WHITE_DARK, (0, BELT-1, width, 1))
    return wall


def _court(width, rng):
    """The back wing: columns of windows over white panels, between pink brick."""
    wall = _sheet(width, HEIGHT, PINK)
    _pink(wall, (0, 0, width, HEIGHT-BASE), rng)
    _clinker(wall, (0, HEIGHT-BASE, width, BASE), rng)
    # Counted back from the free end, where the two columns by the terrace show.
    columns = range(width-18, 2, -13)
    for floor in range(FLOORS):
        top = EAVES+floor*STOREY
        wall.fill(WHITE, (0, top+STOREY-1, width, 1))
        for x in columns:
            wall.fill(GRILLE, (x, top, 7, 2))
            wall.fill(WINDOW, (x, top+2, 7, 3))
            wall.fill(rng.choice((WINDOW_LIT, BLIND, "#4d5a60")), (x+rng.choice((1, 4)), top+2, 2, 2))
            wall.fill(WHITE_MID, (x, top+5, 7, STOREY-6))
    for floor in range(3):
        for x in columns:
            _base_window(wall, x, HEIGHT-BASE+3+floor*10, rng)
    wall.fill(COPING, (0, 0, width, 2))
    wall.fill(PINK_DARK, (0, 2, width, 1))
    return wall


def _end_wall(width, part, rng):
    """A sliver of the south-east end; ``part`` is balcony, stair or fins."""
    top = RISE if part == "stair" else 0
    wall = _sheet(width, HEIGHT+top, WHITE)
    if part == "stair":
        _pink(wall, (0, 0, width, HEIGHT+top-BASE), rng)
    _clinker(wall, (0, HEIGHT+top-BASE, width, BASE), rng)
    for floor in range(FLOORS+3):
        y = top+EAVES+floor*STOREY
        if part == "stair":
            wall.fill(VOID, (width//2, y+1, 1, 7))     # Tall slits by the stair.
        elif part == "fins":
            wall.fill(WINDOW, (1, y+2, 1, 5))
            wall.fill(FIN_RED, (2, y+2, 1, 6))
        else:
            wall.fill(WINDOW, (0, y+2, 1, 4))
            wall.fill(VOID, (2, y+1, 3, 6))
            wall.fill(HANDRAIL if floor < FLOORS else PICKET, (2, y+5, 3, 3))
    if part != "stair":
        wall.fill(WHITE, (0, HEIGHT-BASE, width, BELT))
    wall.fill(COPING, (0, 0, width, 2))
    return wall


def _lapped(wall):
    """Repeat the coping above the wall so no gap opens under the roof."""
    width, height = wall.get_size()
    image = pygame.Surface((width, height+LAP), pygame.SRCALPHA)
    for y in range(LAP):
        image.blit(wall, (0, y), (0, 0, width, 1))
    image.blit(wall, (0, LAP))
    return image


# -- The building -----------------------------------------------------------

class _Lab:
    def __init__(self, shape, corners, mask):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "tsing-hua-lab")))
        near, far = corners[2], corners[3]
        along = (far-near).normalize()
        inward = pygame.Vector2(along.y, -along.x)
        self.depth = (corners[1]-near).dot(inward)
        self.width = near.distance_to(far)
        back = inward*self.depth
        self.canvas = PlanCanvas(shape, (near, far, far+back, near+back),
                                 headroom=HEIGHT+RISE+10)
        self.cover = pygame.Mask(self.canvas.ink.get_size())

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.forecourt()
        self.front_roof()
        self.bridge()
        self.front()
        self.south_east_end()
        self.terrace()
        self.galleries()
        self.tower()
        self.back_roof()
        self.back_wing()
        self.undercroft()
        return self.canvas.props

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def region(self, *rects):
        """The part of the footprint inside plan rectangles (x0, x1, d0, d1)."""
        c = self.canvas
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        for x0, x1, d0, d1 in rects:
            pygame.draw.polygon(image, "white", [c.at(*p)-c.offset for p in
                                                 ((x0, d0), (x1, d0), (x1, d1), (x0, d1))])
        return self.mask.overlap_mask(pygame.mask.from_surface(image), (0, 0))

    def stand(self, a, b, texture, height, light=1.0):
        """``texture`` is called with the wall's width in screen columns."""
        wall = _lapped(texture(self.canvas.span(a, b)))
        self.canvas.sheet(shade(wall, light) if light != 1 else wall, a, b, height+LAP)

    def level(self, color, x0, x1, d0, d1, z):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def rail(self, a, b, z, *, step=3):
        """White pickets under a handrail, open between them."""
        c = self.canvas
        a, b = pygame.Vector2(a), pygame.Vector2(b)
        posts = max(1, round(a.distance_to(b)/step))
        for k in range(posts+1):
            foot = a.lerp(b, k/posts)
            c.line(PICKET, (*foot, z), (*foot, z+RAIL-1))
        c.line(HANDRAIL, (*a, z+RAIL), (*b, z+RAIL))

    # -- At the foot of the front -------------------------------------------

    def shrub(self, x, d, size, z=0):
        c, rng = self.canvas, self.rng
        u, v = c.point(x, d, z)
        pygame.draw.ellipse(c.ink, LEAVES[2], (u-size//2, v-size//2-1, size+1, size//2+2))
        pygame.draw.ellipse(c.ink, LEAVES[0], (u-size//2, v-size//2-2, size, size//2+1))
        for _ in range(size):
            c.ink.fill(rng.choice((LEAVES[1], LEAVES[1], LEAVES[3])),
                       (u-size//2+rng.randrange(1, size), v-size//2-1+rng.randrange(max(1, size//2)), 1, 1))

    def forecourt(self):
        """Hedge, fire inlets and steps, kept within a walker's clearance."""
        c, rng = self.canvas, self.rng
        # The concrete stand of the fire inlets: two valves below red labels.
        a, b, d = FOLD+6, FOLD+19, -6
        self.level(WHITE_MID, a, b, d, d+3, 6)
        c.face(STONE, (a, d, 0), (b, d, 0), (b, d, 6), (a, d, 6))
        c.line(KERB, ((a+b)/2, d, 0), ((a+b)/2, d, 5))
        for x in (a+3, b-4):
            c.ink.fill(FIN_RED, (*c.point(x, d, 5), 2, 1))
            c.ink.fill(GRILLE, (*c.point(x, d, 3), 3, 1))
        self.emit(c.flush_object, a, d)
        for x in range(6, STEPS[0]-4, 5):         # Lower, and in flower, by the doors.
            porch = x > FOLD
            self.shrub(x+rng.randrange(3), -3-rng.random()*2, rng.choice((5, 6) if porch else (6, 7, 8)))
            if porch and rng.random() < .7:
                c.ink.fill(FLOWER, (*c.point(x+rng.randrange(4), -3, 2), 1, 1))
        self.emit(c.flush_wall, (0, -2), (STEPS[0], -2))
        for k in range(3):                        # Steps climb to the corner by the bridge.
            d, z = -5+2*k, k
            self.level(PAVING_LIGHT, *STEPS, d, 1, z+1)
            c.line(KERB, (STEPS[0], d, z), (STEPS[1], d, z))
        self.emit(c.flush_wall, (STEPS[0], -1), (STEPS[1], -1))

    # -- The front wing ------------------------------------------------------

    def front_roof(self):
        roof = self.region((-9, END, -9, WING), (-9, LOBE[0], WING-1, LOBE[1]))
        self.deck(roof, HEIGHT)
        x1, d0, d1 = LOBE[0], WING, LOBE[1]
        self.level(RED_DECK, 4, x1-3, d0-2, d1, HEIGHT-1)
        for k in range(4):                        # Water tanks on the red floor.
            self.drum(11+8*k, d0+12-k % 2*4, 6, 4)
        self.condensers(8, 42, 8, 40, rows=5, columns=5)
        self.duct((46, 12), (46, 34), (66, 34))
        self.duct((54, 20), (70, 20), (70, 36))
        self.box(50, 61, 24, 31, 5)
        self.box(74, 82, 11, 16, 4)
        c = self.canvas
        for x in (108, 148):
            c.line(DECK_SEAM, (x, 4, HEIGHT), (x, WING-4, HEIGHT))
        c.line(DECK_SEAM, (84, 24, HEIGHT), (END-6, 24, HEIGHT))
        self.roofline(roof, HEIGHT)
        self.emit(c.flush_roof, HEIGHT)

    def front(self):
        c, rng = self.canvas, self.rng
        self.stand((0, 0), (END, 0), lambda w: _front(w, rng), HEIGHT)
        self.emit(c.flush_wall, (0, 0), (END, 0))
        self.rail((GLASS+14, 0), (TERRACE, 0), BASE)
        self.emit(c.flush_wall, (GLASS, 0), (TERRACE, 0))
        self.stand((0, 0), (TERRACE, 0), lambda w: _foot(w, rng), BASE)
        self.emit(c.flush_wall, (0, 0), (TERRACE, 0))

    def south_east_end(self):
        """Seen edge-on: white walls on either side of the pink stair tower."""
        c, rng = self.canvas, self.rng
        _, t0, t1 = TOWER
        for a, b, part in ((t0, 0, "balcony"), (t1, t0, "stair"), (self.depth, t1, "fins")):
            self.stand((0, a), (0, b), lambda w, part=part: _end_wall(w, part, rng),
                       HEIGHT+(RISE if part == "stair" else 0), .93)
            self.emit(c.flush_wall, (0, a), (0, b))

    # -- The terrace and its bridge -------------------------------------------

    def pave(self, x0, x1, d0, d1):
        """Terracotta tiles between pale borders, level with the belt."""
        self.level(TERRACOTTA, x0, x1, d0, d1, BASE)
        c = self.canvas
        for x in range(round(x0)+4, round(x1), 6):
            c.line(TERRACOTTA_JOINT, (x, d0, BASE), (x, d1, BASE))
        for d in range(round(d0)+4, round(d1), 6):
            c.line(TERRACOTTA_JOINT, (x0, d, BASE), (x1, d, BASE))

    def bridge(self):
        """The walkway to 創新育成中心, carried on one raking white pier."""
        c = self.canvas
        self.rail((TERRACE, 0), (SPAN, 0), BASE)
        self.emit(c.flush_wall, (TERRACE, 0), (SPAN, 0))
        self.level(WHITE, TERRACE, SPAN, 0, BRIDGE, BASE)
        self.pave(TERRACE, SPAN, 8, BRIDGE-8)
        self.level(WHITE_DARK, TERRACE, SPAN, 7, 8, BASE)
        self.level(WHITE_MID, TERRACE, SPAN, BRIDGE-9, BRIDGE-8, BASE)
        self.rail((TERRACE+8, BRIDGE-1), (SPAN, BRIDGE-1), BASE)
        self.emit(c.flush_roof, BASE)
        c.face(WHITE, (TERRACE, 0, BASE-3), (SPAN, 0, BASE-3), (SPAN, 0, BASE), (TERRACE, 0, BASE))
        c.face(UNDERSIDE, (TERRACE, 0, BASE-7), (SPAN, 0, BASE-5), (SPAN, 0, BASE-3), (TERRACE, 0, BASE-3))
        c.line(WHITE_DARK, (TERRACE, 0, BASE-3), (SPAN, 0, BASE-3))
        self.emit(c.flush_wall, (TERRACE, 0), (SPAN, 0))

    def terrace(self):
        """The deck beside the court, around a white-walled light well."""
        c = self.canvas
        deck = self.region((END, self.width+9, -9, COURT))
        c.stamp(deck, BASE, WHITE)
        self.pave(END, TERRACE, 3, COURT)
        x, d = WELL
        c.line(WHITE_MID, (END, 8, BASE), (x+4, d-10, BASE), 2)
        c.line(WHITE, (TERRACE-1, BRIDGE-8, BASE), (TERRACE-1, COURT, BASE), 2)
        for k in range(RAIL):                     # The near half of its wall.
            u, v = c.point(x, d, BASE+k)
            pygame.draw.ellipse(c.ink, WHITE_MID if k else WHITE_DARK, (u-12, v-9, 24, 18))
        u, v = c.point(x, d, BASE+RAIL)
        pygame.draw.ellipse(c.ink, COPING, (u-12, v-9, 24, 18))
        pygame.draw.ellipse(c.ink, WHITE_DARK, (u-10, v-7, 20, 14))
        pygame.draw.ellipse(c.ink, WELL_DARK, (u-10, v-4, 20, 11))
        c.ink.fill(LEAVES[2], (u-4, v+1, 8, 3))
        c.ink.fill(LEAVES[0], (u-3, v+1, 4, 1))
        self.emit(c.flush_roof, BASE)

    def galleries(self):
        """Open walkways across the court, stacked below a white frame."""
        c = self.canvas
        x0, x1 = GALLERY
        for x in (x0, x1):
            c.line(COPING, (x, WING, HEIGHT), (x, COURT, HEIGHT), 2)
        c.line(COPING, (x0, COURT-13, HEIGHT), (x1, COURT-13, HEIGHT), 2)
        self.emit(c.flush_roof, HEIGHT)
        z = HEIGHT-STOREY-EAVES
        for x in (x0, x1):
            self.rail((x, WING), (x, COURT), z)
        self.emit(c.flush_roof, z)
        self.level(TERRACOTTA, x0, x1, WING, COURT, z)
        self.level(WHITE, x0, x0+2, WING, COURT, z)
        self.level(WHITE, x1-2, x1, WING, COURT, z)
        self.emit(c.flush_roof, z)

    # -- The back wing --------------------------------------------------------

    def tower(self):
        """The stair tower: a grey deck within a white rim, over pink brick."""
        c, rng = self.canvas, self.rng
        x1, d0, d1 = TOWER
        top = HEIGHT+RISE
        roof = self.region((-9, x1, d0, d1))
        c.stamp(roof, top, COPING)
        c.stamp(inset(roof.copy(), 3), top, TOWER_DECK)
        for _ in range(230):
            u, v = c.point(rng.uniform(5, x1-6), rng.uniform(d0+4, d1-4), top)
            c.ink.fill(rng.choice(TOWER_FLECKS), (u, v, rng.randint(1, 4), 1))
        c.line(COPING_SHADE, (4, d1-4, top), (x1-4, d1-4, top))
        self.drum(14, d0+12, 5, 3, z=top)
        self.drum(x1-12, d0+10, 4, 3, z=top)
        c.line(PLANT_DARK, (x1-22, d1-18, top), (x1-22, d1-18, top+9))    # An aerial.
        c.line(PLANT_DARK, (x1-25, d1-18, top+6), (x1-19, d1-18, top+6))
        self.emit(c.flush_roof, top)

        def wall(w):
            image = _sheet(w, top, PINK)
            _pink(image, (0, 0, w, top), rng)
            image.fill(COPING, (0, 0, w, 2))
            image.fill(PINK_DARK, (0, 2, w, 1))
            for x in (9, 27, 45):                 # White posts and small lights.
                image.fill(WHITE, (x, 2, 2, RISE))
                image.fill(WINDOW, (x+8, 6, 3, 3))
            return image
        self.stand((0, d0), (x1, d0), wall, top, .96)
        self.emit(c.flush_wall, (0, d0), (x1, d0))

    def back_wing(self):
        c, rng = self.canvas, self.rng
        a, b = (TOWER[0], COURT), (self.width-23, COURT)
        self.stand(a, b, lambda w: _court(w, rng), HEIGHT, .96)
        self.emit(c.flush_wall, a, b)

    def back_roof(self):
        """Scrubbers, fans and stacks for a hundred laboratories."""
        roof = self.region((-9, self.width+9, COURT, self.depth+9))
        roof.erase(self.region((-9, TOWER[0], *TOWER[1:])), (0, 0))
        self.deck(roof, HEIGHT)
        self.condensers(7, 30, 146, 190, rows=8, columns=4)
        # Ducts first, so the machines stand on them.
        for path in (((40, 182), (66, 182), (66, 160), (88, 160)),
                     ((62, 134), (62, 148), (104, 148), (104, 172)),
                     ((112, 186), (112, 130), (142, 130)),
                     ((120, 178), (146, 178), (146, 152)),
                     ((118, 140), (134, 140), (134, 164), (158, 164)),
                     ((78, 106), (100, 106), (100, 122)),
                     ((126, 108), (170, 108), (170, 126)),
                     ((70, 120), (86, 120), (86, 138))):
            self.duct(*path)
        for x, d, w, h, up in ((44, 162, 15, 11, 8), (72, 168, 13, 11, 9), (93, 180, 14, 10, 7),
                               (92, 128, 14, 10, 8), (118, 116, 15, 10, 8), (122, 150, 12, 9, 9),
                               (148, 138, 16, 11, 9), (152, 184, 13, 8, 6), (150, 114, 12, 9, 7),
                               (66, 108, 10, 9, 6)):
            self.box(x, x+w, d, d+h, up, hood=True)
        for x, d, size in ((50, 152, 8), (84, 154, 8), (110, 162, 7), (136, 122, 8),
                           (108, 104, 7), (140, 104, 7), (166, 150, 8), (136, 188, 6)):
            self.drum(x, d, size, 4)
        for x, d, up in ((61, 173, 14), (108, 180, 15), (109, 132, 14), (137, 161, 15),
                         (168, 136, 13), (136, 110, 12)):
            self.stack(x, d, up)
        u, v = self.canvas.point(60, 124, HEIGHT)  # The tall cream scrubber column.
        self.canvas.ink.fill(SHADOW, (u-1, v, 9, 2))
        self.canvas.ink.fill(CREAM, (u, v-17, 6, 18))
        self.canvas.ink.fill(CREAM_DARK, (u+5, v-17, 1, 18))
        self.canvas.ink.fill(CREAM_DARK, (u, v-9, 6, 1))
        self.canvas.ink.fill(CREAM, (u+1, v-20, 3, 3))
        self.box(196, 203, 152, 158, 4)           # One machine on the clear deck.
        self.duct((203, 155), (209, 155), (209, 162))
        self.roofline(roof, HEIGHT)
        self.emit(self.canvas.flush_roof, HEIGHT)

    # -- Roof paint -----------------------------------------------------------

    def deck(self, roof, z):
        c, rng = self.canvas, self.rng
        c.stamp(roof, z, DECK)
        box = roof.get_bounding_rects()[0]
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//28):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(DECK_FLECKS), (left+x, top+y, rng.randint(1, 3), 1))

    def roofline(self, roof, z):
        """A white parapet; the far one also shows its shaded inner face."""
        c = self.canvas
        shape = pygame.Mask(c.ink.get_size())
        shape.draw(roof, (round(c.offset.x), round(c.offset.y)-z))
        outside = shape.copy()
        outside.invert()
        outside.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        inner = inset(roof.copy(), 3)
        face = inner.copy()
        face.erase(inner, (0, 3))
        c.stamp(face, z, COPING_SHADE)
        rim = roof.copy()
        rim.erase(inner, (0, 0))
        c.stamp(rim, z, COPING)

    def box(self, x0, x1, d0, d1, up, hood=False):
        """A machine housing; the scrubbers taper to a hood."""
        c, z = self.canvas, HEIGHT
        c.face(SHADOW, (x0-1, d0-2, z), (x1+3, d0-2, z), (x1+3, d1-1, z), (x0-1, d1-1, z))
        c.face(PLANT, (x0, d0, z), (x1, d0, z), (x1, d0, z+up), (x0, d0, z+up))
        c.face(PLANT_LIGHT, (x0, d0, z+up), (x1, d0, z+up), (x1, d1, z+up), (x0, d1, z+up))
        c.line(PLANT_DARK, (x0, d0, z), (x1, d0, z))
        c.line(PLANT_DARK, (x1, d0, z), (x1, d0, z+up-1))
        if hood:
            for x in (x0+(x1-x0)/3, x0+(x1-x0)*2/3):
                c.line(PLANT_DARK, (x, d0, z+1), (x, d0, z+up-2))
            middle, d = (x0+x1)/2, (d0+d1)/2
            c.face(PLANT, (middle-4, d-2, z+up), (middle+4, d-2, z+up), (middle+3, d, z+up+2), (middle-3, d, z+up+2))
            c.face(COPING, (middle-3, d, z+up+2), (middle+3, d, z+up+2), (middle+3, d+2, z+up+2), (middle-3, d+2, z+up+2))

    def drum(self, x, d, size, up, z=HEIGHT):
        """A fan casing or a water tank, round in plan."""
        c = self.canvas
        u, v = c.point(x, d, z)
        tall = max(3, round(size*.75))
        pygame.draw.ellipse(c.ink, SHADOW, (u-size//2, v-tall//2+1, size+2, tall))
        for k in range(up):
            pygame.draw.ellipse(c.ink, DUCT_DARK if k == 0 else PLANT, (u-size//2, v-tall//2-k, size, tall))
        pygame.draw.ellipse(c.ink, DUCT, (u-size//2, v-tall//2-up, size, tall))
        if size > 6:
            pygame.draw.ellipse(c.ink, PLANT_DARK, (u-size//2+2, v-tall//2-up+2, size-4, max(1, tall-4)))

    def duct(self, *path):
        c, z = self.canvas, HEIGHT
        for shift, color, width in ((-1, SHADOW, 3), (1, DUCT_DARK, 4), (3, DUCT, 3)):
            for a, b in zip(path, path[1:]):
                c.line(color, (*a, z+shift), (*b, z+shift), width)
            for a in path:                        # Round off the elbows.
                u, v = c.point(*a, z+shift)
                c.ink.fill(color, (u-1, v-1, 3, 3))

    def stack(self, x, d, up):
        c = self.canvas
        u, v = c.point(x, d, HEIGHT)
        c.ink.fill(SHADOW, (u-1, v, 6, 1))
        c.ink.fill(DUCT, (u, v-up, 3, up))
        c.ink.fill(DUCT_DARK, (u+3, v-up, 1, up))
        c.ink.fill(FAN, (u, v-up, 3, 1))
        c.ink.fill(PLANT, (u, v-up//3, 3, 1))

    def condensers(self, x0, x1, d0, d1, *, rows, columns):
        """Outdoor units in ranks, each with its dark fan."""
        c = self.canvas
        for row in reversed(range(rows)):
            for column in range(columns):
                x = x0+(x1-x0)*column/max(1, columns-1)
                u, v = c.point(x, d0+(d1-d0)*row/max(1, rows-1), HEIGHT)
                c.ink.fill(SHADOW, (u-2, v, 6, 1))
                c.ink.fill(PLANT, (u-2, v-2, 5, 2))
                c.ink.fill(PLANT_LIGHT, (u-2, v-4, 5, 2))
                c.ink.fill(FAN, (u-1, v-4, 2, 1))

    # -- Below the bridge -------------------------------------------------------

    def undercroft(self):
        """Paving, planter and pier in the shade of the skybridge."""
        c, rng = self.canvas, self.rng
        # The raking pier stands by 創新育成中心.
        c.face(WHITE, (246, 1, 0), (249, 1, 0), (253, 1, BASE-5), (247, 1, BASE-5))
        c.line(WHITE_DARK, (249, 1, 0), (253, 1, BASE-5))
        self.emit(c.flush_object, 246, 1)
        x0, x1, d0, d1 = TERRACE+9, 245, 4, 20
        c.face(KERB, (x0, d0, 0), (x1, d0, 0), (x1, d0, 4), (x0, d0, 4))
        self.level(LEAVES[2], x0, x1, d0, d1, 4)
        c.line(STONE, (x0, d0, 4), (x1, d0, 4))
        for d in (d1-3, d1-8, d0+3):
            for x in range(x0+2, x1-1, 4):
                self.shrub(x+rng.randrange(2), d, 6, 4)
        self.emit(c.flush_object, x0, d0)
        ground = self.region((TERRACE-1, self.width+9, -9, BRIDGE+12))
        c.stamp(ground, 0, PAVING)
        for d in range(0, BRIDGE+12, 5):
            for x in range(TERRACE+d % 2*3, round(self.width), 7):
                self.level(rng.choice((PAVING_LIGHT, PAVING, PAVING_SHADE)), x, x+4, d, d+3, 0)
        # The deck's own shadow falls across the plaza.
        dark = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        dark.fill((255, 255, 255, 255))
        pygame.draw.polygon(dark, (150, 150, 160, 255), [c.point(*p) for p in (
            (TERRACE-2, 6), (self.width+2, 6), (self.width+2, BRIDGE+14), (TERRACE-2, BRIDGE+14))])
        c.ink.blit(dark, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        c.clip(ground, 0)
        self.emit(c.flush_roof, 0)
