"""國立清華大學醫輔大樓 (Clinic & Counseling Building: 1F 衛生保健組, 2F 諮商中心).

Exterior & aerial references:
- Google Maps 2025-01 unobstructed front photo & 2017-07 / 2011-01 Street View
  along the ESE road facade (facing 學習資源中心 / 旺宏館 in map.svg):
  10-bay two-storey dusty salmon-terracotta vertical finger-brick piers
  (丁掛磚) alternating with recessed off-white painted concrete spandrel bays,
  alternating shallow white concrete arched headers and flat-top bands on 2F,
  4x4 colonial-grid white aluminum windows, 1F silver metal security grilles,
  wall-mounted split AC condensers and recessed concrete AC sleeve hoods.
- Bay 5 classical/postmodern projecting portico with segmented beige stone
  piers, curved concrete architrave flanked by circular medallions, and a
  white-framed triangular glass pediment gable; 2025 accessible wheelchair ramp
  with black vertical-picket handrails, orange traffic cone, and blue-and-white
  accessible parking stall painted on the reddish-pink brick paver forecourt.
- Bay 7 1F Health Center (衛生保健組) entrance with a flat charcoal-steel and
  tinted-glass canopy on four slender steel posts, washed-stone cheek walls,
  two front steps, warm orange-brown vertical wooden plaques, and the signature
  orange-red Greek cross (+) emblem inside a cream parapet panel above.
- SSW corner dark charcoal-brown freestanding「醫輔中心」signboard among
  cypress foliage, croton/photinia hedge south of Bay 7, and SW corner blade
  sign.
- Google Maps satellite & 2026-02 WNW photosphere: flat pale-beige concrete
  waterproof roof with transverse expansion joints, continuous silver metal
  pipe parapet railing, and a white sloped stairwell shelter along the WNW
  (map-East) roof edge.

Map orientation note:
map.svg rotates campus ~147 deg clockwise from true North, so the traced
rectangular footprint (path9, original 10-bay block) runs nearly North-South
with its real-life ESE main entrance facade on the map-West long edge (facing
the road toward 學習資源中心) and its real-life NNE short end on the map-South
edge facing the camera.
"""
import math
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for


# Vertical dimensions in native art pixels (ART_SCALE = 2).
PARAPET = 6           # Coping + frieze / red-cross panel band.
STOREY = 15           # Two institutional storeys (level with 2F 善齋 at ~40px).
FLOORS = 2
PLINTH = 3            # Exposed medium-gray concrete base.
HEIGHT = PARAPET + FLOORS * STOREY + PLINTH  # 39 px total parapet height.
RAIL_H = 3            # Silver metal pipe safety railing above parapet.
PENT_H = 10           # White sloped stairwell shelter on East (WNW) roof edge.
HEADROOM = HEIGHT + PENT_H + 6

# Exact traced footprint corners of path9 in native pixels from bounds.topleft,
# wound nw -> sw -> se -> ne so West front (nw->sw) and South end (sw->se) run
# cleanly around the visible faces.
_LANDMARKS = (
    (0.97, 4.01),     # 0: nw (real-life front-SSW, toward 教育館)
    (11.58, 178.66),  # 1: sw (real-life front-NNE, toward 化工館)
    (73.10, 177.95),  # 2: se (real-life rear-NNE)
    (63.20, 1.89),    # 3: ne (real-life rear-SSW)
)

# Ten real front-facade bays from SSW (u=0) to NNE (u=175).
BAYS = 10
ARCHED_BAYS = {1, 3, 5, 7}  # 0-based indices for real Bays 2, 4, 6, 8.
PORTICO_BAY = 4             # Bay 5: classical triangular-pediment portico.
CANOPY_BAY = 6              # Bay 7: 1F Health Center glass canopy & red cross.

# Dusty salmon-terracotta vertical finger-brick (丁掛磚) palette.
BRICK = "#c58f82"
BRICK_LIGHT = "#d6a496"
BRICK_GROUT = "#af7b70"
BRICK_DARK = "#96655c"
BRICK_SHADE = "#7b514a"

# Chalky off-white concrete bays, arches & coping.
CONC = "#e2e0d7"
CONC_LIGHT = "#f2f0e8"
CONC_STAIN = "#cccbc2"
CONC_SHADE = "#b2b2aa"

# Medium-gray unpainted concrete plinth.
PLINTH_TOP = "#c2c2ba"
PLINTH_FACE = "#9a9b95"
PLINTH_DARK = "#6b6c67"

# White colonial 4x4 grid windows, 1F security grilles, AC condensers & pipes.
FRAME = "#f3f4ef"
FRAME_SHADE = "#bdbfb9"
GLASS_DARK = "#26333b"
GLASS = "#3e515c"
GLASS_GRILLE_BG = "#2c3b44"
GLASS_LIGHT = "#78929b"
GLASS_GLINT = "#b2c8cc"
GRILLE = "#b9bdb7"
AC_BODY = "#eff0ea"
AC_SHADE = "#a4a7a1"
AC_FAN = "#5b6266"
AC_HOOD = "#3c3b39"
PIPE = "#cfd1ca"
PIPE_SHADE = "#939691"

# Signature orange-red medical Greek cross (+) on Bay 7 parapet.
CROSS_PANEL = "#dcd7c8"
CROSS_RED = "#d44b32"
CROSS_BRIGHT = "#e66347"

# Bay 5 projecting portico (segmented stone piers, concrete lintel, glass gable).
PIER_STONE = "#bfa59a"
PIER_LIGHT = "#d9c5ba"
PIER_GROOVE = "#7a675f"
PORTICO_CONC = "#c8c5ba"
PORTICO_LIGHT = "#ebe8dd"
PORTICO_SHADE = "#7f7d74"
PEDIMENT_SUN = "#c2d8d5"
PEDIMENT_SHADE = "#6b8b90"
PEDIMENT_DARK = "#4b6268"
DOOR_BRONZE = "#4e392d"
DOOR_GLASS = "#263036"
PORCH_SHADOW = "#2b2422"

# Bay 7 projecting Health Center flat canopy, washed-stone cheeks & wood signs.
STEEL = "#3b4349"
STEEL_LIGHT = "#647078"
STEEL_DARK = "#242a2f"
CANOPY_GLASS = (112, 148, 154, 180)
CANOPY_GLINT = (196, 222, 220, 215)
CHEEK_STONE = "#9f998e"
CHEEK_LIGHT = "#bcb6aa"
CHEEK_DARK = "#6c6860"
STEP_TOP = "#d6d4cb"
STEP_RISER = "#94928a"
PLAQUE_WOOD = "#b86b30"
PLAQUE_DARK = "#7d431c"

# Forecourt brick pavers, 2025 accessible ramp, parking stall, sign & hedges.
PAVER = "#c68b84"
PAVER_ALT = "#b87c76"
PAVER_LIGHT = "#d6a098"
PAVER_GRID = "#999a95"
RAMP_TOP = "#cccac1"
RAMP_SIDE = "#99978f"
RAIL_BLACK = "#22262a"
RAIL_HIGH = "#555c63"
PARKING_BLUE = "#4588bf"
PARKING_WHITE = "#edf0ee"
CONE_ORANGE = "#ec5e24"
SIGN_BG = "#2e2926"
SIGN_EDGE = "#4e4944"
SIGN_TEXT = "#f0efe9"
SHRUB_DARK = "#2b472c"
SHRUB_MID = "#40663b"
SHRUB_LIGHT = "#5d854b"
SHRUB_RED = "#943e34"
BLADE_BG = "#ebeae4"

# Flat waterproof concrete roof, parapet pipe railing & WNW stairwell shelter.
ROOF_BASE = "#ccc6ba"
ROOF_LIGHT = "#d8d3c7"
ROOF_SEAM = "#b2aca0"
ROOF_STAIN = "#bbb5a9"
ROOF_DRAIN = "#585c5e"
COPING = "#e6e2d6"
PIPE_RAIL = "#d8dcdb"
PIPE_RAIL_SHADE = "#899092"
PENT_ROOF = "#e3e4de"
PENT_LIGHT = "#f2f2ec"
PENT_SHADE = "#b5b7b1"
PENT_WALL = "#d4d3cb"
PENT_SHADOW = "#9a958b"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _canonical(rings):
    """Canonicalize the 4-corner footprint as [nw, sw, se, ne]; None if altered."""
    if len(rings) != 1 or len(rings[0]) != 4:
        return None
    ring = list(rings[0])
    # Ensure CCW winding in screen (y-down) coordinates: nw -> sw -> se -> ne.
    if sum(a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])) > 0:
        ring.reverse()
    start = min(range(4), key=lambda i: ring[i].distance_squared_to(_LANDMARKS[0]))
    ring = ring[start:] + ring[:start]
    for pt, target in zip(ring, _LANDMARKS):
        if pt.distance_to(target) > 2.5:
            return None
    return ring


def _axes(ring):
    """Orthonormal front axes: along (nw->sw), out (West toward road), front length."""
    nw, sw = ring[0], ring[1]
    along = (sw - nw).normalize()
    out = pygame.Vector2(-along.y, along.x)
    return along, out, nw.distance_to(sw)


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


# ---------------------------------------------------------------------------
# Masonry & facade detail helpers
# ---------------------------------------------------------------------------

def _brick_texture(surface, rect, tone, rng):
    """Vertical dusty salmon-terracotta finger-brick tiles (丁掛磚)."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    base = _tone(BRICK, tone)
    grout = _tone(BRICK_GROUT, tone)
    light = _tone(BRICK_LIGHT, tone)
    dark = _tone(BRICK_DARK, tone)
    surface.fill(base, rect)
    # Fine vertical finger-tile striations every 2px + horizontal course joints every 4px.
    for x in range(x0, x0 + w, 2):
        surface.fill(grout, (x, y0, 1, h))
    for y in range(y0 + 3, y0 + h, 4):
        surface.fill(grout, (x0, y, w, 1))
    for _ in range(max(1, w * h // 14)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.set_at((rx, ry), rng.choice((light, dark)))


def _grid_window(surface, x, y, w, h, tone, rng, *, grille=False):
    """White-framed colonial grid window (4x4 look); 1F adds silver security bars."""
    if w < 5 or h < 5:
        return
    frame = _tone(FRAME, tone)
    shade = _tone(FRAME_SHADE, tone)
    surface.fill(frame, (x, y, w, h))
    surface.fill(shade, (x, y, 1, h))
    surface.fill(shade, (x, y, w, 1))
    # Fill interior panes with dark/mid blue-gray glass (deeper behind 1F grilles).
    ix, iy, iw, ih = x + 1, y + 1, w - 2, h - 2
    surface.fill(_tone(GLASS_GRILLE_BG if grille else GLASS, tone), (ix, iy, iw, ih))
    surface.fill(_tone(GLASS_DARK, tone), (ix, iy, iw, max(1, ih // 3)))
    # Crisp white colonial muntins (cross grid).
    mid_x = x + w // 2
    mid_y = y + h // 2
    surface.fill(frame, (mid_x, iy, 1, ih))
    surface.fill(frame, (ix, mid_y, iw, 1))
    if w >= 8 and not grille:
        surface.fill(shade, (x + 2, iy, 1, ih))
        surface.fill(shade, (x + w - 3, iy, 1, ih))
    # Subtle sky glint on upper glass panes.
    for px in (ix, mid_x + 1):
        if px < x + w - 1:
            surface.set_at((px, iy + 1 if ih > 2 else iy), _tone(GLASS_GLINT, tone))
            if mid_y + 1 < y + h - 1:
                surface.set_at((px, mid_y + 1), _tone(GLASS_LIGHT, tone))
    # 1F exterior silver metal security grille bars.
    if grille:
        bar = _tone(GRILLE, tone)
        for gx in range(ix + 1, ix + iw, 2):
            surface.fill(bar, (gx, iy, 1, ih))
        for gy in range(iy + 1, iy + ih, 2):
            surface.fill(bar, (ix, gy, iw, 1))
    # Crisp sill and shadow below.
    surface.fill(_tone(CONC_LIGHT, tone), (x - 1, y + h, w + 2, 1))
    surface.fill(_tone(CONC_SHADE, tone), (x, y + h + 1, w, 1))


def _ac_unit(surface, x, y, tone):
    """Wall-mounted white split AC outdoor condenser with dark round fan."""
    surface.fill(_tone(AC_BODY, tone), (x, y, 5, 4))
    surface.fill(_tone(AC_SHADE, tone), (x, y + 3, 5, 1))
    surface.fill(_tone(AC_SHADE, tone), (x + 4, y, 1, 4))
    surface.fill(_tone(AC_FAN, tone), (x + 1, y + 1, 2, 2))
    surface.set_at((x + 1, y + 1), _tone(AC_SHADE, tone))


def _ac_sleeve(surface, x, y, tone, w=4):
    """Recessed rectangular concrete AC transom cutout with projecting white ledge."""
    surface.fill(_tone(AC_HOOD, tone), (x, y, w, 2))
    surface.fill(_tone(CONC_LIGHT, tone), (x, y + 2, w, 1))
    surface.fill(_tone(BRICK_SHADE, tone), (x, y + 3, w, 1))


# ---------------------------------------------------------------------------
# South short-end facade (real-life NNE end, 61.5 px wide, fully front-facing)
# ---------------------------------------------------------------------------

def _paint_south_facade(width, rng):
    """Paint the 2-storey South short-end elevation (real-life NNE end)."""
    tone = 0.98
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _brick_texture(wall, (0, 0, width, HEIGHT), tone, rng)

    # Top pale concrete coping cap and brick cornice line.
    wall.fill(_tone(COPING, tone), (0, 0, width, 1))
    wall.fill(_tone(BRICK_LIGHT, tone), (0, 1, width, 1))

    # Three recessed off-white concrete bays framed by four terracotta piers.
    bays = (
        (round(width * 0.11), round(width * 0.32), False),
        (round(width * 0.40), round(width * 0.60), True),   # Center arched 2F bay
        (round(width * 0.68), round(width * 0.89), False),
    )

    body_bot = HEIGHT - PLINTH
    for idx, (bx0, bx1, arched) in enumerate(bays):
        bw = bx1 - bx0
        if bw < 8:
            continue
        # Recessed white concrete vertical band.
        top_y = PARAPET + 2 if arched else 1
        wall.fill(_tone(CONC, tone), (bx0, top_y, bw, body_bot - top_y))
        # Subtle rainwater weathering streaks on the off-white concrete.
        for sx in range(bx0 + 1, bx1 - 1, 2):
            if rng.random() < 0.55:
                wall.fill(_tone(CONC_STAIN, tone), (sx, top_y + 1, 1, body_bot - top_y - 2))
        # Pier cast shadow on left edge of bay & sunlit brick arris on pier.
        wall.fill(_tone(CONC_SHADE, tone), (bx0, top_y, 1, body_bot - top_y))
        if bx0 > 0:
            wall.fill(_tone(BRICK_LIGHT, tone), (bx0 - 1, 1, 1, body_bot - 1))

        if arched:
            # Signature shallow white concrete arch molding over the 2F window.
            arch_y = PARAPET + 1
            wall.fill(_tone(CONC_LIGHT, tone), (bx0 + 2, arch_y - 1, bw - 4, 1))
            wall.fill(_tone(CONC_LIGHT, tone), (bx0 + 1, arch_y, bw - 2, 1))
            wall.fill(_tone(CONC, tone), (bx0 + 2, arch_y, bw - 4, 2))
            wall.fill(_tone(CONC_LIGHT, tone), (bx0, arch_y + 1, 1, body_bot - arch_y - 1))
            wall.fill(_tone(CONC_LIGHT, tone), (bx1 - 1, arch_y + 1, 1, body_bot - arch_y - 1))
            wall.fill(_tone(BRICK_SHADE, tone), (bx0 + 2, arch_y - 2, bw - 4, 1))
        else:
            # Flat-top white parapet frieze header (matches NNE corner photo).
            wall.fill(_tone(CONC_LIGHT, tone), (bx0, 1, bw, 1))
            wall.fill(_tone(CONC_STAIN, tone), (bx0, 2, bw, 3))
            wall.fill(_tone(CONC_SHADE, tone), (bx0, 5, bw, 1))

        # 2F white-framed colonial grid window.
        wx = bx0 + (bw - 8) // 2
        _grid_window(wall, wx, PARAPET + 3, 8, 8, tone, rng, grille=False)

        # 1F white-framed window with silver metal security grille.
        _grid_window(wall, wx, PARAPET + STOREY + 3, 8, 8, tone, rng, grille=True)

        # Recessed concrete AC sleeve hoods on flanking piers (matches NNE corner photo).
        if idx == 0 and bx0 >= 5:
            _ac_sleeve(wall, bx0 - 4, PARAPET + 2, tone, w=4)
        elif idx == 2 and bx1 + 4 < width:
            _ac_sleeve(wall, bx1 + 1, PARAPET + 2, tone, w=3)

    # Vertical light-gray PVC downpipe running down the left-center brick pier.
    pipe_x = bays[0][1] + 2
    wall.fill(_tone(PIPE, tone), (pipe_x, 2, 1, body_bot - 2))
    for py in range(5, body_bot - 2, 6):
        wall.set_at((pipe_x, py), _tone(PIPE_SHADE, tone))

    # Ground-level medium-gray concrete plinth.
    p_top = HEIGHT - PLINTH
    wall.fill(_tone(PLINTH_TOP, tone), (0, p_top, width, 1))
    wall.fill(_tone(PLINTH_FACE, tone), (0, p_top + 1, width, PLINTH - 1))
    wall.fill(_tone(PLINTH_DARK, tone), (0, HEIGHT - 1, width, 1))
    for px in range(1, width - 1, 3):
        if rng.random() < 0.45:
            wall.set_at((px, p_top + 1), _tone(PLINTH_DARK, tone))

    # Wall-mounted split AC condensers on 1F plinth & 2F sill (matches 2017 photo).
    _ac_unit(wall, bays[0][0] + 2, HEIGHT - PLINTH - 4, tone)
    _ac_unit(wall, bays[2][0] + 3, HEIGHT - PLINTH - 4, tone)
    _ac_unit(wall, bays[2][0] + 2, PARAPET + STOREY - 2, tone)

    return wall


# ---------------------------------------------------------------------------
# Flat concrete roof, parapet railing & WNW sloped stairwell shelter
# ---------------------------------------------------------------------------

def _paint_roof(mask, ring, rng):
    """Flat pale-beige concrete waterproof roof with expansion joints & drains."""
    w, h = mask.get_size()
    roof = pygame.Surface((w, h), pygame.SRCALPHA)
    roof.fill(ROOF_BASE)

    # Subtle weathered concrete mottling.
    for _ in range(w * h // 18):
        rx, ry = rng.randrange(w), rng.randrange(h)
        roof.fill(
            rng.choice((ROOF_LIGHT, ROOF_STAIN, "#c2bcb0")),
            (rx, ry, rng.randint(1, 3), 1),
        )

    along, out, length = _axes(ring)
    inward = -out
    nw = ring[0]
    depth_span = (ring[3] - ring[0]).dot(inward)

    # Five transverse waterproofing / expansion joints across the roof deck
    # (matching satellite imagery of the original 10-bay block).
    for frac in (0.18, 0.36, 0.54, 0.72, 0.88):
        u = length * frac
        a = nw + along * u + inward * 3
        b = nw + along * u + inward * (depth_span - 3)
        pygame.draw.line(roof, ROOF_SEAM, a, b, 1)
        pygame.draw.line(roof, ROOF_LIGHT, a + along * 1, b + along * 1, 1)

    # Subtle longitudinal gutter channels & dark roof drains with rainwater stains.
    for inset in (6, depth_span - 7):
        a = nw + along * 5 + inward * inset
        b = nw + along * (length - 5) + inward * inset
        pygame.draw.line(roof, ROOF_SEAM, a, b, 1)
    for u_frac in (0.24, 0.48, 0.74, 0.90):
        p = nw + along * (length * u_frac) + inward * 7
        pygame.draw.ellipse(roof, ROOF_STAIN, (round(p.x) - 5, round(p.y) - 4, 10, 8))
        roof.fill(ROOF_DRAIN, (round(p.x) - 1, round(p.y) - 1, 2, 2))

    # Two small rectangular concrete exhaust curbs along the roof center spine.
    for u_pos in (34, 138):
        p = nw + along * u_pos + inward * (depth_span * 0.46)
        cx, cy = round(p.x), round(p.y)
        roof.fill(PENT_SHADOW, (cx + 1, cy, 6, 5))
        roof.fill(PENT_WALL, (cx - 2, cy - 2, 6, 5))
        roof.fill(COPING, (cx - 2, cy - 2, 6, 1))
        roof.fill(ROOF_DRAIN, (cx, cy, 2, 2))

    # Perimeter raised parapet rim: crisp cream coping, inner parapet shadow.
    eroded = mask
    for color in (COPING, "#d8d3c6", "#aba59a"):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(roof, setcolor=color, unsetcolor=None)
        eroded = inner

    # Along the exact rasterized West parapet edge: tint the brick pier caps and
    # mark Bay 7's cream panel & orange-red cross right on the outer coping pixels
    # so there are zero jagged seams against the 2px-quantized SVG mask!
    bay_len = length / BAYS
    c_u0 = CANOPY_BAY * bay_len + 3.5
    c_u1 = (CANOPY_BAY + 1) * bay_len - 3.5
    c_mid = (c_u0 + c_u1) / 2.0
    for y in range(2, h - 2):
        # Find leftmost pixel of mask on row y.
        left_x = next((x for x in range(w) if mask.get_at((x, y))), None)
        if left_x is None:
            continue
        u = (pygame.Vector2(left_x, y) - nw).dot(along)
        if c_u0 <= u <= c_u1:
            col = CROSS_RED if abs(u - c_mid) <= 2.2 else CROSS_PANEL
            for dx in (0, 1):
                if left_x + dx < w and mask.get_at((left_x + dx, y)):
                    roof.set_at((left_x + dx, y), pygame.Color(col))
        else:
            # Brick pier cap at bay boundaries vs cream concrete coping over flat bays.
            phase = u % bay_len
            if phase < 2.6 or phase > bay_len - 2.6:
                roof.set_at((left_x, y), pygame.Color(BRICK))

    # Mask strictly to the exact SVG footprint.
    mask.to_surface(roof, setcolor=None, unsetcolor=(0, 0, 0, 0))
    return roof


def _paint_penthouse(ring):
    """White sloped stairwell/utility shelter along the mid-East (WNW) roof edge.

    Returns (image, topleft, foot_y) in footprint coordinates.
    """
    along, out, _ = _axes(ring)
    inward = -out
    nw = ring[0]
    depth_span = (ring[3] - ring[0]).dot(inward)

    u0, u1 = 72.0, 102.0
    in0, in1 = depth_span - 18.0, depth_span - 4.0
    z_base = HEIGHT
    z_eave = HEIGHT + 7
    z_ridge = HEIGHT + PENT_H

    def gp(u, d_in, z):
        p = nw + along * u + inward * d_in
        return pygame.Vector2(p.x, p.y - z)

    pts = [gp(u, d, z) for u in (u0 - 2, u1 + 2) for d in (in0 - 4, in1 + 2) for z in (z_base, z_ridge + 2)]
    off = pygame.Vector2(math.floor(min(p.x for p in pts)) - 1, math.floor(min(p.y for p in pts)) - 1)
    size = (math.ceil(max(p.x for p in pts) - off.x) + 2, math.ceil(max(p.y for p in pts) - off.y) + 2)
    img = pygame.Surface(size, pygame.SRCALPHA)

    def pt(u, d_in, z):
        v = gp(u, d_in, z) - off
        return (v.x, v.y)

    # Cast shadow onto the concrete roof deck (westward & southward).
    pygame.draw.polygon(
        img,
        PENT_SHADOW,
        [
            pt(u0 + 2, in0 - 3, z_base),
            pt(u1 + 2, in0 - 3, z_base),
            pt(u1 + 2, in1, z_base),
            pt(u0 + 2, in1, z_base),
        ],
    )
    # West side wall (facing across roof deck).
    pygame.draw.polygon(
        img,
        PENT_WALL,
        [pt(u0, in0, z_base), pt(u1, in0, z_base), pt(u1, in0, z_eave), pt(u0, in0, z_eave)],
    )
    # South short end wall (facing camera) with shaded louvered service door.
    pygame.draw.polygon(
        img,
        PENT_WALL,
        [pt(u1, in0, z_base), pt(u1, in1, z_base), pt(u1, in1, z_ridge), pt(u1, in0, z_eave)],
    )
    pygame.draw.polygon(
        img,
        "#555d62",
        [pt(u1, in0 + 3.5, z_base), pt(u1, in0 + 8.5, z_base), pt(u1, in0 + 8.5, z_base + 5.2), pt(u1, in0 + 3.5, z_base + 5.2)],
    )
    for lz in (z_base + 1.5, z_base + 3.0, z_base + 4.3):
        pygame.draw.line(img, "#848c90", pt(u1, in0 + 4.2, lz), pt(u1, in0 + 7.8, lz), 1)
    pygame.draw.line(img, PENT_SHADE, pt(u1, in0, z_base), pt(u1, in1, z_base), 1)

    # Sloped white corrugated metal roof (rising gently from west eave to east ridge).
    pygame.draw.polygon(
        img,
        PENT_ROOF,
        [
            pt(u0 - 1, in0 - 1, z_eave),
            pt(u1 + 1, in0 - 1, z_eave),
            pt(u1 + 1, in1 + 1, z_ridge),
            pt(u0 - 1, in1 + 1, z_ridge),
        ],
    )
    for u in range(int(u0) + 3, int(u1), 4):
        pygame.draw.line(img, PENT_SHADE, pt(u, in0 - 1, z_eave), pt(u, in1 + 1, z_ridge), 1)
    pygame.draw.line(img, PENT_LIGHT, pt(u0 - 1, in1 + 1, z_ridge), pt(u1 + 1, in1 + 1, z_ridge), 1)
    pygame.draw.line(img, "#7c807d", pt(u0 - 1, in0 - 1, z_eave), pt(u1 + 1, in0 - 1, z_eave), 1)
    pygame.draw.line(img, "#8e928f", pt(u1 + 1, in0 - 1, z_eave), pt(u1 + 1, in1 + 1, z_ridge), 1)

    box = img.get_bounding_rect()
    foot_y = (nw + along * (u1 + 1) + inward * in0).y
    return img.subsurface(box).copy(), off + box.topleft, foot_y


def _paint_parapet_railing(ring):
    """Continuous silver metal pipe safety railing along the building parapet.

    Yields (image, topleft, foot_y) segments sorted cleanly above the roof.
    """
    nw, sw, se, ne = ring
    along, out, _ = _axes(ring)
    inward = -out

    def rail_strip(p0, p1, step_px, *, inset_vec, foot_bias=0.5):
        dist = p0.distance_to(p1)
        count = max(1, round(dist / step_px))
        pts = [p0 + inset_vec, p1 + inset_vec]
        x0 = math.floor(min(p.x for p in pts)) - 2
        x1 = math.ceil(max(p.x for p in pts)) + 2
        y0 = math.floor(min(p.y for p in pts)) - HEIGHT - RAIL_H - 2
        y1 = math.ceil(max(p.y for p in pts)) - HEIGHT + 2
        canvas = pygame.Surface((x1 - x0, y1 - y0), pygame.SRCALPHA)

        def loc(v, z):
            return (v.x - x0, v.y - z - y0)

        a = p0 + inset_vec
        b = p1 + inset_vec
        # Vertical posts every ~10px anchored with a subtle base shadow dot.
        for i in range(count + 1):
            v = a.lerp(b, i / count)
            pygame.draw.line(canvas, PIPE_RAIL_SHADE, loc(v, HEIGHT), loc(v, HEIGHT + RAIL_H), 1)
            base_pt = loc(v, HEIGHT - 0.5)
            bx, by = round(base_pt[0]), round(base_pt[1])
            if 0 <= bx < canvas.get_width() and 0 <= by < canvas.get_height():
                canvas.set_at((bx, by), pygame.Color("#9e998e"))
        # Mid and top horizontal pipes.
        pygame.draw.line(canvas, PIPE_RAIL_SHADE, loc(a, HEIGHT + 1), loc(b, HEIGHT + 1), 1)
        pygame.draw.line(canvas, PIPE_RAIL, loc(a, HEIGHT + RAIL_H), loc(b, HEIGHT + RAIL_H), 1)

        slices = max(1, math.ceil(dist / 16))
        for k in range(slices):
            sa = a.lerp(b, k / slices)
            sb = a.lerp(b, (k + 1) / slices)
            sx0 = max(0, math.floor(min(sa.x, sb.x)) - x0 - 1)
            sx1 = min(canvas.get_width(), math.ceil(max(sa.x, sb.x)) - x0 + 2)
            sy0 = max(0, math.floor(min(sa.y, sb.y)) - HEIGHT - RAIL_H - y0 - 1)
            sy1 = min(canvas.get_height(), math.ceil(max(sa.y, sb.y)) - HEIGHT - y0 + 2)
            if sx1 <= sx0 or sy1 <= sy0:
                continue
            sub = canvas.subsurface((sx0, sy0, sx1 - sx0, sy1 - sy0))
            box = sub.get_bounding_rect()
            if box:
                foot = max(sa.y, sb.y) + foot_bias
                yield sub.subsurface(box).copy(), pygame.Vector2(x0 + sx0 + box.x, y0 + sy0 + box.y), foot

    # South parapet railing (facing camera).
    yield from rail_strip(sw, se, 10, inset_vec=along * -1.0, foot_bias=0.6)
    # West parapet railing (facing road).
    yield from rail_strip(nw, sw, 11, inset_vec=inward * 1.2, foot_bias=0.6)
    # East parapet railing (rear edge).
    yield from rail_strip(ne, se, 12, inset_vec=out * 1.0, foot_bias=0.4)
    # North parapet railing.
    yield from rail_strip(nw, ne, 12, inset_vec=along * 1.0, foot_bias=0.2)


# ---------------------------------------------------------------------------
# West long front facade (real-life ESE 10-bay main facade, 3D plan projected)
# ---------------------------------------------------------------------------

def _paint_west_facade_and_relief(ring, mask, rng):
    """Build the 10-bay West (ESE) main facade with stepped brick piers, white
    bays, AC units, and Bay 7 red-cross parapet emblem.

    Uses direct 3D (u, d, z) projection so the steep edge (dx=10.6 over dy=175)
    stays crisp and gap-free, clipped cleanly below the raised roof mask.
    """
    nw, sw = ring[0], ring[1]
    along, out, length = _axes(ring)
    bay_len = length / BAYS
    # Stop 1px before sw so West piers never poke below the South plinth edge.
    wall_len = length - 1.0

    pad_l, pad_r, pad_t, pad_b = 10, 6, HEIGHT + 8, 8
    w, h = mask.get_size()
    cw, ch = w + pad_l + pad_r, h + pad_t + pad_b
    canvas = pygame.Surface((cw, ch), pygame.SRCALPHA)

    def pt(u, d, z):
        p = nw + along * u + out * d
        return (p.x + pad_l, p.y - z + pad_t)

    def quad(color, *verts):
        pygame.draw.polygon(canvas, color, [pt(*v) for v in verts])

    def seg(color, a, b, width=1):
        pygame.draw.line(canvas, color, pt(*a), pt(*b), width)

    # 1. Continuous base backing spanning d=-1.5..0 so 2px SVG mask quantization
    #    leaves zero gaps along the roof-to-wall seam.
    quad(_tone(BRICK, 0.90), (0, -1.5, 0), (wall_len, -1.5, 0), (wall_len, -1.5, HEIGHT), (0, -1.5, HEIGHT))
    quad(_tone(BRICK, 0.90), (0, 0, 0), (wall_len, 0, 0), (wall_len, 0, HEIGHT), (0, 0, HEIGHT))
    quad(_tone(PLINTH_FACE, 0.90), (0, 0, 0), (wall_len, 0, 0), (wall_len, 0, PLINTH), (0, 0, PLINTH))

    # 2. Ten bays from SSW (Bay 0) to NNE (Bay 9).
    for i in range(BAYS):
        u0 = i * bay_len
        u1 = min(wall_len, (i + 1) * bay_len)
        b0 = u0 + 3.0
        b1 = u1 - 3.0
        if b1 <= b0:
            continue
        arched = i in ARCHED_BAYS

        # Recessed off-white concrete bay panel (d=0).
        bay_top = HEIGHT - PARAPET - 1 if arched else HEIGHT - 1
        quad(_tone(CONC, 0.92), (b0, 0, PLINTH), (b1, 0, PLINTH), (b1, 0, bay_top), (b0, 0, bay_top))
        if arched:
            seg(_tone(CONC_LIGHT, 0.94), (b0, 0, bay_top), (b1, 0, bay_top), 1)
        else:
            seg(_tone(CONC_LIGHT, 0.94), (b0, 0, HEIGHT - 1), (b1, 0, HEIGHT - 1), 1)

        # 2F colonial grid window on every bay.
        w0, w1 = b0 + 1.6, b1 - 1.6
        z2_bot, z2_top = PLINTH + STOREY + 4, PLINTH + STOREY + 12
        quad(_tone(FRAME, 0.93), (w0, 0.2, z2_bot), (w1, 0.2, z2_bot), (w1, 0.2, z2_top), (w0, 0.2, z2_top))
        quad(_tone(GLASS, 0.92), (w0 + 1, 0.3, z2_bot + 1), (w1 - 1, 0.3, z2_bot + 1),
             (w1 - 1, 0.3, z2_top - 1), (w0 + 1, 0.3, z2_top - 1))
        seg(_tone(FRAME, 0.95), ((w0 + w1) / 2, 0.4, z2_bot), ((w0 + w1) / 2, 0.4, z2_top), 1)
        seg(_tone(FRAME, 0.95), (w0, 0.4, (z2_bot + z2_top) / 2), (w1, 0.4, (z2_bot + z2_top) / 2), 1)

        # 1F security-grilled window (except Bay 5 portico & Bay 7 clinic entrance).
        if i not in (PORTICO_BAY, CANOPY_BAY):
            z1_bot, z1_top = PLINTH + 4, PLINTH + 12
            quad(_tone(FRAME, 0.91), (w0, 0.2, z1_bot), (w1, 0.2, z1_bot), (w1, 0.2, z1_top), (w0, 0.2, z1_top))
            quad(_tone(GLASS_DARK, 0.92), (w0 + 1, 0.3, z1_bot + 1), (w1 - 1, 0.3, z1_bot + 1),
                 (w1 - 1, 0.3, z1_top - 1), (w0 + 1, 0.3, z1_top - 1))
            seg(_tone(GRILLE, 0.92), (w0 + 1, 0.4, (z1_bot + z1_top) / 2), (w1 - 1, 0.4, (z1_bot + z1_top) / 2), 1)

        # Wall-mounted split AC condensers protruding slightly proud (d=0..2.5) on selected bays.
        if i in (1, 3, 5, 8, 9):
            ac_u0, ac_u1 = w0 + 1, w0 + 6
            ac_z = PLINTH + STOREY - 2 if i in (1, 3, 5) else PLINTH + 1
            quad(_tone(AC_SHADE, 0.92), (ac_u1, 0, ac_z), (ac_u1, 2.4, ac_z),
                 (ac_u1, 2.4, ac_z + 3.5), (ac_u1, 0, ac_z + 3.5))
            quad(_tone(AC_BODY, 0.96), (ac_u0, 0, ac_z + 3.5), (ac_u1, 0, ac_z + 3.5),
                 (ac_u1, 2.4, ac_z + 3.5), (ac_u0, 2.4, ac_z + 3.5))
            quad(_tone(AC_BODY, 0.92), (ac_u0, 2.4, ac_z), (ac_u1, 2.4, ac_z),
                 (ac_u1, 2.4, ac_z + 3.5), (ac_u0, 2.4, ac_z + 3.5))
            seg(_tone(AC_FAN, 0.90), (ac_u0 + 1.5, 2.5, ac_z + 1), (ac_u0 + 3.5, 2.5, ac_z + 2.5), 1)

        # Bay 7 (CANOPY_BAY): iconic orange-red Greek cross (+) inside cream parapet panel!
        if i == CANOPY_BAY:
            cz0, cz1 = HEIGHT - PARAPET, HEIGHT - 0.5
            cu0, cu1 = b0 + 1.0, b1 - 1.0
            cmid_u = (cu0 + cu1) / 2
            cmid_z = (cz0 + cz1) / 2
            quad(CROSS_PANEL, (cu0, 0.6, cz0), (cu1, 0.6, cz0), (cu1, 0.6, cz1), (cu0, 0.6, cz1))
            # Crisp Greek cross (+) arms on the parapet face.
            quad(
                CROSS_RED,
                (cmid_u - 1.4, 1.1, cz0 + 0.8),
                (cmid_u + 1.4, 1.1, cz0 + 0.8),
                (cmid_u + 1.4, 1.1, cz1 - 0.6),
                (cmid_u - 1.4, 1.1, cz1 - 0.6),
            )
            quad(
                CROSS_BRIGHT,
                (cu0 + 1.6, 1.1, cmid_z - 1.0),
                (cu1 - 1.6, 1.1, cmid_z - 1.0),
                (cu1 - 1.6, 1.1, cmid_z + 1.0),
                (cu0 + 1.6, 1.1, cmid_z + 1.0),
            )

    # 3. Eleven projecting salmon-terracotta brick piers (d=0..1.5) creating real relief!
    for i in range(BAYS + 1):
        pu0 = max(0.0, i * bay_len - 2.4)
        pu1 = min(wall_len, i * bay_len + 2.4)
        if pu1 <= pu0:
            continue
        quad(_tone(BRICK_DARK, 0.94), (pu1, 0, PLINTH), (pu1, 1.5, PLINTH),
             (pu1, 1.5, HEIGHT), (pu1, 0, HEIGHT))
        quad(_tone(BRICK, 0.94), (pu0, 1.5, PLINTH), (pu1, 1.5, PLINTH),
             (pu1, 1.5, HEIGHT), (pu0, 1.5, HEIGHT))
        seg(_tone(COPING, 0.96), (pu0, 1.5, HEIGHT), (pu1, 1.5, HEIGHT), 1)
        for z in range(PLINTH + 4, HEIGHT - 2, 5):
            seg(_tone(BRICK_GROUT, 0.90), (pu0, 1.5, z), (pu1, 1.5, z), 1)
        quad(_tone(PLINTH_FACE, 0.92), (pu0, 1.5, 0), (pu1, 1.5, 0), (pu1, 1.5, PLINTH), (pu0, 1.5, PLINTH))

        # Blue wheelchair sign plaque on pier just north of Bay 5 portico (2025 photo).
        if i == PORTICO_BAY:
            quad(PARKING_BLUE, (pu0 + 0.5, 1.7, PLINTH + 6), (pu1 - 0.5, 1.7, PLINTH + 6),
                 (pu1 - 0.5, 1.7, PLINTH + 10), (pu0 + 0.5, 1.7, PLINTH + 10))
            seg(PARKING_WHITE, (pu0 + 1.1, 1.8, PLINTH + 8), (pu1 - 1.1, 1.8, PLINTH + 8), 1)

    # Clip strictly against the raised roof footprint mask AND below South plinth bottom.
    visible = pygame.mask.from_surface(canvas)
    visible.erase(mask, (pad_l, pad_t - HEIGHT))
    south_limit = math.floor(sw.y) + pad_t
    if south_limit < ch:
        visible.erase(pygame.Mask((cw, ch - south_limit), fill=True), (0, south_limit))
    visible.to_surface(canvas, setcolor=None, unsetcolor=(0, 0, 0, 0))

    # Cut in compact slices so depth increases cleanly down the 175px West face.
    props = []
    box = canvas.get_bounding_rect()
    if not box:
        return []
    for sx in range(box.left, box.right, 2):
        sw_col = min(2, box.right - sx)
        col = pygame.Rect(sx, box.top, sw_col, box.height)
        sub = canvas.subsurface(col)
        cbox = sub.get_bounding_rect()
        if not cbox:
            continue
        for sy in range(cbox.top, cbox.bottom, 16):
            sh = min(16, cbox.bottom - sy)
            piece = sub.subsurface((cbox.left, sy, cbox.width, sh))
            pbox = piece.get_bounding_rect()
            if not pbox:
                continue
            local_x = sx + cbox.left + pbox.x - pad_l
            local_y = box.top + sy + pbox.y - pad_t
            foot_y = min(sw.y, max(nw.y, local_y + pbox.height + 12))
            props.append((piece.subsurface(pbox).copy(), local_x, local_y, foot_y))
    return props


# ---------------------------------------------------------------------------
# Forecourt ground paving, 2025 accessible parking, portico, canopy, ramp & sign
# ---------------------------------------------------------------------------

def _forecourt_paving(ring, rng):
    """Reddish-pink interlocking brick forecourt with gray concrete grid strips
    and the 2025 blue-and-white accessible parking stall (d = 0..17 West of wall).

    Returns list of (image, x, y, foot_y) emitted strictly below walkers.
    """
    nw, sw = ring[0], ring[1]
    along, out, length = _axes(ring)

    pad_l, pad_r, pad_t, pad_b = 26, 6, 8, 8
    w = math.ceil(max(nw.x, sw.x)) + pad_l + pad_r
    h = math.ceil(max(nw.y, sw.y)) + pad_t + pad_b
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    def pt(u, d):
        p = nw + along * u + out * d
        return (p.x + pad_l, p.y + pad_t)

    # Brick forecourt runs from Bay 2 (u=16) flush to the SW corner plinth (u=length-1.8).
    u_start, u_end, d_max = 16.0, length - 1.8, 17.0
    poly = [pt(u_start, 0), pt(u_end, 0), pt(u_end, d_max), pt(u_start, d_max)]
    pygame.draw.polygon(surf, PAVER, poly)

    # Subtle brick paver grain clipped inside forecourt polygon.
    paver_mask = pygame.mask.from_surface(surf)
    box = surf.get_bounding_rect()
    for py in range(box.top, box.bottom, 2):
        shift = (py // 2) % 2 * 2
        for px in range(box.left + shift, box.right, 4):
            if paver_mask.get_at((px, py)):
                col = rng.choice((PAVER_ALT, PAVER_LIGHT, PAVER))
                surf.set_at((px, py), col)
                if px + 1 < box.right and paver_mask.get_at((px + 1, py)):
                    surf.set_at((px + 1, py), col)

    # Gray concrete grid strips dividing the red brick sidewalk into squares.
    for u in range(int(u_start), int(u_end) + 1, 16):
        pygame.draw.line(surf, PAVER_GRID, pt(u, 0), pt(u, d_max), 1)
    pygame.draw.line(surf, PAVER_GRID, pt(u_start, 9.0), pt(u_end, 9.0), 1)
    pygame.draw.line(surf, "#878883", pt(u_start, d_max), pt(u_end, d_max), 1)
    pygame.draw.line(surf, "#8e625d", pt(u_start, 0.8), pt(u_end, 0.8), 2)

    # 2025 Blue-and-White Accessible Parking Stall (u=37..72, d=9.6..16.5) sitting
    # cleanly west of the wheelchair ramp without touching the Bay 5 portico gable!
    su0, su1, sd0, sd1 = 37.0, 71.0, 9.6, 16.4
    pygame.draw.polygon(
        surf, PARKING_WHITE, [pt(su0, sd0), pt(su1, sd0), pt(su1, sd1), pt(su0, sd1)], 1
    )
    # Diagonal white hatched loading zone (u=37..48).
    for hu in range(39, 48, 3):
        pygame.draw.line(surf, PARKING_WHITE, pt(hu, sd0 + 0.5), pt(hu + 2.5, sd1 - 0.5), 1)
    # Central sky-blue wheelchair square (u=49..67, d=10.4..15.6).
    pygame.draw.polygon(
        surf,
        PARKING_BLUE,
        [pt(49.0, 10.4), pt(67.0, 10.4), pt(67.0, 15.6), pt(49.0, 15.6)],
    )
    # Crisp white wheelchair symbol inside the blue box.
    mid_u, mid_d = 58.0, 13.0
    pygame.draw.line(surf, PARKING_WHITE, pt(mid_u - 1.5, mid_d), pt(mid_u + 1.5, mid_d), 1)
    pygame.draw.line(surf, PARKING_WHITE, pt(mid_u, mid_d - 1.2), pt(mid_u, mid_d + 1.5), 1)
    surf.set_at(tuple(map(round, pt(mid_u + 1.5, mid_d - 1.2))), pygame.Color(PARKING_WHITE))

    # Slice horizontally in 4px strips; depth = strip_top - 1 so walkers always
    # draw cleanly on top of the brick forecourt and parking markings.
    out_props = []
    for y in range(box.top, box.bottom, 4):
        sh = min(4, box.bottom - y)
        row = surf.subsurface((box.left, y, box.width, sh))
        rbox = row.get_bounding_rect()
        if not rbox:
            continue
        lx = box.left + rbox.x - pad_l
        ly = y + rbox.y - pad_t
        out_props.append((row.subsurface(rbox).copy(), lx, ly, ly - 1.0))
    return out_props


def _projecting_structures(ring, rng):
    """Build all 3D projecting structures along the West (ESE) forecourt:
    - SSW corner cypress shrubs & dark charcoal「醫輔中心」freestanding signboard
    - 2025 accessible wheelchair ramp with black vertical-picket handrails & cone
    - Bay 5 classical/postmodern triangular-pediment glass-and-stone portico
    - Bay 7 1F Health Center flat charcoal steel-and-glass canopy, steps & wood plaques
    - Bay 8-9 croton/photinia shrubbery hedge
    - SW corner projecting blade sign

    Returns list of (image, x, y, foot_y) in footprint coordinates.
    """
    nw, sw = ring[0], ring[1]
    along, out, length = _axes(ring)

    pad_l, pad_r, pad_t, pad_b = 26, 8, 36, 12
    w = math.ceil(max(nw.x, sw.x)) + pad_l + pad_r
    h = math.ceil(max(nw.y, sw.y)) + pad_t + pad_b
    ink = pygame.Surface((w, h), pygame.SRCALPHA)
    results = []

    def pt(u, d, z=0.0):
        p = nw + along * u + out * d
        return pygame.Vector2(p.x + pad_l, p.y - z + pad_t)

    def quad(color, *verts):
        pygame.draw.polygon(ink, color, [pt(*v) for v in verts])

    def line(color, a, b, width=1):
        pygame.draw.line(ink, color, pt(*a), pt(*b), width)

    def flush(foot_y):
        box = ink.get_bounding_rect()
        if box:
            results.append((ink.subsurface(box).copy(), box.x - pad_l, box.y - pad_t, foot_y))
            ink.fill((0, 0, 0, 0), box)

    def flush_by_u(u_start, u_end, d_ref, step=8):
        """Emit ink sliced into horizontal bands whose foot follows ground u."""
        box = ink.get_bounding_rect()
        if not box:
            return
        for y in range(box.top, box.bottom, step):
            sh = min(step, box.bottom - y)
            strip = ink.subsurface((box.left, y, box.width, sh))
            sbox = strip.get_bounding_rect()
            if not sbox:
                continue
            ly = y + sbox.y - pad_t
            y_lo = (nw + along * u_start + out * d_ref).y
            y_hi = (nw + along * u_end + out * d_ref).y
            foot = max(y_lo, min(y_hi, ly + sbox.height + 4))
            results.append((strip.subsurface(sbox).copy(), box.left + sbox.x - pad_l, ly, foot))
        ink.fill((0, 0, 0, 0), box)

    # 1. SSW Corner (Bay 1): compact dark cypress hedge & dark「醫輔中心」signboard.
    for cx_u, cx_d, rad in ((5.5, 4.5, 4.5), (9.5, 3.8, 4.0), (8.0, 7.2, 3.5)):
        c = pt(cx_u, cx_d, 4.5)
        pygame.draw.ellipse(ink, SHRUB_DARK, (round(c.x - rad), round(c.y - rad * 1.1), round(rad * 2), round(rad * 2.1)))
        pygame.draw.ellipse(ink, SHRUB_MID, (round(c.x - rad * 0.75), round(c.y - rad * 1.0), round(rad * 1.5), round(rad * 1.5)))
        pygame.draw.ellipse(ink, SHRUB_LIGHT, (round(c.x - rad * 0.4), round(c.y - rad * 0.9), round(rad * 0.8), round(rad * 0.8)))
    flush((nw + along * 11 + out * 5).y)

    # Freestanding dark charcoal-brown「醫輔中心 / Clinic & Counseling Center」signboard
    # planted on two slender dark posts perpendicular to the road (2017 Street View).
    su = 15.0
    sd0, sd1 = 4.5, 18.5
    line("#6e6660", (su + 0.8, sd0 + 1.0, 0), (su + 0.8, sd1 - 1.0, 0), 2)
    line(STEEL_DARK, (su, sd0 + 2.0, 0), (su, sd0 + 2.0, 9), 1)
    line(STEEL_DARK, (su, sd1 - 2.0, 0), (su, sd1 - 2.0, 9), 1)
    c_sign = pt(su, (sd0 + sd1) / 2.0, 6.8)
    sx, sy = round(c_sign.x) - 7, round(c_sign.y) - 4
    ink.fill(SIGN_EDGE, (sx, sy, 14, 8))
    ink.fill(SIGN_BG, (sx + 1, sy + 1, 12, 6))
    # Four distinct 2x2 white character glyphs (醫 輔 中 心) with 1px spacing.
    for gx in (sx + 2, sx + 5, sx + 8, sx + 11):
        ink.fill(SIGN_TEXT, (gx, sy + 2, 2, 2))
        ink.set_at((gx + 1, sy + 2), pygame.Color("#c9cac4"))
    # Crisp English subtitle line beneath the four characters.
    ink.fill("#b4b5af", (sx + 2, sy + 5, 10, 1))
    flush((nw + along * su + out * 11).y + 0.5)

    # 2. 2025 Accessible Wheelchair Ramp deck (Bays 3-5, u=36..97, d=0..8.8).
    def ramp_z(u):
        if u < 69.0:
            return max(0.0, min(4.0, 4.0 * (u - 36.0) / 33.0))
        if u <= 90.0:
            return 4.0
        return max(0.0, 4.0 * (97.0 - u) / 7.0)

    ramp_d = 8.6
    quad(
        RAMP_TOP,
        (36, 0, 0),
        (69, 0, 4),
        (90, 0, 4),
        (97, 0, 0),
        (97, ramp_d, 0),
        (90, ramp_d, 4),
        (69, ramp_d, 4),
        (36, ramp_d, 0),
    )
    quad(RAMP_SIDE, (36, ramp_d, 0), (69, ramp_d, 4), (90, ramp_d, 4), (97, ramp_d, 0),
         (97, ramp_d, 0), (90, ramp_d, 0), (69, ramp_d, 0), (36, ramp_d, 0))
    # North run of black vertical-picket handrail (u=36..69).
    for u in range(36, 70, 3):
        rz = ramp_z(u)
        line(RAIL_BLACK, (u, ramp_d, rz), (u, ramp_d, rz + 5.2), 1)
    for z_off, col in ((1.0, RAIL_BLACK), (5.0, RAIL_BLACK), (5.5, RAIL_HIGH)):
        line(col, (36, ramp_d, z_off), (69, ramp_d, 4 + z_off), 1)
    line(RAIL_BLACK, (36, 1.0, 5.0), (36, ramp_d, 5.0), 1)
    flush_by_u(36, 97, ramp_d, step=10)

    # 3. Bay 5 Projecting Classical/Postmodern Gabled Portico (u=70..90, d=0..8.4, z=3..25).
    pu0, pu1 = 70.0, 90.0
    pm = (pu0 + pu1) / 2.0  # 80.0 ridge center
    pd = 8.4                # clean projection behind outer ramp handrail (d=8.6)
    z_floor = 3.5
    z_lintel = 15.0
    z_eave = 19.0
    z_apex = 25.0

    # Deep shaded porch interior & dark bronze-framed glass double doors.
    quad(PORCH_SHADOW, (pu0 + 2.0, 0.2, z_floor), (pu1 - 2.0, 0.2, z_floor),
         (pu1 - 2.0, 0.2, z_lintel), (pu0 + 2.0, 0.2, z_lintel))
    quad(PORCH_SHADOW, (pu1 - 3.6, 0.2, z_floor), (pu1 - 3.6, pd - 3.6, z_floor),
         (pu1 - 3.6, pd - 3.6, z_lintel), (pu1 - 3.6, 0.2, z_lintel))
    quad(DOOR_BRONZE, (pu0 + 5.0, 0.8, z_floor), (pu1 - 5.0, 0.8, z_floor),
         (pu1 - 5.0, 0.8, z_lintel - 2.0), (pu0 + 5.0, 0.8, z_lintel - 2.0))
    quad(DOOR_GLASS, (pu0 + 6.0, 1.0, z_floor + 1.0), (pu1 - 6.0, 1.0, z_floor + 1.0),
         (pu1 - 6.0, 1.0, z_lintel - 3.0), (pu0 + 6.0, 1.0, z_lintel - 3.0))

    # North & South chunky segmented beige stone-block piers (4 stacked blocks each).
    for pier_u0, pier_u1 in ((pu0, pu0 + 3.6), (pu1 - 3.6, pu1)):
        quad(PIER_STONE, (pier_u1, pd - 3.6, z_floor), (pier_u1, pd, z_floor),
             (pier_u1, pd, z_lintel), (pier_u1, pd - 3.6, z_lintel))
        quad(PIER_LIGHT, (pier_u0, pd, z_floor), (pier_u1, pd, z_floor),
             (pier_u1, pd, z_lintel), (pier_u0, pd, z_lintel))
        for gz in (z_floor + 2.8, z_floor + 5.6, z_floor + 8.4):
            line(PIER_GROOVE, (pier_u1, pd - 3.6, gz), (pier_u1, pd, gz), 1)
            line(PIER_GROOVE, (pier_u0, pd, gz), (pier_u1, pd, gz), 1)

    # Thick concrete architrave / entablature with curved beam & circular medallions!
    quad(PORTICO_CONC, (pu1, 0, z_lintel), (pu1, pd + 0.7, z_lintel),
         (pu1, pd + 0.7, z_eave), (pu1, 0, z_eave))
    line(PORTICO_SHADE, (pu1, 0, z_lintel), (pu1, pd + 0.7, z_lintel), 1)
    line(PORTICO_LIGHT, (pu1, 0, z_eave), (pu1, pd + 0.7, z_eave), 1)
    quad(PORTICO_CONC, (pu0, pd + 0.7, z_lintel), (pu1, pd + 0.7, z_lintel),
         (pu1, pd + 0.7, z_eave), (pu0, pd + 0.7, z_eave))
    quad(PORTICO_LIGHT, (pu0 + 3.4, pd + 1.3, z_lintel + 1.3), (pu1 - 3.4, pd + 1.3, z_lintel + 1.3),
         (pu1 - 3.4, pd + 1.3, z_eave - 0.5), (pu0 + 3.4, pd + 1.3, z_eave - 0.5))
    line(PORTICO_SHADE, (pu0 + 3.4, pd + 1.3, z_lintel + 0.8), (pu1 - 3.4, pd + 1.3, z_lintel + 0.8), 1)
    for med_u in (pu0 + 1.8, pu1 - 1.8):
        mc = pt(med_u, pd + 1.1, (z_lintel + z_eave) / 2)
        pygame.draw.circle(ink, PORTICO_SHADE, (round(mc.x), round(mc.y)), 2)
        pygame.draw.circle(ink, PORTICO_LIGHT, (round(mc.x), round(mc.y)), 1)

    # Iconic white-framed triangular pitched glass pediment / gable canopy!
    # Strong tonal contrast between sunlit north glass slope and shaded south slope.
    quad(PEDIMENT_SUN, (pu0 + 0.6, 0, z_eave), (pm, 0, z_apex), (pm, pd, z_apex), (pu0 + 0.6, pd, z_eave))
    quad(PEDIMENT_SHADE, (pm, 0, z_apex), (pu1 - 0.6, 0, z_eave), (pu1 - 0.6, pd, z_eave), (pm, pd, z_apex))
    quad(PEDIMENT_DARK, (pu0 + 1.0, pd + 0.2, z_eave), (pu1 - 1.0, pd + 0.2, z_eave), (pm, pd + 0.2, z_apex))
    for d_rib in (2.8, 5.6):
        line(PORTICO_LIGHT, (pm, d_rib, z_apex), (pu1 - 0.6, d_rib, z_eave), 1)
        line(PORTICO_LIGHT, (pm, d_rib, z_apex), (pu0 + 0.6, d_rib, z_eave), 1)
    line(PORTICO_LIGHT, (pm, 0, z_apex), (pm, pd + 0.4, z_apex), 2)
    line(PORTICO_LIGHT, (pu0 + 0.6, pd + 0.3, z_eave), (pm, pd + 0.3, z_apex), 1)
    line(PORTICO_LIGHT, (pu1 - 0.6, pd + 0.3, z_eave), (pm, pd + 0.3, z_apex), 1)
    line(PEDIMENT_DARK, (pu1 - 0.6, 0, z_eave - 0.4), (pu1 - 0.6, pd + 0.4, z_eave - 0.4), 1)
    flush((nw + along * pu1 + out * pd).y + 0.3)

    # Front & south return of the 2025 black picket ramp railing (sits cleanly IN FRONT
    # of the portico landing & steps down to the orange traffic cone at the ramp turn!).
    for u in range(70, 98, 3):
        rz = ramp_z(u)
        line(RAIL_BLACK, (u, ramp_d, rz), (u, ramp_d, rz + 5.2), 1)
    for z_off, col in ((1.0, RAIL_BLACK), (5.0, RAIL_BLACK), (5.5, RAIL_HIGH)):
        line(col, (69, ramp_d, 4 + z_off), (90, ramp_d, 4 + z_off), 1)
        line(col, (90, ramp_d, 4 + z_off), (97, ramp_d, z_off), 1)
    line(RAIL_BLACK, (97, 1.0, 5.0), (97, ramp_d, 5.0), 1)
    # Upright accessible sign post & bright orange traffic cone at the south ramp turn
    # (right beside the south corner of the blue accessible stall in 2025-01 photo).
    line(STEEL_DARK, (89.0, ramp_d - 0.8, 4), (89.0, ramp_d - 0.8, 12), 1)
    quad("#5e4575", (88.0, ramp_d - 0.8, 7.0), (90.0, ramp_d - 0.8, 7.0),
         (90.0, ramp_d - 0.8, 9.5), (88.0, ramp_d - 0.8, 9.5))
    quad(PARKING_WHITE, (88.0, ramp_d - 0.8, 9.5), (90.0, ramp_d - 0.8, 9.5),
         (90.0, ramp_d - 0.8, 12.0), (88.0, ramp_d - 0.8, 12.0))
    cp = pt(91.5, ramp_d + 2.2, 0)
    pygame.draw.polygon(ink, CONE_ORANGE, [(cp.x - 2.0, cp.y), (cp.x + 2.0, cp.y), (cp.x, cp.y - 5.0)])
    pygame.draw.line(ink, PARKING_WHITE, (cp.x - 1.0, cp.y - 2.0), (cp.x + 1.0, cp.y - 2.0), 1)
    flush((nw + along * 97 + out * (ramp_d + 2)).y + 0.8)

    # 4. Bay 7 1F Health Center (衛生保健組) Flat Steel-and-Glass Canopy & Steps
    #    (u=105.5..124.5, d=0..11.2, z=0..18.5).
    hu0, hu1 = 105.5, 124.5
    hd = 11.2
    # Short north side wheelchair ramp sloping up to clinic landing.
    quad(RAMP_TOP, (100, 0.5, 0), (107, 0.5, 2.5), (107, 5.5, 2.5), (100, 5.5, 0))
    line(STEEL, (100, 5.5, 4.5), (107, 5.5, 6.5), 1)
    line(STEEL_DARK, (100, 5.5, 0), (100, 5.5, 4.5), 1)
    # Raised concrete platform + 2 wide steps facing the road.
    quad(STEP_TOP, (hu0 + 2, 0, 2.5), (hu1 - 2, 0, 2.5), (hu1 - 2, hd - 2.0, 2.5), (hu0 + 2, hd - 2.0, 2.5))
    quad(STEP_TOP, (hu0 + 3, hd - 2.0, 1.2), (hu1 - 3, hd - 2.0, 1.2), (hu1 - 3, hd + 0.2, 1.2), (hu0 + 3, hd + 0.2, 1.2))
    line(STEP_RISER, (hu0 + 3, hd + 0.2, 0.4), (hu1 - 3, hd + 0.2, 0.4), 1)
    line(STEP_RISER, (hu1 - 2, 0, 1.5), (hu1 - 2, hd - 2.0, 1.5), 2)

    # Warm orange-brown vertical wooden plaques「國立清華大學 衛生保健組 / 健康中心」
    # beside the clinic doorway & north cheek jamb.
    quad(PLAQUE_WOOD, (hu0 + 2.2, 1.2, 5.5), (hu0 + 6.2, 1.2, 5.5), (hu0 + 6.2, 1.2, 14.0), (hu0 + 2.2, 1.2, 14.0))
    quad(PLAQUE_WOOD, (hu0 + 3.6, 1.2, 5.5), (hu0 + 3.6, 4.2, 5.5), (hu0 + 3.6, 4.2, 13.0), (hu0 + 3.6, 1.2, 13.0))
    line(PLAQUE_DARK, (hu0 + 4.2, 1.3, 6.0), (hu0 + 4.2, 1.3, 13.5), 1)
    # Recessed aluminum-and-glass clinic double doors.
    quad(FRAME, (hu0 + 6.5, 0.8, 2.5), (hu1 - 3.5, 0.8, 2.5), (hu1 - 3.5, 0.8, 14.5), (hu0 + 6.5, 0.8, 14.5))
    quad(GLASS_DARK, (hu0 + 7.2, 1.0, 3.2), (hu1 - 4.3, 1.0, 3.2), (hu1 - 4.3, 1.0, 13.8), (hu0 + 7.2, 1.0, 13.8))

    # Two low washed-stone concrete cheek walls flanking the steps.
    for cw_u0, cw_u1 in ((hu0 + 1.5, hu0 + 3.8), (hu1 - 3.8, hu1 - 1.5)):
        quad(CHEEK_STONE, (cw_u1, 1.0, 0.5), (cw_u1, hd - 1.5, 0.5), (cw_u1, hd - 1.5, 6.5), (cw_u1, 1.0, 6.5))
        quad(CHEEK_LIGHT, (cw_u0, 1.0, 6.5), (cw_u1, 1.0, 6.5), (cw_u1, hd - 1.5, 6.5), (cw_u0, hd - 1.5, 6.5))
        line(CHEEK_DARK, (cw_u1, 1.0, 0.5), (cw_u1, hd - 1.5, 0.5), 1)

    # Four slender dark charcoal-gray steel posts supporting the canopy.
    for post_u in (hu0 + 2.5, hu1 - 2.5):
        for post_d, z0 in ((2.0, 2.5), (hd - 2.2, 6.0)):
            line(STEEL, (post_u, post_d, z0), (post_u, post_d, 17.5), 2)
            line(STEEL_LIGHT, (post_u - 0.5, post_d, z0), (post_u - 0.5, post_d, 17.5), 1)

    # Flat dark steel-and-glass canopy roof (gently tilted up toward the road!).
    z_back, z_front = 16.5, 18.2
    quad(CANOPY_GLASS, (hu0, 0, z_back), (hu1, 0, z_back), (hu1, hd + 0.5, z_front), (hu0, hd + 0.5, z_front))
    line(CANOPY_GLINT, (hu0 + 2, 2.5, z_back + 0.4), (hu1 - 2, 4.5, z_back + 0.7), 1)
    line(CANOPY_GLINT, (hu0 + 2, 7.0, z_front - 0.5), (hu1 - 2, 8.8, z_front - 0.3), 1)
    for p_u in (hu0, hu0 + 5.0, hu0 + 10.0, hu0 + 14.5, hu1):
        line(STEEL, (p_u, 0, z_back), (p_u, hd + 0.6, z_front), 1)
    line(STEEL_DARK, (hu0, hd + 0.6, z_front), (hu1, hd + 0.6, z_front), 2)
    line(STEEL_LIGHT, (hu0, hd + 0.6, z_front + 0.5), (hu1, hd + 0.6, z_front + 0.5), 1)
    line(STEEL_DARK, (hu1, 0, z_back), (hu1, hd + 0.6, z_front), 2)
    flush((nw + along * hu1 + out * hd).y + 0.8)

    # 5. Bays 8-9 Lush Croton/Photinia Shrub Hedge directly south of Bay 7 canopy.
    for hu in range(128, 151, 4):
        rad = rng.uniform(3.2, 4.2)
        hd_off = rng.uniform(3.2, 5.2)
        c = pt(hu, hd_off, 3.8)
        pygame.draw.ellipse(ink, SHRUB_DARK, (round(c.x - rad), round(c.y - rad), round(rad * 2), round(rad * 1.9)))
        pygame.draw.ellipse(ink, SHRUB_MID, (round(c.x - rad * 0.75), round(c.y - rad * 0.9), round(rad * 1.5), round(rad * 1.4)))
        tip = SHRUB_RED if rng.random() < 0.45 else SHRUB_LIGHT
        pygame.draw.ellipse(ink, tip, (round(c.x - rad * 0.4), round(c.y - rad * 0.8), round(rad * 0.8), round(rad * 0.7)))
    flush_by_u(126, 152, 5.0, step=8)

    # 6. SW Corner (Bay 10, u=173.5) small projecting rectangular blade sign.
    bu = length - 1.5
    quad(STEEL_DARK, (bu, 0.5, 13.5), (bu, 5.5, 13.5), (bu, 5.5, 18.0), (bu, 0.5, 18.0))
    quad(BLADE_BG, (bu, 1.2, 14.2), (bu, 4.8, 14.2), (bu, 4.8, 17.3), (bu, 1.2, 17.3))
    line(STEEL, (bu, 1.8, 15.8), (bu, 4.2, 15.8), 1)
    flush(sw.y + 1.8)

    return results


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def health_center_props(shape, rings, mask):
    """Render NTHU Clinic & Counseling Building (醫輔大樓) on its SVG footprint."""
    ring = _canonical(rings)
    if ring is None:
        return []
    nw, sw, se, ne = ring
    origin = pygame.Vector2(shape.bounds.topleft) * ART_SCALE
    occluder = ("building", shape.id)
    props = []

    def emit(image, x, y, foot_y, kind="building-wall"):
        box = image.get_bounding_rect()
        if not box:
            return
        trimmed = image.subsurface(box).copy()
        rect = trimmed.get_rect(topleft=(round(origin.x + x + box.x), round(origin.y + y + box.y)))
        props.append(Prop(trimmed, rect, (origin.y + foot_y) / ART_SCALE, kind, occluder))

    # 1. Ground-level red-brick forecourt paving & 2025 blue accessible parking stall.
    for image, x, y, foot_y in _forecourt_paving(ring, Random(seed_for((shape.id, "paving")))):
        emit(image, x, y, foot_y, "building-wall")

    # 2. South short-end facade (real-life NNE end, 61.5 px wide) fitted to exact
    #    bottom pixels of the SVG mask along sw -> se.
    sx0, sx1 = round(sw.x), round(se.x)
    south_w = max(1, sx1 - sx0)
    south_tex = _paint_south_facade(south_w, Random(seed_for((shape.id, "south"))))

    bottom = mask.copy()
    bottom.erase(mask, (0, -1))
    south_cells = []
    for run in bottom.get_bounding_rects():
        for y in range(run.top, run.bottom):
            for x in range(run.left, run.right):
                if bottom.get_at((x, y)) and y >= sw.y - 6 and x >= sx0:
                    col_i = max(0, min(south_w - 1, x - sx0))
                    south_cells.append((x, min(y + 1, math.ceil(sw.y)), col_i))
    south_cells.sort()

    # Group contiguous South columns into compact depth-sorted strips (width <= 4).
    groups = []
    for cell in south_cells:
        if groups and cell[0] == groups[-1][-1][0] + 1 and abs(cell[1] - groups[-1][-1][1]) <= 2 and len(groups[-1]) < 4:
            groups[-1].append(cell)
        else:
            groups.append([cell])
    for group in groups:
        left = group[0][0]
        top = min(foot for _, foot, _ in group) - HEIGHT
        low = max(foot for _, foot, _ in group)
        strip = pygame.Surface((group[-1][0] - left + 1, low - top), pygame.SRCALPHA)
        for x, foot, col_i in group:
            strip.blit(south_tex, (x - left, foot - HEIGHT - top), (col_i, 0, 1, HEIGHT))
        # Ensure South facade never paints through the raised roof mask.
        visible = pygame.mask.from_surface(strip)
        visible.erase(mask, (-left, -(top + HEIGHT)))
        if visible.count():
            visible.to_surface(strip, setcolor=None, unsetcolor=(0, 0, 0, 0))
            emit(strip, left, top, group[len(group) // 2][1], "building-wall")

    # 3. West long 10-bay front facade (real-life ESE facade) with stepped brick
    #    piers, AC condensers & Bay 7 orange-red medical cross emblem.
    for image, x, y, foot_y in _paint_west_facade_and_relief(ring, mask, Random(seed_for((shape.id, "west")))):
        emit(image, x, y, foot_y, "building-wall")

    # 4. Flat pale-beige waterproof concrete roof strictly covering the SVG mask.
    roof = _paint_roof(mask, ring, Random(seed_for((shape.id, "roof"))))
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height() - y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y + box.y - HEIGHT, y + box.bottom, "building-roof")

    # 5. Continuous silver metal pipe safety railing along all four parapets.
    for image, topleft, foot_y in _paint_parapet_railing(ring):
        emit(image, topleft.x, topleft.y, foot_y, "building-wall")

    # 6. White sloped stairwell/utility shelter on the mid-East (WNW) roof edge.
    pent_img, pent_pos, pent_foot = _paint_penthouse(ring)
    emit(pent_img, pent_pos.x, pent_pos.y, pent_foot, "building-wall")

    # 7. Projecting West forecourt landmarks: SSW sign & cypress, 2025 accessible
    #    ramp & cone, Bay 5 classical gabled portico, Bay 7 flat glass clinic
    #    canopy & wood plaques, Bay 8-9 shrub hedge, SW corner blade sign.
    for image, x, y, foot_y in _projecting_structures(ring, Random(seed_for((shape.id, "front")))):
        emit(image, x, y, foot_y, "building-wall")

    return props
