"""Campus food court, modelled in native art pixels.

Front elevation: https://yushan.site.nthu.edu.tw/p/412-1518-17642.php?Lang=zh-tw
Canopy and LED: https://www.dcard.tw/f/ncku/p/258087862
The roof equipment and side elevation are stylised for the overhead view.
"""
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


WHITE = "#fff9e6"
STEEL = "#657477"
INK = "#283740"
HEIGHT = 40
PAD = 48

# Keep each character upright even on the diagonal wall.
LETTERS = {
    "清": (21, 7, 23, 5, 23),
    "華": (10, 31, 14, 31, 4),
    "小": (4, 4, 21, 21, 12),
    "吃": (2, 31, 21, 26, 3),
    "部": (11, 29, 11, 29, 10),
}
LED = {
    "清": (78, 4, 95, 0, 46, 78, 74),
    "華": (36, 127, 42, 127, 42, 127, 8),
    "大": (8, 8, 127, 8, 20, 34, 65),
    "學": (85, 107, 127, 65, 28, 127, 8),
    "小": (8, 8, 42, 42, 73, 8, 24),
    "吃": (4, 119, 88, 87, 82, 117, 7),
    "部": (39, 125, 86, 125, 5, 119, 116),
}


def foodcourt_props(shape, rings):
    # Use the long southwest wall as a local axis, independent of path order.
    # x runs across the front, d into the hall, z up from the pavement.
    if len(rings) != 2:
        return []
    hall, annex = sorted(rings, key=len, reverse=True)
    a, b = max(zip(hall, hall[1:]+hall[:1]), key=lambda edge: edge[0].distance_to(edge[1]))
    if a.y < b.y:
        a, b = b, a
    back = (b-a)/212
    right = back.rotate(92)
    if not 210 < a.distance_to(b) < 214 or len(annex) != 4:
        return []
    if (min(p.distance_to(a+55*right-12*back) for p in hall) > 4 or
            min(p.distance_to(a+136*right+5*back) for p in hall) > 4):
        return []
    model = _FoodCourt(shape, a, right, back)
    model.annex(annex)
    model.side()
    model.entrance()
    model.emit()
    model.roof()
    model.emit(roof=True)
    return model.props


class _FoodCourt:
    def __init__(self, shape, origin, right, back):
        self.shape = shape
        self.origin, self.right, self.back = origin, right, back
        self.ink = pygame.Surface((shape.bounds.w*ART_SCALE+2*PAD,
                                   shape.bounds.h*ART_SCALE+2*PAD), pygame.SRCALPHA)
        self.props = []
        self.rng = Random(seed_for(shape.id))

    def point(self, x, d, z=0):
        p = self.origin + x*self.right + d*self.back
        return round(p.x)+PAD, round(p.y-z)+PAD

    def line(self, color, start, end, width=1):
        pygame.draw.line(self.ink, color, self.point(*start), self.point(*end), width)

    def face(self, color, *vertices):
        pygame.draw.polygon(self.ink, color, [self.point(*p) for p in vertices])

    def slab(self, color, x, d, w, length, z):
        self.face(color, (x, d, z), (x+w, d, z), (x+w, d+length, z), (x, d+length, z))

    def emit(self, roof=False):
        # Cut the finished facade into narrow columns and the roof into rows.
        # Both sort at ground level and share the campus occlusion group.
        bounds = self.ink.get_bounding_rect()
        offset = pygame.Vector2(self.shape.bounds.topleft)*ART_SCALE - (PAD, PAD)
        if roof:
            slices = (pygame.Rect(bounds.left, y, bounds.w, min(3, bounds.bottom-y))
                      for y in range(bounds.top, bounds.bottom, 3))
        else:
            slices = (pygame.Rect(x, bounds.top, min(4, bounds.right-x), bounds.h)
                      for x in range(bounds.left, bounds.right, 4))
        for rect in slices:
            box = self.ink.subsurface(rect).get_bounding_rect().move(rect.topleft)
            if box:
                world = box.move(offset)
                depth = (world.bottom + (HEIGHT if roof else 0))/ART_SCALE
                self.props.append(Prop(self.ink.subsurface(box).copy(), world, depth,
                                       "building-roof" if roof else "building-wall",
                                       ("building", self.shape.id)))
        self.ink.fill(0, bounds)

    def annex(self, ring):
        # Detached service room beside the kitchen.
        left, rear, front, right = [p+(PAD, PAD) for p in sorted(ring, key=lambda p: p.x)]
        up = pygame.Vector2(0, 15)
        for a, b, color in ((left, front, "#99a29f"), (front, right, "#dddac8")):
            pygame.draw.polygon(self.ink, color, [a, b, b-up, a-up])
            pygame.draw.line(self.ink, STEEL, a, b, 2)
            for i in range(3):
                y = (0, 6+2*i)
                pygame.draw.line(self.ink, "#46585b", a.lerp(b, .2)-y, a.lerp(b, .8)-y)
        top = [p-up for p in (left, rear, right, front)]
        pygame.draw.polygon(self.ink, "#8c999c", top)
        pygame.draw.lines(self.ink, WHITE, True, top, 2)
        for i in range(1, 6):
            pygame.draw.line(self.ink, "#b7c3bc", left.lerp(rear, i/6)-up, front.lerp(right, i/6)-up)
        self.emit()

    def side(self):
        def panel(color, d, end, low, high):
            self.face(color, (0, d, low), (0, end, low), (0, end, high), (0, d, high))

        panel("#b6bdb6", 0, 212, 0, HEIGHT)
        panel("#7c8783", 0, 212, 0, 5)
        panel("#889597", 0, 212, 30, 35)
        panel("#d8d9c9", 0, 212, 35, HEIGHT)
        for d in range(9, 205, 14):
            door = d == 177  # 小吃部2
            low = 1 if door else 8
            panel(INK, d, d+11, low, 24)
            panel(self.rng.choice(("#42626a", "#476971", "#52757a")), d+1, d+10, low+1, 22)
            panel("#90a9a3", d+1, d+10, 18, 20)
            panel("#e3c68d", d+2, d+7, 16, 17)
            panel("#374e56", d+5, d+6, low, 23)
            panel("#e4e1cf", d-2, d-1, 5, 28)
            if not door:
                panel("#dbd7bf", d-1, d+12, 7, 8)
                panel("#32484a", d+1, d+10, 10, 12)
                if d in (23, 65, 107, 163):
                    panel("#f5d8a1", d+2, d+6, 11, 16)
                    panel("#c86649", d+2, d+6, 14, 15)
        for d in (4, 75, 146, 208):
            panel(STEEL, d, d+2, 1, 31)
            panel("#d8d8c8", d, d+1, 1, 31)
        self.slab("#667879", -6, 174, 6, 17, 23)
        self.slab("#dfe3d7", -6, 174, 6, 17, 25)

    def letter(self, glyph, x, y, color):
        for row, bits in enumerate(glyph):
            for col in range(len(glyph)):
                if bits & (1 << (len(glyph)-1-col)):
                    self.ink.set_at((x+col, y+row), color)

    def entrance(self):
        def panel(color, x, end, low, high):
            self.face(color, (x, 5, low), (end, 5, low), (end, 5, high), (x, 5, high))

        panel("#e6e2d2", 0, 136, 0, HEIGHT)
        panel("#a09b8f", 0, 136, 0, 6)
        panel("#c6c5b9", 0, 136, 31, 35)
        panel(WHITE, 0, 136, 36, HEIGHT)
        panel("#97998e", 0, 136, 35, 35)
        for x in (5, 103, 131):
            panel("#b0b1a6", x, x+1, 5, 30)
            panel(WHITE, x+1, x+2, 5, 30)
        for x, word, top in ((16, "小吃部", 26), (25, "清華", 27)):
            u, v = self.point(x, 5, top)
            for i, char in enumerate(word):
                self.letter(LETTERS[char], u+1, v+i*6+1, "#76654d")
                self.letter(LETTERS[char], u, v+i*6, "#c39543")

        # Three glazed bays, pale mullions, glimpses of lights and posters.
        panel("#b0ad9e", 40, 95, 6, 24)
        for x in (42, 60, 78):
            panel("#202e37", x, x+15, 6, 23)
            panel("#36525a", x+1, x+14, 7, 18)
            panel("#567479", x+1, x+14, 12, 15)
            panel("#ffdf92", x+2, x+10, 16, 16)
            panel(INK, x+7, x+8, 6, 20)
            panel("#afbab0", x, x+15, 10, 10)
            panel(WHITE, x-2, x-1, 6, 22)
            if x != 60:
                panel("#f7e4b2", x+4, x+9, 12, 17)
                panel("#c36349", x+4, x+9, 15, 16)
        panel("#202330", 29, 106, 26, 39)
        panel("#ba5252", 30, 105, 38, 38)
        panel("#9a4650", 30, 105, 27, 27)
        colors = ("#ffb865", "#d3ea86", "#7ce0ca", "#5fe9d5", "#8eb5ff", "#ac9bff", "#ed8ee6")
        for i, (char, color) in enumerate(zip("清華大學小吃部", colors)):
            u, v = self.point(32+i*10.25, 5, 32)
            self.letter(LED[char], u, v-6, color)
        # Comb-like white canopy projects from the wall below the LED.
        self.slab("#84867f", 38, 1, 59, 4, 24)
        for x in range(38, 98, 3):
            self.line("#6b7372", (x, 5, 24), (x, 0, 24), 2)
            self.line(WHITE, (x, 5, 25), (x, 0, 25))
        self.landing()

    def landing(self):
        # Raised deck, the steps at 小吃部3, and the ramp to the right.
        self.face("#877568", (0, 0), (55, 0), (55, 0, 6), (0, 0, 6))
        self.slab("#d5c4aa", 0, 0, 82, 5, 6)
        self.face("#7a5444", (20, -11), (55, -11), (55, -11, 6), (20, -11, 6))
        self.face("#5c4a43", (20, -11), (20, 0), (20, 0, 6), (20, -11, 6))
        self.slab("#b58f71", 20, -11, 35, 11, 6)
        for d in (-9, -6, -3):
            self.line("#926e57", (20, d, 6), (55, d, 6))
        for i in range(8):
            d, z = -13+i*2, i*.8
            self.slab("#c1aa96", 55, d, 26, 2, z)
            self.line("#776f6a", (55, d, z), (81, d, z))
            self.line("#f5e4ca", (55, d+1, z), (81, d+1, z))
        self.face("#ad8d7c", (81, -4), (136, -4), (81, -4, 6))
        self.face("#dfcbb5", (81, -4, 6), (136, -4), (136, 5), (81, 5, 6))

        def rail(start, end, count):
            a, b = pygame.Vector3(start), pygame.Vector3(end)
            for i in range(count+1):
                p = a.lerp(b, i/count)
                self.line(STEEL, p, p+(0, 0, 6), 2)
                self.line("#d5e5e2", p, p+(0, 0, 6))
            self.line(STEEL, a+(0, 0, 5), b+(0, 0, 5), 2)
            self.line(WHITE, a+(0, 0, 6), b+(0, 0, 6))

        rail((21, -11, 6), (53, -11, 6), 5)
        # A framed menu board and greenery along the wooden deck.
        self.face(INK, (23, -10, 6), (39, -10, 6), (39, -10, 18), (23, -10, 18))
        for i, color in enumerate(("#d68a43", "#b74c3c", "#f4c268",
                                   "#b94936", "#eda254", "#cc6f41")):
            x, z = 24+5*(i%3), 8+4*(i//3)
            self.line("#fce5ac", (x, -10, z+3), (x+3, -10, z+3))
            self.line(color, (x, -10, z+1), (x+3, -10, z+1), 3)
        for x in range(21, 53, 2):
            z = self.rng.randint(3, 5)
            pygame.draw.circle(self.ink, "#415744", self.point(x, -12, z), 3)
            leaf = self.rng.choice(("#809b54", "#98a956", "#5e834b"))
            pygame.draw.circle(self.ink, leaf, self.point(x, -12, z+2), 2)
        rail((82, -4, 6), (136, -4, 0), 8)
        for x in (54, 82):
            rail((x, -13, 0), (x, 2, 6), 3)

    def roof(self):
        h = HEIGHT
        plan = [(0, 5), (136, 5), (135, 123), (145, 123), (143, 205),
                (117, 205), (117, 212), (0, 212)]
        self.face("#b8b7a9", *((x, d, h) for x, d in plan))
        for d in range(12, 207, 12):
            self.line("#acae9f", (2, d, h), (133, d, h))
        for x in range(12, 135, 12):
            self.line("#b1b2a4", (x, 7, h), (x, 203, h))
        for _ in range(300):
            x, d = self.rng.randrange(5, 131), self.rng.randrange(9, 201)
            self.line(self.rng.choice(("#a8ab9e", "#c9c7b4")), (x, d, h), (x+2, d, h))
        for a, b in zip(plan, plan[1:]+plan[:1]):
            self.line("#747f7f", (*a, h), (*b, h), 4)
            self.line("#e8e7d7", (*a, h+1), (*b, h+1), 3)
            self.line(WHITE, (*a, h+2), (*b, h+2))

        # Shallow folded metal over the dining hall, leaving a service walk.
        self.slab("#858f8b", 10, 39, 91, 152, h)
        self.face("#758486", (12, 43, h), (98, 43, h), (98, 43, h+3),
                  (55, 43, h+8), (12, 43, h+3))
        self.face("#89999a", (12, 43, h+3), (55, 43, h+8),
                  (55, 193, h+8), (12, 193, h+3))
        self.face("#a5b4b0", (55, 43, h+8), (98, 43, h+3),
                  (98, 193, h+3), (55, 193, h+8))
        for x in range(13, 99, 5):
            z = h+8-abs(x-55)*5/43
            self.line("#748689" if x < 55 else "#8b9b99", (x, 43, z), (x, 193, z))
            self.line("#a9b8b5" if x < 55 else "#c6cdc0", (x+1, 43, z), (x+1, 193, z))
        for d in (43, 93, 143, 193):
            self.line("#647576", (12, d, h+3), (55, d, h+8))
            self.line("#7d8e8c", (55, d, h+8), (98, d, h+3))
        self.line("#e1e1ce", (55, 43, h+8), (55, 193, h+8), 2)

        # Ducts lead to a row of paired kitchen fans.
        self.line(STEEL, (121, 30, h), (121, 191, h), 4)
        self.line("#e4ddc5", (121, 30, h+1), (121, 191, h+1), 2)
        for d in (49, 73, 107, 131, 165):
            self.line(STEEL, (95, d+5, h), (121, d+5, h), 5)
            self.line("#d8d9c9", (95, d+5, h+2), (121, d+5, h+2), 4)
            self.slab("#848d84", 102, d-3, 17, 13, h)
            self.slab(STEEL, 104, d, 16, 10, h+1)
            self.slab("#e1e1ce", 104, d, 16, 10, h+4)
            for x in (108, 116):
                center = self.point(x, d+5, h+4)
                pygame.draw.circle(self.ink, "#566467", center, 3)
                pygame.draw.circle(self.ink, "#96a3a3", center, 1)
        self.line(STEEL, (39, 30, h), (121, 30, h), 3)
        self.line("#e3e2cf", (39, 30, h+1), (121, 30, h+1))
        for x, d in ((74, 27), (58, 27)):
            self.tank(x, d)

    def tank(self, x, d):
        self.slab("#828c87", x-10, d-12, 15, 17, HEIGHT)
        u, v = self.point(x, d, HEIGHT)
        for i, color in enumerate(("#566569", "#879599", "#c0cccc", "#eff1df", "#b9c6c3",
                                   "#92a4a5", "#65777a")):
            self.ink.fill(color, (u-7+2*i, v-13, 2, 14))
        for y in (v-10, v-5, v):
            pygame.draw.line(self.ink, STEEL, (u-7, y), (u+6, y))
            pygame.draw.line(self.ink, "#d8dfd5", (u-5, y-1), (u+3, y-1))
        pygame.draw.ellipse(self.ink, STEEL, (u-7, v-17, 14, 7))
        pygame.draw.ellipse(self.ink, "#d9e0d6", (u-6, v-17, 12, 6))
        self.ink.fill("#768686", (u-2, v-17, 4, 3))
