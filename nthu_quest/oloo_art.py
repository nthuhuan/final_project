"""Pixel scooters and riding poses at the player's native sprite scale."""
from functools import lru_cache
import math

import pygame

from .art_types import ART_SCALE, Prop
from .player_art import character_frame


# Clockwise from east in 45 degree steps, matching screen Y growing downwards.
FACINGS = ("right", "down_right", "down", "down_left", "left", "up_left", "up", "up_right")


def facing_axis(facing):
    return pygame.Vector2(1, 0).rotate(45 * FACINGS.index(facing))


INK = "#192535"
STEEL = "#506477"
MINT = "#48dfb4"
LIGHT = "#adffe0"
TEAL = "#087768"


def _wheel(image, x, y):
    pygame.draw.rect(image, INK, (x-2, y-2, 5, 5), border_radius=2)
    pygame.draw.rect(image, STEEL, (x-1, y-1, 3, 3))
    image.set_at((x, y), LIGHT)


def _side_view(rider, *, bar=13):
    image = pygame.Surface((26, 30), pygame.SRCALPHA)
    rect = pygame.draw.rect
    pygame.draw.ellipse(image, (22, 39, 46, 78), (1, 27, 24, 3))
    _wheel(image, 4, 27)
    _wheel(image, 21, 27)
    rect(image, INK, (3, 24, 16, 3))
    rect(image, MINT, (6, 25, 12, 1))
    rect(image, "#ff7151", (2, 24, 2, 1))
    # The stem tilts back from the fork towards the rider.
    for y in range(bar, 27):
        x = 17 + (y-bar)*4//(29-bar)
        rect(image, INK, (x, y, 4, 1))
        if y < 25:
            rect(image, MINT, (x+1, y, 2, 1))
            image.set_at((x+2, y), LIGHT if y % 3 else TEAL)
    rect(image, INK, (15, bar-1, 7, 3))
    rect(image, STEEL, (16, bar-1, 4, 1))
    rect(image, "#fff5ba", (20, bar, 2, 1))
    if rider:
        image.blit(character_frame("player", 0, 1), (3, 0))
        # Bent sleeve and a hand wrapped around the grip.
        rect(image, "#291c36", (10, 14, 8, 4))
        rect(image, "#763ba5", (11, 14, 4, 3))
        rect(image, "#a064d1", (11, 14, 4, 1))
        rect(image, "#ffba80", (15, 14, 2, 2))
        rect(image, "#ffe2a4", (16, 13, 2, 2))
    return image


def _front_view(facing, rider):
    image = pygame.Surface((20, 30), pygame.SRCALPHA)
    rect = pygame.draw.rect
    pygame.draw.ellipse(image, (22, 39, 46, 78), (3, 26, 14, 4))
    rect(image, INK, (5, 23, 10, 3))
    rect(image, MINT, (6, 24, 8, 1))
    rect(image, INK, (8, 25, 4, 5), border_radius=1)
    rect(image, STEEL, (9, 27, 1, 2))
    bar = 14
    if not rider:
        bar = 16 if facing == "down" else 13
        rect(image, INK, (7, 18, 6, 8))
        rect(image, STEEL, (8, 19, 4, 5))
        rect(image, MINT, (8, 22, 4, 1))
        rect(image, INK, (8, 15, 4, 7))
        rect(image, MINT, (9, 16, 2, 6))
    if facing == "down":
        if rider:
            image.blit(character_frame("player", 0, 0), (2, 0))
        rect(image, INK, (8, 15, 4, 12))
        rect(image, MINT, (9, 16, 2, 10))
        rect(image, LIGHT, (9, 18, 1, 6))
    else:
        rect(image, "#ff694c", (9, 25, 2, 1))
    rect(image, INK, (1, bar, 18, 2))
    rect(image, STEEL, (3, bar, 14, 1))
    rect(image, INK, (7, bar-1, 6, 4), border_radius=1)
    rect(image, "#fff5ba" if facing == "down" else STEEL, (9, bar, 2, 2))
    if not rider:
        return image
    if facing == "up":
        image.blit(character_frame("player", 0, 2), (2, 0))
    for x in (4, 14):
        rect(image, "#ffba80", (x, 14, 2, 3))
        rect(image, "#ffe2a4", (x, 14, 2, 1))
    return image


# Three-quarter poses share the original hair and use its native palette.
_INKS = {
    "#": "#291c36", "b": "#563442", "h": "#382537", "d": "#e58663",
    "s": "#ffba80", "S": "#ffe2a4", "f": "#fff1ca", "w": "#ffffff",
    "p": "#763ba5", "v": "#a064d1", "J": "#482767", "o": "#aa5251",
    "T": "#193844", "t": "#246061", "g": "#399281", "m": "#74cfab",
    "n": "#374365", "y": "#526490",
}


def _pixels(image, x, y, rows):
    for dy, row in enumerate(rows):
        for dx, color in enumerate(row):
            if color != " ":
                image.set_at((x+dx, y+dy), _INKS[color])


def _diagonal_rider(image, away):
    if away:
        image.blit(character_frame("player", 0, 2), (4, 0), (0, 0, 16, 11))
        _pixels(image, 4, 10, (
            "   ##h#hhh##s#",
            "  #vp#hhhh#s#",
            " #v#TTTTTT#p#",
            " #TmmmmmggTvv##",
            "#JTggmmggtTppvs#",
            "#pTttTTTttTJJ##",
            " #TmgmSmgtT##",
            " #TgggggttT#",
            " #TttttttTn#",
            "  #TTTTTTny#",
            "  #ynnn#nnff#",
            "  #nnn# ####",
            " #nnn#",
            " #yff#",
            " #ffff#",
            "  ####",
        ))
    else:
        image.blit(character_frame("player", 0, 0), (3, 0), (0, 0, 16, 6))
        _pixels(image, 3, 6, (
            " #hhh#hddssS#hh#",
            "  #hsd##SSS##h#",
            "  #dsS#wSSS#w#",
            "  #osS#bSSS#b#",
            "   #hsSSSSSSs#",
            "  ##vp#ssoss#",
            " #mgTpv#ddd#v#",
            " #gtTvv#Spfpvv##",
            " #ttTppp#ffpp#s#",
            " #gtT#vvp#fp#",
            " #ttTJ#vvppp#",
            "  #TT#J#####",
            "   #nnyyynn#",
            "   #nnn#ynn#",
            "  #yff##nnn#",
            "  #ffff#ynn#",
            "   #### #yff#",
            "        #ffff#",
            "         ####",
        ))


def _diagonal_view(away, rider):
    image = pygame.Surface((26, 32), pygame.SRCALPHA)
    rear, front = (29, 22 if rider else 25) if away else (22, 29)
    line, rect = pygame.draw.line, pygame.draw.rect
    for x in range(4, 22):
        y = round(rear + (front - rear) * (x - 5) / 15)
        rect(image, (22, 39, 46, 78), (x, min(y+1, 29), 2, 3))
        rect(image, INK, (x, y-3, 1, 4))
        image.set_at((x, y-2), MINT)
    _wheel(image, 5, rear)
    _wheel(image, 20, front)
    rect(image, "#ff7151", (3, rear-3, 3, 1))
    if rider and not away:
        _diagonal_rider(image, away)
    # The front wheel recedes when travelling up the screen. The far
    # handle passes behind the body, while the near grip stays in the hand.
    bar = front - 13 if rider else 18
    for y in range(bar, front):
        x = 16 + (y - bar) // 4
        rect(image, INK, (x, y, 4, 1))
        if y < front-2:
            rect(image, MINT, (x+1, y, 2, 1))
            image.set_at((x+2, y), LIGHT if y % 3 else TEAL)
    slope = 2 if away else -2
    line(image, INK, (12, bar-slope), (23, bar+slope), 3)
    line(image, STEEL, (13, bar-slope-1), (22, bar+slope-1))
    rect(image, INK, (16, bar-1, 5, 4), border_radius=1)
    rect(image, STEEL if away else "#fff5ba", (18, bar, 2, 2))
    if rider:
        if away:
            _diagonal_rider(image, away)
            _pixels(image, 16, 11, ("    #ss#", "  ##vSs#", " #vvp##", "#ppp#"))
        else:
            _pixels(image, 10, 16, ("#vp#      #Ss#", "#pvv#     ###", " #ppsS#", "  ####"))
    return image


def _scooter(facing, rider):
    if facing in ("up", "down"):
        return _front_view(facing, rider)
    if facing in ("left", "right"):
        sprite = _side_view(rider)
    else:
        sprite = _diagonal_view(facing.startswith("up"), rider)
    return pygame.transform.flip(sprite, True, False) if facing.endswith("left") else sprite


@lru_cache(maxsize=8)
def riding_sprite(facing):
    return _scooter(facing, True)


@lru_cache(maxsize=8)
def parked_sprite(facing="right"):
    sprite = _scooter(facing, False)
    top = sprite.get_bounding_rect().top
    return sprite.subsurface((0, top, sprite.get_width(), sprite.get_height()-top))


# Ground depth is drawn at half height, as in the three-quarter poses.
GROUND_SQUASH = .5
SHADOW = (22, 39, 46, 78)


def _stroke(image, color, start, end, width=1):
    start, end = pygame.Vector2(start), pygame.Vector2(end)
    steps = max(1, math.ceil(start.distance_to(end) * 2))
    for i in range(steps + 1):
        point = start.lerp(end, i / steps)
        image.fill(color, (round(point.x - width / 2), round(point.y - width / 2), width, width))


@lru_cache(maxsize=48)
def fallen_sprite(facing, side, lean=90):
    """The scooter tipping onto its side, seen from above, and its ground anchor.

    It turns about its deck by `lean` degrees towards the heading turned 90
    degrees clockwise on screen for side +1, so lying flat, the side view's
    height runs along the ground. The bar is perpendicular to the frame:
    one grip then rests on the ground and the other points at the sky.
    """
    axis = facing_axis(facing)
    fall = axis.rotate(90 * side)
    across, up = math.sin(math.radians(lean)), math.cos(math.radians(lean))
    size = pygame.Vector2(48, 48)
    origin = size / 2

    def screen(ground, z=0):
        return pygame.Vector2(ground.x, ground.y * GROUND_SQUASH - z)

    def at(u, h):
        return origin + screen(axis * u + fall * (h * across), h * up)

    def pixel(u, h):
        return tuple(map(round, at(u, h)))

    body = pygame.Surface(size, pygame.SRCALPHA)
    # Deck on its long edge, between the wheels.
    _stroke(body, INK, at(-9, 3.5), at(6.5, 3.5), 3)
    _stroke(body, MINT, at(-5.5, 3.5), at(4.5, 3.5))
    # Stem towards the fall, tilted back to the rider like the side view.
    _stroke(body, INK, at(8.5, 3), at(5, 15), 3)
    _stroke(body, MINT, at(8, 5), at(5.3, 14))
    for h in (7, 11):
        body.set_at(pixel(8.5 - (h - 3) * 3.5 / 12, h), LIGHT)
    # Wheels turn from upright circles into squat discs on the ground.
    radius = 3
    for u in (-8.5, 8.5):
        x, y = pixel(u, 2)
        rim, spoke = screen(axis), screen(fall * across, up)
        w = 2 * round(radius * math.hypot(rim.x, spoke.x)) + 1
        h = max(4, 2 * round(radius * math.hypot(rim.y, spoke.y)))
        pygame.draw.ellipse(body, INK, (x - w // 2, y - h // 2, w, h))
        body.fill(STEEL, (x - w // 2 + 1, y - h // 2 + 1, w - 2, h - 2))
        body.fill(LIGHT, (x - 1, y - 1, 2, 1))
    body.fill("#ff7151", (*pixel(-10.5, 3.5), 2, 1))
    # Clamp and headlight at the top of the stem.
    _stroke(body, INK, at(3, 16), at(8.5, 16), 3)
    _stroke(body, STEEL, at(3.5, 16), at(6.5, 16))
    body.set_at(pixel(8, 16), "#fff5ba")
    # The bar leans with the frame; its lower grip never goes below ground.
    head, half = at(5, 16), 6
    lower = min(half, 16 * up / across) if across else half
    _stroke(body, INK, head + screen(fall * (lower * up), -lower * across),
            head + screen(-fall * (half * up), half * across), 3)
    _stroke(body, STEEL, head, head + screen(-fall * ((half - 1) * up), (half - 1) * across))

    image = pygame.Surface(size, pygame.SRCALPHA)
    shadow = pygame.mask.from_surface(body).to_surface(setcolor=SHADOW, unsetcolor=(0, 0, 0, 0))
    image.blit(shadow, (1, 1))
    image.blit(body, (0, 0))
    bounds = image.get_bounding_rect()
    anchor = tuple(map(round, at(0, 0) - bounds.topleft))
    return image.subsurface(bounds).copy(), anchor


_HOLE_INKS = {"r": "#8d909e", "s": "#4a4d60", "k": "#1c1d2a", "d": "#2d2f3f", "g": "#747788", "c": "#41445a"}


@lru_cache(maxsize=1)
def pothole_sprite():
    """A broken patch of asphalt, seen as flat as the road it is in."""
    rows = (
        "        c",
        "         crrrrr",
        "      rrrsssssrrr   c",
        "    rrsskkkkkkssrrrc",
        "   rsskkkkkkkkkkkssr",
        "  rskkkkkkkkkkkkkkksr",
        "c rskkkkkkkddddkkkksr",
        " crsskkkkddddgddkkksr",
        "   rsskddddgddddddssr c",
        "    rgssddddddddssgrrc",
        "      rggsssssssggr",
        "         rrgrrrr  g",
        "    g       c",
    )
    image = pygame.Surface((max(map(len, rows)), len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ink in enumerate(row):
            if ink != " ":
                image.set_at((x, y), _HOLE_INKS[ink])
    return image


# Wheel contact and arm joints relative to the walker's feet. Screen Y grows
# downwards, so facing east puts the right hand in front of the body.
PUSH_FOOT_Y = 26
_PUSH_POSES = {
    #              wheels      shoulder   elbow      grip
    "up":         ((13, 0),   (5, -10),  (8, -12),  (7, -16)),
    "up_right":   ((10, 5),   (2, -10),  (6, -8),   (10, -10)),
    "right":      ((1, 6),    (1, -10),  (3, -8),   (5, -11)),
    "down_right": ((-9, 6),   (0, -10),  (-3, -8),  (-1, -9)),
    "down":       ((-13, 0),  (-5, -10), (-8, -11), (-7, -13)),
    "down_left":  ((-11, -1), (-4, -10), (-8, -10), (-11, -13)),
    "left":       ((-5, -3),  (-4, -10), (-8, -10), (-10, -14)),
    "up_left":    ((11, -2),  (4, -10),  (8, -12),  (10, -17)),
}


@lru_cache(maxsize=1)
def _far_side_scooter():
    # Foreshorten the stem behind the walker so their hand stays at chest height.
    return pygame.transform.flip(_side_view(False, bar=19), True, False).subsurface((0, 18, 26, 12))


def pushing_sprite(walker, facing, *, tucked=False):
    """Draw the scooter on the walker's own right, including the far side."""
    image = pygame.Surface((50, 32), pygame.SRCALPHA)
    feet = pygame.Vector2(image.get_width() // 2, PUSH_FOOT_Y)
    wheels, *joints = _PUSH_POSES[facing]
    scooter = _far_side_scooter() if facing == "left" else parked_sprite(facing)
    body = walker.get_rect(midbottom=feet)
    behind = facing.endswith("left")
    if tucked:
        # Turn the bars lengthwise and draw the scooter close to the feet
        # when there is no room alongside the walker.
        side = -1 if facing.startswith("down") or facing == "left" else 1
        wheels = (side * 2, 6)
        joints = [(side * 4, -10), (side * 5, -7), (side * 5, -6)]
        scooter = pygame.transform.scale(parked_sprite("down"), (13, 13))
        behind = False
    if not behind:
        image.blit(walker, body)
    image.blit(scooter, scooter.get_rect(midbottom=feet + wheels))
    arm = [feet + joint for joint in joints]
    grip = arm[-1]
    pygame.draw.lines(image, _INKS["#"], False, arm, 4)
    pygame.draw.lines(image, _INKS["p"], False, arm, 2)
    pygame.draw.rect(image, _INKS["s"], (grip[0]-1, grip[1]-1, 3, 3))
    pygame.draw.rect(image, _INKS["S"], (grip[0], grip[1]-1, 2, 1))
    if behind:
        image.blit(walker, body)
    return image


@lru_cache(maxsize=4)
def _slot_sprite(vertical, occupied):
    if occupied and not vertical:
        image = pygame.Surface((26, 22), pygame.SRCALPHA)
        image.blit(parked_sprite(), (0, 1))
        pygame.draw.line(image, TEAL, (6, 21), (19, 21))
        pygame.draw.line(image, LIGHT, (6, 20), (19, 20))
        return image
    image = pygame.Surface((18, 21), pygame.SRCALPHA)
    pygame.draw.line(image, TEAL, (2, 20), (15, 20))
    pygame.draw.line(image, LIGHT, (2, 19), (15, 19))
    if not occupied:
        pygame.draw.rect(image, TEAL, (6, 11, 7, 7), border_radius=2)
        pygame.draw.rect(image, LIGHT, (8, 12, 3, 3), 1)
        pygame.draw.line(image, LIGHT, (8, 14), (8, 16))
    else:
        # Foreshorten the deck for closely spaced parallel rows.
        pygame.draw.rect(image, INK, (5, 13, 6, 5))
        pygame.draw.rect(image, MINT, (6, 14, 4, 2))
        pygame.draw.rect(image, INK, (8, 3, 4, 16))
        pygame.draw.rect(image, MINT, (9, 4, 2, 11))
        pygame.draw.rect(image, INK, (3, 2, 13, 2))
        pygame.draw.rect(image, STEEL, (8, 1, 4, 3))
        pygame.draw.rect(image, "#fff5ba", (9, 2, 2, 1))
    return image


def station_vehicles(stations, native):
    viewport = native.inflate(48, 48)
    for index, station in enumerate(stations):
        if not viewport.clipline(station.start * ART_SCALE, station.end * ART_SCALE):
            continue
        vertical = abs(station.start.x - station.end.x) < 5
        for slot, pos in enumerate(station.slots()):
            sprite = _slot_sprite(vertical, slot < station.count)
            bounds = sprite.get_rect(midbottom=tuple(map(round, pos * ART_SCALE)))
            yield Prop(sprite, bounds, pos.y, "oloo", ("oloo", index, slot))


def station_signs(lines):
    """Put a mint oloo sign at the head of each row. Close rows share a sign."""
    sign = pygame.Surface((25, 36), pygame.SRCALPHA)
    rect = pygame.draw.rect
    rect(sign, INK, (10, 10, 5, 25))
    rect(sign, STEEL, (11, 11, 3, 23))
    rect(sign, LIGHT, (11, 12, 1, 21))
    rect(sign, INK, (7, 34, 11, 2))
    rect(sign, INK, (0, 0, 25, 13), border_radius=3)
    rect(sign, TEAL, (1, 1, 23, 11), border_radius=2)
    rect(sign, MINT, (1, 1, 23, 10), border_radius=2)
    rect(sign, LIGHT, (3, 1, 19, 1))
    for x in (3, 11, 16):
        rect(sign, INK, (x, 5, 5, 5), 1, border_radius=2)
    rect(sign, INK, (9, 3, 1, 7))
    heads = []
    for line in lines:
        head = pygame.Vector2(min(line, key=lambda p: p[1]))
        if any(head.distance_to(other) < 13 for other in heads):
            continue
        heads.append(head)
        bounds = sign.get_rect(midbottom=tuple(map(round, head * ART_SCALE)))
        yield Prop(sign, bounds, head.y, "oloo-sign")
