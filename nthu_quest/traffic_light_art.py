"""The signal posts in front of 小吃部: grey masts, dark heads and lit lamps.

After the press photographs of October and December 2026 and visitors' photo
spheres of the same autumn: galvanised masts on yellow feet with hazard stripes,
lying heads on long arms over the road, standing heads on the plain posts, and a
walkers' sign with a red or green figure above the seconds left.

Each post is one short stroke in the 圍欄障壁 layer. It begins at the foot and
points to the side that the arm and the walkers' sign reach out to.
"""
from functools import lru_cache

import pygame

from .art_types import ART_SCALE, Prop

ARMED = "紅綠燈橫桿"
POSTS = ("紅綠燈", ARMED)

RED, YELLOW, GREEN = "#ff4b3e", "#ffc93f", "#4be08c"
UNLIT = "#4b2521", "#4a3c1c", "#1d4633"
FRAME, FACE = "#141b1a", "#23302d"
SHADOW = (30, 38, 34, 75)

SIZE = 78, 66                    # Room on both sides, so the foot stays in the middle.
FOOT = SIZE[0]//2, SIZE[1]-4
TALL = 56, 46                    # The mast with an arm, and without.
ARM = 30
SIGN = 34                        # Height of the walkers' sign above the ground.

STANDING = (".#.", "###", ".#.", ".#.", "#.#", "#.#")
WALKING = (".#.", "##.", ".##", ".#.", "#.#", "#..")
DIGITS = (("111", "101", "101", "101", "111"), ("010", "110", "010", "010", "111"),
          ("111", "001", "111", "100", "111"), ("111", "001", "111", "001", "111"),
          ("101", "101", "111", "001", "001"), ("111", "100", "111", "001", "111"),
          ("111", "100", "111", "101", "111"), ("111", "001", "001", "001", "001"),
          ("111", "101", "111", "101", "111"), ("111", "101", "111", "001", "111"))


def _stamp(image, rows, x, y, color):
    for j, row in enumerate(rows):
        for i, ink in enumerate(row):
            if ink in "#1":
                image.fill(color, (x+i, y+j, 1, 1))


def _lamps(armed, toward):
    """Top left corners of the cars' red, yellow and green lamps."""
    x, ground = FOOT
    if armed:
        left = x-ARM-3 if toward < 0 else x+ARM-9
        return [(left+1+4*k, ground-TALL[0]+5) for k in range(3)]
    return [(x-1, ground-TALL[1]+4*k) for k in range(3)]


def _sign(toward):
    x, ground = FOOT
    return (x+3 if toward > 0 else x-11), ground-SIGN


@lru_cache(maxsize=4)
def _post(armed, toward):
    image = pygame.Surface(SIZE, pygame.SRCALPHA)
    x, ground = FOOT
    top = ground-TALL[0 if armed else 1]
    pygame.draw.ellipse(image, SHADOW, (x-5, ground-2, 13, 5))
    image.fill("#c99a1e", (x-3, ground-2, 7, 3))
    image.fill("#e8bf3c", (x-3, ground-3, 7, 1))
    for color, left, width in (("#8b9496", -1, 3), ("#c4cacb", -1, 1), ("#6d7678", 1, 1)):
        image.fill(color, (x+left, top, width, ground-top-2))
    for k in range(12):
        image.fill("#e2b32a" if k//2 % 2 else "#20262a", (x-1, ground-4-k, 3, 1))
    if armed:
        near, far = sorted((x+toward*2, x+toward*(ARM+1)))
        image.fill("#c4cacb", (near, top+2, far-near+1, 1))
        image.fill("#7c8587", (near, top+3, far-near+1, 1))
        pygame.draw.line(image, "#8b9496", (x+toward*2, top+9), (x+toward*7, top+4))
    lamps = _lamps(armed, toward)
    head = pygame.Rect(*lamps[0], 1, 1).union((*lamps[2], 3, 3)).inflate(2, 2)
    image.fill(FRAME, head.inflate(2, 2))
    image.fill(FACE, head)
    for corner, color in zip(lamps, UNLIT):
        image.fill(color, (*corner, 3, 3))
    left, upper = _sign(toward)
    image.fill(FRAME, (left-1, upper-1, 11, 17))
    image.fill("#1d2625", (left, upper, 9, 15))
    return image


@lru_cache(maxsize=256)
def _light(armed, toward, cars, walkers, seconds):
    """What shines on the post right now, on the same canvas."""
    image = pygame.Surface(SIZE, pygame.SRCALPHA)
    names = ("red", "yellow", "green")
    corner = _lamps(armed, toward)[names.index(cars)]
    image.fill((RED, YELLOW, GREEN)[names.index(cars)], (*corner, 3, 3))
    image.fill("#fff6e4", (*corner, 1, 1))
    left, upper = _sign(toward)
    color, figure = (RED, STANDING) if walkers == "red" else (GREEN, WALKING)
    _stamp(image, figure, left+3, upper+1, color)
    if seconds is not None:
        for k, digit in enumerate(f"{seconds:02d}"[-2:]):
            _stamp(image, DIGITS[int(digit)], left+1+4*k, upper+9, color)
    return image


def _placed(image, shape):
    """Stand the canvas on the stroke's first point, sorted like other street furniture."""
    foot = shape.bounds.bottom-1
    corner = round(shape.lines[0][0][0][0]*ART_SCALE)-FOOT[0], foot*ART_SCALE-FOOT[1]
    return Prop(image, image.get_rect(topleft=corner), float(foot), "street", ("street", shape.id))


def _toward(shape):
    first, last = shape.lines[0][0][0], shape.lines[0][0][-1]
    return 1 if last[0] >= first[0] else -1


def signal_post(shape):
    """The post itself, with every lamp out."""
    return [_placed(_post(shape.name == ARMED, _toward(shape)), shape)]


def signal_light(shape, cars="red", walkers="green", seconds=None):
    """The lit lamps of one post. It shares the post's id, so both fade together."""
    return _placed(_light(shape.name == ARMED, _toward(shape), cars, walkers, seconds), shape)
