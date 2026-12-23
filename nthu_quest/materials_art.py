"""國立清華大學材料科技館 (Materials Science and Technology Building, 1985).

Exterior & aerial references:
- Wikimedia Commons: File:NTHU_Materials_Science_&_Technology_Bldg,_Nov_2024.jpg
- Wikimedia Commons: File:NTHU_Materials_Science_&_Technology_Buildings_2022-05-13.jpg
- Wikimedia Commons: File:NTHU_Materials_Science_&_Technology_Buildings_door_2022-05-13.jpg
- Wikimedia Commons: File:國立清華大學材料科技館.jpg
- Esri World Imagery z19 aerial view & campus perimeter views (24.7967°N, 120.9922°E)

Key architectural features rendered in native campus art pixels:
- Two-bar modernist 1985 concrete & off-white tiled engineering complex aligned along an
  East-West axis:
  1. Main 5-storey rear laboratory bar (MAIN_H = 58 px) with continuous horizontal white
     concrete spandrel bands, prominent full-height vertical piers, deeply recessed dark-
     framed laboratory sliding windows, irregular window/split AC condensers, central
     vertical stairwell window core with 1F rear exit canopy, and white exterior vertical
     fume-hood exhaust risers.
  2. Sunlit East short end facing Engineering Building III: broad off-white concrete end
     wall with the cantilevered 4F-5F SE corner block, a vertical stairwell glass strip
     descending to a cantilevered concrete side-door canopy & glass double doors, rainwater
     downpipe, and dark green corrugated metal ground equipment enclosure near the NE end.
  3. Stepped-slightly-lower 5-storey South projecting front wing (FRONT_H = 53 px) joined by
     a central connector neck between two deep shadowed light-well slots; its visible East
     end carries the signature single vertical column of 5 dark-framed square windows near
     the slot edge, a ground AC unit under a small rain hood, and roof corner lightning rods.
  4. Lower 2F-level South entrance canopy zone (CANOPY_H = 20 px) for the cantilevered grey
     ribbed「材 科 系」awning & front steps, naturally tucked behind the 5F front wing.
  5. Stepped-down NW service/utility annex (ANNEX_H = 30 px) with louvered mechanical vents,
     service door, white cylindrical FRP water tank and stainless cylinder tank on its deck.
  6. Authentic satellite-matched tan waterproofed concrete roofs with crisp white parapets:
     large central rectangular elevator/stair penthouse with bright silver-grey ribbed metal
     roof (+15 px), SE bank of arched white laboratory exhaust ducts & tall white cylindrical
     chemical fume scrubber stack (+16 px), east cross-roof white exhaust trunk & blower
     cluster, west galvanized pipe manifold grid, square concrete roof box, and dark brown-
     charcoal corrugated metal west rooftop equipment shed.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


MAIN_FLOORS = 5
MAIN_STOREY = 10
MAIN_PARAPET = 5
MAIN_PLINTH = 3
MAIN_H = MAIN_PARAPET + MAIN_FLOORS * MAIN_STOREY + MAIN_PLINTH  # 58 px: tall 5F lab bar

FRONT_H = 53      # 5F projecting South front wing (5 px lower than rear lab bar)
ANNEX_H = 30      # Stepped-down NW service/utility annex
CANOPY_H = 20     # 2F cantilevered grey ribbed「材 科 系」entrance awning
PENT_RISE = 15    # Central elevator/stair penthouse rise above MAIN_H (73 px total)
SCRUBBER_RISE = 16  # Tall white SE chemical fume scrubber stack above MAIN_H
MAX_H = MAIN_H + max(PENT_RISE, SCRUBBER_RISE) + 10  # 84 px headroom ceiling

# Off-white concrete & small square ceramic tile facade palette from site photos.
WALL_BASE = "#e4e2d9"
WALL_LIGHT = "#f5f3eb"
WALL_JOINT = "#d4d2c9"
WALL_SHADE = "#b9bab2"
WALL_DEEP = "#8f9490"
PLINTH = "#989992"
PLINTH_LIGHT = "#b3b4ac"
PLINTH_DARK = "#6d706c"

# Dark bronze-anodized laboratory/classroom window frames & glazing.
INK = "#29333a"
FRAME_MID = "#414d55"
GLASS_A = "#3c505a"
GLASS_B = "#4c646f"
GLASS_C = "#31424b"
GLASS_GLINT = "#88a7ae"
GLASS_WARM = "#9d9276"
STAIR_GLASS = "#54747d"
STAIR_GLINT = "#a3c2c4"

# Window & split AC condensers (signature visual detail on 材料科技館 facades).
AC_BODY = "#efeee7"
AC_SHADE = "#a4a7a1"
AC_FAN = "#525a5e"

# Giant white exterior laboratory fume-hood exhaust ducts & scrubber stack.
DUCT_LIGHT = "#f5f6f2"
DUCT_MID = "#d6d9d4"
DUCT_SHADE = "#969c99"
DUCT_DARK = "#62696a"

# Ground-level dark green corrugated metal storage shed / equipment cage.
SHED_GREEN = "#5e7564"
SHED_LIGHT = "#839987"
SHED_DARK = "#3d4f43"

# Warm tan/buff-grey waterproofed concrete roofs & crisp off-white parapets (aerial z19).
ROOF_TAN = "#c9bfb0"
ROOF_TAN_LIGHT = "#d6cdc0"
ROOF_TAN_SEAM = "#b7ad9e"
ROOF_TAN_WEATH = "#aba294"
ROOF_SHADOW = "#8a857d"
PARAPET_TOP = "#f0eee6"
PARAPET_MID = "#d8d5cc"
PARAPET_IN = "#9e9c94"

# Central rectangular penthouse with bright silver-grey corrugated metal roof.
PENT_ROOF = "#cdd3d4"
PENT_RIB = "#aeb6b8"
PENT_GLINT = "#e8eded"
PENT_WALL_SUN = "#dedcd3"
PENT_WALL_SHADE = "#babdb9"

# West rooftop dark brown-charcoal corrugated metal equipment shed.
WEST_SHED = "#6d6056"
WEST_SHED_RIB = "#554a42"
WEST_SHED_LIGHT = "#87796d"

# Stepped-down NW annex deck & cylindrical FRP / stainless water tanks.
ANNEX_ROOF = "#c6c4bc"
TANK_LIGHT = "#f2f4f0"
TANK_MID = "#cfd4cf"
TANK_SHADE = "#8c9390"

# 2F cantilevered grey vertically-ribbed entrance canopy.
CANOPY_TOP = "#adb4ba"
CANOPY_RIB = "#8d959c"
CANOPY_LIGHT = "#cdd3d8"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _normalize_ring(rings):
    """Canonicalize the 22-vertex footprint independent of winding or start vertex.

    Returns vertices wound CCW in screen coordinates (signed_area < 0) so every
    camera-facing south-on-screen edge runs left-to-right (+x), starting at
    vertex c[0] = (65.5, 304.0), the East/bottom end of the long North facade.
    Returns None if the footprint has been edited away from the authored trace.
    """
    if len(rings) != 1 or len(rings[0]) != 22:
        return None
    ring = list(rings[0])
    # Ensure CCW in screen coords (y-down -> signed_area < 0) so front edges run +x.
    if sum(a.cross(b) for a, b in zip(ring, ring[1:] + ring[:1])) > 0:
        ring.reverse()
    # Start at the longest edge (369.7 px North facade: (65.5, 304.0) -> (347.5, 65.0)).
    start = max(
        range(len(ring)),
        key=lambda i: ring[i].distance_to(ring[(i + 1) % len(ring)]),
    )
    ring = ring[start:] + ring[:start]

    expected = (
        (0, (65.5, 304.0)),
        (1, (347.5, 65.0)),
        (2, (368.0, 90.5)),
        (3, (389.5, 73.5)),
        (4, (345.5, 18.5)),
        (5, (323.0, 36.0)),
        (8, (273.5, 1.0)),
        (9, (155.5, 99.5)),
        (10, (147.0, 87.5)),
        (12, (171.0, 15.0)),
        (14, (112.0, 49.0)),
        (15, (73.0, 84.0)),
        (17, (29.5, 135.0)),
        (18, (52.5, 167.0)),
        (19, (105.5, 124.0)),
        (20, (116.0, 134.5)),
        (21, (0.5, 234.5)),
    )
    for idx, target in expected:
        if ring[idx].distance_to(target) > 3.8:
            return None
    return ring


def _axes(c):
    """Architectural local axes: along (East->West) and inward (North->South)."""
    along = (c[1] - c[0]).normalize()
    inward = pygame.Vector2(-along.y, along.x)
    if (c[21] - c[0]).dot(inward) < 0:
        inward = -inward
    return along, inward


def _partition_masks(mask, c):
    """Split footprint into 4 mutually exclusive architectural sub-volumes."""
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

    # 1. Projecting 2F South entrance awning + steps zone (v > 152.2, outside the
    #    straight South parapet line connecting c[17]..c[12]).
    canopy_mask = carve([
        uv_pt(144, 152.2),
        uv_pt(144, 172.0),
        uv_pt(205, 172.0),
        uv_pt(205, 152.2),
    ])

    # 2. Stepped-down NW service/utility annex: cut cleanly along c[5]->c[1] and
    #    sweep slightly East of c[1]->c[2] (v < 0) so zero pixels of c[1]->c[2]
    #    leak into the taller 5F Main Bar.
    annex_mask = carve([
        c[1],
        c[2] - along * 6 - inward * 6,
        c[3] + along * 8 - inward * 6,
        c[4] + along * 8 + inward * 8,
        c[5] + inward * 2,
    ])

    # 3. 5F projecting South front wing (clean straight rectangle v >= 111.8).
    front_mask = carve([
        uv_pt(72.0, 111.8),
        uv_pt(274.0, 111.8),
        uv_pt(274.0, 160.0),
        uv_pt(72.0, 160.0),
    ])

    # 4. Main 5F rear laboratory bar + central connector neck.
    main_mask = rem
    return main_mask, front_mask, annex_mask, canopy_mask


def _concrete_wall(surface, rect, tone, rng):
    """Fill a wall area with subtle off-white concrete & small square tile texture."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    base = _tone(WALL_BASE, tone)
    light = _tone(WALL_LIGHT, tone)
    joint = _tone(WALL_JOINT, tone)
    shade = _tone(WALL_SHADE, tone)
    surface.fill(base, rect)
    for y in range(y0 + 2, y0 + h, 3):
        surface.fill(joint, (x0, y, w, 1))
    for x in range(x0 + 3, x0 + w, 5):
        for y in range(y0, y0 + h, 6):
            surface.set_at((x, y), joint)
    for _ in range(max(1, w * h // 22)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((light, shade)), (rx, ry, min(2, x0 + w - rx), 1))


def _parapet_band(surface, w, tone, height=MAIN_PARAPET):
    """Tall clean modernist white parapet fascia & coping at the top of a facade."""
    surface.fill(_tone(WALL_LIGHT, tone), (0, 0, w, 1))
    surface.fill(_tone(WALL_BASE, tone), (0, 1, w, max(1, height - 2)))
    surface.fill(_tone(WALL_SHADE, tone), (0, height - 1, w, 1))


def _plinth_band(surface, w, h, tone, rng, height=MAIN_PLINTH):
    """Washed-concrete base plinth along ground level."""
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
    """Window or split-system AC condenser mounted in a window bay corner."""
    w, h = (3, 2) if small else (4, 3)
    if x < 0 or y < 0 or x + w > surface.get_width() or y + h > surface.get_height():
        return
    surface.fill(_tone(AC_BODY, tone), (x, y, w, h))
    surface.fill(_tone(AC_FAN, tone), (x + 1, y + 1, max(1, w - 2), max(1, h - 1)))
    if y + h < surface.get_height():
        surface.fill(_tone(AC_SHADE, tone), (x, y + h, w, 1))


def _lab_window_pair(surface, x, y, w, h, tone, rng, *, ac=False, grille=False):
    """Dark-framed horizontal paired laboratory sliding window inside a recessed bay."""
    if w < 3 or h < 3:
        return
    frame = _tone(INK, tone)
    # Recessed lintel shadow above the dark frame.
    if y > 0:
        surface.fill(_tone(WALL_DEEP, tone), (x, y - 1, w, 1))
    surface.fill(frame, (x, y, w, h))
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
            if rng.random() < 0.14:
                glass = _tone(GLASS_WARM, tone)
            else:
                glass = _tone(rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone)
            surface.fill(glass, (px, y + 1, pw, inner_h))
            surface.fill(_tone(GLASS_GLINT, tone), (px, y + 1, max(1, pw - 1), 1))
            if grille:
                for gx in range(px + 1, px + pw, 2):
                    surface.fill(_tone("#8a9396", tone), (gx, y + 1, 1, inner_h))
    # Crisp bright concrete sill ledge below the window.
    if y + h < surface.get_height():
        surface.fill(_tone(WALL_LIGHT, tone), (x, y + h, w, 1))
    if ac and w >= 5 and h >= 4:
        ax = x if rng.randrange(2) == 0 else x + w - 3
        _ac_unit(surface, ax, y + h - 2, tone, small=True)


def _exhaust_riser(surface, x, y0, y1, width, tone):
    """White exterior vertical cylindrical/box fume-hood exhaust riser."""
    h = max(0, y1 - y0)
    if h <= 0 or x < 0 or x + width > surface.get_width():
        return
    # Cast shadow beside the riser.
    if x + width < surface.get_width():
        surface.fill(_tone(WALL_DEEP, tone), (x + width, y0, 1, h))
    surface.fill(_tone(DUCT_MID, tone), (x, y0, width, h))
    surface.fill(_tone(DUCT_LIGHT, tone), (x, y0, 1, h))
    if width >= 3:
        surface.fill(_tone(DUCT_SHADE, tone), (x + width - 1, y0, 1, h))
    # Horizontal pipe collar clamps at regular intervals.
    for cy in range(y0 + 3, y1 - 1, 7):
        surface.fill(_tone(DUCT_DARK, tone), (x, cy, width, 1))


def _paint_north_facade(width, tone, rng):
    """Long 5-storey North rear facade (edge 0->1, facing 西院路 & 自強樓)."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, MAIN_H), tone, rng)

    # Continuous horizontal concrete spandrel bands at every floor slab.
    for floor in range(MAIN_FLOORS):
        sy = MAIN_PARAPET + floor * MAIN_STOREY
        wall.fill(_tone(WALL_LIGHT, tone), (0, sy + 7, width, 1))
        wall.fill(_tone(WALL_BASE, tone), (0, sy + 8, width, 1))
        wall.fill(_tone(WALL_SHADE, tone), (0, sy + 9, width, 1))

    # Solid East & West structural anchor piers (matching the corner blocks in photos).
    east_anchor = 13
    west_anchor = width - 14

    # Central stairwell / elevator shaft bay aligned with the central silver penthouse.
    core_l = round(width * 0.41)
    core_r = round(width * 0.54)

    # Paint repeating structural lab bays east and west of the central core.
    for zone_l, zone_r, bays in ((east_anchor, core_l, 6), (core_r, west_anchor, 7)):
        span = zone_r - zone_l
        for i in range(bays):
            bx0 = zone_l + i * span // bays
            bx1 = zone_l + (i + 1) * span // bays
            pier_w = 3
            rec_x = bx0 + pier_w
            rec_w = bx1 - rec_x - 1
            # Full-height projecting structural vertical concrete fin/pier.
            wall.fill(_tone(WALL_LIGHT, tone), (bx0, MAIN_PARAPET, 1, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
            wall.fill(_tone(WALL_BASE, tone), (bx0 + 1, MAIN_PARAPET, pier_w - 1, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
            if rec_w < 4:
                continue
            # Recessed window bay between piers (sunlit left fin casts shadow to its right).
            wall.fill(_tone(WALL_SHADE, tone), (rec_x, MAIN_PARAPET, 1, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
            for floor in range(MAIN_FLOORS):
                wy = MAIN_PARAPET + floor * MAIN_STOREY + 2
                # Crisp continuous white concrete spandrel apron beneath each window row.
                wall.fill(_tone(WALL_LIGHT, tone), (rec_x, wy + 5, rec_w, 1))
                wall.fill(_tone(WALL_BASE, tone), (rec_x, wy + 6, rec_w, 1))
                wall.fill(_tone(WALL_SHADE, tone), (rec_x, wy + 7, rec_w, 1))
                # Subtle cantilevered brow shadow under 4F (floor index 1->2 transition).
                if floor == 2:
                    wall.fill(_tone(WALL_DEEP, tone), (rec_x, wy - 2, rec_w, 1))
                has_ac = floor in (0, 1, 2, 3) and rng.random() < 0.62
                _lab_window_pair(
                    wall,
                    rec_x + 1,
                    wy,
                    rec_w - 1,
                    5,
                    tone,
                    rng,
                    ac=has_ac,
                    grille=(floor == 4),
                )
                # Occasional split AC hung on the concrete apron below the window.
                if floor in (1, 2, 3) and not has_ac and rng.random() < 0.35 and rec_w >= 6:
                    _ac_unit(wall, rec_x + 2, wy + 5, tone, small=True)
        # Closing pier on the right edge of the zone.
        wall.fill(_tone(WALL_LIGHT, tone), (zone_r - 2, MAIN_PARAPET, 1, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
        wall.fill(_tone(WALL_BASE, tone), (zone_r - 1, MAIN_PARAPET, 2, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))

    # Central stairwell core: taller crisp vertical frame, offset landing windows & 1F exit.
    wall.fill(_tone(WALL_BASE, tone), (core_l, MAIN_PARAPET, core_r - core_l, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
    wall.fill(_tone(WALL_LIGHT, tone), (core_l, MAIN_PARAPET, 2, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
    wall.fill(_tone(WALL_SHADE, tone), (core_r - 2, MAIN_PARAPET, 2, MAIN_H - MAIN_PARAPET - MAIN_PLINTH))
    # Two vertical stairwell window columns offset half-storey between floors.
    core_w = core_r - core_l
    sw_l = core_l + 4
    sw_w = max(4, core_w // 2 - 5)
    for col_x in (sw_l, core_l + core_w // 2 + 1):
        for landing_y in (8, 18, 28, 38):
            wall.fill(_tone(INK, tone), (col_x, landing_y, sw_w, 6))
            wall.fill(_tone(STAIR_GLASS, tone), (col_x + 1, landing_y + 1, max(1, sw_w - 2), 4))
            wall.fill(_tone(STAIR_GLINT, tone), (col_x + 1, landing_y + 1, max(1, sw_w - 2), 1))
            wall.fill(_tone(FRAME_MID, tone), (col_x + 1, landing_y + 3, max(1, sw_w - 2), 1))
    # 1F rear service entrance under flat cantilevered concrete canopy.
    can_y = MAIN_H - MAIN_PLINTH - 11
    wall.fill(_tone(WALL_LIGHT, tone), (core_l + 2, can_y, core_w - 4, 1))
    wall.fill(_tone(WALL_BASE, tone), (core_l + 2, can_y + 1, core_w - 4, 1))
    wall.fill(_tone(WALL_DEEP, tone), (core_l + 2, can_y + 2, core_w - 4, 1))
    door_x = core_l + 4
    door_w = max(6, core_w - 8)
    wall.fill(_tone(INK, tone), (door_x, can_y + 3, door_w, 8))
    wall.fill(_tone("#3d5963", tone), (door_x + 1, can_y + 4, door_w - 2, 6))
    wall.fill(_tone(INK, tone), (door_x + door_w // 2, can_y + 3, 1, 8))
    wall.fill(_tone(STAIR_GLINT, tone), (door_x + 1, can_y + 4, door_w - 2, 1))

    # Solid East & West corner anchor blocks: small stair/utility windows & square vents.
    for ax in (3, west_anchor + 4):
        for floor in (0, 1, 2):
            wy = MAIN_PARAPET + floor * MAIN_STOREY + 2
            wall.fill(_tone(INK, tone), (ax, wy, 5, 5))
            wall.fill(_tone(GLASS_A, tone), (ax + 1, wy + 1, 3, 3))
            wall.fill(_tone(GLASS_GLINT, tone), (ax + 1, wy + 1, 2, 1))
        for vy in (MAIN_H - 18, MAIN_H - 10):
            wall.fill(_tone(INK, tone), (ax + 1, vy, 2, 2))
            wall.fill(_tone(INK, tone), (ax + 5, vy, 2, 2))

    # White exterior vertical fume-hood exhaust risers climbing to the roof parapet.
    # Concentrated on the west lab wing & east-of-center bay (matching Street View & aerial).
    for rx, r_bottom, rw in (
        (round(width * 0.24), MAIN_H - 12, 3),
        (round(width * 0.26), MAIN_H - 22, 2),
        (round(width * 0.67), MAIN_H - 14, 3),
        (round(width * 0.69), MAIN_H - 10, 2),
        (round(width * 0.80), MAIN_H - 16, 3),
        (round(width * 0.83), MAIN_H - 24, 2),
    ):
        _exhaust_riser(wall, rx, 1, r_bottom, rw, tone)

    # Secondary small ground-level exit canopy & AC condensers along the East-half plinth.
    sec_x = round(width * 0.16)
    wall.fill(_tone(WALL_LIGHT, tone), (sec_x, MAIN_H - 13, 11, 2))
    wall.fill(_tone(WALL_DEEP, tone), (sec_x, MAIN_H - 11, 11, 1))
    wall.fill(_tone(INK, tone), (sec_x + 2, MAIN_H - 10, 7, 7))
    wall.fill(_tone(GLASS_B, tone), (sec_x + 3, MAIN_H - 9, 5, 5))
    for gx in (east_anchor + 6, round(width * 0.31), round(width * 0.61), round(width * 0.74), west_anchor - 8):
        _ac_unit(wall, gx, MAIN_H - MAIN_PLINTH - 3, tone)

    _parapet_band(wall, width, tone)
    _plinth_band(wall, width, MAIN_H, tone, rng)
    # Crisp vertical shadow at East corner (left) & West annex junction (right).
    wall.fill(_tone(WALL_LIGHT, tone), (0, 0, 1, MAIN_H))
    wall.fill(_tone(WALL_DEEP, tone), (width - 1, 0, 1, MAIN_H))
    return wall


def _paint_east_end(width, tone, rng):
    """Sunlit East short end of Main 5F Bar (edge 21->0, facing 工程三館)."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, MAIN_H), tone, rng)

    # Subtle horizontal floor-slab construction reveals across the broad white concrete wall.
    for floor in range(1, MAIN_FLOORS):
        sy = MAIN_PARAPET + floor * MAIN_STOREY
        wall.fill(_tone(WALL_JOINT, tone), (0, sy, width, 1))

    # Left (South) corner block (x = 0..14): subtle cantilevered 4F-5F SE corner matching ref_0.jpg!
    se_w = min(14, width // 4)
    canti_y = MAIN_PARAPET + 2 * MAIN_STOREY  # Transition under 4F
    # Gently recessed lower 1F-3F white concrete beneath the crisp 4F overhang shadow.
    _concrete_wall(wall, (0, canti_y + 2, se_w, MAIN_H - canti_y - 2 - MAIN_PLINTH), tone * 0.94, rng)
    wall.fill(_tone(WALL_DEEP, tone), (0, canti_y, se_w, 2))
    wall.fill(_tone(WALL_LIGHT, tone), (0, MAIN_PARAPET, 2, canti_y - MAIN_PARAPET))
    wall.fill(_tone(WALL_SHADE, tone), (se_w, MAIN_PARAPET, 1, canti_y - MAIN_PARAPET))
    # Tiny dark square ventilation holes on the SE concrete end (visible in ref_0.jpg).
    for vx in (4, 9):
        wall.fill(_tone(INK, tone), (vx, canti_y + 5, 2, 2))
    _ac_unit(wall, 5, MAIN_H - 12, tone)

    # South-of-center vertical stairwell glass strip descending to cantilevered side exit door.
    st_x = max(se_w + 3, round(width * 0.28))
    st_w = max(8, round(width * 0.17))
    # Recessed stairwell surround.
    wall.fill(_tone(WALL_SHADE, tone), (st_x - 1, MAIN_PARAPET + 2, st_w + 2, MAIN_H - MAIN_PARAPET - 15))
    wall.fill(_tone(INK, tone), (st_x, MAIN_PARAPET + 3, st_w, MAIN_H - MAIN_PARAPET - 16))
    for tier_y in range(MAIN_PARAPET + 4, MAIN_H - 16, 8):
        wall.fill(_tone(STAIR_GLASS, tone), (st_x + 1, tier_y, st_w - 2, 6))
        wall.fill(_tone(STAIR_GLINT, tone), (st_x + 1, tier_y, st_w - 2, 1))
        wall.fill(_tone(WALL_BASE, tone), (st_x, tier_y + 6, st_w, 2))
    # Vertical center aluminum mullion down the stairwell glass.
    wall.fill(_tone(INK, tone), (st_x + st_w // 2, MAIN_PARAPET + 3, 1, MAIN_H - MAIN_PARAPET - 16))

    # Flat cantilevered concrete door canopy & recessed glass double side doors at 1F.
    can_y = MAIN_H - MAIN_PLINTH - 12
    wall.fill(_tone(WALL_LIGHT, tone), (st_x - 3, can_y, st_w + 6, 1))
    wall.fill(_tone(WALL_BASE, tone), (st_x - 3, can_y + 1, st_w + 6, 2))
    wall.fill(_tone(WALL_DEEP, tone), (st_x - 3, can_y + 3, st_w + 6, 1))
    wall.fill(_tone(INK, tone), (st_x - 1, can_y + 4, st_w + 2, 8))
    wall.fill(_tone("#3d5a63", tone), (st_x, can_y + 5, st_w, 6))
    wall.fill(_tone(STAIR_GLINT, tone), (st_x, can_y + 5, st_w, 1))
    wall.fill(_tone(INK, tone), (st_x + st_w // 2, can_y + 4, 1, 8))

    # Broad blank north-half concrete wall with crisp vertical downpipe & high small vents.
    pipe_x = min(width - 8, st_x + st_w + 8)
    _exhaust_riser(wall, pipe_x, MAIN_PARAPET, MAIN_H - MAIN_PLINTH, 2, tone)
    for floor in (0, 1):
        vy = MAIN_PARAPET + floor * MAIN_STOREY + 4
        if pipe_x + 6 < width - 5:
            wall.fill(_tone(INK, tone), (pipe_x + 5, vy, 4, 3))
            wall.fill(_tone(FRAME_MID, tone), (pipe_x + 6, vy + 1, 2, 1))

    # Dark green corrugated metal equipment enclosure & AC units near the NE base corner.
    shed_x = min(width - 14, pipe_x + 4)
    shed_w = max(8, width - shed_x - 2)
    shed_y = MAIN_H - MAIN_PLINTH - 9
    wall.fill(_tone(SHED_LIGHT, tone), (shed_x, shed_y, shed_w, 1))
    wall.fill(_tone(SHED_GREEN, tone), (shed_x, shed_y + 1, shed_w, 8))
    for sx in range(shed_x + 1, shed_x + shed_w, 2):
        wall.fill(_tone(SHED_DARK, tone), (sx, shed_y + 1, 1, 8))
    _ac_unit(wall, max(st_x + st_w + 2, shed_x - 5), MAIN_H - MAIN_PLINTH - 3, tone)

    _parapet_band(wall, width, tone)
    _plinth_band(wall, width, MAIN_H, tone, rng)
    # Bright sunlit arris on the SE corner (left) & crisp dark edge at NE corner (right).
    wall.fill(_tone(WALL_LIGHT, tone), (0, 0, 2, MAIN_H))
    wall.fill(_tone(WALL_SHADE, tone), (width - 1, 0, 1, MAIN_H))
    return wall


def _paint_front_east_end(width, tone, rng):
    """Sunlit East end of 5F Front Wing (edge 17->18), directly matching ref_0.jpg!

    Broad blank warm-white concrete on the South two-thirds + exactly 5 vertically
    stacked dark-framed square windows near the North/slot third + small ground AC hood.
    """
    wall = pygame.Surface((width, FRONT_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, FRONT_H), tone, rng)

    # Five vertically stacked dark square windows in the North-third (ref_0.jpg).
    win_w = min(5, max(4, width // 4))
    win_x = max(2, round(width * 0.54))
    # 5F down to 1F vertical rhythm matching ref_0.jpg exactly.
    for wy in (6, 15, 24, 33, 42):
        wall.fill(_tone(WALL_SHADE, tone), (win_x - 1, wy - 1, win_w + 1, 6))
        wall.fill(_tone(INK, tone), (win_x, wy, win_w, 5))
        wall.fill(_tone(rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone), (win_x + 1, wy + 1, win_w - 2, 3))
        wall.fill(_tone(GLASS_GLINT, tone), (win_x + 1, wy + 1, max(1, win_w - 3), 1))
        wall.fill(_tone(WALL_LIGHT, tone), (win_x, wy + 5, win_w, 1))

    # Ground-level AC condenser under a tiny pitched rain hood near the slot corner (ref_0.jpg).
    if width >= 12:
        ax = max(2, win_x - 5)
        wall.fill(_tone(SHED_LIGHT, tone), (ax - 1, FRONT_H - 7, 5, 1))
        _ac_unit(wall, ax, FRONT_H - 6, tone, small=True)

    _parapet_band(wall, width, tone, height=4)
    _plinth_band(wall, width, FRONT_H, tone, rng, height=3)
    # Bright sunlit front corner arris on left.
    wall.fill(_tone(WALL_LIGHT, tone), (0, 0, 2, FRONT_H))
    wall.fill(_tone(WALL_SHADE, tone), (width - 1, 0, 1, FRONT_H))
    return wall


def _paint_slot_wall(width, height, tone, rng):
    """Deeply shaded inner courtyard/slot wall between Front Wing and Main Bar."""
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, height), tone, rng)
    bays = max(1, round(width / 12))
    for i in range(bays):
        x0 = i * width // bays
        x1 = (i + 1) * width // bays
        wall.fill(_tone(WALL_LIGHT, tone), (x0, 4, 1, height - 7))
        ww = x1 - x0 - 4
        if ww >= 4:
            for floor in range(5):
                wy = 6 + floor * 9
                if wy + 5 < height - 3:
                    _lab_window_pair(wall, x0 + 2, wy, ww, 4, tone, rng, ac=(floor in (1, 2) and i % 2 == 0))
    _parapet_band(wall, width, tone, height=4)
    _plinth_band(wall, width, height, tone, rng, height=3)
    return wall


def _paint_annex_east(width, tone, rng):
    """Sunlit East face of stepped-down NW service annex (edge 1->2)."""
    wall = pygame.Surface((width, ANNEX_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, ANNEX_H), tone, rng)
    # Two tiers of dark louvered mechanical vents + white vertical exhaust pipe.
    if width >= 10:
        for vy in (7, 16):
            wall.fill(_tone(INK, tone), (3, vy, width - 9, 5))
            for ly in range(vy + 1, vy + 5, 2):
                wall.fill(_tone("#7b8589", tone), (4, ly, width - 11, 1))
        _exhaust_riser(wall, width - 5, 2, ANNEX_H - 3, 2, tone)
    _parapet_band(wall, width, tone, height=3)
    _plinth_band(wall, width, ANNEX_H, tone, rng, height=3)
    wall.fill(_tone(WALL_LIGHT, tone), (0, 0, 1, ANNEX_H))
    return wall


def _paint_annex_north(width, tone, rng):
    """Shaded North end of stepped-down NW service annex (edge 2->3)."""
    wall = pygame.Surface((width, ANNEX_H), pygame.SRCALPHA)
    _concrete_wall(wall, (0, 0, width, ANNEX_H), tone, rng)
    # Upper utility window + ground-level louvered metal service door.
    if width >= 10:
        _lab_window_pair(wall, 3, 6, width - 6, 5, tone, rng)
        wall.fill(_tone(INK, tone), (4, 15, width - 8, ANNEX_H - 18))
        for ly in range(16, ANNEX_H - 4, 2):
            wall.fill(_tone("#6e7a7e", tone), (5, ly, width - 10, 1))
    _parapet_band(wall, width, tone, height=3)
    _plinth_band(wall, width, ANNEX_H, tone, rng, height=3)
    wall.fill(_tone(WALL_LIGHT, tone), (0, 0, 1, ANNEX_H))
    return wall


def _paint_canopy_side(width, tone):
    """East profile of the 2F cantilevered grey ribbed「材 科 系」entrance awning & cheek wall."""
    wall = pygame.Surface((width, CANOPY_H), pygame.SRCALPHA)
    wall.fill(_tone(WALL_BASE, tone))
    wall.fill(_tone(CANOPY_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(CANOPY_TOP, tone), (0, 1, width, 4))
    for x in range(1, width, 2):
        wall.fill(_tone(CANOPY_RIB, tone), (x, 1, 1, 4))
    wall.fill(_tone(INK, tone), (0, 5, width, 7))
    wall.fill(_tone(WALL_LIGHT, tone), (0, 12, width, 2))
    wall.fill(_tone(WALL_SHADE, tone), (0, 14, width, CANOPY_H - 14))
    return wall


def _emit_subvolume_walls(sub_mask, height, edge_fn, emit_fn, *, slice_w=3):
    """Emit crisp column-sheared facade strips standing directly on sub_mask's bottom pixels."""
    w, h = sub_mask.get_size()
    # Extract every bottom-boundary pixel of sub_mask so there are never 1-px gaps.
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
                 rib_col=None, rib_along_v=False, ridge_glint=None, louver=False):
    """Draw a crisp 3D extruded rooftop penthouse / mechanical box in local (u, v, z)."""
    # Cast shadow falling right / down-right (+u, -v), harmonized with sunlight from left/SW.
    sh_u = max(4, min(9, rise // 2 + 2))
    sh_v = max(4, min(9, rise // 2 + 2))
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
        for z_off in (3, 5):
            pygame.draw.line(surface, INK, pt_fn(u0 + 4, v0, z_off), pt_fn(u1 - 4, v0, z_off), 1)
    # Crisp base dark line & corner arris.
    pygame.draw.line(surface, DUCT_DARK, pt_fn(u0, v0, 0), pt_fn(u1, v0, 0), 1)
    pygame.draw.line(surface, DUCT_DARK, pt_fn(u0, v0, 0), pt_fn(u0, v1, 0), 1)
    pygame.draw.line(surface, PARAPET_TOP, pt_fn(u0, v0, 0), pt_fn(u0, v0, rise), 1)

    # Top roof plane.
    top_poly = [pt_fn(u0, v0, rise), pt_fn(u1, v0, rise), pt_fn(u1, v1, rise), pt_fn(u0, v1, rise)]
    pygame.draw.polygon(surface, top_col, top_poly)
    if rib_col is not None:
        if rib_along_v:
            step = 4
            for u in range(round(u0) + 3, round(u1) - 1, step):
                pygame.draw.line(surface, rib_col, pt_fn(u, v0 + 1, rise), pt_fn(u, v1 - 1, rise), 1)
        else:
            step = 4
            for v in range(round(v0) + 3, round(v1) - 1, step):
                pygame.draw.line(surface, rib_col, pt_fn(u0 + 1, v, rise), pt_fn(u1 - 1, v, rise), 1)
    if ridge_glint is not None:
        gu0, gu1 = ridge_glint
        pygame.draw.polygon(surface, PENT_GLINT, [
            pt_fn(gu0, v0 + 2, rise),
            pt_fn(gu1, v0 + 2, rise),
            pt_fn(gu1, v1 - 2, rise),
            pt_fn(gu0, v1 - 2, rise),
        ])
    # Sunlit top rim coping.
    pygame.draw.lines(surface, PARAPET_TOP, True, top_poly, 1)


def _draw_cylinder_3d(surface, pt_fn, u, v, radius, rise, *, light_col, mid_col, shade_col):
    """Draw a vertical cylindrical stack or FRP water tank in 3/4 oblique view."""
    bx, by = pt_fn(u, v, 0)
    tx, ty = pt_fn(u, v, rise)
    # Shadow cast right / down-right onto the roof deck.
    pygame.draw.ellipse(surface, ROOF_SHADOW, (bx - radius + 2, by - radius // 2 + 1, radius * 2 + 5, radius + 3))
    # Cylinder body: shaded right half, sunlit left half.
    pygame.draw.rect(surface, mid_col, (tx - radius, ty, radius * 2, rise))
    pygame.draw.rect(surface, light_col, (tx - radius, ty, max(1, radius - 1), rise))
    pygame.draw.rect(surface, shade_col, (tx + 1, ty, max(1, radius - 1), rise))
    # Base & cap ellipses.
    pygame.draw.ellipse(surface, shade_col, (bx - radius, by - max(2, radius // 2), radius * 2, max(4, radius)))
    pygame.draw.ellipse(surface, light_col, (tx - radius, ty - max(2, radius // 2), radius * 2, max(4, radius)))
    pygame.draw.ellipse(surface, DUCT_SHADE, (tx - radius, ty - max(2, radius // 2), radius * 2, max(4, radius)), 1)


def _paint_main_roof(main_mask, c, rng):
    """Main 5F tan waterproofed roof + central silver penthouse + exhaust ducts & scrubber."""
    w, h = main_mask.get_size()
    pad = max(PENT_RISE, SCRUBBER_RISE) + 8
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    def pt(u, v, z=0):
        p = origin_p + along * u + inward * v
        return round(p.x), round(p.y - z) + pad

    # Base warm tan waterproofed concrete deck (clipped strictly to main_mask).
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_TAN)
    # Transverse & longitudinal waterproofing expansion seams aligned to building axes.
    for u in range(12, 370, 16):
        p0 = origin_p + along * u
        p1 = p0 + inward * 116
        pygame.draw.line(deck, ROOF_TAN_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for v in range(18, 108, 22):
        p0 = origin_p + inward * v
        p1 = p0 + along * 372
        pygame.draw.line(deck, ROOF_TAN_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    # Subtle concrete weathering speckle inside the deck.
    for _ in range(main_mask.count() // 28):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if main_mask.get_at((rx, ry)):
            deck.fill(rng.choice((ROOF_TAN_LIGHT, ROOF_TAN_WEATH)), (rx, ry, rng.randint(1, 3), 1))

    # Rainwater drains along the North inner parapet gutter.
    for u in (58, 128, 232, 312):
        p = origin_p + along * u + inward * 9
        pygame.draw.ellipse(deck, ROOF_TAN_WEATH, (round(p.x) - 5, round(p.y) - 3, 10, 6))
        deck.fill(DUCT_DARK, (round(p.x) - 1, round(p.y) - 1, 2, 2))

    deck.blit(
        main_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, main_mask, pad)

    # --- Paint rooftop fixtures strictly back-to-front (descending v, ascending u) ---
    # 1. Connector neck stairwell parapet curb (u = 152..198, v = 91..109).
    _draw_box_3d(
        roof, pt, 154, 92, 196, 108, 4,
        top_col=ROOF_TAN_LIGHT, sun_col=WALL_BASE, shade_col=WALL_SHADE,
    )

    # 2. SE bank of arched white laboratory fume-hood exhaust ducts along edge 20->21 (ref_0.jpg!).
    # Steel rack + long horizontal header pipe running along v = 84..91, u = 22..140.
    pygame.draw.line(roof, ROOF_SHADOW, pt(22, 81, 0), pt(142, 81, 0), 5)
    pygame.draw.line(roof, DUCT_SHADE, pt(22, 85, 2), pt(140, 85, 2), 4)
    pygame.draw.line(roof, DUCT_MID, pt(22, 85, 4), pt(140, 85, 4), 3)
    pygame.draw.line(roof, DUCT_LIGHT, pt(22, 85, 5), pt(140, 85, 5), 2)
    # Individual thick white curved vertical elbow ducts arching cleanly over the south parapet!
    for du in (28, 40, 56, 66, 80, 90, 106, 118, 132):
        pygame.draw.line(roof, DUCT_DARK, pt(du + 1, 93, 0), pt(du + 1, 93, 6), 3)
        pygame.draw.line(roof, DUCT_MID, pt(du, 93, 1), pt(du, 93, 6), 3)
        pygame.draw.line(roof, DUCT_LIGHT, pt(du - 1, 93, 1), pt(du - 1, 93, 6), 1)
        pygame.draw.line(roof, DUCT_SHADE, pt(du, 93, 5), pt(du, 84, 4), 3)
        pygame.draw.line(roof, DUCT_LIGHT, pt(du, 93, 7), pt(du, 84, 6), 2)

    # 3. East cross-roof white exhaust trunk duct (visible in sat3_rot_220.png bottom-left!).
    pygame.draw.line(roof, ROOF_SHADOW, pt(29, 14, 0), pt(29, 82, 0), 4)
    pygame.draw.line(roof, DUCT_SHADE, pt(25, 14, 2), pt(25, 84, 2), 3)
    pygame.draw.line(roof, DUCT_LIGHT, pt(25, 14, 4), pt(25, 84, 4), 2)

    # 4. Iconic tall white cylindrical chemical fume scrubber stack at SE roof (ref_0.jpg!).
    _draw_cylinder_3d(
        roof, pt, 42, 79, 4, SCRUBBER_RISE,
        light_col=DUCT_LIGHT, mid_col=DUCT_MID, shade_col=DUCT_SHADE,
    )
    # Conical exhaust cap on top of the scrubber stack.
    sx, sy = pt(42, 79, SCRUBBER_RISE)
    pygame.draw.polygon(roof, DUCT_LIGHT, [(sx - 4, sy), (sx, sy - 5), (sx + 4, sy)])
    pygame.draw.line(roof, DUCT_DARK, (sx + 1, sy - 4), (sx + 4, sy), 1)
    # NE corner cluster of white exhaust blowers / fans (u = 42..68, v = 12..32).
    for bu, bv in ((44, 18), (58, 16), (50, 28)):
        _draw_box_3d(
            roof, pt, bu, bv, bu + 9, bv + 8, 5,
            top_col=DUCT_LIGHT, sun_col=DUCT_MID, shade_col=DUCT_SHADE,
        )

    # 5. West-half galvanized exhaust pipe manifold grid (visible in sat3_crop_north_up.png!).
    for hv in (56, 84):
        pygame.draw.line(roof, ROOF_SHADOW, pt(208, hv - 2, 0), pt(316, hv - 2, 0), 3)
        pygame.draw.line(roof, DUCT_MID, pt(208, hv, 2), pt(316, hv, 2), 2)
        pygame.draw.line(roof, DUCT_LIGHT, pt(208, hv, 3), pt(316, hv, 3), 1)
    for tu in (224, 248, 274, 298, 314):
        pygame.draw.line(roof, DUCT_MID, pt(tu, 46, 2), pt(tu, 88, 2), 2)
        pygame.draw.line(roof, DUCT_LIGHT, pt(tu, 46, 3), pt(tu, 88, 3), 1)

    # 6. Far-west dark brown-charcoal corrugated metal rooftop shed (sat3_crop_north_up.png!).
    _draw_box_3d(
        roof, pt, 320, 26, 356, 66, 8,
        top_col=WEST_SHED, sun_col=WEST_SHED_LIGHT, shade_col=WEST_SHED_RIB,
        rib_col=WEST_SHED_RIB, rib_along_v=False,
    )

    # 7. West-center square concrete rooftop mechanical box (sat3_crop_north_up.png!).
    _draw_box_3d(
        roof, pt, 270, 22, 298, 44, 9,
        top_col=ROOF_TAN_LIGHT, sun_col=PENT_WALL_SUN, shade_col=PENT_WALL_SHADE,
        louver=True,
    )

    # 8. HERO ROOFTOP FEATURE: Large central elevator/stair penthouse with bright silver-grey
    # corrugated metal roof (most unmistakable landmark in satellite & 3D aerial view!).
    _draw_box_3d(
        roof, pt, 148, 20, 205, 88, PENT_RISE,
        top_col=PENT_ROOF, sun_col=PENT_WALL_SUN, shade_col=PENT_WALL_SHADE,
        rib_col=PENT_RIB, rib_along_v=True, ridge_glint=(186, 195), louver=True,
    )

    # 9. Small rooftop condenser / exhaust vent units along the North parapet walkway.
    for au in (94, 118, 236, 308):
        _draw_box_3d(
            roof, pt, au, 8, au + 10, 15, 4,
            top_col=DUCT_MID, sun_col=DUCT_LIGHT, shade_col=DUCT_SHADE,
        )

    return roof, pad


def _paint_front_roof(front_mask, c, rng):
    """Clean, uncluttered 5F Front Wing tan waterproofed concrete roof + lightning rods."""
    w, h = front_mask.get_size()
    pad = 12  # Headroom for lightning rods at front corners.
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    def pt(u, v, z=0):
        p = origin_p + along * u + inward * v
        return round(p.x), round(p.y - z) + pad

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_TAN)
    for u in range(86, 266, 18):
        p0 = origin_p + along * u + inward * 112
        p1 = origin_p + along * u + inward * 154
        pygame.draw.line(deck, ROOF_TAN_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for _ in range(front_mask.count() // 30):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if front_mask.get_at((rx, ry)):
            deck.fill(rng.choice((ROOF_TAN_LIGHT, ROOF_TAN_WEATH)), (rx, ry, rng.randint(1, 3), 1))

    # Cast shadow along the inner (North) edge of the Front Wing from the taller Main Bar.
    sh_poly = [
        origin_p + along * 78 + inward * 111,
        origin_p + along * 268 + inward * 111,
        origin_p + along * 268 + inward * 121,
        origin_p + along * 78 + inward * 121,
    ]
    pygame.draw.polygon(deck, ROOF_SHADOW, [(round(p.x), round(p.y)) for p in sh_poly])

    deck.blit(
        front_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, front_mask, pad)

    # Two thin dark vertical lightning rods at the Front Wing corners (visible in ref_0.jpg!).
    for lu in (84, 262):
        bx, by = pt(lu, 148, 0)
        pygame.draw.line(roof, DUCT_DARK, (bx, by), (bx, by - 9), 1)
        roof.set_at((bx, by - 9), PARAPET_TOP)

    return roof, pad


def _paint_annex_roof(annex_mask, c, rng):
    """Stepped-down NW service annex concrete terrace + cylindrical FRP & stainless water tanks."""
    w, h = annex_mask.get_size()
    pad = 12
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]

    def pt(u, v, z=0):
        p = origin_p + along * u + inward * v
        return round(p.x), round(p.y - z) + pad

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ANNEX_ROOF)
    for v in range(-28, 36, 12):
        p0 = origin_p + along * 368 + inward * v
        p1 = origin_p + along * 400 + inward * v
        pygame.draw.line(deck, ROOF_TAN_SEAM, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    for _ in range(annex_mask.count() // 24):
        rx, ry = rng.randrange(w), rng.randrange(h)
        if annex_mask.get_at((rx, ry)):
            deck.fill(rng.choice((ROOF_TAN_LIGHT, ROOF_TAN_WEATH)), (rx, ry, 2, 1))
    # Deep shadow cast along u = 370..379 by the towering 5F Main Bar rising +28 px beside it.
    sh_poly = [
        origin_p + along * 368 - inward * 35,
        origin_p + along * 378 - inward * 35,
        origin_p + along * 378 + inward * 39,
        origin_p + along * 368 + inward * 39,
    ]
    pygame.draw.polygon(deck, ROOF_SHADOW, [(round(p.x), round(p.y)) for p in sh_poly])

    deck.blit(
        annex_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, annex_mask, pad)

    # White cylindrical FRP water tank + stainless steel cylinder tank + AC unit on NW terrace.
    _draw_box_3d(
        roof, pt, 378, 16, 391, 28, 5,
        top_col=DUCT_MID, sun_col=DUCT_LIGHT, shade_col=DUCT_SHADE,
    )
    _draw_cylinder_3d(
        roof, pt, 384, 3, 4, 6,
        light_col=PENT_GLINT, mid_col=PENT_ROOF, shade_col=DUCT_SHADE,
    )
    _draw_cylinder_3d(
        roof, pt, 382, -16, 6, 8,
        light_col=TANK_LIGHT, mid_col=TANK_MID, shade_col=TANK_SHADE,
    )
    return roof, pad


def _paint_canopy_roof(canopy_mask, c):
    """2F cantilevered grey vertically-ribbed entrance awning roof (behind 5F Front Wing)."""
    w, h = canopy_mask.get_size()
    pad = 2
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)
    along, inward = _axes(c)
    origin_p = c[0]
    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(CANOPY_TOP)
    for u in range(146, 202, 4):
        p0 = origin_p + along * u + inward * 148
        p1 = origin_p + along * u + inward * 166
        pygame.draw.line(deck, CANOPY_RIB, (round(p0.x), round(p0.y)), (round(p1.x), round(p1.y)), 1)
    deck.blit(
        canopy_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))
    _draw_parapet_rim(roof, canopy_mask, pad, top_col=CANOPY_LIGHT, mid_col=CANOPY_TOP, in_col=CANOPY_RIB)
    return roof, pad


def _emit_roof_strips(roof_surf, pad, wall_height, depth, width, emit_fn, *, step=3):
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + pad
        sy1 = y_end + pad
        if sy1 > sy0:
            strip = roof_surf.subsurface((0, sy0, width, sy1 - sy0))
            emit_fn(strip, 0, sy0 - pad - wall_height, y_end, "building-roof")


def materials_props(shape, rings, mask):
    """Render NTHU Materials Science & Technology Building (清大材料科技館)."""
    c = _normalize_ring(rings)
    if c is None:
        return []
    width, depth = mask.get_size()
    if not (388 <= width <= 396 and 302 <= depth <= 310):
        return []

    rng = Random(seed_for(shape.id))
    main_mask, front_mask, annex_mask, canopy_mask = _partition_masks(mask, c)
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

    # Directional face tones harmonized with neighboring 台達館 (light from West/Top-Left):
    # Down-left (East-facing) walls are sunlit warm white; down-right (North-facing) are gently shaded.
    SUN = 1.00
    SHADE = 0.90
    SLOT_SHADE = 0.84

    # --- 1. Main 5-Storey Rear Laboratory Bar + Connector Neck ---
    east_x0 = round(c[21].x)
    corner_x = round(c[0].x)
    north_x1 = round(c[1].x)
    neck_x0 = round(c[19].x)
    neck_x1 = round(c[20].x)

    east_tex = _paint_east_end(max(12, corner_x - east_x0 + 2), SUN, rng)
    north_tex = _paint_north_facade(max(40, north_x1 - corner_x + 2), SHADE, rng)
    neck_tex = _paint_slot_wall(max(8, neck_x1 - neck_x0 + 4), MAIN_H, SUN * 0.94, rng)

    def main_edge(x, foot):
        # Upper connector neck East wall inside the East light-well slot (edge 19->20).
        if neck_x0 - 2 <= x <= neck_x1 + 2 and foot < 160:
            return ("neck-east", neck_tex, x - neck_x0)
        if x <= corner_x:
            return ("main-east", east_tex, x - east_x0)
        return ("main-north", north_tex, x - corner_x)

    _emit_subvolume_walls(main_mask, MAIN_H, main_edge, emit, slice_w=3)
    main_roof, main_pad = _paint_main_roof(main_mask, c, rng)
    _emit_roof_strips(main_roof, main_pad, MAIN_H, depth, width, emit)

    # --- 2. 5-Storey Projecting South Front Wing ---
    f_east_x0 = round(c[17].x)
    f_corner_x = round(c[18].x)
    f_slot_e_x1 = round(c[19].x)
    f_slot_w_x0 = round(c[10].x)
    f_slot_w_x1 = round(c[11].x)

    front_east_tex = _paint_front_east_end(max(10, f_corner_x - f_east_x0 + 2), SUN, rng)
    front_slot_e_tex = _paint_slot_wall(max(12, f_slot_e_x1 - f_corner_x + 2), FRONT_H, SLOT_SHADE, rng)
    front_slot_w_tex = _paint_slot_wall(max(12, f_slot_w_x1 - f_slot_w_x0 + 2), FRONT_H, SLOT_SHADE, rng)

    def front_edge(x, foot):
        del foot
        if x <= f_corner_x:
            return ("front-east", front_east_tex, x - f_east_x0)
        if x <= f_slot_e_x1 + 2:
            return ("front-slot-e", front_slot_e_tex, x - f_corner_x)
        return ("front-slot-w", front_slot_w_tex, x - f_slot_w_x0)

    _emit_subvolume_walls(front_mask, FRONT_H, front_edge, emit, slice_w=3)
    front_roof, front_pad = _paint_front_roof(front_mask, c, rng)
    _emit_roof_strips(front_roof, front_pad, FRONT_H, depth, width, emit)

    # --- 3. Stepped-Down NW Service / Utility Annex ---
    a_east_x0 = round(c[1].x)
    a_corner_x = round(c[2].x)
    a_north_x1 = round(c[3].x)

    annex_east_tex = _paint_annex_east(max(10, a_corner_x - a_east_x0 + 2), SUN, rng)
    annex_north_tex = _paint_annex_north(max(10, a_north_x1 - a_corner_x + 2), SHADE, rng)

    def annex_edge(x, foot):
        del foot
        if x <= a_corner_x:
            return ("annex-east", annex_east_tex, x - a_east_x0)
        return ("annex-north", annex_north_tex, x - a_corner_x)

    _emit_subvolume_walls(annex_mask, ANNEX_H, annex_edge, emit, slice_w=3)
    annex_roof, annex_pad = _paint_annex_roof(annex_mask, c, rng)
    _emit_roof_strips(annex_roof, annex_pad, ANNEX_H, depth, width, emit)

    # --- 4. 2F South Entrance Canopy Zone (naturally tucked behind 5F Front Wing) ---
    can_x0 = round(c[15].x)
    can_x1 = round(c[16].x)
    can_tex = _paint_canopy_side(max(6, can_x1 - can_x0 + 2), SUN)

    def canopy_edge(x, foot):
        del foot
        return ("canopy-east", can_tex, x - can_x0)

    _emit_subvolume_walls(canopy_mask, CANOPY_H, canopy_edge, emit, slice_w=3)
    can_roof, can_pad = _paint_canopy_roof(canopy_mask, c)
    _emit_roof_strips(can_roof, can_pad, CANOPY_H, depth, width, emit)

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
