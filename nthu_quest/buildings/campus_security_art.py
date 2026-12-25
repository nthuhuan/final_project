"""國立清華大學駐警隊, the two-storey campus security office above 荷塘.

References (Google Maps, looked up as 「清華大學駐警隊」):
- Visitor photospheres of the front and the drive: glossy red tile with pale
  joints, dark window frames, the cantilevered red porch carrying the police
  badge (dove, golden ears of grain, blue and white sun) with a flagpole
  behind it, the window air conditioner under its own little sheet roof,
  and a street lamp on the corner.
- Photosphere from the lane to the east: the windowless end wall in weathered
  white mosaic tile, its upper storey overhanging the lower one, a creeper on
  the corner pier, the red 公告 board with a striped edge, a round no-entry
  sign, leaning pipes and a hedge.
- Photosphere from the car park: the red stair tower at the rear west corner
  with a stainless steel water tank, and thin aerials on the roof.
- Satellite view: pale stained concrete roof, white plant at the north-east.

map.svg turns the campus so that the real east end faces the lower left and
the real north side faces the lower right. The door looks south, away from the
camera, where the map also has its entrance; the porch, the flag and the lamp
reach out far enough to be seen past the roof. Banyans hide the north side in
every picture, so its windows are inferred from the front and its tile from
the east end, the tower keeps its red tile all round, and the small traced
annex is drawn as a low store. Plan x runs north from the front wall, d runs
west from the east end.
"""
import math
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, rim, shade, tone


PARAPET = 4
UPPER = 15
LOWER = 13
PLINTH = 2
HEIGHT = PARAPET+UPPER+LOWER+PLINTH   # Roof edge, in native art pixels.
TOWER = HEIGHT+10                     # The stair tower rises above it.
ANNEX = 16                            # The low store behind the building.
PORCH = 19                            # Top of the porch parapet.
PORCH_FACE = 8
PORCH_OUT = 15                        # How far the porch reaches from the door.
PORCH_D = (31, 57)                    # Its extent along the front.
TOWER_X, TOWER_D = 22, 94

# The traced outline from building_art._rings: the western bay of the front,
# the north side with its low store, the east end and back along the front.
OUTLINE = {
    "bay_w": (50, 1.4), "rear_w": (96.3, 28.3), "store_w": (68.3, 79.9), "store_nw": (76.1, 82.4),
    "store_ne": (71.2, 95.5), "store_e": (64.8, 93), "rear_e": (44.7, 139), "front_e": (1.5, 118.1),
    "jog": (26.6, 65.4), "bay_e": (19.2, 61.5),
}

RED = "#a9433a"
RED_LIGHT = "#c96354"
RED_JOINT = "#bd5d4f"
RED_DARK = "#7d302c"
TILE = "#c3bfb1"
TILE_LIGHT = "#d9d5c7"
TILE_JOINT = "#b1ad9f"
TILE_WORN = "#b7b3a4"
TILE_STAIN = "#8f8c80"
CONCRETE = "#d2cfc3"
CONCRETE_LIGHT = "#e9e6da"
CONCRETE_SHADE = "#8b887d"
PLINTH_TONE = "#77766b"
FRAME = "#302b2a"
GLASS = "#4d626c"
GLASS_LIGHT = "#93b2bf"
BLIND_SHADE = "#a39f90"
COOLER = "#e4e2d6"
COOLER_GRILLE = "#7c827f"
HOOD = "#c2ad8e"
NOTICE = "#a8243a"
NOTICE_TEXT = "#f3e6da"
NO_ENTRY = "#d23b33"
PIPE = "#b9bcb4"
LEAVES = ("#3f6638", "#5b8744", "#7fa653", "#2f5031")
ROOF = "#b6b1a5"
ROOF_LIGHT = "#c5c0b4"
ROOF_STAIN = "#9b968a"
ROOF_SHADE = "#858076"
PAVING = "#a7665a"
PAVING_JOINT = "#bd8172"
GOLD = "#d9b45a"
GOLD_DARK = "#93733a"
BADGE_BLUE = "#2d4f97"
FLAG_RED = "#d8262f"
FLAG_SHADE = "#a91b27"
FLAG_BLUE = "#23408e"
WHITE = "#f4f3ec"
STEEL = "#c8d0d1"
STEEL_LIGHT = "#eef3f2"
STEEL_SHADE = "#7f8b8e"

NOTICE_WIDTH = 18
NOTICE_GLYPHS = {
    "公": (".#.#.", ".#.#.", "#...#", "..#..", ".#...", ".#.#.", "#####"),
    "告": ("#.#..", "#####", "..#..", "#####", ".###.", ".#.#.", ".###."),
}


def campus_security_props(shape, rings, mask):
    """Build the office on its traced outline; [] for any other outline."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return []
    corner = {name: min(rings[0], key=lambda p, c=spot: p.distance_to(c))
              for name, spot in OUTLINE.items()}
    if any(corner[name].distance_to(spot) > 2.5 for name, spot in OUTLINE.items()):
        return []
    return _Office(shape, corner, mask).build()


# --- Elevations ------------------------------------------------------------

def _red_tile(width, height, rng):
    """Glossy red tile in running bond with paler joints."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(RED)
    for y in range(height):
        if y % 3 == 2:
            wall.fill(RED_JOINT, (0, y, width, 1))
        else:
            for x in range((y//3 % 2)*2, width, 4):
                wall.set_at((x, y), RED_JOINT)
    for _ in range(width*height//14):
        x, y = rng.randrange(width), rng.randrange(height)
        wall.set_at((x, y), tone(wall.get_at((x, y)), rng.choice((.88, 1.1))))
    return wall


def _white_tile(width, height, rng):
    """Small square mosaic tile, greyed by rain and the trees above."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(TILE)
    for y in range(height):
        for x in range(width):
            if y % 3 == 2 or x % 3 == 2:
                wall.set_at((x, y), TILE_JOINT)
    for _ in range(width*height//40):
        x, y = rng.randrange(0, width, 3), rng.randrange(0, height, 3)
        wall.fill(rng.choice((TILE_LIGHT, TILE_LIGHT, TILE_WORN)), (x, y, 2, 2))
    return wall


def _streaks(wall, top, reach, rng, share):
    """Rain runs down from a ledge in neighbouring grey streaks."""
    for x in range(wall.get_width()):
        if rng.random() < share:
            for y in range(top, min(wall.get_height(), top+rng.randint(2, reach))):
                wall.set_at((x, y), tone(wall.get_at((x, y)), .8+.03*(y-top)))


def _white_storeys(width, rng):
    """White-tiled wall under a concrete band, the upper storey overhanging."""
    wall = _white_tile(width, HEIGHT, rng)
    wall.fill(CONCRETE, (0, 0, width, PARAPET))
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(CONCRETE_SHADE, (0, PARAPET, width, 1))
    _streaks(wall, 1, 4, rng, .2)
    _streaks(wall, PARAPET+1, 8, rng, .34)
    ledge = PARAPET+UPPER
    wall.fill(CONCRETE, (0, ledge-2, width, 1))
    wall.fill("#57554d", (0, ledge-1, width, 1))
    for x in range(width):
        for y, amount in ((ledge, .68), (ledge+1, .84)):
            wall.set_at((x, y), tone(wall.get_at((x, y)), amount))
    _streaks(wall, ledge+2, 6, rng, .2)
    wall.fill(PLINTH_TONE, (0, HEIGHT-PLINTH, width, PLINTH))
    for _ in range(width//3):
        wall.set_at((rng.randrange(width), HEIGHT-PLINTH), pygame.Color("#66733f"))
    return wall


def _window(wall, x, y, width, height):
    """Dark steel casement: sky in the transom, a blind behind the last pane.

    The north wall drops two pixels per column, so only marks three pixels
    tall stay joined up across it.
    """
    wall.fill(CONCRETE_SHADE, (x, y-2, width, 3))
    wall.fill(GLASS, (x, y, width, height))
    wall.fill(GLASS_LIGHT, (x, y, width, 4))
    wall.fill(BLIND_SHADE, (x+width-2, y+4, 1, height-4))
    for column in (x, x+width//2, x+width-1):
        wall.fill(FRAME, (column, y, 1, height))
    wall.fill(CONCRETE, (x, y+height, width, 3))


def _east_end(width, rng):
    """The blank end towards the lane, from the front corner to the rear."""
    wall = _white_storeys(width, rng)
    ledge = PARAPET+UPPER
    # Sunlight falls through the banyans in slanting flecks.
    for x, y, steps in ((13, PARAPET+3, 5), (20, PARAPET+2, 6), (24, PARAPET+6, 4), (33, PARAPET+3, 5)):
        for step in range(steps):
            wall.fill(TILE_LIGHT, (x-step//2, y+step, 2, 1))
            wall.set_at((x+3-step//2, y+step), pygame.Color(TILE_LIGHT))
    # The red front returns at the corner, beside a paler tiled pier.
    wall.fill(TILE_LIGHT, (1, PARAPET, 3, HEIGHT-PARAPET-PLINTH))
    for y in range(PARAPET+2, HEIGHT-PLINTH, 3):
        wall.fill(TILE, (1, y, 3, 1))
    wall.fill(TILE_STAIN, (4, PARAPET+1, 1, HEIGHT-PARAPET-PLINTH-1))
    wall.fill(RED, (0, 0, 1, HEIGHT))
    for y in range(2, HEIGHT, 3):
        wall.set_at((0, y), RED_JOINT)
    # A creeper climbs the pier from the hedge.
    for y in range(ledge-3, HEIGHT):
        spread = 1+(y-ledge+3)//5
        for _ in range(2):
            wall.fill(rng.choice(LEAVES[:3]), (2+rng.randint(0, spread), y, rng.randint(1, 2), 1))
    # Steel pipes lean against the wall near the rear corner.
    for x, lean, top in ((31, 3, 15), (33, 2, 13), (35, 4, 17), (38, 1, 16)):
        pygame.draw.line(wall, "#6d6f69", (x+1, HEIGHT-2), (x+lean+1, HEIGHT-top))
        pygame.draw.line(wall, PIPE, (x, HEIGHT-2), (x+lean, HEIGHT-top))
    return wall


def _rear(width, bays, rng):
    """White north wall; ``bays`` gives the left column of each window bay."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    ledge = PARAPET+UPPER
    for x in range(width):
        wall.fill(TILE_JOINT if x % 3 == 2 else TILE, (x, 0, 1, HEIGHT))
        for _ in range(3):
            wall.fill(rng.choice((TILE_WORN, TILE_LIGHT)), (x, rng.randrange(PARAPET, HEIGHT-5), 1, 3))
    wall.fill(CONCRETE, (0, 0, width, PARAPET))
    wall.fill(CONCRETE_SHADE, (0, PARAPET, width, 2))
    wall.fill("#6d6a61", (0, ledge-2, width, 3))
    wall.fill(PLINTH_TONE, (0, HEIGHT-PLINTH, width, PLINTH))
    for bay, x in enumerate(bays):
        _window(wall, x, PARAPET+4, 6, 7)
        _window(wall, x, ledge+3, 6, 7)
    # A downpipe beside the first bay.
    if bays:
        x = max(0, bays[0]-2)
        wall.fill(PIPE, (x, PARAPET, 1, HEIGHT-PARAPET-1))
        wall.fill(STEEL_SHADE, (x+1, PARAPET+2, 1, HEIGHT-PARAPET-3))
    return wall


def _tower_side(width, height, rng):
    """Red-tiled wall of the stair tower under a pale coping."""
    wall = _red_tile(width, height, rng)
    wall.fill(RED_LIGHT, (0, 0, width, 1))
    wall.fill(RED_DARK, (0, 1, width, 1))
    return wall


def _notice():
    """The blank red board on its posts, with the striped top edge."""
    board = pygame.Surface((NOTICE_WIDTH, 18), pygame.SRCALPHA)
    board.fill("#5f5d57", (2, 15, 1, 3))
    board.fill("#5f5d57", (NOTICE_WIDTH-3, 15, 1, 3))
    board.fill(NOTICE, (0, 0, NOTICE_WIDTH, 15))
    board.fill(tone(NOTICE, .72), (0, 14, NOTICE_WIDTH, 1))
    for x in range(NOTICE_WIDTH):
        board.set_at((x, 0), pygame.Color(WHITE if x//2 % 2 else "#3b3433"))
        if 1 < x < NOTICE_WIDTH-2 and x not in (7, 12):
            board.set_at((x, 12), pygame.Color("#cf8087"))
    return board


def _flag(rng):
    """The national flag, stirring lightly in the wind."""
    width, height = 15, 10
    cloth = pygame.Surface((width, height+3), pygame.SRCALPHA)
    for x in range(width):
        drop = round(1+math.sin(x*.62))
        for y in range(height):
            color = pygame.Color(FLAG_RED)
            if x < 7 and y < 5:
                color = pygame.Color(FLAG_BLUE)
                if 2 <= x <= 4 and 1 <= y <= 3:
                    color = pygame.Color(WHITE)
                elif (x, y) in ((3, 0), (3, 4), (1, 2), (5, 2)):
                    color = pygame.Color(tone(WHITE, .86))
            elif math.cos(x*.62) < -.35:
                color = pygame.Color(FLAG_SHADE)
            cloth.set_at((x, y+drop), color)
    return cloth


# --- The building ----------------------------------------------------------

class _Office:
    def __init__(self, shape, corner, mask):
        origin = corner["front_e"]
        north = (corner["rear_e"]-origin).normalize()
        west = north.rotate(-90)
        self.canvas = PlanCanvas(shape, [origin, origin+100*north, origin+100*(north+west),
                                         origin+100*west], headroom=TOWER+36)
        self.plan = {name: ((p-origin).dot(north), (p-origin).dot(west)) for name, p in corner.items()}
        self.rng = Random(seed_for((shape.id, "campus-security")))
        self.taken = pygame.Mask(self.canvas.ink.get_size())

        def part(points):
            paint = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(paint, "white", points)
            return pygame.mask.from_surface(paint).overlap_mask(mask, (0, 0))

        # The low store takes its outer edge with it, however it was rounded.
        out = north*4
        self.store = part([corner["store_e"], corner["store_ne"]+out-west*3,
                           corner["store_nw"]+out+west*3, corner["store_w"]])
        self.tower = part([origin+x*north+d*west for x, d in
                           ((TOWER_X, TOWER_D), (70, TOWER_D), (70, 150), (TOWER_X, 150))])
        # A strip along the stepped front, where the parapet is red.
        self.front = part([origin+x*north+d*west for x, d in
                           ((-20, 1), (3, 1), (3, self.plan["jog"][1]+4), (-3, self.plan["jog"][1]+4),
                            (-3, 150), (-20, 150))])
        self.main = mask.copy()
        self.main.erase(self.store, (0, 0))
        self.main.erase(self.tower, (0, 0))

    def build(self):
        """Nearer parts come first, each hiding what would show through it."""
        self.paving()
        self.tower_roof()
        self.store_roof()
        self.main_roof()
        self.north_side()
        self.east_end()
        self.front_details()
        self.porch()
        self.grounds()
        self.rooftop()
        self.flag()
        return self.canvas.props

    def edge(self, mask, outer, inner, z, color, within=None):
        """Paint the band between two insets; rim() would consume the mask."""
        band = rim(mask.copy(), outer, inner)
        self.canvas.stamp(band.overlap_mask(within, (0, 0)) if within else band, z, color)

    def settle(self):
        """Leave out whatever an earlier, nearer part already covers."""
        ink = self.canvas.ink
        self.taken.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.taken.draw(pygame.mask.from_surface(ink), (0, 0))

    def wall(self, texture, start, end, top, light=1.0):
        texture = shade(texture, light)
        # The first passes reach under the roof, so steep walls leave no seam.
        for z in range(top+5, top-1, -1):
            self.canvas.sheet(texture, start, end, z)
        self.settle()
        self.canvas.flush_wall(start, end)

    def paving(self):
        """Red brick paving outside the door, flat under anyone's feet."""
        c = self.canvas
        near, far = PORCH_D
        c.face(PAVING, (-17, near), (0, near), (0, far), (-17, far))
        for d in range(near+3, far, 3):
            c.line(PAVING_JOINT, (-17, d), (0, d))
        for x in range(-14, 0, 5):
            c.line(tone(PAVING, .86), (x, near), (x, far))
        c.line(CONCRETE, (-17, near), (-17, far))
        c.flush_object(-17, far, "building-ground")

    # Roofs, from the highest and nearest to the one behind them.

    def tower_roof(self):
        c = self.canvas
        c.stamp(self.tower, TOWER, ROOF_STAIN)
        self.edge(self.tower, 2, 3, TOWER, ROOF_SHADE)
        self.edge(self.tower, 0, 2, TOWER, RED)
        self.edge(self.tower, 0, 1, TOWER, RED_LIGHT)
        self.settle()
        c.flush_roof(TOWER)

    def store_roof(self):
        c = self.canvas
        c.stamp(self.store, ANNEX, ROOF)
        self.edge(self.store, 0, 1, ANNEX, CONCRETE_LIGHT)
        self.settle()
        c.flush_roof(ANNEX)

    def main_roof(self):
        c, rng, top = self.canvas, self.rng, HEIGHT
        c.stamp(self.main, top, ROOF)
        for d in (30, 60, 90):
            c.line("#a5a094", (-8, d, top), (50, d, top))
        c.line("#a5a094", (21, 0, top), (21, 124, top))
        for x, d, size, color in ((14, 18, 7, ROOF_LIGHT), (33, 42, 9, "#aba699"), (12, 74, 8, "#aba699"),
                                  (5, 104, 6, ROOF_LIGHT), (34, 74, 6, ROOF_LIGHT)):
            u, v = c.point(x, d, top)
            pygame.draw.ellipse(c.ink, color, (u-size, v-size//2, size*2, size))
        for _ in range(150):
            x, d = rng.uniform(-6, 46), rng.uniform(2, 120)
            c.ink.fill(rng.choice((ROOF_STAIN, ROOF_LIGHT, "#a9a498", "#938e82")),
                       (*c.point(x, d, top), rng.randint(1, 3), 1))
        # Damp corners and dark scuppers along the satellite view's far side.
        for x, d in ((9, 88), (28, 58), (17, 33), (37, 84)):
            u, v = c.point(x, d, top)
            c.ink.fill(ROOF_SHADE, (u-1, v, 3, 2))
        for _ in range(34):
            x, d = 46-abs(rng.gauss(0, 9)), rng.uniform(4, 88)
            c.ink.fill(rng.choice(("#8e7a48", "#6f7c45", "#a58b4f")), (*c.point(x, d, top), rng.choice((1, 2)), 1))
        c.clip(self.main, top)
        self.edge(self.main, 1, 2, top, CONCRETE)
        self.edge(self.main, 0, 1, top, CONCRETE_LIGHT)
        # Far parapets turn their inner face to the camera: red tile outside
        # and on top, pale render within, and a shadow at the foot.
        front = [self.plan[name] for name in ("front_e", "jog", "bay_e", "bay_w")]
        for shift, color in ((5, ROOF_SHADE), (3.6, CONCRETE), (2.4, CONCRETE)):
            points = [(x+shift, d+(shift if i in (1, 2) else 0)) for i, (x, d) in enumerate(front)]
            pygame.draw.lines(c.ink, color, False, [c.point(x, d, top) for x, d in points], 2)
        c.clip(self.main, top)
        self.edge(self.main, 0, 2, top, RED, self.front)
        self.edge(self.main, 0, 1, top, RED_LIGHT, self.front)
        self.settle()
        c.flush_roof(top)

    # Walls.

    def north_side(self):
        """Rear wall, low store and the stair tower, from east to west."""
        c, rng, plan = self.canvas, self.rng, self.plan
        light = .88
        # The store stands in front of the wall it leans on.
        for start, end, amount, door in (("store_e", "store_ne", .95, False),
                                         ("store_ne", "store_nw", .84, True)):
            width = c.span(plan[start], plan[end])
            side = _white_tile(width, ANNEX, rng)
            side.fill(CONCRETE, (0, 0, width, 2))
            side.fill(CONCRETE_SHADE, (0, 2, width, 1))
            if door:
                side.fill("#6c7a80", (1, 5, max(1, width-2), ANNEX-6))
                side.fill("#8f9da1", (1, 5, 1, ANNEX-6))
            side.fill(PLINTH_TONE, (0, ANNEX-1, width, 1))
            self.wall(side, plan[start], plan[end], ANNEX, amount)

        start, end = plan["rear_e"], plan["store_e"]
        self.wall(_rear(c.span(start, end), (4, 12), rng), start, end, HEIGHT, light)
        start, end = plan["store_e"], plan["store_w"]
        self.wall(_rear(c.span(start, end), (), rng), start, end, HEIGHT, light)

        (x0, d0), (x1, d1) = plan["store_w"], plan["rear_w"]
        split = x0+(x1-x0)*(TOWER_D-d0)/(d1-d0), TOWER_D
        start, end = split, (x1, d1)
        width = c.span(start, end)
        side = _tower_side(width, TOWER, rng)
        # Tall, narrow landing window with dark steel bars.
        side.fill(RED_DARK, (width//2-2, 11, 5, 20))
        side.fill(FRAME, (width//2-1, 12, 3, 18))
        side.fill(GLASS_LIGHT, (width//2, 13, 1, 5))
        side.fill(GLASS, (width//2, 19, 1, 10))
        side.fill(PLINTH_TONE, (0, TOWER-PLINTH, width, PLINTH))
        self.wall(side, start, end, TOWER, light)
        start, end = (x0, d0), split
        self.wall(_rear(c.span(start, end), (5,), rng), start, end, HEIGHT, light)

        # The tower's east side stands on the roof, between roof and tower.
        start, end = (TOWER_X, TOWER_D), split
        side = _tower_side(c.span(start, end), TOWER-HEIGHT, rng)
        side.fill(RED_DARK, (0, TOWER-HEIGHT-1, side.get_width(), 1))
        door = c.span(start, end)//2
        side.fill("#5d6b70", (door, 3, 5, TOWER-HEIGHT-3))
        side.fill("#84949a", (door, 3, 1, TOWER-HEIGHT-3))
        for z in (TOWER-2, TOWER-1, TOWER+1, TOWER):
            c.sheet(side, start, end, z)
        self.settle()
        c.flush_wall(start, end)

    def east_end(self):
        start, end = self.plan["front_e"], self.plan["rear_e"]
        self.wall(_east_end(self.canvas.span(start, end), self.rng), start, end, HEIGHT)

    # The front, as far as it can be seen past the roof.

    def porch(self):
        """Cantilevered red porch with the badge on its outer face."""
        c, rng = self.canvas, self.rng
        near, far = PORCH_D
        out, top = -PORCH_OUT, PORCH
        # Parapet box: red rim round a lower, rain-stained slab.
        c.face(RED_LIGHT, (out, near, top), (0, near, top), (0, far, top), (out, far, top))
        c.face(RED_DARK, (out+2, near+2, top), (0, near+2, top), (0, far-2, top), (out+2, far-2, top))
        c.face(ROOF_STAIN, (out+4, near+2, top), (0, near+2, top), (0, far-4, top), (out+4, far-4, top))
        for _ in range(12):
            spot = c.point(rng.uniform(out+5, -2), rng.uniform(near+4, far-6), top)
            c.ink.fill(rng.choice((ROOF_SHADE, ROOF)), (*spot, 2, 1))
        side = _red_tile(c.span((out, near), (0, near)), PORCH_FACE+1, rng)
        side.fill(RED_LIGHT, (0, 0, side.get_width(), 1))
        side.fill("#4a2320", (0, PORCH_FACE, side.get_width(), 1))
        c.sheet(side, (out, near), (0, near), top)
        # The relief stands proud of the parapet: golden ears and wings either
        # side of the blue and white sun.
        middle = (near+far)/2
        for spread, z, color in ((9, -4, GOLD_DARK), (10, -2, GOLD_DARK), (10, 0, GOLD), (8, 1, GOLD),
                                 (6, 2, "#f0d584")):
            c.line(color, (out-1, middle-spread, top+z), (out-1, middle+spread, top+z))
        u, v = c.point(out-1, middle, top+3)
        c.ink.fill(GOLD_DARK, (u-2, v-2, 6, 6))
        c.ink.fill(BADGE_BLUE, (u-1, v-2, 4, 6))
        c.ink.fill(BADGE_BLUE, (u-2, v-1, 6, 4))
        c.ink.fill(WHITE, (u, v, 2, 2))
        self.settle()
        c.flush_wall((out, near), (0, near))

        # The western bay steps forward; its red return shows past the porch.
        start, end = self.plan["bay_e"], self.plan["jog"]
        side = _red_tile(c.span(start, end), HEIGHT, rng)
        side.fill(RED_LIGHT, (0, 0, side.get_width(), 1))
        self.wall(side, start, end, HEIGHT)

    def front_details(self):
        """Air conditioner over the door and the street lamp on the corner."""
        c = self.canvas
        # Cooler: white box under a tilted tan sheet.
        near, far, out = 14, 20, -10
        c.face(COOLER, (out, near, 24), (0, near, 24), (0, near, 29), (out, near, 29))
        c.face(COOLER_GRILLE, (out+1, near, 25), (-1, near, 25), (-1, near, 27), (out+1, near, 27))
        c.face(HOOD, (out-1, near, 30), (1, near, 32), (1, far-1, 32), (out-1, far-1, 30))
        c.line("#7b6a55", (out-1, near, 30), (1, near, 32))
        self.settle()
        c.flush_object(0, near)
        # Lamp: a white switch box, the bent arm and a grey head.
        d = 3
        c.ink.fill("#dcdcd2", (*c.point(-2.5, d, 21), 3, 5))
        c.line("#767d7b", (-2, d, 19), (-7, d, 26), 2)
        u, v = c.point(-7, d, 27)
        c.ink.fill("#59615f", (u-4, v-2, 6, 3))
        c.ink.fill("#b9c0ba", (u-4, v-2, 5, 1))
        c.ink.fill("#f7ecc0", (u-3, v+1, 3, 1))
        self.settle()
        c.flush_object(0, d)

    def grounds(self):
        """Notice board, no-entry sign and hedge along the east end."""
        c, rng = self.canvas, self.rng
        c.face("#7f7a5c", (0, -5), (46, -5), (46, 2), (0, 2))
        for _ in range(70):
            color = rng.choice(("#6c7446", "#8f8666", "#65603f", "#7d8a4c"))
            c.ink.fill(color, (*c.point(rng.uniform(1, 45), rng.uniform(-5, -.5)), 2, 1))
        c.flush_object(0, 0, "building-ground")
        # No-entry sign on its pole, in front of the leaning pipes.
        u, v = c.point(33, -2)
        c.ink.fill(PIPE, (u, v-20, 1, 20))
        pygame.draw.circle(c.ink, NO_ENTRY, (u, v-20), 3)
        c.ink.fill(WHITE, (u-2, v-21, 4, 2))
        c.ink.fill(WHITE, (u-1, v-22, 2, 4))
        c.flush_object(33, -2)
        board = _notice()
        start, end = (8, -3), (28, -3)
        c.sheet(board, start, end, board.get_height())
        # Each character stands upright, one step down the slanting board.
        for x, char in ((13, "公"), (21.5, "告")):
            u, v = c.point(x, -3, board.get_height()-3)
            for row, dots in enumerate(NOTICE_GLYPHS[char]):
                for column, dot in enumerate(dots):
                    if dot == "#":
                        c.ink.set_at((u-2+column, v+row), pygame.Color(NOTICE_TEXT))
        c.flush_wall(start, end)
        # The hedge thins out towards the pipes.
        for x in range(1, 46, 2):
            tall = 4 if x < 7 else 3 if x < 30 else 2
            u, v = c.point(x, -5)
            for _ in range(7):
                color = rng.choice(LEAVES)
                c.ink.fill(color, (u+rng.randint(-2, 1), v-rng.randint(1, tall), 2, 1))
            c.ink.fill(LEAVES[3], (u-1, v, 3, 1))
        c.flush_wall((0, -5), (47, -5))

    def rooftop(self):
        """Steel water tank on the tower, aerials and the white plant."""
        c, top = self.canvas, HEIGHT
        # Two condensers and a low white cabinet at the north-east corner.
        for x, d, w, l, h in ((34, 24, 8, 8, 6), (34, 10, 8, 8, 6)):
            c.face(ROOF_SHADE, (x-1, d-2, top), (x+w+2, d-2, top), (x+w+2, d+l, top), (x-1, d+l, top))
            c.face(COOLER, (x, d, top), (x+w, d, top), (x+w, d, top+h), (x, d, top+h))
            c.face("#b5b6ac", (x+w, d, top), (x+w, d+l, top), (x+w, d+l, top+h), (x+w, d, top+h))
            c.face(WHITE, (x, d, top+h), (x+w, d, top+h), (x+w, d+l, top+h), (x, d+l, top+h))
            c.face("#b9beb8", (x+2, d+2, top+h), (x+w-2, d+2, top+h), (x+w-2, d+l-2, top+h), (x+2, d+l-2, top+h))
            u, v = c.point(x+w/2, d, top+h/2)
            pygame.draw.circle(c.ink, "#5c6466", (u, v), 2)
            c.ink.set_at((u, v), pygame.Color("#a9b0ae"))
            c.flush_object(x+w, d)
        # Thin white aerials stand beside the tower, as seen from the car park.
        for x, d, tall in ((17, 98, 22), (14, 108, 17), (19, 112, 13)):
            u, v = c.point(x, d, top)
            c.ink.fill("#8a908d", (u-1, v-1, 3, 2))
            c.ink.fill(STEEL_LIGHT, (u, v-tall, 1, tall))
            c.ink.fill(STEEL_SHADE, (u, v-tall//2, 1, 2))
            c.flush_object(x, d)
        # Stainless steel water tank.
        u, v = c.point(35, 107, TOWER)
        c.ink.fill("#6f6a60", (u-6, v-1, 13, 4))
        tank = pygame.Rect(u-5, v-11, 11, 12)
        for i, color in enumerate((STEEL_SHADE, STEEL, STEEL_LIGHT, STEEL_LIGHT, STEEL, STEEL,
                                   "#b0babc", "#a1acae", "#929ea1", STEEL_SHADE, "#6d797c")):
            drop = 0 if 1 < i < 9 else -1
            c.ink.fill(color, (tank.x+i, tank.y, 1, tank.h+drop))
        for y in (tank.y+4, tank.y+8):
            c.ink.fill("#98a3a5", (tank.x, y, tank.w, 1))
        pygame.draw.ellipse(c.ink, "#929da0", (tank.x, tank.y-3, tank.w, 6))
        pygame.draw.ellipse(c.ink, "#dfe6e5", (tank.x+1, tank.y-3, tank.w-2, 5))
        c.ink.fill("#a7b1b2", (tank.centerx-1, tank.y-2, 3, 2))
        c.flush_object(35, 98)

    def flag(self):
        """The flagpole rises from the porch, just behind the badge."""
        c = self.canvas
        x, d = 2-PORCH_OUT, sum(PORCH_D)/2
        u, v = c.point(x, d)
        foot, tip = v-PORCH+2, v-HEIGHT-29
        c.ink.fill("#8f9694", (u+1, tip, 1, foot-tip))
        c.ink.fill(STEEL_LIGHT, (u, tip, 1, foot-tip))
        c.ink.fill(GOLD, (u, tip-2, 2, 2))
        c.ink.blit(_flag(self.rng), (u+2, tip))
        c.flush_object(x, d)
