"""生醫工程與環境科學館: the north wing of the S-shaped block it shares with 工科新館.

References:
- Google Street View, 2017, from the court at 24.78954 N, 120.99126 E (the
  north-east corner) and 24.78950 N, 120.99135 E (the porch), and from the road
  behind the car park at 24.78966 N, 120.99083 E (the north side).
- Visitors' photo spheres, 2026, at 24.78920 N, 120.99160 E and 24.78954 N,
  120.99076 E, and the campus map's own photograph (tour/spring43.jpg, 2009).
- The NLSC orthophoto (wmts.nlsc.gov.tw, PHOTO2, marked 2024) for the roof.

map.svg turns the campus so that real north faces the lower right and real east
faces the lower left, which leaves two sides in view:
- The court side, real east. Threes of small windows under long dark fanlights
  carry on from 工科新館, then come a stack of loggias and a tall blank slab with
  one column of narrow windows in its edge. Before it stands the porch: a tiled
  screen on two legs, with a red lattice in its opening and red door frames below.
- The car park side, real north. The slab's blank flank, a bay that is set back
  beside it, and seven storeys of wide windows with air conditioners on brackets.

The slab rises above the roof. An openwork frame, open to the court and in four
panes to the north, runs back from it around a roof yard. The round balconies of
the far west end and the south wall face away from the viewer and are left out.

The storeys, tiles and colours come from ess_annex_art, as both halves are one
building. Plan x runs west along the north side and d runs south into the
building, both in art pixels from the north-east corner.
"""
import pygame

from ..block_art import BlockBuilding, air_conditioner, same_outline
from .ess_annex_art import (BAND, BASE, BASE_LIGHT, COPING, DAMP, DECK, DECK_FLECKS, FLOORS, FRAME, GLASS, GUTTER, HEIGHT,
                            HOSE, LEAVES, PANES, PARAPET, RECESS, RED, RED_LIGHT, RIM_INSIDE, SHADOW, SIDE_LIGHT,
                            NORTH_LIGHT, SKY, STOREY, STRIPE, TILE, TILE_JOINT, TILE_LIGHT, TILE_SHADE, UNIT, UNIT_SEAM,
                            UNIT_SIDE, VOID, VOID_LIGHT, facade, lattice, palm, panes, shell, tiled)
from ..plan_canvas import tone


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (137.0, 0.3), (50.1, 71.4), (38.6, 57.4), (0.3, 91.3), (23.0, 118.0), (11.5, 127.5),
    (38.5, 161.0), (49.5, 152.5), (63.5, 168.5), (105.5, 137.5), (101.8, 132.6), (187.2, 62.2),
)
CORNER = OUTLINE[8]
NORTH = pygame.Vector2(OUTLINE[11])-OUTLINE[10]      # The direction of the north side.

# Heights in art pixels.
CROWN = HEIGHT+14                  # The slab and the openwork frame.
SCREEN = 29                        # The porch's front,
STEP_UP = 3                        # ... its higher right half
DECK_Z = 15                        # ... and the terrace behind it.

# Plan stations, read off the orthophoto and the street views.
SLAB_X, SLAB_D = 18, 27            # The slab above the roof,
YARD_X, YARD_D = 52.2, 50          # ... and the frame around the roof yard.
WALL = 2.6                         # The frame's thickness.
PORCH_D = 21.5, 64.7
SCREEN_X = -10.5                   # The screen's back.

LOUVRE = "#8d8779"
LOUVRE_DARK = "#5d594f"
MULLION = "#b9b4a4"
MESH = "#565a5e"
BRICK = "#a7665a"
BRICK_LIGHT = "#c08a7c"
BRICK_DARK = "#7c4a42"
SIGN = "#f4f3ee"
SIGN_INK = "#4a4c50"
YARD = "#80766b"
YARD_FLECKS = ("#8d8274", "#73695f", "#968a79", "#6b635b")
BOX = "#c9b79d"
BOX_SIDE = "#8f8371"
CLOTH = "#f1f1ee"

# Roof fittings on the orthophoto, as (x, d).
COOLERS = ((14, 80), (22, 80), (14, 87), (22, 87), (14, 94), (22, 94))
FANS = ((69, 47), (61, 47), (105, 26), (136, 17))
SOUTH_UNITS = (124, 117, 108, 83, 76, 61)
SHRUBS = (                         # (x, d, size) along the north foot, nearest first.
    (5, -4, 7), (11, -5, 9), (24, -6, 12), (30, -5, 9), (36, -7, 13), (44, -6, 11), (50, -7, 12),
    (60, -1, 11), (66, 0, 9), (81, 0, 10), (87, 1, 7), (112, 0, 10), (118, 1, 8), (148, 1, 8),
)


def bmes_props(shape, rings, mask):
    """Build 生醫工程與環境科學館; [] if its footprint has changed."""
    return _Wing(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _storeys():
    """Rows below the roof line at which the windows of each floor start."""
    return [PARAPET+floor*STOREY+1 for floor in range(FLOORS)]


def _threes(wall, x, y, rng, reach=0):
    """Three small windows between tiled fins; the fanlight may ``reach`` on."""
    wall.fill(RECESS, (x-reach, y, 8+reach, 2))
    for k in (2, 5):
        wall.fill(TILE_SHADE, (x+k, y, 1, 2))
    wall.fill(TILE_LIGHT, (x-reach, y+2, 8+reach, 1))
    for k in (0, 3, 6):
        panes(wall, x+k, y+3, 2, 4, rng)
    if rng.random() < .75:
        air_conditioner(wall, x+rng.choice((0, 3)), y+5)


def _single(wall, x, y, rng):
    """One window under a fanlight three times as wide."""
    wall.fill(RECESS, (x, y, 7, 2))
    wall.fill(TILE_LIGHT, (x, y+2, 7, 1))
    panes(wall, x+2, y+3, 3, 4, rng)
    if rng.random() < .5:
        air_conditioner(wall, x+1, y+5)


def _court_side(width, rng):
    """Threes and single windows, as far as the pier beside the loggias."""
    wall = shell(width, HEIGHT, rng)
    for y in _storeys():
        _threes(wall, 1, y, rng)
        _single(wall, 11, y, rng)
        _threes(wall, 22, y, rng, 2)
    wall.fill(HOSE, (20, 2, 1, 2*STOREY))            # A white pipe down from the roof.
    return wall


def _loggias(width, rng):
    """A pier and the stacked loggias, below the frame's opening to the court."""
    wall = shell(width, CROWN, rng)
    left, right = 4, width-2
    wall.fill((0, 0, 0, 0), (left, 3, right-left, CROWN-HEIGHT-4))
    wall.fill(FRAME, (left, CROWN-HEIGHT-3, right-left, 1))      # The yard's railing.
    wall.fill(TILE_SHADE, (right, 2, 1, CROWN-HEIGHT-2))
    for floor, y in enumerate(_storeys()):
        y += CROWN-HEIGHT-1
        wall.fill(TILE_LIGHT if floor < 5 else BASE_LIGHT, (left, y-1, right-left, STOREY))
        wall.fill(LOUVRE, (left, y, right-left, 3))
        wall.fill(LOUVRE_DARK, (left, y+1, right-left, 1))
        wall.fill(GLASS, (left, y+3, right-left, 3))
        for x in range(left, right-1, 3):
            wall.fill(rng.choice(PANES), (x, y+3, 2, 3))
            if rng.random() < .4:
                wall.fill(SKY, (x, y+3, 1, 2))
        wall.fill(MESH, (left, y+6, right-left, 2))
        for x in range(left+2, right, 3):
            wall.fill(MULLION, (x, y, 1, 8))
        wall.fill(MULLION, (left, y+6, right-left, 1))
        wall.fill(RECESS, (left, y, 1, 8))
    wall.fill(TILE_SHADE, (left-1, CROWN-HEIGHT, 1, HEIGHT-2*STOREY))
    return wall


def _slab_east(width, rng):
    """The blank slab, with narrow windows in a groove next to its edge."""
    wall = shell(width, CROWN, rng)
    wall.fill(BAND, (0, CROWN-HEIGHT-3, width, 1))
    groove = width-5
    for y in range(CROWN-HEIGHT-2, CROWN-1):
        wall.fill(tone(wall.get_at((groove, y)), .8), (groove, y, 3, 1))
    for y in _storeys():
        y += CROWN-HEIGHT
        wall.fill(GLASS, (groove, y, 3, 6))
        wall.fill(rng.choice(PANES), (groove+1, y+1, 2, 5))
    wall.fill(STRIPE, (0, CROWN-STOREY-2, groove, 3))
    wall.fill(TILE_LIGHT, (width-1, 1, 1, CROWN-2*STOREY-1))
    return wall


def _slab_north(width, rng):
    """The slab's blank flank, with one small window at the very top."""
    wall = shell(width, CROWN, rng)
    wall.fill(BAND, (0, CROWN-HEIGHT-3, width, 1))
    wall.fill(MULLION, (width-7, 4, 5, 5))
    wall.fill(GLASS, (width-6, 4, 3, 4))
    wall.fill(TILE_LIGHT, (0, 1, 1, CROWN-2*STOREY-1))
    return wall


def _bay(width, rng):
    """The bay set back beside the slab, under four panes of open frame."""
    wall = shell(width, CROWN, rng)
    crown = CROWN-HEIGHT
    middle = width//2
    for x0, x1 in ((4, middle-1), (middle+1, width-3)):
        for y, rows in ((2, 5), (8, crown-10)):
            wall.fill((0, 0, 0, 0), (x0, y, x1-x0, rows))
            wall.fill(TILE_SHADE, (x1, y, 1, rows))
    for y in _storeys():
        y += crown
        wall.fill(RECESS, (width-10, y, 5, 2))
        wall.fill(TILE_LIGHT, (width-10, y+2, 5, 1))
        panes(wall, width-10, y+3, 5, 5, rng)
    for y in range(1, CROWN-1):                      # The slab's shade falls on the bay.
        for x, amount in ((0, .74), (1, .82), (2, .9)):
            color = wall.get_at((x, y))
            if color.a:
                wall.set_at((x, y), (*tone(color, amount), 255))
    wall.fill(TILE_LIGHT, (width-3, crown, 1, HEIGHT-2*STOREY))      # A pier ends it.
    wall.fill(TILE_SHADE, (width-4, crown, 1, HEIGHT-1))
    return wall


def _north_side(width, rng):
    """Wide windows and slits, units on brackets, and pipes over the parapet."""
    at = lambda share: round(share*width)
    wides = [(at(.05), 10), (at(.26), 9), (at(.45), 11), (at(.65), 9), (at(.85), 10)]
    slits = [at(.2), at(.4), at(.6), at(.79)]
    wall = facade(width, rng, wides, slits)
    for y in _storeys()[:-1]:
        for x, w in wides:
            if rng.random() < .3:                    # A unit beside the window, on a bracket.
                air_conditioner(wall, x+w+1, y+4, 3)
                wall.fill(HOSE, (x+w+2, y+2, 1, 2))
    for share, rows in ((.24, 40), (.585, 62), (.97, 30)):
        wall.fill(HOSE, (at(share), 1, 1, rows))
        wall.fill(TILE_SHADE, (at(share)+1, 2, 1, rows-1))
    return wall


def _screen(width, rng):
    """The porch's front: a tiled frame, its red lattice, and the doors below."""
    wall = tiled(width, SCREEN, TILE, TILE_JOINT)
    left, right = 3, width-4
    beam = SCREEN-DECK_Z-1                           # The beam's upper edge.
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(GLASS, (left, 5, right-left, beam-5))  # The storey behind, in shade.
    wall.fill(tone(BASE, .8), (left, 5, right-left, 2))
    for x in range(left+1, right-1, 4):
        wall.fill(rng.choice(PANES), (x, 8, 3, beam-8))
        wall.fill(FRAME, (x+3, 7, 1, beam-7))
    lattice(wall, left+6, 3, 9, beam-3)
    wall.fill(TILE_SHADE, (left, beam+3, right-left, 1))
    ground = beam+4
    wall.fill(VOID, (left, ground, right-left, SCREEN-ground))
    wall.fill(VOID_LIGHT, (left, ground+3, right-left, SCREEN-ground-4))
    for x in range(left+2, right, 5):                # Red doors behind the legs.
        wall.fill(SKY, (x+1, ground+4, 2, 2))
        wall.fill(RED, (x, ground, 1, SCREEN-ground-1))
    wall.fill(RED, (left, ground+2, right-left, 1))
    wall.fill(BRICK_DARK, (left, SCREEN-1, right-left, 1))
    wall.fill(TILE_LIGHT, (0, 1, 1, SCREEN-1))
    wall.fill(TILE_SHADE, (right, 5, 1, SCREEN-5))
    wall.fill(SIGN, (right+1, ground+1, 2, 8))       # The upright name board.
    for row in range(ground+2, ground+9, 2):
        wall.fill(SIGN_INK, (right+1, row, 1, 1))
    return wall


def _under_beam(width, rng):
    """The way in from the north: red frames in the shade of the beam."""
    wall = tiled(width, DECK_Z, TILE, TILE_JOINT)
    wall.fill(COPING, (0, 0, width, 1))
    wall.fill(TILE_SHADE, (0, 3, width, 1))
    wall.fill(VOID, (0, 4, width, DECK_Z-4))
    wall.fill(VOID_LIGHT, (1, 6, width-2, DECK_Z-6))
    for x in (0, width//2, width-2):
        wall.fill(RED, (x, 4, 1, DECK_Z-4))
    wall.fill(RED_LIGHT, (0, 6, width-1, 1))
    wall.fill(SKY, (1, 7, 1, 3))
    wall.fill(BASE, (width-1, 4, 1, DECK_Z-4))
    return wall


def _bare(height):
    """Plain tile for the inner faces of the roof yard."""
    def wall(width, rng):
        face = tiled(width, height, TILE, TILE_JOINT)
        face.fill(COPING, (0, 0, width, 1))
        face.fill(TILE_SHADE, (0, height-1, width, 1))
        return face
    return wall


# -- The building -----------------------------------------------------------

class _Wing(BlockBuilding):
    def __init__(self, shape, mask):
        super().__init__(shape, mask, CORNER, CORNER+NORTH, 102, CROWN+20)
        whole = self.share(
            porch=((-20, 20.6), (-.8, 20.6), (.4, 65), (-20, 65)),
            slab=((-9, -9), (SLAB_X, -9), (SLAB_X, SLAB_D), (-9, SLAB_D)),
            crown=((-9, -9), (YARD_X, -9), (YARD_X, YARD_D), (-9, YARD_D)),
            main=())
        # The crown is a thin wall around the yard, which lies at roof level.
        yard = self.zone((WALL, SLAB_D), (SLAB_X, SLAB_D), (SLAB_X, WALL-1.4), (YARD_X-WALL, WALL-2.6),
                         (YARD_X-WALL, YARD_D-WALL), (WALL, YARD_D-WALL)).overlap_mask(whole["crown"], (0, 0))
        whole["crown"].erase(yard, (0, 0))
        screen = self.zone((-20, 10), (SCREEN_X, 10), (SCREEN_X, 70), (-20, 70)).overlap_mask(whole["porch"], (0, 0))
        whole["porch"].erase(screen, (0, 0))
        self.roofs = {**whole, "yard": yard, "screen": screen}

    def heights(self):
        tops = {"porch": DECK_Z, "screen": SCREEN, "slab": CROWN, "crown": CROWN, "yard": HEIGHT, "main": HEIGHT}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def corner_at(self, index):
        return self.plan(OUTLINE[index])

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.shrubs()
        self.porch()
        self.slab_block()
        self.frame()
        self.yard()
        self.main_roof()
        self.walls()
        self.seal(self.heights(), TILE)
        return self.canvas.props

    # -- The ground

    def shrubs(self):
        for x, d, size in SHRUBS:
            self.shrub(x, d, size, 0, LEAVES)
            self.emit(self.canvas.flush_object, x, d)

    # -- The porch

    def porch(self):
        c = self.canvas
        near, far = PORCH_D
        left, right = self.corner_at(5), self.corner_at(6)
        # Palms and greenery in a brick bed before the screen.
        bed = left[0]-4
        c.face(BRICK_DARK, (bed, far-6, 0), (bed, near+9, 0), (bed, near+9, 2), (bed, far-6, 2))
        c.face(LEAVES[2], (bed, far-6, 2), (bed, near+9, 2), (left[0], near+9, 2), (left[0], far-6, 2))
        for k, d in enumerate((far-10, far-19, near+13)):
            self.shrub(bed+2, d, 6, 2, LEAVES)
            palm(c, self.rng, bed+2, d, 2, 9+k % 2)
        self.emit(c.flush_wall, (bed, far-6), (bed, near+9))
        for k in range(3):                           # Brick steps up from the north.
            self.slab(BRICK_LIGHT if k else BRICK, left[0], -1, near-7+2.3*k, near, k)
            c.line(BRICK_DARK, (left[0], near-7+2.3*k, k-1), (-1, near-7+2.3*k, k-1))
        self.emit(c.flush_wall, (left[0], near-4), (-1, near-4))

        middle = (near+far)/2-1
        self.box(right[0], SCREEN_X, near, middle, SCREEN, STEP_UP, COPING, TILE_JOINT)
        self.emit(c.flush_wall, (right[0], near), (SCREEN_X, near))
        c.stamp(self.roofs["screen"], SCREEN, COPING)
        self.emit(c.flush_roof, SCREEN)
        self.stand((left[0], left[1]+2), right, _screen, SCREEN, SIDE_LIGHT+.02)
        end = SCREEN_X, near
        self.stand(right, end, self.leg, SCREEN, NORTH_LIGHT)

        self.shrub(-5, near+5, 7, DECK_Z, LEAVES)
        self.shrub(-6, near+12, 5, DECK_Z, LEAVES)
        self.emit(c.flush_wall, (-10, near+5), (-1, near+5))
        self.deck(self.roofs["porch"], DECK_Z, DECK, DECK_FLECKS, 12)
        c.clip(self.roofs["porch"], DECK_Z)
        c.line(COPING, (SCREEN_X, near+.5, DECK_Z), (-2.5, near+.5, DECK_Z), 2)
        self.emit(c.flush_roof, DECK_Z)
        self.stand(end, self.corner_at(7), _under_beam, DECK_Z, NORTH_LIGHT)

    @staticmethod
    def leg(width, rng):
        wall = tiled(width, SCREEN, TILE, TILE_JOINT)
        wall.fill(COPING, (0, 0, width, 1))
        return wall

    # -- Above the roof

    def slab_block(self):
        c, roof, z = self.canvas, self.roofs["slab"], CROWN
        self.deck(roof, z, DECK, DECK_FLECKS, 12)
        self.box(9, 13, 18, 22, z, 2, BOX, BOX_SIDE)
        self.roofline(roof, z, COPING, RIM_INSIDE)
        self.emit(c.flush_roof, z)
        self.stand((0, SLAB_D), (0, 0), _slab_east, z, SIDE_LIGHT)
        self.stand((0, 0), self.north_foot(SLAB_X), _slab_north, z, NORTH_LIGHT)

    def north_foot(self, x):
        """The traced north wall before its step leans out a little."""
        far = self.corner_at(9)
        return x, far[1]*x/far[0]

    def frame(self):
        c = self.canvas
        c.stamp(self.roofs["crown"], CROWN, COPING)
        self.emit(c.flush_roof, CROWN)
        self.stand((0, YARD_D), (0, SLAB_D), _loggias, CROWN, SIDE_LIGHT)
        self.stand(self.north_foot(SLAB_X), self.corner_at(9), _bay, CROWN, NORTH_LIGHT-.03)

    def yard(self):
        """The stained yard inside the frame, with its sheds and inner walls."""
        c, z, rise = self.canvas, HEIGHT, CROWN-HEIGHT
        self.box(SLAB_X+1, SLAB_X+9, 11, 27, z, 7, DECK, tone(TILE, .8), SHADOW)
        self.box(SLAB_X+13, SLAB_X+20, 6, 14, z, 5, BOX, BOX_SIDE, SHADOW)
        self.box(6, 27, 31, 35, z, 2, CLOTH, UNIT_SIDE, SHADOW)
        self.deck_under(self.roofs["yard"], z, YARD, YARD_FLECKS)
        self.emit(c.flush_roof, z)
        back, side = YARD_D-WALL, YARD_X-WALL
        self.stand((WALL, back), (side, back), _bare(rise), CROWN, .8, HEIGHT)
        self.stand((side, back), (side, 0), _bare(rise), CROWN, .72, HEIGHT)
        self.stand((SLAB_X, SLAB_D), (SLAB_X, 0), _bare(rise), CROWN, .72, HEIGHT)

    def deck_under(self, roof, z, color, flecks):
        """Lay a floor below what is already painted on it."""
        ink = self.canvas.ink
        fittings = ink.copy()
        ink.fill(0)
        self.deck(roof, z, color, flecks, 8)
        ink.blit(fittings, (0, 0))

    # -- The main roof

    def main_roof(self):
        c, roof, z, rng = self.canvas, self.roofs["main"], HEIGHT, self.rng
        self.deck(roof, z, DECK, DECK_FLECKS, 14)
        for x, d, size, count in ((78, 14, 9, 60), (98, 18, 9, 45), (66, 30, 7, 40), (120, 12, 6, 24), (74, 60, 9, 30)):
            self.blotch(x, d, z, size, (DAMP, tone(DECK, 1.12), tone(DECK, 1.2)), count)
        for a, b in (((138, 80), (140, 38)), ((140, 38), (122, 38)), ((115, 34), (56, 36)), ((115, 36), (56, 38))):
            c.line(RIM_INSIDE, (*a, z), (*b, z))
        c.line(SHADOW, (115, 38, z), (56, 40, z))
        c.line(GUTTER, (3, YARD_D+4, z), (YARD_X, YARD_D+4, z))
        c.line(GUTTER, (4, YARD_D+4, z), (4, 101, z))
        self.slab(tone(DECK, .8), 55, 60, 8, 48, z)          # Pipes along the yard's wall.
        for x in (56, 58):
            c.line(UNIT_SIDE, (x, 10, z), (x, 48, z))
        self.roofline(roof, z, COPING, RIM_INSIDE, self.other_half(),
                      self.roofs["crown"], self.roofs["yard"], self.roofs["slab"])
        self.fittings()
        self.emit(c.flush_roof, z)

    def other_half(self):
        """The corner of 工科新館, whose roof runs on without a parapet of ours."""
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        near, far = OUTLINE[3], OUTLINE[2]
        pygame.draw.polygon(image, "white", [near, far, (far[0]-20, far[1]-24), (near[0], near[1]-40)])
        return pygame.mask.from_surface(image)

    def fittings(self):
        """Coolers, fans and sheds, the far ones first."""
        c, z = self.canvas, HEIGHT
        items = [(self.cooler, x, d) for x, d in COOLERS]
        items += [(self.fan, x, d) for x, d in FANS]
        items += [(self.outdoor_unit, x, 77) for x in SOUTH_UNITS]
        items += [(self.outdoor_unit, x, 7) for x in (84, 90)]
        items.append((self.tank_shed, 117, 30))
        for draw, x, d in sorted(items, key=lambda item: c.at(*item[1:]).y):
            draw(x, d, z)

    def cooler(self, x, d, z):
        self.box(x, x+6, d, d+5, z, 4, UNIT, UNIT_SIDE, SHADOW)
        c = self.canvas
        c.line(UNIT_SEAM, (x+3, d, z+4), (x+3, d+5, z+4))

    def outdoor_unit(self, x, d, z):
        self.box(x, x+5, d, d+3, z, 3, UNIT, UNIT_SIDE, SHADOW)

    def tank_shed(self, x, d, z):
        """A white cover at the end of the long pipe."""
        self.box(x-3, x+4, d-2, d+10, z, 5, CLOTH, UNIT_SIDE, SHADOW)

    def fan(self, x, d, z):
        """A round ventilator on a short neck."""
        ink = self.canvas.ink
        u, v = self.canvas.point(x, d, z)
        pygame.draw.ellipse(ink, SHADOW, (u-2, v-2, 8, 4))
        ink.fill(UNIT_SEAM, (u-1, v-4, 3, 4))
        pygame.draw.ellipse(ink, UNIT_SIDE, (u-3, v-7, 7, 5))
        pygame.draw.ellipse(ink, UNIT, (u-3, v-8, 7, 4))
        ink.fill(UNIT_SEAM, (u, v-6, 1, 1))

    # -- The walls below the main roof

    def walls(self):
        self.stand(self.corner_at(3), (0, YARD_D), _court_side, HEIGHT, SIDE_LIGHT)
        end = self.corner_at(11)                     # A column more, up to the outline's edge.
        self.stand(self.corner_at(10), (end[0]+1.3, end[1]), _north_side, HEIGHT, NORTH_LIGHT)
