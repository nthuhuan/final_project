"""國立清華大學電工房, the single-storey electricians' workshop by the food court.

References (Google Maps, looked up as 「清大電工房」):
- Street View 2017-08 from the lane east and north-east of the building: taupe
  stucco walls with one horizontal joint, a deep weathered concrete fascia
  with two grooves, the purple double door, green-curtained dark windows,
  window air conditioners, the red box and lamp arm on the north-east corner,
  planter shrubs with a red ti plant, and the pale green steel carport with
  silver posts, a tarpaulin-covered car and potted plants.
- Photosphere 2026-03 from the south-east corner: black rain streaks on the
  fascia, the bundle of silver ducts, the braced cable mast, the wire cage
  around a white unit at the south parapet, and the annex workshop with a
  concrete-block parapet, blue-grey sheet door and cluttered bench.
- Satellite view: pale metal carport roof along the north side, dark main roof
  with a hatch, a white-topped upstand wall and two white roofs to the west.

map.svg turns the campus so that the real east wall faces the lower left and
the real north side faces the lower right. Plan x runs north along the lane
wall, d runs west into the building.
"""
from random import Random

import pygame

from .art_types import seed_for
from .plan_canvas import PlanCanvas, inset, rim, shade, tone


HEIGHT = 25   # Top of the concrete fascia, in native art pixels.
FASCIA = 8
WALL = HEIGHT-FASCIA
SHED = 22     # The carport roof stops just below the fascia.
EAVE = 2      # Walls sit back under the fascia, inside the traced outline.

# The traced outline from building_art._rings: south-east corner, then north
# along the lane, round the carport and back along the west side.
OUTLINE = ((0, 93.8), (60.5, 144.5), (70.8, 133.2), (88.8, 148.2), (128.2, 105),
           (124, 101.8), (145.2, 76.2), (51.5, 1.2), (30.2, 23.5), (47.2, 37.8))

STUCCO = "#b9ab97"
STUCCO_LOW = "#aba499"
STUCCO_LIGHT = "#cabda8"
JOINT = "#8f8577"
PLINTH = "#8b867b"
CONCRETE = "#aaa89f"
CONCRETE_LIGHT = "#cfccc0"
FRAME = "#2b2d2e"
CURTAIN = "#7f9459"
CURTAIN_LIGHT = "#a5b878"
PURPLE = "#5f2f75"
PURPLE_LIGHT = "#804a98"
DUCT = "#e6e8e3"
DUCT_SHADE = "#a9afae"
TEAL = "#2f8b84"
SHEET_DOOR = "#6f8790"
STEEL = "#dfe4df"
STEEL_SHADE = "#7e8985"
GREEN_STEEL = "#62826f"
SHED_ROOF = "#b9c3ab"
SHED_LIGHT = "#d2d8c1"
SHED_SEAM = "#97a58d"
TARP = "#3d7cb0"
TARP_LIGHT = "#74aed2"
ROOF = "#8c897e"
ROOF_LOW = "#77756b"
COPING = "#c6c3b6"
CURB = "#e9e7dc"
RED_BOX = "#93382f"
TI_PLANT = "#b04a45"


def electric_shop_props(shape, rings, mask):
    """Build the workshop on its traced outline; [] for any other outline."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    ring = [min(rings[0], key=lambda p, c=corner: p.distance_to(c)) for corner in OUTLINE]
    if any(p.distance_to(c) > 2.5 for p, c in zip(ring, OUTLINE)):
        return []
    return _Workshop(shape, ring, mask).build()


def _fascia(width, rng, dirt):
    """Grooved exposed-concrete fascia; ``dirt`` gives streaks from 0 to 1."""
    image = pygame.Surface((width, FASCIA), pygame.SRCALPHA)
    image.fill(CONCRETE)
    image.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    for y in (3, 5):
        image.fill("#98968d", (0, y, width, 1))
    # Rain runs down from the coping in soft neighbouring streaks.
    for x in range(width):
        if rng.random() < dirt(x/width):
            for y in range(1, rng.randint(3, 7)):
                image.set_at((x, y), tone(image.get_at((x, y)), .62+.05*y))
    image.fill("#55534f", (0, FASCIA-1, width, 1))
    return image


def _stucco(width, rng):
    """Taupe wall with its mid-height joint, grey foot and eave shadow."""
    wall = pygame.Surface((width, WALL), pygame.SRCALPHA)
    wall.fill(STUCCO)
    wall.fill(STUCCO_LOW, (0, 9, width, WALL-9))
    for _ in range(width*WALL//9):
        x, y = rng.randrange(width), rng.randrange(WALL)
        wall.set_at((x, y), tone(wall.get_at((x, y)), rng.choice((.95, 1.05))))
    wall.fill(JOINT, (0, 9, width, 1))
    wall.fill(PLINTH, (0, WALL-2, width, 2))
    for x in range(width):
        wall.set_at((x, 0), pygame.Color("#5f574d"))
        wall.set_at((x, 1), pygame.Color("#7d7365"))
        wall.set_at((x, 2), tone(wall.get_at((x, 2)), .88))
    return wall


def _window(wall, x, y, width, height):
    wall.fill(FRAME, (x, y, width, height))
    for i in range(1, width-1):
        wall.fill(CURTAIN_LIGHT if i % 2 else CURTAIN, (x+i, y+1, 1, height-2))
    wall.fill("#4b5a3c", (x+1, y+1, width-2, 1))
    wall.fill(FRAME, (x+width//2, y, 1, height))
    wall.fill(STUCCO_LIGHT, (x-1, y+height, width+2, 1))


def _cooler(wall, x, y, screen="#767f7f"):
    """A window air conditioner on its bracket, with a shadow on the wall."""
    wall.fill("#ddddd2", (x, y, 5, 3))
    wall.fill(screen, (x+1, y+1, 3, 1))
    wall.fill("#82796c", (x, y+3, 5, 1))


class _Workshop:
    def __init__(self, shape, ring, mask):
        origin, along = ring[0], (ring[1]-ring[0]).normalize()
        west = along.rotate(-90)
        self.ring, self.mask = ring, mask
        self.canvas = PlanCanvas(shape, [origin, origin+100*along, origin+100*along+100*west,
                                         origin+100*west], headroom=HEIGHT+32)
        self.plan = [((p-origin).dot(along), (p-origin).dot(west)) for p in ring]
        self.rng = Random(seed_for((shape.id, "electric-shop")))
        # Everything north of the lane block is under the green metal roof.
        north = self.plan[1][0]
        paint = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(paint, "white", [origin+x*along+d*west for x, d in
                            ((north, -9), (north+60, -9), (north+60, 130), (north, 130))])
        self.shed = pygame.mask.from_surface(paint).overlap_mask(mask, (0, 0))
        self.main = mask.copy()
        self.main.erase(self.shed, (0, 0))

    def build(self):
        self.apron()
        self.annex()
        self.lane_wall()
        self.west_shed()
        self.carport()
        self.main_roof()
        self.shed_roof()
        self.rooftop()
        self.corner()
        return self.canvas.props

    def walls_done(self, *path):
        self.canvas.erase(self.main, HEIGHT)
        self.canvas.erase(self.shed, SHED)
        self.canvas.flush_wall(*path)

    def apron(self):
        """Cement strip with two drain grates between the wall and the lane."""
        c, north = self.canvas, self.plan[1][0]
        c.face("#bdb9ad", (1, 0), (north, 0), (north+3, -5), (1, -5))
        c.line("#d4d0c3", (1, 0), (north, 0))
        c.line("#989489", (1, -5), (north+3, -5))
        for x in (12, 27, 41, 58):
            c.line("#a8a498", (x, -1), (x, -4))
        for x in (20, 50):
            c.face("#4b4e50", (x, -2), (x+5, -2), (x+5, -4), (x, -4))
            c.line("#8b8f8d", (x+1, -3), (x+4, -3))
        # Lies flat, so it sorts behind anyone standing on it.
        c.flush_object(0, 0, "building-ground")

    def annex(self):
        """South-west workshop: block parapet, sheet door and open bench."""
        c = self.canvas
        start, end = self.plan[8], self.plan[9]
        width = c.span(start, end)
        wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
        wall.fill("#2f2c2a")
        wall.fill("#bab7aa", (0, 0, width, FASCIA))
        wall.fill(CURB, (0, 0, width, 1))
        for row, y in enumerate((1, 4)):
            wall.fill("#908e84", (0, y+2, width, 1))
            for x in range(2+row*2, width, 5):
                wall.fill("#9b998e", (x, y, 1, 2))
        wall.fill("#57554f", (0, FASCIA-1, width, 1))
        wall.fill(SHEET_DOOR, (0, FASCIA+1, 6, WALL-1))
        for x in (1, 3, 5):
            wall.fill("#8fa5ab", (x, FASCIA+2, 1, WALL-2))
        wall.fill("#7c4634", (8, FASCIA+3, 4, 4))
        wall.fill("#a96c4c", (9, FASCIA+4, 2, 1))
        wall.fill("#c7b48b", (13, FASCIA+4, 2, 3))
        wall.fill("#8a7355", (7, FASCIA+11, width-7, 1))
        for x, color in ((8, "#c9c4b4"), (10, "#b8562f"), (12, "#5c7d8c"), (14, "#d9c25f")):
            wall.fill(color, (x, FASCIA+9, 1, 2))
        wall.fill("#51463a", (7, FASCIA+12, width-7, WALL-12))
        c.sheet(wall, start, end, HEIGHT)
        self.walls_done(start, end)

    def lane_wall(self):
        """The long east wall, left to right from south to north."""
        c, rng = self.canvas, self.rng
        north, depth = self.plan[2]
        c.face("#938e83", (0, 0), (north, 0), (north, EAVE), (0, EAVE))
        c.face("#7a766d", (north-EAVE, 0), (north, 0), (north, depth), (north-EAVE, depth))

        width = c.span((0, EAVE), (north-EAVE, EAVE))
        wall = _stucco(width, rng)

        def col(x):
            return round(x*width/(north-EAVE))

        # South corner pier, its downpipe and the campus notice.
        wall.fill("#8c8375", (0, 1, 2, WALL-1))
        wall.fill("#d5d8d2", (3, 1, 1, WALL-1))
        wall.fill("#cfe0b4", (1, 5, 3, 5))
        wall.fill("#3f9d8d", (1, 6, 3, 1))
        # Silver duct bundle turning down from the eaves.
        for i in range(5):
            wall.fill(DUCT if i % 2 == 0 else DUCT_SHADE, (col(9)+i, 1, 1, WALL-2+i % 2))
        wall.fill("#8c918f", (col(9)+5, 2, 1, WALL-3))
        for y in (5, 10):
            wall.fill("#c3c8c4", (col(9), y, 5, 1))
        wall.fill("#1f5f5c", (col(20)-1, 4, 5, 5))
        wall.fill(TEAL, (col(20), 5, 3, 3))
        wall.fill("#c3c6c0", (col(27), 1, 1, WALL-1))
        _cooler(wall, col(27)+1, 4)
        _window(wall, col(34), 5, 6, 7)
        wall.fill("#c73c30", (col(42)+1, 8, 2, 4))
        wall.set_at((col(42)+1, 9), pygame.Color("#f2ead9"))
        # Purple double door with its brass lock line.
        door = col(47)
        wall.fill("#6f675c", (door-1, 3, 7, WALL-3))
        wall.fill(PURPLE, (door, 4, 5, WALL-5))
        wall.fill(PURPLE_LIGHT, (door, 4, 1, WALL-5))
        wall.fill(PURPLE_LIGHT, (door+3, 4, 1, WALL-5))
        wall.fill("#3c1c4c", (door+2, 4, 1, WALL-5))
        wall.fill("#d8b25a", (door+2, 9, 1, 2))
        wall.fill("#cbc6b9", (door-1, WALL-1, 7, 1))
        # Projecting pier between the door and the north window.
        wall.fill(STUCCO_LIGHT, (door+6, 1, 2, WALL-1))
        wall.fill("#82786a", (door+8, 2, 1, WALL-2))
        _window(wall, col(61), 5, 7, 7)
        c.sheet(wall, (0, EAVE), (north-EAVE, EAVE), WALL)

        # Short north wall up to the carport: cooler, window and dark door.
        width = c.span((north-EAVE, EAVE), (north-EAVE, depth))
        wall = _stucco(width, rng)
        _window(wall, 1, 6, 5, 6)
        _cooler(wall, 1, 2, "#5fa6ba")
        wall.fill("#3a3331", (width-3, 4, 3, WALL-4))
        c.sheet(shade(wall, .84), (north-EAVE, EAVE), (north-EAVE, depth), WALL)

        # 2026 photographs show the south end almost black with rain streaks.
        c.sheet(_fascia(c.span((0, 0), (north, 0)), rng, lambda t: .62-.5*t),
                (0, 0), (north, 0), HEIGHT)
        c.sheet(shade(_fascia(c.span((north, 0), (north, depth)), rng, lambda t: .12), .88),
                (north, 0), (north, depth), HEIGHT)
        self.walls_done((0, 0), (north, 0), (north, depth))

    def west_shed(self):
        """Metal-sheeted end bay beyond the open carport."""
        c = self.canvas
        start, end = self.plan[5], self.plan[6]
        width = c.span(start, end)
        wall = pygame.Surface((width, SHED), pygame.SRCALPHA)
        wall.fill("#8f9a8d")
        for x in range(0, width, 3):
            wall.fill("#a8b2a2", (x, 0, 1, SHED))
            wall.fill("#76827a", (x+1, 0, 1, SHED))
        wall.fill("#4a5450", (6, 8, 8, 4))
        for y in (9, 11):
            wall.fill("#9aa69c", (6, y, 8, 1))
        wall.fill(GREEN_STEEL, (0, 0, width, 3))
        wall.fill("#6d6f66", (0, SHED-2, width, 2))
        c.sheet(shade(wall, .88), start, end, SHED)
        self.walls_done(start, end)

    def carport(self):
        """Open steel bay: shaded floor, parked car, posts and green beam."""
        c, rng = self.canvas, self.rng
        (x0, d0), (x1, _), (_, d1) = self.plan[2], self.plan[3], self.plan[4]
        c.face("#33322f", (x0, d0), (x1, d0), (x1, d1), (x0, d1))
        # Daylight reaches a few pixels in from the two open sides.
        for i, color in enumerate(("#a9a599", "#98948a", "#827f77", "#6d6b65",
                                   "#5a5853", "#4a4945", "#3e3d3a")):
            c.line(color, (x0, d0+i), (x1-i, d0+i), 2)
            c.line(color, (x1-i, d0+i), (x1-i, d1), 2)
        # Backs of the bay: the main block's side wall and the sheeted west end.
        for start, end, color in (((x0-EAVE, d0-1), (x0-EAVE, d1), "#4b4640"),
                                  ((x0, d1), (x1, d1), "#3b403d")):
            back = pygame.Surface((c.span(start, end), SHED), pygame.SRCALPHA)
            back.fill(color)
            back.fill(tone(color, .7), (0, 0, back.get_width(), 8))
            back.fill(tone(color, 1.25), (0, 13, back.get_width(), 1))
            c.sheet(back, start, end, SHED)
        # Car under a blue tarpaulin, as parked in the Street View images.
        c.face("#1f2226", (83, 24, 0), (99, 24, 0), (99, 36, 0), (83, 36, 0))
        c.face(tone(TARP, .72), (83, 24, 2), (99, 24, 2), (99, 24, 7), (83, 24, 7))
        c.face(tone(TARP, .56), (99, 24, 2), (99, 36, 2), (99, 36, 7), (99, 24, 7))
        c.face(TARP, (83, 24, 7), (99, 24, 7), (99, 36, 7), (83, 36, 7))
        c.face(TARP_LIGHT, (86, 26, 10), (95, 26, 10), (95, 34, 10), (86, 34, 10))
        c.face(tone(TARP, .85), (84, 24, 7), (98, 24, 7), (95, 26, 10), (86, 26, 10))
        c.face(tone(TARP, .66), (98, 24, 7), (98, 36, 7), (95, 34, 10), (95, 26, 10))
        for x in (86, 96):
            pygame.draw.circle(c.ink, "#15171a", c.point(x, 24, 1), 2)
        # Bicycle by the side door and stacked conduit farther in.
        for d in (d0+3, d0+7):
            pygame.draw.circle(c.ink, "#22272b", c.point(x0+2, d, 2), 2, 1)
        c.line("#9b3b34", (x0+2, d0+3, 4), (x0+2, d0+7, 4))
        for i, color in enumerate(("#8b6d4b", "#a9855a", "#c19d6c")):
            c.line(color, (x1-6, 46, 1+i), (x1-6, 62, 1+i), 2)
        for d, color in ((66, "#b8532f"), (69, "#3f7f9d")):
            u, v = c.point(x1-5, d)
            c.ink.fill(tone(color, .8), (u-2, v-6, 4, 6))
            c.ink.fill(color, (u-2, v-6, 2, 6))
            c.ink.fill("#d9cfb9", (u-2, v-6, 4, 1))

        for x, d in ((x1-1, d0+1), (x1-1, (d0+d1)/2), (x1-1, d1-1)):
            u, v = c.point(x, d)
            c.ink.fill(STEEL_SHADE, (u, v-SHED+3, 2, SHED-3))
            c.ink.fill(STEEL, (u, v-SHED+3, 1, SHED-3))
            c.ink.fill("#8a867b", (u-1, v-1, 4, 2))
        # Potted plants line the open north side.
        for d in (20, 24, 29, 33, 39, 49, 58):
            u, v = c.point(x1-rng.choice((1, 2)), d)
            pot = rng.choice(("#b5573c", "#e6e4d9", "#8f4b36", "#c98a5c"))
            c.ink.fill(pot, (u-1, v-3, 3, 3))
            c.ink.fill(tone(pot, .75), (u+1, v-3, 1, 3))
            for _ in range(9 if d < 35 else 5):
                leaf = rng.choice(("#3f6b3d", "#5b8a48", "#7da658", "#2f5434"))
                c.ink.fill(leaf, (u+rng.randint(-3, 2), v-rng.randint(4, 8), 2, 1))

        for start, end, light in (((x0, d0), (x1, d0), 1), ((x1, d0), (x1, d1), .84)):
            width = c.span(start, end)
            beam = pygame.Surface((width, 4), pygame.SRCALPHA)
            beam.fill(GREEN_STEEL)
            beam.fill("#a3bba5", (0, 0, width, 1))
            beam.fill("#3c5347", (0, 3, width, 1))
            c.sheet(shade(beam, light), start, end, SHED)
        self.walls_done((x0, d0), (x1, d0), (x1, d1))

    def main_roof(self):
        c, rng = self.canvas, self.rng
        c.stamp(self.main, HEIGHT, ROOF)
        # South of the upstand wall lies a lower, dirtier strip.
        c.face(ROOF_LOW, (-30, -5, HEIGHT), (27, -5, HEIGHT), (27, 110, HEIGHT), (-30, 110, HEIGHT))
        for x in (40, 53, 66):
            c.line("#7c796f", (x, 0, HEIGHT), (x, 106, HEIGHT))
        for d in range(13, 106, 15):
            c.line("#7f7c72", (27, d, HEIGHT), (80, d, HEIGHT))
            c.line("#6b695f", (-22, d, HEIGHT), (27, d, HEIGHT))
        for _ in range(230):
            x, d = rng.uniform(-20, 79), rng.uniform(2, 104)
            color = rng.choice(("#7b786e", "#9b988c", "#858277") if x > 27 else
                               ("#67655c", "#85836f", "#6f7358"))
            c.line(color, (x, d, HEIGHT), (x+rng.choice((0, 2)), d, HEIGHT))
        # Damp patches, and leaves dropped by the hillside trees to the west.
        for x, d, size in ((34, 18, 9), (61, 74, 11), (12, 40, 8), (46, 92, 7)):
            u, v = c.point(x, d, HEIGHT)
            pygame.draw.ellipse(c.ink, "#7d7a70" if x > 27 else "#69675e", (u-size, v-size//2, size*2, size))
        for _ in range(70):
            x, d = rng.uniform(-18, 78), 104-abs(rng.gauss(0, 16))
            c.ink.fill(rng.choice(("#8e7a48", "#6f7c45", "#a58b4f", "#5f6b3f")),
                       (*c.point(x, d, HEIGHT), rng.choice((1, 2)), 1))
        # Raised roof hatch near the middle of the dry half.
        c.face("#68665d", (57, 37, HEIGHT), (71, 37, HEIGHT), (71, 49, HEIGHT), (57, 49, HEIGHT))
        c.face("#b0ada1", (58, 38, HEIGHT), (69, 38, HEIGHT), (69, 38, HEIGHT+4), (58, 38, HEIGHT+4))
        c.face("#8e8b80", (69, 38, HEIGHT), (69, 47, HEIGHT), (69, 47, HEIGHT+4), (69, 38, HEIGHT+4))
        c.face("#d8d5c6", (58, 38, HEIGHT+4), (69, 38, HEIGHT+4), (69, 47, HEIGHT+4), (58, 47, HEIGHT+4))
        c.face("#a5a89d", (60, 40, HEIGHT+4), (67, 40, HEIGHT+4), (67, 45, HEIGHT+4), (60, 45, HEIGHT+4))
        # White-topped upstand wall dividing the two halves.
        c.line("#5d5b53", (25.5, 3, HEIGHT), (25.5, 74, HEIGHT), 2)
        c.line("#b5b2a6", (27, 3, HEIGHT+1), (27, 74, HEIGHT+1), 2)
        c.line(CURB, (27, 3, HEIGHT+3), (27, 74, HEIGHT+3), 2)
        c.clip(self.main, HEIGHT)
        c.stamp(rim(self.main, 2, 4), HEIGHT, "#69675f")
        c.stamp(rim(self.main, 0, 2), HEIGHT, COPING)
        c.stamp(rim(self.main, 0, 1), HEIGHT, "#dad7ca")
        c.flush_roof(HEIGHT)

    def shed_roof(self):
        c = self.canvas
        north, west = self.plan[1][0], self.plan[6][1]
        # The fascia of the main block still shows above the lower metal roof.
        start, end = (north, self.plan[2][1]), (north, west)
        c.sheet(shade(_fascia(c.span(start, end), self.rng, lambda t: .2), .84)
                .subsurface((0, 0, c.span(start, end), HEIGHT-SHED)), start, end, HEIGHT)
        c.erase(self.main, HEIGHT)
        c.flush_wall(start, end)

        c.stamp(self.shed, SHED, SHED_ROOF)
        for d in range(14, 110, 4):
            c.line(SHED_SEAM, (north-2, d, SHED), (north+30, d, SHED))
            c.line(SHED_LIGHT, (north-2, d+1, SHED), (north+30, d+1, SHED))
        for _ in range(40):
            x, d = self.rng.uniform(north, north+24), self.rng.uniform(15, 106)
            c.line(self.rng.choice(("#a5b09a", "#a08f61", "#8fa07f")), (x, d, SHED), (x+2, d, SHED))
        c.line("#7d8b7b", (north+.5, 10, SHED), (north+.5, 110, SHED), 2)
        c.clip(self.shed, SHED)
        c.stamp(rim(self.shed, 0, 1), SHED, "#dfe4d1")
        c.flush_roof(SHED)

    def rooftop(self):
        """Cable mast, caged white unit and the white metal roof to the west."""
        c = self.canvas
        top = HEIGHT
        # Low white roof behind the upstand wall.
        c.face("#6a685f", (19, 81, top), (42, 81, top), (42, 96, top), (19, 96, top))
        c.face("#bfc2bb", (20, 83, top), (40, 83, top), (40, 83, top+4), (20, 83, top+4))
        c.face("#a2a7a1", (40, 83, top), (40, 96, top), (40, 96, top+4), (40, 83, top+4))
        c.face("#eff0e8", (20, 83, top+4), (40, 83, top+4), (40, 96, top+4), (20, 96, top+4))
        for x in range(24, 40, 4):
            c.line("#d1d4cc", (x, 83, top+4), (x, 96, top+4))
        c.flush_object(40, 83)

        # White unit inside its chain-link cage at the south parapet.
        c.face("#5c5a52", (0, 77, top), (17, 77, top), (17, 92, top), (0, 92, top))
        c.face("#c9ccc5", (3, 80, top), (13, 80, top), (13, 80, top+7), (3, 80, top+7))
        c.face("#a9aea8", (13, 80, top), (13, 89, top), (13, 89, top+7), (13, 80, top+7))
        c.face("#f2f3ec", (3, 80, top+7), (13, 80, top+7), (13, 89, top+7), (3, 89, top+7))
        c.line("#7d8583", (5, 80, top+3), (11, 80, top+3), 2)
        for i in range(0, 16, 2):
            for z in range(0, 10, 2):
                for p in ((i+z//2 % 2, 78, top+z), (16, 78+min(13, i+z//2 % 2), top+z)):
                    c.ink.set_at(c.point(*p), pygame.Color("#b7beb9"))
        for x, d in ((0, 78), (8, 78), (16, 78), (16, 84), (16, 91)):
            c.line("#8b9591", (x, d, top), (x, d, top+10))
        c.line("#ced5cf", (0, 78, top+10), (16, 78, top+10))
        c.line("#ced5cf", (16, 78, top+10), (16, 91, top+10))
        c.flush_object(16, 78)

        # Braced pole carrying the overhead cables in from the hillside.
        x, d = 7, 26
        for dx, dd in ((-5, 0), (6, 3), (3, -7)):
            c.line("#5b5149", (x+dx, d+dd, top), (x, d, top+15))
        c.line("#463d36", (x, d, top), (x, d, top+24), 2)
        c.line("#7c6c5d", (x, d, top), (x, d, top+24))
        for z in (17, 22):
            c.line("#4d443d", (x-5, d, top+z), (x+5, d, top+z), 2)
            for dx in (-5, 0, 5):
                c.ink.set_at(c.point(x+dx, d, top+z+1), pygame.Color("#e3e0d2"))
        c.ink.fill("#8f9692", (c.point(x, d)[0]-2, c.point(x, d, top+13)[1], 4, 4))
        # The service drop runs to a switch box against the upstand wall.
        a, b = c.point(x+5, d, top+17), c.point(x+16, d+16, top+5)
        pygame.draw.lines(c.ink, "#3a3836", False, [a, ((a[0]+b[0])//2, (a[1]+b[1])//2+3), b])
        c.ink.fill("#62696a", (b[0]-2, b[1], 5, 6))
        c.ink.fill("#b3bab6", (b[0]-2, b[1], 4, 5))
        c.flush_object(x+16, d)

    def corner(self):
        """Planter shrubs, red ti plant and the lamp arm on the NE corner."""
        c, rng = self.canvas, self.rng
        north = self.plan[1][0]

        def shrubs(spots, x, d):
            for px, pd in spots:
                u, v = c.point(px, pd)
                c.ink.fill("#dcdacd", (u-2, v-2, 5, 2))
            for px, pd in spots:
                u, v = c.point(px, pd, 5)
                pygame.draw.circle(c.ink, "#2f5233", (u, v), 4)
                pygame.draw.circle(c.ink, "#4a7a3d", (u, v-1), 3)
                for _ in range(9):
                    c.ink.fill(rng.choice(("#75a24b", "#9cb75a", "#39613a", "#5c8c45")),
                               (u+rng.randint(-4, 3), v+rng.randint(-4, 2), 2, 1))
            c.flush_object(x, d)

        shrubs([(x, -2) for x in (67, 72, 77)], 72, 0)
        shrubs([(north+2, d) for d in (1, 6)], north, 4)
        u, v = c.point(north-1, -2, 6)
        pygame.draw.line(c.ink, "#6b4a39", (u, v+3), (u, v-1))
        for dx, dy in ((-4, 0), (-3, -4), (-1, -6), (2, -5), (4, -2), (3, 1)):
            pygame.draw.line(c.ink, rng.choice((TI_PLANT, "#8d3540")), (u, v-1), (u+dx, v+dy))
            c.ink.set_at((u+dx, v+dy), pygame.Color("#d98472"))
        c.flush_object(north, 0)

        # Red junction box with the street lamp reaching over the lane.
        u, v = c.point(north-2, 0, HEIGHT-1)
        c.ink.fill("#5f241f", (u-2, v, 5, 6))
        c.ink.fill(RED_BOX, (u-2, v, 4, 5))
        c.ink.fill("#b9584b", (u-2, v, 4, 1))
        pygame.draw.line(c.ink, "#565c5b", (u+1, v), (u+9, v-8), 2)
        pygame.draw.line(c.ink, "#a5aba7", (u+1, v-1), (u+9, v-9))
        c.ink.fill("#6f7775", (u+9, v-11, 6, 3))
        c.ink.fill("#bfc5c0", (u+9, v-11, 5, 1))
        c.ink.fill("#f7ecc0", (u+10, v-8, 4, 1))
        c.flush_object(north, 0)
