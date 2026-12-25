"""社團辦公室: a T-shaped brick house and a white-roofed block beside 成功湖.

References:
- Google Street View, July 2017: the car park at 24.79349 N, 120.99436 E, the
  lakeside at 24.79333 N, 120.99445 E and 24.79293 N, 120.99425 E, the court at
  24.79312 N, 120.99394 E and the south-west end at 24.79292 N, 120.99405 E.
- Three photographs captioned 社團辦公室 in a visitor's blog, published in 2010
  (https://carrier1225.pixnet.net/blog/posts/9288143072).
- The NLSC orthophotos (wmts.nlsc.gov.tw): PHOTO2, marked 2024, for the roofs,
  and PHOTO2015 to PHOTO2021 to tell the walls from the lean of that picture.

map.svg turns the campus so that real north-east faces the viewer:
- Nearest is the stem of the T, tan brick with a white door between planters
  under a wide flat canopy. The brick runs up to the roof at the right-hand
  corner; around it the long side is painted white.
- To its right a glazed lobby stands on dark steps, behind slim white columns
  and a white slab. It once led on to the auditorium.
- The crossbar has glass doors under the same canopy, which goes all the way
  round the lakeside, and a band of dark clerestory windows above it. White
  railings, lamps and a spiral stair make a terrace of the T's roof.
- The two-storey block at the back lies under a deep white slab. White columns
  frame its brick panels; green awnings shade the upper windows on the court.

The walls below the canopies are drawn nearer to the edge than they really are:
at their true depth the canopy would hide the doors from this angle.

Plan x runs along the north-east front from the canopy's lakeside corner, d runs
into the building, both in art pixels.
"""
import math

import pygame

from ..block_art import BlockBuilding, same_outline, tiles
from ..plan_canvas import tone


# Traced corners from building_art._rings: the block, then the T with its lobby.
BLOCK_OUTLINE = ((19.2, 1.0), (8.6, 103.2), (61.1, 108.5), (71.9, 6.1))
HOUSE_OUTLINE = (
    (7.2, 110.1), (1.4, 161.5), (44.5, 165.8), (42.0, 185.6), (32.8, 184.5), (24.0, 277.5), (60.1, 282.4),
    (61.1, 271.8), (69.6, 272.9), (71.0, 261.2), (109.3, 265.0), (116.8, 194.1), (100.0, 191.9), (101.8, 174.6),
    (115.2, 175.7), (116.3, 159.7), (107.3, 159.0), (109.9, 127.6), (67.0, 125.1), (67.8, 116.1),
)
OUTLINES = BLOCK_OUTLINE, HOUSE_OUTLINE
ORIGIN = 24.0, 277.5
TILT = 5.6            # Degrees by which both parts turn from the screen's axes.

# Plan stations read off the orthophotos.
STEM = 12, 45.2, 9            # The stem's walls from x to x, and its front.
BAR = -24, 71, 120, 155.4     # The crossbar, in x and in d.
CORNER = 36.4                 # The canopy ends here, and the plain brick begins.
LOBBY = 46, 83.7, 20.7, 92
HEAD = 54, 80.8, 109, 126     # The stair head's slab.
SPIRAL = 42, 110, 8           # Centre and radius.
BLOCK = -32.3, 20.5, 171.8, 274.7
UNDER = 3                     # Depth of the walls below a canopy.

# Heights in art pixels.
CANOPY = 18
EDGE = 3              # Thickness of the canopy and of the lobby's slab.
SLAB = 20             # Top of the lobby.
FLOOR = 3             # ... and its platform.
TOP = 29              # Roof of the T.
HEAD_TOP = 35
BLOCK_TOP = 41
FASCIA = 7
RAIL = 5
LAMP = 11
HEIGHTS = {"canopy": CANOPY, "link": CANOPY, "lobby": SLAB, "head": HEAD_TOP, "tee": TOP, "block": BLOCK_TOP}

BRICK = ("#bf9878", "#b08869", "#cfab8d", "#936c50")
WHITE = ("#e2e2dc", "#dcdcd6", "#ecece7", "#cfcfc7")
COPING = "#e9dfca"
COPING_SHADE = "#a89a84"
WHITE_SHADE = "#a9aaa5"
SOFFIT = "#7b756c"
GRIME = "#b9b9ae"
PIPE = "#8f9394"
FRAME = "#efeee8"
DARK_FRAME = "#33302e"
DARK_GLASS = ("#4a5150", "#565f5d", "#3e4545")
LOBBY_FRAME = "#d6d5c6"
LOBBY_GLASS = ("#2f4b43", "#3a5b4f", "#28403a", "#45685a")
LOBBY_SKY = "#8fb9b0"
GLINT = "#a9bdb8"
CLERESTORY = "#35322f"
AWNING = "#1f7a68"
AWNING_LIGHT = "#2f9580"

PATIO = "#dcc8bd"
PATIO_LINE = "#c79f93"
PATIO_SHADE = "#a08d84"
STEP = "#6c6964"
STEP_LIGHT = "#8d8a83"
STEP_DARK = "#4c4a47"

DECK = "#514f55"      # Canopies and lobby,
DECK_FLECKS = ("#5a585e", "#49474d", "#605d60")
ROOF = "#747273"      # ... the T's terrace,
ROOF_FLECKS = ("#7d7b7b", "#6b696b", "#817e7b")
ROOF_DARK = ("#625f64", "#5a585d")
BLOCK_ROOF = "#5b5960"  # ... and the block.
BLOCK_FLECKS = ("#65636a", "#525057", "#6b6668")
STAINS = ("#7c7069", "#73675f")
PATCH = "#c6cfd4"
PATCH_SHADE = "#adb7bd"
CONCRETE = "#a5a5a3"
CONCRETE_FLECKS = ("#b1b1ae", "#979795", "#8c8c8b")
RAILING = "#f2f2ec"
RAILING_SHADE = "#b4b6b1"
HOOD = ("#9dbfae", "#b7d3c4", "#86a897")
LAMP_POST = "#d8d6c8"
LAMP_HEAD = "#8d7a55"
LEAVES = ("#3f7238", "#5f9348", "#2b5029", "#86ad5a")


def club_office_props(shape, rings, mask):
    """Build 社團辦公室 on its two outlines; [] if either has changed."""
    if len(rings) != len(OUTLINES) or not all(same_outline([r], o) for r, o in zip(rings, OUTLINES)):
        return []
    return _ClubOffice(shape, mask).build()


# -- Elevations -------------------------------------------------------------

def _brick(width, height, rng):
    return tiles(width, height, rng, BRICK, 24)


def _lights(wall, x, y, w, h, rng, frame, glass, leaf):
    """A framed window split into upright lights."""
    wall.fill(frame, (x, y, w, h))
    for left in range(x+1, x+w-1, leaf+1):
        span = min(leaf, x+w-1-left)
        wall.fill(rng.choice(glass), (left, y+1, span, h-2))
        if rng.random() < .55:
            wall.fill(GLINT, (left, y+1, 1, max(1, (h-2)//2)))


def _canopy_edge(width, rng):
    """The tiled rim of a canopy; everything below it is open."""
    wall = pygame.Surface((width, CANOPY), pygame.SRCALPHA)
    wall.blit(_brick(width, EDGE, rng), (0, 0))
    wall.fill(BRICK[2], (0, 0, width, 1))
    wall.fill(BRICK[3], (0, EDGE-1, width, 1))
    return wall


def _under_canopy(width, rng):
    """Brick in the canopy's shade."""
    wall = _brick(width, CANOPY, rng)
    wall.fill(tone(BRICK[3], .75), (0, 0, width, 5))
    wall.fill(tone(BRICK[3], .95), (0, 5, width, 1))
    return wall


def _entrance(width, rng):
    """White double doors between two white-framed windows."""
    wall = _under_canopy(width, rng)
    middle = width//2
    _lights(wall, 2, 6, middle-6, 9, rng, FRAME, DARK_GLASS, 2)
    _lights(wall, middle+5, 6, width-middle-7, 9, rng, FRAME, DARK_GLASS, 2)
    wall.fill(FRAME, (middle-4, 5, 9, CANOPY-5))
    wall.fill(WHITE_SHADE, (middle, 6, 1, CANOPY-6))
    wall.fill(WHITE_SHADE, (middle-4, 5, 9, 1))
    wall.fill(PIPE, (middle-1, 12, 1, 2))
    wall.fill(PIPE, (middle+1, 12, 1, 2))
    return wall


def _glass_doors(width, rng):
    """The crossbar's dark-framed windows and, nearest the stem, its doors."""
    wall = _under_canopy(width, rng)
    door = width-12
    _lights(wall, 2, 5, door-4, 10, rng, DARK_FRAME, DARK_GLASS, 3)
    wall.fill(DARK_FRAME, (3, 8, door-6, 1))
    _lights(wall, door, 5, 10, CANOPY-5, rng, DARK_FRAME, DARK_GLASS, 3)
    wall.fill(DARK_FRAME, (door, 8, 10, 1))
    return wall


def _parapet(wall):
    wall.fill(COPING, (0, 0, wall.get_width(), 1))
    wall.fill(COPING_SHADE, (0, 1, wall.get_width(), 1))


def _clerestory(wall, x, w, piers):
    """Dark windows in a slot just above the canopy."""
    y = TOP-CANOPY-5
    wall.fill(tone(BRICK[3], .8), (x, y-1, w, 1))
    wall.fill(CLERESTORY, (x, y, w, 3))
    for k in range(x+1, x+w-2, 4):
        wall.fill(DARK_GLASS[1], (k, y+1, 2, 1))
    for k in range(1, piers+1):
        wall.fill(BRICK[1], (x+round(w*k/(piers+1))-1, y-1, 3, 4))


def _stem_front(width, rng):
    """The slot stops short of the full-height brick corner and its drainpipe."""
    wall = _brick(width, TOP, rng)
    _parapet(wall)
    _clerestory(wall, 3, 18, 0)
    wall.fill(BRICK[2], (width-9, 2, 1, TOP-2))
    wall.fill(PIPE, (width-2, 1, 1, TOP-1))
    wall.fill(BRICK[3], (0, TOP-1, width, 1))
    return wall


def _bar_front(width, rng):
    wall = _brick(width, TOP, rng)
    _parapet(wall)
    _clerestory(wall, 2, width-3, 2)
    return wall


def _white_side(width, rng):
    """The stem's long side, whitewashed, with a cable and a shallow recess."""
    wall = tiles(width, TOP, rng, WHITE, 30)
    _parapet(wall)
    wall.fill(WHITE[3], (1, 5, width-1, 2))
    wall.fill(GRIME, (0, 13, width, 1))
    wall.fill(PIPE, (0, 2, 1, TOP-2))
    return wall


def _bar_end(width, rng):
    wall = _brick(width, TOP, rng)
    _parapet(wall)
    return wall


def _lobby_front(width, rng):
    """A white slab on slim round columns, open in between."""
    wall = pygame.Surface((width, SLAB), pygame.SRCALPHA)
    wall.fill(WHITE[0], (0, 0, width, EDGE))
    wall.fill(WHITE[2], (0, 0, width, 1))
    wall.fill(WHITE_SHADE, (0, EDGE, width, 1))
    for _ in range(width//8):                      # Streaks of damp.
        wall.fill(GRIME, (rng.randrange(width), 1, 1, EDGE-1))
    for x in (round(width*.3), round(width*.62), width-3):
        wall.fill(WHITE[2], (x, EDGE, 1, SLAB-EDGE))
        wall.fill(WHITE_SHADE, (x+1, EDGE+1, 1, SLAB-EDGE-1))
    for k in range(FLOOR):                         # Dark terrazzo steps; pink tiles by the brick wall.
        wall.fill(STEP_LIGHT if k == 0 else STEP_DARK if k % 2 else STEP, (0, SLAB-FLOOR+k, width, 1))
        wall.fill(PATIO if k == 0 else PATIO_LINE, (0, SLAB-FLOOR+k, 7, 1))
    return wall


def _curtain_wall(width, rng):
    """Green glass in pale frames; the nearest panes mirror the white wall."""
    wall = pygame.Surface((width, SLAB), pygame.SRCALPHA)
    wall.fill(LOBBY_FRAME)
    wall.fill(SOFFIT, (0, 0, width, 5))
    for x in range(0, width, 5):
        near = x < 9
        wall.fill(LOBBY_SKY if near else LOBBY_GLASS[2], (x+1, 6, 4, 2))
        pane = rng.choice(LOBBY_GLASS)
        wall.fill(pane, (x+1, 9, 4, SLAB-9))
        if near:
            wall.fill(LOBBY_SKY, (x+1, 9, 3-x//5, SLAB-9))
        else:                                      # Trees across the car park.
            for _ in range(5):
                wall.fill(rng.choice(LOBBY_GLASS), (x+1+rng.randrange(4), 9+rng.randrange(4), 1, 2))
            wall.fill(GLINT, (x+1, 9+rng.randrange(3), 1, 2))
            wall.fill(tone(LOBBY_SKY, .62), (x+1, SLAB-FLOOR-2, 4, 1))
    return wall


def _lobby_side(width, rng):
    wall = tiles(width, SLAB, rng, WHITE, 30)
    wall.fill(WHITE_SHADE, (0, EDGE, width, 1))
    wall.fill(LOBBY_GLASS[0], (0, EDGE+2, max(1, width//3), SLAB-EDGE-5))
    return wall


def _head_front(width, rng):
    """The stair head: a concrete lid over an open, shaded landing."""
    wall = tiles(width, HEAD_TOP, rng, WHITE, 24)
    wall.fill(CONCRETE, (0, 0, width, 3))
    wall.fill(CONCRETE_FLECKS[0], (0, 0, width, 1))
    wall.fill(SOFFIT, (0, 3, width, 2))
    wall.fill(STEP_DARK, (3, 5, 8, HEAD_TOP-5))
    wall.fill(STEP, (4, 7, 6, HEAD_TOP-7))
    wall.fill(WHITE_SHADE, (width-1, 3, 1, HEAD_TOP-3))
    return wall


def _block_end(width, rng):
    """Blank brick panels in a white frame, set back below the roof slab."""
    wall = tiles(width, BLOCK_TOP, rng, WHITE, 40)
    wall.fill(WHITE[2], (0, 0, width, 1))
    for _ in range(width//4):                      # Damp runs down the fascia.
        wall.fill(GRIME, (rng.randrange(width), 1, 1, rng.randint(1, 3)))
    wall.fill(WHITE_SHADE, (0, FASCIA-1, width, 1))
    wall.fill(SOFFIT, (0, FASCIA, width, 2))
    for x in (0, width-3):                         # The walks beside the wall, below the eaves.
        wall.fill(SOFFIT, (x, FASCIA, 3, BLOCK_TOP-FASCIA))
    for y, h in ((FASCIA+2, 13), (FASCIA+18, BLOCK_TOP-FASCIA-19)):
        panel = _brick(width-14, h, rng)
        panel.fill(BRICK[3], (0, 0, width-14, 1))
        wall.blit(panel, (7, y))
    wall.fill(WHITE_SHADE, (7, FASCIA+17, width-14, 1))
    return wall


def _block_side(width, rng):
    """The court side, seen almost edge-on: awnings, columns and windows."""
    wall = _brick(width, BLOCK_TOP, rng)
    wall.fill(WHITE[0], (0, 0, width, FASCIA))
    wall.fill(WHITE_SHADE, (0, FASCIA-1, width, 1))
    wall.fill(AWNING, (0, FASCIA+1, width, 5))
    wall.fill(AWNING_LIGHT, (0, FASCIA+2, width, 1))
    wall.fill(DARK_GLASS[0], (0, FASCIA+6, width, 3))
    wall.fill(WHITE[1], (0, FASCIA+14, width, 3))
    wall.fill(DARK_GLASS[1], (0, FASCIA+17, width, 7))
    for x in range(0, width, 3):
        wall.fill(WHITE[2], (x, FASCIA+1, 1, BLOCK_TOP-FASCIA-1))
    return wall


# -- The building -----------------------------------------------------------

class _ClubOffice(BlockBuilding):
    def __init__(self, shape, mask):
        corner = pygame.Vector2(ORIGIN)
        super().__init__(shape, mask, corner, corner+pygame.Vector2(80, 0).rotate(TILT), 280, BLOCK_TOP+16)
        (s0, s1, front), (b0, b1, near, far) = STEM, BAR
        far_right = 95
        self.roofs = self.share(
            head=((HEAD[0], 108), (far_right, 108), (far_right, 127), (HEAD[0], 127)),
            tee=((s0, front), (CORNER, front), (CORNER, 4), (LOBBY[0], 4), (LOBBY[0], 94), (HEAD[0], 94),
                 (HEAD[0], 126), (far_right, 126), (far_right, 162), (28, 162), (28, far), (b0, far),
                 (b0, near), (s0, near)),
            lobby=((LOBBY[0], -9), (far_right, -9), (far_right, 108), (LOBBY[0], 108)),
            block=((-60, 168), (60, 168), (60, 300), (-60, 300)),
            link=((-60, far), (60, far), (60, 168), (-60, 168)),
            canopy=())

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.porch()
        self.lobby()
        self.stair_head()
        self.terrace()
        self.link()
        self.block()
        fill = {"canopy": PATIO_SHADE, "lobby": WHITE[3], "head": WHITE[3], "tee": BRICK[1], "link": BRICK[1],
                "block": SOFFIT}
        for name, color in fill.items():
            self.seal([(self.roofs[name], HEIGHTS[name])], color)
        return self.canvas.props

    def heights(self):
        return [(self.roofs[name], z) for name, z in HEIGHTS.items()]

    # -- Below the canopies

    def porch(self):
        """Both entrances, the planters beside them and the canopy above."""
        c, roof, (s0, s1, front), (b0, _, near, _) = self.canvas, self.roofs["canopy"], STEM, BAR
        left, edge = self.plan(HOUSE_OUTLINE[1])       # The canopy's corner before the crossbar.
        self.stand((0, 0), (CORNER, 0), _canopy_edge, CANOPY)
        self.stand((left, edge), (9.5, edge), _canopy_edge, CANOPY)
        self.deck(roof, CANOPY, DECK, DECK_FLECKS, 14)
        self.roofline(roof, CANOPY, BRICK[2], BRICK[1], self.roofs["tee"], self.roofs["link"], width=1)
        for d in (47, 76, 84):                         # Outdoor units above the lakeside walk.
            self.unit(4, d, CANOPY, 5)
        self.emit(c.flush_roof, CANOPY)
        for x0, x1 in ((s0-1, s0+9), (CORNER-10, CORNER-1)):
            self.planter(x0, x1, .5)
        self.planter(b0+2, b0+22, edge+.5)
        for x, d in ((7, 12), (6, 17)):                # The bed around the corner.
            self.shrub(x, d, 7, 2, LEAVES)
            self.emit(c.flush_object, x, d)
        self.stand((s0-2, UNDER), (CORNER, UNDER), _entrance, CANOPY)
        self.stand((b0, edge+UNDER), (9.5, edge+UNDER), _glass_doors, CANOPY)
        for x0, x1, wall, d in ((-2, CORNER+1, s0-2, 0), (left-2, 10, b0, edge)):
            self.slab(PATIO, x0, x1, d-3, d+UNDER, 0)
            self.slab(PATIO_SHADE, x0, wall, d+2, d+20, 0)
            self.slab(tone(PATIO_SHADE, .8), x0, wall, d+9, d+20, 0)
            for x in range(round(x0)+5, round(x1), 6):
                c.line(PATIO_LINE, (x, d-3, 0), (x, d+2, 0))
        c.clip(self.mask, 0)
        self.emit(c.flush_roof, 0)
        self.stand((s0, front), (s1, front), _stem_front, TOP)
        self.stand((b0, near), (s0, near), _bar_front, TOP)

    def planter(self, x0, x1, d):
        """A low brick box full of broad leaves."""
        c, rng = self.canvas, self.rng
        self.box(x0, x1, d, d+2, 0, 3, tone(BRICK[3], .7), BRICK[1])
        c.line(BRICK[2], (x0, d, 3), (x1, d, 3))
        for x in range(round(x0)+2, round(x1), 3):
            self.shrub(x, d+1, rng.randint(4, 6), 3, LEAVES)
        self.emit(c.flush_object, (x0+x1)/2, d)

    # -- The lobby

    def lobby(self):
        c, roof, (x0, x1, near, far) = self.canvas, self.roofs["lobby"], LOBBY
        self.stand((x0-.8, near), (x1, near), _lobby_front, SLAB)
        self.unit(x0+3, near+4, SLAB, 6)               # It hums beside the white wall.
        self.deck(roof, SLAB, DECK, DECK_FLECKS, 14)
        self.blotch(74, 30, SLAB, 6, CONCRETE_FLECKS, 60)
        self.blotch(60, 32, SLAB, 4, ROOF_FLECKS, 24)
        self.blotch(72, 66, SLAB, 7, DECK_FLECKS, 40)
        self.slab(WHITE[1], 62, 64, 42, 80, SLAB)      # Upstands left from older roofs.
        self.slab(WHITE[3], 62, x1, 40, 41.5, SLAB)
        self.slab(WHITE[1], 66, x1, 86, 88, SLAB)
        for x in (69, 76):
            self.slab(PATCH, x, x+5, 82, 85, SLAB)
        self.slab(PATCH, 70, 73, 56, 60, SLAB)
        self.roofline(roof, SLAB, WHITE[2], WHITE_SHADE, self.roofs["tee"], self.roofs["head"], width=1)
        self.emit(c.flush_roof, SLAB)
        self.stand((x0-.8, near+2), (x1, near+2), _curtain_wall, SLAB)
        self.stand((x1, near), (x1+1.6, far), _lobby_side, SLAB, .94)
        self.stand((STEM[1], STEM[2]), (STEM[1], 96), _white_side, TOP, .97)
        self.stand((STEM[1], 94), (HEAD[0], 94), _white_side, TOP, .93)

    # -- The roof terrace

    def stair_head(self):
        c, roof, (x0, x1, near, far) = self.canvas, self.roofs["head"], HEAD
        self.deck(roof, HEAD_TOP, CONCRETE, CONCRETE_FLECKS, 8)
        self.roofline(roof, HEAD_TOP, CONCRETE_FLECKS[0], CONCRETE_FLECKS[2], width=1)
        self.emit(c.flush_roof, HEAD_TOP)
        self.stand((x0, near), (x1, near), _head_front, HEAD_TOP)
        self.stand((x1, near), (x1+1.2, far), lambda w, rng: tiles(w, HEAD_TOP, rng, WHITE), HEAD_TOP, .92)

    def railing(self, a, b, z):
        """White posts and two rails."""
        c, count = self.canvas, max(1, round(math.dist(a, b)/6))
        for k in range(count+1):
            x, d = a[0]+(b[0]-a[0])*k/count, a[1]+(b[1]-a[1])*k/count
            c.line(RAILING_SHADE, (x, d, z), (x, d, z+RAIL-1))
        c.line(RAILING_SHADE, (*a, z+2), (*b, z+2))
        c.line(RAILING, (*a, z+RAIL), (*b, z+RAIL))

    def lamp(self, x, d):
        ink, (u, v) = self.canvas.ink, self.canvas.point(x, d, TOP)
        ink.fill(LAMP_POST, (u, v-LAMP, 1, LAMP))
        ink.fill(ROOF_DARK[1], (u+1, v-1, 3, 1))
        ink.fill(LAMP_HEAD, (u-1, v-LAMP-1, 3, 1))
        ink.fill("#f4efd8", (u-1, v-LAMP, 3, 2))
        self.emit(self.canvas.flush_object, x, d)

    def terrace(self):
        c, roof, z = self.canvas, self.roofs["tee"], TOP
        (s0, s1, front), (b0, b1, near, far) = STEM, BAR
        for x, d in ((s0+4, 34), (s0+4, 84), (s1-4, 20), (s1-4, 66), (b0+4, near+4), (b0+4, far-5), (30, far-5)):
            self.lamp(x, d)
        for a, b in (((s0+1, front+1), (s1-1, front+1)), ((b0+1, near+1), (s0+1, near+1)),
                     ((s1-1, front+1), (s1-1, 94)), ((s0+1, front+1), (s0+1, near)), ((b0+1, near+1), (b0+1, far-1)),
                     ((b0+1, far-1), (28, far-1)), ((28, far+.5), (b1-1, far+1))):
            self.railing(a, b, z)
            self.emit(c.flush_wall, a, b)
        self.spiral()
        self.deck(roof, z, ROOF, ROOF_FLECKS, 14)
        for x, d, size, colors, count in ((28, 30, 7, ROOF_DARK, 50), (26, 60, 8, ROOF_FLECKS, 50), (52, 140, 9, ROOF_DARK, 130),
                                          (62, 136, 7, ROOF_DARK, 80), (-6, 138, 10, ROOF_DARK, 60)):
            self.blotch(x, d, z, size, colors, count)
        self.slab(PATCH, 38, 60, 141, 153, z)
        for x in (45, 52):
            c.line(PATCH_SHADE, (x, 141, z), (x, 152, z))
        c.line(PATCH_SHADE, (38, 141, z), (60, 141, z))
        self.roofline(roof, z, COPING, COPING_SHADE, self.roofs["head"])
        self.emit(c.flush_roof, z)
        self.stand((b1, HEAD[3]), (b1, 157.6), _bar_end, z, .9)

    def spiral(self):
        """The stair that winds up through the terrace inside a white railing."""
        c, (x, d, radius) = self.canvas, SPIRAL
        u, v = c.point(x, d, TOP)
        pygame.draw.circle(c.ink, STEP_DARK, (u, v), radius)
        for k in range(12):
            a = math.tau*k/12
            shade = tone(CONCRETE, .55+.45*k/11)       # Treads grow lighter as they climb.
            pygame.draw.polygon(c.ink, shade, [
                (u+r*math.cos(a+t), v+r*math.sin(a+t)) for r, t in ((2, .05), (radius-1, .05), (radius-1, .4), (2, .4))])
        pygame.draw.circle(c.ink, LAMP_POST, (u, v), 1)
        for lift, color in ((0, RAILING_SHADE), (RAIL, RAILING)):
            pygame.draw.circle(c.ink, color, (u, v-lift), radius, 1)
        for k in range(10):
            a = math.tau*k/10
            p = round(u+(radius-.5)*math.cos(a)), round(v+(radius-.5)*math.sin(a))
            c.ink.fill(RAILING_SHADE, (p[0], p[1]-RAIL+1, 1, RAIL))
        self.emit(c.flush_object, x, d-radius)

    # -- The block at the back

    def link(self):
        """A dark strip of canopy, and the curved hood across the passage."""
        c, roof, near = self.canvas, self.roofs["link"], BLOCK[2]
        x0, x1, rise = -16, 0, 5
        steps = 8
        for k in range(steps):
            a, b = math.pi*k/steps, math.pi*(k+1)/steps
            (u0, z0), (u1, z1) = ((x0+x1)/2-(x1-x0)/2*math.cos(a), rise*math.sin(a)), ((x0+x1)/2-(x1-x0)/2*math.cos(b), rise*math.sin(b))
            c.face(HOOD[1] if k in (3, 4) else HOOD[k % 2 and 2], (u0, near-7, CANOPY+z0), (u1, near-7, CANOPY+z1),
                   (u1, near, CANOPY+z1), (u0, near, CANOPY+z0))
        self.emit(c.flush_wall, (x0, near-3), (x1, near-3))
        self.deck(roof, CANOPY, DECK, DECK_FLECKS, 14)
        self.roofline(roof, CANOPY, BRICK[2], BRICK[1], self.roofs["tee"], self.roofs["canopy"], width=1)
        self.emit(c.flush_roof, CANOPY)

    def block(self):
        c, roof, z, (x0, x1, near, far) = self.canvas, self.roofs["block"], BLOCK_TOP, BLOCK
        self.deck(roof, z, BLOCK_ROOF, BLOCK_FLECKS, 14)
        for x, d, size, colors, count in ((12, 236, 5, STAINS, 60), (13, 212, 4, STAINS, 34), (-12, 220, 10, BLOCK_FLECKS, 70),
                                          (10, 182, 5, STAINS, 26), (-20, 190, 7, ROOF_DARK, 40)):
            self.blotch(x, d, z, size, colors, count)
        for a, b, e, f in ((1, 18, 262, 272), (7, 18, 256, 263), (11, 18, 252, 257), (-29, -21, 250, 260), (-19, -12, 262, 268)):
            self.slab(PATCH, a, b, e, f, z)            # New sheets over old leaks.
            c.line(PATCH_SHADE, (a, e, z), (b, e, z))
        c.ink.fill(WHITE[2], (*c.point(4, 222, z), 2, 2))
        self.roofline(roof, z, WHITE[2], WHITE_SHADE)
        self.emit(c.flush_roof, z)
        self.stand((x0-1, near), (x1, near), _block_end, z)
        self.stand((x1, near), (21.2, far), _block_side, z, .93)
