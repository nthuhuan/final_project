"""廢水處理場 (南校區廢水處理廠): a white treatment hall under a floating roof.

References:
- Visitors' photo spheres of February 2026: the road at 24.78794 N, 120.99214 E,
  the mouth of the driveway at 24.78812 N, 120.99210 E, where a blue board names
  the 南校區廢水處理廠, and the car park at 24.78822 N, 120.99190 E and
  24.78805 N, 120.99175 E.
- The NLSC orthophotos (wmts.nlsc.gov.tw, PHOTO2014 to PHOTO2025) for the roof,
  which has worn its green waterproofing since about 2020, and for its size:
  the front is about 27 metres long.

map.svg turns the campus so that the driveway side, real north-east, faces the
viewer and the road side, real south-east, shows as a steep sliver on the left:
- Pale tiles over a plinth of red brick with white courses. A concrete slab
  oversails the walls above a row of dark clerestory slits.
- The driveway front is symmetrical: a tall slot of window near each end, four
  square windows in red brick frames, and two brick panels beside a porch.
  Orange steps climb to it on three sides, below a canopy hung from steel rods.
- The road side has three roller shutters and a brick panel under staggered
  concrete ledges, with green glass in the windows above.
- The roof is green inside a pale rim. A white kerb closes off a strip at the far
  end, and a bare concrete yard at the back carries a cabin and pipework.

Plan x runs along the driveway from the road corner, d runs into the building,
both in art pixels.
"""
import pygame

from ..block_art import BlockBuilding, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings.
OUTLINE = ((1.0, 17.6), (128.0, 1.8), (140.1, 99.2), (13.1, 114.9))
DEPTH = 98

# Heights in art pixels.
TOP = 52              # The roof,
SLAB = 3              # ... the thickness of its slab,
EAVE = 4, 2           # ... and how far that reaches past the front and past the ends.
PLINTH = 12
FLOOR = 5             # The porch stands this high.
CANOPY = 26
LINTEL = 22
SILL = 27             # Foot of the upper windows.

# Stations along the front, as shares of its width, read off the photographs.
SLOTS = .103, .888
WINDOWS = .255, .412, .568, .725
PANELS = (.175, .29), (.70, .815)
PORCH = .335, .655
HOOD = .295, .715     # The canopy,
STEPS = .265, .735    # ... the lowest step,
TROUGH = .765, .955   # ... and the concrete trough beside it.
REACH = 8             # Everything on the ground stays this close to the wall.
SHADE = 7             # How far the canopy comes forward,
RECESS = 3            # ... and the porch goes in.

# Stations along the road side, as distances from the driveway corner.
SHUTTERS = (5, 20), (47, 68), (74, 94)
SIDE_PANEL = 25, 42
LEDGES = (0, 24, 24), (22, 49, 21), (45, 98, 24)           # From d to d, at a height.
SIDE_TALL = 12, 83
SIDE_SQUARE = 34, 57

# The roof, in plan pixels.
KERB = 98, 85, 60     # The white kerb: its x, its d, and the x where it ends.
YARD = 10, 54, 65     # The bare concrete: from x to x, and from this d back.
TANKS = (26, 41), (13, 35), (15, 46)                       # White water tanks, farthest last,
DRUMS = (40, 15), (26, 16), (12, 13), (13, 25)             # ... and dark ventilators.

TILE = ("#ddd6cb", "#d5cdc2", "#e7e1d8", "#c5bdb2")
JOINT = "#bfb7ac"
BRICK = ("#b0544a", "#a04a41", "#c06a5e", "#8a3e38")
FRAME = "#b9574d"
FRAME_SHADE = "#8d4039"
COURSE = "#e6dcd0"
CONCRETE = ("#a9a398", "#9f998e", "#b5afa4", "#8c867c")
FASCIA = "#aaa498"
FASCIA_LIGHT = "#c3bdb1"
SOFFIT = "#6e6961"
SLIT = "#3b3f42"
SKY = "#c4d6e2"
DARK = "#2f3335"
GLASS = "#3f9a80"
GLASS_LIGHT = "#6cbca2"
GLASS_SHADE = "#2c6f5f"
LOUVRE = "#8f7f70"
SHUTTER = "#a59c8f"
SHUTTER_ROW = "#857c70"
SHUTTER_BOX = "#c7c5bf"

STEP = "#cf5f3c"
STEP_LIGHT = "#e58560"
STEP_SHADE = "#9c4229"
HOOD_PANE = ("#8d9390", "#7f8583")
HOOD_RIB = "#a9aca4"
HOOD_EDGE = "#b98e5c"
HOOD_TIP = "#dbb98a"
HOOD_SHADE = "#5b4a3a"
ROD = "#b8544b"
ROD_DARK = "#4e4a49"
STEEL = "#dfe3e2"

GREEN = "#6f9f7d"
GREEN_FLECKS = ("#79a987", "#669473", "#74a482", "#82ae8c")
WET = ("#5c8769", "#648f70")
PATCH = ("#8c9f83", "#98a68c")
RIM = "#b3ab9d"
RIM_SHADE = "#8b8478"
KERB_LIGHT = "#dfe6da"
KERB_SHADE = "#587f64"
YARD_FLECKS = ("#958f86", "#7f7a72", "#8b857c")
YARD_COLOR = "#8a857c"
CABIN = "#ecdcc8"
CABIN_FRONT = "#c2ad97"
TANK = "#eef0ea"
TANK_SHADE = "#b1b6b1"
DRUM = "#3d5148"
DRUM_LIGHT = "#6d8779"

BOARD = "#2f4da0"
BOARD_EDGE = "#dfe5f0"
POST = "#e0a92b"
GRASS = "#7f8a50"
GRASS_FLECKS = ("#8d985a", "#6f7a46", "#99925c")
CURB = "#bdb8ae"


def wastewater_props(shape, rings, mask):
    """Build 廢水處理場 on its outline; [] if the footprint has changed."""
    return _Plant(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _brick(wall, x, z0, z1, w, rng):
    """A patch of red brick between two heights above the pavement."""
    height = wall.get_height()
    wall.blit(tiles(w, z1-z0, rng, BRICK, 16), (x, height-z1))


def _plinth(wall):
    """Three red courses between white ones, on a pale foot."""
    width, height = wall.get_size()
    wall.fill(tone(TILE[3], .95), (0, height-2, width, 2))
    for z, rows, color in ((PLINTH, 3, BRICK[0]), (PLINTH-3, 1, COURSE), (PLINTH-4, 2, BRICK[1]),
                           (PLINTH-6, 1, COURSE), (PLINTH-7, 3, BRICK[0])):
        wall.fill(color, (0, height-z, width, rows))
    wall.fill(BRICK[2], (0, height-PLINTH, width, 1))


def _square_window(wall, middle, rng):
    """A dark light in a thick frame of red brick, with a sill of the same."""
    x, y = middle-5, wall.get_height()-SILL-10
    wall.fill(FRAME, (x, y, 10, 10))
    for k in range(0, 10, 2):
        wall.fill(BRICK[2], (x+k, y, 1, 2))
        wall.fill(BRICK[2], (x+k, y+8, 1, 2))
    wall.fill(FRAME_SHADE, (x+2, y+2, 6, 6))
    wall.fill(DARK, (x+3, y+3, 5, 5))
    wall.fill(GLASS_SHADE, (x+3, y+5, 4, 3))
    wall.fill(GLASS if rng.random() < .5 else GLASS_LIGHT, (x+4, y+5, 2, 1))
    wall.fill(tone(TILE[3], .92), (x, y+10, 10, 1))


def _slot(wall, middle):
    """The deep slot by each corner: green glass, a brick spandrel, a low light."""
    x, height = middle-3, wall.get_height()
    row = lambda z: height-z
    wall.fill(tone(TILE[3], .8), (x-1, row(41), 1, 34))
    wall.fill(DARK, (x, row(41), 6, 34))
    wall.fill(CONCRETE[2], (x, row(38), 6, 1))
    wall.fill(GLASS_SHADE, (x+1, row(37), 5, 11))
    wall.fill(GLASS, (x+2, row(36), 3, 5))
    wall.fill(GLASS_LIGHT, (x+2, row(36), 1, 9))
    wall.fill(FRAME, (x, row(26), 6, 7))
    wall.fill(BRICK[2], (x, row(26), 6, 1))
    wall.fill(FRAME_SHADE, (x, row(20), 6, 1))
    wall.fill(CONCRETE[2], (x, row(14), 6, 1))
    wall.fill(GLASS_SHADE, (x+1, row(18), 4, 3))


def _front(width, rng):
    """The driveway front, with a hole where the porch goes in."""
    wall = tiles(width, TOP, rng, TILE, 34)
    at = lambda share: round(share*width)
    for z in (39, 25):                             # Joints between the wall's panels,
        wall.fill(JOINT, (0, TOP-z, width, 1))
    for share in (.03, .49, .97):                  # ... and rain marks under the slab.
        for _ in range(7):
            wall.fill(TILE[3], (at(share)+rng.randint(-5, 5), TOP-44+rng.randint(0, 8), 1, rng.randint(3, 8)))
    wall.fill(tone(TILE[3], .8), (0, 0, width, TOP-46))
    left, right = at(.035), at(.965)
    wall.fill(SLIT, (left, TOP-45, right-left, 3))
    for x in range(left, right, 9):                # Daylight from the far side between stubs.
        wall.fill(CONCRETE[0], (x, TOP-45, 2, 3))
        if rng.random() < .45:
            wall.fill(SKY, (x+3, TOP-44, 4, 1))
    _plinth(wall)
    for share in SLOTS:
        _slot(wall, at(share))
    for share in WINDOWS:
        _square_window(wall, at(share), rng)
        wall.fill(FRAME_SHADE, (at(share)-1, TOP-41, 2, 2))
    for a, b in PANELS:
        x, w = at(a), at(b)-at(a)
        wall.fill(tone(TILE[3], .85), (x-1, TOP-24, w+2, 1))
        _brick(wall, x, PLINTH+1, 23, w, rng)
        wall.fill(BRICK[3], (x, TOP-23, w, 1))
    a, b = at(PORCH[0]), at(PORCH[1])
    wall.fill(CONCRETE[2], (a-3, TOP-LINTEL-2, b-a+6, LINTEL+2-FLOOR))
    wall.fill((0, 0, 0, 0), (a, TOP-LINTEL, b-a, LINTEL-FLOOR))
    for k in (1, 2):                               # Two concrete piers split it in three.
        x = a+round((b-a)*k/3)-2
        wall.fill(CONCRETE[2], (x, TOP-LINTEL, 4, LINTEL-FLOOR))
        wall.fill(CONCRETE[3], (x+3, TOP-LINTEL, 1, LINTEL-FLOOR))
    wall.fill(CONCRETE[1], (a-3, TOP-LINTEL-1, b-a+6, 2))
    wall.fill("#8f8a82", (1, TOP-46, 1, 45))       # The downpipe on the corner.
    return wall


def _porch(width, rng):
    """Brick and brown doors in the shade of the porch."""
    wall = tiles(width, LINTEL, rng, BRICK, 16)
    third = width/3
    for k in range(3):
        x, w = round(third*k)+4, round(third)-7
        wall.fill("#4a3a33", (x, 4, w, LINTEL-4))
        for left in range(x+1, x+w-1, 5):
            wall.fill("#6d5548" if k != 1 else GLASS_SHADE, (left, 5, 4, LINTEL-5))
            wall.fill("#8a6d5c" if k != 1 else GLASS, (left, 5, 1, LINTEL-9))
    return wall


# -- The building -----------------------------------------------------------

class _Plant(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[3], OUTLINE[2], DEPTH, TOP+20)
        x, _, _ = KERB
        x0, x1, back = YARD
        self.roofs = self.share(
            strip=((x, -6), (200, -6), (200, 120), (x, 120)),
            yard=((x0, back), (x1, back), (x1, 120), (x0, 120)),
            deck=())

    def heights(self):
        return [(roof, TOP) for roof in self.roofs.values()]

    def at(self, share):
        return share*self.width

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.signs()
        self.canopy()
        self.steps()
        self.trough()
        self.lawn()
        self.plant()
        self.roof()
        self.driveway_side()
        self.road_side()
        self.seal(self.heights(), TILE[1])
        return self.canvas.props

    # -- In front of the walls

    def signs(self):
        """The blue name board and a yellow post by the road corner."""
        c, d = self.canvas, -REACH+1
        x0, x1 = 9, 29
        for x in (x0+3, x1-3):
            c.line("#8d9698", (x, d, 0), (x, d, 6))
        c.face(BOARD_EDGE, (x0, d, 5), (x1, d, 5), (x1, d, 14), (x0, d, 14))
        c.face(BOARD, (x0+1, d, 6), (x1-1, d, 6), (x1-1, d, 13), (x0+1, d, 13))
        for z, first, count in ((11, x0+6, 3), (8, x0+3, 5)):      # 南校區 / 廢水處理廠
            for k in range(count):
                u, v = c.point(first+k*3, d, z+1)
                c.ink.fill("#f4f6fb", (u, v, 2, 2))
        self.emit(c.flush_object, (x0+x1)/2, d)
        for z in range(11):
            u, v = c.point(4, d, z+1)
            c.ink.fill(POST if z not in (7, 8) else "#f0d27a", (u, v, 2, 1))
        self.emit(c.flush_object, 4, d)

    def canopy(self):
        """A ribbed canopy on steel rods that reach up between the windows."""
        c, z, (a, b) = self.canvas, CANOPY, map(self.at, HOOD)
        for share in (.335, .49, .645):
            x = self.at(share)
            c.line(ROD_DARK, (x, 0, 36), (x+4, -SHADE*.4, 31))
            c.line(ROD, (x+4, -SHADE*.4, 31), (x+7, -SHADE+2, z+1))
        self.slab(HOOD_PANE[0], a, b, -SHADE, 1, z)
        count = round((b-a)/5)
        for k in range(count+1):
            x = a+(b-a)*k/count
            if k % 2 and k < count:
                self.slab(HOOD_PANE[1], x, x+(b-a)/count, -SHADE, 1, z)
            c.line(HOOD_RIB, (x, -SHADE, z), (x, 0, z))
        c.face(HOOD_EDGE, (a, -SHADE, z-2), (b, -SHADE, z-2), (b, -SHADE, z), (a, -SHADE, z))
        c.line(HOOD_SHADE, (a, -SHADE, z-3), (b, -SHADE, z-3))
        for k in range(round((b-a)/3)+1):              # The scalloped ends of its sheets.
            u, v = c.point(min(b, a+k*3), -SHADE, z)
            c.ink.fill(HOOD_TIP, (u, v, 1, 2))
        self.emit(c.flush_wall, (a, 0), (b, 0))

    def steps(self, treads=4):
        """Orange steps that wrap around the front and both ends."""
        c, (a, b) = self.canvas, map(self.at, STEPS)
        for k in range(treads):
            low, high = FLOOR*k/treads, FLOOR*(k+1)/treads
            x0, x1, d = a+k*2.6, b-k*2.6, -REACH+k*REACH/treads
            c.face(tone(STEP_SHADE, 1.1), (x0, 0, low), (x0, d, low), (x0, d, high), (x0, 0, high))
            c.face(STEP_SHADE, (x0, d, low), (x1, d, low), (x1, d, high), (x0, d, high))
            self.slab(STEP, x0, x1, d, 1, high)
            c.line(STEP_LIGHT, (x0, d, high), (x1, d, high))
        for x in (self.at(PORCH[0])-2, self.at(PORCH[1])+2):       # A steel handrail at each end.
            c.line(STEEL, (x, -1, FLOOR), (x, -1, FLOOR+7))
            c.line(STEEL, (x, -1, FLOOR+7), (x, -REACH+2, 8))
            c.line(STEEL, (x, -REACH+2, 1), (x, -REACH+2, 8))
        self.emit(c.flush_wall, (a, 0), (b, 0))

    def trough(self):
        """A shallow walled channel of concrete below the wall's far end."""
        c, (a, b) = self.canvas, map(self.at, TROUGH)
        self.box(a, b, -REACH, 0, 0, 5, CONCRETE[2], CONCRETE[0])
        self.slab(DARK, a+4, b-4, -REACH+3, -3, 5)
        c.line(CONCRETE[3], (a, -REACH, 0), (b, -REACH, 0))
        self.emit(c.flush_wall, (a, 0), (b, 0))

    def lawn(self):
        """A strip of worn grass behind a kerb, up to the steps."""
        c, rng, a, b = self.canvas, self.rng, 6, self.at(STEPS[0])-1
        self.slab(GRASS, a, b, -REACH, 0, 0)
        for _ in range(80):
            c.ink.fill(rng.choice(GRASS_FLECKS), (*c.point(rng.uniform(a+1, b-3), rng.uniform(-REACH+1, -1)), rng.randint(1, 3), 1))
        c.line(CURB, (a, -REACH, 0), (b, -REACH, 0))
        self.emit(c.flush_wall, (a, 0), (b, 0))

    # -- The roof

    def plant(self):
        """Everything that stands on the roof, nearest first."""
        for piece in sorted([(d, self.drum, x) for x, d in DRUMS]+[(d, self.tank, x) for x, d in TANKS]
                            +[(9, self.vent, 54), (57, self.pumps, 76), (64, self.pipework, 26), (78, self.cabin, 27)],
                            key=lambda item: item[0]):
            d, draw, x = piece
            draw(x, d)
            self.emit(self.canvas.flush_object, x, d, "building-roof")

    def drum(self, x, d):
        """A squat dark ventilator seen from above."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, TOP)
        pygame.draw.ellipse(ink, WET[0], (u-5, v-3, 13, 9))
        for k in range(3):
            pygame.draw.ellipse(ink, tone(DRUM, .8), (u-6, v-4-k, 12, 8))
        pygame.draw.ellipse(ink, DRUM, (u-6, v-7, 12, 8))
        ink.fill(DRUM_LIGHT, (u-3, v-6, 5, 1))
        ink.fill(DRUM_LIGHT, (u-1, v-4, 2, 1))

    def tank(self, x, d):
        """A white water tank with a domed lid."""
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, TOP)
        pygame.draw.ellipse(ink, WET[0], (u-3, v-2, 11, 7))
        for k in range(8):
            pygame.draw.ellipse(ink, TANK_SHADE, (u-5, v-3-k, 10, 6))
            ink.fill(TANK, (u-4, v-k, 4, 1))
        pygame.draw.ellipse(ink, TANK, (u-5, v-11, 10, 6))
        ink.fill(TANK_SHADE, (u-1, v-10, 3, 2))

    def vent(self, x, d):
        self.box(x-3, x+3, d-2, d+2, TOP, 4, TANK, TANK_SHADE, WET[0])

    def pumps(self, x, d):
        """A stained plinth with a white pump and its crossed pipes."""
        c, z = self.canvas, TOP
        self.box(x-13, x+13, d-9, d+13, z, 2, PATCH[1], PATCH[0], WET[0])
        self.slab(tone(PATCH[0], .9), x-11, x+4, d-6, d+10, z+2)
        for a, b in (((-10, 5), (9, 9)), ((-6, 11), (3, -1)), ((3, 11), (6, 2))):
            c.line("#77766c", (x+a[0], d+a[1], z+2), (x+b[0], d+b[1], z+2))
            c.line(STEEL, (x+a[0], d+a[1], z+4), (x+b[0], d+b[1], z+4))
        self.box(x-4, x+4, d-6, d+3, z+2, 6, TANK, TANK_SHADE)
        self.slab(tone(TANK, .9), x-2, x+2, d-4, d+1, z+8)

    def pipework(self, x, d):
        """Bent steel ducts between the tanks and the cabin."""
        c, z = self.canvas, TOP
        for k, color in ((0, "#77766c"), (3, TANK_SHADE), (4, STEEL)):
            c.line(color, (x-10, d-3, z+k), (x+12, d+1, z+k), 1)
            c.line(color, (x-2, d-6, z+k), (x+1, d+7, z+k), 1)
        self.box(x+2, x+9, d-4, d+1, z, 6, STEEL, TANK_SHADE)

    def cabin(self, x, d):
        self.box(x-11, x+11, d-7, d+9, TOP, 8, CABIN, CABIN_FRONT, YARD_FLECKS[1])
        self.slab(tone(CABIN, .94), x-9, x+9, d-5, d+7, TOP+8)
        c = self.canvas
        c.face(tone(CABIN_FRONT, .7), (x-3, d-7, TOP), (x+2, d-7, TOP), (x+2, d-7, TOP+6), (x-3, d-7, TOP+6))

    def roof(self):
        """The slab oversails the front and both ends; its paint is green."""
        c, z = self.canvas, TOP
        front, end = EAVE
        x0, x1, d0 = -end, self.width+end, -front
        c.face(tone(FASCIA, .9), (x0, DEPTH, z-SLAB), (x0, d0, z-SLAB), (x0, d0, z), (x0, DEPTH, z))
        c.face(FASCIA, (x0, d0, z-SLAB), (x1, d0, z-SLAB), (x1, d0, z), (x0, d0, z))
        c.line(SOFFIT, (x0, d0, z-SLAB), (x1, d0, z-SLAB))
        self.slab(RIM, x0, x1, d0, DEPTH+1, z)
        for roof in self.roofs.values():
            c.stamp(roof, z, RIM)
        a, b, near, far = 5, self.width-5, 4, DEPTH-5
        self.slab(GREEN, a, b, near, far, z)
        rng = self.rng
        dab = lambda colors, x, d, w: c.ink.fill(rng.choice(colors), (*c.point(x, d, z), w, 1))
        for _ in range(1100):
            dab(GREEN_FLECKS, rng.uniform(a, b-4), rng.uniform(near+1, far-1), rng.randint(1, 4))
        for x, d, size, colors, count in ((33, 20, 8, WET, 80), (84, 78, 7, PATCH, 60), (110, 14, 6, PATCH, 40),
                                          (66, 24, 9, GREEN_FLECKS[3:], 60), (46, 48, 8, WET, 50), (112, 62, 6, WET, 50)):
            for _ in range(count):
                dab(colors, max(a, min(b-5, rng.gauss(x, size))), max(near+1, min(far-1, rng.gauss(d, size))), rng.randint(2, 5))
        y0, y1, back = YARD
        self.slab(YARD_COLOR, y0, y1, back, DEPTH-3, z)
        for _ in range(240):
            dab(YARD_FLECKS, rng.uniform(y0+1, y1-4), rng.uniform(back+1, DEPTH-4), rng.randint(1, 4))
        c.line(RIM_SHADE, (y0, back, z), (y1, back, z))
        for start, end in (((a, far), (a, near)), ((a, far), (y0, far)), ((y1, far), (b, far))):
            c.line(RIM_SHADE, (*start, z), (*end, z))
        x, d, end = KERB                               # The kerb around the pumps.
        path = (x, 6), (x, d), (end, d), (end-7, d-10)
        for p, q in zip(path, path[1:]):
            c.line(KERB_SHADE, (*p, z-1), (*q, z-1), 2)
            c.line(KERB_LIGHT, (*p, z+1), (*q, z+1), 2)
        c.line("#a9beab", (20, 56, z+1), (62, 52, z+1))            # A thin pipe to the pumps.
        c.line(FASCIA_LIGHT, (x0, d0, z), (x1, d0, z))
        c.line(FASCIA_LIGHT, (x0, d0, z), (x0, DEPTH, z))
        self.emit(c.flush_roof, z)

    # -- The walls

    def driveway_side(self):
        c, (a, b) = self.canvas, map(self.at, PORCH)
        self.stand((0, 0), (self.width, 0), _front, TOP)
        self.slab(STEP_SHADE, a, b, 0, RECESS+1, FLOOR)
        self.emit(c.flush_wall, (a, 0), (b, 0))
        self.stand((a, RECESS), (b, RECESS), _porch, LINTEL, .85)

    def road_side(self):
        """Seen almost edge-on, so its parts are drawn as slanting faces."""
        c = self.canvas
        light = lambda color: tone(color, .95)

        def face(color, d0, d1, z0, z1, x=-1):
            c.face(light(color), (x, d1, z0), (x, d0, z0), (x, d0, z1), (x, d1, z1))

        far, near = self.plan(OUTLINE[0]), (0, 0)
        c.face(light(TILE[0]), (far[0]-2, far[1]+2, -2), (1, -1, -2), (1, -1, TOP), (far[0]-2, far[1]+2, TOP))
        face(SLIT, 4, 94, 42, 45)
        for z in (39, 28):
            c.line(light(JOINT), (-1, DEPTH, z), (-1, 0, z))
        face(CONCRETE[1], 0, DEPTH, 0, 20)             # The piers between the bays.
        for z, rows, color in ((9, 2, BRICK[0]), (5, 2, BRICK[0])):
            face(color, 0, DEPTH, z-rows, z)
        for d0, d1 in SHUTTERS:
            face(SHUTTER, d0, d1, 0, 17)
            for z in range(2, 17, 3):
                c.line(light(SHUTTER_ROW), (-1, d1, z), (-1, d0, z))
            face(SHUTTER_BOX, d0, d1, 17, 20)
        face(BRICK[0], *SIDE_PANEL, 0, 18)
        for z in (3, 7):
            c.line(light(COURSE), (-1, SIDE_PANEL[1], z), (-1, SIDE_PANEL[0], z))
        for d in SIDE_TALL:
            face(DARK, d-4, d+4, 28, 38)
            face(LOUVRE, d-4, d+4, 35, 38)
            face(FRAME, d-4, d+4, 33, 35)
            face(GLASS, d-3, d+3, 28, 33)
        for d in SIDE_SQUARE:
            face(FRAME, d-6, d+6, 27, 35)
            face(GLASS, d-3, d+3, 29, 33)
        for d0, d1, z in LEDGES:                       # Concrete ledges at two heights.
            face(SOFFIT, d0, d1, z-2, z-1)
            face(CONCRETE[2], d0, d1, z-1, z+2)
        self._trim(TOP, 0)
        self.emit(c.flush_wall, far, near)
