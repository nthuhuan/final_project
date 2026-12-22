"""國立清華大學竹師教育學院大樓 (College of Education Building, 2025, Shu Chang Architects / 張樞建築師事務所).

Exterior, courtyard & satellite references:
- UDN / CNA / CTEE 2025-10-21 inauguration exterior & courtyard photography:
  - SE corner vertical signboard「國立清華大學 竹師教育學院」, terracotta plinth,
    cool architectural-concrete strip windows, AC cages & 5F-7F deep egg-crate loggias
  - NW entrance「弘道之門」crimson-terracotta folded portal beam with perforated X-truss
    underside, folded crimson pillar with white triangular cutout, 2F terracotta brick
    auditorium pavilion with vertical slot piers & pale ribbed roof
  - Central landscaped courtyard with off-white concrete galleries, alternating mint-green
    and peach spandrels, protruding cantilevered「創想空間」sky-boxes, granite paving,
    white-bordered geometric lawn planters and warm timber deck platforms
- NTHU College of Education site unboxing photos (IMG_5697, IMG_5793, IMG_5805):
  - SW 7-storey warm orange-terracotta brick entrance tower with cream floor bands,
    scattered dark horizontal slit vents, projecting concrete corner canopies and
    recessed「COLLEGE OF EDUCATION 竹師教育學院」entry + driveway garage opening
- Shu Chang Architects project gallery (shuchang.com.tw/images/p05-16/1..6.jpg) &
  2025 satellite imagery (24.7853°N, 120.9912°E):
  - L-shaped 8F photovoltaic solar-panel arrays on East & North wings, 5F stepped
    North wing with white concrete frame & mint-green glass louvers, South wing warm
    tan terrace with raised concrete 7F-8F rectangular penthouse block.
"""
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 9
PARAPET = 3

H_8F = PARAPET + 8 * STOREY       # 75 px: 8F East Wing & inner North solar-panel bar
H_PENT_RISE = 10                  # +10 px: SE corner slanted penthouse (85 px)
H_GATE = 78                       # 78 px: 弘道之門 (Hongdao Gate) top deck & NW crimson pillar
GATE_BEAM_D = 15                  # 15 px: beam depth (z = 63..78), open portal underneath
H_TOWER = 68                      # 68 px: SW 7-storey warm terracotta-brick entrance tower
H_SOUTH = 58                      # 58 px: South Wing courtyard facade & Baoshan Rd terrace
H_SOUTH_PENT_RISE = 15            # +15 px: South Wing 7F-8F concrete mechanical/theater block
H_NORTH_LOW = 48                  # 48 px: 5F outer stepped North Wing (white frame & green louvers)
H_AUD = 26                        # 26 px: 2.5F terracotta-brick auditorium pavilion
H_PLAZA = 2                       #  2 px: ground-level granite entry plaza beneath Hongdao Gate
MAX_H = H_8F + H_PENT_RISE + 8    # 93 px: render headroom ceiling

# Cool architectural exposed concrete (East wing, courtyard walls, penthouses).
CONC_LIGHT = "#e0e4e5"
CONC_MAIN = "#c7cccf"
CONC_MID = "#adb4b8"
CONC_DARK = "#848d94"
CONC_DEEP = "#566068"

# Vertical SE corner charcoal signboard「國立清華大學 竹師教育學院」.
SIGN_BG = "#525a62"
SIGN_EDGE = "#747e87"
SIGN_DARK = "#363d44"
SIGN_TEXT = "#f2f5f6"

# Signature「弘道之門」(Hongdao Gate) deep crimson-terracotta folded metal & X-truss.
GATE_TOP = "#a84941"
GATE_LIGHT = "#ca695d"
GATE_MID = "#933933"
GATE_DARK = "#6b2522"
GATE_TRUSS = "#441615"
GATE_TRUSS_BAR = "#87352f"

# Warm orange-terracotta brick (SW tower, Baoshan Rd plinth, 2F auditorium pavilion).
BRICK_LIGHT = "#d6845c"
BRICK_MAIN = "#c06b48"
BRICK_DARK = "#994f35"
BRICK_SHADE = "#753926"
BRICK_BAND = "#e4d2bc"

# Courtyard accent spandrels, North wing green louvers, glazing & aluminum AC cages.
MINT_GLASS = "#7db697"
MINT_LIGHT = "#a4d3b7"
MINT_DARK = "#53856b"
PEACH_GLASS = "#dba78b"
PEACH_LIGHT = "#ecc0a5"

INK = "#242e36"
GLASS_DARK = "#2d3c44"
GLASS_MID = "#48616e"
GLASS_SKY = "#7fa3ae"
GLASS_GLINT = "#b3d1d5"
MESH_AC = "#cfd5d8"
MESH_GRID = "#9aa2a8"

# Roof surfaces & photovoltaic solar arrays from 2025 satellite imagery.
SOLAR_FRAME = "#cfd6d9"
SOLAR_DARK = "#273544"
SOLAR_CELL = "#374d62"
SOLAR_GLINT = "#648097"

TAN_ROOF = "#cec4b0"
TAN_SEAM = "#b8ae9a"
TAN_SHADE = "#998f7d"

PENT_ROOF = "#a1a5a0"
PENT_SEAM = "#8e938f"
PENT_LIGHT = "#c6c9c3"
PENT_SHADE = "#767b78"

NORTH_ROOF = "#677279"
NORTH_SEAM = "#566067"
NORTH_LIGHT = "#88939a"

AUD_ROOF = "#d4d1c5"
AUD_RIB = "#b5b2a6"
AUD_HIGH = "#ece9de"

# Landscaped central courtyard (granite strip plaza, white-curb planters, timber decks).
PLAZA_DARK = "#5d656a"
PLAZA_MID = "#747d82"
PLAZA_LIGHT = "#8f989d"
LAWN_DARK = "#466838"
LAWN_MID = "#618948"
LAWN_LIGHT = "#85aa5c"
WOOD_DECK = "#8f6142"
WOOD_LIGHT = "#ac7a57"
WOOD_DARK = "#6b462e"


# Crisp 5x5 vertical glyphs for「竹師教育學院」on the SE charcoal corner signboard.
_SIGN_GLYPHS = (
    # 竹
    (0b10010, 0b11011, 0b01001, 0b01001, 0b10001),
    # 師
    (0b10111, 0b10010, 0b11111, 0b10111, 0b10010),
    # 教
    (0b11010, 0b01011, 0b11010, 0b01101, 0b10010),
    # 育
    (0b00100, 0b11111, 0b01110, 0b01010, 0b01110),
    # 學
    (0b10101, 0b11111, 0b10001, 0b01110, 0b00100),
    # 院
    (0b10010, 0b10111, 0b11010, 0b10111, 0b10101),
)


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _normalize_rings(rings):
    """Canonicalize outer (16 pts) and courtyard hole (7 pts) rings."""
    if len(rings) != 2 or sorted(map(len, rings)) != [7, 16]:
        return None, None
    hole, outer = sorted((list(r) for r in rings), key=len)

    # Outer ring: CCW in screen coords (area < 0), starting at SW corner O0 (291.4, 1.4).
    if sum(a.cross(b) for a, b in zip(outer, outer[1:] + outer[:1])) > 0:
        outer.reverse()
    start = min(range(len(outer)), key=lambda i: (round(outer[i].y, 2), round(outer[i].x, 2)))
    outer = outer[start:] + outer[:start]

    expected_outer = (
        (0, (291.4, 1.4)),
        (1, (0.1, 229.8)),
        (2, (213.6, 495.0)),
        (7, (359.7, 377.2)),
        (10, (345.9, 321.0)),
        (11, (349.8, 240.8)),
        (13, (409.9, 210.4)),
        (14, (325.0, 102.9)),
        (15, (351.9, 80.2)),
    )
    for idx, target in expected_outer:
        if outer[idx].distance_to(target) > 4.2:
            return None, None

    # Courtyard hole: CW in screen coords (area > 0), starting at top corner H0 (256.1, 171.1).
    if sum(a.cross(b) for a, b in zip(hole, hole[1:] + hole[:1])) < 0:
        hole.reverse()
    h_start = min(range(len(hole)), key=lambda i: (round(hole[i].y, 2), round(hole[i].x, 2)))
    hole = hole[h_start:] + hole[:h_start]

    expected_hole = (
        (0, (256.1, 171.1)),
        (3, (313.3, 229.4)),
        (4, (313.0, 276.1)),
        (5, (211.5, 355.3)),
        (6, (140.5, 264.1)),
    )
    for idx, target in expected_hole:
        if hole[idx].distance_to(target) > 4.2:
            return None, None

    return outer, hole


def _basis(outer):
    """Building-local orthonormal basis anchored at SE signboard corner O1."""
    o1 = outer[1]
    s_dir = (outer[0] - o1).normalize()  # u: SE -> SW along Baoshan Rd (0..370)
    e_dir = (outer[2] - o1).normalize()  # v: SE -> NE along East facade (0..340)
    e_dir = (e_dir - s_dir * e_dir.dot(s_dir)).normalize()

    def pt_uv(u, v, z=0):
        p = o1 + s_dir * u + e_dir * v
        return round(p.x), round(p.y - z)

    def to_uv(x, y):
        d = pygame.Vector2(x, y) - o1
        return d.dot(s_dir), d.dot(e_dir)

    return o1, s_dir, e_dir, pt_uv, to_uv


def _partition_masks(mask, outer, hole, pt_uv):
    """Split footprint into 8 clean, mutually exclusive architectural sub-volumes."""
    w, h = mask.get_size()
    rem = mask.copy()

    def carve_xy(poly):
        cut = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(cut, (255, 255, 255, 255), poly)
        part = rem.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
        rem.erase(part, (0, 0))
        return part

    def carve_uv(uv_poly):
        return carve_xy([pt_uv(u, v) for u, v in uv_poly])

    # 1. NW folded crimson pillar of Hongdao Gate (O7..O10 corner).
    nw_pillar_mask = carve_uv([
        (190, 286), (244, 286), (244, 370), (186, 370),
    ])

    # 2. Outer 5F stepped North Wing (green louver facade O2..O7 + stair projection O3..O6).
    north_5f_mask = carve_uv([
        (-16, 290), (212, 290), (212, 374), (-16, 374),
    ])

    # 3. 8F East Wing (u <= 94 cleanly absorbs H6->H5 courtyard boundary with zero stray flecks).
    east_8f_mask = carve_uv([
        (-16, -16), (94, -16), (94, 292), (-16, 292),
    ])

    # 4. 8F Inner North Solar-Panel Bar (courtyard North edge H5..H4 to v = 290, u <= 216).
    north_8f_mask = carve_uv([
        (86, 224), (216, 224), (216, 292), (86, 292),
    ])

    # 5. South Wing (Baoshan Rd warm tan terrace & 6F courtyard gallery H6..H0).
    south_wing_mask = carve_uv([
        (86, -16), (276, -16), (276, 120), (86, 120),
    ])

    # 6. SW 7-Storey Terracotta Brick Entrance Tower & Hongdao Gate SW anchor.
    sw_tower_mask = carve_uv([
        (232, -16), (392, -16), (392, 152), (232, 152),
    ])

    # 7. 2.5F Terracotta Brick Auditorium Pavilion (O14..O13..O12..O11 & H1..H3).
    aud_split_y = round(outer[12].y) + 4  # ~254, right below O12
    auditorium_mask = carve_xy([
        (round(hole[0].x) - 10, round(hole[0].y) - 6),
        (w + 4, 80),
        (w + 4, aud_split_y),
        (round(outer[11].x) - 2, aud_split_y),
        (round(hole[3].x) - 6, round(hole[3].y) + 18),
    ])

    # 8. Ground-level granite courtyard entry plaza directly beneath the lower Hongdao Gate span.
    gate_plaza_mask = rem

    return (
        east_8f_mask,
        north_8f_mask,
        north_5f_mask,
        south_wing_mask,
        sw_tower_mask,
        auditorium_mask,
        nw_pillar_mask,
        gate_plaza_mask,
    )


def _brick_texture(surface, rect, tone, rng, *, base=BRICK_MAIN, light=BRICK_LIGHT, dark=BRICK_DARK):
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    surface.fill(_tone(base, tone), rect)
    mortar = _tone(base, tone * 0.91)
    for y in range(y0 + 1, y0 + h, 2):
        surface.fill(mortar, (x0, y, w, 1))
    lt = _tone(light, tone)
    dk = _tone(dark, tone)
    for _ in range(max(1, w * h // 10)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((lt, dk)), (rx, ry, min(2, x0 + w - rx), 1))


def _concrete_texture(surface, rect, tone, rng, *, base=CONC_MAIN, light=CONC_LIGHT, dark=CONC_MID):
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    surface.fill(_tone(base, tone), rect)
    lt = _tone(light, tone)
    dk = _tone(dark, tone)
    for x in range(x0 + 8, x0 + w, 12):
        surface.fill(_tone(CONC_MID, tone * 0.96), (x, y0, 1, h))
    for _ in range(max(1, w * h // 22)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((lt, dk)), (rx, ry, min(2, x0 + w - rx), 1))


def _strip_window(surface, x, y, w, h, tone, rng, *, mullion_step=5, spandrel=None):
    """Dark-framed continuous classroom strip window with sky glint & optional spandrel."""
    if w < 2 or h < 3:
        return
    frame = _tone(INK, tone)
    surface.fill(frame, (x, y, w, h))
    glass_h = h - 2 if spandrel is None else max(2, h - 3)
    for gx in range(x + 1, x + w - 1):
        if (gx - x) % mullion_step == 0:
            surface.fill(frame, (gx, y, 1, h))
            continue
        col = rng.choice((GLASS_DARK, GLASS_MID, GLASS_SKY)) if (gx // mullion_step) % 2 else GLASS_MID
        surface.fill(_tone(col, tone), (gx, y + 1, 1, max(1, glass_h)))
        if (gx + y) % 7 in (0, 1):
            surface.fill(_tone(GLASS_GLINT, tone), (gx, y + 1, 1, 1))
    if spandrel is not None and h >= 4:
        sy = y + h - 2
        surface.fill(_tone(spandrel, tone), (x + 1, sy, max(1, w - 2), 2))
        surface.fill(_tone(CONC_LIGHT, tone), (x + 1, sy, max(1, w - 2), 1))


def _ac_cage(surface, x, y, w, h, tone):
    """Perforated silver-grey aluminum AC screen box mounted on concrete balconies."""
    if w < 3 or h < 3:
        return
    surface.fill(_tone(CONC_DARK, tone), (x, y + h, w, 1))
    surface.fill(_tone(MESH_AC, tone), (x, y, w, h))
    surface.fill(_tone(CONC_LIGHT, tone), (x, y, w, 1))
    for mx in range(x + 1, x + w - 1, 2):
        for my in range(y + 1, y + h, 2):
            surface.set_at((mx, my), _tone(MESH_GRID, tone))


def _paint_east_8f_facade(width, slope, rng):
    """8-Storey East Wing elevation (real_2_03.jpg right side):
    - SE corner (x = 0..17): 1F-2F terracotta brick plinth + tall charcoal vertical
      signboard「國立清華大學 竹師教育學院」+ solid concrete upper pier.
    - Main East facade (x = 18..width): 5F-7F bold deep cellular egg-crate concrete
      loggias (3 rows), 2F-4F crisp horizontal exposed-concrete bands with continuous
      classroom strip windows & aluminum AC cages, and 1F dark glazed colonnade base.
    """
    wall = pygame.Surface((width, H_8F), pygame.SRCALPHA)
    _concrete_texture(wall, (0, 0, width, H_8F), 0.98, rng)

    wall.fill(CONC_LIGHT, (0, 0, width, 2))
    wall.fill(CONC_DARK, (0, 2, width, 1))
    wall.fill(CONC_DEEP, (0, H_8F - 2, width, 2))

    # --- 1. SE Corner Pier (x = 0..17): terracotta plinth + charcoal vertical signboard ---
    plinth_y = H_8F - 19
    _brick_texture(wall, (0, plinth_y, 17, 18), 0.96, rng)
    wall.fill(BRICK_SHADE, (0, H_8F - 2, 17, 2))
    wall.fill(CONC_LIGHT, (0, plinth_y - 1, 17, 1))

    # Iconic tall vertical dark charcoal signboard「國立清華大學 竹師教育學院」
    sx0, sw = 2, 12
    sy0, sh = 7, 50
    wall.fill(SIGN_DARK, (sx0 + 1, sy0 + 1, sw + 1, sh + 1))
    wall.fill(SIGN_BG, (sx0, sy0, sw, sh))
    wall.fill(SIGN_EDGE, (sx0, sy0, 1, sh))
    wall.fill(SIGN_EDGE, (sx0, sy0, sw, 1))
    wall.fill(SIGN_DARK, (sx0 + sw - 1, sy0, 1, sh))

    # Top smaller calligraphy mark「國立清華大學」+ crisp upright counter-sheared「竹師教育學院」.
    for dy in range(2, 11, 2):
        for rx in range(3):
            px = sx0 + 4 + rx
            py = sy0 + dy - round((rx - 1) * slope * 0.85)
            if sy0 + 1 <= py < sy0 + sh - 1:
                wall.set_at((px, py), pygame.Color("#dce2e6"))
    for gi, glyph in enumerate(_SIGN_GLYPHS):
        base_y = sy0 + 14 + gi * 6
        for ry, row_bits in enumerate(glyph):
            for rx in range(5):
                if row_bits & (1 << (4 - rx)):
                    px = sx0 + 3 + rx
                    py = base_y + ry - round((rx - 2) * slope * 0.92)
                    if sy0 + 1 <= py < sy0 + sh - 1:
                        wall.set_at((px, py), pygame.Color(SIGN_TEXT))

    # --- 2. Main East Facade (x = 18..width - 2) ---
    mx0 = 18
    mw = max(8, width - mx0 - 2)

    # 5F-7F BOLD DEEP CONCRETE EGG-CRATE / CELLULAR LOGGIA GRID (3 rows, 14px bay pitch!)
    egg_top = PARAPET + 2
    egg_rows = 3
    egg_row_h = STOREY
    cell_pitch = 14
    wall.fill("#434e57", (mx0, egg_top - 1, mw, egg_rows * egg_row_h + 2))
    for r in range(egg_rows):
        ry = egg_top + r * egg_row_h
        # Bold sunlit horizontal concrete frame beam.
        wall.fill(CONC_LIGHT, (mx0, ry, mw, 2))
        wall.fill(CONC_MAIN, (mx0, ry + 2, mw, 1))
        for cx in range(mx0 + 2, mx0 + mw - 4, cell_pitch):
            cw = min(cell_pitch - 3, mx0 + mw - 1 - cx)
            if cw < 5:
                continue
            # Bold vertical concrete fin separating deep recessed loggia cells.
            wall.fill(CONC_LIGHT, (cx - 3, ry, 2, egg_row_h))
            wall.fill(CONC_MAIN, (cx - 1, ry, 1, egg_row_h))
            # Deep shadowed coffer interior!
            wall.fill("#3b464f", (cx, ry + 2, cw, egg_row_h - 2))
            wall.fill(CONC_DEEP, (cx + 1, ry + 3, cw - 2, egg_row_h - 3))
            # Recessed dark classroom glazing at back of loggia.
            wall.fill(INK, (cx + 2, ry + 3, max(2, cw - 4), egg_row_h - 5))
            glass = rng.choice((GLASS_MID, GLASS_SKY, GLASS_DARK))
            wall.fill(glass, (cx + 3, ry + 4, max(1, cw - 6), egg_row_h - 6))
            # Subtle inner balustrade along cell bottom.
            wall.fill(CONC_MID, (cx + 1, ry + egg_row_h - 2, cw - 1, 2))
            wall.fill(CONC_LIGHT, (cx + 1, ry + egg_row_h - 2, cw - 1, 1))

    # Crisp overhanging belt slab separating the 5F-7F egg-crate from 2F-4F strip windows!
    slab5_y = egg_top + egg_rows * egg_row_h
    wall.fill(CONC_LIGHT, (mx0 - 1, slab5_y, mw + 2, 2))
    wall.fill(CONC_DEEP, (mx0, slab5_y + 2, mw, 2))

    # 2F-4F (3 storeys): clean exposed-concrete horizontal spandrel bands + strip windows + AC cages!
    for f in range(3):
        fy = slab5_y + 4 + f * STOREY
        if fy + STOREY > H_8F - 3:
            break
        # Clean light concrete spandrel band below each horizontal classroom window strip.
        wall.fill(CONC_MAIN, (mx0, fy, mw, STOREY))
        for bx in range(mx0 + 2, mx0 + mw - 6, 32):
            bw = min(26, mx0 + mw - 2 - bx)
            _strip_window(wall, bx, fy + 1, bw, 5, 0.94, rng, mullion_step=4)
            if (bx // 32 + f) % 2 == 0 and bw >= 12:
                _ac_cage(wall, bx + 2, fy + 4, 8, 4, 0.96)
        # Crisp projecting white concrete floor slab eyebrow + under-shadow.
        wall.fill(CONC_LIGHT, (mx0, fy + 6, mw, 2))
        wall.fill(CONC_DARK, (mx0, fy + 8, mw, 1))

    # 1F Ground floor: recessed dark glazed arcade & sturdy concrete columns.
    gf_y = H_8F - 9
    wall.fill(INK, (mx0 + 1, gf_y, mw - 2, 8))
    for gx in range(mx0 + 3, mx0 + mw - 4, 10):
        wall.fill(GLASS_DARK, (gx, gf_y + 1, 7, 6))
        wall.fill(GLASS_MID, (gx + 1, gf_y + 2, 5, 3))
        wall.fill(CONC_MAIN, (gx - 2, gf_y, 2, 8))
        wall.fill(CONC_LIGHT, (gx - 2, gf_y, 1, 8))

    return wall


def _paint_north_8f_upper_facade(width, rng):
    """Upper 6F-8F punched-window white/light-grey concrete bar rising above 5F North Wing."""
    wall = pygame.Surface((width, H_8F), pygame.SRCALPHA)
    _concrete_texture(wall, (0, 0, width, H_8F), 1.0, rng, base="#d6dada", light="#edf0f0", dark="#b8bec2")
    wall.fill(CONC_LIGHT, (0, 0, width, 2))
    wall.fill(CONC_MID, (0, 2, width, 1))
    for fl in range(4):
        fy = PARAPET + 2 + fl * STOREY
        wall.fill(CONC_MID, (0, fy + STOREY - 1, width, 1))
        for wx in range(5, width - 5, 9):
            wall.fill(CONC_DARK, (wx - 1, fy, 7, 6))
            wall.fill(INK, (wx, fy + 1, 5, 5))
            wall.fill(rng.choice((GLASS_MID, GLASS_SKY, GLASS_DARK)), (wx + 1, fy + 2, 3, 3))
            wall.fill(CONC_LIGHT, (wx - 1, fy + 6, 7, 1))
    return wall


def _paint_north_5f_facade(width, rng, *, is_east_return=False):
    """5-Storey outer stepped North Wing (shuchang_1.jpg far left & real_2_09.jpg left):
    Crisp white architectural concrete perimeter frame enclosing 4 floors of dark horizontal
    ribbon glazing with pastel mint-green glass balustrades & vertical sun-shading louvers.
    """
    wall = pygame.Surface((width, H_NORTH_LOW), pygame.SRCALPHA)
    tone = 0.90 if is_east_return else 1.0
    _concrete_texture(wall, (0, 0, width, H_NORTH_LOW), tone, rng,
                      base="#d9dddd", light="#eef1f1", dark="#bcc2c6")
    wall.fill(_tone(CONC_LIGHT, tone), (0, 0, width, 2))
    wall.fill(_tone(CONC_DARK, tone), (0, 2, width, 1))
    wall.fill(_tone(CONC_DEEP, tone), (0, H_NORTH_LOW - 2, width, 2))

    if is_east_return:
        for fl in range(4):
            fy = PARAPET + 2 + fl * STOREY
            _strip_window(wall, 3, fy + 1, max(4, width - 6), 5, tone, rng, mullion_step=4)
            wall.fill(_tone(CONC_LIGHT, tone), (0, fy + 7, width, 1))
            wall.fill(_tone(CONC_DARK, tone), (0, fy + 8, width, 1))
        return wall

    wall.fill(CONC_LIGHT, (0, 0, 5, H_NORTH_LOW))
    wall.fill(CONC_LIGHT, (max(0, width - 6), 0, 6, H_NORTH_LOW))
    for fl in range(4):
        fy = PARAPET + 2 + fl * STOREY
        x0, gw = 5, max(4, width - 11)
        _strip_window(wall, x0, fy, gw, 7, 1.0, rng, mullion_step=3, spandrel=MINT_GLASS)
        for lx in range(x0 + 2, x0 + gw - 1, 3):
            wall.fill("#5f746d", (lx, fy + 1, 1, 4))
        wall.fill(CONC_LIGHT, (x0 - 1, fy + 7, gw + 2, 1))
        wall.fill(CONC_DARK, (x0, fy + 8, gw, 1))

    gf_y = H_NORTH_LOW - 9
    wall.fill(INK, (4, gf_y, max(4, width - 8), 8))
    for gx in range(6, width - 6, 8):
        wall.fill(GLASS_DARK, (gx, gf_y + 1, 5, 6))
        wall.fill(MINT_DARK, (gx + 1, gf_y + 2, 3, 2))
        wall.fill(CONC_LIGHT, (gx - 2, gf_y, 2, 8))
    return wall


def _paint_stair_vestibule_facade(width, rng):
    """Projecting North stair/entry vestibule (O3..O6) with white frame & green lawn ramp."""
    wall = pygame.Surface((width, H_NORTH_LOW), pygame.SRCALPHA)
    _concrete_texture(wall, (0, 0, width, H_NORTH_LOW), 1.02, rng,
                      base="#e0e3e4", light="#f3f5f5", dark="#c4cacd")
    wall.fill(CONC_LIGHT, (0, 0, width, 2))
    wall.fill(CONC_DARK, (0, 2, width, 1))
    for fl in range(4):
        fy = PARAPET + 2 + fl * STOREY
        if width >= 8:
            _strip_window(wall, 2, fy + 1, width - 4, 6, 1.0, rng, mullion_step=4, spandrel=MINT_LIGHT)
        wall.fill(CONC_LIGHT, (0, fy + 7, width, 1))
    # Bright green sloped turf & stepped concrete curb (far left of real_2_09.jpg!).
    ramp_y = H_NORTH_LOW - 11
    pygame.draw.polygon(wall, LAWN_MID, [(0, H_NORTH_LOW - 1), (width, H_NORTH_LOW - 1),
                                         (width, ramp_y), (2, ramp_y + 4)])
    pygame.draw.line(wall, LAWN_LIGHT, (2, ramp_y + 4), (width, ramp_y), 2)
    pygame.draw.line(wall, CONC_LIGHT, (0, H_NORTH_LOW - 2), (width, H_NORTH_LOW - 2), 2)
    pygame.draw.line(wall, CONC_DARK, (0, H_NORTH_LOW - 1), (width, H_NORTH_LOW - 1), 1)
    return wall


def _paint_courtyard_south_facade(width, rng):
    """6-Storey South Wing Courtyard Facade (H6 -> H0, real_2_06.jpg & construc_01.jpg right wall!):
    - Crisp off-white/pale-grey architectural concrete horizontal galleries
    - Continuous dark-framed strip windows with alternating MINT-GREEN and PEACH spandrels
    - THREE signature cantilevered white concrete cubic「創想空間」sky-boxes jutting into courtyard
    - Perforated silver aluminum AC cages and sweeping lower white curved balcony ramp.
    """
    wall = pygame.Surface((width, H_SOUTH), pygame.SRCALPHA)
    _concrete_texture(wall, (0, 0, width, H_SOUTH), 1.02, rng,
                      base="#dce0e2", light="#f0f2f3", dark="#c1c7cb")
    wall.fill(CONC_LIGHT, (0, 0, width, 2))
    wall.fill(CONC_MID, (0, 2, width, 1))
    wall.fill(CONC_DARK, (0, H_SOUTH - 2, width, 2))

    for fl in range(5):
        fy = PARAPET + 1 + fl * STOREY
        if fy + 7 >= H_SOUTH - 8:
            break
        _strip_window(wall, 2, fy + 1, max(4, width - 4), 6, 1.0, rng, mullion_step=4)
        if fl in (0, 1, 2, 3):
            seg_w = max(10, width // 6)
            for si in range(6):
                sx = 3 + si * seg_w
                sw = min(seg_w - 2, width - 3 - sx)
                if sw <= 2:
                    continue
                if (si + fl) % 3 == 0:
                    sp_col, sp_hi = MINT_GLASS, MINT_LIGHT
                elif (si + fl) % 3 == 1:
                    sp_col, sp_hi = PEACH_GLASS, PEACH_LIGHT
                else:
                    continue
                wall.fill(sp_col, (sx, fy + 5, sw, 2))
                wall.fill(sp_hi, (sx, fy + 5, sw, 1))
        # Crisp bright white horizontal gallery parapet slab.
        wall.fill("#eff2f3", (0, fy + 7, width, 2))
        wall.fill(CONC_MID, (0, fy + 9, width, 1))

        if fl in (2, 3, 4) and width > 40:
            for ax in (10 + fl * 16, width - 26 - fl * 8):
                if 4 < ax < width - 12:
                    _ac_cage(wall, ax, fy + 5, 7, 4, 1.0)

    # THREE SIGNATURE CANTILEVERED WHITE CONCRETE「創想空間」SKY-BOXES (construc_01.jpg!)
    skyboxes = (
        (round(width * 0.21), PARAPET + 2 * STOREY - 2, 16, 12),
        (round(width * 0.49), PARAPET + 3 * STOREY - 2, 17, 12),
        (round(width * 0.76), PARAPET + 1 * STOREY + 1, 16, 12),
    )
    for bx, by, bw, bh in skyboxes:
        if bx + bw >= width - 2:
            continue
        # Bold drop shadow cast below and right of each cantilevered concrete box.
        wall.fill("#3c464f", (bx + 2, by + bh, bw, 3))
        wall.fill(CONC_DARK, (bx + bw, by + 2, 2, bh))
        # Bright crisp white cantilevered cube frame.
        wall.fill("#eef1f2", (bx, by, bw, bh))
        wall.fill("#f7f9f9", (bx, by, bw, 2))
        wall.fill(CONC_MID, (bx + bw - 2, by, 2, bh))
        # Deep shadowed loggia aperture inside the cantilevered box!
        wall.fill("#3a444d", (bx + 2, by + 2, bw - 5, bh - 4))
        wall.fill(INK, (bx + 3, by + 3, bw - 7, bh - 6))
        wall.fill(MINT_LIGHT if bx % 2 else PEACH_LIGHT, (bx + 3, by + bh - 4, bw - 7, 2))

    # 1F ground arcade + sweeping bright curved white concrete ramp parapet!
    gf_y = H_SOUTH - 10
    wall.fill(INK, (2, gf_y, width - 4, 9))
    for gx in range(5, width - 5, 10):
        wall.fill(GLASS_DARK, (gx, gf_y + 1, 7, 7))
        wall.fill(GLASS_MID, (gx + 1, gf_y + 2, 5, 3))
        wall.fill(CONC_MAIN, (gx - 3, gf_y, 2, 9))
    wall.fill("#eff2f3", (0, gf_y - 3, width, 4))
    wall.fill(CONC_DARK, (0, gf_y + 1, width, 1))
    return wall


def _paint_sw_brick_tower_facade(width, rng, *, with_entry=True):
    """SW 7-Storey Warm Terracotta-Brick Entrance Tower (real_1_01.jpg):
    - Warm orange-terracotta brick courses + horizontal cream concrete slab bands
    - Signature irregular scattered dark horizontal slit windows & small recessed louvered boxes
    - Projecting cream-white concrete floor-slab canopies on the corner edge
    - Optional ground-floor recessed「竹師教育學院」entry + driveway opening (outer side only).
    """
    wall = pygame.Surface((width, H_TOWER), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, H_TOWER), 1.0, rng)

    wall.fill(BRICK_LIGHT, (0, 0, width, 2))
    wall.fill(BRICK_SHADE, (0, 2, width, 1))
    for fl in range(6):
        by = PARAPET + (fl + 1) * STOREY - 1
        if by < H_TOWER - 8:
            wall.fill(BRICK_BAND, (0, by, width, 1))
            wall.fill(BRICK_DARK, (0, by + 1, width, 1))
            # Projecting white concrete corner canopies on outer right edge (real_1_01.jpg!).
            if with_entry and width >= 22:
                fin_w = min(7, width // 6)
                wall.fill("#eef0ee", (width - fin_w, by - 1, fin_w, 2))
                wall.fill(CONC_DARK, (width - fin_w + 1, by + 1, fin_w - 1, 1))

    # Signature scattered dark horizontal slit vents & small square louvered windows!
    slit_pattern = (
        (0.14, 0, 7, 2), (0.38, 0, 6, 2), (0.64, 0, 5, 2),
        (0.22, 1, 5, 3), (0.50, 1, 6, 3), (0.12, 1, 4, 2),
        (0.16, 2, 7, 2), (0.42, 2, 6, 2), (0.66, 2, 5, 3),
        (0.28, 3, 5, 3), (0.54, 3, 6, 2), (0.14, 3, 4, 2),
        (0.20, 4, 7, 2), (0.48, 4, 6, 3), (0.68, 4, 5, 2),
    )
    for frac, fl, sw, sh in slit_pattern:
        sx = round(width * frac)
        sy = PARAPET + fl * STOREY + 2
        if sx + sw < width - 3 and sy + sh < H_TOWER - 14:
            wall.fill(BRICK_SHADE, (sx - 1, sy - 1, sw + 2, sh + 2))
            wall.fill(INK, (sx, sy, sw, sh))
            if sh >= 3:
                wall.fill(GLASS_MID, (sx + 1, sy + 1, max(1, sw - 2), 1))
            wall.fill(BRICK_LIGHT, (sx, sy + sh, sw, 1))

    if with_entry and width >= 24:
        ex0 = max(3, round(width * 0.14))
        ew = min(22, round(width * 0.44))
        ey = H_TOWER - 15
        wall.fill("#565e65", (ex0, ey, ew, 4))
        wall.fill(CONC_LIGHT, (ex0, ey, ew, 1))
        for lx in range(ex0 + 2, ex0 + ew - 2, 2):
            wall.set_at((lx, ey + 2), pygame.Color(SIGN_TEXT))
        wall.fill(INK, (ex0 + 1, ey + 4, ew - 2, 9))
        for dx in range(ex0 + 3, ex0 + ew - 3, 4):
            wall.fill(GLASS_DARK, (dx, ey + 5, 3, 7))
            wall.fill(GLASS_MID, (dx, ey + 5, 2, 2))
        wall.fill(CONC_LIGHT, (ex0 - 1, H_TOWER - 3, ew + 2, 1))
        wall.fill(CONC_MAIN, (ex0 - 2, H_TOWER - 2, ew + 4, 2))

        gx0 = ex0 + ew + 3
        gw = width - gx0 - 4
        if gw >= 8:
            wall.fill("#1d2024", (gx0, H_TOWER - 13, gw, 12))
            wall.fill(CONC_DARK, (gx0, H_TOWER - 14, gw, 2))
            wall.fill(BRICK_SHADE, (gx0, H_TOWER - 13, 2, 12))
            wall.fill(CONC_MID, (gx0 + 1, H_TOWER - 3, gw - 2, 2))
    else:
        # Clean courtyard-facing SW terracotta brick base + dark lobby doors (no garage!).
        gf_y = H_TOWER - 10
        wall.fill(BRICK_BAND, (0, gf_y - 1, width, 1))
        for gx in range(6, width - 8, 12):
            wall.fill(INK, (gx, gf_y + 1, 7, 7))
            wall.fill(GLASS_DARK, (gx + 1, gf_y + 2, 5, 5))
            wall.fill(GLASS_SKY, (gx + 1, gf_y + 2, 4, 1))
        wall.fill(BRICK_SHADE, (0, H_TOWER - 2, width, 2))

    return wall


def _paint_auditorium_facade(width, rng, *, courtyard_side=False):
    """2.5F Warm Terracotta-Brick Auditorium Pavilion (real_2_09.jpg center & real_1_01.jpg left)."""
    wall = pygame.Surface((width, H_AUD), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, H_AUD), 0.96 if courtyard_side else 1.0, rng)
    wall.fill(BRICK_LIGHT, (0, 0, width, 2))
    wall.fill(BRICK_SHADE, (0, 2, width, 1))
    wall.fill(BRICK_SHADE, (0, H_AUD - 2, width, 2))

    if courtyard_side:
        for wx in range(6, max(7, width - 12), 11):
            wall.fill(INK, (wx, 6, 7, 13))
            wall.fill(GLASS_DARK, (wx + 1, 7, 5, 11))
            wall.fill(GLASS_SKY, (wx + 1, 8, 4, 2))
            wall.fill(CONC_LIGHT, (wx, 12, 7, 1))
        pygame.draw.polygon(wall, CONC_LIGHT, [(0, H_AUD - 5), (width, H_AUD - 14),
                                               (width, H_AUD - 10), (0, H_AUD - 1)])
        pygame.draw.line(wall, CONC_DARK, (0, H_AUD - 1), (width, H_AUD - 10), 1)
        return wall

    # Right end (joining tall SW brick tower): crisp off-white concrete vestibule (real_1_01.jpg!).
    vest_w = min(14, max(6, width // 5))
    vx0 = max(0, width - vest_w)
    _concrete_texture(wall, (vx0, 3, vest_w, H_AUD - 3), 1.02, rng,
                      base="#d8dcdc", light="#edf0f0", dark="#bac0c3")
    wall.fill(CONC_LIGHT, (vx0, 3, vest_w, 1))
    wall.fill(CONC_DARK, (vx0, 3, 1, H_AUD - 3))
    for dx, dy in ((3, 8), (8, 9), (5, 16)):
        if vx0 + dx + 2 < width:
            wall.fill(INK, (vx0 + dx, dy, 2, 3))

    # Main brick pavilion face: 5 tall recessed vertical brick slot piers/fins (real_2_09.jpg!).
    brick_w = max(8, vx0 - 2)
    if brick_w >= 14:
        wall.fill(INK, (4, 5, 8, 2))
    for sx in range(8, brick_w - 4, 9):
        wall.fill(BRICK_SHADE, (sx, 9, 4, H_AUD - 10))
        wall.fill(INK, (sx + 1, 10, 2, H_AUD - 11))
        wall.fill(BRICK_LIGHT, (sx + 4, 8, 2, H_AUD - 9))
    return wall


def _paint_nw_crimson_pillar(width, rng):
    """8-Storey Folded Crimson NW Pillar of「弘道之門」(real_2_09.jpg left pillar & ec_5697.jpg):
    - Deep crimson-terracotta folded metal panels with crisp horizontal panel joints
    - Iconic diagonal crisp WHITE CONCRETE TRIANGULAR V-CUT facet framed inside crimson cheeks
    - Recessed grey-granite V-column entrance arcade with warm timber soffit at ground level.
    """
    wall = pygame.Surface((width, H_GATE), pygame.SRCALPHA)
    wall.fill(GATE_MID)
    wall.fill(GATE_LIGHT, (0, 0, width, 2))
    wall.fill(GATE_LIGHT, (0, 0, 2, H_GATE))
    wall.fill(GATE_DARK, (max(0, width - 3), 0, 3, H_GATE))
    for py in range(8, H_GATE - 12, 8):
        wall.fill(GATE_DARK, (0, py, width, 1))
        wall.fill(GATE_LIGHT, (1, py + 1, max(1, width - 3), 1))
    for _ in range(max(1, width * H_GATE // 24)):
        rx = rng.randrange(1, max(2, width - 1))
        ry = rng.randrange(2, H_GATE - 12)
        wall.set_at((rx, ry), pygame.Color(rng.choice((GATE_TOP, GATE_DARK))))

    # Crisp diagonal WHITE CONCRETE V-CUT framed neatly inside a solid crimson right border!
    if width >= 12:
        rx_in = width - 4
        lx_in = max(4, width // 3)
        tri = [(rx_in, 10), (lx_in, 12), (rx_in, H_GATE - 18)]
        pygame.draw.polygon(wall, CONC_LIGHT, tri)
        pygame.draw.polygon(wall, CONC_MAIN, [
            (rx_in, 14), (max(lx_in + 2, width // 2), 16), (rx_in, H_GATE - 20),
        ])
        pygame.draw.line(wall, GATE_DARK, (lx_in, 12), (rx_in, H_GATE - 18), 2)
        # Keep crisp crimson outer return frame along right edge so the pillar stays enclosed!
        wall.fill(GATE_MID, (width - 4, 2, 2, H_GATE - 16))
        wall.fill(GATE_DARK, (width - 2, 2, 2, H_GATE - 16))

    # Ground floor open grey-granite V-column entrance arcade (ec_5697.jpg!).
    gf_y = H_GATE - 14
    wall.fill("#22292f", (1, gf_y, max(2, width - 2), 14))
    wall.fill("#8c5e3c", (2, gf_y, max(1, width - 4), 2))
    cx = width // 2
    pygame.draw.line(wall, CONC_MAIN, (max(2, cx - 3), gf_y + 1), (cx, H_GATE - 1), 2)
    pygame.draw.line(wall, CONC_LIGHT, (min(width - 2, cx + 3), gf_y + 1), (cx, H_GATE - 1), 2)
    return wall


def _draw_solar_bank(surface, pt_uv, u0, v0, u1, v1, cols, rows):
    """Paint an aligned photovoltaic solar-panel array with crisp silver framing."""
    shadow = [pt_uv(u0 + 2, v0 + 3), pt_uv(u1 + 2, v0 + 3),
              pt_uv(u1 + 2, v1 + 3), pt_uv(u0 + 2, v1 + 3)]
    pygame.draw.polygon(surface, "#48535b", shadow)

    frame = [pt_uv(u0, v0), pt_uv(u1, v0), pt_uv(u1, v1), pt_uv(u0, v1)]
    pygame.draw.polygon(surface, SOLAR_FRAME, frame)

    du = (u1 - u0) / cols
    dv = (v1 - v0) / rows
    for ci in range(cols):
        for ri in range(rows):
            pu0, pu1 = u0 + ci * du + 0.9, u0 + (ci + 1) * du - 0.9
            pv0, pv1 = v0 + ri * dv + 0.9, v0 + (ri + 1) * dv - 0.9
            if pu1 <= pu0 + 1 or pv1 <= pv0 + 1:
                continue
            cell = [pt_uv(pu0, pv0), pt_uv(pu1, pv0), pt_uv(pu1, pv1), pt_uv(pu0, pv1)]
            pygame.draw.polygon(surface, SOLAR_DARK, cell)
            inner = [pt_uv(pu0 + 0.6, pv0 + 0.6), pt_uv(pu1 - 0.6, pv0 + 0.6),
                     pt_uv(pu1 - 0.6, pv1 - 0.6), pt_uv(pu0 + 0.6, pv1 - 0.6)]
            pygame.draw.polygon(surface, SOLAR_CELL, inner)
            pygame.draw.line(surface, SOLAR_GLINT, pt_uv(pu0 + 1, pv0 + 1.2), pt_uv(pu1 - 1, pv0 + 1.2))
            um = (pu0 + pu1) * 0.5
            vm = (pv0 + pv1) * 0.5
            pygame.draw.line(surface, "#4d677e", pt_uv(um, pv0 + 1), pt_uv(um, pv1 - 1))
            pygame.draw.line(surface, "#4d677e", pt_uv(pu0 + 1, vm), pt_uv(pu1 - 1, vm))


def _draw_rooftop_box(surface, pt_uv, pad, u0, v0, u1, v1, rise, wall_col, side_col, top_col, hi_col,
                      *, base_z=0, rng=None, detailed=False):
    """Draw a crisp extruded concrete rooftop penthouse/mechanical volume aligned to UV."""
    top_z = base_z + rise

    def p(u, v, z=base_z):
        x, y = pt_uv(u, v, z)
        return x, y + pad

    pygame.draw.polygon(surface, "#797e7b", [
        p(u0 + 2, v0 + 4, base_z), p(u1 + 4, v0 + 4, base_z),
        p(u1 + 4, v1 + 5, base_z), p(u0 + 2, v1 + 5, base_z),
    ])
    pygame.draw.polygon(surface, side_col, [
        p(u0, v0, base_z), p(u0, v1, base_z), p(u0, v1, top_z), p(u0, v0, top_z),
    ])
    pygame.draw.polygon(surface, wall_col, [
        p(u0, v1, base_z), p(u1, v1, base_z), p(u1, v1, top_z), p(u0, v1, top_z),
    ])
    top_poly = [p(u0, v0, top_z), p(u1, v0, top_z), p(u1, v1, top_z), p(u0, v1, top_z)]
    pygame.draw.polygon(surface, top_col, top_poly)

    if detailed:
        # Recessed parapet tray, concrete waterproofing seams & pixel weathering texture!
        inner_poly = [p(u0 + 3, v0 + 3, top_z), p(u1 - 3, v0 + 3, top_z),
                      p(u1 - 3, v1 - 3, top_z), p(u0 + 3, v1 - 3, top_z)]
        pygame.draw.polygon(surface, _tone(top_col, 0.92), inner_poly)
        for gu in range(round(u0 + 14), round(u1 - 6), 16):
            pygame.draw.line(surface, _tone(top_col, 0.85), p(gu, v0 + 4, top_z), p(gu, v1 - 4, top_z))
        for gv in range(round(v0 + 14), round(v1 - 6), 16):
            pygame.draw.line(surface, _tone(top_col, 0.85), p(u0 + 4, gv, top_z), p(u1 - 4, gv, top_z))
        if rng is not None:
            for _ in range(max(10, round((u1 - u0) * (v1 - v0) / 55))):
                fx, fy = p(rng.uniform(u0 + 5, u1 - 5), rng.uniform(v0 + 5, v1 - 5), top_z)
                if 0 <= fx < surface.get_width() - 2 and 0 <= fy < surface.get_height():
                    surface.fill(rng.choice((_tone(top_col, 0.84), _tone(top_col, 1.07))), (fx, fy, 2, 1))

    pygame.draw.polygon(surface, hi_col, top_poly, 2)
    pygame.draw.line(surface, PENT_SHADE, p(u0, v0, top_z), p(u0, v1, top_z), 1)
    if rise >= 8 and (u1 - u0) >= 24:
        for lu in range(round(u0 + 8), round(u1 - 8), 16):
            pygame.draw.polygon(surface, INK, [
                p(lu, v1, base_z + rise // 2 - 2), p(lu + 6, v1, base_z + rise // 2 - 2),
                p(lu + 6, v1, base_z + rise // 2 + 2), p(lu, v1, base_z + rise // 2 + 2),
            ])


def _apply_parapet(roof_surf, sub_mask, pad, coping, inner_shade, base_outline):
    """Trace crisp parapet coping & inner shadow around an arbitrary sub-mask."""
    er1 = _erode4(sub_mask)
    er2 = _erode4(er1)
    er3 = _erode4(er2)
    er4 = _erode4(er3)

    outer_rim = sub_mask.copy()
    outer_rim.erase(er2, (0, 0))
    inner_rim = er2.copy()
    inner_rim.erase(er4, (0, 0))

    roof_surf.blit(inner_rim.to_surface(setcolor=inner_shade, unsetcolor=(0, 0, 0, 0)), (0, pad))
    roof_surf.blit(outer_rim.to_surface(setcolor=coping, unsetcolor=(0, 0, 0, 0)), (0, pad))
    edge = sub_mask.copy()
    edge.erase(er1, (0, 0))
    roof_surf.blit(edge.to_surface(setcolor=base_outline, unsetcolor=(0, 0, 0, 0)), (0, pad))


def _paint_east_north_8f_roof(east_mask, north_mask, pt_uv, rng):
    """Combined 8F L-shaped roof (East Wing + inner North bar) from 2025 satellite photo."""
    w, h = east_mask.get_size()
    pad = H_PENT_RISE + 12
    combined = east_mask.copy()
    combined.draw(north_mask, (0, 0))

    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill("#9ea5a8")
    for u in range(0, 240, 14):
        pygame.draw.line(base, "#8f979b", pt_uv(u, 0), pt_uv(u, 310))
    for v in range(0, 310, 14):
        pygame.draw.line(base, "#8f979b", pt_uv(0, v), pt_uv(240, v))
    for _ in range(combined.count() // 45):
        u, v = rng.uniform(4, 215), rng.uniform(4, 288)
        px, py = pt_uv(u, v)
        if 0 <= px < w and 0 <= py < h and combined.get_at((px, py)):
            base.fill(rng.choice(("#b0b7ba", "#878f94")), (px, py, 2, 1))
    base.blit(combined.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, combined, pad, CONC_LIGHT, CONC_DARK, "#788086")

    def pt_pad(u, v, z=0):
        x, y = pt_uv(u, v, z)
        return x, y + pad

    # Giant East & North L-shaped photovoltaic solar panel arrays (sat_vs_svg.png!).
    _draw_solar_bank(roof, pt_pad, 12, 88, 78, 178, cols=4, rows=5)
    _draw_solar_bank(roof, pt_pad, 12, 184, 78, 280, cols=4, rows=5)
    _draw_solar_bank(roof, pt_pad, 84, 236, 144, 282, cols=4, rows=3)
    _draw_solar_bank(roof, pt_pad, 148, 236, 204, 282, cols=4, rows=3)

    # SE Corner Slanted Architectural-Concrete Penthouse Box (sat_vs_svg.png & real_2_03.jpg!).
    _draw_rooftop_box(roof, pt_uv, pad, 10, 8, 78, 76, H_PENT_RISE,
                      CONC_MAIN, CONC_DARK, "#d5d2c5", "#eceae0", rng=rng, detailed=True)
    pygame.draw.line(roof, PENT_SHADE, pt_pad(44, 12, H_PENT_RISE), pt_pad(44, 72, H_PENT_RISE), 2)
    pygame.draw.line(roof, "#f3f1e7", pt_pad(42, 12, H_PENT_RISE), pt_pad(42, 72, H_PENT_RISE), 1)
    return roof, pad


def _paint_north_5f_roof(sub_mask, pt_uv, rng):
    """5F Outer Stepped North Wing Roof (cool dark-slate terrace in sat_vs_svg.png)."""
    w, h = sub_mask.get_size()
    pad = 8
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill(NORTH_ROOF)
    for u in range(0, 210, 12):
        pygame.draw.line(base, NORTH_SEAM, pt_uv(u, 286), pt_uv(u, 365))
    for v in range(290, 365, 12):
        pygame.draw.line(base, NORTH_SEAM, pt_uv(0, v), pt_uv(210, v))
    pygame.draw.polygon(base, "#475158", [
        pt_uv(0, 290), pt_uv(210, 290), pt_uv(210, 304), pt_uv(0, 304),
    ])
    for _ in range(sub_mask.count() // 45):
        u, v = rng.uniform(6, 195), rng.uniform(295, 345)
        px, py = pt_uv(u, v)
        if 0 <= px < w and 0 <= py < h and sub_mask.get_at((px, py)):
            base.fill(rng.choice((NORTH_LIGHT, NORTH_SEAM)), (px, py, 2, 1))
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, sub_mask, pad, CONC_LIGHT, "#4d565e", "#747e85")
    return roof, pad


def _paint_south_wing_roof(sub_mask, pt_uv, rng):
    """South Wing Warm Tan Terrace Roof + Raised 7F-8F Concrete Penthouse Block (sat_vs_svg.png)."""
    w, h = sub_mask.get_size()
    pad = H_SOUTH_PENT_RISE + 12
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill(TAN_ROOF)
    for u in range(88, 282, 14):
        pygame.draw.line(base, TAN_SEAM, pt_uv(u, 0), pt_uv(u, 120))
    for v in range(0, 122, 14):
        pygame.draw.line(base, TAN_SEAM, pt_uv(88, v), pt_uv(282, v))
    for _ in range(sub_mask.count() // 42):
        u, v = rng.uniform(92, 274), rng.uniform(6, 114)
        px, py = pt_uv(u, v)
        if 0 <= px < w and 0 <= py < h and sub_mask.get_at((px, py)):
            base.fill(rng.choice(("#ddd4c0", TAN_SHADE)), (px, py, 2, 1))
    pygame.draw.polygon(base, BRICK_LIGHT, [
        pt_uv(88, 0), pt_uv(278, 0), pt_uv(278, 8), pt_uv(88, 8),
    ])
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, sub_mask, pad, "#e5decb", TAN_SHADE, "#9a907d")

    # Large rectangular 7F-8F architectural-concrete penthouse with realistic slab seams & AHU units!
    _draw_rooftop_box(roof, pt_uv, pad, 104, 48, 220, 108, H_SOUTH_PENT_RISE,
                      CONC_MAIN, CONC_DARK, PENT_ROOF, PENT_LIGHT, rng=rng, detailed=True)
    # Pair of low mechanical AHU boxes atop the South Wing penthouse (base_z = H_SOUTH_PENT_RISE).
    for au in (130, 174):
        _draw_rooftop_box(roof, pt_uv, pad, au, 64, au + 18, 86, 4,
                          CONC_MID, CONC_DARK, "#b8bcb8", CONC_LIGHT, base_z=H_SOUTH_PENT_RISE)
        fc = pt_uv(au + 9, 75, H_SOUTH_PENT_RISE + 4)
        pygame.draw.circle(roof, "#687279", (fc[0], fc[1] + pad), 4)
        pygame.draw.circle(roof, "#3d464d", (fc[0], fc[1] + pad), 3)

    # Warm-concrete roof vents on the tan terrace.
    for vx, vy in ((238, 30), (254, 48), (240, 74)):
        _draw_rooftop_box(roof, pt_uv, pad, vx, vy, vx + 10, vy + 10, 4,
                          "#c4beb0", "#9c9689", "#dcd6c8", "#ece7da")
    return roof, pad


def _paint_sw_tower_roof(sub_mask, pt_uv, rng):
    """SW 7F Terracotta Brick Tower Roof + Twin Skylight Housings behind Hongdao Gate."""
    w, h = sub_mask.get_size()
    pad = 16
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill("#cbc1ae")
    for u in range(236, 375, 12):
        pygame.draw.line(base, TAN_SEAM, pt_uv(u, 0), pt_uv(u, 155))
    for v in range(0, 155, 12):
        pygame.draw.line(base, TAN_SEAM, pt_uv(236, v), pt_uv(375, v))
    for _ in range(sub_mask.count() // 45):
        u, v = rng.uniform(242, 365), rng.uniform(8, 145)
        px, py = pt_uv(u, v)
        if 0 <= px < w and 0 <= py < h and sub_mask.get_at((px, py)):
            base.fill(rng.choice(("#dad1be", TAN_SHADE)), (px, py, 2, 1))
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, sub_mask, pad, BRICK_LIGHT, BRICK_DARK, BRICK_SHADE)

    # Twin square light-beige skylight shafts right at the Hongdao Gate SW anchor (sat_vs_svg.png!).
    _draw_rooftop_box(roof, pt_uv, pad, 292, 62, 314, 86, 10,
                      BRICK_MAIN, BRICK_DARK, "#e2dccb", "#f4f0e4")
    _draw_rooftop_box(roof, pt_uv, pad, 316, 62, 336, 86, 10,
                      BRICK_MAIN, BRICK_DARK, "#e2dccb", "#f4f0e4")
    for bu in (297, 321):
        pts = [pt_uv(bu, 68, 10), pt_uv(bu + 10, 68, 10), pt_uv(bu + 10, 80, 10), pt_uv(bu, 80, 10)]
        pygame.draw.polygon(roof, "#7e8589", [(x, y + pad) for x, y in pts])
    return roof, pad


def _paint_auditorium_roof(sub_mask, pt_uv):
    """2.5F Auditorium Pavilion pale ribbed/striped roof with soft ribbed gate shadow."""
    w, h = sub_mask.get_size()
    pad = 6
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill(AUD_ROOF)
    for v in range(148, 256, 5):
        pygame.draw.line(base, AUD_HIGH, pt_uv(235, v), pt_uv(345, v), 2)
        pygame.draw.line(base, AUD_RIB, pt_uv(235, v + 2), pt_uv(345, v + 2), 1)
    # Soft translucent-style shadow cast by the overhead Hongdao Gate beam while preserving ribs!
    shad = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(shad, (45, 48, 52, 92), [
        (312, 165), (362, 180), (366, 258), (312, 258),
    ])
    base.blit(shad, (0, 0))
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, sub_mask, pad, BRICK_LIGHT, BRICK_DARK, BRICK_SHADE)
    return roof, pad


def _paint_gate_plaza(sub_mask, pt_uv, rng):
    """Ground-level granite entry plaza & cast portal shadow directly under Hongdao Gate."""
    w, h = sub_mask.get_size()
    pad = 4
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill(PLAZA_DARK)
    for u in range(210, 290, 6):
        pygame.draw.line(base, PLAZA_MID, pt_uv(u, 210), pt_uv(u, 310), 2)
    for v in range(220, 305, 9):
        pygame.draw.line(base, "#4c5358", pt_uv(205, v), pt_uv(285, v), 1)
    pygame.draw.polygon(base, "#3c4248", [(315, 240), (350, 240), (350, 322), (315, 322)])
    for sy in range(268, 314, 7):
        pygame.draw.line(base, PLAZA_LIGHT, (314, sy), (324, sy), 1)
    for _ in range(sub_mask.count() // 30):
        px, py = rng.randrange(310, min(w, 355)), rng.randrange(235, min(h, 326))
        if sub_mask.get_at((px, py)):
            base.set_at((px, py), pygame.Color(rng.choice((PLAZA_MID, "#464d52"))))
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    return roof, pad


def _paint_nw_pillar_cap(sub_mask):
    """Seamless crimson folded top cap of the NW Hongdao Gate pillar (z = H_GATE)."""
    w, h = sub_mask.get_size()
    pad = 4
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    base.fill(GATE_TOP)
    # Subtle folded panel seams matching the overhead Hongdao Gate deck.
    for y in range(324, 380, 8):
        pygame.draw.line(base, GATE_DARK, (320, y), (362, y), 1)
        pygame.draw.line(base, GATE_LIGHT, (320, y + 1), (362, y + 1), 1)
    base.blit(sub_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
              (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    roof.blit(base, (0, pad))
    _apply_parapet(roof, sub_mask, pad, GATE_LIGHT, GATE_MID, GATE_DARK)
    return roof, pad


def _paint_hongdao_gate_beam(width, depth, emit_fn):
    """Paint the iconic floating crimson「弘道之門」(Hongdao Gate) overhead sky-beam!

    Spans cleanly across the courtyard opening at z = 63..78 (top deck z = 78),
    joining the SW terracotta brick tower seamlessly into the NW crimson folded
    pillar, with perforated dark steel X-truss underside visible across the open span.
    """
    y_top, y_bot = 158, 336
    x_left_top, x_right_top = 315, 347
    x_left_bot, x_right_bot = 318, 350

    def bx(y):
        t = (y - y_top) / max(1, y_bot - y_top)
        return (
            round(x_left_top + (x_left_bot - x_left_top) * t),
            round(x_right_top + (x_right_bot - x_right_top) * t),
        )

    # 1. Floating top deck of the crimson Hongdao Gate (z = H_GATE = 78).
    pad = H_GATE + 4
    deck = pygame.Surface((width, depth + pad), pygame.SRCALPHA)
    top_poly = [
        (x_left_top, y_top), (x_right_top, y_top),
        (x_right_bot, y_bot), (x_left_bot, y_bot),
    ]
    pygame.draw.polygon(deck, GATE_TOP, [(x, y + pad) for x, y in top_poly])

    for y in range(y_top + 6, y_bot - 4, 8):
        xl, xr = bx(y)
        pygame.draw.line(deck, GATE_DARK, (xl + 2, y + pad), (xr - 2, y + pad), 1)
        pygame.draw.line(deck, GATE_LIGHT, (xl + 2, y + pad + 1), (xr - 2, y + pad + 1), 1)

    pygame.draw.line(deck, "#b8554b", ((x_left_top + x_right_top) // 2, y_top + pad),
                     ((x_left_bot + x_right_bot) // 2, y_bot + pad), 1)

    pygame.draw.line(deck, GATE_LIGHT, (x_left_top, y_top + pad), (x_left_bot, y_bot + pad), 3)
    pygame.draw.line(deck, "#db7d71", (x_left_top + 1, y_top + pad), (x_left_bot + 1, y_bot + pad), 1)
    pygame.draw.line(deck, GATE_DARK, (x_right_top, y_top + pad), (x_right_bot, y_bot + pad), 3)
    pygame.draw.line(deck, GATE_TRUSS, (x_right_top + 1, y_top + pad), (x_right_bot + 1, y_bot + pad), 1)
    pygame.draw.line(deck, GATE_LIGHT, (x_left_top, y_top + pad), (x_right_top, y_top + pad), 2)

    for gy in range(y_top, y_bot + 1, 3):
        gy1 = min(y_bot + 1, gy + 3)
        strip = deck.subsurface((0, gy + pad, width, gy1 - gy))
        emit_fn(strip, 0, gy - H_GATE, gy1, "building-roof")

    # 2. Perforated steel X-truss underside visible ONLY across the open courtyard/auditorium span!
    #    (y = 184..294 — stops cleanly before the 8F North solar panel bar so nothing pokes out.)
    span_top, span_bot = 184, 294
    cheek_w = 4
    cheek_h = span_bot - span_top
    cheek = pygame.Surface((cheek_w, cheek_h), pygame.SRCALPHA)
    cheek.fill(GATE_TRUSS)
    cheek.fill(GATE_DARK, (cheek_w - 1, 0, 1, cheek_h))
    for ty in range(2, cheek_h - 6, 7):
        pygame.draw.line(cheek, GATE_TRUSS_BAR, (0, ty), (cheek_w - 2, ty + 5), 1)
        pygame.draw.line(cheek, GATE_TRUSS_BAR, (cheek_w - 2, ty), (0, ty + 5), 1)
    for gy in range(0, cheek_h, 6):
        gh = min(6, cheek_h - gy)
        xl, _ = bx(span_top + gy)
        emit_fn(cheek.subsurface((0, gy, cheek_w, gh)),
                xl - cheek_w, span_top + gy - H_GATE + 3, span_top + gy + gh, "building-wall")


def _paint_pixel_courtyard_tree(surface, cx, cy, r, rng):
    """Hand-crafted layered pixel-cluster courtyard tree matching the campus vegetation style."""
    pygame.draw.circle(surface, "#3c4b39", (cx + 2, cy + 3), r)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r and (d2 < (r - 1) * (r - 1) or (dx + dy) % 2 == 0):
                px, py = cx + dx, cy + dy
                if 0 <= px < surface.get_width() and 0 <= py < surface.get_height():
                    if dx + dy < -r * 0.45:
                        col = LAWN_LIGHT
                    elif dx + dy > r * 0.45:
                        col = LAWN_DARK
                    else:
                        col = rng.choice((LAWN_MID, LAWN_MID, LAWN_LIGHT, LAWN_DARK))
                    surface.set_at((px, py), pygame.Color(col))


def _paint_courtyard_landscape(hole, width, depth, pt_uv, rng, emit_fn):
    """Landscaped central courtyard floor inside H0..H6 (real_2_06.jpg & real_1_02.jpg)."""
    hole_surf = pygame.Surface((width, depth), pygame.SRCALPHA)
    pygame.draw.polygon(hole_surf, (255, 255, 255, 255), [(round(p.x), round(p.y)) for p in hole])
    hole_mask = pygame.mask.from_surface(hole_surf)
    if not hole_mask.count():
        return

    court = pygame.Surface((width, depth), pygame.SRCALPHA)
    court.fill(PLAZA_MID)
    for u in range(88, 255, 7):
        col = PLAZA_DARK if (u // 7) % 3 == 0 else PLAZA_LIGHT if (u // 7) % 3 == 1 else PLAZA_MID
        pygame.draw.line(court, col, pt_uv(u, 110), pt_uv(u, 236), 3)
    for v in range(114, 236, 12):
        pygame.draw.line(court, "#626b70", pt_uv(88, v), pt_uv(255, v), 1)

    def uv_box(u0, v0, u1, v1, fill, border=None, border_w=2):
        poly = [pt_uv(u0, v0), pt_uv(u1, v0), pt_uv(u1, v1), pt_uv(u0, v1)]
        pygame.draw.polygon(court, fill, poly)
        if border:
            pygame.draw.polygon(court, border, poly, border_w)

    # Warm cedar timber deck platforms (real_2_06.jpg & real_1_02.jpg!).
    for u0, v0, u1, v1 in ((108, 134, 140, 158), (206, 128, 232, 152)):
        uv_box(u0 + 2, v0 + 2, u1 + 2, v1 + 2, "#464d52")
        uv_box(u0, v0, u1, v1, WOOD_DECK, WOOD_DARK, 1)
        for pv in range(v0 + 3, v1 - 1, 3):
            pygame.draw.line(court, WOOD_LIGHT, pt_uv(u0 + 1, pv), pt_uv(u1 - 1, pv), 1)

    # Asymmetric geometric white-bordered raised green lawn planters (real_2_06.jpg!).
    planters = (
        (146, 128, 198, 160),
        (108, 164, 154, 198),
        (160, 166, 206, 196),
        (212, 158, 238, 194),
    )
    for u0, v0, u1, v1 in planters:
        uv_box(u0 + 2, v0 + 2, u1 + 2, v1 + 2, "#485056")
        uv_box(u0, v0, u1, v1, "#e6e9e8")
        uv_box(u0 + 3, v0 + 3, u1 - 3, v1 - 3, LAWN_MID)
        for _ in range((u1 - u0) * (v1 - v0) // 16):
            gx, gy = pt_uv(rng.uniform(u0 + 4, u1 - 4), rng.uniform(v0 + 4, v1 - 4))
            if 0 <= gx < width and 0 <= gy < depth:
                court.fill(rng.choice((LAWN_DARK, LAWN_LIGHT)), (gx, gy, 2, 1))

    # Small pixel-cluster courtyard trees nestled inside the white planters!
    for tu, tv, r in ((172, 144, 6), (130, 178, 5), (186, 178, 5), (224, 176, 4)):
        tx, ty = pt_uv(tu, tv, 4)
        _paint_pixel_courtyard_tree(court, tx, ty, r, rng)

    # Ambient cast shadow along the tall top-left courtyard walls.
    pygame.draw.polygon(court, "#4a5358", [
        pt_uv(88, 114), pt_uv(245, 114), pt_uv(245, 128), pt_uv(104, 128), pt_uv(104, 232), pt_uv(88, 232),
    ])

    court.blit(hole_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
               (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    box = court.get_bounding_rect()
    for gy in range(box.top, box.bottom, 4):
        gh = min(4, box.bottom - gy)
        strip = court.subsurface((box.left, gy, box.w, gh))
        emit_fn(strip, box.left, gy, gy + gh, "building-roof")


def _bottom_edge_columns(sub_mask):
    """Find every lower-boundary pixel (x, bottom_y) of `sub_mask`, grouped into contiguous curves."""
    w, h = sub_mask.get_size()
    curves = []
    for x in range(w):
        edges = [
            y + 1
            for y in range(h - 1, -1, -1)
            if sub_mask.get_at((x, y)) and (y + 1 >= h or not sub_mask.get_at((x, y + 1)))
        ]
        for b in edges:
            best = None
            best_dy = 7
            for curve in curves:
                if curve[-1][0] == x - 1:
                    dy = abs(curve[-1][1] - b)
                    if dy < best_dy:
                        best_dy = dy
                        best = curve
            if best is not None:
                best.append((x, b))
            else:
                curves.append([(x, b)])
    return curves


def _emit_sheared_wall_runs(sub_mask, wall_height, column_painter, emit_fn, *, slice_w=5):
    """Emit crisp column-sheared facade strips following every diagonal lower boundary of `sub_mask`."""
    for curve in _bottom_edge_columns(sub_mask):
        n = len(curve)
        for i in range(0, n, slice_w):
            chunk = curve[i:i + slice_w]
            x0 = chunk[0][0]
            cw = len(chunk)
            top = min(b for _, b in chunk) - wall_height
            bot = max(b for _, b in chunk)
            panel = pygame.Surface((cw, bot - top), pygame.SRCALPHA)
            for j, (x, b) in enumerate(chunk):
                tex, src_x = column_painter(x, b)
                sx = max(0, min(tex.get_width() - 1, src_x))
                panel.blit(tex, (j, b - top - wall_height), (sx, 0, 1, wall_height))
            foot_y = chunk[cw // 2][1]
            emit_fn(panel, x0, top, foot_y, "building-wall")


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


def education_props(shape, rings, mask):
    """Render NTHU College of Education Building (竹師教育學院大樓) within its exact SVG footprint."""
    outer, hole = _normalize_rings(rings)
    if outer is None:
        return []
    width, depth = mask.get_size()
    if not (406 <= width <= 418 and 492 <= depth <= 504):
        return []

    rng = Random(seed_for(shape.id))
    _, s_dir, e_dir, pt_uv, to_uv = _basis(outer)
    (
        east_8f_mask,
        north_8f_mask,
        north_5f_mask,
        south_wing_mask,
        sw_tower_mask,
        auditorium_mask,
        nw_pillar_mask,
        gate_plaza_mask,
    ) = _partition_masks(mask, outer, hole, pt_uv)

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

    # --- 0. Landscaped Central Courtyard Floor (H0..H6, z = 0) ---
    _paint_courtyard_landscape(hole, width, depth, pt_uv, rng, emit)

    # --- 1. 8F East Wing (O1 -> O2 up to v = 290, with SE signboard & 5F-7F egg-crate) ---
    east_slope = (outer[2].y - outer[1].y) / max(1.0, outer[2].x - outer[1].x)
    east_span_x = max(140, round(pt_uv(0, 292)[0]) + 4)
    east_tex = _paint_east_8f_facade(east_span_x, east_slope, rng)
    east_return_tex = _paint_north_8f_upper_facade(64, rng)

    def east_column(x, bottom):
        u, v = to_uv(x, bottom)
        if u > 24 and v > 275:
            return east_return_tex, round(u - 24) % 64
        return east_tex, x

    _emit_sheared_wall_runs(east_8f_mask, H_8F, east_column, emit, slice_w=4)

    # --- 2. 8F Inner North Solar-Panel Bar (6F-8F punched-window concrete bar above 5F wing) ---
    north8_tex = _paint_north_8f_upper_facade(150, rng)

    def north8_column(x, bottom):
        u, _ = to_uv(x, bottom)
        return north8_tex, round(max(0.0, u - 88))

    _emit_sheared_wall_runs(north_8f_mask, H_8F, north8_column, emit, slice_w=5)

    roof_8f, pad_8f = _paint_east_north_8f_roof(east_8f_mask, north_8f_mask, pt_uv, rng)
    _emit_roof_strips(roof_8f, pad_8f, H_8F, depth, width, emit)

    # --- 3. 5F Outer Stepped North Wing (white concrete frame & mint-green louvers) ---
    ne_x = round(outer[2].x)
    north5_east_tex = _paint_north_5f_facade(56, rng, is_east_return=True)
    north5_main_tex = _paint_north_5f_facade(190, rng, is_east_return=False)
    vest_tex = _paint_stair_vestibule_facade(32, rng)

    def north5_column(x, bottom):
        u, v = to_uv(x, bottom)
        if x < ne_x:
            return north5_east_tex, max(0, round(v - 288))
        if 100 <= u <= 129 and v >= 339:
            return vest_tex, max(0, round(u - 100))
        return north5_main_tex, max(0, round(u))

    _emit_sheared_wall_runs(north_5f_mask, H_NORTH_LOW, north5_column, emit, slice_w=4)
    north5_roof, north5_pad = _paint_north_5f_roof(north_5f_mask, pt_uv, rng)
    _emit_roof_strips(north5_roof, north5_pad, H_NORTH_LOW, depth, width, emit)

    # --- 4. South Wing (6F Courtyard Gallery with mint/peach spandrels & 3 cantilevered boxes) ---
    h6_x = round(hole[6].x)
    south_court_w = max(120, round(hole[0].x) - h6_x + 12)
    south_court_tex = _paint_courtyard_south_facade(south_court_w, rng)

    def south_column(x, bottom):
        del bottom
        return south_court_tex, max(0, x - h6_x)

    _emit_sheared_wall_runs(south_wing_mask, H_SOUTH, south_column, emit, slice_w=4)
    south_roof, south_pad = _paint_south_wing_roof(south_wing_mask, pt_uv, rng)
    _emit_roof_strips(south_roof, south_pad, H_SOUTH, depth, width, emit)

    # --- 5. SW 7F Terracotta Brick Entrance Tower ---
    tower_front_tex = _paint_sw_brick_tower_facade(92, rng, with_entry=True)
    tower_court_tex = _paint_sw_brick_tower_facade(72, rng, with_entry=False)

    def tower_column(x, bottom):
        u, v = to_uv(x, bottom)
        # Courtyard-facing corner (u < 276) uses clean brick gallery without vehicular garage.
        if u < 276:
            return tower_court_tex, max(0, round(v - 108))
        if v < 118 and u >= 332:
            return tower_front_tex, max(0, round(u - 300))
        return tower_front_tex, max(0, round(u - 268))

    _emit_sheared_wall_runs(sw_tower_mask, H_TOWER, tower_column, emit, slice_w=4)
    tower_roof, tower_pad = _paint_sw_tower_roof(sw_tower_mask, pt_uv, rng)
    _emit_roof_strips(tower_roof, tower_pad, H_TOWER, depth, width, emit)

    # --- 6. 2.5F Terracotta Brick Auditorium Pavilion ---
    aud_front_tex = _paint_auditorium_facade(78, rng, courtyard_side=False)
    aud_court_tex = _paint_auditorium_facade(60, rng, courtyard_side=True)

    def aud_column(x, bottom):
        u, v = to_uv(x, bottom)
        if v < 215 and u < 268:
            return aud_court_tex, max(0, round(v - 155))
        return aud_front_tex, max(0, round(u - 262))

    _emit_sheared_wall_runs(auditorium_mask, H_AUD, aud_column, emit, slice_w=4)
    aud_roof, aud_pad = _paint_auditorium_roof(auditorium_mask, pt_uv)
    _emit_roof_strips(aud_roof, aud_pad, H_AUD, depth, width, emit)

    # --- 7. Ground-Level Granite Entry Plaza Beneath Hongdao Gate ---
    plaza_wall = pygame.Surface((4, H_PLAZA), pygame.SRCALPHA)
    plaza_wall.fill(PLAZA_DARK)
    _emit_sheared_wall_runs(gate_plaza_mask, H_PLAZA, lambda x, b: (plaza_wall, x % 4), emit, slice_w=6)
    plaza_roof, plaza_pad = _paint_gate_plaza(gate_plaza_mask, pt_uv, rng)
    _emit_roof_strips(plaza_roof, plaza_pad, H_PLAZA, depth, width, emit)

    # --- 8. NW Folded Crimson Pillar of「弘道之門」---
    pillar_x0 = round(min(outer[8].x, outer[10].x)) - 14
    pillar_w = max(24, round(outer[7].x) - pillar_x0 + 1)
    pillar_tex = _paint_nw_crimson_pillar(pillar_w, rng)

    def pillar_column(x, bottom):
        del bottom
        return pillar_tex, max(0, x - pillar_x0)

    _emit_sheared_wall_runs(nw_pillar_mask, H_GATE, pillar_column, emit, slice_w=4)
    pillar_cap, pillar_pad = _paint_nw_pillar_cap(nw_pillar_mask)
    _emit_roof_strips(pillar_cap, pillar_pad, H_GATE, depth, width, emit)

    # --- 9. Floating Crimson「弘道之門」(Hongdao Gate) Overhead Sky-Beam & X-Truss ---
    _paint_hongdao_gate_beam(width, depth, emit)

    # --- 10. Front-to-back single-layer occlusion cull ---
    headroom = MAX_H + 24
    covered = pygame.Mask((width + 24, depth + headroom + 24))
    ordered = sorted(
        enumerate(props),
        key=lambda item: (item[1].depth, 1 if item[1].kind == "building-roof" else 0, item[0]),
    )
    kept = []
    for _, prop in reversed(ordered):
        ox = prop.rect.x - round(origin.x) + 12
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
