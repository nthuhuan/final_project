"""國立清華大學台積館：科技管理學院 (TSMC Building, 2008, Kris Yao | ARTECH / 姚仁喜).

Exterior & aerial references:
- Wikimedia Commons: File:College_of_Technology_Management,_NTHU_清大科技管理學院_-_panoramio.jpg
- Wikimedia Commons: File:NTHU_South_Campus_three_buildings_and_green_space.jpg
- Wikimedia Commons: File:NTHU_buses_in_front_of_TSMC_Building_2020-12-16.jpg
- Wikimedia Commons: File:NTHU_TSMC_building_and_Shuttle_Bus_2020-03-19.jpg
- Wikimedia Commons: File:國立清華大學台積館.jpg (Black-metal "台積館" portal signboard)
- Wikimedia Commons: File:國立清華大學台積館旁門口.jpg (SE portal & public art)
- Wikimedia Commons: File:NTHU_TSMC_Building_smoking_area_2022-10-17.jpg & 2023-03-06.jpg
- Esri World Imagery z19 aerial view (9F white roof + central skylight atrium; 7F wing roof)

Key architectural features rendered in native campus art pixels:
- Two-volume composition matching the real South Campus landmark:
  1. Tall 9-storey square main portal block (MAIN_H = 99 px) facing the South Campus
     Great Lawn with warm terracotta red-brown brick cladding banded at every floor slab
     by crisp pale-grey concrete stringcourses.
  2. Monumental 7.5-storey L-corner open portal void framing a freestanding massive brick
     corner pillar (with small silver decorative spheres), bridged at 9F by a heavy brick
     attic lintel pierced with 11 + 4 narrow vertical slit windows.
  3. Suspended public art installation 《媒嫁科技》 (by 蔡政維) spanning the hollow portal:
     sinuous silvery-white curving tubular ribbons carrying the iconic bright blue triangle
     and red cube, floating above the top-down receding stone entrance plaza floor and the
     counter-sheared black-metal 「台積館」 signboard.
  4. Recessed mid-left main entrance bay (2F glass balustrade over tall shadowed 1F entry),
     solid central brick spine, vertical stack of 6 projecting precast grey concrete
     balconies (3F–8F), and stacked wide dark-framed 2-pane windows.
  5. Foreshortened slanted SE South-Gate facade along the left road edge with continuous
     projected concrete floor bands, the second open portal face, and stacked side balconies.
  6. Stepped-down 7-storey right office/classroom wing (WING_H = 78 px) with 6 continuous
     horizontal ribbon-window bands between thick projecting warm-brick sunshade slabs,
     a recessed 1F concrete pilotis colonnade, and a light silver rooftop safety guardrail.
  7. Authentic satellite-matched rooftops: bright off-white 9F membrane roof centered on
     the large pitched translucent glass atrium skylight, grey SW equipment strip, louver
     bulkheads and lightning mast; 7F wing roof split between a shaded inner HVAC deck
     (4 grey units + cast shadow from the taller 9F tower) and an outer warm terracotta-
     tiled deck with 4 square framed skylight/vent curbs.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


STOREY = 10
MAIN_H = 99   # 9-storey main portal block (6px attic crown + 9px 9F + 7*10px 8F..2F + 14px 1F).
WING_H = 78   # 7-storey right wing (5px fascia + 6*10px ribbon floors + 13px 1F colonnade).
RAIL_RISE = 5
MAX_H = MAIN_H + 16

# Harmonized 2008 Kris Yao warm terracotta red-brown brick & crisp concrete band palette.
BRICK = "#a85e46"
BRICK_LIGHT = "#c0765a"
BRICK_DARK = "#894937"
BRICK_SHADE = "#6b392c"
BRICK_DEEP = "#4c2821"

BAND_LIGHT = "#e4e0d7"
BAND_MID = "#c4c0b6"
BAND_SHADE = "#949088"

BALCONY_TOP = "#dcdad1"
BALCONY_FACE = "#a8a7a1"
BALCONY_DARK = "#83837e"
BALCONY_UNDER = "#4f4a48"

CONCRETE = "#c9c6bc"
CONCRETE_LIGHT = "#e6e3da"
CONCRETE_DARK = "#88867f"
COLUMN_FACE = "#bbb9b1"
COLUMN_SHADE = "#7f7f7a"

VOID = "#211d1f"
SOFFIT = "#342624"
FRAME = "#262c31"
MULLION = "#394249"

GLASS_A = "#445c67"
GLASS_B = "#587480"
GLASS_C = "#6c8c97"
GLASS_GLINT = "#aac7ca"
GLASS_WARM = "#9c8c69"

# Portal recessed stone plaza floor & public art 《媒嫁科技》 palette.
# Matches the campus stone pavement outside so the hollow cavity immediately
# reads as a flat horizontal ground plane in top-down oblique perspective.
PLAZA_SUN = "#b7b5ac"
PLAZA_SUN_GROUT = "#9e9c94"
PLAZA_MID = "#93928c"
PLAZA_MID_GROUT = "#7b7a76"
PLAZA_SHADE = "#6b6d70"
PLAZA_DEEP = "#474a50"
PLAZA_SPILL = "#a8a7a0"

SCULP_HI = "#f4f7f9"
SCULP_MID = "#cfd5da"
SCULP_SHADE = "#727b84"
SCULP_BLUE = "#3d82da"
SCULP_BLUE_HI = "#6cb0fa"
SCULP_BLUE_DARK = "#245294"
SCULP_RED = "#cf3b38"
SCULP_RED_HI = "#eb625a"
SCULP_RED_DARK = "#8c2222"

SIGN_BG = "#23272b"
SIGN_RIM = "#4c535b"
SIGN_TEXT = "#f3f0e9"

# 9F off-white roof membrane & central skylight atrium palette (from aerial z19).
ROOF_WHITE = "#dbd8cf"
ROOF_LIGHT = "#e6e3da"
ROOF_SEAM = "#c8c5bc"
ROOF_WEATH = "#b8b4aa"
ROOF_GREY = "#a3a59f"
ROOF_GREY_DARK = "#7d807c"

SKYLIGHT_CURB = "#636a6e"
SKYLIGHT_GLASS = "#7c9597"
SKYLIGHT_LIGHT = "#97b0b1"
SKYLIGHT_RIB = "#4c5f64"
SKYLIGHT_GLINT = "#c2d6d3"

MECH_TOP = "#b5b7b0"
MECH_WALL = "#7a7d7a"
MECH_DARK = "#4d5256"

# 7F wing roof palette: inner shaded grey-brown HVAC deck + outer terracotta tiled deck.
WING_INNER = "#8f857c"
WING_INNER_SEAM = "#7c736b"
WING_SHADOW = "#665e58"
WING_TERRA = "#cf9272"
WING_TERRA_LIGHT = "#e0a585"
WING_TERRA_DARK = "#b17557"
WING_TERRA_SEAM = "#bc8163"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _normalize_ring(rings):
    """Canonicalize the 8-vertex TSMC Building ring independent of winding/start."""
    if len(rings) != 1 or len(rings[0]) != 8:
        return None
    ring = list(rings[0])
    # Screen coords (+x right, +y down): positive signed area means clockwise
    # (v0 -> v1 -> v2 -> v3 -> v4 -> v5 -> v6 -> v7).
    if sum(a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
        ring.reverse()
    start = min(range(len(ring)), key=lambda i: (round(ring[i].x, 2), round(ring[i].y, 2)))
    ring = ring[start:] + ring[:start]

    expected = (
        (0.0, 17.0),     # v0: Back-left of 9F block (South-Gate road)
        (237.0, 1.5),    # v1: Back-right of 9F block (inner courtyard)
        (248.0, 153.5),  # v2: Back L-notch joining 7F wing
        (435.0, 134.0),  # v3: Back-right tip of 7F wing
        (440.0, 199.5),  # v4: Front-right tip of 7F wing
        (255.0, 213.0),  # v5: Front L-notch joining 7F wing
        (256.5, 240.0),  # v6: Front-right corner of 9F block
        (16.0, 256.5),   # v7: Front-left corner pier of 9F block
    )
    for pt, target in zip(ring, expected):
        if pt.distance_to(target) > 4.0:
            return None
    return ring


def _smooth_poly_masks(size, ring):
    """Build crisp 1px-stepped native polygon masks for the 9F block & 7F wing."""
    w, h = size
    main_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(
        main_surf,
        (255, 255, 255, 255),
        [(round(ring[i].x), round(ring[i].y)) for i in (0, 1, 2, 5, 6, 7)],
    )
    main_poly = pygame.mask.from_surface(main_surf)

    wing_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(
        wing_surf,
        (255, 255, 255, 255),
        [(round(ring[i].x), round(ring[i].y)) for i in (2, 3, 4, 5)],
    )
    wing_poly = pygame.mask.from_surface(wing_surf)
    wing_poly.erase(main_poly, (0, 0))
    return main_poly, wing_poly


def _brick_texture(surface, rect, tone, rng, *, base=BRICK, light=BRICK_LIGHT, dark=BRICK_DARK):
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    surface.fill(_tone(base, tone), rect)
    course = _tone(base, tone * 0.93)
    for y in range(y0 + 1, y0 + h, 2):
        surface.fill(course, (x0, y, w, 1))
    l_col = _tone(light, tone)
    d_col = _tone(dark, tone)
    for _ in range(max(1, w * h // 11)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((l_col, d_col)), (rx, ry, min(2, x0 + w - rx), 1))


def _paint_concrete_bands(surface, x0, w, ys, tone=1.0):
    """Crisp thin pale-grey concrete stringcourses dividing each brick storey."""
    if w <= 0:
        return
    hi = _tone(BAND_LIGHT, tone)
    sh = _tone(BRICK_SHADE, tone)
    h = surface.get_height()
    for y in ys:
        if 0 <= y < h:
            surface.fill(hi, (x0, y, w, 1))
        if 0 <= y + 1 < h:
            surface.fill(sh, (x0, y + 1, w, 1))


def _slit_window(surface, x, y, w, h, tone=1.0):
    """Tall narrow vertical 9F attic slit window with dark aluminum frame."""
    surface.fill(_tone(FRAME, tone), (x, y, w, h))
    if w >= 3 and h >= 4:
        surface.fill(_tone(GLASS_A, tone), (x + 1, y + 1, w - 2, h - 2))
        surface.fill(_tone(GLASS_GLINT, tone), (x + 1, y + 1, w - 2, 1))
        if h >= 6:
            surface.fill(_tone(FRAME, tone), (x + 1, y + h // 2, w - 2, 1))
            surface.fill(_tone(GLASS_B, tone), (x + 1, y + h // 2 + 1, w - 2, max(1, h - h // 2 - 2)))


def _wide_window(surface, x, y, w, h, tone, rng, *, warm=False):
    """Dark-framed multi-pane wide rectangular window."""
    if w < 4 or h < 4:
        return
    surface.fill(_tone(BRICK_SHADE, tone), (x - 1, y - 1, w + 2, 1))
    surface.fill(_tone(FRAME, tone), (x, y, w, h))
    inner_w, inner_h = w - 2, h - 2
    glass_col = GLASS_WARM if warm else rng.choice((GLASS_A, GLASS_B, GLASS_C))
    surface.fill(_tone(glass_col, tone), (x + 1, y + 1, inner_w, inner_h))
    surface.fill(_tone(GLASS_GLINT, tone), (x + 1, y + 1, inner_w, 1))
    if inner_h >= 4:
        surface.fill(_tone(FRAME, tone), (x + 1, y + 2, inner_w, 1))
    if inner_w >= 8:
        mid = x + w // 2
        surface.fill(_tone(FRAME, tone), (mid, y + 1, 1, inner_h))
        if inner_w >= 14:
            surface.fill(_tone(MULLION, tone), (x + w // 4, y + 1, 1, inner_h))
            surface.fill(_tone(MULLION, tone), (x + (3 * w) // 4, y + 1, 1, inner_h))
    surface.fill(_tone(BAND_MID, tone), (x, y + h, w, 1))


# Crisp 7-pixel-tall pixel calligraphy for 「台積館」 on the black-metal signboard.
_SIGN_GLYPHS = (
    # 台 (6x7)
    (
        "001000",
        "010100",
        "100010",
        "111111",
        "011110",
        "010010",
        "011110",
    ),
    # 積 (7x7)
    (
        "0101111",
        "1110010",
        "0101111",
        "1110101",
        "0100111",
        "0100101",
        "0101001",
    ),
    # 館 (7x7)
    (
        "0100010",
        "1011111",
        "1111001",
        "1011111",
        "1111000",
        "1001111",
        "1111001",
    ),
)


def _paint_public_art(wall, x0, x1, y_top, shear_at):
    """Render 《媒嫁科技》 counter-sheared so waves stay silky-smooth on the sloped wall."""
    span = x1 - x0

    def pt_cs(x, y):
        return x, round(y + shear_at(x))

    def wave_curve(y_base, amp, phase, slope, color):
        pts = []
        for i in range(span + 1):
            t = i / max(1, span)
            x = x0 + i
            y = y_base + slope * t + amp * math.sin(t * math.tau * 1.15 + phase)
            pts.append(pt_cs(x, y))
        sh_pts = [(px, py + 1) for px, py in pts]
        pygame.draw.lines(wall, SCULP_SHADE, False, sh_pts, 1)
        pygame.draw.lines(wall, color, False, pts, 1)

    # Background darker curving steel tendrils lower in the sky gap.
    for dy, ph in ((26, 0.4), (30, 1.3)):
        pts = []
        for i in range(0, min(26, span)):
            t = i / 25.0
            x = x0 + 3 + i
            y = y_top + dy + 6.0 * t + 2.5 * math.sin(t * math.pi * 2.2 + ph)
            pts.append(pt_cs(x, y))
        if len(pts) >= 2:
            pygame.draw.lines(wall, "#393e44", False, pts, 1)

    # Upper pair of sinuous silvery-white ribbons sweeping across the open portal.
    wave_curve(y_top + 6, 3.0, 0.3, -1.0, SCULP_MID)
    wave_curve(y_top + 10, 2.8, 2.5, -1.5, SCULP_HI)

    # Mid-lower pair of sweeping ribbons carrying the blue triangle.
    wave_curve(y_top + 18, 2.5, 0.6, 5.5, SCULP_MID)
    wave_curve(y_top + 21, 2.2, 1.1, 5.0, SCULP_HI)

    # Iconic bright RED cube suspended on the upper-middle rear ribbon.
    rx, ry = x0 + 16, round(y_top + 11 + shear_at(x0 + 18))
    wall.fill(SCULP_RED_DARK, (rx, ry + 1, 5, 5))
    wall.fill(SCULP_RED, (rx, ry, 4, 4))
    wall.fill(SCULP_RED_HI, (rx, ry, 3, 1))
    wall.set_at((rx, ry + 1), pygame.Color(SCULP_RED_HI))

    # Iconic bright BLUE triangle suspended prominently on the front lower ribbon.
    bx, by = x0 + 27, round(y_top + 20 + shear_at(x0 + 27))
    tri_shadow = [(bx - 4, by + 3), (bx + 4, by + 5), (bx + 1, by - 3)]
    tri_main = [(bx - 4, by + 2), (bx + 3, by + 4), (bx + 1, by - 4)]
    pygame.draw.polygon(wall, SCULP_BLUE_DARK, tri_shadow)
    pygame.draw.polygon(wall, SCULP_BLUE, tri_main)
    pygame.draw.line(wall, SCULP_BLUE_HI, (bx - 3, by + 1), (bx + 1, by - 3), 1)


def _paint_main_front(width, ground_ys, rng):
    """Paint the 9-storey South Campus Great Lawn front elevation (v7 -> v6)."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, MAIN_H), 1.0, rng)

    # Top parapet coping & ground granite plinth.
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(CONCRETE, (0, 1, width, 1))
    wall.fill(BRICK_SHADE, (0, 2, width, 1))
    wall.fill("#564844", (0, MAIN_H - 2, width, 1))
    wall.fill("#3c3331", (0, MAIN_H - 1, width, 1))

    # Crisp pale concrete floor stringcourses: 9F header (y=6) + 9F sill (y=15) + 8F..1F every 10 px.
    floor_ys = (6, 15, 25, 35, 45, 55, 65, 75, 85)
    _paint_concrete_bands(wall, 0, width, floor_ys, 1.0)

    # Subtle vertical rain weathering along top attic frieze.
    for wx in (22, 62, 128, 146, 208):
        if wx < width - 2:
            for wy in range(3, 15, 2):
                wall.fill(_tone(BRICK_DARK, 0.90), (wx, wy, 2, 1))

    # --- 1. Top 9F Attic Storey: 11 vertical slit windows (left) + 4 (right) ---
    # Generous brick crown above (y = 2..5) + narrow vertical slit windows (y = 7..14).
    for i in range(11):
        wx = 17 + i * 10
        _slit_window(wall, wx, 7, 4, 7, 1.0)
    for wx in (155, 166, 177, 188):
        _slit_window(wall, wx, 7, 4, 7, 1.0)

    # --- 2. Freestanding Massive Corner Brick Pillar (x = 0..27) ---
    wall.fill(BRICK_LIGHT, (0, 2, 1, MAIN_H - 4))
    wall.fill(BRICK_SHADE, (27, 15, 1, MAIN_H - 17))
    # Decorative silver-white architectural spheres mounted on the upper brick pier.
    for sx, sy in ((11, 21), (20, 32), (10, 42)):
        wall.fill(BRICK_SHADE, (sx, sy + 1, 2, 2))
        wall.fill("#ecefe8", (sx, sy, 2, 1))
        wall.set_at((sx, sy + 1), pygame.Color("#c8ccc8"))
    # Ground-floor dark utility recess & blue-white accessibility sign near base.
    wall.fill(VOID, (3, 87, 5, 9))
    wall.fill("#3c6da8", (14, 91, 3, 3))
    wall.set_at((15, 92), pygame.Color("#f0f2f4"))

    # --- 3. Monumental 7.5-Storey Open Portal Void (x = 28..89, y = 16..98) ---
    # From our top-down oblique camera, looking through the hollow L-corner portal
    # reveals the flat paved stone entrance floor seamlessly continuing from the
    # outside sidewalk into the deep overhang shadow, with crisp square paving tiles,
    # diagonal pillar cast shadow, subtle side-light spill from the open SE mouth,
    # and clean ambient-occlusion seams where the vertical brick walls meet the floor.
    px0, px1 = 28, 90
    py0, py1 = 16, MAIN_H - 1
    pw, ph = px1 - px0, py1 - py0

    # Deep dark shaded portal soffit immediately beneath the 9F attic lintel.
    wall.fill(SOFFIT, (px0, py0, pw, 5))
    wall.fill("#1d1616", (px0, py0, pw, 2))

    # Flat paved plaza floor receding straight back into the L-corner hollow cavity
    # (x = 28..52, y = 20..98), seamlessly matching the cool-warm campus stone outside.
    gap_x0, gap_x1 = 28, 52
    deep_c = pygame.Color(PLAZA_DEEP)
    shade_c = pygame.Color(PLAZA_SHADE)
    mid_c = pygame.Color(PLAZA_MID)
    sun_c = pygame.Color(PLAZA_SUN)
    spill_c = pygame.Color(PLAZA_SPILL)

    for y in range(py0 + 4, MAIN_H):
        t = (y - (py0 + 4)) / max(1, (MAIN_H - 1) - (py0 + 4))
        if t < 0.30:
            u = t / 0.30
            base_rgb = tuple(round(deep_c[c] * (1 - u) + shade_c[c] * u) for c in range(3))
        elif t < 0.78:
            u = (t - 0.30) / 0.48
            base_rgb = tuple(round(shade_c[c] * (1 - u) + mid_c[c] * u) for c in range(3))
        else:
            u = (t - 0.78) / 0.22
            base_rgb = tuple(round(mid_c[c] * (1 - u) + sun_c[c] * u) for c in range(3))

        is_tile_y = ((y - 20) % 6 == 0)
        for x in range(gap_x0, gap_x1):
            dx = x - gap_x0
            # Soft ambient bounce-light spilling onto the recessed floor from the open SE road mouth.
            in_spill = (30 <= y <= 66) and dx < (17 - abs(y - 48) * 0.45)
            # Smooth continuous diagonal shadow cast by the freestanding left pillar onto the lower-left floor.
            pillar_shadow_w = max(0.0, 10.0 - (y - 68) * 0.28) if y >= 68 else 0.0
            in_pillar_shadow = dx < pillar_shadow_w
            in_wall_ao = (dx >= (gap_x1 - gap_x0) - 2) or (dx == 0 and y >= 68)

            col = base_rgb
            if in_spill and not in_pillar_shadow:
                col = tuple(round(base_rgb[c] * 0.52 + spill_c[c] * 0.48) for c in range(3))
            if in_pillar_shadow:
                # Soft feathered shadow edge on outermost 2 pixels so no harsh notch appears.
                penumbra = 0.88 if dx >= pillar_shadow_w - 2 else 0.78
                col = tuple(max(0, round(c * penumbra)) for c in col)
            if in_wall_ao:
                factor = 0.76 if dx in (0, (gap_x1 - gap_x0) - 1) else 0.88
                col = tuple(max(0, round(c * factor)) for c in col)

            # Square stone plaza tile seams (6x6 grid) & subtle stone speckle matching campus pavement.
            if is_tile_y or (dx % 6 == 0):
                col = tuple(max(0, round(c * 0.89)) for c in col)
            elif ((x * 5 + y * 7) % 13) == 0:
                col = tuple(min(255, round(c * 1.04)) for c in col)
            elif ((x * 3 + y * 11) % 17) == 0:
                col = tuple(max(0, round(c * 0.95)) for c in col)
            wall.set_at((x, y), col)

    # Clean recessed plaza step line (mid-court) and subtle front threshold joint.
    for sy, shade_col, hi_col in (
        (58, "#56595e", "#939597"),
        (90, "#8c8a83", "#c5c3ba"),
    ):
        wall.fill(shade_col, (gap_x0 + 1, sy, gap_x1 - gap_x0 - 2, 1))
        wall.fill(hi_col, (gap_x0 + 1, sy + 1, gap_x1 - gap_x0 - 2, 1))

    # Crisp 1px dark inner reveal along the right edge of the freestanding corner pillar (x = 28).
    wall.fill("#2b1b18", (28, py0 + 2, 1, MAIN_H - (py0 + 4)))

    # Interior recessed atrium brick wall & deep courtyard windows (x = 52..89).
    _brick_texture(wall, (52, py0 + 4, 38, ph - 8), 0.66, rng, base=BRICK_SHADE, light=BRICK_DARK, dark=BRICK_DEEP)
    _paint_concrete_bands(wall, 52, 38, (25, 35, 45, 55, 65, 75), 0.64)
    # Recessed inner structural brick column (x = 52..59) framing the right side of the plaza passage.
    _brick_texture(wall, (52, py0 + 4, 8, ph - 8), 0.76, rng)
    _paint_concrete_bands(wall, 52, 8, (25, 35, 45, 55, 65, 75, 85), 0.74)
    wall.fill("#261715", (52, py0 + 4, 1, ph - 10))
    wall.fill("#2c1916", (59, py0 + 4, 1, ph - 12))
    # Shaded interior courtyard windows behind the portal (x = 61..88, 7F..3F).
    for wy in (27, 37, 47, 57, 67):
        _wide_window(wall, 62, wy, 11, 6, 0.70, rng, warm=(wy == 57))
        _wide_window(wall, 75, wy, 12, 6, 0.70, rng)

    # Matching stone plaza floor apron & railings in front of the signboard (x = 52..89, y = 91..98).
    for y in range(91, MAIN_H):
        for x in range(52, 90):
            base_c = pygame.Color(PLAZA_SUN if y < MAIN_H - 1 else PLAZA_SUN_GROUT)
            if y == 91:
                col = tuple(max(0, round(c * 0.76)) for c in base_c[:3])  # Wall-base AO shadow
            elif y % 4 == 0 or (x - gap_x0) % 6 == 0:
                col = tuple(max(0, round(c * 0.89)) for c in base_c[:3])
            else:
                col = base_c[:3]
            wall.set_at((x, y), col)
    _brick_texture(wall, (52, 84, 37, 7), 0.90, rng)
    wall.fill("#b8bec2", (53, 89, 34, 1))
    wall.fill("#8e9498", (53, 91, 34, 1))
    for rx in range(53, 88, 6):
        wall.fill("#a8aeb2", (rx, 89, 1, 5))

    # Counter-shear helper so the portal signboard & 《媒嫁科技》 ribbons stay 100% level!
    ref_x = 70
    ref_y = ground_ys[min(ref_x, len(ground_ys) - 1)]

    def shear_at(x):
        return ref_y - ground_ys[max(0, min(len(ground_ys) - 1, x))]

    # Iconic charcoal-black metal signboard with upright counter-sheared 「台積館」 (front.jpg)!
    sb_x, sb_y, sb_w, sb_h = 51, 73, 38, 12
    for dx in range(-1, sb_w + 1):
        cx = sb_x + dx
        sy = sb_y + shear_at(cx)
        wall.fill("#16181a", (cx, sy + 1, 1, sb_h + 1))
    for dx in range(sb_w):
        cx = sb_x + dx
        sy = sb_y + shear_at(cx)
        wall.fill(SIGN_RIM, (cx, sy, 1, sb_h))
        if 0 < dx < sb_w - 1:
            wall.fill(SIGN_BG, (cx, sy + 1, 1, sb_h - 2))
        if dx == 26:
            wall.fill("#363b40", (cx, sy + 1, 1, sb_h - 2))
    # Crisp 7px white pixel glyphs for 「台 積 館」 (counter-sheared per column!).
    gx = sb_x + 2
    for glyph in _SIGN_GLYPHS:
        gw = len(glyph[0])
        for gy, row in enumerate(glyph):
            for dx, bit in enumerate(row):
                if bit == "1":
                    px = gx + dx
                    py = sb_y + 2 + gy + shear_at(px)
                    if 0 <= py < MAIN_H:
                        wall.set_at((px, py), pygame.Color(SIGN_TEXT))
        gx += gw + 1
    # Fine white calligraphy strokes for "科技管理學院" on right panel of plaque.
    for dx in range(28, 36, 2):
        px = sb_x + dx
        sy = sb_y + shear_at(px)
        wall.fill("#d6d4ce", (px, sy + 4, 1, 2))
    for dx in range(28, 36):
        px = sb_x + dx
        sy = sb_y + shear_at(px)
        wall.set_at((px, sy + 8), pygame.Color("#9aa0a4"))

    # Paint counter-sheared 《媒嫁科技》 suspended right across the upper portal void!
    _paint_public_art(wall, px0, px1 - 1, py0 + 3, shear_at)

    # --- 4. Tall Intermediate Brick Structural Pier (x = 90..97) ---
    _brick_texture(wall, (90, 15, 8, MAIN_H - 17), 0.98, rng)
    _paint_concrete_bands(wall, 90, 8, floor_ys[1:], 0.98)
    wall.fill(BRICK_LIGHT, (90, 16, 1, MAIN_H - 18))
    wall.fill(BRICK_SHADE, (97, 16, 1, MAIN_H - 18))

    # --- 5. Recessed Mid-Left Entrance Bay (x = 98..126) ---
    _brick_texture(wall, (98, 16, 29, MAIN_H - 18), 0.84, rng)
    _paint_concrete_bands(wall, 98, 29, floor_ys[1:], 0.85)
    wall.fill(SOFFIT, (98, 16, 29, 3))
    wall.fill("#45251e", (98, 16, 2, MAIN_H - 18))
    wall.fill("#45251e", (125, 16, 2, MAIN_H - 18))
    for fl, wy in enumerate((19, 27, 37, 47, 57, 67)):
        _wide_window(wall, 102, wy, 13, 6, 0.86, rng, warm=(fl == 0))
        _wide_window(wall, 117, wy, 7, 6, 0.86, rng)
    # 2F glazed mezzanine + pale-grey translucent balustrade above main 1F entrance!
    _wide_window(wall, 101, 76, 23, 7, 0.88, rng)
    wall.fill("#c5cbc9", (99, 81, 27, 3))
    wall.fill("#eef1ee", (99, 81, 27, 1))
    for rx in range(101, 126, 4):
        wall.fill("#8e9494", (rx, 81, 1, 3))
    # 1F tall deeply shadowed grand entrance passage & glazed lobby doors.
    wall.fill(VOID, (100, 85, 25, MAIN_H - 87))
    wall.fill("#151417", (100, 85, 25, 2))
    for dx in (104, 110, 116):
        wall.fill("#3c5560", (dx, 88, 4, 8))
        wall.fill("#74959c", (dx, 88, 4, 1))
    wall.fill(CONCRETE_LIGHT, (100, MAIN_H - 3, 25, 1))

    # --- 6. Solid Central Brick Spine (x = 127..152) ---
    wall.fill(BRICK_LIGHT, (127, 16, 1, MAIN_H - 18))

    # --- 7. Vertical Stack of 6 Projecting Grey Concrete Balconies (x = 153..175) ---
    bx0, bw = 154, 19
    for fl in range(6):
        fy = 15 + fl * STOREY  # 8F down to 3F (6 stacked balconies!)
        wall.fill(VOID, (bx0 + 1, fy + 1, bw - 2, 4))
        wall.fill("#354852", (bx0 + 3, fy + 2, 6, 3))
        wall.fill("#354852", (bx0 + 11, fy + 2, 5, 3))
        wall.fill(BALCONY_UNDER, (bx0 - 1, fy + 9, bw + 2, 1))
        wall.fill(BALCONY_FACE, (bx0, fy + 5, bw, 4))
        wall.fill(BALCONY_TOP, (bx0, fy + 5, bw, 1))
        wall.fill(BALCONY_DARK, (bx0 + bw - 2, fy + 6, 2, 3))
        wall.fill("#bcbcb5", (bx0, fy + 6, 1, 3))
    wall.fill(VOID, (bx0 + 1, 76, bw - 2, 8))
    wall.fill("#3b525c", (bx0 + 3, 77, bw - 6, 4))
    wall.fill(BALCONY_FACE, (bx0, 81, bw, 3))
    wall.fill(BALCONY_TOP, (bx0, 81, bw, 1))
    wall.fill(VOID, (bx0 + 2, 87, bw - 4, 10))
    wall.fill("#394d56", (bx0 + 4, 88, bw - 8, 7))

    # --- 8. Vertical Stack of Wide 2-Pane Windows (x = 176..200) ---
    for fl in range(7):  # 8F down to 2F
        wy = 17 + fl * STOREY
        _wide_window(wall, 177, wy, 21, 7, 1.0, rng, warm=(fl == 3))
    _wide_window(wall, 177, 87, 21, 8, 0.96, rng)

    # --- 9. Solid Right Corner Brick Pier (x = 201..width-1) ---
    wall.fill(BRICK_SHADE, (width - 2, 2, 2, MAIN_H - 4))
    wall.fill(BRICK_LIGHT, (width - 3, 2, 1, MAIN_H - 4))
    return wall


def _paint_main_left_side(ring, rng):
    """Paint the steeply foreshortened SE South-Gate facade along v0 -> v7.

    Rendered directly in oblique (x, y - z) screen projection so horizontal
    concrete stringcourses, the SE portal cutout & stacked side balconies form
    crisp continuous diagonal lines with zero broken dots or silhouette bleeds.
    """
    v0, v7 = ring[0], ring[7]
    w = math.ceil(max(v0.x, v7.x)) + 2
    h_ground = math.ceil(max(v0.y, v7.y)) + 8
    pad = MAIN_H + 8
    surf = pygame.Surface((w, h_ground + pad), pygame.SRCALPHA)

    def pt(t, z):
        p = v0 + (v7 - v0) * t
        return round(p.x), round(p.y - z) + pad

    def quad(color, t0, t1, z0, z1):
        pygame.draw.polygon(surf, color, (pt(t0, z0), pt(t1, z0), pt(t1, z1), pt(t0, z1)))

    # Extend slightly below z=0 to guarantee 100% coverage of any 1px coarse mask edge.
    side_brick = _tone(BRICK, 0.78)
    side_dark = _tone(BRICK_DARK, 0.78)
    side_light = _tone(BRICK_LIGHT, 0.78)
    side_band = _tone(BAND_LIGHT, 0.80)
    quad("#3e2d29", -0.02, 1.02, -5, 4)
    quad(side_brick, -0.02, 1.02, 2, MAIN_H)
    quad(_tone(CONCRETE, 0.82), -0.02, 1.02, MAIN_H - 2, MAIN_H)

    # Subtle brick pixel chips across the shaded side wall.
    for _ in range(180):
        t = rng.uniform(0.02, 0.98)
        z = rng.uniform(4, MAIN_H - 4)
        px, py = pt(t, z)
        if 0 <= px < w and 0 <= py < surf.get_height():
            surf.set_at((px, py), pygame.Color(rng.choice((side_dark, side_light))))

    # Continuous crisp diagonal concrete floor bands at every storey!
    for z in (14, 24, 34, 44, 54, 64, 74, 84, 93):
        pygame.draw.line(surf, side_band, pt(0.0, z), pt(1.0, z), 1)

    # 9F attic vertical slit windows along the SE facade.
    for i in range(10):
        t0 = 0.06 + i * 0.082
        quad(_tone(FRAME, 0.85), t0, t0 + 0.04, 85, 92)
        quad(_tone(GLASS_A, 0.85), t0 + 0.01, t0 + 0.03, 86, 91)

    # Left-of-portal stacked concrete balconies (near v0, t = 0.05..0.18, seen in shuttle_2020.jpg).
    for fl in range(6):
        z0 = 24 + fl * STOREY
        quad(VOID, 0.05, 0.17, z0 + 4, z0 + 9)
        quad(_tone(BALCONY_FACE, 0.82), 0.04, 0.18, z0, z0 + 4)
        pygame.draw.line(surf, _tone(BALCONY_TOP, 0.85), pt(0.04, z0 + 4), pt(0.18, z0 + 4), 1)

    # Second face of the monumental L-corner open portal void (t = 0.32..0.67, z = 0..84).
    quad("#2a1e1d", 0.32, 0.67, 0, 84)
    quad("#1a1516", 0.32, 0.67, 78, 84)
    for z0 in (18, 28, 38, 48, 58, 68):
        quad("#412722", 0.35, 0.64, z0, z0 + 8)
        quad("#2d3e47", 0.37, 0.61, z0 + 2, z0 + 6)
    # Silvery wavy ribbon & muted shaded red cube deep inside the SE portal opening.
    pygame.draw.line(surf, _tone(SCULP_MID, 0.84), pt(0.35, 65), pt(0.65, 60), 1)
    pygame.draw.line(surf, _tone(SCULP_HI, 0.86), pt(0.35, 56), pt(0.65, 51), 1)
    quad(_tone(SCULP_RED, 0.82), 0.46, 0.56, 61, 66)

    # Freestanding corner pier's SE ground-floor narrow dark vertical slits (t = 0.72..0.95).
    quad(VOID, 0.73, 0.82, 3, 21)
    quad(VOID, 0.88, 0.93, 3, 21)
    return surf, pad


def _paint_wing_front(width, rng):
    """Paint the 7-storey right wing front elevation (v5 -> v4): 6 ribbon floors + 1F colonnade."""
    wall = pygame.Surface((width, WING_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, WING_H), 0.98, rng)

    # Top parapet coping & warm brick top fascia.
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(BRICK_LIGHT, (0, 1, width, 1))
    wall.fill(BRICK, (0, 2, width, 2))
    wall.fill(BRICK_SHADE, (0, 4, width, 1))

    # 6 continuous horizontal ribbon-window storeys (7F down to 2F, y = 5..64).
    bay_w = 18
    for fl in range(6):
        fy = 5 + fl * STOREY
        # 1. Continuous ribbon window band (6 px tall).
        wall.fill(FRAME, (0, fy, width, 6))
        wall.fill("#1d2328", (0, fy, width, 1))
        for bx in range(0, width, bay_w):
            bw = min(bay_w, width - bx)
            if bx > 0:
                wall.fill("#8c8f8e", (bx, fy + 1, 2, 5))
                wall.fill("#aeb1af", (bx, fy + 1, 1, 5))
            gx0 = bx + (2 if bx > 0 else 1)
            gx1 = bx + bw - 1
            if gx1 > gx0:
                warm = (fl == 2 and bx in (0, 18)) or (fl == 0 and bx == 108) or (fl == 2 and bx >= width - 22)
                pane_col = GLASS_WARM if warm else rng.choice((GLASS_A, GLASS_B, GLASS_C))
                wall.fill(pane_col, (gx0, fy + 1, gx1 - gx0, 4))
                wall.fill(GLASS_GLINT, (gx0, fy + 1, gx1 - gx0, 1))
                for mx in range(gx0 + 4, gx1, 5):
                    wall.fill(FRAME, (mx, fy + 1, 1, 4))
                wall.fill(MULLION, (gx0, fy + 3, gx1 - gx0, 1))
        wall.fill("#20262b", (0, fy + 5, width, 1))

        # 2. Thick projecting horizontal warm-brick sunshade/spandrel beam (4 px tall).
        sy = fy + 6
        wall.fill("#c17e62", (0, sy, width, 1))       # Harmonized sunlit brick overhang lip
        _brick_texture(wall, (0, sy + 1, width, 2), 0.95, rng)
        wall.fill("#5f3428", (0, sy + 3, width, 1))   # Projecting underside cast shadow

    # 1F tall open ground-floor colonnade / pilotis arcade (y = 65..77, matching panoramio_zoom!).
    cy0 = 65
    ch = WING_H - cy0
    wall.fill("#1c1d20", (0, cy0, width, 2))          # Deep soffit shadow under 2F floor slab
    wall.fill("#595d60", (0, cy0 + 2, width, ch - 3)) # Recessed cool-grey shaded arcade back wall
    wall.fill("#484c4f", (0, cy0 + 2, width, 3))
    # Subtle shadowed ground bays between pilotis columns.
    for bx in range(7, width - 9, bay_w):
        wall.fill("#33383d", (bx, cy0 + 5, 11, ch - 6))
        wall.fill("#43525b", (bx + 1, cy0 + 6, 9, ch - 8))
    # Rhythm of stout pale-grey rectangular concrete structural pilotis columns!
    for cx in range(3, width - 4, bay_w):
        wall.fill(COLUMN_SHADE, (cx, cy0 + 1, 4, ch - 2))
        wall.fill(COLUMN_FACE, (cx, cy0 + 1, 3, ch - 2))
        wall.fill(CONCRETE_LIGHT, (cx, cy0 + 1, 1, ch - 2))
    wall.fill(BRICK_SHADE, (width - 2, 1, 2, WING_H - 2))
    wall.fill("#3a3a39", (0, WING_H - 1, width, 1))
    return wall


def _paint_main_roof(main_poly_mask, ring, rng):
    """9F bright off-white roof membrane with huge central pitched atrium skylight."""
    w, h = main_poly_mask.get_size()
    pad = 16  # Extra headroom for raised skylight, mechanical bulkheads & lightning mast.
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    deck = pygame.Surface((w, h), pygame.SRCALPHA)

    # Local orthogonal coordinate basis of the 9F square block:
    # origin = v0 (0, 17); u along v0 -> v1 (+right); v along v0 -> v7 (+down/front).
    v0, v1, v7 = ring[0], ring[1], ring[7]
    u_axis = (v1 - v0).normalize()
    v_axis = (v7 - v0).normalize()
    u_len = v0.distance_to(v1)
    v_len = v0.distance_to(v7)

    def pt(u, v, z=0):
        p = v0 + u_axis * u + v_axis * v
        return round(p.x), round(p.y - z)

    def poly(target, color, pts_uv, z=0, y_off=0):
        pts = [(pt(u, v, z)[0], pt(u, v, z)[1] + y_off) for u, v in pts_uv]
        pygame.draw.polygon(target, color, pts)

    def box_uv(target, color, u0, v0_, uw, vh, z=0, y_off=0):
        poly(target, color, ((u0, v0_), (u0 + uw, v0_), (u0 + uw, v0_ + vh), (u0, v0_ + vh)), z, y_off)

    # 1. Bright off-white waterproof roof membrane with subtle concrete panel grid.
    deck.fill(ROOF_WHITE)
    for u in range(18, round(u_len), 20):
        pygame.draw.line(deck, ROOF_SEAM, pt(u, 0), pt(u, v_len), 1)
    for v in range(18, round(v_len), 20):
        pygame.draw.line(deck, ROOF_SEAM, pt(0, v), pt(u_len, v), 1)

    for _ in range(420):
        u = rng.uniform(6, u_len - 6)
        v = rng.uniform(6, v_len - 6)
        px, py = pt(u, v)
        if 0 <= px < w and 0 <= py < h:
            deck.fill(rng.choice((ROOF_LIGHT, ROOF_WEATH)), (px, py, 2, 1))

    # 2. Grey paved SW equipment/drainage terrace band along left v0 -> v7 edge (aerial!).
    box_uv(deck, ROOF_GREY, 7, 10, 35, v_len - 20)
    box_uv(deck, ROOF_GREY_DARK, 42, 10, 2, v_len - 20)
    for v in range(26, round(v_len) - 16, 22):
        pygame.draw.line(deck, "#91948e", pt(8, v), pt(41, v), 1)
    # Recessed grey front-left hatch/drain pit near v7 (aerial_aligned2!).
    box_uv(deck, "#757874", 11, 188, 26, 24)
    box_uv(deck, "#929590", 13, 190, 22, 20)

    # 3. Right-edge grey service strip along v1 -> v2 -> v5 -> v6.
    box_uv(deck, "#cbc9c0", u_len - 24, 10, 17, v_len - 20)

    # 4. Crisp 1px-smooth perimeter parapet wall: brick outer lip + concrete coping + inner shadow.
    inner1 = _erode4(main_poly_mask)
    inner2 = _erode4(inner1)
    inner4 = _erode4(_erode4(inner2))
    inner6 = _erode4(_erode4(inner4))

    shadow_band = inner4.copy()
    shadow_band.erase(inner6, (0, 0))
    shadow_band.to_surface(deck, setcolor=ROOF_WEATH, unsetcolor=None)

    coping_in = inner2.copy()
    coping_in.erase(inner4, (0, 0))
    coping_in.to_surface(deck, setcolor=CONCRETE_DARK, unsetcolor=None)

    coping_top = inner1.copy()
    coping_top.erase(inner2, (0, 0))
    coping_top.to_surface(deck, setcolor=CONCRETE_LIGHT, unsetcolor=None)

    outer_rim = main_poly_mask.copy()
    outer_rim.erase(inner1, (0, 0))
    outer_rim.to_surface(deck, setcolor=BRICK_LIGHT, unsetcolor=None)

    deck.blit(
        main_poly_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    def draw_housing(u0, v0_, uw, vh, hz, *, top_col=MECH_TOP, wall_col=MECH_WALL, louvers=True):
        box_uv(roof, "#9a9992", u0 + 3, v0_ + 3, uw + 1, vh + 1, 0, pad)
        p_fl = pt(u0, v0_ + vh, 0)
        p_fr = pt(u0 + uw, v0_ + vh, 0)
        p_tl = pt(u0, v0_ + vh, hz)
        p_tr = pt(u0 + uw, v0_ + vh, hz)
        pygame.draw.polygon(
            roof, wall_col,
            ((p_fl[0], p_fl[1] + pad), (p_fr[0], p_fr[1] + pad),
             (p_tr[0], p_tr[1] + pad), (p_tl[0], p_tl[1] + pad)),
        )
        p_bl = pt(u0, v0_, 0)
        p_tbl = pt(u0, v0_, hz)
        pygame.draw.polygon(
            roof, _tone(wall_col, 0.82),
            ((p_bl[0], p_bl[1] + pad), (p_fl[0], p_fl[1] + pad),
             (p_tl[0], p_tl[1] + pad), (p_tbl[0], p_tbl[1] + pad)),
        )
        if louvers and hz >= 5:
            for dz in range(2, hz - 1, 2):
                a = pt(u0 + 3, v0_ + vh, dz)
                b = pt(u0 + uw - 3, v0_ + vh, dz)
                pygame.draw.line(roof, MECH_DARK, (a[0], a[1] + pad), (b[0], b[1] + pad), 1)
        box_uv(roof, CONCRETE_LIGHT, u0, v0_, uw, vh, hz, pad)
        if uw >= 8 and vh >= 8:
            box_uv(roof, top_col, u0 + 2, v0_ + 2, uw - 4, vh - 4, hz, pad)

    # --- 5. HUGE CENTRAL PITCHED TRANSLUCENT GLASS ATRIUM SKYLIGHT (aerial centerpiece!) ---
    su, sv, sw, sh = 74, 72, 92, 76
    sky_z = 5
    box_uv(roof, "#9c9b93", su + 4, sv + 4, sw + 1, sh + 1, 0, pad)
    draw_housing(su, sv, sw, sh, sky_z, top_col=SKYLIGHT_CURB, wall_col="#6d7172", louvers=False)
    mid_v = sv + sh / 2.0
    poly(roof, SKYLIGHT_LIGHT, ((su + 3, sv + 3), (su + sw - 3, sv + 3),
                                (su + sw - 3, mid_v), (su + 3, mid_v)), sky_z + 1, pad)
    poly(roof, SKYLIGHT_GLASS, ((su + 3, mid_v), (su + sw - 3, mid_v),
                                (su + sw - 3, sv + sh - 3), (su + 3, sv + sh - 3)), sky_z + 1, pad)
    for offset in (10, 38, 66):
        a = pt(su + offset, sv + 4, sky_z + 1)
        b = pt(min(su + sw - 4, su + offset + 18), sv + 22, sky_z + 1)
        pygame.draw.line(roof, SKYLIGHT_GLINT, (a[0], a[1] + pad), (b[0], b[1] + pad), 2)
    for i in range(1, 8):
        uu = su + 3 + (sw - 6) * i / 8.0
        a = pt(uu, sv + 3, sky_z + 1)
        b = pt(uu, sv + sh - 3, sky_z + 1)
        pygame.draw.line(roof, SKYLIGHT_RIB, (a[0], a[1] + pad), (b[0], b[1] + pad), 1)
    for j in range(1, 6):
        vv = sv + 3 + (sh - 6) * j / 6.0
        a = pt(su + 3, vv, sky_z + 1)
        b = pt(su + sw - 3, vv, sky_z + 1)
        pygame.draw.line(roof, SKYLIGHT_RIB, (a[0], a[1] + pad), (b[0], b[1] + pad), 1)
    ra = pt(su + 2, mid_v, sky_z + 2)
    rb = pt(su + sw - 2, mid_v, sky_z + 2)
    pygame.draw.line(roof, "#4b595e", (ra[0], ra[1] + pad + 1), (rb[0], rb[1] + pad + 1), 2)
    pygame.draw.line(roof, "#dce6e3", (ra[0], ra[1] + pad), (rb[0], rb[1] + pad), 1)

    # --- 6. Back-Right (v1 corner) Mechanical / Cooling Penthouse + galvanized pipe run ---
    # Galvanized pipe manifold connecting penthouse down toward the front mechanical pit.
    for pu in (212, 216):
        a = pt(pu, 52, 1)
        b = pt(pu, 186, 1)
        pygame.draw.line(roof, "#8f9492", (a[0] + 1, a[1] + pad), (b[0] + 1, b[1] + pad), 2)
        pygame.draw.line(roof, "#dadcd6", (a[0], a[1] + pad), (b[0], b[1] + pad), 1)
    draw_housing(176, 14, 48, 38, 7, top_col="#9c9f99", wall_col="#7c7e79")
    for cu in (190, 210):
        cx, cy = pt(cu, 32, 7)
        cy += pad
        pygame.draw.circle(roof, "#6b7073", (cx + 1, cy + 1), 7)
        pygame.draw.circle(roof, "#dcdbd2", (cx, cy), 6)
        pygame.draw.circle(roof, "#495358", (cx, cy), 4)
        pygame.draw.line(roof, "#9fa8ab", (cx - 3, cy), (cx + 3, cy), 1)
        pygame.draw.line(roof, "#9fa8ab", (cx, cy - 3), (cx, cy + 3), 1)

    # --- 7. Front-Right Recessed Mechanical Pit & Stairhead Bulkhead (aerial_aligned2!) ---
    draw_housing(154, 186, 44, 28, 6, top_col="#6f7372", wall_col="#6a6d6c")
    box_uv(roof, "#464c4f", 159, 191, 34, 18, 6, pad)
    for lv in range(194, 208, 3):
        a = pt(160, lv, 6)
        b = pt(192, lv, 6)
        pygame.draw.line(roof, "#7f8688", (a[0], a[1] + pad), (b[0], b[1] + pad), 1)

    # Small utility service box along the left grey terrace deck.
    draw_housing(14, 92, 18, 24, 5, top_col="#adb0a9", wall_col="#787c7a")

    # Slender rooftop lightning rod mast rising cleanly from rear-center parapet (panoramio_zoom!).
    mb = pt(158, 10, 0)
    mt = pt(158, 10, 14)
    pygame.draw.line(roof, "#7e8488", (mb[0] + 1, mb[1] + pad), (mt[0] + 1, mt[1] + pad), 1)
    pygame.draw.line(roof, "#eef2f2", (mb[0], mb[1] + pad), (mt[0], mt[1] + pad), 1)

    return roof, pad


def _paint_wing_roof(wing_poly_mask, ring, rng):
    """7F wing roof: inner shaded HVAC deck (4 units) + outer terracotta deck (4 square vents)."""
    w, h = wing_poly_mask.get_size()
    pad = 8  # Headroom for raised vent boxes & front silver rooftop safety railing.
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    deck = pygame.Surface((w, h), pygame.SRCALPHA)

    v2, v3, v5 = ring[2], ring[3], ring[5]
    u_axis = (v3 - v2).normalize()
    v_axis = (v5 - v2).normalize()
    u_len = v2.distance_to(v3)
    v_len = v2.distance_to(v5)
    split_u = u_len * 0.46  # Boundary between inner grey deck & outer terracotta deck (aerial_aligned2!)

    def pt(u, v, z=0):
        p = v2 + u_axis * u + v_axis * v
        return round(p.x), round(p.y - z)

    def poly(target, color, pts_uv, z=0, y_off=0):
        pts = [(pt(u, v, z)[0], pt(u, v, z)[1] + y_off) for u, v in pts_uv]
        pygame.draw.polygon(target, color, pts)

    def box_uv(target, color, u0, v0_, uw, vh, z=0, y_off=0):
        poly(target, color, ((u0, v0_), (u0 + uw, v0_), (u0 + uw, v0_ + vh), (u0, v0_ + vh)), z, y_off)

    # 1. Inner half (u = 0..split_u): weathered warm-grey deck + cast shadow from 9F tower.
    box_uv(deck, WING_INNER, -2, -2, split_u + 2, v_len + 8)
    for u in range(12, round(split_u), 14):
        pygame.draw.line(deck, WING_INNER_SEAM, pt(u, 0), pt(u, v_len + 4), 1)
    for v in range(14, round(v_len) + 4, 14):
        pygame.draw.line(deck, WING_INNER_SEAM, pt(0, v), pt(split_u, v), 1)
    box_uv(deck, WING_SHADOW, -2, -2, 24, v_len + 8)
    box_uv(deck, "#7a7169", 22, -2, 8, v_len + 8)

    # 2. Outer half (u = split_u..u_len): warm terracotta-peach tiled roof deck (aerial_aligned2!).
    box_uv(deck, WING_TERRA, split_u, -2, u_len - split_u + 6, v_len + 8)
    for u in range(round(split_u) + 10, round(u_len) + 2, 12):
        pygame.draw.line(deck, WING_TERRA_SEAM, pt(u, 0), pt(u, v_len + 4), 1)
    for v in range(12, round(v_len) + 4, 12):
        pygame.draw.line(deck, WING_TERRA_SEAM, pt(split_u, v), pt(u_len + 2, v), 1)
    for _ in range(140):
        u = rng.uniform(split_u + 4, u_len - 4)
        v = rng.uniform(4, v_len - 4)
        px, py = pt(u, v)
        if 0 <= px < w and 0 <= py < h:
            deck.fill(rng.choice((WING_TERRA_LIGHT, WING_TERRA_DARK)), (px, py, 2, 1))
    pygame.draw.line(deck, "#7b5e51", pt(split_u, 0), pt(split_u, v_len + 4), 2)

    # 3. Crisp 1px-smooth perimeter parapet rim around the 7F wing.
    inner1 = _erode4(wing_poly_mask)
    inner2 = _erode4(inner1)
    inner3 = _erode4(inner2)
    rim_in = inner2.copy()
    rim_in.erase(inner3, (0, 0))
    rim_in.to_surface(deck, setcolor="#6c5145", unsetcolor=None)
    rim_mid = inner1.copy()
    rim_mid.erase(inner2, (0, 0))
    rim_mid.to_surface(deck, setcolor=BRICK_LIGHT, unsetcolor=None)
    rim_out = wing_poly_mask.copy()
    rim_out.erase(inner1, (0, 0))
    rim_out.to_surface(deck, setcolor=CONCRETE_LIGHT, unsetcolor=None)

    deck.blit(
        wing_poly_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    # 4. Inner-half 4 neat grey rooftop HVAC / vent housings lined up along the wing centerline.
    mid_v = v_len * 0.50
    for u_c in (19, 36, 53, 70):
        u0, v0_ = u_c - 5, mid_v - 5
        box_uv(roof, "#544e4a", u0 + 2, v0_ + 2, 10, 10, 0, pad)
        p_fl = pt(u0, v0_ + 9, 0)
        p_fr = pt(u0 + 10, v0_ + 9, 0)
        p_tl = pt(u0, v0_ + 9, 3)
        p_tr = pt(u0 + 10, v0_ + 9, 3)
        pygame.draw.polygon(
            roof, "#797a77",
            ((p_fl[0], p_fl[1] + pad), (p_fr[0], p_fr[1] + pad),
             (p_tr[0], p_tr[1] + pad), (p_tl[0], p_tl[1] + pad)),
        )
        box_uv(roof, "#b9bab3", u0, v0_, 10, 9, 3, pad)
        box_uv(roof, "#5d6569", u0 + 2, v0_ + 2, 6, 5, 3, pad)

    # 5. Outer-half 4 unmistakable square terracotta-curbed skylight/vent shafts (aerial_aligned2!).
    for u_c in (104, 123, 142, 161):
        u0, v0_ = u_c - 6, mid_v - 6
        # Cast shadow on terracotta deck.
        box_uv(roof, "#8f5c46", u0 + 2, v0_ + 2, 12, 12, 0, pad)
        # Continuous 3D dark-brick front wall seamlessly meeting top at z=4.
        p_fl = pt(u0, v0_ + 11, 0)
        p_fr = pt(u0 + 11, v0_ + 11, 0)
        p_tl = pt(u0, v0_ + 11, 4)
        p_tr = pt(u0 + 11, v0_ + 11, 4)
        pygame.draw.polygon(
            roof, BRICK_DARK,
            ((p_fl[0], p_fl[1] + pad), (p_fr[0], p_fr[1] + pad),
             (p_tr[0], p_tr[1] + pad), (p_tl[0], p_tl[1] + pad)),
        )
        box_uv(roof, BRICK_LIGHT, u0, v0_, 11, 11, 4, pad)
        box_uv(roof, BRICK, u0 + 1, v0_ + 1, 9, 9, 4, pad)
        # Dark recessed vent pit with crisp steel cross-frame inside each square curb.
        box_uv(roof, "#2d2524", u0 + 3, v0_ + 3, 5, 5, 4, pad)
        ca = pt(u0 + 3, v0_ + 5.5, 4)
        cb = pt(u0 + 8, v0_ + 5.5, 4)
        cc = pt(u0 + 5.5, v0_ + 3, 4)
        cd = pt(u0 + 5.5, v0_ + 8, 4)
        pygame.draw.line(roof, "#929c9e", (ca[0], ca[1] + pad), (cb[0], cb[1] + pad), 1)
        pygame.draw.line(roof, "#929c9e", (cc[0], cc[1] + pad), (cd[0], cd[1] + pad), 1)

    # 6. Thin pale silver rooftop safety guardrail along the front parapet v5 -> v4 (panoramio_zoom!).
    for u in range(4, round(u_len) - 2, 10):
        p0 = pt(u, v_len - 1, 0)
        p1 = pt(u, v_len - 1, RAIL_RISE)
        pygame.draw.line(roof, "#7c8287", (p0[0] + 1, p0[1] + pad), (p1[0] + 1, p1[1] + pad), 1)
        pygame.draw.line(roof, "#dde2e4", (p0[0], p0[1] + pad), (p1[0], p1[1] + pad), 1)
    for rz, col in ((2, "#8f959a"), (RAIL_RISE, "#e5eaec")):
        a = pt(2, v_len - 1, rz)
        b = pt(u_len - 2, v_len - 1, rz)
        pygame.draw.line(roof, col, (a[0], a[1] + pad), (b[0], b[1] + pad), 1)

    return roof, pad


def _column_bottoms(mask):
    """Map every occupied column x -> bottommost (y + 1) pixel in `mask`."""
    w, h = mask.get_size()
    out = {}
    for x in range(w):
        for y in range(h - 1, -1, -1):
            if mask.get_at((x, y)):
                out[x] = y + 1
                break
    return out


def _emit_smooth_front_wall(x_start, x_end, smooth_ys, mask_bottoms, wall_tex, wall_height, emit_fn, *, slice_w=4):
    """Emit crisp 1px-stepped front facade slices that guarantee full footprint coverage."""
    total_w = x_end - x_start + 1
    for left in range(0, total_w, slice_w):
        sw = min(slice_w, total_w - left)
        xs = [x_start + left + i for i in range(sw)]
        tops = [smooth_ys[i + left] - wall_height for i in range(sw)]
        bots = [max(smooth_ys[i + left], mask_bottoms.get(xs[i], smooth_ys[i + left])) for i in range(sw)]
        y_min = min(tops)
        y_max = max(bots)
        strip = pygame.Surface((sw, y_max - y_min), pygame.SRCALPHA)
        for i in range(sw):
            sx = max(0, min(wall_tex.get_width() - 1, left + i))
            ty = tops[i] - y_min
            strip.blit(wall_tex, (i, ty), (sx, 0, 1, wall_height))
            extra = bots[i] - (tops[i] + wall_height)
            if extra > 0:
                foot_col = wall_tex.get_at((sx, wall_height - 1))
                strip.fill(foot_col if foot_col.a else "#3c3331", (i, ty + wall_height, 1, extra))
        foot = max(bots)
        emit_fn(strip, x_start + left, y_min, foot, "building-wall")


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


def tsmc_props(shape, rings, mask):
    """Render NTHU TSMC Building (清大台積館：科技管理學院) within its exact SVG footprint."""
    ring = _normalize_ring(rings)
    if ring is None:
        return []
    width, depth = mask.get_size()
    if not (438 <= width <= 446 and 256 <= depth <= 264):
        return []

    rng = Random(seed_for(shape.id))
    main_poly, wing_poly = _smooth_poly_masks((width, depth), ring)
    mask_bottoms = _column_bottoms(mask)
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

    # --- 1. Tall 9-Storey Main Portal Block ---
    v0, v6, v7 = ring[0], ring[6], ring[7]
    v7_x = round(v7.x)
    v6_x = round(v6.x)
    main_front_w = v6_x - v7_x + 1
    main_smooth_ys = [
        round(v7.y + (v6.y - v7.y) * i / max(1, main_front_w - 1))
        for i in range(main_front_w)
    ]
    main_front_tex = _paint_main_front(main_front_w, main_smooth_ys, rng)
    _emit_smooth_front_wall(
        v7_x, v6_x, main_smooth_ys, mask_bottoms, main_front_tex, MAIN_H, emit, slice_w=4,
    )

    # Steeply foreshortened left SE side wall (x = 0..v7_x-1) along v0 -> v7.
    left_side_surf, left_pad = _paint_main_left_side(ring, rng)
    for x in range(0, v7_x):
        if x not in mask_bottoms and x < round(v0.x):
            continue
        t = (x - v0.x) / max(1e-6, v7.x - v0.x)
        smooth_b = round(v0.y + (v7.y - v0.y) * max(0.0, min(1.0, t)))
        bot = max(smooth_b, mask_bottoms.get(x, smooth_b))
        top = min(smooth_b, bot) - MAIN_H
        col_h = bot - top
        col = pygame.Surface((1, col_h), pygame.SRCALPHA)
        src_y0 = top + left_pad
        if 0 <= x < left_side_surf.get_width():
            blit_y0 = max(0, src_y0)
            blit_y1 = min(left_side_surf.get_height(), src_y0 + col_h)
            if blit_y1 > blit_y0:
                col.blit(left_side_surf, (0, blit_y0 - src_y0), (x, blit_y0, 1, blit_y1 - blit_y0))
        # Ensure every occupied footprint pixel down to mask_bottoms[x] is solidly covered.
        for py in range(col_h - 1, -1, -1):
            if col.get_at((0, py)).a == 0:
                col.set_at((0, py), pygame.Color("#3e2d29" if py >= col_h - 3 else "#6b392c"))
            else:
                break
        emit(col, x, top, bot, "building-wall")

    main_roof, main_pad = _paint_main_roof(main_poly, ring, rng)
    _emit_roof_strips(main_roof, main_pad, MAIN_H, depth, width, emit)

    # --- 2. Stepped-Down 7-Storey Right Wing ---
    v4, v5 = ring[4], ring[5]
    wing_x0 = round(v5.x)
    wing_x1 = max(round(v4.x), max(mask_bottoms))
    wing_front_w = wing_x1 - wing_x0 + 1
    wing_smooth_ys = [
        round(v5.y + (v4.y - v5.y) * min(1.0, i / max(1, round(v4.x) - wing_x0)))
        for i in range(wing_front_w)
    ]
    wing_front_tex = _paint_wing_front(wing_front_w, rng)
    _emit_smooth_front_wall(
        wing_x0, wing_x1, wing_smooth_ys, mask_bottoms, wing_front_tex, WING_H, emit, slice_w=4,
    )

    wing_roof, wing_pad = _paint_wing_roof(wing_poly, ring, rng)
    _emit_roof_strips(wing_roof, wing_pad, WING_H, depth, width, emit)

    # --- 3. Front-to-back single-layer occlusion cull ---
    # Prevents any overlapping alpha seams when the building fades translucent.
    headroom = MAX_H + 24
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
