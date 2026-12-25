"""Room 103 seen from the side, the stage of the opening and the ending.

The stage is 160 x 90 art pixels, a little over ten screen pixels each, with the
walkers of the game standing on its floor. Morning and night share one drawing.
"""
from functools import lru_cache
import math
from random import Random

import pygame

from .player_art import character_frame

SIZE = WIDTH, HEIGHT = 160, 90
FLOOR = 77  # Feet stand on this row.
LADDER = 66  # Its middle.
MATTRESS = 43  # Height of the bunk.
TUBE = 81, 11
DESK_LAMP = 30, 57

WOOD, WOOD_LIGHT, WOOD_DARK = "#a8704a", "#c89a6b", "#8c5c3d"
QUILT, QUILT_LIGHT, QUILT_DARK = "#4d3f86", "#6a58ad", "#443877"
PILLOW, PILLOW_SHADE = "#f7f3e8", "#d9d4c4"
METAL, METAL_DARK = "#e2e8dc", "#b6c0b0"
# The walkers always wear their backpack. In bed the hoodie shows instead.
PACK = {(0x74, 0xcf, 0xab): "#a064d1", (0x39, 0x92, 0x81): "#763ba5", (0x24, 0x60, 0x61): "#482767",
        (0x19, 0x38, 0x44): "#482767", (0xff, 0xe3, 0x71): "#763ba5", (0xf1, 0xa4, 0x36): "#763ba5"}


def _box(stage, color, x, y, w, h):
    stage.fill(color, (x, y, w, h))


def _view(stage, night):
    """The window with a bit of campus behind it."""
    _box(stage, "#f4f3e6", 80, 15, 36, 34)
    if night:
        _box(stage, "#141f3a", 82, 17, 32, 30)
        _box(stage, "#1d2c50", 82, 32, 32, 15)
        rng = Random(4)
        for _ in range(18):
            stage.set_at((82+rng.randrange(32), 17+rng.randrange(15)), rng.choice(("#dfe8ff", "#9fb0d8", "#fff3cf")))
        pygame.draw.circle(stage, "#fff3c4", (106, 23), 4)
        pygame.draw.circle(stage, "#141f3a", (108, 22), 3)
        for box in ((84, 36, 13, 11), (99, 32, 10, 15)):
            _box(stage, "#0f182c", *box)
        _box(stage, "#0b1322", 82, 43, 32, 4)
        for x, y in ((86, 38), (89, 38), (93, 41), (86, 41), (101, 35), (105, 35), (101, 39), (105, 42)):
            _box(stage, "#ffd978", x, y, 2, 1)
    else:
        _box(stage, "#9ed4ec", 82, 17, 32, 30)
        _box(stage, "#c4e6f1", 82, 30, 32, 17)
        for x, y, w in ((86, 21, 8), (88, 20, 4), (101, 25, 9), (104, 24, 4)):
            _box(stage, "#ffffff", x, y, w, 2)
        _box(stage, "#d6cbb4", 99, 31, 12, 16)
        for y in (33, 37, 41):
            _box(stage, "#7fa9bd", 101, y, 8, 2)
        for x, y, r in ((87, 41, 6), (94, 43, 5)):
            pygame.draw.circle(stage, "#4f7f4b", (x, y), r)
            pygame.draw.circle(stage, "#6f9f58", (x-1, y-1), r-2)
        _box(stage, "#5c8a50", 82, 45, 32, 2)
    _box(stage, "#f4f3e6", 97, 17, 2, 30)
    pygame.draw.rect(stage, "#b9b49d", (80, 15, 36, 34), 1)
    _box(stage, "#8f7a62", 79, 49, 38, 2)
    # Curtains drawn to both sides.
    for x, folds in ((76, 5), (115, 5)):
        _box(stage, "#c9a5a0", x, 13, folds, 41)
        for fold in range(x+1, x+folds, 2):
            _box(stage, "#b28985", fold, 14, 1, 39)
    _box(stage, "#8f7a62", 74, 12, 48, 1)


def _bunk(stage, x, width, *, quilt=None):
    """A loft bed with its desk below, from the left post on."""
    for post in (x, x+width-2):
        _box(stage, WOOD_DARK, post, 36, 2, 42)
        _box(stage, "#73492f", post+1, 47, 1, 31)
    _box(stage, WOOD, x, MATTRESS, width, 4)
    _box(stage, WOOD_LIGHT, x, MATTRESS, width, 1)
    _box(stage, "#e7e4d5", x+2, 39, width-4, 4)
    if quilt:
        _box(stage, PILLOW, x+3, 36, 8, 4)
        _box(stage, quilt[0], x+11, 37, width-13, 6)
        _box(stage, quilt[1], x+11, 37, width-13, 1)


@lru_cache(maxsize=4)
def room(night=False, tube=True):
    """The empty stage. Shared and read-only: copy it before drawing on it."""
    stage = pygame.Surface(SIZE)
    _box(stage, "#d9dccb", 0, 0, WIDTH, FLOOR)
    _box(stage, "#eceee2", 0, 0, WIDTH, 7)
    _box(stage, "#a9b3a3", 0, 7, WIDTH, 1)
    _box(stage, "#c9cfbd", 0, 58, WIDTH, FLOOR-58)
    _box(stage, "#b3bba9", 0, 57, WIDTH, 1)
    _box(stage, "#aab29f", 0, FLOOR-2, WIDTH, 1)
    _box(stage, "#b4bbad", 0, FLOOR-1, WIDTH, HEIGHT-FLOOR+1)
    _box(stage, "#8d978a", 0, FLOOR-1, WIDTH, 1)
    for x in range(-6, WIDTH, 18):
        pygame.draw.line(stage, "#a1aa9b", (x+12, FLOOR), (x, HEIGHT))
    _box(stage, "#a1aa9b", 0, 83, WIDTH, 1)
    if not night:
        # Morning sun on the floor below the window.
        light = pygame.Surface(SIZE, pygame.SRCALPHA)
        pygame.draw.polygon(light, (255, 244, 196, 90), [(82, 78), (97, 78), (91, 89), (74, 89)])
        pygame.draw.polygon(light, (255, 244, 196, 90), [(100, 78), (114, 78), (110, 89), (94, 89)])
        stage.blit(light, (0, 0))
    _view(stage, night)
    # The tube on the ceiling, a poster of the school and a timetable on the wall.
    _box(stage, "#8d978a", 66, 7, 30, 2)
    _box(stage, "#fffbe0" if tube else "#a7ad9f", 68, 9, 26, 2)
    _box(stage, "#5e2f78", 3, 10, 13, 16)
    _box(stage, "#7a3f98", 4, 11, 11, 14)
    for x in (7, 11):  # An N.
        _box(stage, "#f3eaf8", x, 13, 1, 5)
    for x, y in ((8, 14), (9, 15), (10, 16)):
        stage.set_at((x, y), "#f3eaf8")
    _box(stage, "#c9a7db", 6, 20, 7, 1)
    _box(stage, "#c9a7db", 7, 22, 5, 1)
    _box(stage, "#fdfaf0", 40, 13, 13, 16)
    _box(stage, "#c8755c", 40, 13, 13, 3)
    for y in range(18, 28, 3):
        for x in range(42, 52, 3):
            _box(stage, "#a9b8b0", x, y, 2, 2)
    # The bunk of a roommate, cut off by the edge of the stage.
    _bunk(stage, 127, 40, quilt=("#c5795a", "#d99372"))
    _box(stage, WOOD, 129, 60, 31, 2)
    _box(stage, WOOD_DARK, 148, 62, 12, FLOOR-62)
    for x, color, h in ((133, "#5b7f8f", 6), (136, "#c9a24f", 7), (139, "#8b4f5b", 5)):
        _box(stage, color, x, 60-h, 3, h)
    # The bunk of the protagonist, with books and a lamp on the desk below.
    _bunk(stage, 8, 54)
    _box(stage, WOOD, 10, 60, 34, 2)
    _box(stage, WOOD_LIGHT, 10, 60, 34, 1)
    _box(stage, "#d9d4bd", 10, 62, 10, FLOOR-63)
    for y in (65, 69, 73):
        _box(stage, "#8f8a76", 13, y, 4, 1)
    for i, (color, h) in enumerate((("#5b7f8f", 7), ("#c9a24f", 8), ("#8b4f5b", 6), ("#4f7f63", 8))):
        _box(stage, color, 11+i*3, 60-h, 2, h)
    _box(stage, "#5c6a63", 25, 59, 4, 1)
    _box(stage, "#5c6a63", 26, 53, 1, 6)
    _box(stage, "#e0b04d", 26, 51, 5, 3)
    for x in (LADDER-3, LADDER+3):
        _box(stage, METAL, x, 33, 1, FLOOR-33)
    for y in range(38, FLOOR, 5):
        _box(stage, METAL_DARK, LADDER-3, y, 7, 1)
    return stage


def rails(stage):
    """The guard rail is in front of whoever is in bed."""
    for x in (24, 40, 56):
        _box(stage, METAL_DARK, x, 34, 1, 9)
    _box(stage, METAL, 22, 34, 39, 1)


def empty_bed(stage):
    _box(stage, PILLOW, 11, 35, 11, 5)
    _box(stage, PILLOW_SHADE, 11, 39, 11, 1)
    _box(stage, QUILT, 27, 37, 33, 6)
    _box(stage, QUILT_LIGHT, 27, 37, 33, 2)
    _box(stage, QUILT_LIGHT, 25, 38, 4, 2)
    rails(stage)


def chair(stage, x=45):
    """The back stands on the right, so one sits facing the desk."""
    _box(stage, "#5f7d6a", x, 68, 10, 2)
    _box(stage, "#5f7d6a", x+8, 57, 2, 12)
    for leg in (x+1, x+8):
        _box(stage, "#4c6657", leg, 70, 1, FLOOR-70)


@lru_cache(maxsize=64)
def casual(name, column=0, row=0, *, flip=False):
    """A walker without the backpack. Shared and read-only."""
    frame = character_frame(name, column, row).copy()
    w, h = frame.get_size()
    side = name == "classroom" or row == 1
    for y in range(12, h):
        for x in range(w):
            color = frame.get_at((x, y))
            if not color.a:
                continue
            if side and x <= 4 and y <= 18:
                frame.set_at((x, y), (0, 0, 0, 0))
            elif tuple(color)[:3] in PACK:
                frame.set_at((x, y), PACK[tuple(color)[:3]])
    return pygame.transform.flip(frame, True, False) if flip else frame


@lru_cache(maxsize=2)
def _lying_head(awake):
    head = pygame.Surface((16, 13), pygame.SRCALPHA)
    head.blit(character_frame("player", 0, 1), (0, 0))
    if not awake:
        for x, y in ((11, 8), (12, 8), (11, 9), (12, 9)):
            head.set_at((x, y), "#ffe2a4")
        for x in (10, 11, 12):
            head.set_at((x, 9), "#563442")
    return pygame.transform.rotate(head, 90)


def sleeper(stage, awake=False, breath=0):
    """In bed under the quilt, which rises and sinks by one pixel."""
    _box(stage, PILLOW, 11, 36, 11, 5)
    _box(stage, PILLOW_SHADE, 11, 40, 11, 1)
    stage.blit(_lying_head(awake), (10, 26))
    _box(stage, QUILT, 24, 34-breath, 36, 9+breath)
    _box(stage, QUILT_LIGHT, 24, 34-breath, 36, 2)
    _box(stage, QUILT_LIGHT, 50, 32-breath, 9, 3)
    for x in (32, 41, 50):
        _box(stage, QUILT_DARK, x, 37-breath, 1, 6+breath)
    rails(stage)


def snore(stage, time):
    """Two small letters that drift up from the pillow."""
    for start in (0, 1.1):
        age = (time+start) % 2.2/2.2
        x, y = 24+round(7*age+math.sin(age*9)), 24-round(15*age)
        if y > 9:
            size = 3 if age < .45 else 4
            color = "#eef3ff" if age < .7 else "#a9b8dc"
            _box(stage, color, x, y, size+1, 1)
            _box(stage, color, x, y+size, size+1, 1)
            for i in range(1, size):
                stage.set_at((x+size-i, y+i), color)


def sitting_up(stage, lift=0):
    _box(stage, PILLOW, 11, 36, 11, 5)
    stage.blit(casual("classroom", 3, 1).subsurface((0, 0, 16, 17)), (19, 21-lift))
    _box(stage, QUILT, 24, 36, 36, 7)
    _box(stage, QUILT_LIGHT, 24, 36, 36, 2)
    _box(stage, QUILT_LIGHT, 48, 34, 10, 3)
    rails(stage)


def stand(stage, frame, x, feet=FLOOR):
    stage.blit(frame, frame.get_rect(midbottom=(round(x), round(feet)+1)))


@lru_cache(maxsize=96)
def _halo(radius, color, eighths):
    halo = pygame.Surface((2*radius, 2*radius))
    tint = pygame.Color(color)
    for r in range(radius, 0, -2):
        share = eighths/8*(1-r/radius)**1.5
        pygame.draw.circle(halo, [round(channel*share) for channel in tuple(tint)[:3]], (radius, radius), r)
    return halo


def glow(stage, centre, radius, color, strength):
    """Add light. `strength` runs from 0 to 1 and beyond for a dazzling lamp."""
    eighths = round(strength*8)
    if eighths > 0:
        stage.blit(_halo(radius, color, eighths), (round(centre[0])-radius, round(centre[1])-radius),
                   special_flags=pygame.BLEND_RGB_ADD)


def shade(stage, color, share):
    """Lay darkness over everything, from 0 for none to 1 for all."""
    share = min(1, share)
    if share > 0:
        stage.fill([round(255*(1-share))]*3, special_flags=pygame.BLEND_RGB_MULT)
        tint = [round(channel*share) for channel in tuple(pygame.Color(color))[:3]]
        if any(tint):
            stage.fill(tint, special_flags=pygame.BLEND_RGB_ADD)


def eyelids(view, opening):
    """Look through half-open eyes: 0 is shut, 1 leaves nothing in the way."""
    if opening >= 1:
        return
    w, h = view.get_size()
    lids = pygame.Surface((w, h), pygame.SRCALPHA)
    lids.fill((6, 8, 14, 255))
    reach = round(h*.75*opening)
    if reach > 0:
        pygame.draw.ellipse(lids, (0, 0, 0, 0), (round(-w*.2), h//2-reach, round(w*1.4), 2*reach))
    view.blit(lids, (0, 0))


def camera(stage, centre, zoom):
    """Four pixels per art pixel, moved in quarter steps so a slow zoom does not jump."""
    big = pygame.transform.scale(stage, (WIDTH*4, HEIGHT*4))
    if zoom <= 1:
        return big
    w, h = WIDTH*4/zoom, HEIGHT*4/zoom
    x = min(max(0, centre[0]*4-w/2), WIDTH*4-w)
    y = min(max(0, centre[1]*4-h/2), HEIGHT*4-h)
    return pygame.transform.scale(big.subsurface((round(x), round(y), math.floor(w), math.floor(h))), big.get_size())
