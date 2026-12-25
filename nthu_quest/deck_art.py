"""Wooden planks laid across the local direction of an authored walkway."""
import math

import pygame

from .art_types import ART_SCALE as S, seed_for
from .ground_art import ground_tile


LAKE_WALK = "成功湖環湖步道"
LAKE_STAGE = "成功湖水上平台"
SEAMLESS = "沿用鋪面的步道"    # Keeps the paving that a 特別渲染 shape has laid below it.
BOARDS = ("#a97f6c", "#a37865", "#b18874", "#ab8270", "#9d7362")


def is_deck(shape):
    """Walkways with a surface of their own instead of the asphalt of 小徑."""
    return shape.kind == "小徑" and (shape.name in (LAKE_WALK, LAKE_STAGE, SEAMLESS)
                                    or any(word in shape.name for word in ("棧", "橋")))


def _segments(shape):
    segments = []
    for points, closed in shape.lines:
        if closed:
            continue
        distance = 0.0
        for first, last in zip(points, points[1:]):
            a, b = pygame.Vector2(first), pygame.Vector2(last)
            length = a.distance_to(b)
            if length > 1e-8:
                direction = (b-a)/length
                segments.append((a.x, a.y, direction.x, direction.y, length, distance))
                distance += length
    if segments:
        return segments
    # Filled decks have a long axis rather than an open centerline. Use the
    # traced edge direction instead of turning their perimeter into a walkway.
    edges = [pygame.Vector2(b)-a for points, _ in shape.lines
             for a, b in zip(points, points[1:]) if pygame.Vector2(b).distance_squared_to(a) > 1e-8]
    direction = max(edges, key=lambda p: p.length_squared()).normalize() if edges else pygame.Vector2(1, 0)
    center = pygame.Vector2(shape.bounds.topleft)+shape.mask.centroid()
    return [(center.x, center.y, direction.x, direction.y, max(shape.bounds.size), 0.0)]


def deck_image(shape):
    """Bake a small local image once, retaining full SVG masks and round caps.

    Plank joints use cumulative path distance, while wood grain runs across
    each plank. Because this is evaluated in world coordinates, bends rotate
    the boards and cached map chunks never reset their texture phase.
    """
    if shape.name == LAKE_WALK:
        return _lake_walk(shape)
    if shape.name == LAKE_STAGE:
        return _lake_stage(shape)
    size = shape.bounds.w*S, shape.bounds.h*S
    image = pygame.Surface(size, pygame.SRCALPHA)
    if shape.name == SEAMLESS:
        return image
    mask = shape.mask.scale(size)
    segments = _segments(shape)
    salt = seed_for((shape.id, "directional-deck"))
    bases = ((148, 120, 82), (156, 127, 87), (161, 132, 91), (152, 124, 84))
    for y in range(size[1]):
        py = shape.bounds.y+(y+.5)/S
        for x in range(size[0]):
            if not mask.get_at((x, y)):
                continue
            px = shape.bounds.x+(x+.5)/S
            nearest = math.inf
            along = across = 0.0
            for ax, ay, ux, uy, length, offset in segments:
                dx, dy = px-ax, py-ay
                projected = dx*ux+dy*uy
                bounded = max(0.0, min(length, projected))
                distance = (dx-ux*bounded)**2+(dy-uy*bounded)**2
                if distance < nearest:
                    nearest = distance
                    along = (offset+projected)*S
                    across = (-dx*uy+dy*ux)*S
            board = math.floor(along/5)
            phase = along-board*5
            variant = (salt+board*2654435761) & 0xffffffff
            if phase < .95:
                color = (91, 72, 49)
            elif phase < 1.75:
                color = (189, 157, 108)
            else:
                base = bases[variant % len(bases)]
                grain = (math.floor(across/3)+variant) % 13
                shade = -13 if grain == 0 else 8 if grain == 4 and phase < 3.5 else 0
                color = tuple(c+shade for c in base)
            image.set_at((x, y), color)
    return image


def _lay(image, tile, origin):
    w, h = tile.get_size()
    for y in range(-origin[1] % h-h, image.get_height(), h):
        for x in range(-origin[0] % w-w, image.get_width(), w):
            image.blit(tile, (x, y))


def _crop(image, mask):
    image.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _surface_at(x, y, share):
    """What the walk round the lake is made of, after photo spheres of April 2023."""
    if x < 1762 and y < 2812:
        return "concrete"                            # The white arc at the head of the lake.
    if share > .5 or x > 1862 and 2925 < y < 3112:
        return "boards"                              # Over the shallows and along the square.
    return "slabs"


def _lake_walk(shape):
    """Red-brown boards, white concrete and stone slabs along one authored line."""
    size = shape.bounds.w*S, shape.bounds.h*S
    origin = shape.bounds.x*S, shape.bounds.y*S
    image = pygame.Surface(size, pygame.SRCALPHA)
    _lay(image, ground_tile("slate"), origin)
    points = [pygame.Vector2(p)*S-origin for p in shape.lines[0][0]]
    # One sample per art pixel; crosswise strokes then turn with every bend.
    samples = []
    for a, b in zip(points, points[1:]):
        steps = max(1, round(a.distance_to(b)))
        samples.extend(a.lerp(b, k/steps) for k in range(steps))
    last, reach = len(samples)-1, 24*S//2
    strokes = []
    for k, p in enumerate(samples):
        along = samples[min(last, k+6)]-samples[max(0, k-6)]
        side = along.normalize().rotate(90)*reach if along.length_squared() else pygame.Vector2(reach, 0)
        x, y = (p+origin)/S
        strokes.append((p-side, p+side, _surface_at(x, y, k/last)))
    salt = seed_for((shape.id, "boards"))
    for k, (a, b, surface) in enumerate(strokes):
        if surface == "boards":
            board = (salt+k//5*2654435761) & 0xffffffff
            pygame.draw.line(image, BOARDS[board % len(BOARDS)], a, b, 3)
        elif surface == "concrete":
            pygame.draw.line(image, "#d2cec3", a, b, 3)
    for k, (a, b, surface) in enumerate(strokes):
        if surface == "boards" and k % 5 == 0:
            pygame.draw.line(image, "#7a5447", a, b)
        elif surface == "boards" and k % 5 == 1:
            pygame.draw.line(image, "#c39c87", a, b)
        elif surface == "concrete" and k % 34 == 0:
            pygame.draw.line(image, "#aaa69a", a, b)
        elif surface == "concrete" and k % 7 == 3:
            spot = a.lerp(b, (k*37 % 100)/100)
            image.fill("#c5c1b5" if k % 2 else "#dedad0", (round(spot.x), round(spot.y), 3, 1))
    mask = shape.mask.scale(size)
    rim = mask.copy()
    for offset in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        rim = rim.overlap_mask(mask, offset)
    edge = mask.copy()
    edge.erase(rim, (0, 0))
    edge.to_surface(image, setcolor="#8a7568", unsetcolor=None)
    return _crop(image, mask)


def _lake_stage(shape):
    """The brick platform on the water, bordered with white stone."""
    size = shape.bounds.w*S, shape.bounds.h*S
    image = pygame.Surface(size, pygame.SRCALPHA)
    _lay(image, ground_tile("brick"), (shape.bounds.x*S, shape.bounds.y*S))
    mask = shape.mask.scale(size)
    inner = mask.copy()
    for offset in ((5, 0), (-5, 0), (0, 5), (0, -5)):
        inner = inner.overlap_mask(mask, offset)
    border = mask.copy()
    border.erase(inner, (0, 0))
    border.to_surface(image, setcolor="#dcd8cd", unsetcolor=None)
    lip = mask.copy()
    lip.erase(mask, (0, -2))                         # The side that faces the viewer.
    lip.to_surface(image, setcolor="#97938a", unsetcolor=None)
    return _crop(image, mask)
