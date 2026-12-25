"""Deterministic, hard-edged campus foliage and ground pixel art.

Every image uses the shared art-pixel grid.  Props describe only paint and
depth: none of the generated leaves, roots, or lawn trees alter collision.
"""
from functools import lru_cache
import math
import random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .ground_art import TILES, ground_tile


TILE_SIZE = 128
_WATER_SIZE = (256, 192)
_WATER_FPS = 12
_WATER_FRAMES = 6 * _WATER_FPS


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


def _paving_stone(width, height, rng):
    """A small pixel sprite with broken highlights and clustered wear."""
    grout = "#9c9b94"
    base = rng.choice(("#a7a59e", "#aaa79f", "#aeaba3"))
    light, shade = "#b3b0a6", "#a09e95"
    stone = pygame.Surface((width, height))
    stone.fill(grout)
    face = pygame.Rect(0, 0, width-1, height-1)
    pygame.draw.rect(stone, base, face)
    # Short, interrupted marks replace the previous continuous bevels.
    if rng.random() < .7:
        x = rng.randrange(max(1, face.w-2))
        pygame.draw.rect(stone, light, (x, 0, rng.choice((1, 2)), 1))
    for _ in range(rng.choice((1, 1, 2))):
        x, y = rng.randrange(face.w), rng.randrange(1, face.h)
        mark = pygame.Rect(x, y, rng.choice((1, 2)), rng.choice((1, 1, 2)))
        pygame.draw.rect(stone, rng.choice((light, shade)), mark.clip(face))
    if rng.random() < .3:
        corner = rng.choice(((0, 0), (face.right-1, 0),
                             (0, face.bottom-1), (face.right-1, face.bottom-1)))
        stone.set_at(corner, grout)
    return stone


def _paving_texture():
    """Small grey-beige pixel pavers at a gentle diagonal."""
    # Roughly halve the previous brick dimensions, retaining the shared art
    # pixel size, so the extra detail stays as crisp as the other scenery.
    unit_x, unit_y = 4, 4
    tile_width, tile_height = unit_x*32, unit_y*32
    tile = pygame.Surface((tile_width, tile_height))
    stones = {}
    for y in range(tile_height):
        for x in range(tile_width):
            # Alternating bands contain 2x1 and 1x2 stones, without overlaps.
            u, v = (x+.5)/unit_x, (y+.5)/unit_y
            iu, iv = math.floor(u), math.floor(v)
            phase = (iu + iv) % 4
            if phase < 2:
                bu, bv, width, height = iu-phase, iv, 2, 1
            else:
                bu, bv, width, height = iu, iv-(phase-2), 1, 2
            # Identify stones by their wrapped projected origins, including
            # those crossing a tile edge, so their colors join seamlessly.
            key = (bu*unit_x % tile_width, bv*unit_y % tile_height)
            if key not in stones:
                stone_rng = random.Random(seed_for(("paving", key)))
                stones[key] = _paving_stone(width*unit_x, height*unit_y, stone_rng)
            stone = stones[key]
            local = (x-bu*unit_x, y-bv*unit_y)
            tile.set_at((x, y), stone.get_at(local))
    # A 1:4 rise gives a gentle ~14-degree rotation. Sample whole art pixels
    # to preserve the sprite palette and crisp wear marks. Four source
    # repeats make both rotated axes wrap exactly at the cache boundary.
    slanted = pygame.Surface((tile_width*4, tile_height*4))
    for y in range(slanted.get_height()):
        for x in range(slanted.get_width()):
            source = ((x+(y+2)//4) % tile_width, (y-(x+2)//4) % tile_height)
            slanted.set_at((x, y), tile.get_at(source))
    return slanted


@lru_cache(maxsize=1)
def _ripples():
    """Give each ripple a permanent centre, length, phase and speed."""
    rng = random.Random(seed_for("ground/water"))
    w, h = _WATER_SIZE
    return tuple((rng.randrange(w), rng.randrange(h), rng.randrange(3, 9),
                  rng.random() * math.tau, rng.choice((2, 2, 3)), rng.random())
                 for _ in range(360))


# Still water, troughs, a wave's shaded side, its light side and the crests.
_WATER = ("#527a9d", "#476d93", "#496f94", "#7197b6", ("#6086a7", "#6a90b1", "#7d9fbb", "#94b2c8", "#adc4d2"))
# Lakes with a colour of their own, by name. The rest share the blue above;
# the murky pools of 荷塘 show between its lotus leaves.
_LAKES = {
    "荷塘": ("#4f6546", "#455a3d", "#475c3f", "#6a7f5a", ("#586e4c", "#627855", "#738863", "#889b76", "#a2b18f")),
}


@lru_cache(maxsize=_WATER_FRAMES*2)
def _water_frame(frame, lake=""):
    still, trough, shade, glint, highlights = _LAKES.get(lake, _WATER)
    tile = pygame.Surface(_WATER_SIZE)
    tile.fill(still)
    w, h = _WATER_SIZE
    angle = math.tau * frame / _WATER_FRAMES

    def line(color, x, y, length):
        x, y = x % w, y % h
        tile.fill(color, (x, y, length, 1))
        if x + length > w:
            tile.fill(color, (0, y, x + length - w, 1))

    for x, y, radius, phase, speed, light in _ripples():
        # A slow swell travels across neighbouring crests. Shorter ripples
        # bob and catch the light at different times within that swell.
        swell = math.sin(angle - math.tau * (x / w + 2 * y / h))
        wave = angle * speed + phase
        crest = (1 + math.sin(wave)) / 2
        half = round(radius * (.4 + .6 * crest))
        cx = x + round(3 * swell + 2 * math.cos(wave))
        cy = y + round(.8 * math.sin(wave) + .45 * swell)
        if light < .38:
            line(trough, cx - half, cy, half * 2)
        else:
            line(shade, cx - half - 1, cy + 1, half + 1)
            line(highlights[round(4 * light * crest)], cx - half, cy, half * 2)
            if radius >= 6 and crest > .45:
                line(glint, cx + half + 2, cy - 1, round(4 * crest))
    return tile


def water_texture(seconds, lake=""):
    """A seamless loop shared by every visible piece of a lake's water."""
    return _water_frame(int(seconds * _WATER_FPS) % _WATER_FRAMES, lake if lake in _LAKES else "")


def _lawn_texture(rng):
    """Close-cut turf with fine, interleaved flecks of grass and earth."""
    width, height = 512, 384
    tile = pygame.Surface((width, height))
    tile.fill("#95a171")

    def dab(x, y, color, length=1):
        x, y = x % width, y % height
        tile.fill(color, (x, y, length, 1))
        if x + length > width:
            tile.fill(color, (0, y, x + length - width, 1))

    # Scatter related colours around each centre, leaving grass visible
    # between the flecks even in the most worn spots.
    patches = (
        (13, ("#819362", "#8b9b69", "#91a26c")),
        (12, ("#899966", "#96a670", "#a1ab7b")),
        (10, ("#9c986e", "#a8a47b", "#ada77e")),
        (5, ("#938361", "#ac9775", "#b6a581")),
    )
    for _ in range(620):
        x, y = rng.randrange(width), rng.randrange(height)
        limit, palette = rng.choice(patches)
        radius = rng.randint(4, limit)
        for _ in range(radius * 7):
            px = x + rng.randrange(radius) - rng.randrange(radius)
            py = y + rng.randrange(radius) - rng.randrange(radius)
            color = rng.choice(palette)
            dab(px, py, color, rng.randint(1, 4))
            if rng.random() < .6:
                dab(px+1, py-1, color, 2)

    # Short blades catch light just above their darker roots.
    blades = (
        ("#748555", "#a5b47c"),
        ("#859364", "#adb782"),
        ("#8e9666", "#b6b587"),
        ("#887e5a", "#bca882"),
    )
    for _ in range(6200):
        x, y = rng.randrange(width), rng.randrange(height)
        shade, tip = rng.choice(blades)
        for _ in range(rng.randint(1, 3)):
            dab(x, y, shade, rng.randint(1, 2))
            dab(x+rng.randint(-1, 1), y-1, tip, rng.randint(1, 2))
            x += rng.randint(2, 4)
            y += rng.randint(-2, 2)

    return tile


@lru_cache(maxsize=16)
def make_texture(kind):
    """Return an opaque, repeating material tile on the shared art grid."""
    kind = {"grass": "lawn", "草皮": "lawn", "山壁": "forest",
            "小徑": "path", "柏油": "road", "terrain": "terrain"}.get(kind, kind)
    if kind == "water":
        return water_texture(0)
    if kind in TILES:
        return ground_tile(kind)
    rng = random.Random(seed_for("ground/" + kind))
    if kind == "lawn":
        return _lawn_texture(rng)
    palettes = {
        "forest": ("#69604c", "#5c5644", "#756951", "#887557", "#514d3e"),
        "road": ("#666b7c", "#5a6070", "#777b8b", "#8a8b96", "#50596a"),
        "path": ("#717473", "#626966", "#858574", "#9f9675", "#b0a17c"),
        "deck": ("#9a805b", "#796246", "#b3986b", "#66543e", "#c1a577"),
    }
    if kind not in palettes:
        return _paving_texture()
    palette = palettes[kind]
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(palette[0])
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

    if kind == "forest":
        # Quiet humus and broad low groundcover connect the trees without
        # turning every clearing into either bright bare soil or another crown.
        for _ in range(24):
            _patch(tile, rng, rng.choice(palette[1:3]), rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE),
                   rng.randrange(14, 29), rng.randrange(8, 18))
        for _ in range(22):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            width, height = rng.randrange(13, 25), rng.randrange(7, 14)
            _patch(tile, rng, "#5c6047", x, y + 2, width, height)
            _patch(tile, rng, rng.choice(("#696d4e", "#727354", "#777052")),
                   x + 2, y, width - 4, height - 2)
        for _ in range(65):
            _pixel(tile, rng.choice(palette[1:]), rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE),
                   rng.choice((2, 3)), 1)
        for _ in range(14):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            _pixel(tile, "#907451", x, y, 3, 1)
            _pixel(tile, "#a18a63", x + 1, y + 1, 2, 1)
        for _ in range(8):
            x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
            _pixel(tile, "#625d50", x, y, 3, 2)
            _pixel(tile, "#807663", x + 1, y, 1, 1)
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


def _bamboo(image, rng):
    """Readable jade leaf sprays above long, exposed, jointed culms."""
    sprays = []
    for base_x, top in ((16, 14), (24, 7), (32, 17)):
        bottom = 64 - abs(base_x - 24) // 6
        top = max(7, top + rng.randrange(-2, 3))
        tip_x = max(16, min(33, base_x + rng.randrange(-2, 3)))
        pygame.draw.line(image, "#304b43", (base_x, bottom), (tip_x, top), 3)
        pygame.draw.line(image, "#8c9d6e", (base_x, bottom - 1), (tip_x, top), 1)
        for y in range(top + 7, bottom - 2, 9):
            x = round(tip_x + (base_x - tip_x) * (y - top) / (bottom - top))
            pygame.draw.rect(image, "#3d5b4b", (x - 1, y, 3, 2))
            pygame.draw.rect(image, "#a2ad7d", (x - 1, y, 3, 1))
        sprays.append((tip_x, top + 9))
        if base_x == 24:
            sprays.append((tip_x + 1, top + 28))
    for x, y in sprays:
        for direction, color in ((-1, "#3f735d"), (1, "#638e6c")):
            # Connected, pointed leaf masses stay legible when clumps overlap.
            pygame.draw.polygon(image, "#315b4c",
                [(x, y), (x + direction * 5, y - 5), (x + direction * 7, y - 9),
                 (x + direction * 8, y - 5), (x + direction * 14, y - 6),
                 (x + direction * 11, y - 2), (x + direction * 15, y),
                 (x + direction * 10, y + 2), (x + direction * 12, y + 5),
                 (x + direction * 6, y + 3), (x + direction * 4, y + 5)])
            pygame.draw.line(image, "#345d50", (x, y), (x + direction * 11, y - 3))
            for offset, rise in ((2, -7), (6, -4), (7, 4)):
                bx, by = x + direction * offset, y - offset // 3
                pygame.draw.polygon(image, color,
                    [(bx, by), (bx + direction * 3, by + (-2 if rise < 0 else 1)),
                     (bx + direction * 7, by + rise), (bx + direction * 3, by + 1)])
        pygame.draw.polygon(image, "#7e9e77", [(x, y - 3), (x - 2, y - 9),
                                               (x + 1, y - 15), (x + 2, y - 7)])


def _conifer(image, rng):
    """Stepped, pointed boughs give the mountain canopy a taller silhouette."""
    pygame.draw.polygon(image, "#42382c", [(23, 37), (27, 37), (27, 59),
                                           (30, 64), (24, 62), (19, 65), (23, 58)])
    pygame.draw.line(image, "#a17b4b", (24, 44), (24, 61), 2)
    for top, bottom, half in ((4, 26, 10), (15, 39, 16), (28, 52, 22)):
        crown = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        points = [(24, top), (28, top + 6), (28, top + 9),
                  (24 + half - 3, bottom - 5), (24 + half - 3, bottom - 3),
                  (24 + half, bottom - 3), (24 + half, bottom),
                  (24 - half, bottom), (24 - half, bottom - 3),
                  (24 - half + 3, bottom - 3), (24 - half + 3, bottom - 5),
                  (20, top + 9), (20, top + 6)]
        pygame.draw.polygon(crown, "#283f3c", points)
        pygame.draw.polygon(crown, "#3b5e54",
                            [(24, top + 3), (24 + half - 4, bottom - 3),
                             (24 - half + 3, bottom - 3)])
        pygame.draw.polygon(crown, "#5c7d6b",
                            [(23, top + 5), (23, bottom - 5),
                             (26 - half, bottom - 4)])
        mask = pygame.mask.from_surface(crown)
        for _ in range(12):
            x, y = rng.randrange(2, 47), rng.randrange(top, bottom)
            if mask.get_at((x, y)):
                pygame.draw.rect(crown, rng.choice(("#416657", "#648473", "#829983")),
                                 (x, y, 2, 1))
        crown.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
                   (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(crown, (0, 0))


def _shrub(image, rng):
    """Low, spreading foliage with several woody stems instead of one trunk."""
    palette = rng.choice((("#3c5144", "#56784d", "#839d66"),
                          ("#4b5038", "#737c49", "#9b9f68"),
                          ("#3c514c", "#597b68", "#89a17e")))
    for x in (15, 24, 34):
        pygame.draw.line(image, "#59432e", (24, 63), (x, 43), 2)
    crown = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(crown, palette[0],
        [(3, 59), (4, 51), (8, 51), (7, 45), (12, 46), (13, 40),
         (19, 43), (22, 36), (26, 41), (31, 37), (34, 43), (40, 41),
         (40, 47), (46, 47), (44, 55), (48, 58), (42, 62), (9, 63)])
    for x, y in ((9, 53), (17, 46), (25, 43), (34, 46), (41, 53), (20, 56), (31, 56)):
        y += rng.randrange(-1, 2)
        pygame.draw.polygon(crown, palette[1],
                            [(x - 6, y + 4), (x - 5, y), (x, y - 4),
                             (x + 6, y - 3), (x + 4, y + 1), (x - 1, y + 5)])
        pygame.draw.lines(crown, palette[2], False,
                          [(x - 3, y + 2), (x - 2, y - 1), (x + 2, y - 2)], 1)
    mask = pygame.mask.from_surface(crown)
    for _ in range(24):
        x, y = rng.randrange(2, 48), rng.randrange(30, 64)
        if mask.get_at((x, y)):
            color = rng.choice(palette[1:])
            pygame.draw.line(crown, color, (x - 1, y + 1), (x + 1, y - 1), 1)
    crown.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
               (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    if rng.randrange(3) == 0:
        petal = rng.choice(("#b98b7f", "#c2ab7a"))
        for x, y in ((17, 45), (33, 49)):
            pygame.draw.rect(crown, petal, (x - 1, y, 4, 2))
            pygame.draw.rect(crown, petal, (x, y - 1, 2, 4))
            crown.set_at((x, y), pygame.Color("#d9c79a"))
    image.blit(crown, (0, 0))


def _fern(image, rng):
    """Arching, feathered fronds fill the understory close to the ground."""
    root = pygame.Vector2(24, 64)
    for tip in ((4, 48), (8, 36), (16, 31), (25, 27), (35, 34), (44, 41), (47, 53)):
        tip = pygame.Vector2(tip) + (rng.randrange(-1, 2), rng.randrange(-2, 3))

        def point(t):
            return root.lerp(tip, t) - pygame.Vector2(0, 8 * math.sin(math.pi * t))

        spine = [point(step / 8) for step in range(9)]
        pygame.draw.lines(image, "#3c594b", False, spine, 2)
        pygame.draw.lines(image, "#8c9c7b", False, spine, 1)
        for t in (.25, .40, .55, .70, .84):
            center = point(t)
            direction = (point(t + .03) - point(t - .03)).normalize()
            for side in (-1, 1):
                leaf_tip = center + direction.rotate(90) * side * (7 - 3 * t) + direction * 3
                pygame.draw.polygon(image, rng.choice(("#4b6c55", "#68866c", "#839a7c")),
                                    [center - direction, leaf_tip, center + direction * 2])


@lru_cache(maxsize=168)
def _tree_source(kind, variant):
    rng = random.Random(seed_for(("tree", kind, variant)))
    image = pygame.Surface((50, 70), pygame.SRCALPHA)
    pygame.draw.polygon(image, (32, 46, 32, 65), [(9, 61), (15, 59), (35, 59),
                                               (43, 62), (40, 65), (16, 66), (8, 64)])
    plant = {"bamboo": _bamboo, "conifer": _conifer, "shrub": _shrub, "fern": _fern}.get(kind)
    if plant is not None:
        plant(image, rng)
        return image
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
               if cherry else (
                   ("#344531", "#4c6640", "#6b854c", "#879b5d", "#9eab74", "#aeb98a"),
                   ("#2d493c", "#3e6b4f", "#60865d", "#7e9c72", "#96ae87", "#a8bb99"),
                   ("#474b32", "#636f3e", "#858d4d", "#a0a461", "#b2b179", "#c1bc8c"),
               )[variant % 3])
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
    for _ in range(220 if cherry else 22):
        x, y = rng.randrange(3, 47), rng.randrange(4, 41)
        if mask.get_at((x, y)):
            color = palette[rng.choice((1, 2, 2, 3, 3, 4, 5) if cherry else (2, 2, 3))]
            width, height = ((rng.choice((1, 2, 2, 3)), rng.choice((1, 1, 2))) if cherry else
                             (rng.randrange(3, 6), rng.choice((2, 3))))
            pygame.draw.rect(crown, color, (x, y, width, height))
    if not cherry and variant % 6 == 0:
        # Small warm new-growth masses give neighboring green crowns a cue
        # of their own, without scattering bright pixels through every tree.
        for x, y in ((13, 15), (30, 10)):
            _leaf_blob(crown, "#987b58", (x, y), 8, 5)
            _leaf_blob(crown, "#b59b72", (x - 1, y - 1), 4, 3)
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


def shape_trees(shape):
    """Each authored tree shape becomes one tree of its explicit species."""
    x = shape.bounds.centerx
    y = shape.bounds.bottom - max(1, shape.bounds.height * .10)
    size = max(12, min(24, max(shape.bounds.width, shape.bounds.height) * 1.45))
    return [tree_prop(x, y, shape.kind, seed_for(shape.id), size)]


@lru_cache(maxsize=2048)
def _forest_coverage_thresholds(bx, by):
    """Spread each density level across a small block instead of coin flips."""
    # Ordered ranks distribute the first half of the plants across both axes.
    # Vary blocks while keeping the half-density checkerboard continuous
    # across their edges, where independent rotations could bunch plants up.
    ranks = ((0, 8, 2, 10), (12, 4, 14, 6),
             (3, 11, 1, 9), (15, 7, 13, 5))
    rng = random.Random(seed_for(("forest-coverage-block", bx, by)))
    transpose, reverse = rng.randrange(2), rng.randrange(2)
    thresholds = []
    for y in range(4):
        for x in range(4):
            px, py = (y, x) if transpose else (x, y)
            if reverse:
                px, py = 3 - px, 3 - py
            thresholds.append((ranks[py][px] + rng.random()) / 16)
    return tuple(thresholds)


def forest_cell_props(cx, cy, cell_size=128, *, coverage=1.0):
    """Return dense forest candidates for an integer-indexed world cell.

    ``coverage`` keeps a locally balanced fraction of sites without moving
    the remaining plants. The caller filters roots against the region mask. Roots
    can be recovered as (rect.x + image.width * 24/50) / ART_SCALE, depth.
    """
    result = []
    if coverage <= 0:
        return result
    # Stagger close-set rows so crowns overlap without exposing grid-shaped
    # clearings. Keep jitter below half a row to avoid large accidental gaps.
    spacing = 14
    left, top = cx * cell_size, cy * cell_size
    for gy in range(math.ceil(top / spacing), math.ceil((top + cell_size) / spacing)):
        for gx in range(math.ceil(left / spacing), math.ceil((left + cell_size) / spacing)):
            if coverage < 1:
                bx, local_x = divmod(gx, 4)
                by, local_y = divmod(gy, 4)
                if _forest_coverage_thresholds(bx, by)[local_y * 4 + local_x] >= coverage:
                    continue
            rng = random.Random(seed_for(("forest", gx, gy)))
            x = gx * spacing + (gy % 2) * (spacing // 2) + rng.randrange(-3, 4)
            y = gy * spacing + rng.randrange(-3, 4)
            # Nearby plants share a dominant species, with mixed understory
            # between groves. Each choice depends on world coordinates only.
            grove = random.Random(seed_for(("forest-grove", gx // 4, gy // 4)))
            dominant = grove.choice(("樹木", "樹木", "樹木", "bamboo", "conifer"))
            kind = (dominant if rng.random() < .68 else
                    rng.choices(("樹木", "bamboo", "conifer", "shrub", "fern"),
                                weights=(6, 3, 2, 2, 1))[0])
            # Leave breathing room around tall bamboo sprays. Low, spreading
            # understory occupies the alternate sites at the same density.
            if kind == "bamboo" and (gx + gy) % 2:
                kind = rng.choice(("shrub", "shrub", "fern"))
            plant_seed, size = rng.randrange(100000), rng.randrange(20, 29)
            if kind in ("shrub", "fern"):
                size += 2
            result.append(tree_prop(x, y, kind, plant_seed, size))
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


def fence_props(shape, section=_fence_section):
    """Follow the actual sampled SVG curves with short rail sections, wooden unless told."""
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
            result.append(section(a, b, seed_for((shape.id, line_index, index))))
    return result
