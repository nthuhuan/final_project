"""Flat concrete roofs of the dormitory quarter, laid out in each roof's own plan.

Reference: the NLSC orthophoto (PHOTO2025, marked 2024), turned into every
building's frame. Water tanks, painted membranes, drying galleries, vents and
solar panels stand where the photograph shows them; their heights are guessed.
u runs along the building, v across it and z up from the deck, in art pixels.
"""
import math

import pygame

from .plan_canvas import rim, tone


CONCRETE = "#8b8983"
BROWN = "#918b80"            # The older, warmer decks of 誠齋 and 義齋.
MOSS = "#747a6d"             # 水木生活中心, dark with algae.
CREAM = "#e6ddcb"
PALE = "#b4b8b4"             # A grey membrane.
WHITE = "#efece2"            # A fresh white one.
COPING = "#d3d1c7"
CANVAS = "#c9c690"           # Yellowed translucent sheets over the drying yards.
GLASS_GREEN = "#6fa89b"
SOLAR = "#3b4560"


class FlatRoof:
    def __init__(self, size, origin, along, rng, *, inward=1, base=CONCRETE, stains=1.0):
        """``along`` points along u; v turns 90 degrees from it, clockwise on screen."""
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        self.origin = pygame.Vector2(origin)
        self.along = pygame.Vector2(along).normalize()
        self.across = self.along.rotate(90)*inward
        self.rng = rng
        self.image.fill(base)
        width, height = size
        for _ in range(round(width*height/950*stains)):      # Old puddles dry in broad patches.
            x, y = rng.randrange(width), rng.randrange(height)
            color = tone(base, rng.choice((.93, .95, 1.05)))
            for _ in range(22):
                self.image.fill(color, (round(rng.gauss(x, 9)), round(rng.gauss(y, 5)), rng.randint(2, 6), 1))
        for _ in range(width*height//45):
            self.image.fill(tone(base, rng.choice((.88, .94, 1.08))),
                            (rng.randrange(width), rng.randrange(height), rng.randint(1, 2), 1))

    def point(self, u, v, z=0):
        p = self.origin+self.along*u+self.across*v
        return round(p.x), round(p.y-z)

    def line(self, color, a, b, width=1):
        pygame.draw.line(self.image, color, self.point(*a), self.point(*b), width)

    def corners(self, u, v, w, d, z=0):
        return [self.point(u, v, z), self.point(u+w, v, z), self.point(u+w, v+d, z), self.point(u, v+d, z)]

    def panel(self, color, u, v, w, d, z=0):
        pygame.draw.polygon(self.image, color, self.corners(u, v, w, d, z))

    def joints(self, color, u, v, w, d, step):
        for k in range(1, math.ceil(w/step)):
            self.line(color, (u+k*step, v), (u+k*step, v+d))
        for k in range(1, math.ceil(d/step)):
            self.line(color, (u, v+k*step), (u+w, v+k*step))

    def membrane(self, color, u, v, w, d):
        """A painted patch of deck with worn edges."""
        self.panel(tone(color, .84), u, v, w, d)
        self.panel(color, u+1, v+1, w-2, d-2)
        for _ in range(round(w*d/55)):
            x, y = self.point(u+self.rng.uniform(2, max(2, w-3)), v+self.rng.uniform(2, max(2, d-3)))
            self.image.fill(tone(color, self.rng.choice((.91, .95, 1.03))), (x, y, self.rng.randint(1, 3), 1))

    def block(self, u, v, w, d, h, lid=PALE, side=COPING, slats=False):
        """A box on the deck: its shadow, the faces that turn to the viewer, its lid."""
        base, top = self.corners(u, v, w, d), self.corners(u, v, w, d, h)
        pygame.draw.polygon(self.image, "#64635f", [(x+max(1, h//2), y+1) for x, y in base])
        middle = pygame.Vector2(self.point(u+w/2, v+d/2))
        for i in range(4):
            a, b = pygame.Vector2(base[i]), pygame.Vector2(base[(i+1) % 4])
            out = (a+b)/2-middle
            if out.y > 0:
                pygame.draw.polygon(self.image, tone(side, .98 if out.x > 0 else .80),
                                    [base[i], base[(i+1) % 4], top[(i+1) % 4], top[i]])
        pygame.draw.polygon(self.image, lid, top)
        pygame.draw.lines(self.image, tone(lid, 1.15), True, top)
        if slats:
            for k in range(1, max(2, round(d/2))):
                self.line(tone(lid, .72), (u+1, v+k*2, h), (u+w-1, v+k*2, h))

    def tank(self, u, v, radius=5, height=7, color="#e0d2ae"):
        """A round water tank with a shallow domed lid."""
        x, y = self.point(u, v)
        flat = max(2, round(radius*.72))
        pygame.draw.ellipse(self.image, "#64635f", (x-radius+2, y-flat+1, radius*2+3, flat*2+1))
        for k in range(-radius, radius+1):
            drop = round(flat*math.sqrt(max(0, 1-(k/(radius+.5))**2)))
            shade = 1.02-.34*(k/radius+.25)**2
            self.image.fill(tone(color, shade*.86), (x+k, y+drop-height, 1, height))
        pygame.draw.ellipse(self.image, tone(color, .95), (x-radius, y-height-flat, radius*2+1, flat*2+1))
        pygame.draw.ellipse(self.image, tone(color, 1.10), (x-radius+1, y-height-flat, radius+2, flat+1))
        self.image.fill(tone(color, .72), (x-1, y-height-flat//2, 2, 2))

    def vents(self, start, stop, v, count, w=5, d=8, h=4, color=WHITE):
        for k in range(count):
            self.block(start+(stop-start)*k/max(1, count-1)-w/2, v, w, d, h, color, color)

    def awning(self, u, v, w, d, color=GLASS_GREEN, pitch=8, z=2):
        """Translucent sheets in a light frame, some of them bleached."""
        self.panel("#5d6b66", u+1, v+2, w, d)
        count = max(1, round(w/pitch))
        for k in range(count):
            left = u+w*k/count
            self.panel(tone(color, self.rng.choice((.86, .94, 1.0, 1.08))), left, v, w/count, d, z)
            self.line(tone(color, .74), (left, v, z), (left, v+d, z))
        self.line(tone(color, 1.3), (u, v, z), (u+w, v, z))
        self.line(tone(color, .66), (u, v+d, z), (u+w, v+d, z))

    def solar(self, u, v, w, d, cell=6, z=3):
        """Dark panels in a pale grid; a few of them catch the sky."""
        self.panel("#55554f", u+2, v+2, w, d)
        self.panel(SOLAR, u, v, w, d, z)
        columns, rows = max(1, round(w/cell)), max(1, round(d/(cell*1.4)))
        for _ in range(columns*rows//5):
            a, b = self.rng.randrange(columns), self.rng.randrange(rows)
            self.panel(self.rng.choice(("#465273", "#344057", "#4e5c80")),
                       u+w*a/columns, v+d*b/rows, w/columns, d/rows, z)
        for k in range(columns+1):
            self.line("#66748f", (u+w*k/columns, v, z), (u+w*k/columns, v+d, z))
        for k in range(rows+1):
            self.line("#8b9cba", (u, v+d*k/rows, z), (u+w, v+d*k/rows, z))

    def kerb(self, *points, z=1, closed=False):
        """A low upstand across the deck, with its shadow below."""
        for lift, color in ((0, "#6d6c67"), (z+1, COPING)):
            pygame.draw.lines(self.image, color, closed, [self.point(u, v, lift) for u, v in points])

    def finish(self, mask, coping=COPING):
        """Trace the parapet along ``mask`` and cut everything beyond it."""
        rim(mask, 2, 4).to_surface(self.image, setcolor="#6b6a66", unsetcolor=None)
        rim(mask, 1, 2).to_surface(self.image, setcolor=tone(coping, .85), unsetcolor=None)
        rim(mask.copy(), 0, 1).to_surface(self.image, setcolor=coping, unsetcolor=None)
        mask.to_surface(self.image, setcolor=None, unsetcolor=(0, 0, 0, 0))
        return self.image
