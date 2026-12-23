"""國立清華大學工程三館 (Engineering Building III, 1979).

Exterior & aerial references:
- Wikimedia Commons: File:國立清華大學工程三館.jpg
- Google Maps 2D top-down satellite & 3D oblique views (N/E/NE/S) + Esri World Imagery z19
  (24.7964°N, 120.9926°E, bounded by 行勝路/材料科技館 to the west, 北校區實驗室廢水處理廠
  to the north, 自強路/台達館 to the south, and 昆明湖/教育館 to the east/southeast)
- Google Street View (Feb & Oct 2026) along 北校區 alley, 西院路, and 自強路

Key architectural features rendered in native campus art pixels:
- Stepped 4-volume interlocking modernist engineering complex (map.svg rotates campus ~140°
  clockwise from true North, so the real North and East elevations face the game camera):
  1. North Block / 後棟 (NORTH_H = 52 px, 4 storeys): smooth cream-warm concrete & stucco
     elevations with expressed vertical piers; iconic recessed 4F open corridor/gallery under
     a continuous projecting white concrete roof fascia; 2F–3F horizontal window bands with
     concrete sill ledges; 1F continuous window/vent strip lined with split AC condensers;
     stacked cantilevered NW corner balconies; bright white waterproofed roof deck inside a
     grey-beige parapet apron, dark charcoal-brown NE stair penthouse (+11 px), and dense
     HVAC chillers/ductwork along the central lightwell slot.
  2. Central / Front Block / 前棟 (MID_H = 40 px, 3 storeys): crisp small white square mosaic
     tile (小口磁磚) walls with 3 tiers of deeply recessed square windows inside protruding
     white concrete box surrounds, 1F silver vertical security grilles, ground split AC units,
     and vertical exhaust risers. Crowned by the unmistakable L-shaped warm cream/beige
     corrugated-metal rooftop sheds (+10/+9 px), a round white cylindrical cooling/exhaust
     tower on the exposed east concrete deck, dark charcoal-grey west waterproofed roof with
     dense white HVAC piping, and the dark maroon-red 3F stairwell tower peeking out along
     the NW western flank.
  3. South-East Annex Wing / 東南側翼 (SE_H = 30 px, 2 storeys): small white square mosaic
     tile walls with box-framed windows, 1F vertical security grilles and ground AC row, topped
     by the signature elevated white concrete horizontal sunshade beam floating on short stub
     pillars above the flat weathered mossy grey-green concrete roof slab.
  4. South Chamfered Entrance Pavilion / 南側斜切門廳 (PORCH_H = 19 px, 1 storey): dark
     charcoal-grey pentagonal flat roof framed by crisp white concrete parapet coping, linking
     the 1F fluted main entrance portico between 前棟 and the SE annex.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


# Vertical dimensions in native art pixels (ART_SCALE = 2).
NORTH_FLOORS = 4
NORTH_STOREY = 11
NORTH_PARAPET = 4
NORTH_PLINTH = 4
NORTH_H = NORTH_PARAPET + NORTH_FLOORS * NORTH_STOREY + NORTH_PLINTH  # 52 px: 4F 後棟

MID_FLOORS = 3
MID_STOREY = 11
MID_PARAPET = 4
MID_PLINTH = 3
MID_H = MID_PARAPET + MID_FLOORS * MID_STOREY + MID_PLINTH  # 40 px: 3F 前棟

SE_FLOORS = 2
SE_STOREY = 11
SE_BEAM = 5       # Elevated concrete sunshade beam (3 px) + open shadow slot on stub piers (2 px)
SE_PLINTH = 3
SE_H = SE_BEAM + SE_FLOORS * SE_STOREY + SE_PLINTH  # 30 px: 2F SE annex

PORCH_H = 19      # 1F South chamfered pentagonal entrance pavilion
PENT_RISE = 11    # Dark NE stairwell penthouse on 4F North Block (63 px total)
SHED_NS_RISE = 10  # Central N-S cream corrugated-metal roof shed on 3F Middle Block
SHED_EW_RISE = 9   # Eastern E-W cream corrugated-metal roof shed on 3F Middle Block
STACK_RISE = 8     # Round white cooling/exhaust cylinder at east end of Middle Block roof
MAX_H = NORTH_H + PENT_RISE + 12  # 75 px headroom

# North Block (後棟): smooth warm cream painted concrete & stucco.
NORTH_BASE = "#e5e0d2"
NORTH_LIGHT = "#f4f0e4"
NORTH_JOINT = "#d4cfc0"
NORTH_SHADE = "#bbb7a6"
NORTH_DEEP = "#8b887c"
GALLERY_VOID = "#434a4e"
GALLERY_BACK = "#626868"

# Middle Block (前棟) & SE Wing: crisp small white square mosaic tiles (小口磁磚).
TILE_BASE = "#ebe8de"
TILE_LIGHT = "#f8f6ee"
TILE_JOINT = "#d6d3c8"
TILE_SHADE = "#b9b8ae"
TILE_DEEP = "#8a8d88"

# Central-West 3F dark maroon-red stairwell / utility tower accent.
MAROON_BASE = "#8e403d"
MAROON_LIGHT = "#aa5651"
MAROON_DARK = "#622a29"

# Ground plinth, dark window frames, reflective glazing, 1F grilles & AC condensers.
PLINTH = "#959790"
PLINTH_LIGHT = "#b3b4ac"
PLINTH_DARK = "#6a6d69"

INK = "#29333a"
FRAME_MID = "#4a565e"
GLASS_A = "#3d525c"
GLASS_B = "#4e6772"
GLASS_C = "#31434c"
GLASS_GLINT = "#8caab1"
GLASS_WARM = "#9f9376"
GRILLE = "#c9cdc9"

AC_BODY = "#f0efe8"
AC_SHADE = "#9ea29c"
AC_FAN = "#50585c"

# White/silver HVAC ductwork, exhaust risers, and east cylindrical cooling tower.
DUCT_LIGHT = "#f4f5f0"
DUCT_MID = "#d3d6d0"
DUCT_SHADE = "#939895"
DUCT_DARK = "#5e6466"

# North Block roof: bright white waterproofed deck inside concrete perimeter apron + dark penthouse.
N_APRON = "#c2bfb5"
N_APRON_SEAM = "#aeaba0"
N_WHITE = "#ecece5"
N_WHITE_LIGHT = "#f7f7f2"
N_WHITE_WEATH = "#d6d5cc"
PENT_TOP = "#4e4b47"
PENT_RIB = "#3d3b38"
PENT_SUN = "#dad6ca"
PENT_SHADE = "#aaa79d"
ROOF_ACCENT = "#783a38"

# Middle Block roof: iconic L-shaped cream corrugated sheds + dark west deck + tan east concrete.
SHED_TOP = "#efe7cf"
SHED_SUN_SLOPE = "#f7f2e2"
SHED_SHADE_SLOPE = "#e2d9bf"
SHED_LIGHT = "#fdfaf0"
SHED_RIB = "#d4cbb2"
SHED_SHADE = "#bfb59c"
SHED_WALL_SUN = "#e7e1cf"
SHED_WALL_SHADE = "#bbb5a3"
WEST_DECK = "#62615c"
WEST_DECK_LIGHT = "#76756f"
WEST_DECK_DARK = "#4b4a46"
MID_DECK = "#b4afa3"
MID_DECK_SEAM = "#9d988c"

# SE Wing roof: flat weathered mossy olive-grey-tan concrete slab.
SE_ROOF = "#9da185"
SE_ROOF_LIGHT = "#aeb296"
SE_ROOF_MOSS = "#858d6f"
SE_ROOF_SEAM = "#8a8e76"

# South chamfered entrance pavilion: dark weathered charcoal flat deck + crisp white parapet.
PORCH_DECK = "#6d6b66"
PORCH_LIGHT = "#817f79"
PORCH_DARK = "#55544f"

# Shared parapet & rooftop cast-shadow palette.
PARAPET_TOP = "#f1efe7"
PARAPET_MID = "#d8d5cc"
PARAPET_IN = "#9c9b92"
ROOF_SHADOW = "#7d7b74"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _normalize_ring(rings):
    """Canonicalize the 22-vertex footprint independent of winding or start vertex.

    Returns vertices wound CCW in screen coordinates (signed_area < 0) starting at
    c[0] = (262.0, 228.5) (NE corner of 4F North Block), so the longest edge
    c[0]->c[1] runs straight East->West along the 4F North facade and all six
    camera-facing perimeter edges run strictly left-to-right (+x) from c[17] to c[1].
    Returns None if the footprint has been edited away from the authored trace.
    """
    if len(rings) != 1 or len(rings[0]) != 22:
        return None
    ring = list(rings[0])
    # Ensure CCW in screen coords (y-down -> signed_area < 0) so front edges run +x.
    if sum(a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])) > 0:
        ring.reverse()
    # Start at the unique longest edge (149.0 px North facade: (262.0, 228.5) -> (376.0, 132.5)).
    start = max(
        range(len(ring)),
        key=lambda i: ring[i].distance_to(ring[(i + 1) % len(ring)]),
    )
    ring = ring[start:] + ring[:start]

    expected = (
        (0, (262.0, 228.5)),
        (1, (376.0, 132.5)),
        (2, (321.0, 66.5)),
        (4, (283.5, 77.0)),
        (7, (291.5, 34.0)),
        (8, (268.5, 5.5)),
        (10, (235.0, 1.0)),
        (11, (160.5, 64.0)),
        (13, (157.0, 29.5)),
        (14, (106.0, 25.0)),
        (15, (96.0, 36.5)),
        (16, (74.5, 14.5)),
        (17, (0.5, 77.0)),
        (18, (59.5, 143.0)),
        (19, (85.5, 125.0)),
        (20, (144.5, 190.5)),
        (21, (195.0, 153.5)),
    )
    for idx, target in expected:
        if ring[idx].distance_to(target) > 3.8:
            return None
    return ring


def _axes(c):
    """Architectural local axes: along (East->West) and inward (North->South)."""
    along = (c[1] - c[0]).normalize()
    inward = pygame.Vector2(-along.y, along.x)
    if (c[2] - c[1]).dot(inward) < 0:
        inward = -inward
    return along, inward


def _partition_masks(mask, c):
    """Split footprint into 4 mutually exclusive stepped architectural sub-volumes."""
    w, h = mask.get_size()
    rem = mask.copy()

    def carve(poly):
        cut = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(cut, (255, 255, 255, 255), poly)
        part = rem.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
        rem.erase(part, (0, 0))
        return part

    along, inward = _axes(c)
    origin_p = c[0]

    def uv_pt(u, v):
        return origin_p + along * u + inward * v

    # 1. 1F South chamfered entrance pavilion (v >= 192.2, u in [-2.5, 52.0]; covers c[11]..c[15]).
    porch_mask = carve([
        uv_pt(-2.5, 192.2),
        uv_pt(52.0, 192.2),
        uv_pt(52.0, 285.0),
        uv_pt(-2.5, 285.0),
    ])

    # 2. 2F South-East annex wing (v >= 191.8, u < -2.5; covers c[15]..c[19]).
    se_mask = carve([
        uv_pt(-130.0, 191.8),
        uv_pt(-2.5, 191.8),
        uv_pt(-2.5, 310.0),
        uv_pt(-130.0, 310.0),
    ])

    # 3. 4F North Block / 後棟 (stepped cleanly inside West slot c[2]-c[3]-c[4] so zero
    #    pixels of Middle Block's NW shoulder c[5] leak into the taller 4F volume).
    north_mask = carve([
        uv_pt(-10.0, -15.0),
        uv_pt(175.0, -15.0),
        uv_pt(175.0, 92.0),
        uv_pt(114.5, 92.0),
        uv_pt(114.5, 100.8),
        uv_pt(-10.0, 100.8),
    ])

    # 4. 3F Central / Front Block / 前棟 (remaining core + NW maroon stairwell bay).
    mid_mask = rem
    return north_mask, mid_mask, se_mask, porch_mask


def _concrete_wall(surface, rect, tone, rng):
    """Smooth warm cream painted concrete & stucco texture (4F North Block)."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    base = _tone(NORTH_BASE, tone)
    light = _tone(NORTH_LIGHT, tone)
    joint = _tone(NORTH_JOINT, tone)
    shade = _tone(NORTH_SHADE, tone)
    surface.fill(base, rect)
    for y in range(y0 + 3, y0 + h, 5):
        surface.fill(joint, (x0, y, w, 1))
    for _ in range(max(1, w * h // 26)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((light, shade)), (rx, ry, min(2, x0 + w - rx), 1))


def _mosaic_wall(surface, rect, tone, rng):
    """Crisp small white square ceramic mosaic tile texture (前棟 & SE Wing)."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    base = _tone(TILE_BASE, tone)
    light = _tone(TILE_LIGHT, tone)
    joint = _tone(TILE_JOINT, tone)
    shade = _tone(TILE_SHADE, tone)
    surface.fill(base, rect)
    # Fine horizontal & vertical small mosaic grout lines.
    for y in range(y0 + 2, y0 + h, 3):
        surface.fill(joint, (x0, y, w, 1))
    for x in range(x0 + 2, x0 + w, 3):
        for y in range(y0, y0 + h, 3):
            surface.set_at((x, y), joint)
    for _ in range(max(1, w * h // 24)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((light, shade)), (rx, ry, 1, 1))


def _plinth_band(surface, w, h, tone, rng, height=3):
    """Weathered grey concrete ground plinth."""
    top = h - height
    surface.fill(_tone(PLINTH, tone), (0, top, w, height))
    for _ in range(max(1, w * height // 4)):
        surface.set_at(
            (rng.randrange(w), rng.randrange(top, h)),
            _tone(rng.choice((PLINTH_LIGHT, PLINTH_DARK)), tone),
        )
    surface.fill(_tone(PLINTH_LIGHT, tone), (0, top, w, 1))
    surface.fill(_tone(PLINTH_DARK, tone), (0, h - 1, w, 1))


def _ac_unit(surface, x, y, tone, *, small=False):
    """Window or split-system AC condenser mounted on wall bracket or window bay."""
    w, h = (3, 2) if small else (4, 3)
    if x < 0 or y < 0 or x + w > surface.get_width() or y + h > surface.get_height():
        return
    surface.fill(_tone(AC_BODY, tone), (x, y, w, h))
    surface.fill(_tone(AC_FAN, tone), (x + 1, y + 1, max(1, w - 2), max(1, h - 1)))
    if y + h < surface.get_height():
        surface.fill(_tone(AC_SHADE, tone), (x, y + h, w, 1))


def _exhaust_pipe(surface, x, y0, y1, width, tone):
    """White exterior vertical rainwater downpipe or laboratory exhaust riser."""
    h = max(0, y1 - y0)
    if h <= 0 or x < 0 or x + width > surface.get_width():
        return
    if x + width < surface.get_width():
        surface.fill(_tone(TILE_DEEP, tone), (x + width, y0, 1, h))
    surface.fill(_tone(DUCT_MID, tone), (x, y0, width, h))
    surface.fill(_tone(DUCT_LIGHT, tone), (x, y0, 1, h))
    for cy in range(y0 + 4, y1 - 1, 8):
        surface.fill(_tone(DUCT_DARK, tone), (x, cy, width, 1))


def _box_window(surface, x, y, w, h, tone, rng, *, grille=False, ac=False):
    """Deeply recessed square/rectangular window inside protruding white concrete box surround."""
    if w < 4 or h < 4:
        return
    # Protruding concrete box surround (bright top/left lip, shaded right/bottom shadow).
    if x > 0 and y > 0:
        surface.fill(_tone(TILE_LIGHT, tone), (x - 1, y - 1, w + 2, 1))
        surface.fill(_tone(TILE_LIGHT, tone), (x - 1, y - 1, 1, h + 2))
    if x + w < surface.get_width():
        surface.fill(_tone(TILE_SHADE, tone), (x + w, y, 1, h + 1))
    if y + h < surface.get_height():
        surface.fill(_tone(TILE_DEEP, tone), (x - 1, y + h, w + 2, 1))
    # Dark anodized window frame & recessed shadow lintel.
    surface.fill(_tone(INK, tone), (x, y, w, h))
    surface.fill(_tone(FRAME_MID, tone), (x + 1, y, max(1, w - 2), 1))
    inner_w = w - 2
    inner_h = h - 2
    if inner_w > 0 and inner_h > 0:
        if inner_w >= 5:
            mid = x + w // 2
            panes = ((x + 1, mid - (x + 1)), (mid + 1, (x + w - 1) - (mid + 1)))
        else:
            panes = ((x + 1, inner_w),)
        for px, pw in panes:
            if pw <= 0:
                continue
            glass = _tone(GLASS_WARM if rng.random() < 0.14 else rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone)
            surface.fill(glass, (px, y + 1, pw, inner_h))
            surface.fill(_tone(GLASS_GLINT, tone), (px, y + 1, max(1, pw - 1), 1))
            if grille:
                for gx in range(px, px + pw, 2):
                    surface.fill(_tone(GRILLE, tone), (gx, y + 1, 1, inner_h))
    if ac and w >= 5 and h >= 4:
        ax = x + 1 if rng.randrange(2) == 0 else x + w - 4
        _ac_unit(surface, ax, y + h - 2, tone, small=True)


def _ribbon_window(surface, x, y, w, h, tone, rng, *, ac=False):
    """Recessed horizontal window bay on the 4F cream concrete North Block."""
    if w < 3 or h < 3:
        return
    if y > 0:
        surface.fill(_tone(NORTH_DEEP, tone), (x, y - 1, w, 1))
    surface.fill(_tone(INK, tone), (x, y, w, h))
    inner_w, inner_h = w - 2, h - 2
    if inner_w > 0 and inner_h > 0:
        glass = _tone(GLASS_WARM if rng.random() < 0.12 else rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone)
        surface.fill(glass, (x + 1, y + 1, inner_w, inner_h))
        surface.fill(_tone(GLASS_GLINT, tone), (x + 1, y + 1, max(1, inner_w - 1), 1))
        if inner_w >= 5:
            surface.fill(_tone(FRAME_MID, tone), (x + w // 2, y + 1, 1, inner_h))
    if y + h < surface.get_height():
        surface.fill(_tone(NORTH_LIGHT, tone), (x, y + h, w, 1))
    if ac and w >= 5:
        _ac_unit(surface, x + 1, y + h - 1, tone, small=True)


def _paint_north_facade(width, tone, rng):
    """4F North Block long North facade (edge c[0]->c[1], facing 北校區廢水處理廠)."""
    wall = pygame.Surface((width, NORTH_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, NORTH_H), tone, rng)

    # Reserve far-right (West/NW corner) for the stacked cantilevered balcony bay (step_760_shot_2).
    nw_balc_x = max(width - 17, round(width * 0.85))
    main_l = 4
    main_r = nw_balc_x - 2

    # Continuous projecting bright white concrete roof fascia beam & deep soffit shadow at top of 4F.
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, width, 2))
    wall.fill(_tone(NORTH_LIGHT, tone), (0, 2, width, 1))
    wall.fill(_tone(NORTH_BASE, tone), (0, 3, width, 1))
    wall.fill(_tone(NORTH_DEEP, tone), (0, 4, main_r, 1))

    # 8 structural classroom/lab bays across the smooth cream North facade.
    bays = 8
    span = main_r - main_l
    for i in range(bays):
        bx0 = main_l + i * span // bays
        bx1 = main_l + (i + 1) * span // bays
        pier_w = 2
        rec_x = bx0 + pier_w
        rec_w = bx1 - rec_x - 1

        # Expressed full-height vertical concrete column pier.
        wall.fill(_tone(NORTH_LIGHT, tone), (bx0, NORTH_PARAPET, 1, NORTH_H - NORTH_PARAPET - NORTH_PLINTH))
        wall.fill(_tone(NORTH_BASE, tone), (bx0 + 1, NORTH_PARAPET, 1, NORTH_H - NORTH_PARAPET - NORTH_PLINTH))
        if rec_w < 3:
            continue

        # 4F (floor=0): Iconic recessed open corridor/gallery behind concrete piers!
        y4 = NORTH_PARAPET + 1
        wall.fill(_tone(GALLERY_VOID, tone), (rec_x, y4, rec_w, 7))
        wall.fill(_tone(GALLERY_BACK, tone), (rec_x + 1, y4 + 3, max(1, rec_w - 2), 4))
        # Subtle interior corridor window glint deep inside the gallery.
        if rec_w >= 5:
            wall.fill(_tone(GLASS_A, tone), (rec_x + 2, y4 + 3, rec_w - 4, 2))
        # Crisp bright horizontal 4F parapet handrail ledge beneath the open gallery.
        wall.fill(_tone(NORTH_LIGHT, tone), (rec_x, y4 + 7, rec_w, 1))
        wall.fill(_tone(NORTH_BASE, tone), (rec_x, y4 + 8, rec_w, 2))
        wall.fill(_tone(NORTH_SHADE, tone), (rec_x, y4 + 10, rec_w, 1))

        # 3F & 2F (floor=1, 2): Recessed horizontal classroom window bands + projecting sill ledges.
        for floor in (1, 2):
            wy = NORTH_PARAPET + floor * NORTH_STOREY + 2
            _ribbon_window(wall, rec_x, wy, rec_w, 5, tone, rng, ac=(floor == 2 and i % 3 == 1))
            wall.fill(_tone(NORTH_LIGHT, tone), (rec_x, wy + 5, rec_w, 1))
            wall.fill(_tone(NORTH_BASE, tone), (rec_x, wy + 6, rec_w, 2))
            wall.fill(_tone(NORTH_SHADE, tone), (rec_x, wy + 8, rec_w, 1))

        # 1F (floor=3): Continuous dark horizontal window/vent strip + dense split AC condensers!
        y1 = NORTH_PARAPET + 3 * NORTH_STOREY + 2
        _ribbon_window(wall, rec_x, y1, rec_w, 5, tone, rng)
        if i % 2 == 0 or i in (1, 5):
            _ac_unit(wall, rec_x + 1, y1 + 4, tone, small=False)
        if rec_w >= 9 and i in (2, 4, 6):
            _ac_unit(wall, rec_x + rec_w - 4, y1 + 4, tone, small=True)

    # Closing pier beside the NW projecting balcony bay.
    wall.fill(_tone(NORTH_LIGHT, tone), (main_r, NORTH_PARAPET, 1, NORTH_H - NORTH_PARAPET - NORTH_PLINTH))
    wall.fill(_tone(NORTH_DEEP, tone), (main_r + 1, NORTH_PARAPET, 1, NORTH_H - NORTH_PARAPET - NORTH_PLINTH))

    # Stacked cantilevered NW stairwell/balcony corner (step_760_shot_2!).
    bw = width - nw_balc_x
    if bw >= 6:
        # 4F bold overhanging white concrete roof hood.
        wall.fill(_tone(TILE_LIGHT, tone), (nw_balc_x, 2, bw - 1, 2))
        wall.fill(_tone(NORTH_DEEP, tone), (nw_balc_x, 4, bw - 1, 1))
        wall.fill(_tone(GALLERY_VOID, tone), (nw_balc_x + 1, 5, bw - 3, 6))
        # 3F cantilevered balcony with crisp vertical metal bar railing & bright slab projection.
        y3b = NORTH_PARAPET + NORTH_STOREY
        wall.fill(_tone(GALLERY_VOID, tone), (nw_balc_x + 1, y3b + 1, bw - 3, 5))
        for rx in range(nw_balc_x + 1, width - 2, 2):
            wall.fill(_tone(GRILLE, tone), (rx, y3b + 3, 1, 4))
        wall.fill(_tone(TILE_LIGHT, tone), (nw_balc_x + 1, y3b + 3, bw - 2, 1))
        wall.fill(_tone(TILE_LIGHT, tone), (nw_balc_x - 1, y3b + 7, bw, 2))
        wall.fill(_tone(NORTH_DEEP, tone), (nw_balc_x - 1, y3b + 9, bw, 1))
        # 2F cantilevered solid concrete parapet balcony.
        y2b = NORTH_PARAPET + 2 * NORTH_STOREY
        wall.fill(_tone(GALLERY_VOID, tone), (nw_balc_x + 1, y2b + 1, bw - 3, 4))
        wall.fill(_tone(TILE_LIGHT, tone), (nw_balc_x - 1, y2b + 5, bw, 1))
        wall.fill(_tone(NORTH_LIGHT, tone), (nw_balc_x - 1, y2b + 6, bw, 3))
        wall.fill(_tone(NORTH_DEEP, tone), (nw_balc_x - 1, y2b + 9, bw, 1))
        # 1F raised concrete stoop with white pipe handrail.
        y1b = NORTH_PARAPET + 3 * NORTH_STOREY
        wall.fill(_tone(INK, tone), (nw_balc_x + 2, y1b + 2, max(3, bw - 5), 6))
        wall.fill(_tone(TILE_LIGHT, tone), (nw_balc_x, y1b + 5, bw - 1, 1))
        for rx in range(nw_balc_x + 1, width - 2, 3):
            wall.fill(_tone(TILE_LIGHT, tone), (rx, y1b + 5, 1, 4))

    _plinth_band(wall, width, NORTH_H, tone, rng, height=NORTH_PLINTH)
    wall.fill(_tone(NORTH_LIGHT, tone), (0, 0, 1, NORTH_H))
    wall.fill(_tone(NORTH_DEEP, tone), (width - 1, 0, 1, NORTH_H))
    return wall


def _paint_north_east_end(width, tone, rng):
    """4F North Block sunlit East end wall (edge c[21]->c[0])."""
    wall = pygame.Surface((width, NORTH_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, NORTH_H), tone, rng)

    # Crisp roof fascia & floor-slab horizontal reveals.
    wall.fill(_tone(NORTH_LIGHT, tone), (0, 0, width, 2))
    wall.fill(_tone(NORTH_BASE, tone), (0, 2, width, 2))
    wall.fill(_tone(NORTH_SHADE, tone), (0, 4, width, 1))
    for floor in range(1, NORTH_FLOORS):
        sy = NORTH_PARAPET + floor * NORTH_STOREY
        wall.fill(_tone(NORTH_SHADE, tone), (0, sy, width, 1))
        wall.fill(_tone(NORTH_LIGHT, tone), (0, sy + 1, width, 1))

    # Open 4F gallery corner return on the right (North-East) third + stair/corridor windows.
    gal_x = max(width - 18, round(width * 0.68))
    gal_w = width - gal_x - 3
    if gal_w >= 6:
        wall.fill(_tone(GALLERY_VOID, tone), (gal_x, NORTH_PARAPET + 1, gal_w, 7))
        wall.fill(_tone(NORTH_LIGHT, tone), (gal_x, NORTH_PARAPET + 8, gal_w, 1))

    # Four rhythmic window bays along the East end (1F–3F + upper 4F lab windows).
    bays = 4
    left_pad, right_pad = 5, 5
    span = width - left_pad - right_pad
    for i in range(bays):
        bx = left_pad + i * span // bays
        bw = max(5, span // bays - 5)
        for floor in range(NORTH_FLOORS):
            if floor == 0 and bx >= gal_x - 3:
                continue
            wy = NORTH_PARAPET + floor * NORTH_STOREY + 2
            _ribbon_window(wall, bx, wy, bw, 5, tone, rng, ac=(floor in (1, 2) and i == 1))
            if floor == 3 and i in (0, 2):
                _ac_unit(wall, bx + 1, wy + 5, tone, small=True)

    # Exterior white vertical rainwater downpipe & utility riser near the South-East junction.
    _exhaust_pipe(wall, 3, NORTH_PARAPET, NORTH_H - NORTH_PLINTH, 2, tone)
    _exhaust_pipe(wall, max(8, gal_x - 4), NORTH_PARAPET, NORTH_H - NORTH_PLINTH, 2, tone)

    _plinth_band(wall, width, NORTH_H, tone, rng, height=NORTH_PLINTH)
    wall.fill(_tone(NORTH_LIGHT, tone), (0, 0, 2, NORTH_H))
    wall.fill(_tone(NORTH_SHADE, tone), (width - 1, 0, 1, NORTH_H))
    return wall


def _paint_mid_east_end(width, tone, rng):
    """3F Middle Block / 前棟 sunlit East end wall (edge c[19]->c[20]).

    Crisp small white square mosaic tiles with 3 tiers of protruding concrete box-framed
    windows, 1F vertical silver security grilles, and ground-level split AC condensers.
    """
    wall = pygame.Surface((width, MID_H), pygame.SRCALPHA)
    _mosaic_wall(wall, (0, 0, width, MID_H), tone, rng)

    # Crisp white parapet coping & continuous floor-slab concrete trim bands.
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(TILE_BASE, tone), (0, 1, width, 2))
    wall.fill(_tone(TILE_SHADE, tone), (0, 3, width, 1))
    for floor in range(1, MID_FLOORS):
        sy = MID_PARAPET + floor * MID_STOREY
        wall.fill(_tone(TILE_LIGHT, tone), (0, sy - 1, width, 1))
        wall.fill(_tone(TILE_SHADE, tone), (0, sy, width, 1))

    bays = max(3, round((width - 8) / 13))
    pad = 4
    span = width - pad * 2
    for i in range(bays):
        bx = pad + i * span // bays + 2
        bw = max(5, span // bays - 4)
        for floor in range(MID_FLOORS):
            wy = MID_PARAPET + floor * MID_STOREY + 2
            _box_window(
                wall,
                bx,
                wy,
                bw,
                6,
                tone,
                rng,
                grille=(floor == MID_FLOORS - 1),
                ac=(floor in (0, 1) and (i + floor) % 3 == 0),
            )
            if floor == MID_FLOORS - 1 and i % 2 == 0:
                _ac_unit(wall, bx + 1, MID_H - MID_PLINTH - 3, tone, small=True)

    _exhaust_pipe(wall, width - 4, MID_PARAPET, MID_H - MID_PLINTH, 2, tone)
    _plinth_band(wall, width, MID_H, tone, rng, height=MID_PLINTH)
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, 2, MID_H))
    wall.fill(_tone(TILE_SHADE, tone), (width - 1, 0, 1, MID_H))
    return wall


def _paint_mid_north_step(width, tone, rng):
    """3F Middle Block shaded North step wall (edge c[20]->c[21]) with exhaust risers."""
    wall = pygame.Surface((width, MID_H), pygame.SRCALPHA)
    _mosaic_wall(wall, (0, 0, width, MID_H), tone, rng)

    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(TILE_BASE, tone), (0, 1, width, 2))
    wall.fill(_tone(TILE_SHADE, tone), (0, 3, width, 1))
    for floor in range(1, MID_FLOORS):
        sy = MID_PARAPET + floor * MID_STOREY
        wall.fill(_tone(TILE_LIGHT, tone), (0, sy - 1, width, 1))
        wall.fill(_tone(TILE_SHADE, tone), (0, sy, width, 1))

    bays = max(2, round((width - 10) / 13))
    pad = 4
    span = max(8, width - pad * 2 - 4)
    for i in range(bays):
        bx = pad + i * span // bays + 1
        bw = max(5, span // bays - 4)
        for floor in range(MID_FLOORS):
            wy = MID_PARAPET + floor * MID_STOREY + 2
            _box_window(
                wall,
                bx,
                wy,
                bw,
                6,
                tone,
                rng,
                grille=(floor == MID_FLOORS - 1),
                ac=(floor == 1 and i % 2 == 1),
            )
            if floor == MID_FLOORS - 1 and i % 2 == 1:
                _ac_unit(wall, bx + 1, MID_H - MID_PLINTH - 3, tone, small=True)

    # White laboratory exhaust risers climbing into the lightwell slot ductwork.
    if width >= 18:
        _exhaust_pipe(wall, width - 8, 2, MID_H - MID_PLINTH, 2, tone)
        _exhaust_pipe(wall, width - 5, 2, MID_H - 12, 2, tone)

    _plinth_band(wall, width, MID_H, tone, rng, height=MID_PLINTH)
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, 1, MID_H))
    wall.fill(_tone(TILE_DEEP, tone), (width - 1, 0, 1, MID_H))
    return wall


def _paint_se_wall(width, tone, rng, *, is_east=True):
    """2F South-East annex wing wall (edges c[17]->c[18] East & c[18]->c[19] North).

    Features small white square mosaic tiles, box-framed windows, 1F vertical grilles +
    split AC row, and the signature elevated white concrete sunshade beam floating on short
    stub pillars above the 2F roof slab (step_723_shot_3 & step_760_shot_3).
    """
    wall = pygame.Surface((width, SE_H), pygame.SRCALPHA)
    _mosaic_wall(wall, (0, 0, width, SE_H), tone, rng)

    # Signature elevated white concrete horizontal sunshade beam on stub pillars!
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(TILE_BASE, tone), (0, 1, width, 2))
    # Narrow shadowed open gap under the floating sunshade beam, broken by short concrete stub piers.
    wall.fill(_tone(GALLERY_VOID, tone), (0, 3, width, 2))
    pillar_step = 11 if width >= 22 else 8
    for px in range(2, width - 2, pillar_step):
        wall.fill(_tone(TILE_LIGHT, tone), (px, 3, 2, 2))
    # Crisp roof-slab soffit brow directly below the gap.
    wall.fill(_tone(TILE_LIGHT, tone), (0, SE_BEAM, width, 1))
    wall.fill(_tone(TILE_SHADE, tone), (0, SE_BEAM + 1, width, 1))

    # Horizontal 2F/1F floor-slab divider.
    mid_y = SE_BEAM + SE_STOREY
    wall.fill(_tone(TILE_LIGHT, tone), (0, mid_y - 1, width, 1))
    wall.fill(_tone(TILE_SHADE, tone), (0, mid_y, width, 1))

    bays = max(2, round((width - 6) / 11))
    pad = 3
    span = max(8, width - pad * 2)
    for i in range(bays):
        bx = pad + i * span // bays + 1
        bw = max(5, span // bays - 3)
        for floor in range(SE_FLOORS):
            wy = SE_BEAM + floor * SE_STOREY + 2
            _box_window(
                wall,
                bx,
                wy,
                bw,
                6,
                tone,
                rng,
                grille=(floor == 1),
                ac=(floor == 0 and i % 2 == 0),
            )
            # Signature row of ground-level split AC condensers along the 1F SE plinth!
            if floor == 1 and (is_east or i == 0):
                _ac_unit(wall, bx + 1, SE_H - SE_PLINTH - 3, tone, small=True)

    _plinth_band(wall, width, SE_H, tone, rng, height=SE_PLINTH)
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, 2 if is_east else 1, SE_H))
    wall.fill(_tone(TILE_SHADE if is_east else TILE_DEEP, tone), (width - 1, 0, 1, SE_H))
    return wall


def _paint_maroon_tower_wall(width, tone, rng):
    """3F dark maroon-red NW stairwell/utility tower wall (edge c[7]->c[6], step_525_shot_2)."""
    wall = pygame.Surface((width, MID_H), pygame.SRCALPHA)
    base = _tone(MAROON_BASE, tone)
    light = _tone(MAROON_LIGHT, tone)
    dark = _tone(MAROON_DARK, tone)
    wall.fill(base)
    for _ in range(max(1, width * MID_H // 18)):
        rx = rng.randrange(width)
        ry = rng.randrange(MID_H)
        wall.set_at((rx, ry), rng.choice((light, dark)))
    # Crisp coping & horizontal floor-slab relief bands matching step_525_shot_2.
    wall.fill(light, (0, 0, width, 2))
    wall.fill(dark, (0, 2, width, 1))
    for floor in (1, 2):
        sy = MID_PARAPET + floor * MID_STOREY
        wall.fill(light, (0, sy - 1, width, 1))
        wall.fill(dark, (0, sy, width, 1))
    # Narrow vertical stairwell slit window + 1F recessed side doorway hood.
    if width >= 8:
        sx = width // 2 - 1
        for wy in (7, 18):
            wall.fill(_tone(INK, tone), (sx, wy, 3, 6))
            wall.fill(_tone(GLASS_A, tone), (sx + 1, wy + 1, 1, 4))
        wall.fill(_tone(TILE_LIGHT, tone), (2, MID_H - 12, max(4, width - 4), 2))
        wall.fill(_tone(INK, tone), (3, MID_H - 10, max(3, width - 6), 7))
    _plinth_band(wall, width, MID_H, tone, rng, height=MID_PLINTH)
    wall.fill(light, (0, 0, 1, MID_H))
    wall.fill(dark, (width - 1, 0, 1, MID_H))
    return wall


def _paint_porch_wall(width, tone):
    """1F South chamfered entrance pavilion cheek wall (warm white concrete & fluted canopy)."""
    wall = pygame.Surface((width, PORCH_H), pygame.SRCALPHA)
    wall.fill(_tone(TILE_BASE, tone))
    # Fluted horizontal entrance canopy fascia.
    wall.fill(_tone(TILE_LIGHT, tone), (0, 0, width, 2))
    wall.fill(_tone(TILE_BASE, tone), (0, 2, width, 3))
    for x in range(1, width, 2):
        wall.fill(_tone(TILE_SHADE, tone), (x, 2, 1, 3))
    wall.fill(_tone(TILE_DEEP, tone), (0, 5, width, 1))
    wall.fill(_tone(TILE_SHADE, tone), (0, 6, width, PORCH_H - 9))
    wall.fill(_tone(PLINTH, tone), (0, PORCH_H - 3, width, 3))
    return wall


def _emit_subvolume_walls(sub_mask, height, edge_fn, emit_fn, *, slice_w=3):
    """Emit crisp column-sheared facade strips standing directly on sub_mask's bottom pixels."""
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


def _draw_parapet_rim(surface, mask, pad, *, top_col=PARAPET_TOP, mid_col=PARAPET_MID, in_col=PARAPET_IN):
    """Draw crisp 3-pixel inset parapet coping around any irregular roof mask."""
    eroded = mask
    for color in (top_col, mid_col, in_col):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim_surf = rim.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
        surface.blit(rim_surf, (0, pad))
        eroded = inner


def _draw_box_3d(surface, pt_fn, u0, v0, u1, v1, rise, *,
                 top_col, sun_col, shade_col, shadow_col=ROOF_SHADOW,
                 rib_col=None, rib_along_v=False, ridge_glint=None,
                 coping_col=PARAPET_TOP, louver=False):
    """Draw a 3D extruded rooftop penthouse / corrugated shed / mechanical box in local (u, v, z)."""
    sh_u = max(3, min(8, rise // 2 + 2))
    sh_v = max(3, min(8, rise // 2 + 2))
    # Cast shadow falling right / down-right (+u, -v), matching campus sunlight from left/SW.
    sh_pts = [
        pt_fn(u0 + 2, v0 - sh_v, 0),
        pt_fn(u1 + sh_u, v0 - sh_v, 0),
        pt_fn(u1 + sh_u, v1 - 2, 0),
        pt_fn(u0 + 2, v1 - 2, 0),
    ]
    pygame.draw.polygon(surface, shadow_col, sh_pts)

    # Sunlit East face (u = u0, v0 -> v1) & shaded North face (v = v0, u0 -> u1).
    pygame.draw.polygon(surface, sun_col, [
        pt_fn(u0, v0, 0), pt_fn(u0, v1, 0), pt_fn(u0, v1, rise), pt_fn(u0, v0, rise),
    ])
    pygame.draw.polygon(surface, shade_col, [
        pt_fn(u0, v0, 0), pt_fn(u1, v0, 0), pt_fn(u1, v0, rise), pt_fn(u0, v0, rise),
    ])
    if louver and rise >= 7:
        for z_off in (3, 6):
            pygame.draw.line(surface, INK, pt_fn(u0 + 3, v0, z_off), pt_fn(u1 - 3, v0, z_off), 1)
    pygame.draw.line(surface, DUCT_DARK, pt_fn(u0, v0, 0), pt_fn(u1, v0, 0), 1)
    pygame.draw.line(surface, DUCT_DARK, pt_fn(u0, v0, 0), pt_fn(u0, v1, 0), 1)
    pygame.draw.line(surface, coping_col, pt_fn(u0, v0, 0), pt_fn(u0, v0, rise), 1)

    top_poly = [pt_fn(u0, v0, rise), pt_fn(u1, v0, rise), pt_fn(u1, v1, rise), pt_fn(u0, v1, rise)]
    pygame.draw.polygon(surface, top_col, top_poly)
    if rib_col is not None:
        if rib_along_v:
            for u in range(round(u0) + 3, round(u1) - 1, 4):
                pygame.draw.line(surface, rib_col, pt_fn(u, v0 + 1, rise), pt_fn(u, v1 - 1, rise), 1)
        else:
            for v in range(round(v0) + 3, round(v1) - 1, 4):
                pygame.draw.line(surface, rib_col, pt_fn(u0 + 1, v, rise), pt_fn(u1 - 1, v, rise), 1)
    if ridge_glint is not None:
        # Bright sunlit ridge strip across a pitched corrugated metal shed roof.
        mode, a0, a1 = ridge_glint
        if mode == "v":
            pygame.draw.polygon(surface, SHED_LIGHT, [
                pt_fn(u0 + 2, a0, rise), pt_fn(u1 - 2, a0, rise),
                pt_fn(u1 - 2, a1, rise), pt_fn(u0 + 2, a1, rise),
            ])
        else:
            pygame.draw.polygon(surface, SHED_LIGHT, [
                pt_fn(a0, v0 + 2, rise), pt_fn(a1, v0 + 2, rise),
                pt_fn(a1, v1 - 2, rise), pt_fn(a0, v1 - 2, rise),
            ])
    pygame.draw.lines(surface, coping_col, True, top_poly, 1)


def _draw_cylinder_3d(surface, pt_fn, u, v, radius, rise, *, light_col, mid_col, shade_col):
    """Draw a vertical cylindrical cooling tower / exhaust stack in 3/4 oblique view."""
    bx, by = pt_fn(u, v, 0)
    tx, ty = pt_fn(u, v, rise)
    pygame.draw.ellipse(surface, ROOF_SHADOW, (bx - radius + 2, by - radius // 2 + 1, radius * 2 + 4, radius + 3))
    pygame.draw.rect(surface, mid_col, (tx - radius, ty, radius * 2, rise))
    pygame.draw.rect(surface, light_col, (tx - radius, ty, max(1, radius - 1), rise))
    pygame.draw.rect(surface, shade_col, (tx + 1, ty, max(1, radius - 1), rise))
    pygame.draw.ellipse(surface, shade_col, (bx - radius, by - max(2, radius // 2), radius * 2, max(4, radius)))
    pygame.draw.ellipse(surface, light_col, (tx - radius, ty - max(2, radius // 2), radius * 2, max(4, radius)))
    # Inner fan/exhaust opening ring matching the bright white circular rim in satellite view.
    if radius >= 4:
        pygame.draw.ellipse(surface, DUCT_DARK, (tx - radius + 2, ty - max(1, radius // 2) + 1,
                                                (radius - 2) * 2, max(2, radius - 2)))
    pygame.draw.ellipse(surface, DUCT_SHADE, (tx - radius, ty - max(2, radius // 2), radius * 2, max(4, radius)), 1)


def _paint_north_roof(north_mask, c, rng):
    """4F North Block roof: bright white waterproofed slab, NE dark stair penthouse & HVAC row."""
    w, h = north_mask.get_size()
    pad = PENT_RISE + 8
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    def pt(u, v, z=0):
        p = origin_p + along * u + inward * v
        return round(p.x), round(p.y - z) + pad

    # Base grey-beige concrete perimeter apron + gleaming bright white waterproofed central field.
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(N_APRON)
    for u in range(12, 148, 16):
        p0 = origin_p + along * u
        p1 = p0 + inward * 100
        pygame.draw.line(deck, N_APRON_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)

    # Gleaming white waterproof coating rectangle (u = 28..142, v = 13..81), directly matching satellite!
    white_poly = [
        origin_p + along * 28 + inward * 13,
        origin_p + along * 143 + inward * 13,
        origin_p + along * 143 + inward * 82,
        origin_p + along * 28 + inward * 82,
    ]
    pygame.draw.polygon(deck, N_WHITE, [(round(p.x), round(p.y)) for p in white_poly])
    # Subtle expansion grid & weathering inside the bright white roof coating.
    for u in range(42, 138, 18):
        p0 = origin_p + along * u + inward * 14
        p1 = origin_p + along * u + inward * 81
        pygame.draw.line(deck, N_WHITE_WEATH, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for v in (36, 59):
        p0 = origin_p + along * 29 + inward * v
        p1 = origin_p + along * 142 + inward * v
        pygame.draw.line(deck, N_WHITE_WEATH, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for _ in range(north_mask.count() // 26):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if north_mask.get_at((rx, ry)):
            col = deck.get_at((rx, ry))[:3]
            if col[0] > 220:
                deck.fill(rng.choice((N_WHITE_LIGHT, N_WHITE_WEATH)), (rx, ry, rng.randint(1, 3), 1))
            else:
                deck.fill(N_APRON_SEAM, (rx, ry, 2, 1))

    # (Reddish-brown rooftop hatch is rendered as a 3D fixture below rather than a flat patch.)

    deck.blit(
        north_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, north_mask, pad)

    # --- Paint rooftop fixtures back-to-front (descending v, ascending u) ---
    # 1. Varied cluster of HVAC chillers, fan boxes & piping along the South slot & West edge
    #    (directly matching the organic rooftop equipment density in 2026 satellite!).
    for cu, cv, cw, cd, cz in (
        (24, 70, 11, 9, 4),
        (39, 71, 15, 10, 5),
        (58, 72, 9, 8, 3),
        (82, 70, 13, 10, 5),
        (99, 71, 10, 8, 3),
        (114, 67, 17, 12, 6),
        (134, 62, 10, 11, 4),
    ):
        _draw_box_3d(
            roof, pt, cu, cv, cu + cw, cv + cd, cz,
            top_col=DUCT_MID, sun_col=DUCT_LIGHT, shade_col=DUCT_SHADE,
        )
    # Small 3D reddish-brown rooftop access hatch + white cylindrical vent beside it (step_723_shot_1).
    _draw_box_3d(
        roof, pt, 59, 19, 67, 29, 3,
        top_col=ROOF_ACCENT, sun_col=MAROON_LIGHT, shade_col=MAROON_DARK,
        coping_col=N_APRON,
    )
    _draw_cylinder_3d(
        roof, pt, 56, 36, 3, 4,
        light_col=DUCT_LIGHT, mid_col=DUCT_MID, shade_col=DUCT_SHADE,
    )
    # Angled exhaust ducts on the SW-West corner of the white roof (clearly visible in satellite!).
    for du in (108, 120, 132):
        pygame.draw.line(roof, ROOF_SHADOW, pt(du + 2, 46, 0), pt(du - 6, 68, 0), 3)
        pygame.draw.line(roof, DUCT_MID, pt(du, 46, 2), pt(du - 8, 68, 2), 3)
        pygame.draw.line(roof, DUCT_LIGHT, pt(du, 46, 3), pt(du - 8, 68, 3), 1)
    # Cross-roof white exhaust pipe running north-south from slot to the small vent.
    pygame.draw.line(roof, ROOF_SHADOW, pt(58, 38, 0), pt(58, 71, 0), 3)
    pygame.draw.line(roof, DUCT_LIGHT, pt(56, 38, 2), pt(56, 71, 2), 2)

    # 2. HERO LANDMARK: Dark charcoal-brown boxy NE corner stairwell penthouse (+11 px)!
    _draw_box_3d(
        roof, pt, 7, 11, 29, 44, PENT_RISE,
        top_col=PENT_TOP, sun_col=PENT_SUN, shade_col=PENT_SHADE,
        rib_col=PENT_RIB, rib_along_v=False, coping_col=N_APRON, louver=True,
    )

    return roof, pad


def _paint_mid_roof(mid_mask, c, rng):
    """3F Middle Block / 前棟 roof: iconic L-shaped cream metal sheds, east cooling stack,
    dark charcoal-grey west deck with dense HVAC ducts & NW maroon tower parapet rim."""
    w, h = mid_mask.get_size()
    pad = max(SHED_NS_RISE, SHED_EW_RISE, STACK_RISE) + 8
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    def pt(u, v, z=0):
        p = origin_p + along * u + inward * v
        return round(p.x), round(p.y - z) + pad

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(MID_DECK)
    for u in range(-62, 146, 16):
        p0 = origin_p + along * u + inward * 100
        p1 = origin_p + along * u + inward * 194
        pygame.draw.line(deck, MID_DECK_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)

    # Western half: dark charcoal-grey waterproofed flat concrete roof (u = 42..148, v = 104..191).
    west_poly = [
        origin_p + along * 48 + inward * 104,
        origin_p + along * 150 + inward * 104,
        origin_p + along * 150 + inward * 191,
        origin_p + along * 48 + inward * 191,
    ]
    pygame.draw.polygon(deck, WEST_DECK, [(round(p.x), round(p.y)) for p in west_poly])
    # Slightly darker recessed lightwell/gutter strip right along the North slot (v = 101..114).
    slot_poly = [
        origin_p + along * -64 + inward * 101,
        origin_p + along * 148 + inward * 101,
        origin_p + along * 148 + inward * 114,
        origin_p + along * -64 + inward * 114,
    ]
    pygame.draw.polygon(deck, WEST_DECK_DARK, [(round(p.x), round(p.y)) for p in slot_poly])

    # Subtle weathered concrete / waterproof speckle.
    for _ in range(mid_mask.count() // 26):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if mid_mask.get_at((rx, ry)):
            col = deck.get_at((rx, ry))[:3]
            if col[0] < 120:
                deck.fill(rng.choice((WEST_DECK_LIGHT, WEST_DECK_DARK)), (rx, ry, 2, 1))
            else:
                deck.fill(rng.choice((MID_DECK_SEAM, PARAPET_MID)), (rx, ry, 2, 1))

    # Bold dark maroon-red parapet cap along the NW projecting stairwell tower (c[6]-c[7]-c[8]-c[9])!
    maroon_poly = [
        origin_p + along * 124 + inward * 124,
        origin_p + along * 152 + inward * 124,
        origin_p + along * 152 + inward * 168,
        origin_p + along * 124 + inward * 168,
    ]
    pygame.draw.polygon(deck, MAROON_BASE, [(round(p.x), round(p.y)) for p in maroon_poly])
    pygame.draw.polygon(deck, MAROON_LIGHT, [
        origin_p + along * 128 + inward * 128,
        origin_p + along * 147 + inward * 128,
        origin_p + along * 147 + inward * 163,
        origin_p + along * 128 + inward * 163,
    ])
    pygame.draw.polygon(deck, WEST_DECK_DARK, [
        origin_p + along * 131 + inward * 132,
        origin_p + along * 144 + inward * 132,
        origin_p + along * 144 + inward * 159,
        origin_p + along * 131 + inward * 159,
    ])

    deck.blit(
        mid_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, mid_mask, pad)

    # Re-accent the outer rim of the NW maroon stairwell tower with maroon coping!
    maroon_edge = [
        pt(127, 165, 0), pt(149, 165, 0), pt(149, 129, 0), pt(127, 129, 0),
    ]
    pygame.draw.lines(roof, MAROON_BASE, False, maroon_edge, 2)

    # --- Paint rooftop fixtures back-to-front (descending v, ascending u) ---
    # 1. Dark raised equipment penthouse box on the SW dark terrace (u = 84..128, v = 148..184).
    _draw_box_3d(
        roof, pt, 84, 146, 126, 182, 5,
        top_col=WEST_DECK_LIGHT, sun_col=WEST_DECK, shade_col=WEST_DECK_DARK,
        coping_col=PARAPET_IN,
    )

    # 2. Dense white/silver HVAC ductwork & pipe manifolds on center-west terrace (u = 44..116)!
    for pv in (122, 134):
        pygame.draw.line(roof, ROOF_SHADOW, pt(42, pv - 2, 0), pt(116, pv - 2, 0), 3)
        pygame.draw.line(roof, DUCT_MID, pt(42, pv, 2), pt(116, pv, 2), 3)
        pygame.draw.line(roof, DUCT_LIGHT, pt(42, pv, 3), pt(116, pv, 3), 1)
    for pu in (54, 68, 82):
        pygame.draw.line(roof, DUCT_MID, pt(pu, 118, 2), pt(pu, 168, 2), 2)
        pygame.draw.line(roof, DUCT_LIGHT, pt(pu - 1, 118, 3), pt(pu - 1, 168, 3), 1)
    # Long crisp bright white horizontal conduit pipe running East-West along the North slot parapet!
    pygame.draw.line(roof, DUCT_DARK, pt(-54, 113, 1), pt(64, 113, 1), 3)
    pygame.draw.line(roof, DUCT_LIGHT, pt(-54, 113, 3), pt(64, 113, 3), 2)

    # 3. HERO LANDMARK: Interlocking bright cream/beige L-shaped corrugated-metal roof sheds!
    #    (a) Center N-S tall pitched corrugated roof shed (u = 7..44, v = 117..186, rise = 10 px)
    _draw_box_3d(
        roof, pt, 7, 117, 44, 186, SHED_NS_RISE,
        top_col=SHED_SUN_SLOPE, sun_col=SHED_WALL_SUN, shade_col=SHED_WALL_SHADE,
        rib_col=SHED_RIB, rib_along_v=False, coping_col=SHED_LIGHT,
    )
    # Shaded west slope + crisp central N-S ridge cap on the Center N-S shed.
    pygame.draw.polygon(roof, SHED_SHADE_SLOPE, [
        pt(26, 118, SHED_NS_RISE), pt(43, 118, SHED_NS_RISE),
        pt(43, 185, SHED_NS_RISE), pt(26, 185, SHED_NS_RISE),
    ])
    for rv in range(120, 184, 4):
        pygame.draw.line(roof, SHED_RIB, pt(26, rv, SHED_NS_RISE), pt(43, rv, SHED_NS_RISE), 1)
    pygame.draw.line(roof, SHED_LIGHT, pt(25, 118, SHED_NS_RISE), pt(25, 185, SHED_NS_RISE), 2)

    #    (b) East E-W twin-slope corrugated roof shed (u = -48..9, v = 117..158, rise = 9 px)
    _draw_box_3d(
        roof, pt, -48, 117, 9, 158, SHED_EW_RISE,
        top_col=SHED_SUN_SLOPE, sun_col=SHED_WALL_SUN, shade_col=SHED_WALL_SHADE,
        rib_col=SHED_RIB, rib_along_v=True, coping_col=SHED_LIGHT,
    )
    # Shaded north slope + bright central E-W ridge line matching step_723_shot_1!
    pygame.draw.polygon(roof, SHED_SHADE_SLOPE, [
        pt(-47, 118, SHED_EW_RISE), pt(8, 118, SHED_EW_RISE),
        pt(8, 137, SHED_EW_RISE), pt(-47, 137, SHED_EW_RISE),
    ])
    for ru in range(-45, 7, 4):
        pygame.draw.line(roof, SHED_RIB, pt(ru, 118, SHED_EW_RISE), pt(ru, 137, SHED_EW_RISE), 1)
    pygame.draw.line(roof, SHED_LIGHT, pt(-47, 137, SHED_EW_RISE), pt(8, 137, SHED_EW_RISE), 2)

    # 4. East concrete deck: unmistakable round white cylindrical cooling tower + small exhaust vent!
    _draw_cylinder_3d(
        roof, pt, -54, 146, 5, STACK_RISE,
        light_col=DUCT_LIGHT, mid_col=DUCT_MID, shade_col=DUCT_SHADE,
    )
    _draw_cylinder_3d(
        roof, pt, -55, 164, 3, 5,
        light_col=DUCT_LIGHT, mid_col=DUCT_MID, shade_col=DUCT_SHADE,
    )
    # Small mechanical chiller box tucked in the SE nook below the East shed (u = -36..-12, v = 166..182).
    _draw_box_3d(
        roof, pt, -34, 166, -14, 182, 4,
        top_col=DUCT_MID, sun_col=DUCT_LIGHT, shade_col=DUCT_SHADE,
    )

    return roof, pad


def _paint_se_roof(se_mask, c, rng):
    """2F South-East annex roof: weathered mossy olive-grey-tan slab + floating sunshade rim."""
    w, h = se_mask.get_size()
    pad = 4
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(SE_ROOF)
    # Subtle expansion grid across the flat weathered slab.
    for u in range(-96, -4, 16):
        p0 = origin_p + along * u + inward * 192
        p1 = origin_p + along * u + inward * 284
        pygame.draw.line(deck, SE_ROOF_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for v in range(208, 282, 18):
        p0 = origin_p + along * -102 + inward * v
        p1 = origin_p + along * -2 + inward * v
        pygame.draw.line(deck, SE_ROOF_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)

    # Organic weathered mossy / olive-grey mottling matching satellite view (eng3_exact_sat_north_up)!
    for _ in range(se_mask.count() // 14):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if se_mask.get_at((rx, ry)):
            col = rng.choice((SE_ROOF_LIGHT, SE_ROOF_MOSS, SE_ROOF_MOSS, SE_ROOF_SEAM))
            deck.fill(col, (rx, ry, rng.randint(1, 3), rng.randint(1, 2)))

    # Cast shadow falling along the inner North border where the taller 3F Middle Block rises +10 px.
    sh_poly = [
        origin_p + along * -72 + inward * 191,
        origin_p + along * -2 + inward * 191,
        origin_p + along * -2 + inward * 204,
        origin_p + along * -72 + inward * 204,
    ]
    pygame.draw.polygon(deck, ROOF_SHADOW, [(round(p.x), round(p.y)) for p in sh_poly])

    deck.blit(
        se_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    # Prominent crisp off-white elevated sunshade beam perimeter rim!
    _draw_parapet_rim(roof, se_mask, pad, top_col=PARAPET_TOP, mid_col=PARAPET_MID, in_col=PARAPET_IN)
    return roof, pad


def _paint_porch_roof(porch_mask, c, rng):
    """1F South chamfered entrance pavilion: dark weathered grey pentagonal roof + white parapet."""
    w, h = porch_mask.get_size()
    pad = 4
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(PORCH_DECK)
    for _ in range(max(1, porch_mask.count() // 18)):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if porch_mask.get_at((rx, ry)):
            deck.fill(rng.choice((PORCH_LIGHT, PORCH_DARK)), (rx, ry, 2, 1))
    # Deep shadow along the North & East junctions cast by 3F 前棟 & 2F SE annex.
    sh_n = [
        origin_p + along * -4 + inward * 191,
        origin_p + along * 52 + inward * 191,
        origin_p + along * 52 + inward * 206,
        origin_p + along * -4 + inward * 206,
    ]
    pygame.draw.polygon(deck, PORCH_DARK, [(round(p.x), round(p.y)) for p in sh_n])

    deck.blit(
        porch_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, porch_mask, pad, top_col=PARAPET_TOP, mid_col=PARAPET_MID, in_col=PARAPET_IN)
    return roof, pad


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


def engineering_3_props(shape, rings, mask):
    """Render NTHU Engineering Building III (清大工程三館)."""
    c = _normalize_ring(rings)
    if c is None:
        return []
    width, depth = mask.get_size()
    if not (374 <= width <= 382 and 228 <= depth <= 236):
        return []

    rng = Random(seed_for(shape.id))
    north_mask, mid_mask, se_mask, porch_mask = _partition_masks(mask, c)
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

    # Directional face tones harmonized with neighboring 材料科技館 & 台達館 (light from Left/SW):
    # Down-left (East-facing) walls are sunlit; down-right (North-facing) walls are gently shaded.
    SUN = 1.00
    SHADE = 0.90

    # --- 1. 4F North Block / 後棟 (c[21]->c[0] East, c[0]->c[1] North) ---
    n_east_x0 = round(c[21].x)
    n_corner_x = round(c[0].x)
    n_north_x1 = round(c[1].x)

    n_east_tex = _paint_north_east_end(max(20, n_corner_x - n_east_x0 + 2), SUN, rng)
    n_north_tex = _paint_north_facade(max(40, n_north_x1 - n_corner_x + 2), SHADE, rng)

    def north_edge(x, foot):
        del foot
        if x <= n_corner_x:
            return ("north-east", n_east_tex, x - n_east_x0)
        return ("north-front", n_north_tex, x - n_corner_x)

    _emit_subvolume_walls(north_mask, NORTH_H, north_edge, emit, slice_w=3)
    north_roof, north_pad = _paint_north_roof(north_mask, c, rng)
    _emit_roof_strips(north_roof, north_pad, NORTH_H, depth, width, emit)

    # --- 2. 3F Central / Front Block / 前棟 (c[19]->c[20] East, c[20]->c[21] North step) ---
    m_east_x0 = round(c[19].x)
    m_corner_x = round(c[20].x)
    m_north_x1 = round(c[21].x)
    m_slot_x1 = round(c[4].x)
    m_maroon_x0 = round(c[6].x)
    m_maroon_x1 = round(c[7].x)

    m_east_tex = _paint_mid_east_end(max(20, m_corner_x - m_east_x0 + 2), SUN, rng)
    m_north_tex = _paint_mid_north_step(max(20, m_north_x1 - m_corner_x + 2), SHADE, rng)
    m_inner_tex = _paint_mid_north_step(max(20, m_slot_x1 - m_north_x1 + 12), SHADE * 0.94, rng)
    m_maroon_tex = _paint_maroon_tower_wall(max(12, m_maroon_x1 - m_maroon_x0 + 4), SHADE, rng)

    def mid_edge(x, foot):
        # Protruding dark maroon-red NW stairwell tower North face (edge c[7]->c[6]).
        if x >= m_maroon_x0 - 1 and foot <= 52:
            return ("mid-maroon", m_maroon_tex, x - m_maroon_x0)
        if x <= m_corner_x:
            return ("mid-east", m_east_tex, x - m_east_x0)
        if x <= m_north_x1:
            return ("mid-north", m_north_tex, x - m_corner_x)
        return ("mid-slot", m_inner_tex, x - m_north_x1)

    _emit_subvolume_walls(mid_mask, MID_H, mid_edge, emit, slice_w=3)
    mid_roof, mid_pad = _paint_mid_roof(mid_mask, c, rng)
    _emit_roof_strips(mid_roof, mid_pad, MID_H, depth, width, emit)

    # --- 3. 2F South-East Annex Wing (c[17]->c[18] East, c[18]->c[19] North step) ---
    s_east_x0 = round(c[17].x)
    s_corner_x = round(c[18].x)
    s_north_x1 = round(c[19].x)

    s_east_tex = _paint_se_wall(max(20, s_corner_x - s_east_x0 + 2), SUN, rng, is_east=True)
    s_north_tex = _paint_se_wall(max(12, s_north_x1 - s_corner_x + 12), SHADE, rng, is_east=False)

    def se_edge(x, foot):
        del foot
        if x <= s_corner_x:
            return ("se-east", s_east_tex, x - s_east_x0)
        return ("se-north", s_north_tex, x - s_corner_x)

    _emit_subvolume_walls(se_mask, SE_H, se_edge, emit, slice_w=3)
    se_roof, se_pad = _paint_se_roof(se_mask, c, rng)
    _emit_roof_strips(se_roof, se_pad, SE_H, depth, width, emit)

    # --- 4. 1F South Chamfered Entrance Pavilion (tucked cleanly behind 前棟 & SE Wing) ---
    p_x0 = round(c[15].x)
    p_x1 = round(c[11].x)
    p_tex = _paint_porch_wall(max(16, p_x1 - p_x0 + 4), SHADE)

    def porch_edge(x, foot):
        del foot
        return ("porch-inner", p_tex, x - p_x0)

    _emit_subvolume_walls(porch_mask, PORCH_H, porch_edge, emit, slice_w=3)
    porch_roof, porch_pad = _paint_porch_roof(porch_mask, c, rng)
    _emit_roof_strips(porch_roof, porch_pad, PORCH_H, depth, width, emit)

    # --- 5. Front-to-back single-layer occlusion cull ---
    # Ensures zero overlapping prop pixels (clean translucent fade when player walks behind).
    headroom = MAX_H + 20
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
