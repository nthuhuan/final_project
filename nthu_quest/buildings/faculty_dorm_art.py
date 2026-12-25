"""國立清華大學學人宿舍 (NTHU Faculty/Scholar Dormitory, 林志成建築師事務所).

A four-wing contiguous seven-storey (7F + B1) faculty residential complex
(A, B, C, D 棟) located on the northeast campus east of 碩齋 (24.7903°N,
120.9983°E, 大學路 238–250 號).

Photographs, floor plans and satellite imagery the model follows:
- Official NTHU Yushan Scholars exterior photos, 1F site plan & 2–7F floor
  plans (two mirrored 2-bedroom units flanking each wing's central stairwell
  on the NNE spine, plus four projecting SSW 1-bedroom wings):
  https://yushan.site.nthu.edu.tw/p/412-1518-17628.php?Lang=zh-tw
  https://yushan.site.nthu.edu.tw/p/412-1518-17629.php?Lang=zh-tw
- Google Street View (Aug 2017) along the private entrance driveway showing
  the four-tier horizontally laid ceramic brick tile (二丁掛磚) palette:
  deep chocolate-brown 1F base, alternating warm terracotta spandrels and
  deeper maroon-brown window bands separated by crisp off-white horizontal
  stringcourses on 2F–6F, pale cream 7F crown, recessed corner balconies
  with white vertical picket railings, white aluminum sliding windows, white
  box window cages on Wing A, bright yellow vertical gas pipes, white louver
  AC grilles, and Wing A's cantilevered terracotta 2F porch canopy on a round
  white column.
- Google Maps 2D/3D satellite imagery at 24.79032°N, 120.99827°E showing the
  warm terracotta-ochre tiled flat roof deck, continuous thick cream parapet
  walls, and four prominent cream-walled stair/elevator rooftop penthouses
  (屋突) aligned with Wings D, C, B and A (with no rooftop solar arrays).

map.svg turns the campus ~155° clockwise so that real NNE faces down-right
toward the game camera:
- Left end (edge 31..32) is Wing D's real ESE end wall: windowless dark-brown
  1F brick, recessed SSW corner balconies with white vertical picket railings
  on 2F–7F, and paired end windows.
- Long straight front (edge 32..33) is the continuous NNE hillside rear spine
  spanning Wings D, C, B and the east side of Wing A, with four stairwell
  cores flanked by mirrored 2-bedroom window bays, white louvered AC alcoves
  and yellow vertical gas pipes.
- Right chamfered end (edges 33..34 and 34..35) is Wing A's real NNW/WNW end
  facing 樹蔭小徑 and the cobblestone detention pond, with white box window
  grilles on 2F–7F, yellow vertical gas pipe, and the 1F/2F cantilevered
  terracotta porch canopy on a round white column.
- Upper-left serrated side (edges 3..4, 11..12, 19..20, 27..28 plus courtyard
  bump flanks 7..8, 15..16, 23..24) shows the ESE-facing flanks of the four
  projecting SSW 1-bedroom wings with corner balconies, white picket railings,
  3-pane windows, white AC louvers and yellow vertical gas pipes.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..plan_canvas import rim, shade


# Vertical dimensions in native art pixels (7 storeys + parapet + rooftop penthouses).
PARAPET = 5
STOREY = 10
UPPER = 6                                      # 2F–7F (six upper storeys).
GROUND = 12                                    # 1F dark chocolate-brown brick base.
HEIGHT = PARAPET + UPPER * STOREY + GROUND     # 77 px (taller than 5F 碩齋 at 68 px).
LAP = 2                                        # Spare coping rows tucked under roof.
PENTHOUSE_H = 12                               # 4 cream-walled elevator/stair penthouses.
HEADROOM = HEIGHT + PENTHOUSE_H + 16
MARGIN = 22

# Four-tier 二丁掛磚 ceramic brick tile palette (sampled from NTHU photos & Street View).
# 1F deep chocolate-brown brick base.
BASE_BRICK = "#63362e"
BASE_LIGHT = "#77443a"
BASE_JOINT = "#4e2923"
PLINTH = "#b8b4aa"
PLINTH_LIGHT = "#d2cec4"
PLINTH_DARK = "#858178"

# 2F–6F warm terracotta spandrels & deeper maroon-brown window-zone brick bands.
TERRA = "#bc6547"
TERRA_LIGHT = "#ce7757"
TERRA_JOINT = "#9d5036"
MAROON = "#7c4136"
MAROON_LIGHT = "#904f42"
MAROON_JOINT = "#623128"
BAND_WHITE = "#eae3d4"
BAND_SHADE = "#c5beb0"

# 7F pale cream / warm ivory-beige crown & parapet.
CREAM = "#e7dac1"
CREAM_LIGHT = "#f5ecd9"
CREAM_JOINT = "#d1c2a7"
CREAM_SHADE = "#b7a88e"

# White powder-coated aluminum windows, glass, curtains, railings & safety cages.
WIN_FRAME = "#e6e7e1"
WIN_MULLION = "#cbd0cb"
WIN_SHADOW = "#562f28"
GLASS = "#354854"
GLASS_DARK = "#223039"
GLASS_LIGHT = "#7695a4"
CURTAINS = ("#4c6674", "#647c86", "#878b82", "#9b9586", "#425864", "#7b7467")

# Corner balconies, white vertical picket railings, window cages, AC louvers & pipes.
LOGGIA_DARK = "#452c25"
LOGGIA_WALL = "#864c3d"
RAIL = "#e8e6de"
RAIL_LIGHT = "#f7f6f0"
RAIL_SHADE = "#9fa39e"
CAGE = "#eaede8"
CAGE_SHADE = "#b2b8b3"
LOUVER = "#dce0da"
LOUVER_SLAT = "#aab0aa"
AC = "#eff0ea"
AC_TOP = "#fafaf5"
AC_SHADE = "#a4a8a2"
AC_FAN = "#475157"
GAS_YELLOW = "#dbb73c"
GAS_SHADE = "#a88824"
COLUMN = "#f0efe8"
COLUMN_SHADE = "#b8b7ae"
PORCH_DEEP = "#2b1d19"
DOOR_GLASS = "#2a3942"
SHRUB = "#4e7040"
SHRUB_LIGHT = "#6c9154"
SHRUB_DARK = "#364f2c"

# Roof deck (warm terracotta-ochre waterproof tiles), cream parapets & 4 penthouses.
ROOF_DECK = "#b58567"
ROOF_LIGHT = "#c69677"
ROOF_TILE = "#9d6f53"
ROOF_STAIN = "#8e6249"
ROOF_SHADOW = "#6b4b3a"
COPING = "#efe5d1"
COPING_MID = "#d6c8b0"
PARAPET_SHADOW = "#7d5c49"

PENT_FRONT = "#dfd2b9"
PENT_SIDE = "#ede2cc"
PENT_DARK = "#a3957f"
PENT_CAP = "#cfc6b6"
PENT_CAP_LIGHT = "#e0d8c9"
PENT_CAP_SHADE = "#b0a797"
VENT = "#91989b"
VENT_LIGHT = "#d5dcdb"
VENT_DARK = "#545b5f"

# Exact traced 36-vertex native-pixel outline of 學人宿舍 from building_art._rings.
OUTLINE = (
    (329.3, 5.8), (311.5, 14.8), (304.0, 0.0), (258.0, 20.0),
    (276.0, 55.5), (260.0, 64.0), (256.0, 55.2), (236.0, 64.0),
    (239.5, 72.0), (223.8, 79.5), (203.5, 38.0), (172.8, 52.0),
    (193.5, 92.8), (178.2, 100.0), (174.8, 91.8), (153.5, 101.0),
    (157.2, 108.8), (141.5, 115.8), (123.0, 73.8), (93.2, 87.2),
    (112.0, 126.5), (97.8, 133.0), (94.0, 124.5), (71.8, 135.8),
    (75.2, 142.8), (61.8, 148.8), (43.0, 109.5), (13.5, 121.0),
    (29.8, 157.8), (16.0, 165.0), (11.0, 156.5), (0.5, 162.2),
    (30.0, 211.8), (309.5, 91.5), (331.0, 54.8), (356.0, 41.2),
)


def _match_ring(ring, expected, tolerance=2.5):
    """Return ``ring`` rotated/reversed to match ``expected``, or None."""
    n = len(expected)
    if len(ring) != n:
        return None
    targets = [pygame.Vector2(p) for p in expected]
    for candidate in (ring, list(reversed(ring))):
        start = min(range(n), key=lambda i: candidate[i].distance_to(targets[0]))
        ordered = candidate[start:] + candidate[:start]
        if all(p.distance_to(t) <= tolerance for p, t in zip(ordered, targets)):
            return ordered
    return None


def _canonical(rings):
    """Recognise 學人宿舍's 36-vertex comb outline regardless of vertex order."""
    if len(rings) != 1:
        return None
    return _match_ring(rings[0], OUTLINE)


def faculty_dorm_props(shape, rings, mask):
    """Build 學人宿舍 on its traced 4-wing comb footprint; [] if changed."""
    ring = _canonical(rings)
    if ring is None:
        return []
    return _FacultyDorm(shape, ring, mask).build()


# -- Pixel-art elevation helpers --------------------------------------------

def _storey_top(floor):
    """Top row of ``floor`` (0 = 1F ground base, 1..5 = 2F..6F, 6 = 7F cream crown)."""
    return PARAPET + (UPPER - floor) * STOREY


def _lapped(wall):
    """Prepend cream coping rows above a wall so diagonal roofs never gap."""
    image = pygame.Surface((wall.get_width(), wall.get_height() + LAP), pygame.SRCALPHA)
    image.fill(CREAM_LIGHT, (0, 0, wall.get_width(), LAP))
    image.blit(wall, (0, LAP))
    return image


def _brick_band(surface, rect, base, light, joint, rng, *, course=2):
    """Horizontally laid 二丁掛磚 ceramic brick tiles with fine mortar joints."""
    rect = pygame.Rect(rect)
    if rect.w <= 0 or rect.h <= 0:
        return
    surface.fill(base, rect)
    for y in range(rect.top, rect.bottom):
        if (y - rect.top) % course == course - 1:
            surface.fill(joint, (rect.x, y, rect.w, 1))
    # Subtle brick-to-brick tone chips.
    for _ in range(max(1, rect.w * rect.h // 22)):
        x = rng.randrange(rect.left, rect.right)
        y = rng.randrange(rect.top, rect.bottom)
        w = min(2, rect.right - x)
        surface.fill(rng.choice((light, joint)), (x, y, w, 1))


def _paint_tiered_wall(surface, rng):
    """Paint the signature 4-tier facade: 1F dark brown, 2F–6F terracotta/maroon + white bands, 7F cream."""
    w = surface.get_width()
    # Parapet above 7F.
    _brick_band(surface, (0, 0, w, PARAPET), CREAM, CREAM_LIGHT, CREAM_JOINT, rng, course=2)
    surface.fill(CREAM_LIGHT, (0, 0, w, 1))
    surface.fill(CREAM_SHADE, (0, PARAPET - 1, w, 1))

    # 7F pale cream crown (window zone + cream sill + cream spandrel).
    top7 = _storey_top(6)
    _brick_band(surface, (0, top7, w, STOREY), CREAM, CREAM_LIGHT, CREAM_JOINT, rng, course=2)
    surface.fill(CREAM_LIGHT, (0, top7 + 5, w, 1))
    surface.fill(CREAM_SHADE, (0, top7 + STOREY - 1, w, 1))

    # 6F down to 2F: maroon window zone + crisp off-white stringcourse + terracotta spandrel.
    for floor in range(5, 0, -1):
        top = _storey_top(floor)
        _brick_band(surface, (0, top, w, 5), MAROON, MAROON_LIGHT, MAROON_JOINT, rng, course=2)
        surface.fill(BAND_WHITE, (0, top + 5, w, 1))
        _brick_band(surface, (0, top + 6, w, 4), TERRA, TERRA_LIGHT, TERRA_JOINT, rng, course=2)
        # Subtle shadow directly below each terracotta spandrel over the lower floor's window lintel.
        surface.fill(TERRA_JOINT, (0, top + 9, w, 1))

    # 1F deep chocolate-brown brick base + concrete plinth curb.
    top1 = _storey_top(0)
    _brick_band(surface, (0, top1, w, GROUND - 2), BASE_BRICK, BASE_LIGHT, BASE_JOINT, rng, course=2)
    surface.fill(PLINTH_LIGHT, (0, HEIGHT - 2, w, 1))
    surface.fill(PLINTH_DARK, (0, HEIGHT - 1, w, 1))


def _white_window(surface, x, y, w, h, rng, *, panes=2, frosted_bottom=True):
    """White powder-coated aluminum sliding window with glass & muted curtains."""
    if w < 3 or h < 3:
        return
    # Faint upper lintel shadow.
    if y > 0:
        surface.fill(WIN_SHADOW, (x, y - 1, w, 1))
    surface.fill(WIN_FRAME, (x, y, w, h))
    iw, ih = max(1, w - 2), max(1, h - 2)
    surface.fill(GLASS, (x + 1, y + 1, iw, ih))
    surface.fill(GLASS_DARK, (x + 1, y + 1, iw, 1))
    for i in range(panes):
        px = x + 1 + (i * iw) // panes
        pw = max(1, ((i + 1) * iw) // panes - (i * iw) // panes)
        if rng.random() < 0.72:
            surface.fill(rng.choice(CURTAINS), (px, y + 2, pw, max(1, ih - 1)))
        if rng.random() < 0.55:
            surface.fill(GLASS_LIGHT, (px, y + 1, 1, min(2, ih)))
        if i > 0 and px < x + w - 1:
            surface.fill(WIN_MULLION, (px, y + 1, 1, ih))
    if frosted_bottom and ih >= 3:
        surface.fill("#8aa0a8", (x + 1, y + h - 2, iw, 1))
    # Crisp bottom frame / sill highlight.
    surface.fill(WIN_FRAME, (x, y + h - 1, w, 1))


def _box_cage_window(surface, x, y, w, h, rng):
    """White-framed window wrapped in Wing A's signature white metal safety cage."""
    _white_window(surface, x, y, w, h, rng, panes=2, frosted_bottom=False)
    # Protruding horizontal white cage bars & outer vertical stiles.
    surface.fill(CAGE_SHADE, (x - 1, y + h, w + 2, 1))
    surface.fill(CAGE, (x - 1, y, 1, h))
    surface.fill(CAGE, (x + w, y, 1, h))
    for dy in range(0, h, 2):
        surface.fill(CAGE, (x - 1, y + dy, w + 2, 1))
    # Subtle inner vertical grid bars.
    for dx in range(2, w, 3):
        surface.fill(CAGE_SHADE, (x + dx, y, 1, h))


def _ac_unit(surface, x, y):
    """Compact white split-AC outdoor condenser tucked into a utility bay."""
    surface.fill(AC_SHADE, (x, y + 3, 4, 1))
    surface.fill(AC, (x, y, 4, 3))
    surface.fill(AC_TOP, (x, y, 4, 1))
    surface.fill(AC_FAN, (x + 1, y + 1, 2, 2))


def _louver_bay(surface, x, y, w, h, *, with_ac=True):
    """Recessed utility/AC alcove with white horizontal louver grille & condenser."""
    if w < 3 or h < 4:
        return
    surface.fill(LOGGIA_DARK, (x, y, w, h))
    lw = max(2, w - 1)
    surface.fill(LOUVER, (x, y, lw, h))
    for dy in range(1, h, 2):
        surface.fill(LOUVER_SLAT, (x, y + dy, lw, 1))
    if with_ac and w >= 4 and h >= 4:
        _ac_unit(surface, x + w - 4, y + h - 4)


def _corner_balcony(surface, x, top, w, floor, rng):
    """Recessed corner balcony/loggia with off-white vertical picket metal railing."""
    if w < 4:
        return
    # Deep recessed ceiling & inner loggia wall.
    surface.fill(LOGGIA_DARK, (x, top, w, 6))
    surface.fill(LOGGIA_WALL if floor < 6 else CREAM_SHADE, (x + 1, top + 1, max(1, w - 2), 4))
    # Inner recessed sliding balcony door glass.
    if w >= 6:
        surface.fill(GLASS_DARK, (x + 2, top + 1, w - 4, 4))
        surface.fill(WIN_FRAME, (x + 2, top + 1, 1, 4))
    # Continuous off-white concrete rail curb & vertical picket balusters at sill height.
    rail_y = top + 3
    surface.fill(RAIL_LIGHT, (x, rail_y, w, 1))
    surface.fill(RAIL_SHADE, (x, rail_y + 1, w, 2))
    for rx in range(x, x + w, 2):
        surface.fill(RAIL, (rx, rail_y + 1, 1, 2))
    # Continuous white stringcourse below the railing on 2F–6F (cream on 7F).
    surface.fill(BAND_WHITE if floor < 6 else CREAM_LIGHT, (x, top + 5, w, 1))


def _gas_pipe(surface, x, *, top=PARAPET + 2, bottom=HEIGHT - 2):
    """Signature bright yellow vertical gas/utility pipe running up wing corners."""
    if 0 <= x < surface.get_width():
        for y in range(top, bottom):
            color = GAS_SHADE if (y - top) % STOREY in (5, 6) else GAS_YELLOW
            surface.set_at((x, y), pygame.Color(color))


def _stairwell_bay(surface, x, w, rng):
    """Central vertical stairwell column (樓梯) aligned beneath each rooftop penthouse."""
    if w < 6:
        return
    # Faint vertical shadow reveals framing the stairwell core.
    surface.fill(MAROON_JOINT, (x, PARAPET, 1, HEIGHT - PARAPET - 2))
    surface.fill(MAROON_JOINT, (x + w - 1, PARAPET, 1, HEIGHT - PARAPET - 2))
    # 7F–2F stacked horizontal stairwell landing windows.
    wx = x + 2
    ww = max(3, w - 4)
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        _white_window(surface, wx, top + 1, ww, 4, rng, panes=2, frosted_bottom=False)
    # 1F recessed stairwell exit / service door with transom glass.
    top1 = _storey_top(0)
    dx = x + 1
    dw = max(4, w - 2)
    surface.fill(PORCH_DEEP, (dx, top1 + 1, dw, GROUND - 3))
    surface.fill(WIN_FRAME, (dx + 1, top1 + 2, dw - 2, GROUND - 4))
    surface.fill(DOOR_GLASS, (dx + 2, top1 + 3, max(1, dw - 4), GROUND - 5))
    surface.fill(GLASS_LIGHT, (dx + 2, top1 + 3, max(1, dw - 4), 1))
    surface.fill(PLINTH_LIGHT, (x, HEIGHT - 2, w, 2))


# -- Facade builders per orientation ----------------------------------------

def _nne_spine_wall(cols, rng):
    """Long straight NNE hillside spine (edge 32 -> 33): Wings D, C, B + east Wing A.

    Matches 2–7F floor plan (二房N-2 | 樓梯 | 二房N-1 per wing) and 3D satellite:
    four stairwell cores at wing centers (u ≈ 36, 123, 212, 294 / 304.3) flanked
    by white-louvered AC utility alcoves, yellow vertical gas pipes and mirrored
    2-bedroom apartment sliding windows.
    """
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    spine_len = 304.3

    def ux(u):
        return round(cols * u / spine_len)

    # Four wing modules along u = 0..304.3 (Wings D, C, B full; Wing A east half).
    # Each tuple: (left_u, stair_u, right_u, has_right_half)
    wings = (
        (2.0, 36.5, 79.0, True),
        (82.0, 123.5, 167.0, True),
        (170.0, 212.0, 257.0, True),
        (260.0, 295.0, 303.5, False),
    )

    for u_left, u_stair, u_right, has_right in wings:
        sx0 = ux(u_stair - 5.5)
        sx1 = ux(u_stair + 5.5)
        _stairwell_bay(wall, sx0, sx1 - sx0, rng)

        # Left mirrored 2-bedroom unit (二房N-2): bedroom + living windows + AC louver alcove.
        lu0 = ux(u_left + 2.0)
        lu1 = sx0 - 2
        if lu1 - lu0 >= 16:
            # Outer wide 3-pane bedroom window, mid 2-pane window, inner AC louver + yellow pipe.
            louver_x = lu1 - 6
            _gas_pipe(wall, lu1 - 1)
            for floor in range(6, 0, -1):
                top = _storey_top(floor)
                _louver_bay(wall, louver_x, top, 5, 5, with_ac=(floor % 2 == 1 or floor == 2))
                avail = louver_x - lu0 - 3
                w1 = max(6, round(avail * 0.44))
                w2 = max(5, avail - w1 - 4)
                _white_window(wall, lu0, top, w1, 5, rng, panes=3)
                _white_window(wall, lu0 + w1 + 4, top, w2, 5, rng, panes=2)
            # 1F ground apartment windows (D1-1 / C1-1 / B1-1).
            top1 = _storey_top(0)
            _white_window(wall, lu0 + 1, top1 + 2, max(6, (lu1 - lu0) // 2 - 3), 6, rng, panes=3)
            _white_window(wall, lu0 + (lu1 - lu0) // 2 + 2, top1 + 2,
                          max(5, (lu1 - lu0) // 2 - 5), 6, rng, panes=2)

        # Right mirrored 2-bedroom unit (二房N-1): AC louver + living + bedroom windows.
        if has_right:
            ru0 = sx1 + 2
            ru1 = ux(u_right - 2.0)
            if ru1 - ru0 >= 16:
                louver_x = ru0 + 1
                win_start = louver_x + 8
                avail = ru1 - win_start
                w1 = max(5, round(avail * 0.42))
                w2 = max(6, avail - w1 - 4)
                for floor in range(6, 0, -1):
                    top = _storey_top(floor)
                    _louver_bay(wall, louver_x, top, 5, 5, with_ac=(floor % 2 == 0 or floor == 3))
                    _white_window(wall, win_start, top, w1, 5, rng, panes=2)
                    _white_window(wall, win_start + w1 + 4, top, w2, 5, rng, panes=3)
                top1 = _storey_top(0)
                _white_window(wall, ru0 + 2, top1 + 2, max(5, (ru1 - ru0) // 2 - 4), 6, rng, panes=2)
                _white_window(wall, ru0 + (ru1 - ru0) // 2 + 2, top1 + 2,
                              max(6, (ru1 - ru0) // 2 - 5), 6, rng, panes=3)

        # Subtle vertical expansion joint between adjacent wings.
        sep_x = ux(u_right + 1.5)
        if 2 < sep_x < cols - 2:
            wall.fill(MAROON_JOINT, (sep_x, PARAPET + STOREY, 1, HEIGHT - PARAPET - STOREY - 2))

    # Crisp corner arrises at ESE (left) and Wing A chamfer (right).
    wall.fill(CREAM_LIGHT, (0, 0, 1, PARAPET + STOREY))
    wall.fill(TERRA_LIGHT, (0, PARAPET + STOREY, 1, HEIGHT - PARAPET - STOREY - 2))
    wall.fill(MAROON_JOINT, (cols - 1, PARAPET, 1, HEIGHT - PARAPET - 2))
    return _lapped(wall)


def _wing_a_chamfer_wall(cols, rng):
    """Wing A NNW chamfered flank (edge 33 -> 34) facing 樹蔭小徑."""
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    _gas_pipe(wall, 1)
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        if cols >= 18:
            _white_window(wall, 3, top, 6, 5, rng, panes=2)
            _box_cage_window(wall, cols - 9, top, 6, 5, rng)
        else:
            _box_cage_window(wall, 3, top, max(4, cols - 6), 5, rng)
    top1 = _storey_top(0)
    _white_window(wall, 3, top1 + 2, max(5, cols // 2 - 2), 6, rng, panes=2)
    _white_window(wall, cols // 2 + 2, top1 + 2, max(4, cols // 2 - 4), 6, rng, panes=2)
    return _lapped(wall)


def _wing_a_west_wall(cols, rng):
    """Wing A WNW pond-facing end (edge 34 -> 35): white box cages & 2F porch canopy."""
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    _gas_pipe(wall, cols // 2)
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        if cols >= 20:
            _box_cage_window(wall, 2, top, 7, 5, rng)
            _box_cage_window(wall, cols - 9, top, 7, 5, rng)
        else:
            _box_cage_window(wall, 2, top, max(5, cols - 4), 5, rng)

    # Iconic Wing A 1F shaded entrance porch beneath cantilevered terracotta 2F canopy
    # supported by a single round white concrete column.
    top1 = _storey_top(0)
    canopy_y = top1 - 4
    # White railing atop the projecting 2F canopy edge.
    wall.fill(RAIL_LIGHT, (cols // 2 - 2, canopy_y - 2, cols - (cols // 2 - 2), 1))
    for rx in range(cols // 2 - 2, cols, 2):
        wall.fill(RAIL, (rx, canopy_y - 1, 1, 1))
    # Thick terracotta cantilevered canopy fascia slab.
    _brick_band(wall, (cols // 2 - 3, canopy_y, cols - (cols // 2 - 3), 4),
                TERRA, TERRA_LIGHT, TERRA_JOINT, rng, course=2)
    wall.fill(BAND_WHITE, (cols // 2 - 3, canopy_y, cols - (cols // 2 - 3), 1))
    # Deep recessed 1F porch opening, glass lobby doors, and round white column.
    porch_x = cols // 2 - 2
    porch_w = cols - porch_x - 1
    wall.fill(PORCH_DEEP, (porch_x, top1, porch_w, GROUND - 1))
    wall.fill(DOOR_GLASS, (porch_x + 2, top1 + 2, max(3, porch_w - 6), GROUND - 3))
    wall.fill(WIN_FRAME, (porch_x + 2, top1 + 2, max(3, porch_w - 6), 1))
    # Round white concrete corner column supporting the cantilevered canopy.
    col_x = max(porch_x + 2, cols - 5)
    wall.fill(COLUMN_SHADE, (col_x, top1, 3, GROUND - 1))
    wall.fill(COLUMN, (col_x, top1, 2, GROUND - 1))
    wall.fill(RAIL_LIGHT, (col_x, top1, 1, GROUND - 2))
    # Left-side 1F dark-brown brick wall with small white-framed window.
    if porch_x >= 8:
        _white_window(wall, 2, top1 + 2, porch_x - 4, 6, rng, panes=2)
    return _lapped(wall)


def _wing_d_east_wall(cols, rng):
    """Wing D ESE end wall (edge 31 -> 32): windowless 1F brown brick & SSW corner balconies."""
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    # 2F–7F: recessed SSW corner balcony with white picket railing on left (v31 side)
    # + paired white-framed end windows on right (v32 side).
    bal_w = max(6, round(cols * 0.34))
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        _corner_balcony(wall, 1, top, bal_w, floor, rng)
        win_x = bal_w + 3
        rem = cols - win_x - 2
        if rem >= 12:
            w1 = rem // 2 - 1
            _white_window(wall, win_x, top, w1, 5, rng, panes=2)
            _white_window(wall, win_x + w1 + 2, top, rem - w1 - 2, 5, rng, panes=2)
        elif rem >= 5:
            _white_window(wall, win_x, top, rem, 5, rng, panes=2)
    # 1F matches Street View (step_95_shot_1): solid windowless dark-brown 二丁掛磚 end wall
    # with clean concrete curb (tiny high vent near v32).
    wall.fill(CREAM_LIGHT, (0, 0, 1, PARAPET + STOREY))
    wall.fill(TERRA_LIGHT, (0, PARAPET + STOREY, 1, HEIGHT - PARAPET - STOREY - 2))
    return _lapped(wall)


def _projecting_wing_flank(cols, rng):
    """ESE-facing flank of a projecting SSW 1-bedroom wing (edges 3..4, 11..12, 19..20, 27..28).

    Matches Street View (step_90_shot_1 & step_158_shot_3): recessed outer corner
    balcony with white vertical picket railing, banded terracotta/maroon 3-pane
    window bays, cream 7F crown, and yellow gas pipe + AC louvers at inner corner.
    """
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    bal_w = max(5, round(cols * 0.30))
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        _corner_balcony(wall, 1, top, bal_w, floor, rng)
        wx = bal_w + 2
        ww = cols - wx - 3
        if ww >= 6:
            _white_window(wall, wx, top, ww, 5, rng, panes=3 if ww >= 8 else 2)
        elif ww >= 3:
            _louver_bay(wall, wx, top, ww, 5, with_ac=False)
    # 1F: dark-brown brick with outer single window and inner multi-pane window.
    top1 = _storey_top(0)
    if cols >= 14:
        _white_window(wall, 2, top1 + 2, 4, 6, rng, panes=1)
        _white_window(wall, 8, top1 + 2, cols - 10, 6, rng, panes=3)
    elif cols >= 7:
        _white_window(wall, 2, top1 + 2, cols - 4, 6, rng, panes=2)
    # Bright yellow vertical gas pipe tucked at the inner courtyard re-entrant corner.
    _gas_pipe(wall, cols - 2)
    return _lapped(wall)


def _courtyard_bump_flank(cols, rng):
    """Narrow courtyard utility/balcony bump flank (edges 7..8, 15..16, 23..24)."""
    wall = pygame.Surface((cols, HEIGHT), pygame.SRCALPHA)
    _paint_tiered_wall(wall, rng)
    for floor in range(6, 0, -1):
        top = _storey_top(floor)
        if cols >= 4:
            _louver_bay(wall, 1, top + 1, cols - 2, 4, with_ac=False)
    return _lapped(wall)


# -- Coordinate frame along the main spine ----------------------------------

class _SpineFrame:
    """Local plan frame: ``u`` runs along NNE spine (Wing D -> A), ``v`` runs inward to SSW."""

    def __init__(self, origin, end):
        self.origin = pygame.Vector2(origin)
        self.length = self.origin.distance_to(end)
        self.along = (pygame.Vector2(end) - self.origin).normalize()
        self.inward = self.along.rotate(-90)

    def to_native(self, u, v):
        return self.origin + self.along * u + self.inward * v


# -- Main renderer ----------------------------------------------------------

class _FacultyDorm:
    def __init__(self, shape, ring, mask):
        self.shape = shape
        self.ring = ring
        self.mask = mask
        self.rng = Random(seed_for(shape.id))
        self.occluder = ("building", shape.id)

        w, h = mask.get_size()
        self.offset = pygame.Vector2(MARGIN, HEADROOM)
        self.ink = pygame.Surface((w + 2 * MARGIN, h + HEADROOM + MARGIN), pygame.SRCALPHA)
        self.world = pygame.Vector2(shape.bounds.topleft) * ART_SCALE - self.offset
        self.props = []

        self.spine = _SpineFrame(ring[32], ring[33])

    # -- Primitives in native pixel coordinates -----------------------------

    def pt(self, p, z=0):
        return round(p.x + self.offset.x), round(p.y + self.offset.y - z)

    def poly3(self, color, verts):
        pygame.draw.polygon(self.ink, color, [self.pt(p, z) for p, z in verts])

    def line3(self, color, a, za, b, zb, width=1):
        pygame.draw.line(self.ink, color, self.pt(a, za), self.pt(b, zb), width)

    def sheet(self, texture, a, b, z):
        """Shear a flat upright elevation onto segment ``a -> b`` with top at ``z``."""
        ax, ay = a.x + self.offset.x, a.y + self.offset.y
        bx, by = b.x + self.offset.x, b.y + self.offset.y
        left = round(ax)
        cols = round(bx) - left
        if cols <= 0:
            return
        tw, th = texture.get_size()
        for i in range(cols):
            t = (i + 0.5) / cols
            src = min(tw - 1, int(t * tw))
            self.ink.blit(texture, (left + i, round(ay + (by - ay) * t - z)), (src, 0, 1, th))

    def erase(self, mask, z):
        raised = pygame.Mask(self.ink.get_size())
        raised.draw(mask, (round(self.offset.x), round(self.offset.y) - z))
        raised.to_surface(self.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def clip(self, mask, z):
        outside = pygame.Mask(self.ink.get_size())
        outside.draw(mask, (round(self.offset.x), round(self.offset.y) - z))
        outside.invert()
        outside.to_surface(self.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def stamp(self, mask, z, color):
        mask.to_surface(self.ink, dest=(round(self.offset.x), round(self.offset.y) - z),
                        setcolor=pygame.Color(color), unsetcolor=None)

    def _emit(self, rect, foot_y, kind):
        box = self.ink.subsurface(rect).get_bounding_rect().move(rect.topleft)
        if box:
            place = box.move(round(self.world.x), round(self.world.y))
            self.props.append(Prop(
                self.ink.subsurface(box).copy(), place,
                (self.world.y + foot_y) / ART_SCALE, kind, self.occluder,
            ))

    def flush_wall(self, path, *, kind="building-wall", clip_roof=True):
        if clip_roof:
            self.erase(self.mask, HEIGHT)
        feet = [p + self.offset for p in path]
        bounds = self.ink.get_bounding_rect()
        for x in range(bounds.left, bounds.right, 4):
            rect = pygame.Rect(x, bounds.top, min(4, bounds.right - x), bounds.h)
            col = max(feet[0].x, min(feet[-1].x, rect.centerx))
            a, b = feet[0], feet[-1]
            for p0, p1 in zip(feet, feet[1:]):
                a, b = p0, p1
                if col <= p1.x:
                    break
            t = (col - a.x) / (b.x - a.x) if b.x > a.x else 1.0
            self._emit(rect, a.y + (b.y - a.y) * max(0.0, min(1.0, t)), kind)
        self.ink.fill(0, bounds)

    def flush_roof(self, z):
        bounds = self.ink.get_bounding_rect()
        for y in range(bounds.top, bounds.bottom, 3):
            rect = pygame.Rect(bounds.left, y, bounds.w, min(3, bounds.bottom - y))
            box = self.ink.subsurface(rect).get_bounding_rect()
            if box:
                self._emit(rect, y + box.bottom + z, "building-roof")
        self.ink.fill(0, bounds)

    # -- Build pipeline -----------------------------------------------------

    def build(self):
        self._build_projecting_flanks()
        self._build_east_end()
        self._build_nne_spine()
        self._build_west_end()
        self._build_roof()
        self._build_penthouses()
        return self.props

    # -- Elevations ---------------------------------------------------------

    def _build_projecting_flanks(self):
        # Four SSW projecting wing ESE-facing flanks (Wings A, B, C, D).
        for i0, i1 in ((3, 4), (11, 12), (19, 20), (27, 28)):
            a, b = self.ring[i0], self.ring[i1]
            cols = round(b.x) - round(a.x)
            if cols > 0:
                wall = shade(_projecting_wing_flank(cols, self.rng), 0.96)
                self.sheet(wall, a, b, HEIGHT + LAP)
                self.flush_wall([a, b])

        # Three small courtyard bump-out flanks tucked between the wings.
        for i0, i1 in ((7, 8), (15, 16), (23, 24)):
            a, b = self.ring[i0], self.ring[i1]
            cols = round(b.x) - round(a.x)
            if cols > 0:
                wall = shade(_courtyard_bump_flank(cols, self.rng), 0.90)
                self.sheet(wall, a, b, HEIGHT + LAP)
                self.flush_wall([a, b])

    def _build_east_end(self):
        a, b = self.ring[31], self.ring[32]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = _wing_d_east_wall(cols, self.rng)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self.flush_wall([a, b])

    def _draw_base_shrubs(self):
        """Low ornamental border shrubs tucked tight along the NNE base curb (<= 3.5 px)."""
        for u in (14, 58, 102, 148, 192, 238, 276):
            for du in (-3, 0, 3):
                p = self.spine.to_native(u + du, -2.0)
                ux, uy = self.pt(p, 0)
                self.ink.fill(SHRUB_DARK, (ux - 2, uy - 2, 4, 3))
                self.ink.fill(SHRUB, (ux - 2, uy - 3, 4, 2))
                self.ink.fill(SHRUB_LIGHT, (ux - 1, uy - 3, 2, 1))

    def _build_nne_spine(self):
        a, b = self.ring[32], self.ring[33]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = shade(_nne_spine_wall(cols, self.rng), 0.94)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self._draw_base_shrubs()
            self.flush_wall([a, b])

    def _build_west_end(self):
        a, b = self.ring[33], self.ring[34]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = shade(_wing_a_chamfer_wall(cols, self.rng), 0.88)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self.flush_wall([a, b])

        a, b = self.ring[34], self.ring[35]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = shade(_wing_a_west_wall(cols, self.rng), 0.84)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self.flush_wall([a, b])

    # -- Main Roof Deck (warm terracotta-ochre tiles + thick cream parapets) -

    def _spine_quad(self, color, u0, u1, v0, v1, z=HEIGHT):
        pts = [
            self.spine.to_native(u0, v0),
            self.spine.to_native(u1, v0),
            self.spine.to_native(u1, v1),
            self.spine.to_native(u0, v1),
        ]
        self.poly3(color, [(p, z) for p in pts])

    def _penthouse_specs(self):
        """Plan boxes (u0, u1, v0, v1, rise) for the 4 stair/elevator penthouses (D, C, B, A)."""
        return (
            (21, 51, 5, 36, PENTHOUSE_H),     # Wing D penthouse
            (108, 138, 5, 36, PENTHOUSE_H),   # Wing C penthouse
            (197, 227, 5, 36, PENTHOUSE_H),   # Wing B penthouse
            (279, 309, 5, 36, PENTHOUSE_H),   # Wing A penthouse (aligned along spine)
        )

    def _build_roof(self):
        rng = self.rng
        # Warm terracotta-ochre waterproofed roof deck clipped to the exact 36-vertex footprint.
        self.stamp(self.mask, HEIGHT, ROOF_DECK)

        # Orthogonal ceramic roof-tile seams aligned to the spine & projecting wings.
        for u in range(-12, 372, 12):
            self.line3(ROOF_TILE, self.spine.to_native(u, -4), HEIGHT,
                       self.spine.to_native(u, 96), HEIGHT)
        for v in range(6, 94, 12):
            self.line3(ROOF_TILE, self.spine.to_native(-14, v), HEIGHT,
                       self.spine.to_native(372, v), HEIGHT)

        # Subtle weathered tile patches & warm sunlight highlights across the deck.
        for _ in range(520):
            u = rng.uniform(-8, 366)
            v = rng.uniform(2, 90)
            ux, uy = self.pt(self.spine.to_native(u, v), HEIGHT)
            self.ink.fill(rng.choice((ROOF_LIGHT, ROOF_TILE, ROOF_STAIN)),
                          (ux, uy, rng.randint(1, 3), rng.randint(1, 2)))

        # Faint transverse wing-division joints between Wings D/C, C/B, B/A.
        for u in (80.5, 168.5, 258.5):
            self.line3(ROOF_STAIN, self.spine.to_native(u, 2), HEIGHT,
                       self.spine.to_native(u, 52), HEIGHT, 1)

        # Cast shadows under the four rooftop penthouses onto the ochre roof deck.
        for u0, u1, v0, v1, rise in self._penthouse_specs():
            du, dv = rise * 0.42, -rise * 0.16
            self._spine_quad(ROOF_SHADOW, u0 + du, u1 + du, max(2.0, v0 + dv), v1 + dv)

        # Small dark rooftop drains & compact service pads on the projecting wing decks.
        for u_mid in (37, 124, 212, 310):
            p = self.spine.to_native(u_mid, 68)
            ux, uy = self.pt(p, HEIGHT)
            self.ink.fill(ROOF_SHADOW, (ux - 2, uy - 1, 4, 2))
            self.ink.fill(VENT_LIGHT, (ux - 1, uy - 1, 2, 1))

        # Clip cleanly to the exact footprint and stamp the signature thick cream parapet walls.
        self.clip(self.mask, HEIGHT)
        self.stamp(rim(self.mask, 2, 4), HEIGHT, PARAPET_SHADOW)
        self.stamp(rim(self.mask, 0, 2), HEIGHT, COPING)
        self.stamp(rim(self.mask, 1, 2), HEIGHT, COPING_MID)
        self.flush_roof(HEIGHT)

    # -- Four Rooftop Stair/Elevator Penthouses (屋突) -----------------------

    def _draw_penthouse(self, u0, u1, v0, v1, rise):
        z0, z1 = HEIGHT, HEIGHT + rise
        p00 = self.spine.to_native(u0, v0)
        p10 = self.spine.to_native(u1, v0)
        p11 = self.spine.to_native(u1, v1)
        p01 = self.spine.to_native(u0, v1)

        # Left (ESE) sunlit wall & front (NNE) shaded cream tile wall.
        self.poly3(PENT_SIDE, [(p01, z0), (p00, z0), (p00, z1), (p01, z1)])
        self.poly3(PENT_FRONT, [(p00, z0), (p10, z0), (p10, z1), (p00, z1)])
        # Corner highlight & parapet drip shadow along the penthouse eaves.
        self.line3(CREAM_LIGHT, p00, z0, p00, z1, 1)
        self.line3(PENT_DARK, p00, z1 - 1, p10, z1 - 1, 1)
        self.line3(PENT_DARK, p01, z1 - 1, p00, z1 - 1, 1)
        # Small dark machine-room vent / roof access louver on the front wall.
        v_left = self.spine.to_native(u0 + 10, v0)
        v_right = self.spine.to_native(u0 + 18, v0)
        self.poly3(VENT_DARK, [
            (v_left, z0 + 3), (v_right, z0 + 3), (v_right, z0 + 8), (v_left, z0 + 8),
        ])
        self.line3(LOUVER, v_left, z0 + 6, v_right, z0 + 6, 1)

        # Penthouse flat roof cap with raised cream parapet rim.
        self.poly3(COPING, [(p00, z1), (p10, z1), (p11, z1), (p01, z1)])
        self._spine_quad(PENT_CAP, u0 + 2.5, u1 - 2.5, v0 + 2.5, v1 - 2.5, z=z1)
        self._spine_quad(PENT_CAP_LIGHT, u0 + 4, u1 - 5, v0 + 4, v1 - 6, z=z1)
        for a, b in ((p00, p10), (p10, p11), (p11, p01), (p01, p00)):
            self.line3(CREAM_LIGHT, a, z1, b, z1, 1)
        # Subtle inner shadow edge inside the penthouse parapet.
        self.line3(PENT_CAP_SHADE, self.spine.to_native(u0 + 2.5, v1 - 2.5), z1,
                   self.spine.to_native(u1 - 2.5, v1 - 2.5), z1, 1)

        # Compact rooftop exhaust vents & access hatch on top of the penthouse cap.
        for du, dv in ((8, 12), (20, 18)):
            vp = self.spine.to_native(u0 + du, v0 + dv)
            vx, vy = self.pt(vp, z1)
            self.ink.fill(VENT_DARK, (vx - 2, vy - 2, 5, 3))
            self.ink.fill(VENT, (vx - 2, vy - 3, 4, 3))
            self.ink.fill(VENT_LIGHT, (vx - 2, vy - 3, 4, 1))

        # Slice along the front-most base edge slightly toward the NNE parapet so
        # every column draws cleanly over the roof deck while never sorting in front
        # of a walker outside the NNE wall.
        anchor_a = self.spine.to_native(u0, max(1.0, v0 - 2.0))
        anchor_b = self.spine.to_native(u1, max(1.0, v0 - 2.0))
        self.flush_wall([anchor_a, anchor_b], kind="building-fixture", clip_roof=False)

    def _build_penthouses(self):
        for u0, u1, v0, v1, rise in self._penthouse_specs():
            self._draw_penthouse(u0, u1, v0, v1, rise)
