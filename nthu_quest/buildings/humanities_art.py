"""Humanities and Social Sciences, painted within the existing campus trace.

Ivy and pink brick: https://www.nthu.edu.tw/public/images/img07.jpg
Tower and stairs: https://alumni.site.nthu.edu.tw/var/file/346/1346/img/341317312.jpg
Cantilevers: https://www.houngsheng.com.tw/image/cache/data/20160224165522-825x619.jpg
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


INK = "#384450"
SHADE = "#626c73"
STONE = "#aaa9a1"
LIGHT = "#d6d1bc"
CAP = "#efe5cb"
PINK = "#dda990"
PAD = 72
WALL_HEIGHT = 76


class _College:
    """Bilinear plan coordinates, with verticals kept upright in screen space."""

    def __init__(self, shape, corners):
        self.corners = corners
        self.rng = Random(seed_for(shape.id))
        self.image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE+PAD),
                                    pygame.SRCALPHA)

    def pt(self, x, y, z=0):
        a, b, c, d = self.corners
        p = a.lerp(b, x/392).lerp(c.lerp(d, x/392), y/524)
        return round(p.x), round(p.y-z)+PAD

    def line(self, color, a, b, width=1):
        pygame.draw.line(self.image, color, self.pt(*a), self.pt(*b), width)

    def face(self, color, *points):
        pygame.draw.polygon(self.image, color, [self.pt(*p) for p in points])

    def deck(self, color, x, y, w, d, z):
        self.face(color, (x, y, z), (x+w, y, z), (x+w, y+d, z), (x, y+d, z))

    def front(self, color, x, y, w, z, h):
        self.face(color, (x, y, z), (x+w, y, z), (x+w, y, z+h), (x, y, z+h))

    def block(self, x, y, w, d, base, z, wall, roof, side=SHADE):
        self.face(side, (x, y, base), (x, y+d, base), (x, y+d, z), (x, y, z))
        self.front(wall, x, y+d, w, base, z-base)
        self.deck(roof, x, y, w, d, z)

    def flecks(self, x, y, w, d, z, colors):
        for _ in range(w*d//34):
            u, v = x+self.rng.randrange(w-2), y+self.rng.randrange(d)
            self.line(self.rng.choice(colors), (u, v, z), (u+1, v, z))

    def roof(self, x, y, w, d, z, detail):
        # Sunbleached concrete around a recessed waterproofing membrane.
        self.deck(LIGHT, x, y, w, d, z)
        self.deck(SHADE, x+2, y+2, w-4, d-4, z)
        self.deck("#9c958a", x+5, y+6, w-8, d-9, z)
        for u in range(x+17, x+w-5, 15):
            self.line("#8c857a", (u, y+6, z), (u, y+d-4, z))
        for v in range(y+17, y+d-4, 15):
            self.line("#aaa397", (x+5, v, z), (x+w-4, v, z))
        self.flecks(x+6, y+7, w-10, d-11, z, ("#b7b0a3", "#857e74", "#7f8472"))
        self.line(CAP, (x, y+d, z), (x+w, y+d, z), 2)
        self.line(CAP, (x, y, z), (x, y+d, z))
        if detail == "glass":
            # Short banks of clerestory glazing separated by concrete ribs.
            for v in range(y+16, y+d-32, 37):
                self.deck(SHADE, x+16, v, w-26, 25, z)
                self.block(x+12, v, w-28, 20, z, z+4, INK, "#5d6869")
                for u in range(x+13, x+w-20, 8):
                    self.deck("#8d9c9a", u, v+1, 6, 7, z+4)
                    self.deck("#7c8b8b", u, v+10, 6, 8, z+4)
                    self.line(LIGHT, (u, v, z+4), (u, v+19, z+4))
                for t in (v, v+9, v+19):
                    self.line(LIGHT, (x+12, t, z+4), (x+w-16, t, z+4))
            return
        if detail == "terrace":
            self.deck("#c79d8d", x+6, y+7, w-11, d-12, z)
            for v in range(y+12, y+d-5, 8):
                self.line("#b58b7c", (x+7, v, z), (x+w-5, v, z))
            for u in (x+12, x+w-24):
                self.block(u, y+13, 12, d-26, z, z+5, SHADE, "#54634b")
                for v in range(y+18, y+d-13, 6):
                    self.leaves((u+5, v, z+6), self.rng.randint(4, 6))
            return
        if detail == "ridge":
            for u in range(x+10, x+w-9, 6):
                self.line("#847d73", (u, y+9, z), (u, y+d-8, z), 2)
                self.line("#b9b2a6", (u-1, y+9, z), (u-1, y+d-8, z))
            self.deck(LIGHT, x+5, y+d//2, w-9, 3, z)
            return
        # Raised service core, silver ducts and paired fan grilles.
        self.deck(SHADE, x+12, y+15, 40, 26, z)
        self.block(x+10, y+12, 35, 24, z, z+9, STONE, LIGHT)
        self.deck("#a19b90", x+13, y+15, 29, 18, z+9)
        self.front(INK, x+28, y+36, 11, z+2, 4)
        for u in (x+17, x+33):
            self.line(LIGHT, (u, y+37, z), (u, y+d-14, z), 2)
            self.line(SHADE, (u+2, y+37, z), (u+2, y+d-14, z))
            self.block(u-6, y+d-25, 12, 12, z, z+4, SHADE, LIGHT)
            center = self.pt(u, y+d-19, z+4)
            for radius, tone in ((5, SHADE), (3, INK), (1, STONE)):
                pygame.draw.circle(self.image, tone, center, radius)

    def wing(self, x, y, w, d, floors, detail="service"):
        z = 12*floors+4
        edge = y+d
        self.block(x, y, w, d, 0, z, "#b7aba0", LIGHT, "#88777a")
        for level in range(floors):
            h = level*12
            self.line(INK, (x, y, h+7), (x, edge, h+7), 5)
            self.line(STONE, (x, y, h+11), (x, edge, h+11), 2)
            self.front(SHADE, x, edge, w, h, 2)
            self.front(LIGHT, x, edge, w, h+2, 1)
            for u in range(x+7, x+w-10, 16):
                span = min(14, x+w-u-4)
                self.front(INK, u, edge, span, h+4, 7)
                glass = self.rng.choice(("#68838a", "#759699", "#819fa3", "#b8b29a"))
                self.front(glass, u+1, edge, span-2, h+5, 4)
                self.front("#c3d4c7", u+1, edge, 4, h+8, 1)
                self.front(INK, u+6, edge, 1, h+5, 5)
                if self.rng.random() < .22:
                    self.front(SHADE, u+1, edge, 6, h+1, 4)
                    self.front(LIGHT, u, edge, 6, h+2, 4)
                    self.front(SHADE, u+1, edge, 2, h+3, 2)
        for u in (*range(x, x+w-14, 48), x+w-5):
            self.front("#976f68", u, edge, 5, 0, z)
            self.front(PINK, u, edge, 4, 0, z)
            self.front("#f0c3a3", u, edge, 1, 0, z)
        self.front(SHADE, x, edge, w, z-5, 3)
        self.front(STONE, x, edge, w, z-3, 3)
        self.roof(x, y, w, d, z, detail)

    def leaves(self, pos, radius, shade=False):
        x, y = self.pt(*pos)
        colors = ("#284b40", "#396345", "#547e4a") if shade else (
            "#355940", "#55763d", "#809944", "#aabb5d")
        pygame.draw.circle(self.image, colors[0], (x+1, y+1), radius)
        for _ in range(radius*radius):
            dx = self.rng.randint(-radius, radius)
            dy = self.rng.randint(-radius, radius)
            if dx*dx+dy*dy <= radius*radius:
                color = self.rng.choice(colors[1:] if dy+dx < 0 else colors[:2])
                self.image.fill(color, (x+dx, y+dy, 2, 2))

    def ivy(self, x, y, w, height):
        for u in range(x, x+w, 3):
            top = self.rng.randint(4, height)
            for z in range(4, top, 3):
                self.leaves((u+self.rng.randint(-2, 2), y, z), 3, z < top-6)

    def garden(self):
        # Raised planted court above the lower storey. Its perimeter remains
        # visibly enclosed, since the whole footprint is solid in the map.
        self.block(0, 0, 392, 524, 0, 16, STONE, "#b5b3a4")
        for v in range(160, 460, 10):
            self.line("#a09f95", (0, v, 16), (314, v, 16))
        for u in range(8, 310, 10):
            self.line("#c3beae", (u, 150, 16), (u, 449, 16))
        self.flecks(3, 160, 300, 269, 16, ("#dbcfb8", "#8d928a"))
        for x, y, w, d in ((7, 174, 90, 191), (121, 222, 84, 109),
                           (255, 216, 49, 128), (113, 359, 104, 29)):
            self.block(x, y, w, d, 16, 21, SHADE, LIGHT)
            self.deck("#71874e", x+3, y+3, w-6, d-6, 21)
            self.flecks(x+4, y+4, w-8, d-8, 21, ("#8da657", "#a2ae61", "#586d42"))
            for v in range(y+8, y+d-6, 7):
                for u in (x+8, x+w-8):
                    self.leaves((u, v, 22), self.rng.randint(4, 7))
        for x, y in ((30, 246), (70, 268), (40, 325), (155, 299), (274, 290),
                     (74, 350), (139, 378), (180, 381)):
            self.line("#495943", (x, y, 21), (x+14, y+16, 21), 9)
            self.line("#695645", (x, y, 21), (x, y, 65), 3)
            for h in range(0, 43, 5):
                radius = 13-h//4
                self.leaves((x, y, 31+h), radius, True)
                self.leaves((x-3, y, 34+h), radius//2)

    def tower(self):
        # A pier with slit windows, an open belfry and a folded V crown.
        self.face("#787c74", (176, 346, 17), (216, 346, 17),
                  (249, 380, 17), (211, 380, 17))
        self.block(170, 304, 50, 47, 16, 32, SHADE, LIGHT)
        self.block(176, 310, 36, 36, 32, 135, PINK, STONE, "#996e64")
        for h in range(34, 135, 4):
            self.line("#d7a088", (177, 346, h), (211, 346, h))
            for u in range(179+h%8, 209, 8):
                self.line("#edb69b", (u, 346, h+1), (u, 346, h+3))
        self.front("#efc3a5", 176, 346, 2, 32, 103)
        self.front("#b48678", 209, 346, 3, 32, 103)
        for h in range(38, 119, 18):
            self.front(SHADE, 203, 346, 3, h, 13)
            self.front(INK, 203, 346, 2, h+3, 10)
        self.block(176, 310, 36, 36, 135, 179, STONE, SHADE)
        for u in range(179, 211, 4):
            self.front("#97968f", u, 346, 1, 136, 40)
        self.front(INK, 180, 346, 28, 169, 10)
        self.front(LIGHT, 181, 346, 26, 176, 3)
        for u in (176, 208):
            self.block(u, 313, 4, 33, 169, 186, LIGHT, CAP)
        for u in (186, 199):
            self.block(u, 333, 4, 9, 179, 202, STONE, LIGHT, INK)
        for outer in (171, 217):
            self.face(INK, (outer, 347, 200), (194, 347, 191),
                      (194, 347, 201), (outer, 347, 211))
            self.face(LIGHT if outer < 194 else "#999b99", (outer, 317, 211), (194, 317, 201),
                      (194, 347, 201), (outer, 347, 211))
            for v in range(319, 347, 4):
                self.line(STONE if outer < 194 else "#818584", (outer, v, 211), (194, v, 201))
            self.line(INK, (outer, 317, 211), (outer, 347, 211), 2)
            self.line(CAP, (outer, 317, 211), (194, 317, 201), 2)
            self.line(STONE, (outer, 347, 207), (194, 347, 198), 6)
            self.line(CAP, (outer, 347, 211), (194, 347, 201), 2)
        for radius, color in ((4, STONE), (2, SHADE)):
            pygame.draw.circle(self.image, color, self.pt(194, 347, 199), radius)

    def canopy(self, x, y, w, z):
        # Deep projecting concrete teeth, shaded below the leading edge.
        self.front(INK, x, y+8, w, z-15, 15)
        for u in range(x+3, x+w-2, 8):
            self.line(SHADE, (u+3, y+8, z-15), (u, y+8, z-3), 4)
            self.line(STONE, (u+2, y+8, z-15), (u-1, y+8, z-3), 2)
        self.block(x, y-13, w, 21, z-4, z+3, STONE, LIGHT)
        for u in range(x+4, x+w-4, 8):
            self.line("#b9b6a5", (u, y-12, z+3), (u, y+6, z+3))
        self.line(CAP, (x, y+8, z+3), (x+w, y+8, z+3), 2)

    def stairs(self):
        # Lower library gallery beyond the landing.
        self.block(210, 381, 82, 24, 16, 40, INK, STONE)
        for u in range(215, 287, 12):
            self.front("#567a81", u, 405, 10, 17, 15)
            self.front("#93b8b2", u, 405, 10, 28, 2)
            self.front(SHADE, u+5, 405, 1, 17, 16)
        self.front(LIGHT, 210, 405, 82, 34, 5)
        for u in (210, 246, 287):
            self.front(PINK, u, 405, 5, 16, 18)
        for u in range(213, 292, 9):
            self.line(SHADE, (u, 381, 40), (u, 405, 40), 3)
            self.line(CAP, (u-1, 381, 41), (u-1, 405, 41), 2)
        for i in range(24):
            v = 520-i*4-(10 if i >= 12 else 0)
            h = i*16/23
            self.deck("#969589", 212, v, 78, 4 if i != 12 else 14, h)
            self.line(SHADE, (212, v+3, h), (290, v+3, h), 2)
            self.line(LIGHT, (212, v+1, h), (290, v+1, h))
        for x in (205, 288):
            self.face(STONE, (x, 418, 25), (x+8, 418, 25),
                      (x+8, 524, 9), (x, 524, 9))
            self.front(SHADE, x, 524, 8, 0, 9)
            for i in range(0, 7):
                v, h = 418+i*17, 25-i*2.6
                self.line(INK, (x+4, v, h), (x+4, v, h+6), 2)
            self.line(INK, (x+4, 418, 31), (x+4, 520, 15), 3)
            self.line(CAP, (x+4, 418, 32), (x+4, 520, 16))
        # Red vertical sculpture at the landing.
        for u in (192, 198, 204):
            self.block(u, 404, 4, 7, 16, 41, "#bb4e34", "#f28c57", "#7a3932")

    def paint(self):
        self.garden()
        self.wing(0, 0, 392, 144, 5, "ridge")
        self.block(61, 15, 107, 36, 64, 74, STONE, LIGHT)
        self.deck("#969e9a", 65, 19, 99, 28, 74)
        for u in range(76, 163, 20):
            self.front(SHADE, u, 51, 14, 66, 5)
            for v in range(23, 44, 4):
                self.line(SHADE, (u-4, v, 74), (u+9, v, 74), 2)
        self.deck(SHADE, 12, 178, 125, 12, 16)
        self.deck(SHADE, 165, 201, 112, 14, 16)
        self.wing(9, 36, 121, 144, 4)
        self.wing(161, 53, 108, 149, 4, "glass")
        self.canopy(158, 202, 114, 52)
        self.ivy(13, 180, 55, 40)
        self.wing(299, 82, 93, 242, 5)
        self.wing(293, 320, 99, 97, 5, "terrace")
        self.canopy(278, 417, 114, 64)
        self.tower()
        self.wing(0, 396, 174, 128, 5, "terrace")
        self.wing(55, 394, 71, 92, 6)
        self.ivy(5, 524, 49, 48)
        self.ivy(51, 524, 62, 23)
        self.ivy(136, 524, 32, 39)
        self.block(174, 423, 36, 101, 0, 23, STONE, LIGHT)
        for v in range(431, 519, 7):
            self.leaves((188, v, 24), 7)
        self.stairs()
        self.wing(300, 412, 92, 112, 5, "glass")
        self.canopy(283, 516, 109, 64)
        # Mirror the name wall to the visible side of the steps. The map's
        # foreground tree canopy covers the right-hand corner of the hall.
        self.block(112, 516, 93, 8, 0, 23, "#aaa69b", LIGHT)
        self.front("#797e79", 112, 524, 93, 0, 6)
        self.front(CAP, 112, 524, 93, 22, 1)
        for u in range(114, 202, 5):
            self.leaves((u, 518, 24), 4)
        for i, glyph in enumerate(_SIGN):
            x, y = self.pt(187-i*13, 524, 19)
            for row, bits in enumerate(glyph):
                for col in range(9):
                    if bits & (256 >> col):
                        self.image.set_at((x+col, y+row), "#38383a")


# Right-to-left inscription on the retaining wall, independent of system fonts.
_SIGN = (
    (16, 16, 16, 16, 40, 40, 68, 130, 257),  # 人
    (32, 16, 511, 68, 68, 40, 16, 108, 387),  # 文
    (144, 80, 464, 80, 191, 336, 208, 144, 191),  # 社
    (16, 108, 387, 254, 170, 254, 124, 68, 124),  # 會
    (170, 212, 170, 511, 257, 124, 8, 511, 48),  # 學
    (456, 319, 353, 350, 448, 319, 340, 340, 293),  # 院
)


def humanities_props(shape, rings):
    if len(rings) != 1 or len(rings[0]) != 4:
        return []
    back_left, back_right, front_left, front_right = sorted(rings[0], key=lambda p: p.y)
    if not (380 < back_right.x-back_left.x < 400 and 385 < front_right.x-front_left.x < 405
            and 510 < front_left.y-back_left.y < 535 and 510 < front_right.y-back_right.y < 535):
        return []
    college = _College(shape, (back_left, back_right, front_left, front_right))
    college.paint()
    image = college.image
    props = []

    def emit(rect, foot, kind):
        world = rect.move(shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE-PAD)
        props.append(Prop(image.subsurface(rect).copy(), world,
                          shape.bounds.y+(foot-PAD)/ART_SCALE, kind, ("building", shape.id)))

    # Split the already composited painting once, so translucent occlusion
    # never exposes hidden walls. The lowest pixels follow the sloping base.
    panels = []
    for x in range(image.get_width()):
        col = image.subsurface((x, 0, 1, image.get_height())).get_bounding_rect()
        if col:
            if panels and panels[-1].right == x and panels[-1].bottom == col.bottom:
                panels[-1].width += 1
            else:
                h = min(WALL_HEIGHT, col.bottom)
                panels.append(pygame.Rect(x, col.bottom-h, 1, h))
    for panel in panels:
        emit(panel, panel.bottom-1, "building-wall")
        image.fill(0, panel)
    for y in range(0, image.get_height(), 4):
        row = image.subsurface((0, y, image.get_width(), min(4, image.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(box.move(0, y), y+box.bottom+WALL_HEIGHT, "building-roof")
    return props
