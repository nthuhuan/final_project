"""國立清華大學化學館 (Chemistry Building, 1993, Fei & Cheng Associates / 宗邁建築師事務所).

Exterior & aerial references:
- Wikimedia Commons: File:國立清華大學化學館.jpg (Great Lawn "Periodic Table" South view)
- Wikimedia Commons: File:NTHU_Chemistry_Building_2022-04-12.jpg (Spiral stair & 3F annex)
- Wikimedia Commons: File:NTHU_Chemistry_Building_mark_2023-03-21.jpg (Portico & plaque)
- Wikimedia Commons: File:2019_NTHU_Bus_Station_North_Gate.jpg (North Gate roundabout view)
- NTHU Campus Attractions: https://attractions.site.nthu.edu.tw/p/412-1515-138.php?Lang=zh-TW

Key architectural features rendered in native campus art pixels:
- Spread-wing "朱雀" (Vermilion Bird) plan joining a 7-storey Southeast wing and
  an angled 6-storey + 3-storey stepped Northwest wing at a taller central hinge.
- Dusty-rose ceramic brick cladding banded at every floor slab by pale concrete
  spandrels, paired dark-framed teal laboratory windows and 7F frieze slit vents.
- Two 6-storey semi-cylindrical cyan-teal glass curtain bays facing the North
  Gate roundabout: one tucked beneath the chamfered 7F overhanging SE corner,
  and an alternating brick-and-glass drum beside the tall central hinge shaft.
- Three-storey light warm-grey square-tiled entrance portico with cylindrical
  mosaic columns, double glass doors and the dark bronze NTHU Chemistry plaque.
- Northwest stepped massing: 6-storey rear laboratory bar (with NE 3F terrace &
  4F-5F cylindrical-column corner loggia), 3-storey warm terracotta-tiled front
  terrace annex with cantilevered concrete canopy & white railings, freestanding
  precast concrete stair portal frame, and the 6-storey open-air helical spiral
  staircase crowned by a cantilevered circular concrete disc umbrella canopy.
- Charcoal-grey flat roofs with 4 circular cooling towers in a row on the 7F SE
  deck, galvanized fume-hood exhaust ductwork, AHU blowers and brick penthouses.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


STOREY = 10
PARAPET = 3
SE_FLOORS = 7
NW_FLOORS = 6
ANNEX_FLOORS = 3

SE_H = PARAPET + SE_FLOORS * STOREY          # 73 px: 7-storey SE wing
CORE_H = SE_H + 8                            # 81 px: taller central hinge shaft
NW_H = PARAPET + NW_FLOORS * STOREY          # 63 px: 6-storey NW laboratory bar
ANNEX_H = PARAPET + ANNEX_FLOORS * STOREY    # 33 px: 3-storey terracotta annex
SPIRAL_H = NW_H                              # 63 px: 6-storey spiral stair landing
SPIRAL_CAP_RISE = 13                         # +13 px: circular umbrella disc above 6F
FRAME_H = 31                                 # 31 px: external concrete stair frame
PENTHOUSE_RISE = 7                           # +7 px: SE end rooftop penthouse
MAX_H = CORE_H + 8                           # 89 px: ceiling with spiral/core caps

# Harmonized 1993 Fei & Cheng dusty-rose brick & pale concrete band palette.
ROSE = "#bc8b88"
ROSE_LIGHT = "#d09f9b"
ROSE_DARK = "#9e7070"
ROSE_SHADE = "#845b5c"

CORE_BRICK = "#ac7675"
CORE_LIGHT = "#c18b88"
CORE_DARK = "#8c5c5d"

BAND = "#e1d9d2"
BAND_LIGHT = "#f2ece5"
BAND_SHADE = "#b7aba5"

PORTICO_TILE = "#d2cdc3"
PORTICO_LIGHT = "#e8e3d9"
PORTICO_GRID = "#b7b1a7"
PORTICO_SHADE = "#959087"

CONCRETE = "#ccc7bd"
CONCRETE_LIGHT = "#ebe6dd"
CONCRETE_DARK = "#8e8981"

VOID = "#2a2427"
INK = "#293439"

# Signature cyan-teal reflective curtain glass & laboratory window glass.
TEAL_DARK = "#2d5258"
TEAL_MID = "#4b8c90"
TEAL_BRIGHT = "#6cb3b4"
TEAL_GLINT = "#a6ded9"

GLASS_A = "#50797b"
GLASS_B = "#658f8e"
GLASS_C = "#426669"
GLASS_GLINT = "#a1c8c3"

# Charcoal main roofs, warm terracotta 3F terrace roof & galvanized lab ducts.
CHARCOAL_ROOF = "#5e6367"
CHARCOAL_SEAM = "#4f5458"
CHARCOAL_LIGHT = "#71777b"
CHARCOAL_SHADE = "#3f4347"

TERRACOTTA = "#bf7a5d"
TERRACOTTA_LIGHT = "#d38e70"
TERRACOTTA_DARK = "#9d5e45"

DUCT = "#cfd4d0"
DUCT_LIGHT = "#eef2ed"
DUCT_SHADE = "#878e8b"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _normalize_rings(rings):
    """Canonicalize outer (42 pts) and detached stair frame (5 pts) rings."""
    if len(rings) != 2 or sorted(map(len, rings)) != [5, 42]:
        return None, None
    island, outer = sorted((list(r) for r in rings), key=len)

    # Canonicalize screen winding so south/camera-facing (+y) edges run +x.
    if sum(a.cross(b) for a, b in zip(outer, outer[1:] + outer[:1])) > 0:
        outer.reverse()
    start = min(range(len(outer)), key=lambda i: (round(outer[i].y, 2), round(outer[i].x, 2)))
    outer = outer[start:] + outer[:start]

    expected_outer = (
        (0, (321.1, 1.8)),
        (1, (202.5, 41.6)),
        (2, (233.0, 127.8)),
        (6, (177.5, 46.1)),
        (7, (1.8, 48.2)),
        (8, (3.5, 151.1)),
        (12, (63.7, 136.6)),
        (13, (171.5, 140.5)),
        (16, (177.1, 167.7)),
        (17, (209.3, 167.4)),
        (20, (248.9, 224.3)),
        (23, (372.3, 193.6)),
        (28, (394.6, 147.6)),
        (33, (360.6, 124.7)),
        (34, (338.4, 54.6)),
        (35, (387.5, 40.1)),
    )
    for idx, target in expected_outer:
        if outer[idx].distance_to(target) > 3.8:
            return None, None

    if sum(a.cross(b) for a, b in zip(island, island[1:] + island[:1])) > 0:
        island.reverse()
    c_start = min(range(len(island)), key=lambda i: (round(island[i].y, 2), round(island[i].x, 2)))
    island = island[c_start:] + island[:c_start]
    for idx, target in ((0, (388.2, 55.7)), (1, (364.2, 61.0)), (2, (378.0, 91.7))):
        if island[idx].distance_to(target) > 3.8:
            return None, None

    return outer, island


def _partition_masks(mask, outer):
    """Split footprint into 6 mutually exclusive architectural sub-volumes."""
    w, h = mask.get_size()
    rem = mask.copy()

    def carve(poly):
        cut = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(cut, (255, 255, 255, 255), poly)
        part = rem.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
        rem.erase(part, (0, 0))
        return part

    # 1. 6F open-air helical spiral staircase at the NW tip (vertices 25..32).
    x_sp = round((outer[24].x + outer[25].x) / 2)
    spiral_mask = carve([(x_sp, 108), (w, 108), (w, 156), (x_sp, 156)])

    # 2. External concrete stair ramp (vertices 35..41) + detached portal island.
    frame_mask = carve([
        (round(outer[0].x) + 3, -2),
        (w, -2),
        (w, 106),
        (round(outer[34].x) + 8, round(outer[34].y) + 20),
        (round(outer[34].x) + 3, round(outer[34].y)),
    ])

    # 3. 7F Southeast "Periodic Table" wing (x < central hinge crease).
    se_top_x = round(outer[6].x)
    se_bot_x = round(min(outer[15].x, outer[16].x)) - 1
    se_mask = carve([
        (-2, -2),
        (se_top_x, -2),
        (se_top_x, round(outer[14].y) - 2),
        (se_bot_x, round(outer[14].y) - 2),
        (se_bot_x, h + 2),
        (-2, h + 2),
    ])

    # 4. Tall central hinge stair/elevator shaft & 6F curved drum.
    core_r_top = round(outer[4].x) + 1
    core_r_bot = round(outer[17].x) + 1
    core_mask = carve([
        (se_bot_x - 2, round(outer[5].y) - 2),
        (core_r_top, round(outer[4].y) - 2),
        (round(outer[3].x) - 1, round(outer[3].y) - 3),
        (core_r_bot, round(outer[3].y) - 3),
        (core_r_bot, h + 2),
        (se_bot_x - 2, h + 2),
    ])

    # 5. 3F terracotta-roofed terrace annex (Great Lawn side of 2 -> 33 spine).
    y_join_l = round(outer[2].y) - 2
    y_join_r = round(outer[33].y) - 1
    annex_mask = carve([
        (195, -2),
        (w, -2),
        (w, y_join_r),
        (round(outer[33].x), y_join_r),
        (round(outer[2].x) - 3, y_join_l),
        (195, y_join_l),
    ])

    # 6. 6F Northwest main laboratory bar + connector bay.
    nw_main_mask = rem
    return se_mask, core_mask, nw_main_mask, annex_mask, spiral_mask, frame_mask


def _brick_texture(surface, rect, tone, rng, *, base_col=ROSE, light_col=ROSE_LIGHT, dark_col=ROSE_DARK):
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    surface.fill(_tone(base_col, tone), rect)
    course = _tone(base_col, tone * 0.94)
    for y in range(y0 + 1, y0 + h, 2):
        surface.fill(course, (x0, y, w, 1))
    light = _tone(light_col, tone)
    dark = _tone(dark_col, tone)
    for _ in range(max(1, w * h // 12)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((light, dark)), (rx, ry, min(2, x0 + w - rx), 1))


def _lab_window(surface, x, y, w, h, tone, rng, *, ac=False):
    """Recessed dark-framed laboratory window with upper transom & teal glass."""
    if w < 3 or h < 4:
        return
    frame = _tone(INK, tone)
    surface.fill(_tone(ROSE_SHADE, tone), (x - 1, y - 1, w + 2, 1))
    surface.fill(frame, (x, y, w, h))
    surface.fill(_tone("#465257", tone), (x + 1, y + 1, max(1, w - 2), 1))
    if w >= 5:
        surface.fill(frame, (x + w // 2, y, 1, h))
    pane_top = y + 3 if h >= 6 else y + 2
    pane_h = max(1, y + h - 1 - pane_top)
    spans = (
        ((x + 1, w // 2 - 1), (x + w // 2 + 1, w - w // 2 - 2))
        if w >= 5
        else ((x + 1, max(1, w - 2)),)
    )
    for px, pw in spans:
        if pw <= 0:
            continue
        glass = _tone(rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone)
        surface.fill(glass, (px, pane_top, pw, pane_h))
        surface.fill(_tone(GLASS_GLINT, tone), (px, pane_top, max(1, pw - 1), 1))
    surface.fill(_tone(BAND_LIGHT, tone), (x, y + h, w, 1))
    if ac and w >= 5:
        ax = x if (x + y) % 2 == 0 else x + w - 3
        surface.fill(_tone("#efece4", tone), (ax, y + h - 2, 3, 2))
        surface.fill(_tone("#8d8782", tone), (ax, y + h, 3, 1))


def _paint_floor_bands(surface, x0, w, floors, top_offset, tone):
    for fl in range(floors):
        by = top_offset + fl * STOREY + STOREY - 2
        if by + 1 < surface.get_height():
            surface.fill(_tone(BAND_LIGHT, tone), (x0, by, w, 1))
            surface.fill(_tone(BAND, tone), (x0, by + 1, w, 1))
        if by + 2 < surface.get_height():
            surface.fill(_tone(BAND_SHADE, tone), (x0, by + 2, w, 1))


def _paint_se_north_facade(total_w, rng):
    """7F North Gate roundabout elevation: curved teal glass tower & 3F grey portico."""
    wall = pygame.Surface((total_w, SE_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, total_w, SE_H), 1.0, rng)

    # Parapet coping & ground stone plinth.
    wall.fill(CONCRETE_LIGHT, (0, 0, total_w, 1))
    wall.fill(CONCRETE, (0, 1, total_w, 2))
    wall.fill(ROSE_SHADE, (0, 3, total_w, 1))
    _paint_floor_bands(wall, 0, total_w, SE_FLOORS, PARAPET, 1.0)
    wall.fill("#6f5859", (0, SE_H - 3, total_w, 2))
    wall.fill("#523f41", (0, SE_H - 1, total_w, 1))

    # Left return sliver (x = 0..4): 5F projecting concrete balcony box.
    _brick_texture(wall, (0, PARAPET, 4, SE_H - PARAPET - 2), 0.86, rng)
    _paint_floor_bands(wall, 0, 4, SE_FLOORS, PARAPET, 0.88)
    b5_y = PARAPET + 2 * STOREY + 3
    wall.fill(INK, (1, b5_y - 3, 3, 4))
    wall.fill(CONCRETE_LIGHT, (0, b5_y, 4, 4))
    wall.fill(CONCRETE_DARK, (0, b5_y + 4, 4, 1))

    # 1. Forward block (x = 4..53): 6F semi-cylindrical cyan-teal glass curtain tower
    #    tucked beneath the chamfered 7F overhanging dusty-rose brick corner!
    gx0, gw = 6, 20
    gy0 = PARAPET + STOREY  # Starts below 7F overhang (floors 6F..1F = 60 px).
    gh = SE_H - gy0 - 2
    wall.fill("#1e2b2f", (gx0 - 1, gy0, gw + 2, gh))
    # Deep chamfered 7F soffit shadow above the curved glass cylinder.
    wall.fill("#1b2529", (gx0 - 1, gy0, gw + 2, 2))
    wall.fill(BAND_LIGHT, (gx0 - 1, gy0 - 1, gw + 2, 1))

    facet_tones = (
        ("#35666b", "#457d82"),
        ("#4c8e92", "#63a9ac"),
        ("#6bb5b6", "#9fdad5"),  # Specular cylinder crest
        ("#53989b", "#6db3b4"),
        ("#386a6f", "#477f84"),
    )
    fw = gw // len(facet_tones)
    for fi, (spandrel_col, vision_col) in enumerate(facet_tones):
        fx = gx0 + fi * fw
        for fl in range(6):
            fy = gy0 + fl * STOREY
            # Upper spandrel glass & lower vision glass separated by dark mullions.
            wall.fill(MULLION if "MULLION" in globals() else INK, (fx, fy, fw, STOREY))
            wall.fill(spandrel_col, (fx, fy + 1, fw - 1, 3))
            wall.fill(vision_col, (fx, fy + 5, fw - 1, 4))
            if fi == 2:
                wall.fill(TEAL_GLINT, (fx + 1, fy + 5, 1, 4))
                wall.set_at((fx + 1, fy + 2), pygame.Color(TEAL_GLINT))
    # Ground-floor dark entrance glazing at base of glass drum.
    wall.fill("#22383d", (gx0, SE_H - 10, gw, 8))
    for mx in range(gx0 + 4, gx0 + gw, 4):
        wall.fill("#4d8286", (mx - 3, SE_H - 9, 2, 6))

    # Right half of forward block (x = 27..53): banded brick pier + single window column.
    for fl in range(1, SE_FLOORS):
        wy = PARAPET + fl * STOREY + 2
        _lab_window(wall, 42, wy, 6, 6, 1.0, rng)
    # 7F frieze small square vent slot.
    wall.fill(VOID, (44, PARAPET + 3, 2, 3))
    wall.set_at((44, PARAPET + 6), pygame.Color(BAND_LIGHT))

    # 2. Step-back intermediate pier (x = 53..64, tone = 0.93).
    wall.fill("#5f4345", (53, 0, 1, SE_H))
    _brick_texture(wall, (54, PARAPET, 10, SE_H - PARAPET - 2), 0.93, rng)
    _paint_floor_bands(wall, 54, 10, SE_FLOORS, PARAPET, 0.93)
    for fl in range(1, SE_FLOORS):
        _lab_window(wall, 56, PARAPET + fl * STOREY + 2, 5, 6, 0.93, rng)
    wall.fill(VOID, (58, PARAPET + 3, 2, 3))

    # 3. Main symmetrical North Roundabout facade (x = 64..176, span = 112 px).
    wall.fill("#5f4345", (64, 0, 1, SE_H))
    # Flanking left (65..99) and right (137..172) brick bays.
    for bx0, bx1 in ((65, 99), (137, min(total_w - 2, 172))):
        for fl in range(1, SE_FLOORS):
            wy = PARAPET + fl * STOREY + 2
            _lab_window(wall, bx0 + 5, wy, 6, 6, 0.99, rng, ac=(fl in (3, 5) and bx0 > 100))
            _lab_window(wall, bx0 + 18, wy, 6, 6, 0.99, rng, ac=(fl == 4 and bx0 < 100))
        # Twin 7F vertical slit vents in top brick frieze (seen in North Gate photo).
        for vx in (bx0 + 8, bx0 + 21):
            wall.fill(VOID, (vx, PARAPET + 3, 2, 3))
            wall.fill(BAND_LIGHT, (vx, PARAPET + 6, 2, 1))

    # Central bay (x = 99..137, 38 px wide):
    # - 7F continuous rose-brick frieze with twin slit vents & deep 6F brow shadow.
    cx0, cx1 = 99, 137
    cw = cx1 - cx0
    for vx in (cx0 + 11, cx1 - 13):
        wall.fill(VOID, (vx, PARAPET + 3, 2, 3))
        wall.fill(BAND_LIGHT, (vx, PARAPET + 6, 2, 1))

    # - 4F-6F recessed paired-window bay (floors 1..3 from top).
    rec_y0 = PARAPET + STOREY
    rec_h = 3 * STOREY
    _brick_texture(wall, (cx0 + 2, rec_y0, cw - 4, rec_h), 0.89, rng)
    _paint_floor_bands(wall, cx0 + 2, cw - 4, 3, rec_y0, 0.89)
    wall.fill("#3d292c", (cx0 + 2, rec_y0, cw - 4, 2))
    wall.fill("#66484a", (cx0, rec_y0, 2, rec_h))
    wall.fill("#66484a", (cx1 - 2, rec_y0, 2, rec_h))
    for fl in range(1, 4):
        wy = PARAPET + fl * STOREY + 2
        _lab_window(wall, cx0 + 7, wy, 7, 6, 0.90, rng)
        _lab_window(wall, cx1 - 14, wy, 7, 6, 0.90, rng)

    # - 1F-3F Light Warm-Grey Square-Tiled Entrance Portico (y = PARAPET + 4*STOREY .. SE_H).
    py0 = PARAPET + 4 * STOREY - 1
    ph = SE_H - py0
    wall.fill(PORTICO_TILE, (cx0, py0, cw, ph))
    for gx in range(cx0, cx1, 4):
        wall.fill(PORTICO_GRID, (gx, py0 + 1, 1, ph - 2))
    for gy in range(py0 + 2, SE_H - 2, 4):
        wall.fill(PORTICO_GRID, (cx0, gy, cw, 1))
    wall.fill(PORTICO_LIGHT, (cx0, py0, cw, 2))
    wall.fill(PORTICO_SHADE, (cx0, py0 + 2, cw, 1))
    wall.fill(PORTICO_LIGHT, (cx0, py0, 1, ph))
    wall.fill(PORTICO_SHADE, (cx1 - 1, py0, 1, ph))

    # 2F & 3F paired narrow square windows on the square-tiled portico fascia.
    for wy in (PARAPET + 4 * STOREY + 3, PARAPET + 5 * STOREY + 3):
        for wx in (cx0 + 5, cx0 + 10, cx1 - 14, cx1 - 9):
            wall.fill(INK, (wx, wy, 3, 4))
            wall.fill(GLASS_B, (wx + 1, wy + 1, 2, 2))
            wall.fill(PORTICO_LIGHT, (wx, wy + 4, 3, 1))

    # 1F recessed dark colonnade porch, cylindrical mosaic columns & double glass doors.
    porch_y = PARAPET + 5 * STOREY + 9
    porch_h = SE_H - porch_y - 2
    wall.fill("#222629", (cx0 + 4, porch_y, cw - 8, porch_h))
    wall.fill("#181b1e", (cx0 + 4, porch_y, cw - 8, 2))
    # Double glass entrance doors.
    door_x = cx0 + cw // 2 - 6
    wall.fill(INK, (door_x, porch_y + 2, 12, porch_h - 2))
    for dx in (door_x + 1, door_x + 7):
        wall.fill(TEAL_MID, (dx, porch_y + 3, 4, max(1, porch_h - 4)))
        wall.fill(TEAL_GLINT, (dx, porch_y + 3, 3, 1))
    # Stout cylindrical mosaic concrete columns flanking the opening.
    for col_x in (cx0 + 5, cx1 - 9):
        wall.fill(PORTICO_SHADE, (col_x, porch_y, 4, porch_h))
        wall.fill(PORTICO_TILE, (col_x, porch_y, 3, porch_h))
        wall.fill(PORTICO_LIGHT, (col_x + 1, porch_y, 1, porch_h))
    # Dark metallic bronze-black "化學系" wrap-around plaque with purple NTHU seal!
    plaque_x, plaque_y = cx1 - 5, porch_y + 2
    wall.fill("#2b282a", (plaque_x, plaque_y, 5, 5))
    wall.set_at((plaque_x + 1, plaque_y + 2), pygame.Color("#8d529c"))  # Purple NTHU seal
    wall.fill("#f0eee8", (plaque_x + 2, plaque_y + 1, 2, 1))           # "化學系" 3D letters
    wall.fill("#dcd9d0", (plaque_x + 2, plaque_y + 3, 2, 1))
    # Stone entrance steps.
    wall.fill(PORTICO_LIGHT, (cx0 + 3, SE_H - 2, cw - 6, 1))
    wall.fill(PORTICO_SHADE, (cx0 + 2, SE_H - 1, cw - 4, 1))

    # Recessed hinge-side shadow notch (x = 171..total_w, e14 before central core).
    if total_w > 171:
        wall.fill("#583d40", (171, 0, 1, SE_H))
        _brick_texture(wall, (172, PARAPET, total_w - 172, SE_H - PARAPET - 2), 0.84, rng)
        _paint_floor_bands(wall, 172, total_w - 172, SE_FLOORS, PARAPET, 0.84)
    return wall


def _paint_core_facade(width, rng):
    """81px Central Hinge shaft (left) + 6F semi-cylindrical brick/glass drum (right)."""
    wall = pygame.Surface((width, CORE_H), pygame.SRCALPHA)
    _brick_texture(
        wall, (0, 0, width, CORE_H), 1.0, rng,
        base_col=CORE_BRICK, light_col=CORE_LIGHT, dark_col=CORE_DARK,
    )
    # Top coping & ground plinth.
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(CONCRETE, (0, 1, width, 2))
    wall.fill(CORE_DARK, (0, 3, width, 1))
    wall.fill("#563f41", (0, CORE_H - 2, width, 2))

    # Subtle vertical shadow seam on the monumental unstriped stair shaft.
    drum_x = max(12, width - 13)
    wall.fill(CORE_LIGHT, (0, 2, 1, CORE_H - 4))
    wall.fill(CORE_DARK, (drum_x - 1, PARAPET, 1, CORE_H - PARAPET - 2))
    # Small ground-level stairwell doorway on the shaft base.
    wall.fill(INK, (7, CORE_H - 10, 6, 8))
    wall.fill(GLASS_A, (8, CORE_H - 9, 4, 5))
    wall.fill(CONCRETE_LIGHT, (6, CORE_H - 11, 8, 1))

    # Right 13px: 6-storey semi-cylindrical alternating brick & curved teal-glass drum!
    drum_w = width - drum_x
    drum_top = CORE_H - NW_H  # 18 px down from core top (6F = 63 px).
    # Projecting flat 6F concrete eyebrow hood over the curved drum.
    wall.fill(CONCRETE_LIGHT, (drum_x - 1, drum_top - 2, drum_w + 1, 1))
    wall.fill(CONCRETE, (drum_x - 1, drum_top - 1, drum_w + 1, 1))
    wall.fill("#222a2e", (drum_x, drum_top, drum_w, 1))

    for fl in range(NW_FLOORS):
        fy = drum_top + fl * STOREY
        # Curved brick spandrel band (4 px) + 3-pane curved cyan-teal ribbon window (6 px).
        win_y = fy + 2
        win_h = 6
        for dx in range(drum_w):
            # Cylindrical shading across drum width (bright crest at dx ~ 4).
            u = (dx + 0.5) / max(1, drum_w)
            cyl = 1.08 - 0.34 * abs(u - 0.36) * 1.6
            b_col = _tone(ROSE, max(0.74, min(1.10, cyl)))
            wall.fill(b_col, (drum_x + dx, fy, 1, STOREY))
            if dx in (0, drum_w // 3, (2 * drum_w) // 3, drum_w - 1):
                wall.fill(INK, (drum_x + dx, win_y, 1, win_h))
            else:
                g_base = TEAL_BRIGHT if 0.2 <= u <= 0.58 else (TEAL_MID if u < 0.78 else TEAL_DARK)
                wall.fill(_tone(g_base, max(0.82, min(1.08, cyl))), (drum_x + dx, win_y + 1, 1, win_h - 2))
                wall.set_at((drum_x + dx, win_y), pygame.Color(INK))
                wall.set_at((drum_x + dx, win_y + win_h - 1), pygame.Color(INK))
                if 2 <= dx <= 4:
                    wall.set_at((drum_x + dx, win_y + 1), pygame.Color(TEAL_GLINT))
        wall.fill(_tone(BAND_LIGHT, 0.95), (drum_x, win_y + win_h, drum_w, 1))
    return wall


def _paint_connector_facade(width, rng):
    """Recessed 6F hinge connector slot with stacked cantilevered concrete balconies."""
    wall = pygame.Surface((width, NW_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, NW_H), 0.86, rng)
    wall.fill(_tone(CONCRETE_LIGHT, 0.92), (0, 0, width, 1))
    wall.fill(_tone(CONCRETE, 0.90), (0, 1, width, 2))
    _paint_floor_bands(wall, 0, width, NW_FLOORS, PARAPET, 0.86)
    bx0, bw = 3, max(4, width - 6)
    for fl in range(NW_FLOORS):
        fy = PARAPET + fl * STOREY
        wall.fill("#232024", (bx0, fy + 1, bw, 6))
        if fl < NW_FLOORS - 1:
            # Cantilevered concrete balcony slab & dark metal guardrail.
            wall.fill("#3d4347", (bx0, fy + 5, bw, 2))
            wall.fill(CONCRETE_LIGHT, (bx0 - 1, fy + 7, bw + 2, 1))
            wall.fill(CONCRETE, (bx0 - 1, fy + 8, bw + 2, 1))
        else:
            wall.fill(GLASS_A, (bx0 + 2, fy + 2, max(2, bw - 4), 6))
    return wall


def _paint_nw_side_facade(width, rng):
    """Steeply angled 6F WSW side wall (e19) sheared to its ground edge."""
    wall = pygame.Surface((width, NW_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, NW_H), 0.84, rng)
    wall.fill(_tone(CONCRETE_LIGHT, 0.90), (0, 0, width, 1))
    wall.fill(_tone(CONCRETE, 0.88), (0, 1, width, 2))
    _paint_floor_bands(wall, 0, width, NW_FLOORS, PARAPET, 0.85)
    wall.fill("#4f3d3f", (0, NW_H - 2, width, 2))
    if width >= 10:
        for fl in range(NW_FLOORS):
            _lab_window(wall, width // 2 - 2, PARAPET + fl * STOREY + 2, 4, 6, 0.85, rng)
    return wall


def _paint_nw_tilted_front(width, rng):
    """6F tilted NE elevation (e20): 4F-5F cylindrical-column loggia & 3F balustrade."""
    wall = pygame.Surface((width, NW_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, NW_H), 0.98, rng)
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(CONCRETE, (0, 1, width, 2))
    wall.fill(ROSE_SHADE, (0, 3, width, 1))
    _paint_floor_bands(wall, 0, width, NW_FLOORS, PARAPET, 0.98)
    wall.fill("#665052", (0, NW_H - 3, width, 2))
    wall.fill("#4c3b3d", (0, NW_H - 1, width, 1))

    # Left corner (x_local = 2..22): 4F-5F open double-height corner loggia supported
    # by a white cylindrical concrete column beneath the overhanging 6F brick corner,
    # above the 3F projecting terrace with white metal balustrade!
    log_x0, log_w = 2, min(20, max(8, width // 3))
    log_y0 = PARAPET + STOREY          # Below 6F overhang (4F & 5F = 20 px tall)
    log_h = 2 * STOREY
    if width >= 28:
        wall.fill(VOID, (log_x0, log_y0, log_w, log_h))
        wall.fill("#191416", (log_x0, log_y0, log_w, 2))
        wall.fill(BAND_LIGHT, (log_x0, log_y0 - 1, log_w, 1))
        # Recessed inner loggia glass wall on the right half of the cutout.
        wall.fill(INK, (log_x0 + 9, log_y0 + 3, max(3, log_w - 10), log_h - 4))
        for ly in (log_y0 + 4, log_y0 + STOREY + 3):
            wall.fill(GLASS_B, (log_x0 + 10, ly, max(2, log_w - 12), 5))
        # Tall white cylindrical concrete column supporting the 6F corner!
        col_x = log_x0 + 3
        wall.fill(CONCRETE_DARK, (col_x, log_y0 + 1, 4, log_h - 1))
        wall.fill(CONCRETE, (col_x, log_y0 + 1, 3, log_h - 1))
        wall.fill("#f7f2e9", (col_x + 1, log_y0 + 1, 1, log_h - 1))
        # 3F terrace white metal guardrail along the top of 3F.
        rail_y = log_y0 + log_h - 3
        wall.fill("#f4f0e8", (log_x0, rail_y, log_w + 2, 1))
        for rx in range(log_x0 + 1, log_x0 + log_w + 1, 3):
            wall.fill("#dbd6cc", (rx, rail_y + 1, 1, 2))
        wall.fill(CONCRETE_LIGHT, (log_x0, log_y0 + log_h, log_w + 2, 1))

        # 6F window above the corner loggia & 1F-3F windows below the 3F terrace.
        _lab_window(wall, log_x0 + 6, PARAPET + 2, 8, 6, 1.0, rng)
        for fl in range(3, NW_FLOORS):
            wy = PARAPET + fl * STOREY + 2
            _lab_window(wall, log_x0 + 4, wy, 5, 6, 1.0, rng)
            _lab_window(wall, log_x0 + 12, wy, 5, 6, 1.0, rng)

    # Remaining bays along e20: paired laboratory windows on all 6 storeys.
    start_x = log_x0 + log_w + 5 if width >= 28 else 4
    for bx in range(start_x, width - 8, 14):
        for fl in range(NW_FLOORS):
            wy = PARAPET + fl * STOREY + 2
            if bx + 11 <= width - 2:
                _lab_window(wall, bx, wy, 5, 6, 0.98, rng, ac=(fl == 3))
                _lab_window(wall, bx + 6, wy, 5, 6, 0.98, rng)
            else:
                _lab_window(wall, bx, wy, min(6, width - 2 - bx), 6, 0.98, rng)
    return wall


def _paint_nw_east_front(width, rng):
    """6F horizontal NE elevation (e22, x = 312..372): banded brick & paired lab bays."""
    wall = pygame.Surface((width, NW_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, NW_H), 0.96, rng)
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 1))
    wall.fill(CONCRETE, (0, 1, width, 2))
    wall.fill(ROSE_SHADE, (0, 3, width, 1))
    _paint_floor_bands(wall, 0, width, NW_FLOORS, PARAPET, 0.96)
    wall.fill("#665052", (0, NW_H - 3, width, 2))
    wall.fill("#4c3b3d", (0, NW_H - 1, width, 1))

    for bx in range(5, width - 9, 14):
        for fl in range(NW_FLOORS):
            wy = PARAPET + fl * STOREY + 2
            if bx + 11 <= width - 3:
                _lab_window(wall, bx, wy, 5, 6, 0.96, rng, ac=((bx + fl) % 5 == 0 and fl > 0))
                _lab_window(wall, bx + 6, wy, 5, 6, 0.96, rng)
            else:
                _lab_window(wall, bx, wy, 5, 6, 0.96, rng)
    return wall


def _paint_annex_wall(width, tone, rng):
    """3-storey dusty-rose & wide concrete-banded wall of the front annex."""
    wall = pygame.Surface((width, ANNEX_H), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, ANNEX_H), tone, rng)
    wall.fill(_tone(CONCRETE_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(CONCRETE, tone), (0, 1, width, 2))
    for fl in range(ANNEX_FLOORS):
        by = PARAPET + fl * STOREY + STOREY - 3
        wall.fill(_tone(BAND_LIGHT, tone), (0, by, width, 1))
        wall.fill(_tone(BAND, tone), (0, by + 1, width, 2))
        if width >= 9:
            for wx in range(3, width - 5, 10):
                _lab_window(wall, wx, PARAPET + fl * STOREY + 2, min(5, width - 2 - wx), 5, tone, rng)
    wall.fill(_tone("#594547", tone), (0, ANNEX_H - 2, width, 2))
    return wall


def _paint_spiral_facade(width):
    """6-storey open-air helical concrete spiral staircase elevation."""
    wall = pygame.Surface((width, SPIRAL_H), pygame.SRCALPHA)
    # Deep open-air stairwell interior & central cylindrical concrete spine.
    wall.fill("#2a2f34")
    spine_x = max(2, width // 2 - 1)
    wall.fill(CONCRETE_DARK, (spine_x, 0, 4, SPIRAL_H))
    wall.fill(CONCRETE, (spine_x, 0, 3, SPIRAL_H))
    wall.fill(CONCRETE_LIGHT, (spine_x + 1, 0, 1, SPIRAL_H))

    # Ground base curb & 6 helical sweeping concrete ribbon balustrades.
    wall.fill(CONCRETE_DARK, (0, SPIRAL_H - 2, width, 2))
    wall.fill(CONCRETE_LIGHT, (0, 0, width, 2))
    wall.fill(CONCRETE, (0, 2, width, 1))

    for fl in range(NW_FLOORS):
        base_y = PARAPET + fl * STOREY
        # Stepping diagonal stair treads inside the open void behind the ribbon.
        for tx in range(2, width - 2, 2):
            ty = base_y + 2 + ((width - 1 - tx) * 4) // max(1, width)
            if 0 <= ty < SPIRAL_H - 2:
                wall.fill("#959189", (tx, ty, 2, 2))

        # Helical concrete ribbon sweeping downward left -> right around the front drum.
        for dx in range(width):
            u = dx / max(1, width - 1)
            # Horizontal walkway bridge on left (dx < 4), helical curve across drum.
            curve_drop = 0 if dx < 3 else round(4.2 * ((dx - 3) / max(1, width - 4)))
            ry = base_y + 4 + curve_drop
            cyl = 1.06 - 0.36 * abs(u - 0.42) * 1.5
            rib_col = _tone(CONCRETE, max(0.70, min(1.08, cyl)))
            top_col = _tone(CONCRETE_LIGHT, max(0.76, min(1.08, cyl)))
            bot_col = _tone("#5c5954", max(0.75, min(1.05, cyl)))
            if 0 <= ry < SPIRAL_H:
                wall.set_at((dx, ry), pygame.Color(top_col))
            for dy in (1, 2, 3):
                if 0 <= ry + dy < SPIRAL_H:
                    wall.set_at((dx, ry + dy), pygame.Color(rib_col))
            if 0 <= ry + 4 < SPIRAL_H:
                wall.set_at((dx, ry + 4), pygame.Color(bot_col))
    return wall


def _paint_frame_facade(width, tone):
    """Freestanding precast concrete stair portal frame with deep shaded voids."""
    wall = pygame.Surface((width, FRAME_H), pygame.SRCALPHA)
    wall.fill(_tone("#2c3035", tone))
    # Perimeter concrete portal columns & top/mid tie-beams.
    c_main = _tone(CONCRETE, tone)
    c_light = _tone(CONCRETE_LIGHT, tone)
    c_dark = _tone(CONCRETE_DARK, tone)

    wall.fill(c_light, (0, 0, width, 1))
    wall.fill(c_main, (0, 1, width, 3))
    wall.fill(c_dark, (0, 4, width, 1))
    wall.fill(c_main, (0, FRAME_H - 3, width, 3))
    wall.fill(c_light, (0, FRAME_H - 3, width, 1))

    # Diagonal stepped concrete stair stringer visible inside the open frame.
    for dx in range(2, max(2, width - 2)):
        sy = 7 + ((dx * (FRAME_H - 13)) // max(1, width - 3))
        wall.fill(_tone("#a9a49b", tone), (dx, sy, 1, 4))
        wall.set_at((dx, sy), pygame.Color(c_light))

    # Intermediate horizontal concrete tie-beam at mid-height.
    mid_y = FRAME_H // 2
    wall.fill(c_light, (0, mid_y, width, 1))
    wall.fill(c_main, (0, mid_y + 1, width, 2))

    # Corner & central vertical concrete portal columns.
    col_w = 3 if width >= 10 else max(1, width // 3)
    cols = [0, max(0, width - col_w)]
    if width >= 20:
        cols.append(width // 2 - 1)
    for cx in cols:
        wall.fill(c_main, (cx, 0, min(col_w, width - cx), FRAME_H))
        wall.fill(c_light, (cx, 0, 1, FRAME_H))
        if cx + col_w - 1 < width and col_w >= 2:
            wall.fill(c_dark, (cx + col_w - 1, 1, 1, FRAME_H - 2))
    return wall


def _box_3d(surface, rect, rise, wall_col, roof_col, trim_col):
    """Draw an extruded rooftop penthouse or mechanical unit onto a padded roof."""
    x, y, w, h = rect
    surface.fill(CHARCOAL_SHADE, (x + 2, y + 2, w + 1, h))
    surface.fill(wall_col, (x, y + h - rise, w, rise))
    surface.fill(_tone(wall_col, 0.80), (x, y + h - 1, w, 1))
    surface.fill(roof_col, (x, y - rise, w, h))
    pygame.draw.rect(surface, trim_col, (x, y - rise, w, h), 1)


def _cooling_tower(surface, cx, cy, radius, rise):
    """Circular rooftop cooling tower / exhaust ring (row of 4 on SE 7F roof)."""
    # Cast shadow on charcoal deck.
    pygame.draw.circle(surface, CHARCOAL_SHADE, (cx + 2, cy + 2), radius)
    # Cylindrical tower body extruded upward by `rise`.
    for dz in range(rise):
        y = cy - dz
        pygame.draw.circle(surface, "#9ea4a1", (cx, y), radius)
        pygame.draw.circle(surface, "#cfd4d0", (cx - 1, y), max(1, radius - 1))
    top_y = cy - rise
    pygame.draw.circle(surface, "#e8ece8", (cx, top_y), radius)
    pygame.draw.circle(surface, "#aeb5b2", (cx, top_y), radius, 1)
    # Dark circular fan shroud, cross blades & central motor hub.
    inlet_r = max(2, radius - 2)
    pygame.draw.circle(surface, "#252f34", (cx, top_y), inlet_r)
    pygame.draw.line(surface, "#6c777c", (cx - inlet_r + 1, top_y), (cx + inlet_r - 1, top_y))
    pygame.draw.line(surface, "#6c777c", (cx, top_y - inlet_r + 1), (cx, top_y + inlet_r - 1))
    surface.set_at((cx, top_y), pygame.Color("#eef2ee"))


def _paint_se_roof(se_mask, rng):
    """7F charcoal roof deck, 4 cooling towers, fume-hood ducts, SE penthouse & arch crown."""
    w, h = se_mask.get_size()
    pad = PENTHOUSE_RISE + 5
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CHARCOAL_ROOF)
    for x in range(8, w, 12):
        deck.fill(CHARCOAL_SEAM, (x, 0, 1, h))
    for y in range(6, h, 12):
        deck.fill(CHARCOAL_SEAM, (0, y, w, 1))
    for _ in range(max(1, se_mask.count() // 26)):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if se_mask.get_at((rx, ry)):
            deck.fill(rng.choice((CHARCOAL_LIGHT, CHARCOAL_SEAM)), (rx, ry, rng.randint(1, 2), 1))

    # Dusty-rose outer rim & pale concrete parapet coping.
    eroded = se_mask
    for ring_color in (ROSE_DARK, BAND_LIGHT, CONCRETE, CHARCOAL_SHADE):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    deck.blit(
        se_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    safe = se_mask
    for _ in range(4):
        safe = _erode4(safe)

    # 1. South (Great Lawn, -y) segmental-arch brick parapet crown (x = 64..116).
    arch_x0, arch_x1 = 64, 116
    arch_mid = (arch_x0 + arch_x1) / 2.0
    arch_half = (arch_x1 - arch_x0) / 2.0
    for x in range(arch_x0, arch_x1 + 1):
        ys = [y for y in range(44, 62) if se_mask.get_at((x, y))]
        if not ys:
            continue
        y0 = ys[0]
        t = (x - arch_mid) / arch_half
        rise = max(1, round(4.2 * (1.0 - t * t)))
        roof.fill(ROSE, (x, y0 + pad - rise, 1, rise + 2))
        roof.set_at((x, y0 + pad - rise), pygame.Color(CONCRETE_LIGHT))
        roof.set_at((x, y0 + pad + 2), pygame.Color(CHARCOAL_SHADE))

    # 2. Far-left (SE end) raised rectangular mechanical/stair penthouse.
    if safe.get_at((22, 126)):
        _box_3d(roof, (10, 112 + pad, 28, 28), PENTHOUSE_RISE, ROSE, "#808487", CONCRETE_LIGHT)
        for lx in range(15, 34, 5):
            roof.fill(INK, (lx, 136 + pad, 3, 2))

    # 3. Signature row of 4 large circular cooling towers along the North (+y) edge!
    # Draw connecting condenser water header pipe FIRST so towers sit in front of it.
    if safe.get_at((68, 117)) and safe.get_at((146, 117)):
        roof.fill(CHARCOAL_SHADE, (62, 117 + pad + 1, 90, 2))
        roof.fill(DUCT_SHADE, (62, 117 + pad - 3, 90, 2))
        roof.fill(DUCT_LIGHT, (62, 117 + pad - 4, 90, 1))
    for tx in (68, 94, 120, 146):
        ty = 117
        if safe.get_at((tx, ty)):
            _cooling_tower(roof, tx, ty + pad, 8, 5)

    # 4. Galvanized laboratory fume-hood exhaust ducts & AHU scrubber blowers (-y half).
    for trunk_y in (66, 86):
        roof.fill(CHARCOAL_SHADE, (46, trunk_y + pad + 2, 116, 3))
        roof.fill(DUCT, (45, trunk_y + pad - 1, 116, 3))
        roof.fill(DUCT_LIGHT, (45, trunk_y + pad - 1, 116, 1))
    for bx in (52, 86, 122, 148):
        if safe.get_at((bx + 5, 76)):
            _box_3d(roof, (bx, 72 + pad, 14, 11), 4, "#929896", DUCT, DUCT_LIGHT)
            # Short vertical laboratory fume-hood exhaust stack.
            roof.fill("#2b3236", (bx + 11, 63 + pad, 2, 9))
            roof.fill("#596369", (bx + 11, 63 + pad, 1, 9))

    return roof, pad


def _paint_core_roof(core_mask, outer):
    """81px Central Hinge penthouse roof with beveled South stairhead & machine cap."""
    w, h = core_mask.get_size()
    pad = 8
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill("#565b5f")
    eroded = core_mask
    for ring_color in (CORE_DARK, CONCRETE_LIGHT, CORE_BRICK, CHARCOAL_SHADE):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    deck.blit(
        core_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    # Beveled terracotta-rose stairhead cap at the Great-Lawn (-y) end of the hinge.
    cx0 = round(outer[16].x) + 3
    cx1 = round(outer[17].x) - 3
    cy0 = round(outer[5].y) + 3
    if cx1 - cx0 >= 12:
        _box_3d(roof, (cx0, cy0 + pad, cx1 - cx0, 20), 4, CORE_BRICK, "#c58778", CORE_LIGHT)
        _box_3d(roof, (cx0 + 3, cy0 + 28 + pad, cx1 - cx0 - 6, 24), 4, CORE_BRICK, "#7c8184", CONCRETE_LIGHT)

    return roof, pad


def _paint_nw_main_roof(nw_mask, outer, rng):
    """6F charcoal roof deck of the NW wing with parallel HVAC/fume-hood duct rows."""
    w, h = nw_mask.get_size()
    pad = 8
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CHARCOAL_ROOF)
    for x in range(214, w, 12):
        deck.fill(CHARCOAL_SEAM, (x, 120, 1, h - 120))
    for y in range(128, h, 12):
        deck.fill(CHARCOAL_SEAM, (206, y, w - 206, 1))
    for _ in range(max(1, nw_mask.count() // 26)):
        rx, ry = rng.randrange(208, w), rng.randrange(122, h)
        if nw_mask.get_at((rx, ry)):
            deck.fill(rng.choice((CHARCOAL_LIGHT, CHARCOAL_SEAM)), (rx, ry, rng.randint(1, 2), 1))

    eroded = nw_mask
    for ring_color in (ROSE_DARK, BAND_LIGHT, CONCRETE, CHARCOAL_SHADE):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    # Hint of the 4F-6F cyan-teal curtain-wall mullion coping along the -y spine (2 -> 33).
    for x in range(round(outer[2].x), round(outer[33].x)):
        ys = [y for y in range(122, 134) if nw_mask.get_at((x, y))]
        if ys:
            y_top = ys[0]
            deck.fill(INK if x % 5 == 0 else TEAL_BRIGHT, (x, y_top + 1, 1, 2))

    deck.blit(
        nw_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    safe = nw_mask
    for _ in range(5):
        safe = _erode4(safe)

    # Two parallel rows of white/galvanized laboratory exhaust ducts & AHU units.
    for row_y in (144, 170):
        x_runs = [x for x in range(236, 362) if safe.get_at((x, row_y))]
        if len(x_runs) >= 24:
            rx0, rx1 = x_runs[0], x_runs[-1]
            roof.fill(CHARCOAL_SHADE, (rx0 + 1, row_y + pad + 2, rx1 - rx0, 3))
            roof.fill(DUCT, (rx0, row_y + pad - 1, rx1 - rx0, 3))
            roof.fill(DUCT_LIGHT, (rx0, row_y + pad - 1, rx1 - rx0, 1))
            for ux in range(rx0 + 8, rx1 - 16, 26):
                if safe.get_at((ux + 6, row_y + 4)):
                    _box_3d(roof, (ux, row_y - 3 + pad, 13, 10), 4, "#929896", DUCT, DUCT_LIGHT)
                    pygame.draw.circle(roof, INK, (ux + 6, row_y - 2 + pad), 2)

    return roof, pad


def _paint_annex_roof(annex_mask, outer, rng):
    """3F warm terracotta-tiled terrace roof, white guardrails, brick drum & canopy."""
    w, h = annex_mask.get_size()
    pad = 14
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(TERRACOTTA)

    # Tilted terracotta tile grid aligned with the -19 deg Great-Lawn edge (1 -> 0).
    along = (outer[0] - outer[1]).normalize()
    across = pygame.Vector2(-along.y, along.x)
    base_pt = outer[1]
    for step_u in range(-10, 160, 8):
        p0 = base_pt + along * step_u - across * 10
        p1 = base_pt + along * step_u + across * 110
        pygame.draw.line(deck, TERRACOTTA_DARK, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)))
    for step_v in range(0, 110, 8):
        p0 = base_pt - along * 15 + across * step_v
        p1 = base_pt + along * 155 + across * step_v
        pygame.draw.line(deck, TERRACOTTA_DARK, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)))

    for _ in range(max(1, annex_mask.count() // 22)):
        rx, ry = rng.randrange(200, w), rng.randrange(0, 130)
        if annex_mask.get_at((rx, ry)):
            deck.fill(rng.choice((TERRACOTTA_LIGHT, TERRACOTTA_DARK)), (rx, ry, rng.randint(1, 2), 1))

    # Shadow band cast onto the 3F terracotta terrace along the 6F curtain-wall junction.
    for x in range(round(outer[2].x) - 4, round(outer[33].x) + 2):
        for y in range(114, 127):
            if 0 <= x < w and 0 <= y < h and annex_mask.get_at((x, y)):
                deck.set_at((x, y), pygame.Color("#8b4f3a"))

    # Parapet rim around the 3F terrace.
    eroded = annex_mask
    for ring_color in (ROSE_DARK, CONCRETE_LIGHT, TERRACOTTA_DARK):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    deck.blit(
        annex_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    # 1. White metal perimeter terrace guardrails along Great-Lawn & NW outer edges.
    for edge_a, edge_b in ((outer[1], outer[0]), (outer[0], outer[34])):
        seg_len = max(1, round(edge_a.distance_to(edge_b)))
        for i in range(2, seg_len - 1):
            pt = edge_a.lerp(edge_b, i / seg_len)
            px, py = round(pt.x), round(pt.y)
            if 0 <= px < w and 0 <= py + 1 < h and annex_mask.get_at((px, min(h - 1, py + 1))):
                if i % 5 == 0:
                    roof.fill("#d5d1c8", (px, py + pad - 3, 1, 3))
                roof.set_at((px, py + pad - 3), pygame.Color("#f7f4ec"))

    # 2. Cylindrical dusty-rose brick stair/elevator drum near the outer terrace corner.
    drum_cx, drum_cy = round(outer[34].x) - 10, round(outer[34].y) + 6
    if 0 <= drum_cx < w and 0 <= drum_cy < h and annex_mask.get_at((drum_cx, drum_cy)):
        pygame.draw.circle(roof, "#7e4633", (drum_cx + 2, drum_cy + pad + 2), 8)
        for dz in range(6):
            pygame.draw.circle(roof, ROSE_DARK, (drum_cx, drum_cy + pad - dz), 8)
            pygame.draw.circle(roof, ROSE, (drum_cx - 1, drum_cy + pad - dz), 7)
        pygame.draw.circle(roof, CONCRETE, (drum_cx, drum_cy + pad - 6), 8)
        pygame.draw.circle(roof, CONCRETE_LIGHT, (drum_cx, drum_cy + pad - 6), 8, 1)

    # 3. Cantilevered light-grey concrete terrace canopy hovering above the 3F deck!
    canopy_rise = 10
    c_p0 = base_pt + along * 28 + across * 54
    c_p1 = base_pt + along * 94 + across * 54
    c_p2 = base_pt + along * 94 + across * 76
    c_p3 = base_pt + along * 28 + across * 76
    shadow_poly = [(round(p.x) + 2, round(p.y) + pad + 2) for p in (c_p0, c_p1, c_p2, c_p3)]
    soffit_poly = [(round(p.x), round(p.y) + pad - canopy_rise + 2) for p in (c_p0, c_p1, c_p2, c_p3)]
    top_poly = [(round(p.x), round(p.y) + pad - canopy_rise) for p in (c_p0, c_p1, c_p2, c_p3)]

    shadow_layer = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(shadow_layer, (122, 68, 48, 255), [(round(p.x) + 2, round(p.y) + 2) for p in (c_p0, c_p1, c_p2, c_p3)])
    shadow_layer.blit(
        annex_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(shadow_layer, (0, pad))
    del shadow_poly
    # Support posts under the cantilevered canopy.
    for post_pt in (c_p3.lerp(c_p2, 0.2), c_p3.lerp(c_p2, 0.8)):
        px, py = round(post_pt.x), round(post_pt.y)
        roof.fill(CONCRETE_DARK, (px, py + pad - canopy_rise + 2, 2, canopy_rise - 1))
        roof.fill(CONCRETE_LIGHT, (px, py + pad - canopy_rise + 2, 1, canopy_rise - 1))
    pygame.draw.polygon(roof, CONCRETE_DARK, soffit_poly)
    pygame.draw.polygon(roof, CONCRETE, top_poly)
    pygame.draw.lines(roof, CONCRETE_LIGHT, True, top_poly, 1)

    return roof, pad


def _paint_spiral_roof(spiral_mask):
    """6F D-shaped landing + slender central pillar + crowning circular umbrella cap."""
    w, h = spiral_mask.get_size()
    pad = SPIRAL_CAP_RISE + 16
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CONCRETE)
    eroded = spiral_mask
    for ring_color in (CONCRETE_DARK, CONCRETE_LIGHT, "#9f9a91"):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    rects = spiral_mask.get_bounding_rects()
    if rects:
        box = rects[0]
        cx, cy = box.centerx + 1, box.centery - 2
        pygame.draw.ellipse(deck, "#30353a", (cx - 6, cy - 10, 12, 22))
        pygame.draw.ellipse(deck, CONCRETE_LIGHT, (cx - 6, cy - 10, 12, 22), 1)
    else:
        cx, cy = 385, 129

    deck.blit(
        spiral_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    # Central cylindrical concrete support pillar rising clearly from the 6F landing
    # up into the soffit of the cantilevered concrete umbrella disc canopy!
    pillar_top = cy + pad - SPIRAL_CAP_RISE
    pillar_bot = cy + pad + 6
    roof.fill(CONCRETE_DARK, (cx - 2, pillar_top, 4, pillar_bot - pillar_top))
    roof.fill(CONCRETE, (cx - 2, pillar_top, 3, pillar_bot - pillar_top))
    roof.fill("#f5f1e8", (cx - 1, pillar_top, 1, pillar_bot - pillar_top))

    # Crowning circular/oval cantilevered concrete umbrella canopy rising above the drum.
    cap_w, cap_h = 20, 24
    cap_x = min(w - cap_w, max(0, cx - cap_w // 2))
    cap_y = pillar_top - cap_h + 4
    pygame.draw.ellipse(roof, "#5d5953", (cap_x, cap_y + 3, cap_w, cap_h))
    pygame.draw.ellipse(roof, CONCRETE_DARK, (cap_x, cap_y + 2, cap_w, cap_h))
    pygame.draw.ellipse(roof, CONCRETE, (cap_x, cap_y + 1, cap_w, cap_h))
    pygame.draw.ellipse(roof, CONCRETE_LIGHT, (cap_x + 1, cap_y, cap_w - 2, cap_h - 2))
    pygame.draw.ellipse(roof, "#faf7ef", (cap_x + 4, cap_y + 3, cap_w - 8, max(4, cap_h // 2 - 2)))

    return roof, pad


def _paint_frame_roof(frame_mask, island):
    """Top view of external concrete stair flights & open rectangular portal frame."""
    w, h = frame_mask.get_size()
    pad = 4
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CONCRETE)
    # Crisp architectural stair treads angled across the NW external concrete flights.
    for step_d in range(-20, 120, 4):
        x0, y0 = 324, step_d
        x1, y1 = 396, step_d + 24
        pygame.draw.line(deck, CONCRETE_DARK, (x0, y0), (x1, y1), 1)
        pygame.draw.line(deck, CONCRETE_LIGHT, (x0, y0 + 1), (x1, y1 + 1), 1)

    # Solid precast concrete side stringer parapets (2 px rim).
    inner1 = _erode4(frame_mask)
    inner2 = _erode4(inner1)
    rim = frame_mask.copy()
    rim.erase(inner2, (0, 0))
    rim.to_surface(deck, setcolor=CONCRETE, unsetcolor=None)
    rim_outer = frame_mask.copy()
    rim_outer.erase(inner1, (0, 0))
    rim_outer.to_surface(deck, setcolor=CONCRETE_LIGHT, unsetcolor=None)

    # Open stairwell void inside the detached 5-vertex concrete portal frame (`island`),
    # crossed by a central concrete tie-beam & visible dark shaded steps below.
    ixs = [p.x for p in island]
    iys = [p.y for p in island]
    ic = sum(island, pygame.Vector2()) / len(island)
    inset_poly = [(round(ic.x + (p.x - ic.x) * 0.62), round(ic.y + (p.y - ic.y) * 0.62)) for p in island]
    pygame.draw.polygon(deck, "#32373c", inset_poly)
    for ty in range(round(min(iys)) + 6, round(max(iys)) - 5, 3):
        pygame.draw.line(deck, "#75726b", (round(min(ixs)) + 5, ty), (round(max(ixs)) - 5, ty))
    pygame.draw.lines(deck, CONCRETE_DARK, True, inset_poly, 1)
    b_a = island[0].lerp(island[3], 0.5)
    b_b = island[1].lerp(island[2], 0.5)
    pygame.draw.line(deck, CONCRETE, (round(b_a.x), round(b_a.y)), (round(b_b.x), round(b_b.y)), 3)
    pygame.draw.line(deck, CONCRETE_LIGHT, (round(b_a.x), round(b_a.y) - 1), (round(b_b.x), round(b_b.y) - 1), 1)

    deck.blit(
        frame_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    return roof, pad


def _bottom_runs(sub_mask):
    """Contiguous horizontal runs `(x0, x1, bottom)` of lower mask boundaries."""
    w, h = sub_mask.get_size()
    segments = []
    for x in range(w):
        edges = [
            y + 1
            for y in range(h - 1, -1, -1)
            if sub_mask.get_at((x, y)) and (y + 1 >= h or not sub_mask.get_at((x, y + 1)))
        ]
        for b in edges:
            for seg in segments:
                if seg[1] == x and seg[2] == b:
                    seg[1] = x + 1
                    break
            else:
                segments.append([x, x + 1, b])
    return [(x0, x1, b) for x0, x1, b in segments]


def _emit_flat_wall_runs(sub_mask, wall_height, column_painter, emit_fn, *, slice_w=5):
    """Emit crisp, exact-footprint wall strips for every lower boundary of `sub_mask`."""
    for x0, x1, bottom in _bottom_runs(sub_mask):
        seg_w = x1 - x0
        panel = pygame.Surface((seg_w, wall_height), pygame.SRCALPHA)
        for x in range(x0, x1):
            col_surf, src_x, dy_shift, top_fill = column_painter(x, bottom)
            sx = max(0, min(col_surf.get_width() - 1, src_x))
            if dy_shift <= 0:
                panel.blit(col_surf, (x - x0, 0), (sx, 0, 1, wall_height))
            else:
                keep_h = max(1, wall_height - dy_shift)
                panel.fill(top_fill, (x - x0, 0, 1, wall_height))
                panel.blit(col_surf, (x - x0, dy_shift), (sx, 0, 1, keep_h))
                panel.blit(col_surf, (x - x0, 0), (sx, 0, 1, PARAPET))
                panel.fill("#503d3f", (x - x0, wall_height - 1, 1, 1))
        for left in range(0, seg_w, slice_w):
            sw = min(slice_w, seg_w - left)
            emit_fn(
                panel.subsurface((left, 0, sw, wall_height)),
                x0 + left,
                bottom - wall_height,
                bottom,
                "building-wall",
            )


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


def chemistry_props(shape, rings, mask):
    """Render NTHU Chemistry Building (清大化學館) within its exact SVG footprint."""
    outer, island = _normalize_rings(rings)
    if outer is None:
        return []
    width, depth = mask.get_size()
    if not (396 <= width <= 404 and 224 <= depth <= 232):
        return []

    rng = Random(seed_for(shape.id))
    se_mask, core_mask, nw_main_mask, annex_mask, spiral_mask, frame_mask = _partition_masks(mask, outer)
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

    # --- 1. Southeast 7-Storey Wing ---
    se_tex = _paint_se_north_facade(max(180, round(outer[6].x) + 2), rng)

    def se_column(x, bottom):
        if x < 4:
            return se_tex, x, 0, ROSE_SHADE
        if x < 53:
            ref_b = round(outer[8].y)
        elif x < 64:
            ref_b = round(outer[10].y)
        else:
            ref_b = round(outer[13].y)
        return se_tex, x, max(0, min(6, ref_b - bottom)), ROSE

    _emit_flat_wall_runs(se_mask, SE_H, se_column, emit)
    se_roof, se_pad = _paint_se_roof(se_mask, rng)
    _emit_roof_strips(se_roof, se_pad, SE_H, depth, width, emit)

    # --- 2. Tall Central Hinge Stair/Elevator Core & 6F Drum ---
    core_x0 = round(min(outer[15].x, outer[16].x)) - 1
    core_w = max(24, round(outer[17].x) + 2 - core_x0)
    core_tex = _paint_core_facade(core_w, rng)
    core_side_tex = pygame.Surface((4, CORE_H), pygame.SRCALPHA)
    _brick_texture(
        core_side_tex, (0, 0, 4, CORE_H), 0.82, rng,
        base_col=CORE_BRICK, light_col=CORE_LIGHT, dark_col=CORE_DARK,
    )
    core_side_tex.fill(_tone(CONCRETE, 0.88), (0, 0, 4, 2))
    core_ref_b = round(outer[16].y)

    def core_column(x, bottom):
        if bottom < core_ref_b - 4:
            return core_side_tex, (x - core_x0) % 4, 0, CORE_DARK
        return core_tex, x - core_x0, max(0, min(4, core_ref_b - bottom)), CORE_BRICK

    _emit_flat_wall_runs(core_mask, CORE_H, core_column, emit)
    core_roof, core_pad = _paint_core_roof(core_mask, outer)
    _emit_roof_strips(core_roof, core_pad, CORE_H, depth, width, emit)

    # --- 3. Northwest 6-Storey Main Laboratory Wing ---
    conn_x0 = round(outer[18].x)
    conn_x1 = round(outer[19].x)
    side_x1 = round(outer[20].x)
    tilt_x1 = round(outer[21].x)
    east_x1 = round(outer[23].x) + 2

    conn_tex = _paint_connector_facade(max(8, conn_x1 - conn_x0 + 2), rng)
    side_tex = _paint_nw_side_facade(max(8, side_x1 - conn_x1 + 2), rng)
    tilt_tex = _paint_nw_tilted_front(max(16, tilt_x1 - side_x1 + 2), rng)
    east_tex = _paint_nw_east_front(max(16, east_x1 - tilt_x1 + 4), rng)
    conn_ref_b = round(outer[19].y)
    east_ref_b = round(outer[22].y)

    def nw_column(x, bottom):
        if x < conn_x1:
            return conn_tex, x - conn_x0, max(0, min(4, conn_ref_b - bottom)), ROSE_SHADE
        if x < side_x1:
            # Sheared column-by-column along steep side edge e19.
            return side_tex, x - conn_x1, 0, ROSE_SHADE
        if x < tilt_x1:
            # Sheared column-by-column along -19.5 deg tilted facade e20.
            return tilt_tex, x - side_x1, 0, ROSE
        return east_tex, x - tilt_x1, max(0, min(5, east_ref_b - bottom)), ROSE

    _emit_flat_wall_runs(nw_main_mask, NW_H, nw_column, emit, slice_w=4)
    nw_roof, nw_pad = _paint_nw_main_roof(nw_main_mask, outer, rng)
    _emit_roof_strips(nw_roof, nw_pad, NW_H, depth, width, emit)

    # --- 4. Northwest 3-Storey Terracotta-Roofed Terrace Annex ---
    annex_tex = _paint_annex_wall(180, 0.90, rng)

    def annex_column(x, bottom):
        del bottom
        return annex_tex, (x - 200) % 180, 0, ROSE_DARK

    _emit_flat_wall_runs(annex_mask, ANNEX_H, annex_column, emit)
    annex_roof, annex_pad = _paint_annex_roof(annex_mask, outer, rng)
    _emit_roof_strips(annex_roof, annex_pad, ANNEX_H, depth, width, emit)

    # --- 5. 6-Storey Open-Air Helical Concrete Spiral Staircase ---
    sp_rects = spiral_mask.get_bounding_rects()
    sp_x0 = sp_rects[0].left if sp_rects else round(outer[24].x)
    sp_w = sp_rects[0].width if sp_rects else 22
    spiral_tex = _paint_spiral_facade(max(12, sp_w))

    def spiral_column(x, bottom):
        del bottom
        return spiral_tex, x - sp_x0, 0, CONCRETE_DARK

    _emit_flat_wall_runs(spiral_mask, SPIRAL_H, spiral_column, emit, slice_w=3)
    spiral_roof, spiral_pad = _paint_spiral_roof(spiral_mask)
    _emit_roof_strips(spiral_roof, spiral_pad, SPIRAL_H, depth, width, emit)

    # --- 6. External Precast Concrete Stair Ramp & Portal Frame ---
    ramp_tex = _paint_frame_facade(68, 0.94)
    portal_x0 = math.floor(min(p.x for p in island))
    portal_w = max(12, math.ceil(max(p.x for p in island)) - portal_x0 + 1)
    portal_tex = _paint_frame_facade(portal_w, 1.0)

    def frame_column(x, bottom):
        if bottom >= 55 and x >= portal_x0:
            return portal_tex, x - portal_x0, 0, CONCRETE
        return ramp_tex, (x - 322) % 68, 0, CONCRETE

    _emit_flat_wall_runs(frame_mask, FRAME_H, frame_column, emit, slice_w=4)
    frame_roof, frame_pad = _paint_frame_roof(frame_mask, island)
    _emit_roof_strips(frame_roof, frame_pad, FRAME_H, depth, width, emit)

    # --- 7. Front-to-back single-layer occlusion cull ---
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
