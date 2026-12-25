"""第二招待所: a seven-storey tower of pale tile above a low restaurant floor.

References:
- Google Street View, 2017: the car park east of the building (24.79698 N,
  120.99144 E) and the lane west of it (24.79701 N, 120.99093 E).
- The NLSC orthophoto PHOTO2 (wmts.nlsc.gov.tw), marked 2024, for the roofs.

The tower is a T of nearly blank tiled walls with small windows, stacks of
cement balconies, and coolers on brackets at both sides of them. Its two front
corners are filled by single-storey dining rooms with dark glass below awnings
of red tile. map.svg turns the campus so that real north faces the lower right;
trees hide that side in the photographs, so it repeats the photographed ones.

Plan x runs west along the north side and d runs south into the building, both
in art pixels from the north-east corner.
"""
import pygame

from ..block_art import same_outline, tiles
from ..plan_canvas import tone
from ..yard_art import YardHouse, cooler, pipe, plaster, streaks, window


# Traced corners from building_art._rings, in order along the outline.
OUTLINE = (
    (101.0, 0), (1.0, 74.0), (63.5, 155.5), (94.5, 131.0), (100.0, 138.0), (139.5, 108.5), (133.5, 101.0),
    (161.0, 81.5),
)

# Plan stations read off the orthophoto.
FRONT = 39.4, 89.3    # The leg of the T lies between these x,
BAR = 50              # ... and its bar beyond this d.

STOREY = 11
FLOORS = 7
LEG_TOP = FLOORS*STOREY+6
BAR_TOP = FLOORS*STOREY+3
WING = 14

TILE = ("#cdc9be", "#c5c1b6", "#d8d4ca", "#b3afa4")
BALCONY = "#9d9a92"
BALCONY_LIT = "#b5b2a9"
COPING = "#e0ddd3"
RIM_SHADE = "#99958b"
FOOT = "#848077"
FRAME = "#3b3d3e"
GLASS_FRAME = "#5d5a55"
SILL = "#dad7cd"
AWNING = "#b4483a"
AWNING_RIB = "#8f3429"
AWNING_LIT = "#cf6a55"

WHITE = "#ece7dc"
WHITE_FLECKS = ("#f5f1e7", "#ded8cb", "#d2cabb")
DARK = "#626366"
DARK_FLECKS = ("#6c6d70", "#58595c", "#76766f")
PALE = "#a39d91"
PALE_FLECKS = ("#aea89c", "#979185", "#8b867b")
GREENISH = "#7f8d80"
CREAM = "#f0dcb8"
CREAM_SIDE = "#bfab88"
SKYLIGHT = "#45494b"


def second_guest_house_props(shape, rings, mask):
    """Build 第二招待所 on its outline; [] if the footprint has changed."""
    return _GuestHouse(shape, mask).build() if same_outline(rings, OUTLINE) else []


# -- Elevations -------------------------------------------------------------

def _rows(top):
    """(floor, top row of its windows) for the bedroom floors, from the lowest."""
    return [(floor, top-(floor+1)*STOREY+3) for floor in range(1, FLOORS)]


def _dining(wall, x, w, rng):
    """A band of dark glass along the ground floor."""
    top = wall.get_height()-WING
    window(wall, x, top+4, w, 7, rng, GLASS_FRAME, SILL, leaf=4)
    wall.fill((40, 46, 50), (x+1, top+5, w-2, 2))


def _balcony(wall, x, w, y, rng):
    """A cement tray with a cooler on both sides of its door."""
    window(wall, x+2, y-1, w-4, 5, rng, FRAME)
    wall.fill(BALCONY_LIT, (x, y+3, w, 1))
    wall.fill(BALCONY, (x, y+4, w, 2))
    wall.fill(tone(BALCONY, .84), (x+1, y+6, w-2, 1))           # The tray narrows downwards.
    if rng.random() < .75:
        cooler(wall, x-3, y)
    if rng.random() < .75:
        cooler(wall, x+w-1, y)


def _bedrooms(top, stacks, slots=()):
    """Tiled wall with balcony ``stacks`` and small windows, at shares of its width."""
    def texture(width, rng):
        wall = plaster(width, top, rng, TILE, COPING, FOOT, 22, 12)
        for floor, y in _rows(top):
            wall.fill(tone(TILE[3], .98), (0, y+7, width, 1))
            for share in slots:
                window(wall, round(width*share)-2, y, 4, 4, rng, FRAME)
            for share in stacks:
                _balcony(wall, round(width*share)-5, 10, y, rng)
        for share in slots:
            streaks(wall, round(width*share)-2, 12, 4, 8, rng, TILE[3])
        _dining(wall, 2, width-4, rng)
        pipe(wall, width-3, "#dedbd2", 3)
        return wall
    return texture


def _upper(top, stack):
    """What shows of a wall above the roof of a dining room."""
    whole = _bedrooms(top, stack)

    def texture(width, rng):
        return whole(width, rng).subsurface((0, 0, width, top-WING)).copy()
    return texture


def _side(height):
    """A blank tiled wall with a pipe."""
    def texture(width, rng):
        wall = tiles(width, height, rng, TILE, 22)
        streaks(wall, 0, 1, width, 10, rng, TILE[3])
        wall.fill(COPING, (0, 0, width, 1))
        for y in range(height-STOREY, 4, -STOREY):
            wall.fill(tone(TILE[3], .98), (0, y, width, 1))
            if width > 20:
                window(wall, width//3, y+3, 4, 4, rng, FRAME)
                window(wall, width*3//4, y+3, 3, 3, rng, FRAME)
        return wall
    return texture


def _restaurant(width, rng):
    wall = plaster(width, WING, rng, TILE, COPING, FOOT, 22, 3)
    _dining(wall, 1, width-2, rng)
    return wall


# -- The building -----------------------------------------------------------

class _GuestHouse(YardHouse):
    OUTLINE = OUTLINE
    TOP = LEG_TOP
    SEAL = TILE[1]

    def __init__(self, shape, mask):
        super().__init__(shape, mask, OUTLINE[2], OUTLINE[7], 103)
        (x0, x1), back, far = FRONT, BAR, 300
        self.roofs = self.share(
            east=((-far, -far), (x0, -far), (x0, back), (-far, back)),
            west=((x1, -far), (far, -far), (far, back), (x1, back)),
            leg=((x0, -far), (x1, -far), (x1, back), (x0, back)),
            bar=())

    def heights(self):
        tops = {"east": WING, "west": WING, "leg": LEG_TOP, "bar": BAR_TOP}
        return [(self.roofs[name], z) for name, z in tops.items()]

    def build(self):
        """Paint from the nearest piece to the farthest, each behind the last."""
        self.dining_room("east", (3, 36, 14, 44))
        self.leg()
        self.dining_room("west", (94, 117, 14, 38))
        self.bar()
        self.seal(self.heights(), self.SEAL)
        return self.canvas.props

    def awning(self, a, b):
        """Red tiles that slope out over the glass from plan point a to b."""
        c = self.canvas
        a, b = pygame.Vector2(a), pygame.Vector2(b)
        out = (b-a).normalize().rotate(-90)*2
        high = [(*p, WING-1) for p in (a, b)]
        low = [(*(p+out), WING-3) for p in (a, b)]
        c.face(AWNING, high[0], high[1], low[1], low[0])
        count = max(2, round(a.distance_to(b)/3))
        for k in range(count+1):
            p = a.lerp(b, k/count)
            c.line(AWNING_RIB, (*p, WING-1), (*(p+out), WING-3))
        c.line(AWNING_LIT, *high)
        self.emit(c.flush_wall, a, b)

    def dining_room(self, name, light):
        c, roof, z, v = self.canvas, self.roofs[name], WING, OUTLINE
        right = self.plan(v[7])
        if name == "east":
            self.awning((0, 47), (0, 3))
            walls = ((self.plan(v[2]), self.plan(v[3]), 1), ((0, BAR), self.plan(v[2]), self.STEEP))
        else:
            self.awning((FRONT[1]+1, 1), (FRONT[1]+19, .5))
            walls = (((FRONT[1], 1.2), right, 1),)
        self.deck(roof, z, PALE, PALE_FLECKS, 9)
        x0, x1, d0, d1 = light                                  # A dark roof light over the tables.
        self.slab(COPING, x0-1, x1+1, d0+8, d1-8, z)
        self.slab(SKYLIGHT, x0, x1, d0+9, d1-9, z)
        c.clip(roof, z)
        self.roofline(roof, z, COPING, RIM_SHADE, self.roofs["leg"], self.roofs["bar"], width=1)
        self.emit(c.flush_roof, z)
        for a, b, light in walls:
            self.stand(a, b, _restaurant, z, light)

    def leg(self):
        c, roof, z, v = self.canvas, self.roofs["leg"], LEG_TOP, [self.plan(p) for p in OUTLINE]
        self.box(60, 68, 16, 24, z, 4, WHITE_FLECKS[0], RIM_SHADE, WHITE_FLECKS[2])
        self.emit(c.flush_object, 60, 16, "building-roof")
        self.deck(roof, z, WHITE, WHITE_FLECKS, 10)
        self.blotch(72, 30, z, 6, (PALE, *WHITE_FLECKS[1:]), 40)
        c.clip(roof, z)
        self.roofline(roof, z, COPING, RIM_SHADE, width=2)
        self.emit(c.flush_roof, z)
        self.stand(v[4], v[5], _bedrooms(z, (.5,), (.18, .84)), z)
        self.stand(v[3], v[4], _side(z), z, self.STEEP)
        self.stand((FRONT[0], BAR), v[3], _side(z-WING), z, self.STEEP, WING)

    def bar(self):
        c, roof, z = self.canvas, self.roofs["bar"], BAR_TOP
        (x0, x1), back, right = FRONT, BAR, self.width
        self.box(44, 80, 62, 88, z, 8, PALE, RIM_SHADE, DARK_FLECKS[1])
        self.emit(c.flush_object, 44, 62, "building-roof")
        self.box(108, 119, 54, 72, z, 3, CREAM, CREAM_SIDE, DARK_FLECKS[1])
        self.emit(c.flush_object, 108, 54, "building-roof")
        self.deck(roof, z, DARK, DARK_FLECKS, 10)
        self.slab(GREENISH, 92, 119, 74, 98, z)
        self.blotch(20, 76, z, 6, PALE_FLECKS, 30)
        c.clip(roof, z)
        self.roofline(roof, z, COPING, RIM_SHADE, self.roofs["leg"], width=2)
        self.emit(c.flush_roof, z)
        self.stand((0, back), (x0, back), _upper(z, (.3, .74)), z, 1, WING)
        self.stand((x1, back), (right, back), _upper(z, (.5,)), z, 1, WING)
        self.stand(self.plan(OUTLINE[1]), (0, back), _bedrooms(z, (.5,), (.14, .86)), z, self.STEEP)
