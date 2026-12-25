"""Pixel-art white construction hoarding and misty interior for future-campus zones.

All fence panels and mist banks join the shared ground-depth prop queue on the
two-pixels-per-world-unit grid, so buildings south of a construction site
naturally render their raised facades and roofs in front without being clipped.
"""
from functools import lru_cache
import math
import random

import pygame

from .art_types import ART_SCALE, Prop, seed_for

FENCE_HEIGHT = 8.0  # World units (= 16 native art pixels).
FENCE_STEP = 6.0    # World units between vertical posts along the perimeter.
_BAYER_4X4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


@lru_cache(maxsize=2)
def construction_ground_tile():
    """Seamless pale misty pixel-art ground wash with crisp Bayer dithering."""
    size = 64
    tile = pygame.Surface((size, size), pygame.SRCALPHA)
    rng = random.Random(seed_for("construction-ground-mist"))
    # Subtle pale-fog base that lets only hints of ground/road show through.
    base_colors = ((230, 236, 234, 212), (222, 230, 227, 206), (237, 242, 240, 220))
    for y in range(size):
        for x in range(size):
            bayer = _BAYER_4X4[y & 3][x & 3]
            if bayer < 6:
                tile.set_at((x, y), base_colors[2])
            elif bayer < 12:
                tile.set_at((x, y), base_colors[0])
            else:
                tile.set_at((x, y), base_colors[1])
    # Soft stepped pixel fog wisps across the tile.
    for _ in range(14):
        cx, cy = rng.randrange(size), rng.randrange(size)
        rx, ry = rng.randrange(5, 13), rng.randrange(3, 7)
        color = rng.choice(((244, 248, 246, 232), (213, 223, 220, 218)))
        for dy in range(-ry, ry + 1):
            inset = 2 if abs(dy) == ry else (1 if abs(dy) == ry - 1 else 0)
            for dx in range(-rx + inset, rx - inset + 1):
                if (abs(dx) == rx - inset or abs(dy) == ry) and ((cx + dx + cy + dy) & 1):
                    continue
                tile.set_at(((cx + dx) % size, (cy + dy) % size), color)
    return tile


def veil_building_prop(prop):
    """Turn an interior building prop into a faint, foggy pixel silhouette."""
    src = prop.image
    w, h = src.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    fog_r, fog_g, fog_b = 228, 235, 233
    src_px = pygame.PixelArray(src)
    out_px = pygame.PixelArray(out)
    ox, oy = prop.rect.x, prop.rect.y
    try:
        for y in range(h):
            wy = oy + y
            row_bayer = _BAYER_4X4[wy & 3]
            for x in range(w):
                raw = src_px[x, y]
                r, g, b, a = src.unmap_rgb(raw)
                if a == 0:
                    continue
                # Desaturate and lift heavily toward mist so the building reads
                # only as a faint, hazy silhouette inside the construction site.
                lum = (77 * r + 150 * g + 29 * b) >> 8
                # Keep a gentle contrast cue for roofs and window rhythms.
                nr = int(lum * 0.28 + fog_r * 0.72)
                ng = int(lum * 0.28 + fog_g * 0.72)
                nb = int(lum * 0.30 + fog_b * 0.70)
                # Subtle pixel dithering into fog tones.
                bayer = row_bayer[(ox + x) & 3]
                if bayer >= 11:
                    nr = min(250, nr + 8)
                    ng = min(252, ng + 8)
                    nb = min(251, nb + 7)
                out_px[x, y] = out.map_rgb((nr, ng, nb, min(255, int(a * 0.88))))
    finally:
        del src_px
        del out_px
    return Prop(out, prop.rect.copy(), prop.depth, prop.kind, occluder_id=prop.occluder_id, overhang=prop.overhang)


def _fence_panel(a, b, seed):
    """Build one crisp pixel-art white construction hoarding panel."""
    a, b = pygame.Vector2(a), pygame.Vector2(b)
    rng = random.Random(seed)
    h_px = round(FENCE_HEIGHT * ART_SCALE)
    left = math.floor(min(a.x, b.x) * ART_SCALE) - 4
    top = math.floor((min(a.y, b.y) - FENCE_HEIGHT) * ART_SCALE) - 3
    right = math.ceil(max(a.x, b.x) * ART_SCALE) + 5
    bottom = math.ceil(max(a.y, b.y) * ART_SCALE) + 4
    image = pygame.Surface((max(1, right - left), max(1, bottom - top)), pygame.SRCALPHA)

    def pt(point, lift=0.0):
        return (round(point.x * ART_SCALE - left), round((point.y - lift) * ART_SCALE - top))

    pa, pb = pt(a), pt(b)
    ta, tb = pt(a, FENCE_HEIGHT), pt(b, FENCE_HEIGHT)

    # Soft ground contact shadow under the hoarding base.
    pygame.draw.line(image, (34, 44, 42, 72), (pa[0], pa[1] + 1), (pb[0], pb[1] + 1), 4)

    # Shade side-angled panels slightly cooler so corners read cleanly in 3/4 view.
    delta = b - a
    side_facing = abs(delta.y) > abs(delta.x) * 1.15
    body_color = "#dfe7e4" if side_facing else "#f2f6f4"
    rib_dark = "#c6d2ce" if side_facing else "#d8e1de"
    rib_light = "#eef3f1" if side_facing else "#ffffff"
    band_color = "#cfd9d6" if side_facing else "#e2eae7"

    # Solid white hoarding wall polygon.
    wall_quad = [ta, tb, pb, pa]
    pygame.draw.polygon(image, body_color, wall_quad)

    # Horizontal mid stiffening rail and bottom curb.
    pygame.draw.line(image, band_color, pt(a, FENCE_HEIGHT * 0.52), pt(b, FENCE_HEIGHT * 0.52), 2)
    pygame.draw.line(image, "#8c9a95", pt(a, 1.0), pt(b, 1.0), 2)
    pygame.draw.line(image, "#5d6b67", pa, pb, 1)

    # Corrugated vertical panel seams along the sheet.
    length_px = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    rib_count = max(1, int(length_px // 4))
    for i in range(1, rib_count):
        t = i / rib_count
        rx = round(pa[0] + (pb[0] - pa[0]) * t)
        ry = round(pa[1] + (pb[1] - pa[1]) * t)
        pygame.draw.line(image, rib_dark, (rx, ry - h_px + 2), (rx, ry - 2), 1)
        if rx + 1 < image.get_width() and rng.random() < 0.7:
            pygame.draw.line(image, rib_light, (rx + 1, ry - h_px + 3), (rx + 1, ry - 3), 1)

    # Crisp top rail & subtle outline so the white hoarding pops against pale mist.
    pygame.draw.line(image, "#c8d3cf", (ta[0], ta[1] + 2), (tb[0], tb[1] + 2), 1)
    pygame.draw.line(image, "#ffffff", (ta[0], ta[1] + 1), (tb[0], tb[1] + 1), 1)
    pygame.draw.line(image, "#768580", ta, tb, 1)

    # Steel support posts at each panel joint.
    for x, y in (pa, pb):
        pygame.draw.rect(image, "#7b8a85", (x - 1, y - h_px - 1, 3, h_px + 2))
        pygame.draw.line(image, "#e4ece9", (x, y - h_px), (x, y - 1), 1)
        pygame.draw.line(image, "#ffffff", (x - 1, y - h_px), (x - 1, y - 2), 1)
        pygame.draw.rect(image, "#f2f6f4", (x - 1, y - h_px - 1, 2, 1))

    return Prop(
        image,
        pygame.Rect(left, top, image.get_width(), image.get_height()),
        (a.y + b.y) / 2,
        "construction-fence",
    )


def construction_fence_props(shape):
    """Build depth-sorted white construction hoarding segments along the perimeter."""
    contours = list(shape.lines)
    if not contours:
        contours = [(poly, True) for poly in shape.polygons if len(poly) >= 3]
    result = []
    for line_index, (points, _closed) in enumerate(contours):
        pts = list(points)
        if len(pts) < 2:
            continue
        if pygame.Vector2(pts[0]).distance_squared_to(pts[-1]) > 1e-6:
            pts.append(pts[0])
        path = [pygame.Vector2(p) for p in pts]
        posts = [path[0]]
        remaining = FENCE_STEP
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
                remaining = FENCE_STEP
            remaining -= length
        if posts[-1].distance_squared_to(path[-1]) > 0.25:
            posts.append(path[-1])
        for index, (a, b) in enumerate(zip(posts, posts[1:])):
            if a.distance_squared_to(b) > 0.04:
                result.append(_fence_panel(a, b, seed_for(("cfence", shape.id, line_index, index))))
    return result


def _mist_band(width, height, seed):
    """Draw a wide, horizontal pixel-art mist drift with soft Bayer-dithered edges."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    # Build a smooth horizontal fog density field quantized onto crisp pixel steps.
    p1 = rng.uniform(0, math.tau)
    p2 = rng.uniform(0, math.tau)
    p3 = rng.uniform(0, math.tau)
    f1 = rng.uniform(1.6, 2.8)
    f2 = rng.uniform(3.2, 5.0)
    tones = (
        (225, 233, 230, 128),
        (235, 241, 239, 152),
        (244, 248, 246, 174),
    )
    half_w = max(1.0, width * 0.5)
    half_h = max(1.0, height * 0.5)
    for py in range(height):
        # Taper softly at top & bottom of the band.
        vy = abs((py + 0.5) - half_h) / half_h
        for px in range(width):
            vx = abs((px + 0.5) - half_w) / half_w
            # Irregular horizontal wave modulation so wisps flow naturally.
            u = px / max(1, width)
            v = py / max(1, height)
            wave = (0.50 * math.sin(u * math.tau * f1 + p1)
                    + 0.30 * math.cos(u * math.tau * f2 + v * 3.1 + p2)
                    + 0.20 * math.sin((u * 1.7 - v * 2.3) * math.tau + p3))
            # Soft rectangular-ribbon falloff (much less bubbly than circles).
            edge = max(vx ** 2.4, vy ** 1.8)
            density = (1.0 - edge) * (0.72 + 0.28 * wave)
            if density <= 0.08:
                continue
            bayer = _BAYER_4X4[py & 3][px & 3] / 16.0
            if density < 0.42:
                if (density - 0.08) / 0.34 <= bayer:
                    continue
                surface.set_at((px, py), tones[0])
            elif density < 0.68:
                level = 1 if (density - 0.42) / 0.26 > bayer else 0
                surface.set_at((px, py), tones[level])
            else:
                level = 2 if (density - 0.68) / 0.32 > bayer else 1
                surface.set_at((px, py), tones[level])
    return surface


def _column_bottoms(mask):
    """Return the maximum local Y coordinate inside mask for each column X."""
    w, h = mask.get_size()
    bottoms = [-1] * w
    for x in range(w):
        for y in range(h - 1, -1, -1):
            if mask.get_at((x, y)):
                bottoms[x] = y
                break
    return bottoms


def construction_mist_props(shape):
    """Generate depth-sorted horizontal pixel-art mist layers inside the site."""
    mask = shape.mask
    w, h = mask.get_size()
    if w < 6 or h < 6 or not mask.count():
        return []
    bottoms = _column_bottoms(mask)
    native_mask = pygame.mask.from_surface(
        pygame.transform.scale(
            mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
            (w * ART_SCALE, h * ART_SCALE),
        )
    )
    rng = random.Random(seed_for(("cmist", shape.id)))
    step_x, step_y = 34, 16  # Wide overlapping horizontal mist drifts.
    props = []
    for row_index, gy in enumerate(range(4, h - 2, step_y)):
        x_shift = (row_index % 2) * (step_x // 2)
        for gx in range(4 + x_shift, w - 2, step_x):
            wx = gx + rng.randint(-6, 6)
            wy = gy + rng.randint(-3, 3)
            if not (0 <= wx < w and 0 <= wy < h) or not mask.get_at((wx, wy)):
                continue
            band_w = rng.randrange(96, 148, 2)
            band_h = rng.randrange(28, 44, 2)
            band = _mist_band(band_w, band_h, seed_for(("cmist-band", shape.id, gx, gy)))
            # Position in local native art coordinates, lifted slightly so fog
            # drifts above the ground and across veiled interior buildings.
            lx = wx * ART_SCALE - band_w // 2
            ly = wy * ART_SCALE - band_h // 2 - 8
            clip = pygame.Mask((band_w, band_h))
            clip.draw(native_mask, (-lx, -ly))
            if clip.count() < 24:
                continue
            band.blit(
                clip.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
                (0, 0),
                special_flags=pygame.BLEND_RGBA_MULT,
            )
            # Keep depth above interior buildings at this row, yet strictly behind
            # the south fence and any building located south of any touched column.
            span_x0 = max(0, lx // ART_SCALE)
            span_x1 = min(w - 1, (lx + band_w) // ART_SCALE)
            span_bottoms = [bottoms[x] for x in range(span_x0, span_x1 + 1) if bottoms[x] >= 0]
            if not span_bottoms:
                continue
            col_bottom = min(span_bottoms)
            depth = min(shape.bounds.y + col_bottom - 0.5, shape.bounds.y + wy + 22.0)
            rect = pygame.Rect(
                shape.bounds.x * ART_SCALE + lx,
                shape.bounds.y * ART_SCALE + ly,
                band_w,
                band_h,
            )
            props.append(Prop(band, rect, depth, "construction-mist"))
    return props
