"""國立清華大學寄梅亭（湖心亭）, the hexagonal pavilion on the 成功湖 islet.

References:
- attractions.site.nthu.edu.tw 186999 (six photographs, some dated 2011-2012):
  six concrete columns cast like cracked bark and painted lavender, a deep
  brown-red eave slab over a ring beam with a white strip between them, plank
  benches on painted blocks along the four side bays, a round terrazzo table
  with drum stools, crazy paving, boulders, a black and gold name board, a blue
  water-safety sign, and an old bougainvillea whose pale trunk climbs one corner
  and covers the roof. A rubble bank drops to a white rail at the water.
- NLSC aerials (PHOTO2 and 2015-2021): the islet is about as wide as the traced
  circle, 克恭橋 lands on its edge, and tree crowns ring a low brown roof.

The traced circle is therefore drawn as the whole islet, with the pavilion
standing on it. Three things are changed for the overhead view:
- One of the two bays without benches really faces the bridge and the other the
  open lake. The pavilion is turned about 20 degrees so that the lake bay faces
  the player squarely, and the table stands a little nearer to that bay.
- The real 寄梅亭 board hangs on the lake-side beam and faces inward; here it is
  turned outward so that it can be read.
- The trees are fewer and lower than the real ones, which would hide everything.
Vines cover the roof in every available picture, so its surface is stylised.

Plan x runs to the right and d runs up the screen, both in art pixels from the
centre of the islet; z rises from the water-side edge of the traced circle.
"""
import math
from random import Random

import pygame

from ..art_types import Prop, seed_for
from ..plan_canvas import PlanCanvas, inset, tone
from ..vegetation_art import tree_prop


RADIUS = 51                      # The traced circle, in art pixels.
BANK = 4                         # Height of the paving above the water's edge.
CENTER = pygame.Vector2(3, -6)   # The bridge path runs in between the far columns.
TABLE = CENTER+pygame.Vector2(0, -9)
POSTS = 27                       # Plan radius of the column ring.
BEAM = 29                        # Plan radius of the ring beam.
EAVE = 31                        # Plan radius of the roof slab.
BEAM_Z = BANK+30                 # Underside of the ring beam.
EAVE_Z = BEAM_Z+6                # Underside of the roof slab.
ROOF_Z = EAVE_Z+5                # Top of the slab's edge.
APEX_Z = ROOF_Z+9
HEADROOM = 96

COLUMN = "#b9add9"
COLUMN_LIGHT = "#d8cfef"
COLUMN_SHADE = "#8579ab"
COLUMN_CRACK = "#5f5480"
EAVE_RED = "#8d4a3f"
EAVE_LIGHT = "#a9614f"
EAVE_STAIN = "#61342f"
BEAM_RED = "#733a33"
SOFFIT = "#efece2"
SOFFIT_SHADE = "#3c2b2c"
ROOF = "#8f7466"
VINE = ("#a08c78", "#6f5f55", "#b7a68f")
BOARD = "#17191f"
GOLD = "#e3bf5c"
PLANK = "#a8957c"
PLANK_EDGE = "#6f6152"
MARBLE = "#ecebe4"
MARBLE_SHADE = "#b5b4ad"
STONE = "#c9c8c1"
STONE_SHADE = "#8f8f8a"
SLATE = ("#9b9e9a", "#8f938f", "#a7a9a3", "#969590")
JOINT = "#6d706c"
RUBBLE = ("#8c877c", "#a29c8f", "#77736a", "#b1ab9d")
RUBBLE_JOINT = "#55534d"
SOIL = "#8a7758"
RAIL = "#e6e3d8"
RAIL_POST = "#55483e"
SIGN = "#263a86"
TRUNK = "#c3bbae"
TRUNK_SHADE = "#8b8276"
FLOWER = ("#d9529b", "#ef86bd")
# Shade, body, light, sunlit tips.
BOUGAINVILLEA = ("#4f7a35", "#79a544", "#9cc255", "#bfd873")
SHRUB = ("#35603a", "#4d8043", "#719f50", "#97bd63")


def jimei_pavilion_props(shape, rings, mask):
    """Draw the islet on its traced circle; [] for any other outline."""
    if len(rings) != 1 or len(rings[0]) < 12:
        return []
    ring = rings[0]
    center = pygame.Vector2(min(p.x for p in ring)+max(p.x for p in ring),
                            min(p.y for p in ring)+max(p.y for p in ring))/2
    if any(abs(p.distance_to(center)-RADIUS) > 3 for p in ring):
        return []
    return _Islet(shape, center, mask).build()


def hexagon(radius):
    """Corners from the far right, clockwise: side 2 faces the lake, side 5 the bridge."""
    return [CENTER+pygame.Vector2(0, radius).rotate(30-60*k) for k in range(1, 7)]


def _stones(width, height, size, colors, joint, rng):
    """Irregular fitted stones: every pixel joins the nearest jittered seed."""
    seeds = {(i, j): ((i+rng.uniform(.1, .9))*size, (j+rng.uniform(.1, .9))*size, rng.choice(colors))
             for i in range(-1, width//size+2) for j in range(-1, height//size+2)}
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(height):
        for x in range(width):
            near = sorted((math.hypot(sx-x, sy-y), color) for i in (-1, 0, 1) for j in (-1, 0, 1)
                          for sx, sy, color in (seeds[x//size+i, y//size+j],))
            image.set_at((x, y), pygame.Color(joint if near[1][0]-near[0][0] < .9 else near[0][1]))
    return image


class _Islet:
    def __init__(self, shape, center, mask):
        self.rng = Random(seed_for((shape.id, "jimei-pavilion")))
        right, up = pygame.Vector2(RADIUS, 0), pygame.Vector2(0, -RADIUS)
        self.canvas = PlanCanvas(shape, (center, center+right, center+right+up, center+up), headroom=HEADROOM)
        self.mask = mask
        self.top = shape.bounds.top

    def build(self):
        self.planting()
        self.furniture()
        self.roof()
        self.climber()
        self.ground()
        return self.canvas.props

    # -- Ground

    def ground(self):
        """The bank, rail and paving: flat, so they never hide or fade."""
        c, rng = self.canvas, self.rng
        size = self.mask.get_size()
        paved = inset(self.mask, BANK)
        bank = _stones(*size, 5, RUBBLE, RUBBLE_JOINT, rng)
        floor = _stones(*size, 8, SLATE, JOINT, rng)
        c.ink.blit(self.mask.to_surface(setsurface=bank, unsetcolor=(0, 0, 0, 0)), c.offset)
        damp = self.mask.copy()
        damp.erase(self.mask, (0, -2))
        c.stamp(damp, 0, "#4c4f49")
        c.ink.blit(paved.to_surface(setsurface=floor, unsetcolor=(0, 0, 0, 0)),
                   c.offset-pygame.Vector2(0, BANK))
        lip = paved.copy()
        lip.erase(paved, (0, -1))
        c.stamp(lip, BANK, "#c2c0b5")
        for x, d, w, h in ((-37, 14, 17, 19), (-15, 36, 20, 9), (38, 4, 12, 20), (34, -23, 13, 8),
                           (-33, -26, 14, 9), (-5, -43, 18, 5)):
            u, v = c.point(x, d, BANK)
            for _ in range(w*h):
                a, b = rng.gauss(0, w/4), rng.gauss(0, h/4)
                if math.hypot(x+a, d-b) < RADIUS-BANK-2 and abs(a) < w/2 and abs(b) < h/2:
                    c.ink.fill(rng.choice((SOIL, SOIL, SHRUB[1], SHRUB[2])),
                               (round(u+a), round(v+b), rng.randint(1, 3), 1))
        # The slab's shade falls on the paving, a little to the lower right.
        shade = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        shade.fill("white")
        pygame.draw.polygon(shade, (168, 168, 184), [c.point(p.x+3, p.y-3, BANK) for p in hexagon(EAVE-1)])
        c.ink.blit(shade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.rail()
        box = c.ink.get_bounding_rect()
        c.props.append(Prop(c.ink.subsurface(box).copy(), box.move(round(c.world.x), round(c.world.y)),
                            self.top-8, "ground"))
        c.ink.fill(0, box)

    def rail(self):
        """White logs between dark posts, on the bank just above the water."""
        c = self.canvas
        stations = [c.point(math.cos(a)*(RADIUS-1), math.sin(a)*(RADIUS-1), 3)
                    for a in (math.radians(172+k*12.25) for k in range(17))]
        pygame.draw.lines(c.ink, tone(RAIL, .72), False, [(x, y+1) for x, y in stations])
        pygame.draw.lines(c.ink, RAIL, False, stations)
        for x, y in stations:
            c.ink.fill(RAIL_POST, (x, y-1, 2, 4))

    # -- Plants and stones

    def tree(self, x, d, size, variant, kind="樹木"):
        """A tree without its soft ground shadow, which would fade with it."""
        c = self.canvas
        tree = tree_prop(0, 0, kind, variant, size)
        pygame.mask.from_surface(tree.image, 250).to_surface(
            c.ink, setsurface=tree.image, unsetcolor=None, dest=tree.rect.move(c.point(x, d, BANK)))
        c.flush_object(x, d)

    def leaves(self, u, v, w, h, colors, flowers=0, clumps=None):
        """A loose mass of small clumps, lit from the upper left."""
        ink, rng = self.canvas.ink, self.rng
        spots = [(rng.gauss(0, w/5), rng.gauss(0, h/5)) for _ in range(clumps or w*h//22+3)]
        spots = [(max(-w/2+2, min(w/2-2, a)), max(-h/2+1, min(h/2-1, b))) for a, b in spots]
        for a, b in spots:
            pygame.draw.ellipse(ink, colors[0], (round(u+a)-3, round(v+b)-1, 6, 4))
        for a, b in spots:
            pygame.draw.ellipse(ink, colors[1], (round(u+a)-3, round(v+b)-2, 5, 4))
        for a, b in spots:
            ink.fill(colors[2], (round(u+a)-2, round(v+b)-2, 2, 1))
            if rng.random() < .5:
                ink.fill(colors[3], (round(u+a)-1, round(v+b)-2, 1, 1))
        for _ in range(flowers):
            a, b = rng.choice(spots)
            ink.fill(rng.choice(FLOWER), (round(u+a+rng.uniform(-3, 2)), round(v+b-rng.uniform(0, 2)),
                                          rng.randint(1, 2), 1))

    def planting(self):
        c = self.canvas
        self.tree(-14, 38, 17, 3, "樹木")
        self.tree(-41, 13, 19, 7, "樹木")
        self.tree(43, 1, 17, 12, "樹木")
        for x, d, w, h in ((-28, 31, 13, 8), (44, 14, 10, 7), (-44, -9, 11, 8), (43, -17, 11, 8),
                           (-35, -29, 13, 8), (36, -30, 9, 7), (-14, -46, 15, 6), (12, -47, 11, 5)):
            u, v = c.point(x, d, BANK)
            self.leaves(u, v-h//2, w, h, SHRUB)
            c.flush_object(x, d)
        for x, d, w, h in ((-34, -21, 9, 6), (-27, -29, 6, 4), (40, -7, 6, 5)):
            u, v = c.point(x, d, BANK)
            pygame.draw.ellipse(c.ink, "#5c5e5b", (u-w//2, v-h, w, h))
            pygame.draw.ellipse(c.ink, "#83857f", (u-w//2, v-h, w-1, h-2))
            c.ink.fill("#a3a49c", (u-w//4, v-h+1, w//3, 1))
            c.flush_object(x, d)
        self.sign(27, -37)

    def sign(self, x, d):
        """The blue 水深危險 board on two steel posts."""
        c = self.canvas
        u, v = c.point(x, d, BANK)
        for side in (0, 8):
            c.ink.fill("#474d4b", (u+side, v-14, 1, 15))
        c.ink.fill("#d5dae6", (u-1, v-15, 11, 9))
        c.ink.fill(SIGN, (u, v-14, 9, 7))
        for row, marks in ((-13, (1, 2, 4, 6, 7)), (-11, (1, 3, 4, 6, 7)), (-9, (3, 5))):
            for k in marks:
                c.ink.fill("#eef1f7", (u+k, v+row, 1, 1))
        c.flush_object(x, d)

    # -- Pavilion

    def furniture(self):
        """Columns, benches, table and stools, each sorted at its own foot."""
        c, rng = self.canvas, self.rng
        ring = hexagon(POSTS)
        for k in (0, 1, 3, 4):          # The bays beside the two open ones.
            self.bench(ring[k], ring[k+1])
        for angle in range(18, 378, 72):
            p = TABLE+pygame.Vector2(13, 0).rotate(angle)
            u, v = c.point(p.x, p.y, BANK)
            c.ink.fill(STONE_SHADE, (u-2, v-5, 5, 6))
            c.ink.fill(STONE, (u-2, v-5, 3, 6))
            c.ink.fill(MARBLE, (u-2, v-6, 5, 2))
            c.ink.fill(STONE_SHADE, (u-1, v+1, 3, 1))
            c.ink.fill("#5d5d59", (u, v-2, 1, 1))
            c.flush_object(p.x, p.y)
        u, v = c.point(*TABLE, BANK)
        pygame.draw.ellipse(c.ink, "#6d6f6c", (u-4, v-1, 9, 4))
        c.ink.fill(MARBLE_SHADE, (u-1, v-4, 3, 6))
        c.ink.fill(MARBLE, (u-1, v-4, 1, 6))
        pygame.draw.ellipse(c.ink, MARBLE_SHADE, (u-8, v-9, 17, 9))
        pygame.draw.ellipse(c.ink, MARBLE, (u-8, v-10, 17, 8))
        c.flush_object(*TABLE)
        for p in ring:
            u, v = c.point(p.x, p.y, BANK)
            top = v-(EAVE_Z-BANK)
            c.ink.fill(COLUMN, (u-2, top, 5, v-top+1))
            c.ink.fill(COLUMN_LIGHT, (u-2, top, 2, v-top+1))
            c.ink.fill(COLUMN_SHADE, (u+2, top, 1, v-top+1))
            c.ink.fill(COLUMN_SHADE, (u-1, v+1, 3, 1))
            for y in range(top+1, v, 3):        # Cast bark, cracked in short runs.
                x = rng.randint(-2, 1)
                c.ink.fill(COLUMN_CRACK, (u+x, y, rng.randint(1, 2), 1))
                c.ink.fill(COLUMN_SHADE, (u+max(-2, min(2, x+rng.choice((-1, 1)))), y+1, 1, 2))
            c.flush_object(p.x, p.y)

    def bench(self, a, b):
        c = self.canvas
        for t in (.3, .7):
            u, v = c.point(*a.lerp(b, t), BANK)
            c.ink.fill(COLUMN_SHADE, (u-1, v-4, 4, 5))
            c.ink.fill(COLUMN_LIGHT, (u-1, v-4, 2, 5))
        inner = (CENTER-(a+b)/2).normalize()*2
        for z, color in ((BANK+4, PLANK_EDGE), (BANK+5, PLANK)):
            c.face(color, (*(a-inner), z), (*(b-inner), z), (*(b+inner), z), (*(a+inner), z))
        c.flush_object(*(a+b)/2)

    def band(self, radius, low, high, color, light):
        """The near sides of a level hexagonal slab edge."""
        ring = hexagon(radius)
        for k, a in enumerate(ring):
            b = ring[(k+1) % 6]
            out = ((a+b)/2-CENTER).normalize()
            if out.y < 0:
                self.canvas.face(light if out.x < 0 else color,
                                 (*a, low), (*b, low), (*b, high), (*a, high))

    def roof(self):
        c, rng = self.canvas, self.rng
        outer = hexagon(EAVE)
        c.face(SOFFIT_SHADE, *((*p, BEAM_Z+1) for p in hexagon(BEAM)))
        c.face(tone(EAVE_STAIN, .8), *((*p, EAVE_Z) for p in outer))
        self.band(BEAM, BEAM_Z, BEAM_Z+2, tone(BEAM_RED, .85), BEAM_RED)
        self.band(BEAM, BEAM_Z+3, BEAM_Z+4, tone(SOFFIT, .85), SOFFIT)
        self.band(EAVE, EAVE_Z, ROOF_Z, EAVE_RED, EAVE_LIGHT)
        apex = (*CENTER, APEX_Z)
        for k, a in enumerate(outer):
            b = outer[(k+1) % 6]
            out = ((a+b)/2-CENTER).normalize()
            c.face(tone(ROOF, 1.02-.13*out.x+.08*out.y), (*a, ROOF_Z), (*b, ROOF_Z), apex)
        # Bare stems and dry leaves lie across the slab; rain stains its edge.
        plane = pygame.Surface(c.ink.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(plane, "white", [c.point(*p, ROOF_Z) for p in hexagon(EAVE-1)])
        cover = pygame.mask.from_surface(plane)
        for _ in range(330):
            p = CENTER+pygame.Vector2(rng.uniform(0, EAVE), 0).rotate(rng.uniform(0, 360))
            u, v = c.point(*p, ROOF_Z+3)
            dx, dy = rng.choice(((1, 0), (1, 1), (1, -1), (2, 1)))
            color = rng.choice(VINE)
            for step in range(rng.randint(2, 5)):
                spot = u+dx*step, v+dy*step
                if cover.get_rect().collidepoint(spot) and cover.get_at(spot):
                    c.ink.fill(color, (*spot, 1, 1))
        for a in outer:
            c.line(tone(EAVE_LIGHT, .9), (*a, ROOF_Z), apex)
        for a, b in zip(outer, outer[1:]+outer[:1]):
            c.line(EAVE_STAIN if (a+b).y/2 < CENTER.y else EAVE_LIGHT, (*a, ROOF_Z), (*b, ROOF_Z))
        for _ in range(26):
            k = rng.choice((1, 2, 3))
            x, d = outer[k].lerp(outer[(k+1) % 6], rng.uniform(.04, .96))
            if ((outer[k]+outer[(k+1) % 6])/2-CENTER).y < 0:
                c.ink.fill(EAVE_STAIN, (*c.point(x, d, ROOF_Z), 1, rng.randint(1, 3)))
        self.board()
        front = min(p.y for p in hexagon(POSTS))-.2
        c.flush_object(CENTER.x, front, "building-roof")

    def board(self):
        """寄梅亭 in gold on black, sheared along the lake-side beam."""
        c = self.canvas
        b, a = hexagon(BEAM)[2:4]
        sheet = pygame.Surface((17, 7), pygame.SRCALPHA)
        sheet.fill(BOARD)
        glyphs = ("010 111 101 111 010".split(), "101 111 101 111 101".split(), "010 111 010 111 110".split())
        for index, rows in enumerate(glyphs):      # Read from right to left.
            for y, row in enumerate(rows):
                for x, bit in enumerate(row):
                    if bit == "1":
                        sheet.set_at((12-index*5+x, y+1), pygame.Color(GOLD))
        middle, along = (a+b)/2, (b-a).normalize()
        c.sheet(sheet, tuple(middle-along*9), tuple(middle+along*9), BEAM_Z+4)

    def climber(self):
        """The bougainvillea: a pale bent trunk and its crown over two eaves."""
        c = self.canvas
        root = pygame.Vector2(41, -17)
        corner = c.point(*hexagon(EAVE)[1], ROOF_Z)
        u, v = c.point(*root, BANK)
        path = [(u, v), (u+1, v-5), (u+6, v-10), (u+5, v-24), (u+1, v-38), (u-5, v-48), corner]
        pygame.draw.lines(c.ink, TRUNK_SHADE, False, [(x+1, y) for x, y in path], 3)
        pygame.draw.lines(c.ink, TRUNK, False, path, 2)
        pygame.draw.lines(c.ink, TRUNK, False, [path[3], (u+9, v-38), (u+5, v-50)])
        c.flush_object(*root)
        self.leaves(corner[0]+2, corner[1]-1, 36, 22, BOUGAINVILLEA, flowers=38)
        for corner, dx, dy, w, h, flowers in ((4, 11, 4, 30, 18, 5), (5, 11, 8, 26, 13, 8), (0, -4, 11, 26, 15, 9)):
            u, v = c.point(*hexagon(EAVE)[corner], ROOF_Z)
            self.leaves(u+dx, v+dy, w, h, BOUGAINVILLEA, flowers=flowers)
        c.flush_object(CENTER.x, min(p.y for p in hexagon(POSTS))-.4, "building-roof")
