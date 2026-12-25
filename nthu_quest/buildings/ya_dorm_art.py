"""國立清華大學雅齋 (Ya Dormitory, 1989, designed by C.Y. Lee / 李祖原).

Photographs and aerial views the model follows:
- South-east 6-level protruding wing, curved eaves and rubble-stone retaining wall:
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_1193.jpg
- Main entrance porch, ramp, wrought-iron gate and banyan tree:
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_1202.jpg
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_1206.jpg
- Central courtyard, 3x6 cream-white dome skylight, curved tubular eaves,
  flanking upturned-eave towers and 4-bay corridor bridge:
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_1255.jpg
- Fifth-floor drying terrace with double-pitched corrugated canopy and
  communal tower drying balconies with 4x3 black-iron grids:
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_3291.jpg
  https://sthousing.site.nthu.edu.tw/var/file/254/1254/img/448/IMG_3958.jpg
- Roof layout, four upturned-eave towers and stepped outer terraces:
  Google Maps 3D / satellite view at 24.7926°N, 120.9919°E.

map.svg turns the campus ~152° clockwise so that the real east facade faces the
lower left (x running real south -> north along the 245 px spine) and the real
north stepped facade faces the lower right (d running real east -> west into
the courtyard and west wings). The main entrance sits on the real south side
away from the camera, while the open central courtyard, recessed 2F central
hall with its 3x6 multi-dome skylight, reddish-brown 5F drying canopy, four
signature upturned-eave towers and stepped washed-pebble concrete wings all
read directly from the game camera.
"""
from random import Random

import pygame

from ..art_types import seed_for
from ..plan_canvas import PlanCanvas, inset, shade, tone


# Roof heights above ground in native art pixels.
STOREY = 10
HALL_H = 26       # Recessed 2F central hall (交誼廳) carrying the 3x6 dome skylight.
OUTER_H = 38      # Stepped-down 4F outer east/north terraces and NW corner wing.
PAVILION_H = 46   # Stepped light-grey SE corner stairhead/pavilion.
MAIN_H = 54       # Main 5F residential wings with curved upturned concrete eaves.
TOWER_H = 68      # Four signature C.Y. Lee upturned-eave corner/courtyard towers.
CANOPY_RISE = 9   # Rise of the 5F reddish-brown double-pitched drying canopy.
CURB_RISE = 4     # Concrete curb under the 3x6 multi-dome skylight.
HEADROOM = TOWER_H + 20

# Warm grey-taupe washed-pebble concrete (洗石子) and weathered concrete streaks.
WALL = "#a99e93"
WALL_LIGHT = "#c7bdb2"
WALL_SPECK = "#958a80"
WALL_SHADE = "#877e75"
WALL_DEEP = "#645d57"
STAIN = "#56514c"

# Signature C.Y. Lee thick rounded/upturned concrete eaves and parapets.
EAVE_TOP = "#ccc4b9"
EAVE_MID = "#968e85"
EAVE_CURVE = "#756e66"
EAVE_DARK = "#44403c"

# Dark-grey irregular rubble-stone retaining wall along the hillside base.
STONE_BASE = "#5c5f5d"
STONE_LIGHT = "#888c88"
STONE_DARK = "#3a3d3c"
STONE_GROUT = "#aba89e"
COPING = "#beb8ad"

# Dark-framed recessed windows, drying grids, open portals and AC condensers.
FRAME = "#2a2e32"
GLASS = "#37444c"
GLASS_DARK = "#222b31"
GLASS_LIGHT = "#7e99a2"
CURTAINS = ("#c8beaa", "#93a5ad", "#d4cfc1", "#7f8f7f", "#b39f86", "#9a8278")
VOID = "#393836"
VOID_DEEP = "#232322"
AC = "#efefe9"
AC_SHADE = "#9ea29e"
AC_FAN = "#555d61"
PIPE = "#dcdcd5"
LAUNDRY = ("#e8e5da", "#7f9bb8", "#c26c62", "#d9be6d", "#88a37c", "#cf9ab0")

# Flat concrete roofs, darker tower caps, open shafts and stepped terraces.
ROOF = "#847f76"
ROOF_LIGHT = "#9b958b"
ROOF_DARK = "#68645d"
ROOF_SEAM = "#746f67"
TERRACE = "#989187"
TERRACE_SEAM = "#827c73"
TOWER_ROOF = "#64615b"
TOWER_RIM = "#aba398"
SHAFT = "#232526"
SHAFT_WALL = "#434546"

# Central 2F hall terrace and 3x6 translucent cream-white dome skylight.
HALL_DECK = "#9e9a92"
HALL_TILE = "#8c8880"
CURB = "#615d56"
CURB_TOP = "#b6b0a6"
DOME_BASE = "#e7e1d1"
DOME_LIGHT = "#f8f4e8"
DOME_SHADE = "#bfb8a7"
DOME_RIB = "#928b7c"

# 5F drying shelters: reddish-brown double-pitched corrugated roof & amber pergolas.
CANOPY_LIT = "#8e5646"
CANOPY_SHADE = "#6b3f33"
CANOPY_RIB = "#532e25"
CANOPY_RIDGE = "#b8aea5"
AMBER = "#c9b372"
AMBER_LIGHT = "#e2cf90"
AMBER_FRAME = "#7b6f4f"

# White circular rooftop tank/vents and light-grey concrete hatches.
VENT_WHITE = "#ecece5"
VENT_SHADE = "#aeb0aa"
BOX_TOP = "#aba59b"
BOX_SIDE = "#89837a"

# The 34 traced native-pixel vertices of 雅齋 from building_art._rings.
OUTLINE = (
    (156.5, 0.25), (76.75, 70.0), (73.5, 66.25), (1.5, 121.5),
    (162.25, 307.0), (191.5, 283.25), (195.75, 287.75), (233.75, 254.0),
    (211.75, 227.0), (215.75, 223.75), (232.5, 242.5), (302.0, 182.0),
    (306.5, 186.5), (332.5, 162.5), (289.5, 116.25), (271.0, 133.5),
    (251.0, 112.75), (220.75, 140.0), (238.0, 161.5), (183.0, 208.5),
    (166.0, 187.5), (217.75, 144.25), (177.5, 97.5), (125.5, 139.5),
    (110.25, 122.75), (163.25, 77.75), (178.25, 93.75), (212.25, 65.5),
    (203.0, 54.75), (209.0, 49.75), (198.5, 36.75), (199.25, 31.5),
    (189.25, 21.0), (179.5, 28.25),
)

# Plan-coordinate bounds (x: real south->north 0..245.5, d: real east->west 0..224).
TOWER_NE = (198.0, -2.0, 252.0, 38.0)
TOWER_SE = (-2.0, 18.0, 42.0, 58.0)
TOWER_SW = (-2.0, 108.0, 68.5, 152.0)
TOWER_NW = (145.0, 151.0, 180.0, 196.5)
SE_PAVILION = (-2.0, -2.0, 24.0, 18.0)
EAST_OUTER = (24.0, -2.0, 198.0, 18.0)
NORTH_OUTER = (216.0, 94.0, 245.0, 188.0)
NW_WING = (172.0, 188.0, 245.0, 230.0)
CENTRAL_HALL = (89.0, 80.5, 154.0, 151.0)


def _rim(mask, outer, inner):
    """Non-mutating band between two insets (plan_canvas.rim mutates when outer==0)."""
    band = inset(mask.copy(), outer)
    band.erase(inset(mask.copy(), inner), (0, 0))
    return band


def _canonical(rings):
    """Match 雅齋's 34-vertex outline regardless of start index or winding."""
    if len(rings) != 1 or len(rings[0]) != len(OUTLINE):
        return None
    raw = rings[0]
    for candidate in (raw, list(reversed(raw))):
        start = min(range(len(candidate)),
                    key=lambda i: candidate[i].distance_squared_to(OUTLINE[0]))
        ordered = candidate[start:] + candidate[:start]
        if all(p.distance_to(c) <= 2.5 for p, c in zip(ordered, OUTLINE)):
            return ordered
    return None


def ya_dorm_props(shape, rings, mask):
    """Build 雅齋 on its traced outline; [] for any other footprint."""
    ring = _canonical(rings)
    if ring is None:
        return []
    return _YaDorm(shape, ring, mask).build()


# ---------------------------------------------------------------------------
# Procedural elevation textures (painted upright, sheared column-by-column).
# ---------------------------------------------------------------------------

def _pebble_fill(wall, rect, rng, base=WALL, speck=WALL_SPECK, light=WALL_LIGHT):
    """Washed-pebble concrete (洗石子) grain with occasional rain streaks."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    wall.fill(base, rect)
    for _ in range(max(1, w * h // 7)):
        px = rng.randrange(x0, x0 + w)
        py = rng.randrange(y0, y0 + h)
        wall.set_at((px, py), rng.choice((speck, light, speck)))
    for _ in range(max(1, w // 6)):
        sx = rng.randrange(x0, x0 + w)
        sy = rng.randrange(y0, max(y0 + 1, y0 + h - 3))
        sh = min(y0 + h - sy, rng.randint(2, 7))
        wall.fill(WALL_SHADE, (sx, sy, 1, sh))


def _rubble_base(wall, width, height, rng, base_h=7):
    """Dark irregular rubble-stone retaining wall (亂石擋土牆) with mortar."""
    top = max(0, height - base_h)
    bh = height - top
    if bh <= 0 or width <= 0:
        return
    wall.fill(STONE_BASE, (0, top, width, bh))
    wall.fill(COPING, (0, top, width, 1))
    if bh > 1:
        wall.fill(STONE_DARK, (0, top + 1, width, 1))
    for y in range(top + 2, height - 1):
        for x in range(width):
            hval = (x * 7 + y * 13 + (x // 3) * 5) % 11
            if hval in (0, 5):
                wall.set_at((x, y), STONE_GROUT)
            elif hval in (2, 7):
                wall.set_at((x, y), STONE_LIGHT)
            elif hval in (3, 9):
                wall.set_at((x, y), STONE_DARK)
    wall.fill(STONE_DARK, (0, height - 1, width, 1))


def _curved_eave(wall, width, depth=6, heavy=False):
    """C.Y. Lee's thick curved/upturned cantilevered concrete roof cornice."""
    if width <= 0 or depth <= 0:
        return
    wall.fill(EAVE_TOP, (0, 0, width, 1))
    if depth >= 2:
        wall.fill(WALL_LIGHT, (0, 1, width, 1))
    if depth >= 3:
        wall.fill(EAVE_MID, (0, 2, width, max(1, depth - 4)))
    if depth >= 4:
        wall.fill(EAVE_CURVE, (0, depth - 2, width, 1))
    wall.fill(EAVE_DARK, (0, depth - 1, width, 1))
    if heavy and depth >= 5:
        # Periodic dark weathered streaks wrapping around the tubular scroll eave.
        for x in range(4, width - 2, 10):
            wall.fill(STAIN, (x, 2, 2, depth - 2))
            wall.fill(EAVE_DARK, (x, depth - 3, 2, 2))
    # Subtle drop shadow cast immediately beneath the cantilevered eave lip.
    if depth < wall.get_height():
        wall.fill(WALL_DEEP, (0, depth, width, 1))


def _room_window(wall, x, y, w, rng, *, ac=True, pipe=True):
    """One recessed bedroom bay: rain hood, dark window, rounded sill & AC."""
    if w < 4 or y + 8 > wall.get_height():
        return
    # Projecting concrete rain hood above the window.
    wall.fill(WALL_LIGHT, (x, y, w, 1))
    wall.fill(WALL_DEEP, (x, y + 1, w, 1))
    # Recessed dark window frame & glass.
    wx, ww = x + 1, max(2, w - 2)
    wall.fill(FRAME, (wx, y + 2, ww, 4))
    if ww >= 3:
        wall.fill(GLASS, (wx, y + 3, ww, 3))
        wall.fill(GLASS_DARK, (wx, y + 2, ww, 1))
        if rng.random() < 0.7:
            wall.fill(rng.choice(CURTAINS), (wx + rng.randrange(ww), y + 3, 1, 3))
        wall.set_at((wx, y + 3), GLASS_LIGHT)
        if ww >= 4:
            wall.fill(FRAME, (wx + ww // 2, y + 2, 1, 4))
    # Thick rounded/cylindrical projecting concrete sill (半圓柱狀窗台).
    wall.fill(WALL_LIGHT, (x, y + 6, w, 1))
    wall.fill(WALL_SHADE, (x, y + 7, w, 1))
    if y + 8 < wall.get_height():
        wall.fill(WALL_DEEP, (x + 1, y + 8, max(1, w - 2), 1))
    # White split-system AC condenser perched on the rounded sill.
    if ac and w >= 5 and rng.random() < 0.88:
        aw = min(4, w - 2)
        ax = x + (w - aw) // 2 + (1 if rng.random() < 0.4 else 0)
        ax = min(x + w - aw - 1, max(x + 1, ax))
        wall.fill(AC, (ax, y + 4, aw, 3))
        wall.fill(AC_FAN, (ax + 1, y + 5, max(1, aw - 2), 2))
        wall.fill(AC_SHADE, (ax, y + 6, aw, 1))
    if pipe and x + w < wall.get_width():
        wall.fill(PIPE, (x + w, y + 5, 1, min(4, wall.get_height() - y - 5)))


def _room_facade(width, height, rng, *, base=True, heavy_eave=True,
                 bay_pitch=9, top_only=False):
    """Washed-pebble concrete pier-and-bay bedroom wall (IMG_1193 / IMG_1255)."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng)
    eave_h = 5 if (heavy_eave and height >= 16) else 3
    _curved_eave(wall, width, eave_h, heavy=heavy_eave)

    base_h = 7 if (base and height >= 20) else 0
    usable_top = eave_h + 1
    usable_bot = height - base_h
    bays = max(1, round(width / bay_pitch))

    if top_only:
        row_tops = [usable_top] if usable_bot - usable_top >= 8 else []
    else:
        floors = max(1, (usable_bot - usable_top) // STOREY)
        row_tops = [usable_bot - (f + 1) * STOREY for f in range(floors)
                    if usable_bot - (f + 1) * STOREY >= usable_top - 1]

    for k in range(bays):
        bx0 = k * width // bays
        bx1 = (k + 1) * width // bays
        span = bx1 - bx0
        # Full-height projecting concrete structural pier on left of each bay.
        wall.fill(WALL_LIGHT, (bx0, eave_h, 1, usable_bot - eave_h))
        if span >= 3:
            wall.fill(WALL_SHADE, (bx0 + 1, eave_h, 1, usable_bot - eave_h))
        if span < 6:
            continue
        wx = bx0 + 2
        ww = span - 3
        has_pipe = rng.random() < 0.72
        for fy in row_tops:
            if not top_only:
                wall.fill(WALL_SHADE, (bx0 + 1, fy, span - 1, 1))
                if fy + STOREY - 1 < usable_bot:
                    wall.fill(WALL_LIGHT, (bx0 + 1, fy + STOREY - 1, span - 1, 1))
                wy = fy + 1
            else:
                wy = fy + 1
            _room_window(wall, wx, wy, ww, rng, ac=True, pipe=has_pipe)
        if has_pipe and not top_only and wx + ww < width:
            wall.fill(PIPE, (wx + ww, usable_top + 2, 1,
                             max(1, usable_bot - usable_top - 3)))

    if width >= 3:
        wall.fill(WALL_LIGHT, (width - 2, eave_h, 1, usable_bot - eave_h))
        wall.fill(WALL_SHADE, (width - 1, eave_h, 1, usable_bot - eave_h))

    if base_h:
        _rubble_base(wall, width, height, rng, base_h=base_h)
    else:
        wall.fill(WALL_DEEP, (0, height - 1, width, 1))
    return wall


def _drying_grid(wall, x, y, w, h, rng):
    """Recessed communal drying alcove behind a 4x3 dark-iron square grid."""
    if w < 4 or h < 4:
        return
    wall.fill(VOID, (x, y, w, h))
    wall.fill(VOID_DEEP, (x, y, w, 2))
    # Hints of hanging laundry visible behind the black iron grid (IMG_1255).
    for _ in range(rng.randint(1, 3)):
        lx = rng.randrange(x + 1, max(x + 2, x + w - 1))
        ly = rng.randrange(y + 2, max(y + 3, y + h - 2))
        wall.fill(rng.choice(LAUNDRY), (lx, ly, 1, min(3, y + h - ly - 1)))
    wall.fill(WALL_SHADE, (x, y + h - 2, w, 2))
    wall.fill(WALL_LIGHT, (x, y + h - 2, w, 1))
    for gx in range(x, x + w, 2):
        wall.fill(FRAME, (gx, y, 1, h - 2))
    for gy in range(y, y + h - 1, 2):
        wall.fill(FRAME, (x, gy, w, 1))


def _tower_facade(width, height, rng, *, base=True, screen_right=False,
                  upper_only=False):
    """Upturned-eave corner/courtyard tower with 4x3 drying grids & transoms."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng)
    eave_h = 7 if height >= 20 else 5
    _curved_eave(wall, width, eave_h, heavy=True)

    pier = max(2, min(4, width // 6))
    wall.fill(WALL_LIGHT, (0, eave_h, 1, height - eave_h))
    wall.fill(WALL_SHADE, (pier - 1, eave_h, 1, height - eave_h))
    wall.fill(WALL_LIGHT, (width - pier, eave_h, 1, height - eave_h))
    wall.fill(WALL_DEEP, (width - 1, eave_h, 1, height - eave_h))

    base_h = 7 if (base and height >= 28) else 0
    usable_top = eave_h + 1
    usable_bot = height - base_h

    if upper_only:
        inner_x, inner_w = pier + 1, max(2, width - 2 * pier - 2)
        if inner_w >= 6 and usable_bot - usable_top >= 6:
            mid = inner_x + inner_w // 2
            gh = min(7, usable_bot - usable_top - 1)
            _drying_grid(wall, inner_x, usable_top + 1, mid - inner_x - 1, gh, rng)
            wall.fill(VOID_DEEP, (mid + 1, usable_top + 1,
                                  inner_x + inner_w - mid - 1, min(5, gh)))
            if usable_top + 6 < height:
                wall.fill(WALL_LIGHT, (mid + 1, usable_top + 6,
                                       inner_x + inner_w - mid - 1, 1))
        wall.fill(WALL_DEEP, (0, height - 1, width, 1))
        return wall

    inner_x = pier + 1
    inner_w = max(2, width - 2 * pier - 2)
    floors = max(1, (usable_bot - usable_top) // STOREY)
    split = inner_w * 55 // 100

    for f in range(floors):
        fy = usable_bot - (f + 1) * STOREY
        if fy < usable_top:
            continue
        wall.fill(WALL_SHADE, (pier, fy, width - 2 * pier, 1))
        if inner_w >= 8:
            if screen_right:
                tx, tw = inner_x, max(3, inner_w - split - 1)
                gx, gw = inner_x + tw + 2, max(4, inner_w - tw - 2)
            else:
                gx, gw = inner_x, max(4, split - 1)
                tx, tw = inner_x + gw + 2, max(3, inner_w - gw - 2)
            _drying_grid(wall, gx, fy + 2, gw, 7, rng)
            wall.fill(FRAME, (tx, fy + 2, tw, 3))
            wall.fill(GLASS, (tx + 1, fy + 3, max(1, tw - 2), 2))
            wall.set_at((tx + 1, fy + 3), GLASS_LIGHT)
            wall.fill(WALL_LIGHT, (tx, fy + 5, tw, 1))
        elif inner_w >= 4:
            _drying_grid(wall, inner_x, fy + 2, inner_w, 7, rng)

    if base_h:
        _rubble_base(wall, width, height, rng, base_h=base_h)
    else:
        wall.fill(WALL_DEEP, (0, height - 1, width, 1))
    return wall


def _bridge_courtyard_facade(width, height, rng):
    """IMG_1255 central courtyard bridge: 4 open corridor bays over 2F portal."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng)
    _curved_eave(wall, width, 4, heavy=False)
    for x in range(2, width - 2, 4):
        wall.fill(VOID, (x, 1, 2, 1))

    bays = 4
    portal_top = max(14, height - 20)
    for row_top in range(6, portal_top - 4, STOREY):
        for k in range(bays):
            bx0 = 1 + k * (width - 2) // bays
            bx1 = 1 + (k + 1) * (width - 2) // bays
            span = bx1 - bx0
            wall.fill(WALL_LIGHT, (bx0, row_top, 1, STOREY))
            if span < 4:
                continue
            rx, rw = bx0 + 1, span - 2
            wall.fill(VOID, (rx, row_top + 1, rw, 5))
            wall.fill(VOID_DEEP, (rx, row_top + 1, rw, 2))
            if rw >= 3:
                wall.fill(GLASS, (rx + 1, row_top + 3, max(1, rw - 2), 3))
            wall.fill(WALL_LIGHT, (rx, row_top + 6, rw, 1))
            wall.fill(WALL_SHADE, (rx, row_top + 7, rw, 2))
            for slot in range(rx + 1, rx + rw, 2):
                wall.set_at((slot, row_top + 7), VOID)

    px = max(2, width // 8)
    pw = max(4, width - 2 * px)
    wall.fill(VOID_DEEP, (px, portal_top, pw, height - portal_top))
    wall.fill(FRAME, (px + 2, height - 10, max(2, pw - 4), 8))
    wall.fill(GLASS, (px + 3, height - 9, max(1, pw - 6), 6))
    wall.fill(GLASS_LIGHT, (px + 3, height - 9, max(1, pw - 6), 1))
    wall.fill(WALL_LIGHT, (px - 1, portal_top, 1, height - portal_top))
    wall.fill(WALL_SHADE, (px + pw, portal_top, 1, height - portal_top))
    return wall


def _hall_lightwell_facade(width, height, rng):
    """Recessed 2F central hall (交誼廳) north wall inside the north lightwell."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng, base=WALL_SHADE)
    _curved_eave(wall, width, 4, heavy=False)
    cols = max(3, width // 11)
    for k in range(cols):
        cx0 = k * width // cols
        cx1 = (k + 1) * width // cols
        wall.fill(WALL_LIGHT, (cx0, 4, 2, height - 4))
        gx, gw = cx0 + 2, cx1 - cx0 - 3
        if gw >= 3:
            wall.fill(VOID_DEEP, (gx, 5, gw, height - 6))
            wall.fill(GLASS, (gx + 1, 7, max(1, gw - 2), height - 9))
            for gy in range(9, height - 2, 4):
                wall.fill(FRAME, (gx, gy, gw, 1))
            wall.fill(GLASS_LIGHT, (gx + 1, 7, max(1, gw - 2), 1))
    wall.fill(WALL_DEEP, (0, height - 1, width, 1))
    return wall


def _pavilion_end_facade(width, height, rng):
    """SE protruding corner pavilion: articulated blank concrete return wall."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng)
    _curved_eave(wall, width, 5, heavy=False)
    for fy in range(height - 7 - STOREY, 6, -STOREY):
        wall.fill(WALL_DEEP, (1, fy, max(1, width - 2), 1))
        wall.fill(WALL_LIGHT, (1, fy + 1, max(1, width - 2), 1))
    if width >= 8:
        sx = width // 2 - 1
        wall.fill(FRAME, (sx, 8, 3, max(4, height - 18)))
        for wy in range(10, height - 11, STOREY):
            wall.fill(GLASS, (sx + 1, wy, 1, 5))
            wall.set_at((sx + 1, wy), GLASS_LIGHT)
    _rubble_base(wall, width, height, rng, base_h=7)
    return wall


def _notch_wall(width, height, rng):
    """Deeply shadowed wall inside the NE structural notch."""
    wall = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
    _pebble_fill(wall, (0, 0, width, height), rng, base=WALL_SHADE,
                 speck=WALL_DEEP, light=WALL)
    _curved_eave(wall, width, 4, heavy=False)
    for fy in range(height - 8, 6, -STOREY):
        wall.fill(WALL_DEEP, (0, fy, width, 1))
    if width >= 5:
        for fy in range(height - 14, 8, -STOREY):
            wall.fill(VOID_DEEP, (width // 2 - 1, fy, 3, 4))
    _rubble_base(wall, width, height, rng, base_h=6)
    return wall


# ---------------------------------------------------------------------------
# Multi-level building assembler on PlanCanvas.
# ---------------------------------------------------------------------------

class _YaDorm:
    def __init__(self, shape, ring, mask):
        v0, v3, v4 = ring[0], ring[3], ring[4]
        quad = (v3, v4, v4 + (v0 - v3), v0)
        self.canvas = PlanCanvas(shape, quad, headroom=HEADROOM, margin=28)
        self.rng = Random(seed_for((shape.id, "ya-dorm")))
        self.mask = mask
        self.ring = ring

        # Exact disjoint partition of the footprint mask by elevation zone.
        # Every pixel of ``mask`` belongs to exactly one roof height.
        self.z_towers = pygame.Mask(mask.get_size())
        for rect in (TOWER_NE, TOWER_SE, TOWER_SW, TOWER_NW):
            self.z_towers.draw(self._zone(*rect), (0, 0))

        self.z_pavilion = self._zone(*SE_PAVILION)
        self.z_pavilion.erase(self.z_towers, (0, 0))

        self.z_outer = pygame.Mask(mask.get_size())
        for rect in (EAST_OUTER, NORTH_OUTER, NW_WING):
            self.z_outer.draw(self._zone(*rect), (0, 0))
        self.z_outer.erase(self.z_towers, (0, 0))
        self.z_outer.erase(self.z_pavilion, (0, 0))

        self.z_hall = self._zone(*CENTRAL_HALL)
        for higher in (self.z_towers, self.z_pavilion, self.z_outer):
            self.z_hall.erase(higher, (0, 0))

        self.z_main = mask.copy()
        for taken in (self.z_towers, self.z_pavilion, self.z_outer, self.z_hall):
            self.z_main.erase(taken, (0, 0))

        self.roof_layers = (
            (self.z_hall, HALL_H),
            (self.z_outer, OUTER_H),
            (self.z_pavilion, PAVILION_H),
            (self.z_main, MAIN_H),
            (self.z_towers, TOWER_H),
        )

    def _zone(self, x0, d0, x1, d1):
        c = self.canvas
        surface = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pts = [c.at(x, d) - c.offset for x, d in
               ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
        pygame.draw.polygon(surface, "#ffffff", pts)
        return self.mask.overlap_mask(pygame.mask.from_surface(surface), (0, 0))

    def _erase_above(self, wall_top, *, include_same=True):
        """Clip a wall against every roof layer that rises in front of it."""
        c = self.canvas
        for layer_mask, layer_z in self.roof_layers:
            if layer_z > wall_top or (include_same and layer_z == wall_top):
                c.erase(layer_mask, layer_z)

    def _emit_wall(self, texture, start, end, top_z, *, erase_same=True,
                   side_shade=1.0):
        c = self.canvas
        if side_shade != 1.0:
            texture = shade(texture, side_shade)
        # Pad top by 3 px so the 2x2 native-mask roof staircases never leave a
        # 1-2 px hairline gap above a sloping wall; erase_above clips cleanly.
        pad = 3
        padded = pygame.Surface((texture.get_width(), texture.get_height() + pad),
                                pygame.SRCALPHA)
        for row in range(pad):
            padded.blit(texture, (0, row), (0, 0, texture.get_width(), 1))
        padded.blit(texture, (0, pad))
        c.sheet(padded, start, end, top_z + pad)
        self._erase_above(top_z, include_same=erase_same)
        c.flush_wall(start, end)

    def build(self):
        self._walls_east_exterior()
        self._walls_north_exterior()
        self._walls_courtyard_and_steps()
        self._roof_hall_and_skylight()
        self._roof_outer_and_pavilion()
        self._roof_main_wings()
        self._roof_drying_canopies()
        self._roof_towers()
        return self.canvas.props

    # -- Exterior walls ------------------------------------------------------

    def _walls_east_exterior(self):
        """Real-world EAST facade (screen-SW long spine, x=0..245.5, d=0)."""
        c, rng = self.canvas, self.rng
        a, b = (0.0, 0.0), (24.0, 0.0)
        self._emit_wall(_pavilion_end_facade(c.span(a, b), PAVILION_H, rng),
                        a, b, PAVILION_H)
        a, b = (24.0, 0.0), (198.0, 0.0)
        self._emit_wall(_room_facade(c.span(a, b), OUTER_H, rng,
                                     base=True, heavy_eave=False, bay_pitch=9),
                        a, b, OUTER_H)
        a, b = (198.0, 0.0), (245.5, 0.0)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H, rng,
                                      base=True, screen_right=False),
                        a, b, TOWER_H)

    def _walls_north_exterior(self):
        """Real-world NORTH stepped facade (screen-SE, facing 蒙民偉樓/體育館)."""
        c, rng = self.canvas, self.rng
        cool = 0.86
        a, b = (245.5, 0.0), (244.8, 37.7)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H, rng,
                                      base=True, screen_right=True),
                        a, b, TOWER_H, side_shade=cool)
        a, b = (244.8, 37.7), (250.9, 38.0)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), MAIN_H, rng),
                            a, b, MAIN_H, side_shade=0.92)
        a, b = (250.9, 38.0), (247.8, 88.9)
        self._emit_wall(_room_facade(c.span(a, b), MAIN_H, rng,
                                     base=True, heavy_eave=True, bay_pitch=10),
                        a, b, MAIN_H, side_shade=cool)
        a, b = (212.9, 89.9), (212.8, 95.1)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), MAIN_H, rng),
                            a, b, MAIN_H, side_shade=0.72)
        a, b = (212.8, 95.1), (216.2, 95.2)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), MAIN_H, rng),
                            a, b, MAIN_H, side_shade=0.82)
        a, b = (216.0, 95.2), (237.9, 95.5)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), OUTER_H, rng),
                            a, b, OUTER_H, side_shade=0.82)
        a, b = (237.9, 95.5), (233.1, 187.7)
        self._emit_wall(_room_facade(c.span(a, b), OUTER_H, rng,
                                     base=True, heavy_eave=False, bay_pitch=10),
                        a, b, OUTER_H, side_shade=cool)
        a, b = (233.1, 187.7), (239.4, 188.2)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), OUTER_H, rng),
                            a, b, OUTER_H, side_shade=0.92)
        a, b = (239.4, 188.2), (236.5, 223.6)
        self._emit_wall(_room_facade(c.span(a, b), OUTER_H, rng,
                                     base=True, heavy_eave=False, bay_pitch=9),
                        a, b, OUTER_H, side_shade=cool)

    def _walls_courtyard_and_steps(self):
        """Inner courtyard facades and upper stepped walls rising over terraces."""
        c, rng = self.canvas, self.rng
        cool = 0.86

        # 1) Recessed 2F Central Hall north face into narrow lightwell (20->21).
        a, b = (153.5, 81.2), (151.3, 148.7)
        self._emit_wall(_hall_lightwell_facade(c.span(a, b), HALL_H, rng),
                        a, b, HALL_H, side_shade=0.78)

        # 2) Central courtyard north-facing elevation of South wing (IMG_1255):
        #    4-bay open corridor bridge (d=81.5..108, MAIN_H) + SW Tower (d=108..151, TOWER_H).
        a, b = (68.1, 81.5), (67.0, 108.0)
        self._emit_wall(_bridge_courtyard_facade(c.span(a, b), MAIN_H, rng),
                        a, b, MAIN_H, side_shade=cool)
        a, b = (67.0, 108.0), (65.3, 151.1)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H, rng,
                                      base=False, screen_right=False),
                        a, b, TOWER_H, side_shade=cool)

        # 3) Inner courtyard return of SW-West wing (25->26) & SE plaza facade (26->27).
        a, b = (65.0, 151.5), (87.2, 151.9)
        if c.span(a, b) > 0:
            self._emit_wall(_room_facade(c.span(a, b), MAIN_H, rng,
                                         base=False, heavy_eave=True, bay_pitch=8),
                            a, b, MAIN_H)
        a, b = (87.2, 151.9), (85.9, 196.2)
        self._emit_wall(_room_facade(c.span(a, b), MAIN_H, rng,
                                     base=True, heavy_eave=True, bay_pitch=9),
                        a, b, MAIN_H, side_shade=cool)

        # 4) Upper 5F East wing rising above the stepped East outer terrace (d=18).
        a, b = (42.0, 18.0), (198.0, 18.0)
        self._emit_wall(_room_facade(c.span(a, b), MAIN_H - OUTER_H + 4, rng,
                                     base=False, heavy_eave=True, bay_pitch=9,
                                     top_only=True),
                        a, b, MAIN_H)

        # 5) SE Pavilion step-down edge (x=24, d=0..18, 38->46).
        a, b = (24.0, 0.0), (24.0, 18.0)
        if c.span(a, b) > 0:
            self._emit_wall(_notch_wall(c.span(a, b), PAVILION_H - OUTER_H + 4, rng),
                            a, b, PAVILION_H, side_shade=cool)

        # 6) SE Corner Tower rising above SE pavilion & East wing (d=18 & x=42).
        a, b = (0.0, 18.0), (42.0, 18.0)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H - OUTER_H + 4, rng,
                                      base=False, upper_only=True),
                        a, b, TOWER_H)
        a, b = (42.0, 18.0), (42.0, 58.0)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H - MAIN_H + 4, rng,
                                      base=False, upper_only=True),
                        a, b, TOWER_H, side_shade=cool)

        # 7) SW Courtyard Tower east wall rising above 5F drying terrace (d=108).
        a, b = (0.0, 108.0), (67.0, 108.0)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H - MAIN_H + 4, rng,
                                      base=False, upper_only=True),
                        a, b, TOWER_H)

        # 8) Upper 5F North inner bar rising above stepped North outer terrace (x=216).
        a, b = (215.5, 95.0), (215.5, 188.0)
        self._emit_wall(_room_facade(c.span(a, b), MAIN_H - OUTER_H + 4, rng,
                                     base=False, heavy_eave=True, bay_pitch=10,
                                     top_only=True),
                        a, b, MAIN_H, side_shade=cool)

        # 9) NW Courtyard Tower (15..18): full-height east wall beside dome skylight
        #    and lightwell, plus north upper crown rising above the North wing.
        a, b = (149.8, 152.0), (178.0, 152.0)
        tex = _tower_facade(c.span(a, b), TOWER_H, rng, base=False, screen_right=False)
        pad = 3
        padded = pygame.Surface((tex.get_width(), tex.get_height() + pad), pygame.SRCALPHA)
        for row in range(pad):
            padded.blit(tex, (0, row), (0, 0, tex.get_width(), 1))
        padded.blit(tex, (0, pad))
        c.sheet(padded, a, b, TOWER_H + pad)
        self._erase_above(TOWER_H, include_same=True)
        c.erase(self.z_hall, HALL_H)
        c.flush_wall(a, b)
        a, b = (178.0, 152.0), (176.5, 196.0)
        self._emit_wall(_tower_facade(c.span(a, b), TOWER_H - OUTER_H + 4, rng,
                                      base=False, upper_only=True),
                        a, b, TOWER_H, side_shade=cool)

    # -- Roofs & rooftop architectural details -------------------------------

    def _slab_texture(self, zone_mask, z, base, seam, light, dark, *,
                      parapet_color=EAVE_TOP, inner_shade=ROOF_DARK,
                      rim_w=3, pitch=14):
        """Weathered concrete roof deck with slab joints and thick parapet rim."""
        c, rng = self.canvas, self.rng
        c.stamp(zone_mask, z, base)
        for x in range(6, 250, pitch):
            c.line(seam, (x, 0, z), (x, 226, z))
        for d in range(6, 224, pitch):
            c.line(seam, (0, d, z), (252, d, z))
        rects = zone_mask.get_bounding_rects()
        if rects:
            area = zone_mask.count()
            box = rects[0].unionall(rects[1:])
            for _ in range(max(4, area // 28)):
                rx = rng.randrange(box.left, box.right)
                ry = rng.randrange(box.top, box.bottom)
                if zone_mask.get_at((rx, ry)):
                    c.ink.fill(rng.choice((light, dark)),
                               (round(c.offset.x) + rx,
                                round(c.offset.y) + ry - z, 2, 1))
        c.stamp(_rim(zone_mask, rim_w, rim_w + 2), z, inner_shade)
        c.stamp(_rim(zone_mask, 0, rim_w), z, parapet_color)
        c.stamp(_rim(zone_mask, 0, 1), z, tone(parapet_color, 1.07))
        c.clip(zone_mask, z)

    def _box(self, x0, d0, x1, d1, z, rise, top, front, side):
        """Small raised concrete roof structure (hatch, curb, mezzanine)."""
        c = self.canvas
        c.face(front, (x0, d0, z), (x1, d0, z), (x1, d0, z + rise), (x0, d0, z + rise))
        c.face(side, (x1, d0, z), (x1, d1, z), (x1, d1, z + rise), (x1, d0, z + rise))
        c.face(top, (x0, d0, z + rise), (x1, d0, z + rise),
               (x1, d1, z + rise), (x0, d1, z + rise))
        c.line(tone(top, 1.12), (x0, d0, z + rise), (x1, d0, z + rise))
        c.line(tone(top, 1.08), (x0, d0, z + rise), (x0, d1, z + rise))

    def _roof_hall_and_skylight(self):
        """Recessed 2F Central Hall terrace & 3x6 cream-white dome skylight."""
        c = self.canvas
        self._slab_texture(self.z_hall, HALL_H, HALL_DECK, HALL_TILE,
                           "#aba79e", "#87837b", parapet_color=EAVE_MID,
                           inner_shade="#6f6b64", rim_w=2, pitch=8)
        c.line(EAVE_TOP, (92, 84, HALL_H), (92, 148, HALL_H), 2)
        c.line(EAVE_TOP, (150, 84, HALL_H), (150, 148, HALL_H), 2)
        c.clip(self.z_hall, HALL_H)
        c.flush_roof(HALL_H)

        # Raised dark-streaked skylight curb + 3x6 translucent white/cream domes!
        sx0, sx1 = 98.0, 145.0
        sd0, sd1 = 104.0, 138.0
        z0 = HALL_H
        z1 = z0 + CURB_RISE
        c.face("#6a665f", (sx0 - 2, sd0 - 2, z0), (sx1 + 3, sd0 - 2, z0),
               (sx1 + 3, sd1 + 2, z0), (sx0 - 2, sd1 + 2, z0))
        self._box(sx0, sd0, sx1, sd1, z0, CURB_RISE, CURB_TOP, CURB, tone(CURB, 0.84))

        nx, nd = 6, 3
        dx = (sx1 - sx0 - 2) / nx
        dd = (sd1 - sd0 - 2) / nd
        c.face(DOME_RIB, (sx0 + 1, sd0 + 1, z1), (sx1 - 1, sd0 + 1, z1),
               (sx1 - 1, sd1 - 1, z1), (sx0 + 1, sd1 - 1, z1))
        for ix in range(nx):
            for id_ in range(nd):
                u0 = sx0 + 1 + ix * dx + 0.6
                u1 = sx0 + 1 + (ix + 1) * dx - 0.6
                v0 = sd0 + 1 + id_ * dd + 0.6
                v1 = sd0 + 1 + (id_ + 1) * dd - 0.6
                c.face(DOME_SHADE, (u0, v0, z1), (u1, v0, z1),
                       (u1, v1, z1), (u0, v1, z1))
                c.face(DOME_BASE, (u0 + 0.7, v0 + 0.7, z1 + 1.2),
                       (u1 - 0.7, v0 + 0.7, z1 + 1.2),
                       (u1 - 0.7, v1 - 0.7, z1 + 1.2),
                       (u0 + 0.7, v1 - 0.7, z1 + 1.2))
                c.face(DOME_LIGHT, (u0 + 1.5, v0 + 1.5, z1 + 2.0),
                       (u1 - 1.7, v0 + 1.5, z1 + 2.0),
                       (u1 - 1.7, v1 - 1.7, z1 + 2.0),
                       (u0 + 1.5, v1 - 1.7, z1 + 2.0))
        c.flush_object(sx1, sd0, "building-wall")

    def _roof_outer_and_pavilion(self):
        """Stepped-down 4F East/North outer terraces, NW wing and SE pavilion."""
        c = self.canvas
        self._slab_texture(self.z_outer, OUTER_H, TERRACE, TERRACE_SEAM,
                           "#a9a298", "#7e7870", parapet_color=EAVE_TOP,
                           inner_shade=ROOF_DARK, rim_w=2, pitch=12)
        c.face(ROOF_DARK, (24, 13, OUTER_H), (198, 13, OUTER_H),
               (198, 18, OUTER_H), (24, 18, OUTER_H))
        c.face(ROOF_DARK, (216, 95, OUTER_H), (221, 95, OUTER_H),
               (221, 188, OUTER_H), (216, 188, OUTER_H))
        # Recessed vent/stair shaft framed by a concrete curb on the NW corner wing.
        c.face(EAVE_TOP, (184, 200, OUTER_H), (208, 200, OUTER_H),
               (208, 216, OUTER_H), (184, 216, OUTER_H))
        c.face(SHAFT_WALL, (186, 202, OUTER_H), (206, 202, OUTER_H),
               (206, 214, OUTER_H), (186, 214, OUTER_H))
        c.face(SHAFT, (188, 204, OUTER_H), (205, 204, OUTER_H),
               (205, 213, OUTER_H), (188, 213, OUTER_H))
        c.clip(self.z_outer, OUTER_H)
        c.flush_roof(OUTER_H)

        self._slab_texture(self.z_pavilion, PAVILION_H, BOX_TOP, TERRACE_SEAM,
                           "#beb8ae", "#8d877e", parapet_color=WALL_LIGHT,
                           inner_shade=ROOF_DARK, rim_w=2, pitch=10)
        c.face(SHAFT_WALL, (6, 5, PAVILION_H), (16, 5, PAVILION_H),
               (16, 13, PAVILION_H), (6, 13, PAVILION_H))
        c.face(SHAFT, (8, 6, PAVILION_H), (15, 6, PAVILION_H),
               (15, 12, PAVILION_H), (8, 12, PAVILION_H))
        c.clip(self.z_pavilion, PAVILION_H)
        c.flush_roof(PAVILION_H)

    def _roof_main_wings(self):
        """Main 5F concrete roofs with curved parapets, hatches & white tank."""
        c = self.canvas
        self._slab_texture(self.z_main, MAIN_H, ROOF, ROOF_SEAM,
                           ROOF_LIGHT, ROOF_DARK, parapet_color=EAVE_TOP,
                           inner_shade=EAVE_DARK, rim_w=3, pitch=14)
        c.face(ROOF_LIGHT, (52, 26, MAIN_H), (188, 26, MAIN_H),
               (188, 46, MAIN_H), (52, 46, MAIN_H))
        c.face(ROOF_LIGHT, (184, 102, MAIN_H), (208, 102, MAIN_H),
               (208, 180, MAIN_H), (184, 180, MAIN_H))
        # Subtle inner shadow band along the courtyard parapet of the East wing.
        c.face(ROOF_DARK, (48, 72, MAIN_H), (192, 72, MAIN_H),
               (192, 79, MAIN_H), (48, 79, MAIN_H))
        for x in range(56, 190, 14):
            c.line(ROOF_SEAM, (x, 26, MAIN_H), (x, 46, MAIN_H))
        for d in range(106, 180, 14):
            c.line(ROOF_SEAM, (184, d, MAIN_H), (208, d, MAIN_H))
        c.stamp(_rim(self.z_main, 0, 3), MAIN_H, EAVE_TOP)
        c.stamp(_rim(self.z_main, 0, 1), MAIN_H, WALL_LIGHT)
        c.clip(self.z_main, MAIN_H)
        c.flush_roof(MAIN_H)

        # 1) Raised square stairwell/elevator mezzanine near NE tower & courtyard.
        self._box(160, 50, 194, 78, MAIN_H, 5, BOX_TOP, BOX_SIDE, tone(BOX_SIDE, 0.84))
        c.face(ROOF_DARK, (164, 54, MAIN_H + 5), (190, 54, MAIN_H + 5),
               (190, 74, MAIN_H + 5), (164, 74, MAIN_H + 5))
        c.flush_object(194, 50, "building-wall")

        # 2) Small concrete roof hatch/stairhead on the East wing near SE tower.
        self._box(50, 36, 66, 52, MAIN_H, 4, BOX_TOP, BOX_SIDE, tone(BOX_SIDE, 0.84))
        c.flush_object(66, 36, "building-wall")

        # 3) Prominent bright white circular/oval rooftop tank/vent on East wing.
        center = c.point(146, 34, MAIN_H + 2)
        shadow_center = c.point(148, 33, MAIN_H)
        pygame.draw.ellipse(c.ink, ROOF_DARK, (shadow_center[0] - 6, shadow_center[1] - 4, 12, 8))
        pygame.draw.ellipse(c.ink, VENT_SHADE, (center[0] - 5, center[1] - 3, 11, 7))
        pygame.draw.ellipse(c.ink, VENT_WHITE, (center[0] - 5, center[1] - 4, 10, 6))
        pygame.draw.ellipse(c.ink, "#ffffff", (center[0] - 3, center[1] - 3, 5, 3))
        c.flush_object(152, 30, "building-wall")

        # 4) Small rooftop mechanical vent box on NE projecting bay (6->7).
        self._box(212, 54, 232, 74, MAIN_H, 4, BOX_TOP, BOX_SIDE, tone(BOX_SIDE, 0.84))
        c.face(SHAFT, (217, 59, MAIN_H + 4), (227, 59, MAIN_H + 4),
               (227, 69, MAIN_H + 4), (217, 69, MAIN_H + 4))
        c.flush_object(232, 54, "building-wall")

        # 5) Raised concrete parapet/stair cap on SW-West wing (0..27).
        self._box(22, 162, 52, 186, MAIN_H, 4, BOX_TOP, BOX_SIDE, tone(BOX_SIDE, 0.84))
        c.flush_object(52, 162, "building-wall")

    def _roof_drying_canopies(self):
        """5F reddish-brown double-pitched drying canopy & amber pergolas."""
        c = self.canvas
        z = MAIN_H
        x0, xm, x1 = 12.0, 34.0, 55.0
        d0, d1 = 61.0, 105.0
        ridge_z = z + CANOPY_RISE
        eave_z = z + 4

        c.face(ROOF_DARK, (x0, d0, z), (x1 + 3, d0, z),
               (x1 + 3, d1, z), (x0, d1, z))
        for pd in (d0 + 4, (d0 + d1) / 2, d1 - 4):
            c.line("#888d8f", (x1, pd, z), (x1, pd, eave_z), 1)
        c.face(CANOPY_SHADE, (x0, d0, eave_z), (xm, d0, ridge_z),
               (xm, d1, ridge_z), (x0, d1, eave_z))
        c.face(CANOPY_LIT, (xm, d0, ridge_z), (x1, d0, eave_z),
               (x1, d1, eave_z), (xm, d1, ridge_z))
        for dd in range(int(d0) + 3, int(d1), 4):
            c.line(CANOPY_RIB, (x0, dd, eave_z), (xm, dd, ridge_z))
            c.line(CANOPY_RIB, (xm, dd, ridge_z), (x1, dd, eave_z))
        c.face(VOID, (x0, d0, eave_z), (x1, d0, eave_z), (xm, d0, ridge_z))
        c.line(CANOPY_RIDGE, (xm, d0, ridge_z), (xm, d1, ridge_z), 2)
        c.line(CANOPY_RIDGE, (x1, d0, eave_z), (x1, d1, eave_z), 1)
        c.line(CANOPY_RIDGE, (x0, d0, eave_z), (x0, d1, eave_z), 1)
        c.flush_object(x1, d0, "building-wall")

        # Translucent amber-yellow corrugated pergolas (採光罩, IMG_1255).
        for pd0, pd1 in ((58.0, 70.0), (95.0, 107.0)):
            px0, px1 = 56.0, 66.0
            pz = z + 4
            c.face(AMBER, (px0, pd0, pz), (px1, pd0, pz),
                   (px1, pd1, pz), (px0, pd1, pz))
            for u in range(int(px0) + 2, int(px1), 3):
                c.line(AMBER_LIGHT, (u, pd0, pz), (u, pd1, pz))
            for v in range(int(pd0), int(pd1) + 1, 4):
                c.line(AMBER_FRAME, (px0, v, pz), (px1, v, pz))
            c.line(AMBER_FRAME, (px1, pd0, pz), (px1, pd1, pz))
            c.flush_object(px1, pd0, "building-wall")

    def _tower_well(self, x0, d0, x1, d1):
        """Dark recessed rectangular open vertical shaft on a tower roof."""
        c = self.canvas
        z = TOWER_H
        c.face(SHAFT, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))
        c.line(SHAFT_WALL, (x0, d0, z), (x0, d1, z), 2)
        c.line(SHAFT_WALL, (x0, d1, z), (x1, d1, z), 2)
        c.line(TOWER_RIM, (x1, d0, z), (x1, d1, z), 1)
        c.line(TOWER_RIM, (x0, d0, z), (x1, d0, z), 1)

    def _roof_towers(self):
        """Four signature C.Y. Lee upturned-eave towers with roof shafts."""
        c = self.canvas
        self._slab_texture(self.z_towers, TOWER_H, TOWER_ROOF, "#585651",
                           "#78746d", "#514f4b", parapet_color=TOWER_RIM,
                           inner_shade=EAVE_DARK, rim_w=3, pitch=12)

        # 1) NE Corner Tower (foreground): 2 rectangular open shafts aligned N-S.
        self._tower_well(206, 9, 219, 28)
        self._tower_well(224, 9, 237, 28)

        # 2) SW Courtyard Tower: 2 rectangular open shafts aligned N-S.
        self._tower_well(18, 118, 35, 141)
        self._tower_well(41, 118, 57, 141)

        # 3) NW Courtyard Tower: 1 square central open shaft.
        self._tower_well(156, 165, 171, 183)

        # 4) SE Corner Tower (清大雅齋): 1 dark central square recess + white vent.
        self._tower_well(11, 28, 31, 48)
        vc = c.point(21, 38, TOWER_H)
        pygame.draw.circle(c.ink, VENT_SHADE, (vc[0] + 1, vc[1] + 1), 4)
        pygame.draw.circle(c.ink, VENT_WHITE, vc, 3)
        c.ink.set_at((vc[0] - 1, vc[1] - 1), pygame.Color("#ffffff"))

        c.clip(self.z_towers, TOWER_H)
        c.flush_roof(TOWER_H)
