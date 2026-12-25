"""李存敏館 (綠色低碳能源教學研究大樓): five storeys of white mesh on tall columns.

References:
- The opening photograph in the university's news of 25 April 2016
  (https://www.nthu.edu.tw/hotNews/content/31), which shows the whole east side,
  and the three photographs on https://attractions.site.nthu.edu.tw/p/16-1515-187056.php.
- Google Street View, August 2017: the road on the north side at 24.79092 N,
  120.99136 E, the drive at the south-east corner at 24.79054 N, 120.99161 E and
  the passage under the building at 24.79072 N, 120.99154 E. The openings of the
  north side were projected back from the first of these.
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roof.

map.svg turns the campus so that real north faces the lower right and real east
faces the lower left, which leaves two sides of the square block in view:
- Expanded metal wraps every floor: a dense white band at the balustrades and a
  thinner one above it, through which the beige gallery wall shows. Large, high
  and low openings are cut into the thin band.
- East: a deep orange frame around a balcony, a column of blue vent windows, and
  columns that carry the block over an open passage. Its white wall has windows
  in green, yellow and orange boxes, and ends at the orange entrance hall. The
  soffit climbs towards that corner.
- North: a white ground floor with red valves behind a perforated railing. Here
  the hem of the mesh climbs to the west and bares a slab with its posts.
The two-storey wing on the south side, with its lawn, shows only as a corner of
roof behind the block, and the orange entrance only through the columns.

Plan x runs west along the north front and d runs south into the building, both
in art pixels from the north-east corner.
"""
import pygame

from ..block_art import AC, AC_FAN, AC_SHADE, BlockBuilding, same_outline
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (92.9, 1.8), (143.8, 30.4), (130.8, 55.9), (234.0, 174.3), (102.5, 283.9),
    (1.0, 160.9), (22.9, 145.7), (26.8, 111.4), (42.0, 112.4), (42.4, 89.1),
)

DEPTH = 159.5         # The east side; the wing begins behind it.

# Heights in art pixels.
STOREY = 13
FLOORS = 5            # Above the open ground floor.
GROUND = 17
CROWN = 4             # The mesh runs on above the roof as a railing.
HEIGHT = GROUND+FLOORS*STOREY+CROWN
WING = 28
WING_RAIL = 5
OPENING = 6           # Rows of a full-height opening.

NORTH_LIGHT = .94
RECESS = 4            # How far the ground floor stands back behind the columns.

# The hem of the mesh: shares of each side from the left, and heights.
EAST_HEM = ((0, GROUND+8), (.27, GROUND), (1, GROUND))
NORTH_HEM = ((0, GROUND), (.58, GROUND), (1, GROUND+9))
EAST_COLUMNS = (.02, .27, .39, .51, .63, .75, .87, .98)
PASSAGE = .29         # The open corner's share of the north side.

# Openings per floor from the second storey up: (share from the left, kind).
# "B" is full height, "t" hangs from the top and "b" stands on the balustrade.
NORTH_OPENINGS = (
    ((.03, "t"), (.115, "B"), (.205, "t"), (.265, "b"), (.35, "B"), (.455, "B"), (.555, "t"), (.605, "b"),
     (.68, "B"), (.785, "t"), (.86, "t")),
    ((.03, "t"), (.10, "B"), (.185, "t"), (.245, "B"), (.35, "t"), (.405, "b"), (.455, "B"), (.58, "B"),
     (.655, "t"), (.705, "b"), (.805, "t"), (.86, "b"), (.915, "t")),
    ((.10, "B"), (.215, "t"), (.27, "b"), (.35, "B"), (.455, "B"), (.555, "t"), (.605, "b"), (.68, "B"),
     (.78, "t"), (.855, "t"), (.91, "b")),
    ((.12, "B"), (.195, "b"), (.25, "B"), (.35, "t"), (.405, "b"), (.455, "B"), (.58, "B"), (.65, "t"),
     (.70, "b"), (.80, "t"), (.85, "b"), (.905, "t")),
    ((.145, "B"), (.225, "B"), (.35, "B"), (.455, "B"), (.555, "t"), (.605, "b"), (.68, "B"), (.78, "t"),
     (.85, "t"), (.905, "b")),
)
EAST_OPENINGS = (
    ((.14, "b"), (.205, "b"), (.27, "B"), (.54, "B"), (.63, "b"), (.69, "t"), (.75, "b"), (.82, "B"), (.90, "b"),
     (.95, "t")),
    ((.08, "t"), (.14, "b"), (.205, "B"), (.275, "t"), (.48, "t"), (.54, "b"), (.61, "B"), (.70, "t"), (.76, "b"),
     (.84, "B"), (.93, "t")),
    ((.05, "t"), (.12, "B"), (.19, "t"), (.24, "b"), (.29, "t"), (.71, "t"), (.77, "b"), (.85, "B"), (.94, "t")),
    ((.08, "t"), (.14, "b"), (.205, "B"), (.275, "t"), (.72, "b"), (.80, "B"), (.89, "t"), (.945, "b")),
    ((.05, "t"), (.12, "B"), (.19, "t"), (.24, "b"), (.29, "t"), (.48, "B"), (.56, "t"), (.62, "b"), (.71, "t"),
     (.79, "B"), (.87, "t"), (.93, "b")),
)
VENTS = .345          # Blue top-hung windows, on every floor but the lowest.
BOX = 54, 91, 46, 73, 6     # The orange balcony: d from, d to, z from, z to, and how far it stands out.

# Roof plant read off the orthophoto: x from, x to, d from, d to.
SKYLIGHT = 42, 93, 45, 109
LANTERN = 8
SLOT = 159, 170, 3, 53
COOLER = 131, 148, 12, 27

MESH = ("#e8e8e5", "#d5d6d4", "#f5f5f2")       # Strands, holes and lit edges of the dense band,
VEIL = ("#cbc3b4", "#b6ac9b")                  # ... and of the thin one over the gallery.
SEAM = "#c0c1be"
EDGE = "#a3a29d"
OCHRE = ("#c39f6d", "#b18c5b")
OCHRE_SHADE = "#7b603f"
GLASS = ("#3c474d", "#4a575d", "#333d43")
GLINT = "#8ea7ae"
POST = "#f8f8f5"
VENT = ("#5f8295", "#7ba0b0")
VENT_LIGHT = "#bcd6de"

PLASTER = "#e6e5df"
PLASTER_SHADE = "#bab9b3"
LOUVRE = "#8f918e"
VALVE = "#b23a34"
COLUMN = ("#f3f2ec", "#cfcdc5")
FLOOR = "#85857f"
FLOOR_FLECKS = ("#92928b", "#7a7a75", "#9c9b93")
GARDEN = ("#3e5534", "#52703f", "#2f422a", "#6f8c4c")
LETTERS = "#a98f4e"
PRINT = "#b5b4ae"
SIGN = "#26282b"

ORANGE = "#ee8526"
ORANGE_LIGHT = "#fba344"
ORANGE_SHADE = "#c56819"
ORANGE_DEEP = "#9a4f16"
BOX_COLORS = ((.30, "#7fae3c"), (.42, "#e8a91f"), (.54, "#ea6a24"), (.66, "#e8a91f"), (.78, "#7fae3c"))

RAIL = "#eff0ec"
PANEL = "#d6d8d5"
PANEL_HOLE = "#b4b7b5"

ROOF = "#66625f"
ROOF_FLECKS = ("#706c68", "#5b5755", "#6c6762", "#76716b")
STAINS = ("#827a6d", "#79726a")
DAMP = ("#4f4c4b", "#565251")
RIM = "#efede6"
RIM_SHADE = "#9b9893"
SKY = ("#54727f", "#628390", "#4a6672")
SKY_RIB = "#b9d0d6"
SKY_SIDE = "#415862"
BEIGE = "#e2d3bd"
BEIGE_SHADE = "#a8977f"

TERRACE = "#d6bfaa"
TERRACE_FLECKS = ("#dfcab6", "#c9b19c", "#d0b8a3")
LAWN = "#6c7a49"
LAWN_FLECKS = ("#7b8a53", "#5d6b40", "#87905c", "#746f4c")
LEAVES = ("#4f7444", "#70904f", "#36532f", "#93aa5f")


def green_energy_props(shape, rings, mask):
    """Build 李存敏館 on its outline; [] if the footprint has changed."""
    return _Block(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _hem(points, share):
    """The height of the mesh's lower edge at a share of the side."""
    for (a, low), (b, high) in zip(points, points[1:]):
        if share <= b:
            return round(low+(high-low)*(share-a)/(b-a))
    return points[-1][1]


def _row(floor):
    """The first texture row of a storey; 0 is the lowest one in mesh."""
    return HEIGHT-GROUND-(floor+1)*STOREY


def _lattice(wall, rect, strand, hole):
    """Expanded metal: holes staggered from row to row."""
    x0, y0, w, h = rect
    wall.fill(strand, rect)
    for y in range(y0, y0+h):
        for x in range(x0+(y % 2), x0+w, 2):
            if y % 3:
                wall.set_at((x, y), pygame.Color(hole))


def _opening(wall, x, y, kind, rng):
    """A hole in the thin band, with the gallery behind it."""
    if kind == "B":
        w = 7
        wall.fill(rng.choice(OCHRE), (x, y, w, OPENING))
        wall.fill(OCHRE_SHADE, (x, y, w, 1))
        if rng.random() < .45:                     # An air conditioner on its bracket.
            wall.fill(AC_SHADE, (x+rng.randint(1, 3), y+1, 3, 1))
        wall.fill(rng.choice(GLASS), (x+1, y+2, w-1, 3))
        wall.fill(POST, (x+4, y+2, 1, 3))
        wall.fill(GLINT, (x+2, y+2, 1, 1))
        wall.fill(POST, (x, y+OPENING-1, w, 1))    # The balustrade.
    else:
        w, top = 4, y if kind == "t" else y+OPENING-3
        wall.fill(rng.choice(OCHRE) if kind == "t" else rng.choice(GLASS), (x, top, w, 3))
        wall.fill(OCHRE_SHADE, (x, top, w, 1))
        if kind == "b":
            wall.fill(OCHRE[0], (x, top, 1, 3))
            wall.fill(GLINT, (x+2, top+1, 1, 1))
        wall.fill(POST, (x, top+3 if kind == "t" else top+2, w, 1))
    wall.fill(POST, (x-1, y if kind != "b" else y+OPENING-3, 1, OPENING if kind == "B" else 3))


def _mesh(width, rng, openings, plain=0):
    """Dense and thin bands over five floors; ``plain`` is all dense at first."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _lattice(wall, (0, 0, width, HEIGHT), *MESH[:2])
    for floor in range(FLOORS):
        y, left = _row(floor), round(plain*width) if floor == 0 else 0
        _lattice(wall, (left, y, width-left, OPENING+1), *VEIL)
        wall.fill(MESH[2], (left, y+OPENING+1, width-left, 1))
        wall.fill(SEAM, (0, y-1, width, 1))
    count = max(1, round(width/5.4))
    for k in range(1, count):                      # The panels hang on slim uprights.
        x = round(k*width/count)
        for y in range(CROWN, HEIGHT):
            if wall.get_at((x, y))[:3] == pygame.Color(MESH[0])[:3]:
                wall.set_at((x, y), pygame.Color(SEAM))
    wall.fill(tone(MESH[1], .93), (0, 1, width, CROWN-2))       # The railing above the roof.
    for x in range(0, width, 4):
        wall.fill(MESH[2], (x, 0, 1, CROWN-1))
    wall.fill(MESH[2], (0, 0, width, 1))
    for floor, row in enumerate(openings):
        for share, kind in row:
            _opening(wall, round(share*width)-(3 if kind == "B" else 2), _row(floor), kind, rng)
    return wall


def _trim_hem(wall, points):
    """Cut the mesh off along its hem and draw the edge profile."""
    width = wall.get_width()
    for x in range(width):
        y = HEIGHT-_hem(points, (x+.5)/width)
        wall.fill((0, 0, 0, 0), (x, y, 1, HEIGHT-y))
        wall.fill(MESH[2], (x, y-2, 1, 1))
        wall.fill(EDGE, (x, y-1, 1, 1))


def _column(wall, x, top):
    wall.fill(COLUMN[0], (x, top, 4, HEIGHT-top))
    wall.fill(COLUMN[1], (x+3, top, 1, HEIGHT-top))
    wall.fill(PLASTER_SHADE, (x, top, 4, 1))       # In the soffit's shade.


def _east_front(width, rng):
    wall = _mesh(width, rng, EAST_OPENINGS, plain=.5)
    x = round(VENTS*width)-2
    for floor in range(1, FLOORS):                 # Plain mesh around the vent windows.
        y = _row(floor)
        _lattice(wall, (x-3, y, 11, STOREY-1), *MESH[:2])
        wall.fill(POST, (x-1, y, 6, 7))
        wall.fill(VENT[0], (x, y+1, 4, 5))
        wall.fill(VENT[1], (x, y+1, 4, 2))
        wall.fill(VENT_LIGHT, (x, y+1, 2, 1))
        wall.fill(POST, (x, y+4, 4, 1))
    _trim_hem(wall, EAST_HEM)
    for share in EAST_COLUMNS:
        x = max(0, min(width-4, round(share*width)-2))
        _column(wall, x, max(HEIGHT-_hem(EAST_HEM, (x+k+.5)/width) for k in range(4)))
    return wall


def _lights(wall, x, y, w, bays):
    """Ground-floor windows: a fanlight over sliding panes in white frames."""
    wall.fill(POST, (x, y, w, 11))
    for k in range(bays):
        left, right = x+1+round(k*(w-1)/bays), x+round((k+1)*(w-1)/bays)
        wall.fill(GLASS[2], (left, y+1, right-left, 2))
        wall.fill(GLASS[1], (left, y+4, right-left, 7))
        wall.fill(GLINT, (left, y+4, 1, 2))
        wall.fill(PANEL, (left+(right-left)//2, y+4, 1, 7))


def _north_front(width, rng):
    wall = _mesh(width, rng, NORTH_OPENINGS)
    at = lambda share: round(share*width)
    end = at(.955)
    for floor in range(FLOORS):                    # Open galleries at the west end.
        y = _row(floor)
        wall.fill("#aeb4b5", (end, y, width-end, OPENING+1))
        wall.fill("#8c9394", (end, y, width-end, 1))
        wall.fill(MESH[2], (end, y+OPENING+1, width-end, 2))
        for x in range(end, width, 2):
            wall.fill(MESH[0], (x, y+1, 1, OPENING))
    _trim_hem(wall, NORTH_HEM)
    left = at(PASSAGE)
    for x in range(left, width):                   # What shows below the hem.
        top = HEIGHT-_hem(NORTH_HEM, (x+.5)/width)
        slab = HEIGHT-GROUND
        if top < slab:
            wall.fill(OCHRE[1], (x, top, 1, slab-top))
            wall.fill(OCHRE_SHADE, (x, top, 1, 1))
            if x % 5 == 0:
                wall.fill(POST, (x, top, 1, slab-top))
        wall.fill(PLASTER, (x, slab, 1, GROUND))
        wall.fill(PLASTER_SHADE, (x, slab+(3 if top < slab else 0), 1, 1))
    y = HEIGHT-GROUND+3
    wall.fill(PLASTER_SHADE, (left, HEIGHT-GROUND, 1, GROUND))
    _lights(wall, at(.33), y, at(.50)-at(.33), 3)
    _lights(wall, at(.565), y, at(.665)-at(.565), 2)
    _lights(wall, at(.69), y, at(.75)-at(.69), 1)
    _lights(wall, at(.78), y, at(.835)-at(.78), 1)
    for share in (.86, .93):
        for row in range(y, HEIGHT, 2):
            wall.fill(LOUVRE, (at(share), row, 4, 1))
    for x in (at(.515), at(.535)):                 # Pipes down to the red valves.
        wall.fill(POST, (x, HEIGHT-GROUND+1, 1, GROUND-1))
        wall.fill(PLASTER_SHADE, (x+1, HEIGHT-GROUND+1, 1, GROUND-1))
        wall.fill(VALVE, (x-1, HEIGHT-9, 3, 2))
    wall.fill(PLASTER_SHADE, (left, HEIGHT-1, width-left, 1))
    _column(wall, 0, HEIGHT-GROUND)
    return wall


def _garden_view(wall, x, w, rng):
    """The trees beyond the passage."""
    height = wall.get_height()
    wall.fill(GARDEN[2], (x, 0, w, height))
    for _ in range(w*height//3):
        wall.fill(rng.choice(GARDEN), (x+rng.randrange(w-1), rng.randrange(height), rng.randint(1, 2), 1))


def _passage_wall(width, rng):
    """From the left: the orange hall, the name of the house, boxed windows."""
    height = GROUND+9
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(PLASTER, (0, 0, width, height))
    at = lambda share: round(share*width)
    wall.fill(ORANGE, (0, 0, at(.12), height))
    wall.fill(ORANGE_SHADE, (at(.12)-1, 0, 1, height))
    x = at(.045)                                           # Glass doors.
    wall.fill(POST, (x, height-10, 6, 10))
    wall.fill(GLASS[0], (x+1, height-9, 2, 9))
    wall.fill(GLASS[0], (x+4, height-9, 1, 9))
    x = at(.155)                                           # Brass letters over a text.
    wall.fill(LETTERS, (x, height-10, 7, 2))
    wall.fill(PLASTER, (x+1, height-10, 1, 1))
    wall.fill(PLASTER, (x+3, height-9, 1, 1))
    wall.fill(PLASTER, (x+5, height-10, 1, 1))
    for y in (height-7, height-5, height-3):
        wall.fill(PRINT, (x+1, y, 5, 1))
    for share, color in BOX_COLORS:
        x = at(share)-3
        wall.fill(POST, (x-1, height-10, 8, 9))
        wall.fill(color, (x, height-9, 6, 7))
        wall.fill(tone(color, .75), (x, height-9, 6, 1))
        wall.fill(GLASS[0], (x+2, height-8, 4, 5))
        wall.fill(GLINT, (x+3, height-7, 1, 2))
    _garden_view(wall, at(.88), width-at(.88), rng)
    return wall


def _passage_end(width, rng):
    """Looking through the open corner: trees between the far columns."""
    wall = pygame.Surface((width, GROUND), pygame.SRCALPHA)
    _garden_view(wall, 0, width, rng)
    for x in (round(width*.3), round(width*.62)):
        wall.fill(COLUMN[1], (x, 0, 3, GROUND))
        wall.fill(PLASTER_SHADE, (x+2, 0, 1, GROUND))
    return wall


# -- The building -----------------------------------------------------------

class _Block(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[4], OUTLINE[3], 240, HEIGHT+20)
        self.corners = [self.plan(p) for p in OUTLINE]
        back = self.corners[2]                     # The block's far corner, a little nearer than the left one.
        self.roofs = self.share(
            block=((-9, -9), (190, -9), (190, back[1]), back, (-9, DEPTH+.5)),
            wing=())

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.hedge()
        self.railing()
        self.balcony()
        self.roof()
        self.walls()
        self.wing()
        self.seal(self.heights(), MESH[0])
        return self.canvas.props

    def heights(self):
        return [(self.roofs["block"], HEIGHT), (self.roofs["wing"], WING)]

    # -- In front of the walls

    def hedge(self):
        """Clipped bushes along the passage, and the black signboard."""
        c = self.canvas
        for d in range(8, 128, 6):
            self.shrub(-3, d+self.rng.randint(-1, 1), self.rng.randint(7, 9), 0, LEAVES)
            self.emit(c.flush_object, -3, d)
        d0, d1 = 122, 134
        c.face(SIGN, (-3, d1, 2), (-3, d0, 2), (-3, d0, 12), (-3, d1, 12))
        for z in (4, 6, 8, 10):
            c.line("#c9cbc8" if z > 8 else "#7f8280", (-3, d1-2, z), (-3, d0+3, z))
        for d in (d0, d1):
            c.line("#4a4d50", (-3, d, 0), (-3, d, 12))
        self.emit(c.flush_wall, (-3, d1), (-3, d0))

    def railing(self):
        """White perforated panels between the pavement and the ground floor."""
        c, x0, x1 = self.canvas, round(PASSAGE*self.width)-4, self.width-3
        wall = pygame.Surface((c.span((x0, -4), (x1, -4)), 7), pygame.SRCALPHA)
        width = wall.get_width()
        wall.fill(RAIL, (0, 0, width, 1))
        wall.fill(PLASTER_SHADE, (0, 6, width, 1))
        for x in range(0, width, 6):
            wall.fill(PANEL, (x+1, 2, 5, 4))
            for k in range(1, 5, 2):
                wall.fill(PANEL_HOLE, (x+1+k, 3, 1, 1))
            wall.fill(RAIL, (x, 0, 1, 7))
        wall.fill(RAIL, (width-1, 0, 1, 7))
        c.sheet(wall, (x0, -4), (x1, -4), 7)
        self.emit(c.flush_wall, (x0, -4), (x1, -4))

    def balcony(self):
        """The deep orange frame that stands out from the east side."""
        c, (d0, d1, z0, z1, out) = self.canvas, BOX
        x, rim = -out, 3
        c.face(ORANGE_LIGHT, (x, d1, z1), (x, d0, z1), (0, d0, z1), (0, d1, z1))
        c.face(ORANGE_SHADE, (x, d0, z0), (0, d0, z0), (0, d0, z1), (x, d0, z1))
        c.face(ORANGE, (x, d1, z0), (x, d0, z0), (x, d0, z1), (x, d1, z1))
        a, b, low, high = d1-rim-1, d0+rim+1, z0+rim, z1-rim
        # Inside: the back wall is set back by ``deep``, up and to the right.
        hole = [c.point(x, d, z) for d, z in ((a, low), (b, low), (b, high), (a, high))]
        view, deep = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA), 7
        ink, c.ink = c.ink, view
        c.face(ORANGE_DEEP, (x, a, low), (x, b, low), (x, b, high), (x, a, high))
        c.face(ORANGE_SHADE, (x, a, low), (x+deep, a, low), (x+deep, a, high), (x, a, high))
        c.face("#d9c8ae", (x, a, low), (x, b, low), (x+deep, b, low), (x+deep, a, low))
        c.face(GLASS[0], (x+deep, a, low), (x+deep, b, low), (x+deep, b, high), (x+deep, a, high))
        for d in range(round(b), round(a)+1, 6):
            c.line(POST, (x+deep, d, low), (x+deep, d, high))
        c.line(POST, (x+deep, a, low+13), (x+deep, b, low+13))
        for d in range(round(b), round(a)+1, 4):   # The glass balustrade's posts.
            c.line(RAIL, (x, d, low), (x, d, low+4))
        c.line(RAIL, (x, a, low+5), (x, b, low+5))
        c.ink = ink
        stencil = pygame.Surface(ink.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(stencil, "white", hole)
        pygame.mask.from_surface(stencil).to_surface(ink, setsurface=view, unsetcolor=None)
        c.line(ORANGE_LIGHT, (x, d1, z1), (x, d0, z1))
        self.emit(c.flush_wall, (0, d1), (0, d0))

    # -- The block

    def roof(self):
        c, roof, z = self.canvas, self.roofs["block"], HEIGHT
        self.deck(roof, z, ROOF, ROOF_FLECKS, 10)
        for x, d, size, colors, count in ((120, 78, 14, STAINS, 150), (112, 40, 12, STAINS, 80), (24, 40, 10, STAINS, 60),
                                          (112, 120, 12, DAMP, 110), (70, 26, 12, DAMP, 70), (146, 140, 9, DAMP, 50),
                                          (24, 122, 9, DAMP, 50), (76, 138, 10, STAINS, 60)):
            self.blotch(x, d, z, size, colors, count)
        self.roofline(roof, z, RIM, RIM_SHADE, width=3)
        x0, x1, d0, d1 = SLOT                      # A louvred shaft in a thick frame.
        self.box(x0, x1, d0, d1, z, 3, BEIGE, BEIGE_SHADE)
        self.slab("#4d443c", x0+3, x1-3, d0+4, d1-4, z+3)
        self.box(x0-7, x0, 8, 12, z, 3, BEIGE, BEIGE_SHADE)
        x0, x1, d0, d1 = COOLER
        self.box(x0, x1, d0, d1, z, 5, AC, AC_SHADE, DAMP[0])
        for x in (x0+4, x0+12):
            for d in (d0+4, d0+11):
                u, v = c.point(x, d, z+5)
                pygame.draw.ellipse(c.ink, AC_FAN, (u-2, v-1, 5, 3))
        x0, x1, d0, d1 = SKYLIGHT
        self.box(x0-11, x0-9, d1-24, d1, z, 5, BEIGE, BEIGE_SHADE, DAMP[0])
        self.box(x0-9, x0, d1-3, d1, z, 5, BEIGE, BEIGE_SHADE)
        self.lantern(z)
        for x, d, w in ((43, 113, 7), (51, 142, 5), (32, 143, 7), (22, 144, 5)):
            self.box(x, x+w, d, d+6, z, 4, AC, AC_SHADE, DAMP[0])
        self.emit(c.flush_roof, z)

    def lantern(self, z):
        """The glass house over the atrium, ribbed from side to side."""
        c, (x0, x1, d0, d1), up = self.canvas, SKYLIGHT, LANTERN
        self.slab(DAMP[0], x0+1, x1+5, d0+3, d1+3, z)
        self.box(x0, x1, d0, d1, z, up, SKY[0], SKY_SIDE)
        bays = 9
        for k in range(bays):
            a, b = d0+(d1-d0)*k/bays, d0+(d1-d0)*(k+1)/bays
            self.slab(SKY[k % 3], x0, x1, a, b, z+up)
            c.line(tone(SKY[1], 1.25), (x0+8, a+3, z+up), (x0+20, a+3, z+up))
        for k in range(bays+1):
            d = d0+(d1-d0)*k/bays
            c.line(SKY_RIB, (x0, d, z+up), (x1, d, z+up))
            c.line(tone(SKY_RIB, .8), (x0, d, z), (x0, d, z+up))
        for x in (x0, x1):
            c.line(SKY_RIB, (x, d0, z+up), (x, d1, z+up))
        for x in range(x0, x1+1, 6):
            c.line(tone(SKY_RIB, .72), (x, d0, z), (x, d0, z+up))
        c.line(RIM, (x0, d0, z+up), (x1, d0, z+up))

    def walls(self):
        c, end = self.canvas, self.corners[5]
        # The traced corners are rounded to pixels, so both walls run on a little.
        self.stand((0, DEPTH+2), (0, 0), _east_front, HEIGHT)
        self.stand((0, 0), (self.width+2, 0), _north_front, HEIGHT, NORTH_LIGHT)
        # The passage behind the columns, seen below the hem.
        inner, side = RECESS, PASSAGE*self.width
        c.face(FLOOR, (1, 1, 0), (0, DEPTH+1, 0), (inner+1, DEPTH+1, 0), (inner+1, inner+1, 0),
               (side, inner+1, 0), (side, 1, 0))
        for _ in range(170):
            along, deep = self.rng.uniform(0, DEPTH), self.rng.uniform(0, inner)
            c.ink.fill(self.rng.choice(FLOOR_FLECKS), (*c.point(deep, along), self.rng.randint(1, 3), 1))
        self.emit(c.flush_wall, end, (0, 0), (side, 0))
        self.stand((inner, DEPTH), (inner, inner), _passage_wall, GROUND+9, .86)
        self.stand((inner, inner), (side, inner), _passage_end, GROUND, .9)
        self.seal([(self.roofs["block"], 2)], FLOOR)

    # -- Behind it

    def wing(self):
        """The low south wing: a lawn, a paved terrace and a mesh parapet."""
        c, roof, z = self.canvas, self.roofs["wing"], WING
        self.deck(roof, z, LAWN, LAWN_FLECKS, 7)
        self.slab(TERRACE, 131, 210, DEPTH-2, 240, z)
        for _ in range(260):
            c.ink.fill(self.rng.choice(TERRACE_FLECKS),
                       (*c.point(self.rng.uniform(133, 200), self.rng.uniform(DEPTH, 225), z), self.rng.randint(1, 3), 1))
        self.slab(RIM, 129, 131, DEPTH-2, 240, z)
        for x, d in ((126, 178), (125, 186), (127, 194)):
            self.shrub(x, d, 7, z, LEAVES)
        self.roofline(roof, z, RIM, RIM_SHADE, self.roofs["block"])
        for a, b in ((self.corners[9], self.corners[0]), (self.corners[0], self.corners[1])):
            top = z+WING_RAIL
            c.face(MESH[1], (*a, z), (*b, z), (*b, top), (*a, top))
            for k in range(0, 15):
                x, d = a[0]+(b[0]-a[0])*k/14, a[1]+(b[1]-a[1])*k/14
                c.line(MESH[2], (x, d, z), (x, d, top))
            c.line(MESH[2], (*a, top), (*b, top))
        self.emit(c.flush_roof, z)
