"""Deterministic, hard-edged campus foliage and ground pixel art.

Every image uses the shared art-pixel grid.  Props describe only paint and
depth: none of the generated leaves, roots, or lawn trees alter collision.
"""
from functools import lru_cache
import math
import random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


TILE_SIZE = 128


def _pixel(surface, color, x, y, w=1, h=1):
    """Wrap tiny ground marks so adjoining copies remain seamless."""
    for dy in range(h):
        for dx in range(w):
            surface.set_at(((x + dx) % TILE_SIZE, (y + dy) % TILE_SIZE), color)


def _patch(surface, rng, color, x, y, width, height):
    for row in range(height):
        inset = 2 if row in (0, height - 1) else (1 if row in (1, height - 2) else 0)
        for column in range(inset, max(inset, width - inset)):
            if rng.random() > .09:
                _pixel(surface, color, x + column, y + row)


@lru_cache(maxsize=16)
def make_texture(kind):
    """Return an opaque, repeating 128-art-pixel material tile."""
    kind = {"grass": "lawn", "草皮": "lawn", "山壁": "forest",
            "小徑": "path", "柏油": "road", "terrain": "terrain"}.get(kind, kind)
    rng = random.Random(seed_for("ground/" + kind))
    palettes = {
        "terrain": ("#91a36c", "#7b9359", "#a7b57b", "#69864f", "#b8bd87"),
        "lawn": ("#78934e", "#668443", "#91a45a", "#afba70", "#496d3d"),
        "forest": ("#48633e", "#385039", "#59734a", "#708449", "#877851"),
        "road": ("#666b7c", "#5a6070", "#777b8b", "#8a8b96", "#50596a"),
        "path": ("#717473", "#626966", "#858574", "#9f9675", "#b0a17c"),
        "water": ("#527a9d", "#45678e", "#638cad", "#7d9fbb", "#adc4d2"),
        "deck": ("#9a805b", "#796246", "#b3986b", "#66543e", "#c1a577"),
    }
    palette = palettes.get(kind, palettes["terrain"])
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(palette[0])
    if kind == "water":
        for _ in range(150):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            width = rng.randrange(3, 13)
            _pixel(tile, rng.choice(palette[1:]), x, y, width, 1)
            if rng.random() < .5:
                _pixel(tile, palette[1], x - 1, y + 1, max(1, width - 3), 1)
        return tile
    if kind == "deck":
        for y in range(0, TILE_SIZE, 8):
            for x in range(TILE_SIZE):
                tile.set_at((x, y), palette[3])
                tile.set_at((x, y + 1), palette[2])
            for x in range((y // 8 % 2) * 30, TILE_SIZE, 60):
                pygame.draw.line(tile, palette[1], (x, y + 1), (x, y + 7))
                _pixel(tile, palette[3], x + 3, y + 3)
                _pixel(tile, palette[3], x + 55, y + 3)
            for _ in range(9):
                x = rng.randrange(TILE_SIZE)
                _pixel(tile, rng.choice(palette[1:3]), x, y + rng.randrange(3, 7), rng.randrange(3, 13))
        return tile
    if kind in ("road", "path"):
        for _ in range(440):
            _pixel(tile, rng.choice(palette[1:]), rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE),
                   2 if rng.random() < .3 else 1, 1)
        if kind == "path":
            for _ in range(15):
                _patch(tile, rng, rng.choice(("#9e9272", "#8d856b", "#afa07d")),
                       rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE), rng.randrange(4, 13), rng.randrange(3, 8))
            # Occasional weathered boards among the dusty asphalt.
            for x, y in ((17, 28), (83, 96)):
                for row in range(3):
                    _pixel(tile, "#76654e", x, y + row * 3, 16, 2)
                    _pixel(tile, "#aa9270", x + 1, y + row * 3, 14, 1)
        return tile

    # Broad, jagged leaf islands prevent the texture becoming uniform noise.
    for _ in range(80 if kind == "forest" else 60):
        _patch(tile, rng, rng.choice(palette[1:3]), rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE),
               rng.randrange(4, 12), rng.randrange(3, 9))
    for _ in range(270 if kind == "forest" else 740 if kind == "terrain" else 600):
        x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
        shade = rng.choice(palette[1:])
        _pixel(tile, shade, x, y, 1, rng.randrange(2, 5))
        _pixel(tile, palette[2], x + 1, y - 1, 1, 2)
        if rng.random() < .6:
            _pixel(tile, palette[3], x - 1, y, 1, 2)
    if kind == "forest":
        for _ in range(25):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            _pixel(tile, "#7c6b4d", x, y, 3, 2)
            _pixel(tile, "#a08d61", x + 1, y, 1, 1)
    elif kind == "lawn":
        for _ in range(8):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            _pixel(tile, "#d8cf8f", x, y, 2, 1)
    return tile


def _leaf_blob(surface, color, center, width, height):
    x, y = center
    left, top = round(x - width / 2), round(y - height / 2)
    points = [(left + 2, top), (left + width - 3, top),
              (left + width - 3, top + 2), (left + width, top + 2),
              (left + width, top + height - 3), (left + width - 2, top + height - 3),
              (left + width - 2, top + height), (left + 3, top + height),
              (left + 3, top + height - 2), (left, top + height - 2),
              (left, top + 3), (left + 2, top + 3)]
    pygame.draw.polygon(surface, color, points)


def _trunk(surface, rng, airy=False):
    outline = "#3f302a"
    pygame.draw.polygon(surface, outline, [(22, 29), (27, 28), (27, 47), (29, 59),
                                          (33, 64), (26, 63), (23, 60), (20, 65),
                                          (15, 65), (20, 58), (22, 44)])
    pygame.draw.polygon(surface, "#8a5d37", [(24, 32), (26, 35), (25, 51), (27, 60),
                                           (24, 58), (21, 61), (23, 50)])
    pygame.draw.lines(surface, "#b07b48", False, [(24, 45), (23, 53), (24, 59)], 1)
    branches = [([(24, 45), (15, 35), (10, 27)], 3),
                ([(24, 40), (33, 31), (38, 21)], 3),
                ([(25, 34), (22, 24), (15, 17)], 2),
                ([(23, 30), (28, 19), (29, 10)], 2),
                ([(17, 36), (8, 35), (4, 30)], 2),
                ([(31, 33), (40, 32), (44, 26)], 2)]
    for points, width in branches:
        pygame.draw.lines(surface, outline, False, points, width + 1)
        pygame.draw.lines(surface, "#9a6c4a" if airy else "#91643b", False,
                          [(x, y - 1) for x, y in points], width)
    for _ in range(5):
        pygame.draw.rect(surface, "#5e402d", (rng.randrange(22, 26), rng.randrange(48, 60), 1, 2))


@lru_cache(maxsize=72)
def _tree_source(kind, variant):
    rng = random.Random(seed_for(("tree", kind, variant)))
    image = pygame.Surface((50, 70), pygame.SRCALPHA)
    pygame.draw.polygon(image, (32, 46, 32, 65), [(9, 61), (15, 59), (35, 59),
                                               (43, 62), (40, 65), (16, 66), (8, 64)])
    plum = kind in ("梅樹", "plum")
    cherry = kind in ("櫻花樹", "cherry")
    _trunk(image, rng, airy=plum)
    if plum:
        # Branches and sky holes remain visible between white blossom clusters.
        centers = [(9, 25), (15, 17), (22, 11), (30, 9), (37, 17), (42, 26),
                   (34, 27), (25, 23), (17, 28), (7, 34), (14, 37), (30, 36), (39, 34)]
        for x, y in centers:
            x, y = x + rng.randrange(-2, 3), y + rng.randrange(-2, 3)
            _leaf_blob(image, "#b38f91", (x, y + 1), rng.randrange(6, 10), rng.randrange(4, 8))
            _leaf_blob(image, "#ead6ce", (x, y), rng.randrange(5, 9), rng.randrange(4, 7))
            for _ in range(6):
                px, py = x + rng.randrange(-4, 5), y + rng.randrange(-3, 4)
                pygame.draw.rect(image, rng.choice(("#fff6e7", "#fff9ee", "#e6b9bb")), (px, py, 2, 1))
        for x, y in ((10, 47), (36, 49), (14, 58), (34, 61)):
            image.set_at((x, y), pygame.Color("#f3e2d6"))
        return image

    palette = (("#925070", "#b86a91", "#d58dac", "#efb3cd", "#ffdae5", "#f2c1d4")
               if cherry else
               ("#29482e", "#416532", "#5e8138", "#819a3c", "#a8b34e", "#bdc061"))
    # Hand-shaped terraces make a broken canopy silhouette, never a smooth oval.
    bands = [(4, 20, 30), (7, 14, 35), (10, 8, 40), (13, 5, 44),
             (17, 3, 46), (22, 2, 47), (27, 4, 45), (31, 7, 42),
             (35, 11, 39), (38, 17, 33)]
    crown = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    for i, (top, left, right) in enumerate(bands):
        bottom = bands[i + 1][0] + 2 if i + 1 < len(bands) else top + 4
        pygame.draw.rect(crown, palette[0], (left, top, right - left, bottom - top))
    # Separate lobe shadows form large readable clusters inside the silhouette.
    lobes = [(15, 16, 18, 15), (30, 13, 19, 15), (39, 23, 15, 16),
             (10, 27, 17, 14), (24, 24, 20, 17), (29, 34, 21, 13)]
    for x, y, width, height in lobes:
        x += rng.randrange(-2, 3)
        y += rng.randrange(-1, 2)
        _leaf_blob(crown, palette[1], (x, y + 2), width, height)
        _leaf_blob(crown, palette[2], (x - 1, y), width - 3, height - 3)
        _leaf_blob(crown, palette[3], (x - 2, y - 2), width - 7, height - 6)
    # Broken lower lobes expose forks rather than forming a solid ball of leaves.
    for points in ([(3, 27), (8, 27), (8, 30), (12, 30), (12, 35), (17, 35), (17, 43), (3, 43)],
                   [(36, 32), (40, 32), (40, 27), (48, 27), (48, 43), (33, 43), (33, 36)],
                   [(24, 36), (27, 36), (27, 41), (24, 43), (22, 40), (22, 38)]):
        pygame.draw.polygon(crown, (0, 0, 0, 0), points)
    for x, y in ((11, 9), (34, 6), (5, 17), (43, 16), (15, 30), (35, 27)):
        pygame.draw.rect(crown, (0, 0, 0, 0), (x, y, 2 + variant % 2, 2))
    mask = pygame.mask.from_surface(crown)
    for _ in range(220 if cherry else 180):
        x, y = rng.randrange(3, 47), rng.randrange(4, 41)
        if mask.get_at((x, y)):
            color = palette[rng.choice((1, 2, 2, 3, 3, 4, 5))]
            pygame.draw.rect(crown, color, (x, y, rng.choice((1, 2, 2, 3)), rng.choice((1, 1, 2))))
    # Mask back to the authored silhouette after scattered leaf marks.
    crown.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
               (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(crown, (0, 0))
    # Lower fork is visible through leaves, like the reference's exposed boughs.
    pygame.draw.lines(image, "#513a28", False, [(23, 48), (22, 39), (15, 33)], 3)
    pygame.draw.lines(image, "#9b713d", False, [(23, 46), (23, 39), (17, 34)], 1)
    pygame.draw.lines(image, "#513a28", False, [(25, 43), (32, 36), (35, 30)], 2)
    if cherry:
        for x, y in ((13, 51), (35, 54), (10, 60), (37, 63)):
            pygame.draw.rect(image, "#ecc2d4", (x, y, 2, 1))
    return image


@lru_cache(maxsize=1024)
def _sized_tree(kind, variant, width):
    source = _tree_source(kind, variant)
    return pygame.transform.scale(source, (width, max(1, round(width * source.get_height() / source.get_width()))))


def tree_prop(x, y, kind="樹木", seed=0, size=18):
    """Create a tree rooted at a world-coordinate footpoint.

    ``size`` is the world-coordinate canopy width.  The trunk root is at
    source pixel (24, 64); rect may extend above and beside the source footprint.
    """
    width = max(16, round(float(size) * ART_SCALE))
    image = _sized_tree(kind, int(seed) % 24, width)
    ratio = width / 50
    rect = image.get_rect(topleft=(round(x * ART_SCALE - 24 * ratio),
                                  round(y * ART_SCALE - 64 * ratio)))
    return Prop(image, rect, float(y), kind)


def _inside(shape, x, y):
    ix, iy = round(x - shape.bounds.x), round(y - shape.bounds.y)
    return (0 <= ix < shape.mask.get_size()[0] and 0 <= iy < shape.mask.get_size()[1]
            and bool(shape.mask.get_at((ix, iy))))


def shape_trees(shape, decorative=False):
    """Official tree shapes make one tree; lawns receive sparse free props."""
    if not decorative:
        x = shape.bounds.centerx
        y = shape.bounds.bottom - max(1, shape.bounds.height * .10)
        size = max(12, min(24, max(shape.bounds.width, shape.bounds.height) * 1.45))
        return [tree_prop(x, y, shape.kind, seed_for(shape.id), size)]
    result = []
    # Anchor sampling uses world cells, so a large lawn stays open and readable.
    spacing = 47
    for gy in range(shape.bounds.top // spacing, shape.bounds.bottom // spacing + 1):
        for gx in range(shape.bounds.left // spacing, shape.bounds.right // spacing + 1):
            local = random.Random(seed_for((shape.id, gx, gy)))
            if local.random() > .30:
                continue
            x, y = gx * spacing + local.randrange(8, spacing - 8), gy * spacing + local.randrange(8, spacing - 8)
            if _inside(shape, x, y):
                result.append(tree_prop(x, y, "樹木", local.randrange(100000), local.randrange(11, 16)))
    return result


def forest_cell_props(cx, cy, cell_size=128):
    """Return dense forest candidates for an integer-indexed world cell.

    The caller filters roots against the mountain/forest region mask.  Roots
    can be recovered as (rect.x + image.width * 24/50) / ART_SCALE, depth.
    """
    result = []
    spacing = 18
    left, top = cx * cell_size, cy * cell_size
    for gy in range(math.ceil(top / spacing), math.ceil((top + cell_size) / spacing)):
        for gx in range(math.ceil(left / spacing), math.ceil((left + cell_size) / spacing)):
            rng = random.Random(seed_for(("forest", gx, gy)))
            x, y = gx * spacing + rng.randrange(-5, 6), gy * spacing + rng.randrange(-5, 6)
            result.append(tree_prop(x, y, "樹木", rng.randrange(100000), rng.randrange(20, 29)))
    return result


def _fence_section(a, b, seed):
    a, b = pygame.Vector2(a), pygame.Vector2(b)
    rng = random.Random(seed)
    height = 6.0
    left = math.floor(min(a.x, b.x) * ART_SCALE) - 3
    top = math.floor((min(a.y, b.y) - height) * ART_SCALE) - 3
    right = math.ceil(max(a.x, b.x) * ART_SCALE) + 4
    bottom = math.ceil(max(a.y, b.y) * ART_SCALE) + 3
    image = pygame.Surface((max(1, right - left), max(1, bottom - top)), pygame.SRCALPHA)
    def p(point, lift=0):
        return (round(point.x * ART_SCALE - left), round((point.y - lift) * ART_SCALE - top))
    pygame.draw.line(image, (45, 40, 29, 65), p(a), p(b), 4)
    for lift in (2, 4.8):
        pygame.draw.line(image, "#503c2c", p(a, lift), p(b, lift), 4)
        pygame.draw.line(image, "#9e8050", p(a, lift + .25), p(b, lift + .25), 2)
        pygame.draw.line(image, "#c0a272", p(a, lift + .55), p(b, lift + .55), 1)
    for point in (a, b):
        x, y = p(point)
        pygame.draw.rect(image, "#503b2a", (x - 2, y - 12, 5, 13))
        pygame.draw.rect(image, rng.choice(("#9b7647", "#a18250")), (x - 1, y - 11, 3, 11))
        pygame.draw.line(image, "#cfad77", (x - 1, y - 11), (x - 1, y - 2))
        pygame.draw.rect(image, "#d5b67e", (x - 2, y - 12, 4, 2))
        pygame.draw.rect(image, "#55412d", (x + 1, y - 8, 1, 1))
    return Prop(image, pygame.Rect(left, top, image.get_width(), image.get_height()),
                (a.y + b.y) / 2, "圍欄障壁")


def fence_props(shape):
    """Follow the actual sampled SVG curves with short wooden rail sections."""
    result = []
    for line_index, record in enumerate(shape.lines):
        points, closed = record
        points = list(points)
        if len(points) < 2:
            continue
        if closed:
            points.append(points[0])
        # Redistribute posts by cumulative distance, not by Bézier sample count.
        path = [pygame.Vector2(point) for point in points]
        posts = [path[0]]
        remaining = 6.0
        for start, end in zip(path, path[1:]):
            delta = end - start
            length = delta.length()
            if length < 1e-9:
                continue
            direction = delta / length
            cursor = start
            while length >= remaining:
                cursor = cursor + direction * remaining
                posts.append(cursor)
                length -= remaining
                remaining = 6.0
            remaining -= length
        if posts[-1].distance_squared_to(path[-1]) > .25:
            posts.append(path[-1])
        for index, (a, b) in enumerate(zip(posts, posts[1:])):
            result.append(_fence_section(a, b, seed_for((shape.id, line_index, index))))
    return result
