"""Qing Dormitory (清齋 A/B/D/E), from NTHU Housing exterior photos and satellite plan.

https://sthousing.site.nthu.edu.tw/p/404-1254-43329.php?Lang=zh-tw
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 8
HEIGHT = 10 * STOREY + 6  # Ten storeys plus pierced parapet and ground plinth.

CREAM = "#efeae0"
TILE_LIGHT = "#dcd7cb"
TILE_BASE = "#c9c4b8"
TILE_SHADE = "#a9a79d"
SPANDREL = "#5d656c"
SPANDREL_1F = "#4a5158"
INK = "#29343e"

GLASS_SKY = "#8bc5c8"
GLASS_MID = "#488995"
GLASS_DARK = "#2c5b67"
MULLION = "#394650"

AC_CAGE = "#4a362f"
AC_SLAT = "#7b6254"
AC_UNIT = "#2a2321"
PIPE = "#694d40"

GOLD = "#ebc454"
GOLD_SHADE = "#9b7728"

# Vertical "清齋" pixel calligraphy (11x11 each) for the B-wing eastern gable wall.
_QING_GLYPH = (
    "01000010000",
    "00101111110",
    "00000010000",
    "10001111100",
    "01000010000",
    "00011111111",
    "00000000000",
    "01001111100",
    "01001000100",
    "10001111100",
    "10001001100",
)
_ZHAI_GLYPH = (
    "00000100000",
    "01111111110",
    "00010101000",
    "11101110111",
    "00110101100",
    "01011111010",
    "00010001000",
    "00011111000",
    "00010001000",
    "00100100100",
    "01000100010",
)

_LETTERS = {
    "A": ("0110", "1001", "1111", "1001", "1001"),
    "B": ("1110", "1001", "1110", "1001", "1110"),
    "D": ("1110", "1001", "1001", "1001", "1110"),
    "E": ("1111", "1000", "1110", "1000", "1111"),
}


def _canonical_ring(rings):
    """Align the 43-vertex footprint independently of SVG start and winding."""
    if len(rings) != 1 or len(rings[0]) != 43:
        return None
    ring = [pygame.Vector2(p) for p in rings[0]]
    if sum(a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
        ring.reverse()
    longest = max(range(43), key=lambda i: ring[i].distance_squared_to(ring[(i + 1) % 43]))
    shift = (longest - 38) % 43
    ring = ring[shift:] + ring[:shift]
    if not (ring[38].distance_to(ring[39]) > 160
            and ring[15].x > ring[16].x
            and ring[4].x > ring[5].x
            and ring[24].x > ring[25].x):
        return None
    return ring


def _palette(shaded):
    if shaded:
        return "#b2b0a6", "#c6c4ba", "#91928c", "#4b535b", "#3d444b"
    return TILE_BASE, CREAM, TILE_SHADE, SPANDREL, SPANDREL_1F


def _paint_tile_base(wall, width, base, light, shade, spandrel, spandrel_1f, rng):
    wall.fill(base)
    for _ in range(width * 3):
        wall.fill(rng.choice((TILE_LIGHT if base == TILE_BASE else light, shade)),
                  (rng.randrange(width), rng.randrange(HEIGHT), 2, 1))
    # Top pierced parapet beam and continuous horizontal spandrel bands.
    wall.fill(light, (0, 0, width, 4))
    wall.fill(shade, (0, 4, width, 1))
    for x in range(1, width, 4):
        wall.fill(shade, (x, 1, 2, 2))
    for floor in range(10):
        y = 5 + floor * STOREY
        band = spandrel_1f if floor == 8 else spandrel
        wall.fill(band, (0, y + 5, width, 3 if floor == 8 else 2))
        wall.fill(light, (0, y + 4, width, 1))
    wall.fill(INK, (0, HEIGHT - 2, width, 2))


def _draw_window_bay(wall, x, y, w, rng):
    """Dark-framed four-pane horizontal sliding window."""
    if w < 4:
        return
    wall.fill(INK, (x, y, w, 4))
    for pane in range(x + 1, x + w - 1, 3):
        pw = min(2, x + w - 1 - pane)
        glass = rng.choice(("#4a6774", "#5c7d89", "#3c5460", "#6c8f99"))
        wall.fill(glass, (pane, y + 1, pw, 3))
        wall.set_at((pane, y + 1), "#9fc1c5")


def _draw_ac_column(wall, cx, *, start_floor=0, end_floor=9):
    """Curved dark bronze condenser cage and vertical drain pipe on pilaster."""
    wall.fill(PIPE, (cx + 1, 5, 1, HEIGHT - 7))
    for floor in range(start_floor, end_floor):
        y = 5 + floor * STOREY
        wall.fill(AC_CAGE, (cx - 2, y + 1, 5, 5))
        wall.fill(AC_UNIT, (cx - 1, y + 2, 3, 3))
        wall.fill(AC_SLAT, (cx - 2, y + 2, 5, 1))
        wall.fill(AC_SLAT, (cx - 2, y + 4, 5, 1))


def _draw_letter(wall, letter, x, y):
    glyph = _LETTERS[letter]
    for row_i, row in enumerate(glyph):
        for col_i, bit in enumerate(row):
            if bit == "1":
                wall.set_at((x + col_i + 1, y + row_i + 1), GOLD_SHADE)
                wall.set_at((x + col_i, y + row_i), GOLD)


def _draw_curtain_wall(wall, x, width, rng, *, ground_door=False, red_sign=False):
    """Full-height blue-green reflective glass curtain-wall shaft."""
    wall.fill(MULLION, (x, 0, width, HEIGHT))
    for col in range(x, x + width):
        u = (col - x) % 4
        if u == 0:
            wall.fill(MULLION, (col, 2, 1, HEIGHT - 2))
        else:
            wall.fill(GLASS_MID, (col, 2, 1, HEIGHT - 2))
            for floor in range(10):
                y = 4 + floor * STOREY
                tone = rng.choice((GLASS_MID, GLASS_DARK, GLASS_SKY)) if (col + floor) % 3 else GLASS_SKY
                wall.fill(tone, (col, y + 1, 1, STOREY - 2))
    for floor in range(10):
        y = 4 + floor * STOREY
        wall.fill(MULLION, (x, y, width, 1))
        wall.fill("#a5cdd0", (x + 1, y + 1, max(0, width - 2), 1))
    wall.fill(CREAM, (x, 0, width, 2))
    if ground_door and width >= 8:
        dx = x + max(1, width // 2 - 4)
        dw = min(8, width - 2)
        wall.fill(INK, (dx, HEIGHT - 11, dw, 11))
        wall.fill("#588a96", (dx + 1, HEIGHT - 10, dw - 2, 9))
        wall.fill("#a6d3d6", (dx + 1, HEIGHT - 9, dw - 2, 2))
        wall.fill(INK, (dx + dw // 2, HEIGHT - 10, 1, 10))
        if red_sign and dx + dw + 2 < x + width:
            wall.fill("#b83e3b", (dx + dw, HEIGHT - 8, 2, 3))
        if dx - 2 >= x:
            wall.fill("#8457a8", (dx - 2, HEIGHT - 7, 2, 2))


def _draw_curved_ac_spine(wall, width, shaded, rng):
    """D-wing central spine: five bays of curved tiled half-cylinder enclosures."""
    base, light, shade, spandrel, spandrel_1f = _palette(shaded)
    _paint_tile_base(wall, width, base, light, shade, spandrel, spandrel_1f, rng)
    bays = 5
    for i in range(bays):
        left = round(i * width / bays)
        right = round((i + 1) * width / bays)
        bw = right - left
        mid = left + bw // 2
        # Left & right windows flanking the semi-cylindrical enclosure.
        for floor in range(10):
            y = 5 + floor * STOREY
            _draw_window_bay(wall, left + 1, y, max(3, bw // 2 - 4), rng)
            _draw_window_bay(wall, mid + 4, y, max(3, right - mid - 5), rng)
        # Semi-cylindrical tiled column with horizontal slatted balcony/AC openings.
        cw = min(7, max(5, bw // 3))
        cx = mid - cw // 2
        wall.fill(shade, (cx, 4, cw, HEIGHT - 6))
        wall.fill(base, (cx + 1, 4, cw - 2, HEIGHT - 6))
        wall.fill(light, (cx + cw // 2 - 1, 4, 2, HEIGHT - 6))
        for floor in range(10):
            y = 5 + floor * STOREY
            wall.fill(INK, (cx, y + 1, cw, 3))
            wall.fill("#74848a", (cx + 1, y + 2, cw - 2, 1))


def _draw_gable_qingzhai(wall, width, feet, shaded, rng):
    """B-wing eastern gable end wall: scattered diamond windows & vertical 清齋."""
    base, light, shade, spandrel, spandrel_1f = _palette(shaded)
    wall.fill(base)
    for x in range(0, width, 3):
        wall.fill(shade, (x, 0, 1, HEIGHT))
    for _ in range(width * 4):
        wall.fill(rng.choice((light, shade)), (rng.randrange(width), rng.randrange(HEIGHT), 1, 2))
    wall.fill(light, (0, 0, width, 4))
    wall.fill(light, (0, 0, 2, HEIGHT))
    wall.fill(shade, (width - 2, 0, 2, HEIGHT))
    wall.fill(INK, (0, HEIGHT - 2, width, 2))

    # White circular emblem near top center.
    ex, ey = width // 2, 9
    pygame.draw.circle(wall, CREAM, (ex, ey), 3)
    pygame.draw.circle(wall, "#7c8992", (ex, ey), 1)

    # Scattered diamond-shaped (45 deg rotated) teal-glass windows.
    diamonds = (
        (6, 15, 3), (width - 7, 21, 3),
        (7, 36, 4), (width - 8, 43, 3),
        (5, 58, 3), (width - 7, 64, 4),
    )
    for dx, dy, rad in diamonds:
        pts = [(dx, dy - rad), (dx + rad, dy), (dx, dy + rad), (dx - rad, dy)]
        pygame.draw.polygon(wall, INK, pts)
        inner = [(dx, dy - rad + 1), (dx + rad - 1, dy), (dx, dy + rad - 1), (dx - rad + 1, dy)]
        if rad >= 3:
            pygame.draw.polygon(wall, GLASS_DARK, inner)
            wall.set_at((dx, dy - 1), GLASS_SKY)

    # Vertical "清齋" characters sheared upright relative to the sloped foot.
    base_foot = feet[width // 2] if feet else 0
    for idx, glyph in enumerate((_QING_GLYPH, _ZHAI_GLYPH)):
        top = 18 + idx * 14
        gx0 = width // 2 - 5
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px = gx0 + gx
                    if 0 <= px < width:
                        slope = (feet[px] - base_foot) if px < len(feet) else 0
                        py = top + gy - slope
                        if 0 <= py < HEIGHT:
                            wall.set_at((px, py), "#26313a")


def _draw_balconies(wall, width, shaded, *, vestibule=False):
    """Stacked 1F-10F projecting angled balconies with glass railings."""
    base, light, shade, _, _ = _palette(shaded)
    wall.fill(shade)
    for floor in range(10):
        y = 5 + floor * STOREY
        wall.fill(INK, (1, y, max(1, width - 2), 4))
        wall.fill(GLASS_DARK, (1, y + 1, max(1, width - 2), 3))
        wall.fill("#86afb5", (1, y + 3, max(1, width - 2), 2))
        wall.fill(light, (0, y + 3, width, 1))
        wall.fill(light, (0, y + 6, width, 2))
        wall.fill(base, (0, y + 7, width, 1))
    wall.fill(light, (0, 0, width, 4))
    wall.fill(INK, (0, HEIGHT - 2, width, 2))
    if vestibule and width >= 6:
        wall.fill(MULLION, (0, HEIGHT - 13, width, 13))
        wall.fill(GLASS_MID, (1, HEIGHT - 11, width - 2, 10))
        wall.fill(GLASS_SKY, (1, HEIGHT - 10, width - 2, 2))
        wall.fill(CREAM, (0, HEIGHT - 14, width, 2))


def _draw_dorm_wing(wall, width, bays, shaded, rng, *, letter=None, letter_left=True):
    """Standard Qingzhai residential wing with 4-pane windows & dark bronze AC cages."""
    base, light, shade, spandrel, spandrel_1f = _palette(shaded)
    _paint_tile_base(wall, width, base, light, shade, spandrel, spandrel_1f, rng)
    for i in range(bays):
        left = 2 + round(i * (width - 4) / bays)
        right = 2 + round((i + 1) * (width - 4) / bays)
        bw = right - left
        for floor in range(10):
            y = 5 + floor * STOREY
            _draw_window_bay(wall, left + 2, y, max(4, bw - 7), rng)
        if i < bays:
            _draw_ac_column(wall, right - 3)
        wall.fill(light, (left, 4, 1, HEIGHT - 6))
    if letter is not None:
        lx = 6 if letter_left else max(2, width - 8)
        ly = HEIGHT - STOREY - 6
        wall.fill(light, (lx - 1, ly - 1, 6, 7))
        _draw_letter(wall, letter, lx, ly)


def _facade(edge, width, feet, shaded, rng):
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    base, light, shade, spandrel, spandrel_1f = _palette(shaded)
    if edge == 4:
        _draw_dorm_wing(wall, width, 3, shaded, rng, letter="A", letter_left=True)
    elif edge == 8:
        _draw_dorm_wing(wall, width, 3, shaded, rng, letter="B", letter_left=False)
    elif edge in (6, 7):
        _draw_curtain_wall(wall, 0, width, rng, ground_door=(edge == 6))
    elif edge in (9, 10, 1, 2, 27, 29, 30):
        _draw_balconies(wall, width, shaded, vestibule=(edge == 27))
    elif edge == 11:
        _draw_gable_qingzhai(wall, width, feet, shaded, rng)
    elif edge in (13, 14, 17):
        _draw_curtain_wall(wall, 0, width, rng)
    elif edge == 15:
        _draw_curved_ac_spine(wall, width, shaded, rng)
    elif edge == 18:
        _draw_dorm_wing(wall, width, 3, shaded, rng, letter="D", letter_left=True)
    elif edge in (20, 21, 22, 23):
        _draw_curtain_wall(wall, 0, width, rng, ground_door=(edge in (21, 22)),
                           red_sign=(edge == 22))
    elif edge == 24:
        _draw_dorm_wing(wall, width, 3, shaded, rng, letter="E", letter_left=False)
    elif edge == 28:
        # E-wing outer south end wall: tiled piers & central stair-window strip.
        _paint_tile_base(wall, width, base, light, shade, spandrel, spandrel_1f, rng)
        for floor in range(10):
            y = 5 + floor * STOREY
            _draw_window_bay(wall, 4, y, 7, rng)
            _draw_window_bay(wall, width - 11, y, 7, rng)
            _draw_window_bay(wall, width // 2 - 3, y, 6, rng)
        wall.fill(light, (width // 2 - 4, 4, 1, HEIGHT - 6))
        wall.fill(light, (width // 2 + 4, 4, 1, HEIGHT - 6))
    else:
        _paint_tile_base(wall, width, base, light, shade, spandrel, spandrel_1f, rng)
        if width >= 10:
            for floor in range(10):
                _draw_window_bay(wall, 2, 5 + floor * STOREY, width - 4, rng)
    return wall


def _roof(mask, ring, rng):
    """Light cream-tan flat roofs with pierced parapets, equipment & two triangular crowns."""
    roof = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    roof.fill("#d5ccb7")
    w, h = mask.get_size()
    for x in range(0, w, 12):
        pygame.draw.line(roof, "#c4bba5", (x, 0), (x, h))
    for y in range(0, h, 12):
        pygame.draw.line(roof, "#c4bba5", (0, y), (w, y))
    for _ in range(w * h // 45):
        px, py = rng.randrange(w), rng.randrange(h)
        if mask.get_at((px, py)):
            roof.fill(rng.choice(("#e3dcc8", "#bfb6a1")), (px, py, 2, 1))

    # Pierced perimeter parapet (outer cream rim + shaded inner coping).
    pygame.draw.lines(roof, "#7e807a", True, ring, 8)
    pygame.draw.lines(roof, "#d9d1bd", True, ring, 6)
    pygame.draw.lines(roof, CREAM, True, ring, 3)

    # Rooftop mechanical / solar units along each straight wing, verified inside mask.
    safe = mask.copy()
    for offset in ((-3, -3), (3, -3), (-3, 3), (3, 3), (0, -4), (0, 4), (-4, 0), (4, 0)):
        safe = safe.overlap_mask(mask, offset)

    def box_unit(center, tangent, length, width_u, height_u=4):
        n = tangent.rotate(90)
        pts = [
            center - tangent * (length / 2) - n * (width_u / 2),
            center + tangent * (length / 2) - n * (width_u / 2),
            center + tangent * (length / 2) + n * (width_u / 2),
            center - tangent * (length / 2) + n * (width_u / 2),
        ]
        if not all(0 <= round(p.x) < w and 0 <= round(p.y) < h and safe.get_at((round(p.x), round(p.y)))
                   for p in pts):
            return
        # Shadow, body, sunlit top.
        pygame.draw.polygon(roof, "#7c7a72", [(p.x + 2, p.y + 2) for p in pts])
        pygame.draw.polygon(roof, "#b5b2a6", pts)
        pygame.draw.polygon(roof, "#e8e2d0", [(p.x, p.y - height_u) for p in pts])
        pygame.draw.line(roof, "#626d70",
                         (center.x - tangent.x * (length * 0.3), center.y - tangent.y * (length * 0.3) - height_u),
                         (center.x + tangent.x * (length * 0.3), center.y + tangent.y * (length * 0.3) - height_u))

    wings = (
        (ring[4].lerp(ring[0], 0.5), ring[5].lerp(ring[41], 0.5), 3),   # A wing
        (ring[9].lerp(ring[12], 0.5), ring[8].lerp(ring[13], 0.5), 3),  # B wing
        (ring[15].lerp(ring[39], 0.35), ring[16].lerp(ring[38], 0.5), 3),# D central spine
        (ring[25].lerp(ring[31], 0.5), ring[24].lerp(ring[32], 0.5), 3),# E wing
    )
    for start, end, count in wings:
        axis = end - start
        if axis.length_squared() < 4:
            continue
        tangent = axis.normalize()
        for k in range(count):
            t = 0.22 + 0.56 * (k / max(1, count - 1))
            box_unit(start.lerp(end, t), tangent, 14, 8)

    # Iconic pitched light-cream triangular/diamond roof crowns at AB and DE junctions.
    def junction_crown(apex, left_pt, right_pt, back_pt):
        # Shadow underneath the pitched skylight canopy.
        pygame.draw.polygon(roof, "#8f8c82",
                            [(p.x + 2, p.y + 3) for p in (apex, left_pt, back_pt, right_pt)])
        ridge_a = apex.lerp(back_pt, 0.28) - pygame.Vector2(0, 3)
        ridge_b = apex.lerp(back_pt, 0.85) - pygame.Vector2(0, 3)
        pygame.draw.polygon(roof, "#cfc7b4", [apex, right_pt, back_pt, ridge_b, ridge_a])
        pygame.draw.polygon(roof, "#f3eee0", [apex, left_pt, back_pt, ridge_b, ridge_a])
        pygame.draw.line(roof, "#fffaf0", apex, back_pt, 2)
        pygame.draw.lines(roof, "#9f998a", True, [apex, left_pt, back_pt, right_pt], 1)

    ab_front = ring[6].lerp(ring[7], 0.5).lerp(ring[13].lerp(ring[40], 0.5), 0.12)
    ab_back = ab_front.lerp(ring[13].lerp(ring[40], 0.5), 0.72)
    ab_center = ab_front.lerp(ab_back, 0.52)
    ab_span = (ring[13] - ring[40]).normalize() * 14
    junction_crown(
        ab_front,
        ab_center + ab_span,
        ab_center - ab_span,
        ab_back,
    )
    de_front = ring[21].lerp(ring[22], 0.5).lerp(ring[34], 0.12)
    de_center = de_front.lerp(ring[34].lerp(ring[35], 0.5), 0.45)
    de_back = de_center.lerp(ring[34].lerp(ring[35], 0.5), 0.62)
    junction_crown(
        de_front,
        de_center.lerp(ring[24], 0.55),
        de_center.lerp(ring[19], 0.55),
        de_back,
    )

    roof.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return roof


def _ab_entrance_props(ring, emit):
    """AB entrance flat canopy, shrubs and notched cream top crown at edge 6->7."""
    center = (ring[6] + ring[7]) / 2
    outward = (ring[7] - ring[6]).rotate(-90).normalize()
    # Canopy at 1F base.
    canopy = pygame.Surface((28, 22), pygame.SRCALPHA)
    pygame.draw.polygon(canopy, "#3c4852", [(4, 10), (20, 6), (25, 13), (9, 18)])
    pygame.draw.polygon(canopy, "#d7d8cc", [(4, 8), (20, 4), (25, 11), (9, 16)])
    pygame.draw.polygon(canopy, CREAM, [(4, 8), (20, 4), (24, 10), (8, 15)], 1)
    # Flanking foundation shrubs.
    for sx, sy in ((3, 15), (23, 12)):
        pygame.draw.circle(canopy, "#2c4c39", (sx, sy), 3)
        pygame.draw.circle(canopy, "#5b844e", (sx - 1, sy - 1), 2)
    emit(canopy, round(center.x + outward.x * 4) - 14,
         round(center.y + outward.y * 4) - 14, center.y + 4)

    # Notched cream parapet crown at top of AB glass shaft.
    crown = pygame.Surface((22, 12), pygame.SRCALPHA)
    crown.fill("#8e8c83", (1, 3, 20, 7))
    crown.fill(CREAM, (1, 1, 5, 8))
    crown.fill(CREAM, (16, 1, 5, 8))
    crown.fill(TILE_LIGHT, (6, 4, 10, 5))
    emit(crown, round(center.x) - 11, round(center.y) - HEIGHT - 7, max(ring[5].y, ring[6].y, ring[7].y) + 2)


def _de_entrance_props(ring, emit):
    """DE entrance translucent tie-rod canopy & shrubs at edge 21->22->23."""
    center = (ring[21] + ring[22]) / 2
    canopy = pygame.Surface((34, 28), pygame.SRCALPHA)
    # Diagonal tie-rods anchored up onto the glass curtain wall.
    pygame.draw.line(canopy, CREAM, (8, 4), (4, 15), 1)
    pygame.draw.line(canopy, CREAM, (24, 2), (28, 13), 1)
    pygame.draw.polygon(canopy, "#32444d", [(3, 16), (29, 14), (31, 22), (5, 24)])
    pygame.draw.polygon(canopy, "#93b8bc", [(3, 14), (29, 12), (31, 20), (5, 22)])
    pygame.draw.polygon(canopy, "#e5e3d7", [(3, 14), (29, 12), (31, 20), (5, 22)], 1)
    # Corner support posts / downspouts & shrubs.
    for sx, sy in ((4, 22), (30, 20)):
        pygame.draw.line(canopy, "#7f8685", (sx, sy - 2), (sx, sy + 5), 1)
        pygame.draw.circle(canopy, "#2c4c39", (sx, sy + 4), 2)
        pygame.draw.circle(canopy, "#5b844e", (sx, sy + 3), 1)
    emit(canopy, round(center.x) - 17, round(center.y) - 21, max(ring[21].y, ring[22].y) + 4)


def _courtyard_pyramid_crown(ring, emit):
    """Peaked faceted teal-glass pyramid skylight & lightning rod at corner 13->14->15."""
    apex = ring[14]
    crown = pygame.Surface((28, 22), pygame.SRCALPHA)
    pygame.draw.polygon(crown, GLASS_DARK, [(4, 18), (14, 6), (24, 18), (14, 21)])
    pygame.draw.polygon(crown, GLASS_SKY, [(4, 18), (14, 6), (14, 21)])
    pygame.draw.polygon(crown, GLASS_MID, [(14, 6), (24, 18), (14, 21)])
    pygame.draw.lines(crown, MULLION, True, [(4, 18), (14, 6), (24, 18), (14, 21)], 1)
    pygame.draw.line(crown, "#dce3df", (14, 1), (14, 6), 1)
    emit(crown, round(apex.x) - 14, round(apex.y) - HEIGHT - 15, max(ring[13].y, ring[14].y, ring[15].y) + 2)


def qing_dorm_props(shape, rings, mask):
    """Render Qingzhai's four 10-storey wings, glass shafts, gables and roof crowns."""
    ring = _canonical_ring(rings)
    if ring is None:
        return []
    origin = pygame.Vector2(shape.bounds.topleft) * ART_SCALE
    rng = Random(seed_for(shape.id))
    key = ("building", shape.id)
    props = []

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(round(origin.x + x), round(origin.y + y)))
        props.append(Prop(image, rect, (origin.y + depth) / ART_SCALE, kind, key))

    for edge, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        delta = b - a
        if delta.length_squared() < 4:
            continue
        normal = pygame.Vector2(delta.y, -delta.x).normalize()
        if normal.dot(pygame.Vector2(2, HEIGHT)) <= 0:
            continue
        x0, x1 = round(b.x), round(a.x)
        if x0 >= x1:
            # Steep vertical glass/balcony return (e.g. edge 19->20 beside DE entrance).
            if edge == 19:
                col_h = round(abs(delta.y)) + HEIGHT + 2
                strip = pygame.Surface((4, col_h), pygame.SRCALPHA)
                glass_col = pygame.Surface((4, HEIGHT), pygame.SRCALPHA)
                _draw_curtain_wall(glass_col, 0, 4, rng)
                top = min(round(a.y), round(b.y)) - HEIGHT
                for dx in range(4):
                    foot = round(a.y + delta.y * dx / 4)
                    strip.blit(glass_col, (dx, foot - HEIGHT - top), (dx, 0, 1, HEIGHT))
                emit(strip, round(a.x) - 2, top, max(a.y, b.y))
            continue
        width = x1 - x0
        shaded = normal.x > 0.42
        feet_all = [round(b.y + (a.y - b.y) * i / width) for i in range(width)]
        wall = _facade(edge, width, feet_all, shaded, rng)
        for left in range(0, width, 4):
            w = min(4, width - left)
            feet = feet_all[left:left + w]
            top = min(feet) - HEIGHT
            strip = pygame.Surface((w, max(feet) - top), pygame.SRCALPHA)
            for i, foot in enumerate(feet):
                strip.blit(wall, (i, foot - HEIGHT - top), (left + i, 0, 1, HEIGHT))
            # Prevent rear concave walls from piercing a foreground wing's raised roof.
            visible = pygame.mask.from_surface(strip)
            visible.erase(mask, (-x0 - left, -HEIGHT - top))
            strip.blit(visible.to_surface(setcolor=(255, 255, 255, 255),
                                          unsetcolor=(0, 0, 0, 0)),
                       (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            if visible.count():
                emit(strip, x0 + left, top, feet[w // 2])

    roof = _roof(mask, ring, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height() - y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y - HEIGHT + box.y, y + box.bottom, "building-roof")

    _ab_entrance_props(ring, emit)
    _de_entrance_props(ring, emit)
    _courtyard_pyramid_crown(ring, emit)
    return props
