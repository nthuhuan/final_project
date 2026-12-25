"""國立清華大學宏亮美術館 (Hong Liang Art Museum, 大尺建築 + 郭旭原聯合建築師事務所).

Exterior photographs, renderings and aerial references followed:
- NTHU Division of Construction & Maintenance completed photos (2025-04-22):
  https://construc.site.nthu.edu.tw/p/406-1167-285165,r11208.php?Lang=zh-tw
  (WNW lawn elevation showing the three floating upper volumes, pale sage-silver
  vertical standing-seam titanium-zinc North/South boxes, warm light-grey
  fair-faced concrete Center box with horizontal formwork lift seams, silver
  aluminum soffits, deeply recessed dark-mullioned 1F glass curtain walls,
  cylindrical fair-faced concrete core drum, dark angled V-columns, square SW
  entrance piers and dark vertical-bar sunken courtyard railings).
- KHAA (大尺建築) project page & longitudinal section:
  https://www.khaa.com.tw/portfolio_page/%e6%b8%85%e8%8f%af%e5%a4%a7%e5%ad%b8%e5%ae%8f%e4%ba%ae%e7%be%8e%e8%a1%93%e9%a4%a8/
- Google Maps satellite imagery (24.78658°N, 120.99015°E) and 2026 drone aerial
  views showing all four roof zones:
  1. South (SSW) floating titanium-zinc box: 5 parallel E-W sawtooth skylight
     ridges framed inside a crisp white parapet.
  2. Center fair-faced concrete box: wide white parapet framing a deep green
     planted sedum roof with a circular white skylight dome near its SW corner,
     raised white square stair/elevator core penthouse and open exterior metal
     roof stair along its East side.
  3. North (NNE) floating titanium-zinc box: bright white L/U-shaped flat roof
     wrapping a recessed East/NE pale-tan mechanical louver well, floating above
     the recessed dark-mullioned 1F glass lobby and V-shaped dark columns.
  4. NE 1-story terracotta red-brick annex wing projecting NNE with an
     olive-green planted roof.

map.svg rotates the South Campus ~144° clockwise from true North so that:
- Top (v=0, edges 0..21) is the real South (SSW) road-facing end.
- Bottom (v=325, edges 7..8 and 9..10) is the real North (NNE) front facing the
  game camera directly.
- Left (u=0, edge 6..7) is the real East (ESE) forest-facing flank tilting
  slightly down-right (~4.4°) into camera view.
- Right (u=108..155, edges 10..21) is the real West (WNW) Great Lawn side,
  including the recessed interstitial gap (11..14) and the cantilevered West
  café/gallery wing (15..18).
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..plan_canvas import shade


# Stepped architectural heights in native art pixels (ART_SCALE = 2).
SOUTH_H = 34       # South floating titanium-zinc box (21 px upper + 13 px 1F undercroft).
NECK_H = 30        # Recessed white bridge/connector between South and Center boxes.
CENTER_H = 42      # Tallest Center fair-faced concrete box (26 px upper + 16 px 1F lobby).
WEST_H = 30        # West cantilevered concrete & glass café/gallery wing (15..18).
SLOT_H = 32        # Recessed glazed interstitial slot & 2F East glazed atrium.
NORTH_H = 38       # North floating titanium-zinc box (23 px upper + 15 px 1F glass & V-cols).
BRICK_H = 16       # NE 1-story terracotta red-brick annex wing (7..8..9).
PENT_RISE = 8      # Raised white stair/elevator core penthouse on Center Box roof.
MAX_H = CENTER_H + PENT_RISE + 12

# Directional lighting harmonized with neighboring South Campus buildings.
EAST_LIGHT = 1.00
NORTH_LIGHT = 0.93

# Exact traced 22-vertex native-pixel outline of 宏亮美術館 from building_art._rings.
OUTLINE = (
    (30.5, 4.5), (35.5, 62.0), (50.5, 61.0), (51.0, 72.0),
    (13.0, 76.0), (16.5, 113.0), (1.5, 114.5), (18.0, 330.5),
    (46.0, 329.0), (43.5, 299.5), (123.5, 293.5), (116.5, 215.0),
    (109.0, 216.0), (106.5, 195.5), (126.5, 194.5), (120.5, 137.0),
    (158.5, 133.5), (153.5, 86.0), (117.5, 88.5), (116.0, 66.5),
    (93.5, 68.5), (88.0, 0.0),
)

# Titanium-zinc vertical standing-seam panels (North & South floating boxes).
ZINC_BASE = "#cfd7d2"
ZINC_LIGHT = "#dfe6e1"
ZINC_SHADE = "#b7c1bc"
ZINC_SEAM = "#9ea9a4"
ZINC_DRIP = "#727d79"

# Warm light-grey fair-faced architectural concrete (清水混凝土, Center box & West wing).
CONC_BASE = "#dedbd2"
CONC_LIGHT = "#ebe8df"
CONC_MID = "#d0cdc3"
CONC_SEAM = "#b7b3a8"
CONC_TIE = "#99958b"
CONC_DRIP = "#7a776e"

# Cylindrical exposed concrete core drum & cantilevered aluminum soffits.
DRUM_BASE = "#ccc9bf"
DRUM_LIGHT = "#e3e0d7"
DRUM_SHADE = "#9b988f"
SOFFIT_LIGHT = "#e5e7e4"
SOFFIT_JOINT = "#c3c7c4"
SOFFIT_DEEP = "#454e53"

# Deeply recessed 1F glass curtain wall, dark charcoal mullions, V-columns & gallery glow.
MULLION = "#23292d"
MULLION_LIGHT = "#424c52"
GLASS_DARK = "#25363e"
GLASS_MID = "#39525c"
GLASS_SKY = "#6f8d96"
GLASS_LAWN = "#4f6d59"
GALLERY_WARM = "#d5be8e"
GALLERY_GLOW = "#efe0b3"
PLAZA_LIGHT = "#d6d4cc"
PLAZA_SHADE = "#a9a79f"

# NE 1-story terracotta red-brown brick wing.
BRICK_BASE = "#9f5d47"
BRICK_LIGHT = "#b6725a"
BRICK_DARK = "#7d4534"
BRICK_COPING = "#d8d6ce"

# Roof membranes, parapets, 5 sawtooth skylights, planted sedum turf & mechanical well.
ROOF_WHITE = "#ebeae4"
ROOF_WHITE_HI = "#f7f6f1"
ROOF_WHITE_SHADE = "#d2d1ca"
PARAPET_TOP = "#f5f4ee"
PARAPET_MID = "#dcdbd3"
PARAPET_IN = "#9e9d95"
ROOF_SHADOW = "#8a8981"

SAW_TOP = "#f4f3ec"
SAW_SLOPE = "#deddd4"
SAW_GLASS = "#37464e"
SAW_TROUGH = "#54656e"

TURF_BASE = "#466242"
TURF_LIGHT = "#57754f"
TURF_DARK = "#364f33"
TURF_MOSS = "#657d55"
GRAVEL = "#c4c1b7"
SKYLIGHT_RING = "#f2f2ec"
SKYLIGHT_DOME = "#b8cbd0"

WELL_FLOOR = "#c5beae"
WELL_SHADOW = "#7d7970"
LOUVER_TOP = "#ddd7c8"
LOUVER_SLAT = "#9f998c"

PENT_TOP = "#f4f3ed"
PENT_WALL = "#dfded6"
PENT_SHADE = "#b7b6ae"
STAIR_TREAD = "#ecebe4"
STAIR_RISER = "#8f928d"


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _canonical(rings, tolerance=2.5):
    """Order the 22-vertex outline to match OUTLINE regardless of start or winding."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return None
    n = len(OUTLINE)
    ring = list(rings[0])
    for candidate in (ring, list(reversed(ring))):
        first = min(range(n), key=lambda i: candidate[i].distance_to(OUTLINE[0]))
        ordered = candidate[first:] + candidate[:first]
        if all(ordered[i].distance_to(OUTLINE[i]) <= tolerance for i in range(n)):
            return ordered
    return None


def _axes(c):
    """Return (origin_uv, axis_w, axis_n) aligned to the long East edge c[6]->c[7]."""
    axis_n = (c[7] - c[6]).normalize()
    axis_w = pygame.Vector2(axis_n.y, -axis_n.x)
    origin_uv = c[6] + axis_n * (c[0] - c[6]).dot(axis_n)
    return origin_uv, axis_w, axis_n


def _uv_of(pt, origin_uv, axis_w, axis_n):
    delta = pt - origin_uv
    return delta.dot(axis_w), delta.dot(axis_n)


def _poly_mask(size, origin_uv, axis_w, axis_n, u0, v0, u1, v1):
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pts = [
        origin_uv + axis_w * u + axis_n * v
        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    ]
    pygame.draw.polygon(surf, (255, 255, 255, 255), [(round(p.x), round(p.y)) for p in pts])
    return pygame.mask.from_surface(surf)


def _partition_masks(mask, c):
    """Split the exact footprint mask into 7 disjoint stepped-volume masks."""
    size = mask.get_size()
    origin_uv, axis_w, axis_n = _axes(c)
    remaining = mask.copy()

    def take(u0, v0, u1, v1):
        box = _poly_mask(size, origin_uv, axis_w, axis_n, u0, v0, u1, v1)
        part = remaining.overlap_mask(box, (0, 0))
        remaining.erase(part, (0, 0))
        return part

    south_mask = take(30, -8, 104, 58.0)
    neck_mask = take(46, 57.5, 96.0, 69.0)
    west_mask = take(117.8, 89.0, 164, 140.0)
    center_mask = take(-8, 66.0, 124.0, 196.5)
    # Keep the tiny SW Center corner (13..14) inside center_mask, then carve the slot.
    slot_mask = take(-8, 196.0, 100.5, 216.5)
    north_mask = take(-8, 215.5, 118.0, 295.2)
    brick_mask = take(-8, 294.5, 34.0, 334.0)

    # Assign any remaining boundary pixel (rounding along oblique edges) to its nearest zone.
    if remaining.count():
        zones = (
            (south_mask, 58.0),
            (neck_mask, 69.0),
            (center_mask, 196.5),
            (slot_mask, 216.5),
            (north_mask, 295.2),
            (brick_mask, 400.0),
        )
        for rect in remaining.get_bounding_rects():
            for y in range(rect.top, rect.bottom):
                for x in range(rect.left, rect.right):
                    if not remaining.get_at((x, y)):
                        continue
                    u, v = _uv_of(pygame.Vector2(x, y), origin_uv, axis_w, axis_n)
                    if 89.0 <= v <= 140.0 and u > 117.8:
                        west_mask.set_at((x, y), 1)
                    else:
                        for target, vmax in zones:
                            if v < vmax:
                                target.set_at((x, y), 1)
                                break
    return (
        south_mask,
        neck_mask,
        center_mask,
        west_mask,
        slot_mask,
        north_mask,
        brick_mask,
    )


# ---------------------------------------------------------------------------
# Upright elevation textures (column-sheared onto North & East facades)
# ---------------------------------------------------------------------------

def _paint_zinc_band(wall, top, band_h, rng):
    """Pale cool silver-sage vertical standing-seam titanium-zinc upper box."""
    w = wall.get_width()
    wall.fill(ZINC_BASE, (0, top, w, band_h))
    wall.fill(ZINC_LIGHT, (0, top, w, 1))
    for x in range(0, w, 4):
        pan_w = min(4, w - x)
        if rng.random() < 0.35:
            wall.fill(ZINC_SHADE, (x, top + 1, pan_w, max(0, band_h - 2)))
        wall.fill(ZINC_SEAM, (x, top, 1, max(0, band_h - 1)))
        if x + 1 < w:
            wall.fill(ZINC_LIGHT, (x + 1, top + 1, 1, max(0, band_h - 3)))
    wall.fill(ZINC_DRIP, (0, top + band_h - 1, w, 1))


def _paint_concrete_band(wall, top, band_h, rng, *, lifts=4):
    """Warm light-grey fair-faced concrete (清水混凝土) with formwork lift seams."""
    w = wall.get_width()
    wall.fill(CONC_BASE, (0, top, w, band_h))
    wall.fill(CONC_LIGHT, (0, top, w, 1))
    step = max(4, band_h // lifts)
    for k in range(lifts):
        y0 = top + 1 + k * step
        y1 = min(top + band_h - 1, y0 + step)
        if y0 >= y1:
            break
        if k % 2 == 1:
            wall.fill(CONC_MID, (0, y0, w, y1 - y0))
        if k > 0:
            wall.fill(CONC_SEAM, (0, y0, w, 1))
        # Subtle vertical panel joints & architectural formwork tie-hole dots.
        for x in range(6, w - 2, 10):
            wall.fill(CONC_SEAM, (x, y0, 1, y1 - y0))
            if y0 + 2 < y1 and rng.random() < 0.75:
                wall.fill(CONC_TIE, (x - 3, y0 + 2, 1, 1))
                if x + 3 < w:
                    wall.fill(CONC_TIE, (x + 3, y0 + 2, 1, 1))
    wall.fill(CONC_DRIP, (0, top + band_h - 1, w, 1))


def _paint_soffit_and_glass(wall, soffit_y, height, rng, *, mullions=7, warm=True):
    """Bright silver aluminum cantilever soffit over deeply recessed 1F glass."""
    w = wall.get_width()
    # Smooth light-silver aluminum composite soffit (倒吊鋁芯複合板) + deep recess shadow.
    wall.fill(SOFFIT_LIGHT, (0, soffit_y, w, 2))
    for x in range(5, w, 8):
        wall.fill(SOFFIT_JOINT, (x, soffit_y, 1, 2))
    wall.fill(SOFFIT_DEEP, (0, soffit_y + 2, w, 1))

    glass_y = soffit_y + 3
    glass_h = max(2, height - glass_y - 2)
    wall.fill(GLASS_DARK, (0, glass_y, w, glass_h))
    wall.fill(GLASS_MID, (0, glass_y + 1, w, max(1, glass_h - 2)))

    # Subtle sky/lawn reflections and warm museum interior gallery lighting.
    for x in range(1, w - 1, mullions):
        pane_w = min(mullions - 1, w - x)
        if pane_w <= 0:
            continue
        if rng.random() < 0.55:
            wall.fill(GLASS_SKY, (x, glass_y + 1, max(1, pane_w - 1), 2))
        if glass_h >= 7:
            wall.fill(GLASS_LAWN, (x, glass_y + glass_h - 3, pane_w, 2))
        if warm and glass_h >= 6 and rng.random() < 0.65:
            wall.fill(GALLERY_WARM, (x + 1, glass_y + 3, max(1, pane_w - 2), 3))
            if rng.random() < 0.5:
                wall.fill(GALLERY_GLOW, (x + 1, glass_y + 3, max(1, pane_w - 3), 1))

    # Crisp dark charcoal horizontal transom & vertical mullions.
    transom_y = glass_y + max(2, glass_h // 2)
    wall.fill(MULLION, (0, transom_y, w, 1))
    for x in range(0, w, mullions):
        wall.fill(MULLION, (x, glass_y, 1, glass_h))

    # Pale light-grey concrete plaza plinth at ground level.
    wall.fill(PLAZA_LIGHT, (0, height - 2, w, 1))
    wall.fill(PLAZA_SHADE, (0, height - 1, w, 1))


def _paint_north_box_front(width, rng):
    """Hero North facade (edge 9->10): floating titanium-zinc box, recessed glass & V-columns."""
    wall = pygame.Surface((max(1, width), NORTH_H), pygame.SRCALPHA)
    _paint_zinc_band(wall, 0, 23, rng)
    _paint_soffit_and_glass(wall, 23, NORTH_H, rng, mullions=7, warm=True)

    # Brighten lobby panes slightly right behind the V-columns so their silhouette pops clearly.
    foot_y = NORTH_H - 2
    soffit_y = 24
    for cx_ratio in (0.25, 0.71):
        cx = round(width * cx_ratio)
        spread = 5
        if cx - spread >= 2 and cx + spread < width - 2:
            wall.fill(GLASS_SKY, (cx - spread + 1, soffit_y + 2, spread * 2 - 2, 3))
            wall.fill(GALLERY_WARM, (cx - spread + 2, soffit_y + 5, spread * 2 - 4, 4))
            # Crisp dark charcoal V-shaped twin structural columns with sunlit steel edge.
            pygame.draw.line(wall, MULLION, (cx, foot_y), (cx - spread, soffit_y), 2)
            pygame.draw.line(wall, MULLION, (cx, foot_y), (cx + spread, soffit_y), 2)
            pygame.draw.line(wall, "#5b676e", (cx - 1, foot_y - 1), (cx - spread - 1, soffit_y + 1), 1)
            pygame.draw.line(wall, "#5b676e", (cx + 1, foot_y - 1), (cx + spread - 1, soffit_y + 1), 1)
            wall.fill(PLAZA_LIGHT, (cx - 1, foot_y, 3, 1))
    # Slender angled dark steel post near the NW corner.
    if width >= 20:
        px = width - 5
        pygame.draw.line(wall, MULLION, (px, foot_y), (px - 2, soffit_y), 2)
        pygame.draw.line(wall, "#5b676e", (px - 1, foot_y - 1), (px - 3, soffit_y + 1), 1)
    return shade(wall, NORTH_LIGHT)


def _paint_north_box_over_brick(width, rng):
    """Upper floating titanium-zinc wall rising cleanly above the 1-story NE brick wing."""
    wall = pygame.Surface((max(1, width), NORTH_H), pygame.SRCALPHA)
    _paint_zinc_band(wall, 0, 23, rng)
    _paint_soffit_and_glass(wall, 23, NORTH_H, rng, mullions=6, warm=False)
    return shade(wall, NORTH_LIGHT)


def _paint_brick_wall(width, rng, light=NORTH_LIGHT):
    """NE 1-story terracotta red-brown brick wing (7->8 and lower East flank)."""
    wall = pygame.Surface((max(1, width), BRICK_H), pygame.SRCALPHA)
    wall.fill(BRICK_BASE)
    wall.fill(BRICK_COPING, (0, 0, width, 2))
    wall.fill(BRICK_DARK, (0, 2, width, 1))
    for y in range(3, BRICK_H - 2, 2):
        wall.fill(BRICK_DARK, (0, y + 1, width, 1))
        offset = (y // 2) % 2 * 2
        for x in range(offset, width, 4):
            if rng.random() < 0.45:
                wall.fill(BRICK_LIGHT, (x, y, min(3, width - x), 1))
    # Dark recessed horizontal window/service door opening on the North end.
    if width >= 18:
        dx0, dx1 = width // 4, width - width // 4
        wall.fill(MULLION, (dx0, 5, dx1 - dx0, BRICK_H - 7))
        wall.fill(GLASS_MID, (dx0 + 1, 6, dx1 - dx0 - 2, BRICK_H - 9))
        wall.fill(GLASS_SKY, (dx0 + 1, 6, max(1, (dx1 - dx0 - 2) // 2), 2))
        wall.fill(GALLERY_WARM, (dx0 + 2, 9, max(1, (dx1 - dx0 - 4) // 2), 2))
        wall.fill(MULLION, ((dx0 + dx1) // 2, 5, 1, BRICK_H - 7))
    wall.fill(PLAZA_LIGHT, (0, BRICK_H - 2, width, 1))
    wall.fill(PLAZA_SHADE, (0, BRICK_H - 1, width, 1))
    return shade(wall, light)


def _paint_center_north_wall(width, rng):
    """Center fair-faced concrete box North facade (edge 13->14 and step over slot)."""
    wall = pygame.Surface((max(1, width), CENTER_H), pygame.SRCALPHA)
    _paint_concrete_band(wall, 0, 26, rng, lifts=4)
    _paint_soffit_and_glass(wall, 26, CENTER_H, rng, mullions=6, warm=True)
    # Recessed concrete structural pier near the left inner corner.
    if width >= 12:
        wall.fill(DRUM_BASE, (1, 28, 3, CENTER_H - 30))
        wall.fill(DRUM_LIGHT, (1, 28, 1, CENTER_H - 30))
        wall.fill(DRUM_SHADE, (3, 28, 1, CENTER_H - 30))
    return shade(wall, NORTH_LIGHT)


def _paint_west_pavilion_wall(width, rng):
    """West cantilevered concrete & glass café/gallery wing (edge 15->16) with concrete drum."""
    wall = pygame.Surface((max(1, width), WEST_H), pygame.SRCALPHA)
    _paint_concrete_band(wall, 0, 16, rng, lifts=3)
    _paint_soffit_and_glass(wall, 16, WEST_H, rng, mullions=6, warm=True)
    # Iconic cylindrical exposed fair-faced concrete core drum peeking beneath the overhang.
    if width >= 16:
        dx = 2
        dw = 9
        wall.fill(DRUM_BASE, (dx, 18, dw, WEST_H - 20))
        wall.fill(DRUM_LIGHT, (dx + 1, 18, 3, WEST_H - 20))
        wall.fill(CONC_LIGHT, (dx + 2, 18, 1, WEST_H - 20))
        wall.fill(DRUM_SHADE, (dx + dw - 2, 18, 2, WEST_H - 20))
        wall.fill(CONC_SEAM, (dx, 23, dw, 1))
        wall.fill(PLAZA_LIGHT, (dx, WEST_H - 2, dw, 1))
    return shade(wall, NORTH_LIGHT)


def _paint_south_box_north(width, rng):
    """South floating titanium-zinc box North return (edge 1->2) over sunken courtyard railing."""
    wall = pygame.Surface((max(1, width), SOUTH_H), pygame.SRCALPHA)
    _paint_zinc_band(wall, 0, 21, rng)
    _paint_soffit_and_glass(wall, 21, SOUTH_H, rng, mullions=5, warm=False)
    # Dark vertical-bar metal railing guarding the sunken B1 courtyard along the East edge.
    rail_y = SOUTH_H - 6
    wall.fill(MULLION, (0, rail_y, width, 1))
    for x in range(1, width, 3):
        wall.fill(MULLION, (x, rail_y, 1, 5))
    return shade(wall, NORTH_LIGHT)


def _paint_east_wall_strip(height, kind, rng):
    """Build a crisp East-facing (sunlit) elevation tile indexed by plan coordinate v."""
    w = 240
    wall = pygame.Surface((w, height), pygame.SRCALPHA)
    if kind == "south":
        _paint_zinc_band(wall, 0, 21, rng)
        _paint_soffit_and_glass(wall, 21, height, rng, mullions=6, warm=False)
    elif kind == "center":
        _paint_concrete_band(wall, 0, 26, rng, lifts=4)
        # Signature narrow horizontal ribbon window cut into the Center box's East wall.
        win_y = 16
        wall.fill(MULLION, (22, win_y, 76, 5))
        wall.fill(GLASS_MID, (23, win_y + 1, 74, 3))
        wall.fill(GLASS_SKY, (23, win_y + 1, 74, 1))
        for x in range(28, 96, 8):
            wall.fill(MULLION, (x, win_y, 1, 5))
        _paint_soffit_and_glass(wall, 26, height, rng, mullions=7, warm=True)
    elif kind == "slot":
        # 2-story projecting glazed East stairwell/atrium with dark mullions & landing line.
        wall.fill(CONC_LIGHT, (0, 0, w, 2))
        wall.fill(GLASS_DARK, (0, 2, w, height - 4))
        wall.fill(GLASS_MID, (0, 3, w, height - 6))
        for y in (4, 15):
            wall.fill(GLASS_SKY, (0, y, w, 2))
        wall.fill(CONC_SEAM, (0, height // 2, w, 2))     # 2F landing slab behind glazing.
        for x in range(0, w, 6):
            wall.fill(MULLION, (x, 2, 1, height - 4))
        wall.fill(MULLION, (0, height // 2 - 1, w, 1))
        wall.fill(PLAZA_LIGHT, (0, height - 2, w, 1))
        wall.fill(PLAZA_SHADE, (0, height - 1, w, 1))
    elif kind == "north":
        _paint_zinc_band(wall, 0, 23, rng)
        _paint_soffit_and_glass(wall, 23, height, rng, mullions=7, warm=True)
    elif kind == "brick":
        return _paint_brick_wall(w, rng, light=EAST_LIGHT)
    elif kind == "neck":
        wall.fill(ROOF_WHITE, (0, 0, w, 5))
        _paint_soffit_and_glass(wall, 5, height, rng, mullions=5, warm=False)
    return shade(wall, EAST_LIGHT)


def _emit_subvolume_walls(sub_mask, height, edge_fn, emit_fn, *, slice_w=3):
    """Emit column-sheared facade strips standing directly on sub_mask's bottom pixels."""
    bottom = sub_mask.copy()
    bottom.erase(sub_mask, (0, -1))
    columns_by_edge = {}
    seen = set()
    for run in bottom.get_bounding_rects():
        for y in range(run.top, run.bottom):
            for x in range(run.left, run.right):
                if (x, y) in seen or not bottom.get_at((x, y)):
                    continue
                seen.add((x, y))
                edge_id, tex, sx = edge_fn(x, y + 1)
                if tex is None:
                    continue
                sx = max(0, min(tex.get_width() - 1, sx))
                columns_by_edge.setdefault(edge_id, []).append((x, y + 1, tex, sx))

    for _, cells in sorted(columns_by_edge.items()):
        cells.sort()
        groups, current = [], [cells[0]]
        for cell in cells[1:]:
            last = current[-1]
            if cell[0] == last[0] + 1 and abs(cell[1] - last[1]) <= 3 and len(current) < slice_w:
                current.append(cell)
            else:
                groups.append(current)
                current = [cell]
        groups.append(current)
        for group in groups:
            left = group[0][0]
            top = min(foot for _, foot, _, _ in group) - height
            low = max(foot for _, foot, _, _ in group)
            strip = pygame.Surface((group[-1][0] - left + 1, low - top), pygame.SRCALPHA)
            for x, foot, tex, sx in group:
                strip.blit(tex, (x - left, foot - height - top), (sx, 0, 1, height))
            foot_mid = group[len(group) // 2][1]
            emit_fn(strip, left, top, foot_mid, "building-wall")


# ---------------------------------------------------------------------------
# Roofs (sampled from Google Maps satellite & 2026 drone aerial views)
# ---------------------------------------------------------------------------

def _draw_parapet_rim(surface, mask, pad, *, top_col=PARAPET_TOP, mid_col=PARAPET_MID, in_col=PARAPET_IN):
    eroded = mask
    for color in (top_col, mid_col, in_col):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        surface.blit(rim.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0)), (0, pad))
        eroded = inner


def _clip_to_mask(surface, mask, pad=0):
    cut = mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    if pad == 0:
        surface.blit(cut, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    else:
        full = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        full.blit(cut, (0, pad))
        surface.blit(full, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)


def _uv_quad(surface, pt_fn, color, u0, v0, u1, v1, z=0):
    pts = [pt_fn(u, v, z) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    pygame.draw.polygon(surface, color, pts)


def _draw_box_3d(surface, pt_fn, u0, v0, u1, v1, rise, *, top_col, sun_col, shade_col, shadow_col=ROOF_SHADOW):
    # Subtle cast shadow onto the roof deck to the North-West (up-right/down-right).
    if shadow_col is not None:
        _uv_quad(surface, pt_fn, shadow_col, u0 + 2, v0 + 2, u1 + 3, v1 + 3, 0)
    # East sunlit side & North front face rising to z=rise.
    pygame.draw.polygon(surface, sun_col, [
        pt_fn(u0, v0, 0), pt_fn(u0, v1, 0), pt_fn(u0, v1, rise), pt_fn(u0, v0, rise),
    ])
    pygame.draw.polygon(surface, shade_col, [
        pt_fn(u0, v1, 0), pt_fn(u1, v1, 0), pt_fn(u1, v1, rise), pt_fn(u0, v1, rise),
    ])
    _uv_quad(surface, pt_fn, top_col, u0, v0, u1, v1, rise)
    pygame.draw.line(surface, ROOF_WHITE_HI, pt_fn(u0, v0, rise), pt_fn(u1, v0, rise), 1)
    pygame.draw.line(surface, ROOF_WHITE_HI, pt_fn(u0, v0, rise), pt_fn(u0, v1, rise), 1)
    pygame.draw.line(surface, PARAPET_IN, pt_fn(u0, v1, rise), pt_fn(u1, v1, rise), 1)


def _paint_south_roof(sub_mask, origin_uv, axis_w, axis_n, rng):
    """South Box roof: crisp white parapet framing 5 parallel sawtooth skylight ridges."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # Recessed skylight bay housing 5 parallel E-W sawtooth skylight baffles.
    bay_u0, bay_u1 = 42.5, 90.0
    bay_v0, bay_v1 = 5.5, 52.5
    _uv_quad(deck, pt, ROOF_SHADOW, bay_u0, bay_v0, bay_u1, bay_v1)
    ridges = 5
    pitch = (bay_v1 - bay_v0) / ridges
    for k in range(ridges):
        rv0 = bay_v0 + k * pitch
        rv_mid = rv0 + pitch * 0.56
        rv1 = rv0 + pitch
        # Bright sunlit angled baffle top + north-facing dark glass skylight trough.
        _uv_quad(deck, pt, SAW_SLOPE, bay_u0 + 1, rv0 + 0.5, bay_u1 - 1, rv_mid)
        _uv_quad(deck, pt, SAW_TOP, bay_u0 + 1, rv0 + 0.5, bay_u1 - 1, rv0 + 2.4)
        _uv_quad(deck, pt, SAW_GLASS, bay_u0 + 1, rv_mid, bay_u1 - 1, rv1 - 0.5)
        pygame.draw.line(deck, SAW_TROUGH, pt(bay_u0 + 1, rv_mid + 1.0), pt(bay_u1 - 1, rv_mid + 1.0), 1)
        # Subtle skylight mullion ticks across each glass trough.
        for u in range(int(bay_u0) + 6, int(bay_u1) - 3, 9):
            pygame.draw.line(deck, PARAPET_MID, pt(u, rv_mid), pt(u, rv1 - 0.5), 1)

    for _ in range(36):
        p = origin_uv + axis_w * rng.uniform(39, 93) + axis_n * rng.uniform(2, 56)
        px, py = round(p.x), round(p.y)
        if 0 <= px < w and 0 <= py < h and deck.get_at((px, py))[:3] == pygame.Color(ROOF_WHITE)[:3]:
            deck.fill(ROOF_WHITE_SHADE, (px, py, 2, 1))

    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0)
    return deck, 0


def _paint_neck_roof(sub_mask, origin_uv, axis_w, axis_n):
    """Stepped white connecting bridge deck between South Box and Center Box."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # Subtle stepped roof bridge treads running down toward the Center green roof.
    for v in (60.0, 62.5, 65.0, 67.5):
        pygame.draw.line(deck, STAIR_RISER, pt(58, v), pt(84, v), 1)
        pygame.draw.line(deck, ROOF_WHITE_HI, pt(58, v + 1), pt(84, v + 1), 1)
    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0)
    return deck, 0


def _paint_center_roof(sub_mask, origin_uv, axis_w, axis_n, rng):
    """Center Box roof: white parapet, deep green sedum turf, round skylight, white penthouse & stair."""
    w, h = sub_mask.get_size()
    pad = PENT_RISE + 6
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt_deck(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    def pt_roof(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y + pad - z)

    # Subtle panel seams & weathering on the wide bright white concrete roof border.
    for v in range(74, 194, 12):
        pygame.draw.line(deck, ROOF_WHITE_SHADE, pt_deck(4, v), pt_deck(115, v), 1)
    for u in range(12, 114, 16):
        pygame.draw.line(deck, ROOF_WHITE_SHADE, pt_deck(u, 72), pt_deck(u, 192), 1)

    # Recessed East service / glazed-atrium concrete roof strip (u=4..28, v=118..188).
    _uv_quad(deck, pt_deck, GRAVEL, 4, 118, 28, 188)
    _uv_quad(deck, pt_deck, ROOF_SHADOW, 4, 118, 28, 122)
    for v in range(124, 186, 10):
        pygame.draw.line(deck, PARAPET_IN, pt_deck(5, v), pt_deck(27, v), 1)
    # Small bright white skylight/hatch box near the NE end of the East service strip.
    _uv_quad(deck, pt_deck, ROOF_WHITE_HI, 10, 170, 22, 182)
    pygame.draw.polygon(deck, PARAPET_IN, [
        pt_deck(u, v) for u, v in ((10, 170), (22, 170), (22, 182), (10, 182))
    ], 1)

    # Deep forest/olive-green planted sedum lawn framed inside the crisp white parapet.
    gu0, gu1 = 34.0, 105.0
    gv0, gv1 = 82.0, 182.0
    _uv_quad(deck, pt_deck, GRAVEL, gu0 - 2.5, gv0 - 2.5, gu1 + 2.5, gv1 + 2.5)
    _uv_quad(deck, pt_deck, TURF_BASE, gu0, gv0, gu1, gv1)
    # Crisp inner parapet cast shadow along South (top) and East (left) edges of the turf.
    _uv_quad(deck, pt_deck, TURF_DARK, gu0, gv0, gu1, gv0 + 3.5)
    _uv_quad(deck, pt_deck, TURF_DARK, gu0, gv0, gu0 + 3.0, gv1)

    # Organic sedum turf pixel variation (kept strictly inside the green bed).
    for _ in range(420):
        u = rng.uniform(gu0 + 1, gu1 - 2)
        v = rng.uniform(gv0 + 1, gv1 - 2)
        px, py = pt_deck(u, v)
        if 0 <= px < w - 1 and 0 <= py < h - 1:
            deck.fill(rng.choice((TURF_LIGHT, TURF_DARK, TURF_MOSS)), (px, py, rng.choice((1, 2)), 1))

    # Signature white circular skylight dome/hatch near the SW corner of the green roof!
    sx, sy = pt_deck(95.0, 92.5)
    pygame.draw.circle(deck, TURF_DARK, (sx + 1, sy + 1), 4)
    pygame.draw.circle(deck, SKYLIGHT_RING, (sx, sy), 4)
    pygame.draw.circle(deck, SKYLIGHT_DOME, (sx, sy), 2)
    deck.set_at((sx - 1, sy - 1), pygame.Color(ROOF_WHITE_HI))

    # Open-air exterior metal/concrete roof staircase stepping down beside the white penthouse.
    _uv_quad(deck, pt_deck, STAIR_TREAD, 34, 106, 54, 120)
    for u in range(36, 54, 3):
        pygame.draw.line(deck, STAIR_RISER, pt_deck(u, 107), pt_deck(u, 119), 1)
    pygame.draw.line(deck, PARAPET_IN, pt_deck(34, 106), pt_deck(54, 106), 1)
    pygame.draw.line(deck, PARAPET_IN, pt_deck(34, 120), pt_deck(54, 120), 1)

    # Projecting white East exterior bridge/stair slab aligning with footprint step 4-5-6.
    _uv_quad(deck, pt_deck, ROOF_WHITE_HI, 1, 106, 20, 117)
    pygame.draw.line(deck, PARAPET_IN, pt_deck(1, 117), pt_deck(20, 117), 1)

    _clip_to_mask(deck, sub_mask)
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, sub_mask, pad)

    # Raised bright white square stair/elevator core penthouse (+PENT_RISE px) on East side.
    _draw_box_3d(
        roof,
        pt_roof,
        15.0,
        88.0,
        36.0,
        112.0,
        PENT_RISE,
        top_col=PENT_TOP,
        sun_col=PENT_WALL,
        shade_col=PENT_SHADE,
    )
    # Recessed rooftop access hatch & louver shadow on top of the square white core.
    _uv_quad(roof, pt_roof, ROOF_WHITE_SHADE, 19.0, 92.0, 32.0, 108.0, PENT_RISE)
    _uv_quad(roof, pt_roof, PARAPET_IN, 22.0, 96.0, 29.0, 103.0, PENT_RISE)
    return roof, pad


def _paint_west_roof(sub_mask, origin_uv, axis_w, axis_n, rng):
    """West cantilevered café/gallery pavilion roof: white parapet, sedum planter & linear skylight."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # Sleek concrete terrace border framing a linear green sedum bed + narrow glass skylight.
    _uv_quad(deck, pt, GRAVEL, 122, 95, 149, 132)
    _uv_quad(deck, pt, TURF_BASE, 124, 97, 139, 130)
    _uv_quad(deck, pt, TURF_DARK, 124, 97, 139, 99.5)
    for _ in range(55):
        px, py = pt(rng.uniform(125, 138), rng.uniform(98, 129))
        if 0 <= px < w - 1 and 0 <= py < h - 1:
            deck.fill(rng.choice((TURF_LIGHT, TURF_DARK, TURF_MOSS)), (px, py, 2, 1))
    # Narrow north-south linear skylight over the lawn café.
    _uv_quad(deck, pt, MULLION, 142, 98, 147, 129)
    _uv_quad(deck, pt, SAW_TROUGH, 143, 99, 146, 128)
    for v in range(103, 127, 6):
        pygame.draw.line(deck, MULLION, pt(142, v), pt(147, v), 1)

    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0)
    return deck, 0


def _paint_slot_roof(sub_mask, origin_uv, axis_w, axis_n):
    """Interstitial glazed skylight slot, white connecting bridge & 2F East glazed atrium roof."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # West recessed dark skylight trough between Center and North boxes (u=52..97).
    _uv_quad(deck, pt, MULLION, 52, 198, 97, 214)
    _uv_quad(deck, pt, SAW_GLASS, 53, 199, 96, 213)
    _uv_quad(deck, pt, SAW_TROUGH, 53, 200, 96, 203)
    for u in range(59, 95, 7):
        pygame.draw.line(deck, MULLION, pt(u, 198), pt(u, 214), 1)
    # Bright white roof bridge neck linking Center & North roofs (u=34..52).
    _uv_quad(deck, pt, ROOF_WHITE_HI, 34, 197, 52, 216)
    # East 2-story glazed atrium flat roof with recessed skylight strip (u=4..32).
    _uv_quad(deck, pt, WELL_FLOOR, 4, 199, 32, 213)
    _uv_quad(deck, pt, ROOF_SHADOW, 4, 199, 32, 202)
    _uv_quad(deck, pt, ROOF_WHITE_SHADE, 7, 203, 28, 211)

    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0)
    return deck, 0


def _paint_north_roof(sub_mask, origin_uv, axis_w, axis_n, rng):
    """North Box roof: bright white L/U-shaped flat roof wrapping the East recessed louver well."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_WHITE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # Subtle waterproof membrane seams across the bright white West/North/South deck.
    for v in range(222, 294, 11):
        pygame.draw.line(deck, ROOF_WHITE_SHADE, pt(48, v), pt(106, v), 1)
    for u in range(54, 105, 14):
        pygame.draw.line(deck, ROOF_WHITE_SHADE, pt(u, 218), pt(u, 293), 1)
    for _ in range(90):
        px, py = pt(rng.uniform(50, 104), rng.uniform(220, 291))
        if 0 <= px < w - 2 and 0 <= py < h - 1:
            deck.fill(rng.choice((ROOF_WHITE_HI, ROOF_WHITE_SHADE)), (px, py, 2, 1))

    # Recessed East/NE rectangular mechanical well (u=6..46, v=230..286) seen in satellite!
    wu0, wu1 = 7.0, 45.0
    wv0, wv1 = 230.0, 286.0
    _uv_quad(deck, pt, PARAPET_TOP, wu0 - 2.5, wv0 - 2.5, wu1 + 2.5, wv1 + 2.5)
    _uv_quad(deck, pt, WELL_FLOOR, wu0, wv0, wu1, wv1)
    # Deep parapet cast shadows along South (top) & East (left) interior walls of the well.
    _uv_quad(deck, pt, WELL_SHADOW, wu0, wv0, wu1, wv0 + 4.5)
    _uv_quad(deck, pt, WELL_SHADOW, wu0, wv0, wu0 + 4.0, wv1)

    # Open metal louvered mechanical pergola canopy & HVAC unit bays inside the well.
    _uv_quad(deck, pt, LOUVER_TOP, wu0 + 5, wv0 + 6, wu1 - 4, wv0 + 30)
    for v in range(int(wv0) + 8, int(wv0) + 30, 3):
        pygame.draw.line(deck, LOUVER_SLAT, pt(wu0 + 5, v), pt(wu1 - 4, v), 1)
    # Compact white-grey mechanical/HVAC chiller boxes in the northern half of the well.
    for bu0, bv0, bu1, bv1 in ((13, 266, 26, 280), (29, 265, 41, 279)):
        _uv_quad(deck, pt, WELL_SHADOW, bu0 + 1, bv0 + 1, bu1 + 2, bv1 + 2)
        _uv_quad(deck, pt, PENT_WALL, bu0, bv0, bu1, bv1)
        _uv_quad(deck, pt, PENT_TOP, bu0 + 1, bv0 + 1, bu1 - 1, bv1 - 2)
        pygame.draw.line(deck, LOUVER_SLAT, pt(bu0 + 3, (bv0 + bv1) / 2), pt(bu1 - 3, (bv0 + bv1) / 2), 1)

    # Subtle recessed skylight/stair notch at SE corner of North roof (u=48..66, v=218..232).
    _uv_quad(deck, pt, ROOF_SHADOW, 49, 219, 65, 231)
    _uv_quad(deck, pt, WELL_FLOOR, 51, 221, 64, 230)

    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0)
    return deck, 0


def _paint_brick_wing_roof(sub_mask, origin_uv, axis_w, axis_n, rng):
    """NE 1-story red-brick wing roof: olive-green planted sedum roof with crisp grey coping."""
    w, h = sub_mask.get_size()
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(TURF_BASE)

    def pt(u, v, z=0):
        p = origin_uv + axis_w * u + axis_n * v
        return round(p.x), round(p.y - z)

    # Subtle cast shadow of the taller North Box falling onto the south edge of the brick roof.
    _uv_quad(deck, pt, TURF_DARK, 0, 295, 29, 304)
    for _ in range(70):
        px, py = pt(rng.uniform(2, 26), rng.uniform(297, 322))
        if 0 <= px < w - 1 and 0 <= py < h - 1:
            deck.fill(rng.choice((TURF_LIGHT, TURF_DARK, TURF_MOSS)), (px, py, 2, 1))

    _clip_to_mask(deck, sub_mask)
    _draw_parapet_rim(deck, sub_mask, 0, top_col=BRICK_COPING, mid_col=GRAVEL, in_col=TURF_DARK)
    return deck, 0


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def hongliang_props(shape, rings, mask):
    """Build 清大宏亮美術館 on its traced 22-vertex outline; [] if footprint changed."""
    c = _canonical(rings)
    if c is None:
        return []
    width, depth = mask.get_size()
    if not (154 <= width <= 170 and 326 <= depth <= 342):
        return []

    rng = Random(seed_for((shape.id, "hongliang-museum")))
    origin_uv, axis_w, axis_n = _axes(c)
    (
        south_mask,
        neck_mask,
        center_mask,
        west_mask,
        slot_mask,
        north_mask,
        brick_mask,
    ) = _partition_masks(mask, c)

    origin = pygame.Vector2(shape.bounds.topleft) * ART_SCALE
    occluder = ("building", shape.id)
    props = []

    def emit(image, x, y, foot_y, kind):
        box = image.get_bounding_rect()
        if not box:
            return
        trimmed = image.subsurface(box).copy()
        rect = trimmed.get_rect(topleft=(round(origin.x) + x + box.x, round(origin.y) + y + box.y))
        clamped_foot = max(0.0, min(float(depth), float(foot_y)))
        props.append(Prop(trimmed, rect, shape.bounds.y + clamped_foot / ART_SCALE, kind, occluder))

    # Pre-paint upright elevation textures for all camera-facing North & East faces.
    south_north_tex = _paint_south_box_north(64, rng)
    south_east_tex = _paint_east_wall_strip(SOUTH_H, "south", rng)
    neck_east_tex = _paint_east_wall_strip(NECK_H, "neck", rng)
    center_north_tex = _paint_center_north_wall(126, rng)
    center_east_tex = _paint_east_wall_strip(CENTER_H, "center", rng)
    west_north_tex = _paint_west_pavilion_wall(44, rng)
    slot_east_tex = _paint_east_wall_strip(SLOT_H, "slot", rng)
    north_front_tex = _paint_north_box_front(max(24, round(c[10].x - c[9].x) + 2), rng)
    north_over_brick_tex = _paint_north_box_over_brick(max(16, round(c[9].x - c[7].x) + 10), rng)
    north_east_tex = _paint_east_wall_strip(NORTH_H, "north", rng)
    brick_north_tex = _paint_brick_wall(max(16, round(c[8].x - c[7].x) + 2), rng, light=NORTH_LIGHT)
    brick_east_tex = _paint_east_wall_strip(BRICK_H, "brick", rng)

    # --- 1. South Titanium-Zinc Box (SOUTH_H = 34) ---
    s_east_x = round(c[1].x)

    def south_edge(x, foot):
        u, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        if v < 54.0 and x <= s_east_x + 1:
            return ("south-east", south_east_tex, round(v))
        return ("south-north", south_north_tex, round(u - 37.5))

    _emit_subvolume_walls(south_mask, SOUTH_H, south_edge, emit, slice_w=3)
    s_roof, s_pad = _paint_south_roof(south_mask, origin_uv, axis_w, axis_n, rng)
    _emit_roof_strips(s_roof, s_pad, SOUTH_H, depth, width, emit)

    # --- 2. South-Center Connecting Neck (NECK_H = 30) ---
    def neck_edge(x, foot):
        _, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        return ("neck-east", neck_east_tex, round(v))

    _emit_subvolume_walls(neck_mask, NECK_H, neck_edge, emit, slice_w=3)
    k_roof, k_pad = _paint_neck_roof(neck_mask, origin_uv, axis_w, axis_n)
    _emit_roof_strips(k_roof, k_pad, NECK_H, depth, width, emit)

    # --- 3. Center Fair-Faced Concrete Box (CENTER_H = 42) ---
    def center_edge(x, foot):
        u, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        if v < 192.0 and u < 18.0:
            return ("center-east", center_east_tex, round(max(0.0, v - 70.0)))
        return ("center-north", center_north_tex, round(u))

    _emit_subvolume_walls(center_mask, CENTER_H, center_edge, emit, slice_w=3)
    c_roof, c_pad = _paint_center_roof(center_mask, origin_uv, axis_w, axis_n, rng)
    _emit_roof_strips(c_roof, c_pad, CENTER_H, depth, width, emit)

    # --- 4. West Cantilevered Café/Gallery Wing (WEST_H = 30) ---
    w_x0 = round(c[15].x)

    def west_edge(x, foot):
        del foot
        return ("west-north", west_north_tex, x - w_x0)

    _emit_subvolume_walls(west_mask, WEST_H, west_edge, emit, slice_w=3)
    w_roof, w_pad = _paint_west_roof(west_mask, origin_uv, axis_w, axis_n, rng)
    _emit_roof_strips(w_roof, w_pad, WEST_H, depth, width, emit)

    # --- 5. Recessed Glazed Interstitial Slot & 2F East Atrium (SLOT_H = 32) ---
    def slot_edge(x, foot):
        _, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        return ("slot-east", slot_east_tex, round(max(0.0, v - 196.0)))

    _emit_subvolume_walls(slot_mask, SLOT_H, slot_edge, emit, slice_w=3)
    sl_roof, sl_pad = _paint_slot_roof(slot_mask, origin_uv, axis_w, axis_n)
    _emit_roof_strips(sl_roof, sl_pad, SLOT_H, depth, width, emit)

    # --- 6. North Floating Titanium-Zinc Box (NORTH_H = 38) ---
    n_corner_x = round(c[9].x)

    def north_edge(x, foot):
        u, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        if v < 291.5 and u < 5.0:
            return ("north-east", north_east_tex, round(max(0.0, v - 216.0)))
        if x < n_corner_x:
            return ("north-over-brick", north_over_brick_tex, round(u))
        return ("north-front", north_front_tex, x - n_corner_x)

    _emit_subvolume_walls(north_mask, NORTH_H, north_edge, emit, slice_w=3)
    n_roof, n_pad = _paint_north_roof(north_mask, origin_uv, axis_w, axis_n, rng)
    _emit_roof_strips(n_roof, n_pad, NORTH_H, depth, width, emit)

    # --- 7. NE 1-Story Terracotta Red-Brick Wing (BRICK_H = 16) ---
    b_corner_x = round(c[7].x)

    def brick_edge(x, foot):
        u, v = _uv_of(pygame.Vector2(x, foot), origin_uv, axis_w, axis_n)
        if v < 321.0 and u < 4.0:
            return ("brick-east", brick_east_tex, round(max(0.0, v - 295.0)))
        return ("brick-north", brick_north_tex, x - b_corner_x)

    _emit_subvolume_walls(brick_mask, BRICK_H, brick_edge, emit, slice_w=3)
    b_roof, b_pad = _paint_brick_wing_roof(brick_mask, origin_uv, axis_w, axis_n, rng)
    _emit_roof_strips(b_roof, b_pad, BRICK_H, depth, width, emit)

    # --- 8. Front-to-back single-layer occlusion cull ---
    # Guarantees zero overlapping pixels between props for clean translucent fade.
    headroom = MAX_H + 16
    covered = pygame.Mask((width + 16, depth + headroom + 16))
    ordered = sorted(
        enumerate(props),
        key=lambda item: (item[1].depth, 1 if item[1].kind == "building-roof" else 0, item[0]),
    )
    kept = []
    for _, prop in reversed(ordered):
        ox = prop.rect.x - round(origin.x) + 8
        oy = prop.rect.y - round(origin.y) + headroom
        pixels = pygame.mask.from_surface(prop.image)
        pixels.erase(covered, (-ox, -oy))
        if not pixels.count():
            continue
        covered.draw(pixels, (ox, oy))
        pixels.to_surface(prop.image, setcolor=None, unsetcolor=(0, 0, 0, 0))
        box = prop.image.get_bounding_rect()
        if box:
            if box.size != prop.image.get_size():
                prop = Prop(
                    prop.image.subsurface(box).copy(),
                    prop.rect.move(box.topleft),
                    prop.depth,
                    prop.kind,
                    prop.occluder_id,
                )
            kept.append(prop)
    kept.reverse()
    return kept
