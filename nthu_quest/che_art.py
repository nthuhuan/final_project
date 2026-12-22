"""國立清華大學化工館 (Chemical Engineering Building, 1993, Fei & Cheng Associates).

Exterior references:
- Wikimedia Commons: File:Chemical_Engineering_Building_of_National_Tsing_Hua_University.jpg
- Wikimedia Commons: File:國立清華大學化工館.jpg, File:NTHU_oloo_化學館站_2022-12-16_(far).jpg
- Sunsea Construction archive: https://www.sunsea.com.tw/post/國立清華大學綜合化工館新建工程

Key architectural features rendered in native campus art pixels:
- Seven-storey dusty-rose ceramic tile massing banded at every floor slab by
  pale pinkish-stone horizontal spandrels around the central courtyard.
- One-storey West classical/postmodern triangular-pediment porte-cochere
  supported by stout round cream-white columns facing the sundial plaza, with
  the 2F projecting brick bay and 7F split-apex gable crown rising behind it.
- Recessed 1F-5F cylindrical concrete column at the southwest corner beneath
  the cantilevered 6F-7F corner, paired laboratory windows with upper transom
  louvres under the 6F brow overhang, and northwest 7F L-shaped glass corner.
- Concrete service roof deck with rose-tile penthouses, galvanized fume-hood
  exhaust ductwork, black laboratory exhaust stacks and safety railings.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


FLOORS = 7
STOREY = 10
PARAPET = 3
MAIN_H = PARAPET + FLOORS * STOREY  # 73 px main 7-storey parapet height.
CROWN_RISE = 9
MAX_H = MAIN_H + CROWN_RISE         # 82 px at split-gable apex.
PORTICO_EAVE = 19
PORTICO_RISE = 6

# Dusty-rose ceramic tile & pale stone-pink spandrel palette from site photos.
ROSE = "#bc8d8b"
ROSE_LIGHT = "#cfa19e"
ROSE_DARK = "#9f7273"
ROSE_SHADE = "#875f61"
BAND = "#dfd6d0"
BAND_LIGHT = "#efe8e2"
BAND_SHADE = "#b6aaa5"
STONE = "#c8c2ba"
STONE_LIGHT = "#ebe5dc"
STONE_DARK = "#8c8781"
VOID = "#34282b"
INK = "#2f383d"
GLASS_A = "#5a7c7b"
GLASS_B = "#6e928f"
GLASS_C = "#4a6769"
GLASS_GLINT = "#a5c5bf"
ROOF_SLAB = "#b3aea7"
ROOF_SEAM = "#a29d96"
ROOF_SHADE = "#807b76"


def _tone(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _normalize_rings(rings):
    """Canonicalize outer (18 pts) and courtyard (6 pts) independent of winding."""
    if len(rings) != 2 or sorted(map(len, rings)) != [6, 18]:
        return None, None
    court, outer = sorted((list(r) for r in rings), key=len)

    # Outer ring: start at SW main corner (54.5, 204.0) -> SE corner (276.0, 202.0).
    if sum(a.cross(b) for a, b in zip(outer, outer[1:] + outer[:1])) > 0:
        outer.reverse()
    start = max(
        range(len(outer)),
        key=lambda i: outer[i].distance_to(outer[(i + 1) % len(outer)]),
    )
    outer = outer[start:] + outer[:start]
    if outer[0].x > outer[1].x:
        outer = [outer[0]] + list(reversed(outer[1:]))
        start = max(
            range(len(outer)),
            key=lambda i: outer[i].distance_to(outer[(i + 1) % len(outer)]),
        )
        outer = outer[start:] + outer[:start]

    expected_outer = (
        (0, (54.5, 204.0)),
        (1, (276.0, 202.0)),
        (10, (212.0, 1.0)),
        (11, (66.0, 5.5)),
        (13, (49.0, 44.5)),
        (14, (50.5, 97.5)),
        (15, (1.5, 98.5)),
        (16, (3.5, 156.5)),
        (17, (54.0, 155.5)),
    )
    for idx, target in expected_outer:
        if outer[idx].distance_to(target) > 3.8:
            return None, None

    # Courtyard ring: start at NW corner (105.5, 96.5) -> NE corner (178.5, 94.5).
    if sum(a.cross(b) for a, b in zip(court, court[1:] + court[:1])) < 0:
        court.reverse()
    c_start = max(
        range(len(court)),
        key=lambda i: court[i].distance_to(court[(i + 1) % len(court)]),
    )
    court = court[c_start:] + court[:c_start]
    if court[0].x > court[1].x:
        court.reverse()
        c_start = max(
            range(len(court)),
            key=lambda i: court[i].distance_to(court[(i + 1) % len(court)]),
        )
        court = court[c_start:] + court[:c_start]

    for idx, target in ((0, (105.5, 96.5)), (1, (178.5, 94.5)), (2, (181.0, 150.5))):
        if court[idx].distance_to(target) > 3.8:
            return None, None
    return outer, court


def _partition_masks(mask, outer):
    """Split footprint into 1F West porte-cochere and 7F main courtyard block."""
    size = mask.get_size()
    cut = pygame.Surface(size, pygame.SRCALPHA)
    p_ne, p_nw, p_sw, p_se = outer[14], outer[15], outer[16], outer[17]
    join_x = round(max(p_ne.x, p_se.x)) - 2
    pygame.draw.polygon(
        cut,
        (255, 255, 255, 255),
        [
            (join_x, round(p_ne.y) - 2),
            (round(p_nw.x) - 3, round(p_nw.y) - 2),
            (round(p_sw.x) - 3, round(p_sw.y) + 2),
            (join_x, round(p_se.y) + 2),
        ],
    )
    portico = mask.overlap_mask(pygame.mask.from_surface(cut), (0, 0))
    main = mask.copy()
    main.erase(portico, (0, 0))
    return portico, main


def _tile_texture(surface, rect, tone, rng):
    """Fill a wall region with subtle dusty-rose ceramic tile courses."""
    x0, y0, w, h = rect
    if w <= 0 or h <= 0:
        return
    base = _tone(ROSE, tone)
    light = _tone(ROSE_LIGHT, tone)
    dark = _tone(ROSE_DARK, tone)
    surface.fill(base, rect)
    for y in range(y0 + 1, y0 + h, 2):
        surface.fill(_tone("#b28382", tone), (x0, y, w, 1))
    for _ in range(max(1, w * h // 11)):
        rx = rng.randrange(x0, x0 + w)
        ry = rng.randrange(y0, y0 + h)
        surface.fill(rng.choice((light, dark)), (rx, ry, min(2, x0 + w - rx), 1))


def _lab_window(surface, x, y, w, h, tone, rng, *, ac=False):
    """Square laboratory window with dark upper transom louvre and green glass."""
    if w < 3 or h < 4:
        return
    frame = _tone(INK, tone)
    surface.fill(_tone(ROSE_SHADE, tone), (x - 1, y - 1, w + 2, 1))
    surface.fill(frame, (x, y, w, h))
    # Upper transom vent bar (split into two dark louvre slots).
    surface.fill(_tone("#495257", tone), (x + 1, y + 1, max(1, w - 2), 1))
    if w >= 5:
        surface.fill(frame, (x + w // 2, y, 1, h))
    # Main sliding glass panes below the transom mullion.
    pane_top = y + 3 if h >= 6 else y + 2
    pane_h = max(1, y + h - 1 - pane_top)
    for px, pw in (
        ((x + 1, w // 2 - 1), (x + w // 2 + 1, w - w // 2 - 2))
        if w >= 5
        else ((x + 1, max(1, w - 2)),)
    ):
        if pw <= 0:
            continue
        glass = _tone(rng.choice((GLASS_A, GLASS_B, GLASS_C)), tone)
        surface.fill(glass, (px, pane_top, pw, pane_h))
        surface.fill(_tone(GLASS_GLINT, tone), (px, pane_top, max(1, pw - 1), 1))
    surface.fill(_tone(BAND_LIGHT, tone), (x, y + h, w, 1))
    if ac and w >= 5:
        ax = x if rng.randrange(2) == 0 else x + w - 3
        surface.fill(_tone("#eeebe3", tone), (ax, y + h - 2, 3, 2))
        surface.fill(_tone("#8f8984", tone), (ax, y + h, 3, 1))
        surface.set_at((ax + 2, y + h - 2), _tone("#6a6866", tone))


def _paint_south_facade(width, x_start, rng):
    """Paint the 7-storey 222px South elevation from x_start..x_start+width."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _tile_texture(wall, (0, 0, width, MAIN_H), 1.0, rng)

    # Top parapet coping & cornice.
    wall.fill(STONE_LIGHT, (0, 0, width, 1))
    wall.fill(STONE, (0, 1, width, 2))
    wall.fill(ROSE_SHADE, (0, 3, width, 1))

    # Continuous horizontal pale stone-pink spandrel bands at every floor slab.
    for floor in range(FLOORS):
        top = PARAPET + floor * STOREY
        band_y = top + STOREY - 2
        wall.fill(BAND_LIGHT, (0, band_y, width, 1))
        wall.fill(BAND, (0, band_y + 1, width, 1))
        if band_y + 2 < MAIN_H:
            wall.fill(BAND_SHADE, (0, band_y + 2, width, 1))

    # Ground-floor dark stone plinth.
    wall.fill("#725b5c", (0, MAIN_H - 3, width, 2))
    wall.fill("#564345", (0, MAIN_H - 1, width, 1))

    # Expansion shadow joints & 1px parapet notches separating corner piers.
    left_joint = 21
    right_joint = width - 20
    for jx in (left_joint, right_joint):
        if 4 < jx < width - 4:
            wall.fill(ROOF_SHADE, (jx, 0, 2, 1))
            wall.fill(STONE_DARK, (jx, 1, 2, 2))
            wall.fill("#593f42", (jx, PARAPET, 2, MAIN_H - PARAPET - 2))

    # Corner return piers: single vertical column of windows on each end pier.
    for floor in range(FLOORS):
        wy = PARAPET + floor * STOREY + 2
        if floor >= 5:
            # 1F & 2F on left corner sit beside the cylindrical corner column.
            _lab_window(wall, 12, wy, 6, 6, 0.96, rng)
        else:
            _lab_window(wall, 12, wy, 6, 6, 1.0, rng)
        if right_joint + 6 < width - 6:
            _lab_window(
                wall,
                right_joint + 6,
                wy,
                6,
                6,
                0.98,
                rng,
                ac=(floor in (2, 4)),
            )

    # Central 4-bay core (x_mid_0..x_mid_1) vs flanking 3-bay recessed wings.
    mid_center = width // 2 - 3
    core_l, core_r = mid_center - 31, mid_center + 31

    # Recessed 2F-5F bays (floors index 2..5 from top: 0=7F, 1=6F, 2=5F..5=2F, 6=1F)
    # sit under a crisp 6F cantilever overhang shadow across the laboratory wings.
    brow_y = PARAPET + 2 * STOREY
    for rx0, rx1 in ((left_joint + 3, core_l - 1), (core_r + 1, right_joint - 1)):
        if rx1 <= rx0:
            continue
        _tile_texture(wall, (rx0, brow_y, rx1 - rx0, 4 * STOREY), 0.93, rng)
        for floor in range(2, 6):
            by = PARAPET + floor * STOREY + STOREY - 2
            wall.fill(_tone(BAND_LIGHT, 0.93), (rx0, by, rx1 - rx0, 1))
            wall.fill(_tone(BAND, 0.93), (rx0, by + 1, rx1 - rx0, 1))
        # Deep 6F slab overhang shadow at top of 5F.
        wall.fill("#4a3336", (rx0, brow_y, rx1 - rx0, 2))
        bays = 3
        span = rx1 - rx0
        for b in range(bays):
            bx = rx0 + round(b * span / bays) + 2
            bw = round((b + 1) * span / bays) - round(b * span / bays) - 4
            for floor in range(FLOORS):
                wy = PARAPET + floor * STOREY + 2
                tone = 0.93 if 2 <= floor <= 5 else 1.0
                if floor == 6:
                    _lab_window(wall, bx + 1, wy, max(4, bw - 2), 5, 0.90, rng)
                elif bw >= 11:
                    half = (bw - 2) // 2
                    _lab_window(
                        wall,
                        bx,
                        wy,
                        half,
                        6,
                        tone,
                        rng,
                        ac=(2 <= floor <= 5 and (b + floor) % 4 == 0),
                    )
                    _lab_window(
                        wall,
                        bx + half + 2,
                        wy,
                        half,
                        6,
                        tone,
                        rng,
                        ac=(2 <= floor <= 5 and (b + floor) % 5 == 1),
                    )
                else:
                    _lab_window(wall, bx, wy, max(4, bw), 6, tone, rng)

    # Central projecting 4-window core with 7F overhang, vertical concrete spine
    # and 1F glazed South entrance under a concrete eyebrow canopy.
    wall.fill("#6f5053", (core_l - 1, 0, 1, MAIN_H - 3))
    wall.fill("#6f5053", (core_r, 0, 1, MAIN_H - 3))
    _tile_texture(wall, (core_l, PARAPET, core_r - core_l, MAIN_H - PARAPET - 3), 1.03, rng)
    for floor in range(FLOORS):
        by = PARAPET + floor * STOREY + STOREY - 2
        if floor != 5:  # 2F solid rose-tile spandrel box above 1F entrance.
            wall.fill(BAND_LIGHT, (core_l, by, core_r - core_l, 1))
            wall.fill(BAND, (core_l, by + 1, core_r - core_l, 1))
    # 7F projecting brow shadow across the central 4-window bay.
    wall.fill("#4b3336", (core_l, PARAPET + STOREY, core_r - core_l, 2))
    wall.fill(BAND_LIGHT, (core_l, PARAPET + STOREY - 1, core_r - core_l, 1))

    offsets = (-25, -13, 6, 18)
    for floor in range(FLOORS - 1):
        wy = PARAPET + floor * STOREY + 2
        for dx in offsets:
            wx = mid_center + dx
            if floor == 5:
                # Deeply recessed dark square openings on the 2F projecting box.
                wall.fill("#2b2325", (wx, wy, 7, 6))
                wall.fill("#46595b", (wx + 1, wy + 1, 5, 4))
                wall.fill(ROSE_SHADE, (wx, wy - 1, 7, 1))
            else:
                _lab_window(wall, wx, wy, 7, 6, 1.02 if floor == 0 else 0.98, rng)

    # Signature pale-grey vertical concrete spine running down the core axis.
    spine_top = PARAPET + 2
    spine_bottom = PARAPET + 5 * STOREY - 1
    wall.fill(STONE_DARK, (mid_center - 1, spine_top, 4, spine_bottom - spine_top))
    wall.fill(STONE, (mid_center - 1, spine_top, 3, spine_bottom - spine_top))
    wall.fill(STONE_LIGHT, (mid_center - 1, spine_top, 1, spine_bottom - spine_top))

    # 1F South secondary entrance: concrete canopy & double dark-framed glass doors.
    ey = PARAPET + 6 * STOREY - 1
    wall.fill(STONE_LIGHT, (mid_center - 16, ey, 33, 1))
    wall.fill(STONE, (mid_center - 16, ey + 1, 33, 2))
    wall.fill("#2a2224", (mid_center - 14, ey + 3, 29, MAIN_H - ey - 4))
    for side_x in (mid_center - 14, mid_center + 12):
        wall.fill(STONE, (side_x, ey + 3, 3, MAIN_H - ey - 4))
        wall.fill(STONE_LIGHT, (side_x, ey + 3, 1, MAIN_H - ey - 4))
    door_h = MAIN_H - ey - 5
    wall.fill(INK, (mid_center - 9, ey + 4, 19, door_h))
    for dx in (-8, -3, 2, 7):
        wall.fill("#56797c", (mid_center + dx, ey + 5, 3, max(1, door_h - 2)))
        wall.fill("#9dc0bc", (mid_center + dx, ey + 5, 3, 2))
    wall.fill("#cfc8be", (mid_center - 13, MAIN_H - 2, 27, 2))

    # Southwest 1F-5F recessed cylindrical concrete corner column (x_local 0..10).
    notch_top = PARAPET + 2 * STOREY
    wall.fill(VOID, (0, notch_top, 10, MAIN_H - notch_top - 2))
    wall.fill("#241b1d", (0, notch_top, 10, 2))
    # Cylindrical grey concrete column with highlight, midtone and right shadow.
    wall.fill("#8c8882", (2, notch_top + 1, 6, MAIN_H - notch_top - 3))
    wall.fill("#bdb9b1", (3, notch_top + 1, 4, MAIN_H - notch_top - 3))
    wall.fill("#dfdace", (3, notch_top + 1, 2, MAIN_H - notch_top - 3))
    # Square floor-slab concrete collars clasping the cylinder at every storey.
    for floor in range(3, FLOORS):
        cy = PARAPET + floor * STOREY - 2
        wall.fill(STONE_LIGHT, (1, cy, 8, 1))
        wall.fill(STONE, (1, cy + 1, 8, 2))
        wall.fill("#6e6a65", (1, cy + 3, 8, 1))
    return wall


def _paint_courtyard_wall(width, tone, rng):
    """Shaded dusty-rose courtyard wall with floor bands and lab windows."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _tile_texture(wall, (0, 0, width, MAIN_H), tone, rng)
    wall.fill(_tone(STONE_LIGHT, tone), (0, 0, width, 1))
    wall.fill(_tone(STONE, tone), (0, 1, width, 2))
    for floor in range(FLOORS):
        by = PARAPET + floor * STOREY + STOREY - 2
        wall.fill(_tone(BAND_LIGHT, tone), (0, by, width, 1))
        wall.fill(_tone(BAND, tone), (0, by + 1, width, 1))
    if width >= 14:
        mid = width // 2
        for floor in range(FLOORS):
            wy = PARAPET + floor * STOREY + 2
            for wx in range(4, width - 8, 11):
                if abs(wx + 3 - mid) < 5:
                    continue
                _lab_window(wall, wx, wy, 6, 6, tone, rng)
        if width >= 40:
            # Central stairwell vertical glazing strip facing the courtyard.
            wall.fill(_tone(STONE, tone), (mid - 4, PARAPET, 8, MAIN_H - PARAPET))
            for y in range(PARAPET + 2, MAIN_H - 6, 5):
                wall.fill(_tone(INK, tone), (mid - 2, y, 4, 3))
                wall.fill(_tone(GLASS_B, tone), (mid - 2, y + 1, 4, 2))
    return wall


def _paint_west_return(width, rng, *, nw_glass=False):
    """Narrow oblique/stepped West wall columns, including NW 7F glass corner."""
    wall = pygame.Surface((width, MAIN_H), pygame.SRCALPHA)
    _tile_texture(wall, (0, 0, width, MAIN_H), 0.90, rng)
    wall.fill(_tone(STONE_LIGHT, 0.95), (0, 0, width, 1))
    wall.fill(_tone(STONE, 0.92), (0, 1, width, 2))
    for floor in range(FLOORS):
        by = PARAPET + floor * STOREY + STOREY - 2
        wall.fill(_tone(BAND, 0.92), (0, by, width, 2))
    if nw_glass:
        # 7th-floor L-shaped cyan-green curtain wall at the stepped NW wing.
        gy = PARAPET + 1
        gh = STOREY - 2
        wall.fill(INK, (0, gy, width, gh))
        for x in range(0, width, 4):
            pw = min(3, width - x)
            wall.fill("#669d99", (x, gy + 1, pw, gh - 2))
            wall.fill("#a1ccc6", (x, gy + 1, pw, 2))
    return wall


def _paint_portico_south(width, rng):
    """One-storey classical/postmodern columned porte-cochere South elevation."""
    wall = pygame.Surface((width, PORTICO_EAVE), pygame.SRCALPHA)
    # Deep shaded drive-through interior behind the open colonnade.
    wall.fill("#2b2326")
    # Entablature beam in pale mauve-pink tile with sunlit stone cornices.
    beam_h = 6
    _tile_texture(wall, (0, 1, width, beam_h - 1), 1.04, rng)
    wall.fill(STONE_LIGHT, (0, 0, width, 1))
    wall.fill(BAND_LIGHT, (0, 1, width, 1))
    wall.fill(STONE, (0, beam_h - 1, width, 1))
    wall.fill("#4b3c3e", (0, beam_h, width, 1))

    # Coffered porch ceiling visible inside the drive-through bays.
    for x in range(4, width - 4, 5):
        wall.fill("#6e635f", (x, beam_h + 1, 3, 2))
        wall.fill("#91857e", (x, beam_h + 1, 2, 1))

    # Glimpse of warm-lit 1F main glass lobby doors at the East (right) end.
    if width >= 30:
        dx0 = width - 13
        wall.fill("#3a484c", (dx0, beam_h + 2, 10, PORTICO_EAVE - beam_h - 4))
        for gx in (dx0 + 1, dx0 + 5):
            wall.fill("#64898b", (gx, beam_h + 3, 3, PORTICO_EAVE - beam_h - 6))
            wall.fill("#b8d4cc", (gx, beam_h + 3, 3, 2))
        wall.set_at((dx0 + 4, beam_h + 3), "#f5dca0")

    # Paved stone driveway threshold along the base of the colonnade.
    wall.fill("#7f7672", (0, PORTICO_EAVE - 2, width, 2))
    wall.fill("#aba19b", (0, PORTICO_EAVE - 2, width, 1))

    # Three stout cylindrical cream-white classical columns with Tuscan capitals.
    col_positions = (
        (3, width // 2 - 2, width - 7)
        if width >= 28
        else (max(1, width // 2 - 2),)
    )
    col_top = beam_h + 1
    col_h = PORTICO_EAVE - col_top - 1
    for cx in col_positions:
        if cx < 0 or cx + 5 > width:
            continue
        # Capital & base blocks.
        wall.fill(STONE_DARK, (max(0, cx - 1), col_top, min(7, width - cx + 1), 2))
        wall.fill(STONE_LIGHT, (max(0, cx - 1), col_top, min(6, width - cx + 1), 1))
        # Cylindrical shaft shading.
        wall.fill("#9f988f", (cx, col_top + 2, 5, max(1, col_h - 3)))
        wall.fill("#dad3c8", (cx, col_top + 2, 4, max(1, col_h - 3)))
        wall.fill("#f5efe5", (cx + 1, col_top + 2, 2, max(1, col_h - 3)))
        # Plinth base.
        wall.fill(STONE, (max(0, cx - 1), PORTICO_EAVE - 2, min(7, width - cx + 1), 2))
        wall.fill(STONE_LIGHT, (max(0, cx - 1), PORTICO_EAVE - 2, min(5, width - cx + 1), 1))
    return wall


def _paint_portico_roof(portico_mask, outer, rng):
    """Low-pitched gable roof of the West porte-cochere with split West apex."""
    w, h = portico_mask.get_size()
    canvas = pygame.Surface((w, h + PORTICO_RISE + 4), pygame.SRCALPHA)
    pad = PORTICO_RISE + 2
    y_top = outer[15].y
    y_bot = outer[16].y
    y_mid = (y_top + y_bot) / 2.0
    half_span = max(1.0, (y_bot - y_top) / 2.0)
    west_x = round(outer[15].x)

    for x in range(w):
        ys = [y for y in range(h) if portico_mask.get_at((x, y))]
        if not ys:
            continue
        for y in ys:
            frac = max(0.0, 1.0 - abs(y - y_mid) / half_span)
            rise = round(PORTICO_RISE * frac)
            # Signature central split notch at the West pediment apex.
            if x <= west_x + 4 and abs(y - y_mid) <= 1.3:
                rise = max(1, rise - 4)
                color = VOID
            elif x <= west_x + 3:
                color = STONE_LIGHT if y >= y_mid else STONE
            else:
                south_slope = y >= y_mid
                color = "#cdaea8" if south_slope else "#b29490"
                if (x - west_x) % 7 == 0:
                    color = "#bfa09a" if south_slope else "#a38683"
                elif rng.random() < 0.06:
                    color = "#d8bbb5" if south_slope else "#bc9f9b"
                if abs(y - y_mid) < 1.0:
                    color = STONE_LIGHT
            py = y + pad - rise
            canvas.fill(color, (x, py, 1, rise + 1))

        # Crisp sunlit South eave & shaded North eave coping lines.
        canvas.set_at((x, ys[-1] + pad), pygame.Color(STONE_LIGHT))
        if ys[-1] - ys[0] >= 4:
            canvas.set_at((x, ys[-1] + pad - 1), pygame.Color(BAND))
            north_rise = round(PORTICO_RISE * max(0.0, 1.0 - abs(ys[0] - y_mid) / half_span))
            canvas.set_at((x, ys[0] + pad - north_rise), pygame.Color(STONE))
    return canvas, pad


def _erode4(mask):
    inner = mask.copy()
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner = inner.overlap_mask(mask, offset)
    return inner


def _box_3d(surface, rect, rise, wall_col, roof_col, trim_col):
    """Draw an isometric-extruded rooftop equipment housing or penthouse."""
    x, y, w, h = rect
    # Cast shadow on deck.
    surface.fill(ROOF_SHADE, (x + 2, y + 2, w + 1, h))
    # South front wall (from y+h-rise..y+h, shifted up by rise).
    surface.fill(wall_col, (x, y + h - rise, w, rise))
    surface.fill(_tone(wall_col, 0.82), (x, y + h - 1, w, 1))
    # Raised top slab.
    surface.fill(roof_col, (x, y - rise, w, h))
    pygame.draw.rect(surface, trim_col, (x, y - rise, w, h), 1)


def _paint_main_roof(main_mask, outer, court, rng):
    """7F concrete roof deck, NW skylight corner, split-gable crown & lab ducts."""
    w, h = main_mask.get_size()
    pad = CROWN_RISE + 4
    roof = pygame.Surface((w, h + pad), pygame.SRCALPHA)

    deck = pygame.Surface((w, h), pygame.SRCALPHA)
    deck.fill(ROOF_SLAB)
    for x in range(10, w, 14):
        deck.fill(ROOF_SEAM, (x, 0, 1, h))
    for y in range(8, h, 14):
        deck.fill(ROOF_SEAM, (0, y, w, 1))
    for _ in range(w * h // 28):
        rx, ry = rng.randrange(w), rng.randrange(h)
        deck.fill(rng.choice(("#c2bdb5", "#9d9891")), (rx, ry, rng.randint(1, 2), 1))

    # Northwest 7F L-shaped cyan-green glass skylight / sunroom corner (sunsea_1).
    nw_x, nw_y = round(outer[11].x), round(outer[11].y)
    for rect in ((nw_x + 2, nw_y + 2, 36, 13), (nw_x + 2, nw_y + 2, 13, 35)):
        deck.fill(INK, rect)
        gx, gy, gw, gh = rect
        for u in range(gx + 1, gx + gw - 1, 5):
            pw = min(4, gx + gw - 1 - u)
            for v in range(gy + 1, gy + gh - 1, 5):
                ph = min(4, gy + gh - 1 - v)
                deck.fill("#588e8b", (u, v, pw, ph))
                deck.fill("#99c7c1", (u, v, max(1, pw - 1), 1))
        pygame.draw.rect(deck, STONE_LIGHT, rect, 1)

    # Multi-ring dusty-rose & pale-stone parapet coping around outer & courtyard edges.
    eroded = main_mask
    for ring_color in (ROSE_DARK, STONE_LIGHT, BAND, ROOF_SHADE):
        inner = _erode4(eroded)
        rim = eroded.copy()
        rim.erase(inner, (0, 0))
        rim.to_surface(deck, setcolor=ring_color, unsetcolor=None)
        eroded = inner

    deck.blit(
        main_mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT,
    )
    roof.blit(deck, (0, pad))

    # Safe interior mask for rooftop penthouses, exhaust ducts and fans.
    safe = main_mask
    for _ in range(5):
        safe = _erode4(safe)

    # 1. Iconic West Central Split-Gable Crown (aligned with porte-cochere & courtyard).
    y_top = round(outer[14].y) - 4
    y_bot = round(outer[17].y) + 5
    y_mid = (y_top + y_bot) / 2.0
    half_span = max(1.0, (y_bot - y_top) / 2.0)
    crown_x0 = round(outer[14].x)
    crown_x1 = round(court[0].x) - 5

    # Cast shadow south & east of the raised split-gable crown.
    for x in range(crown_x0 + 2, crown_x1 + 4):
        for sy in range(y_top + 2, min(h, y_bot + 5)):
            if (sy >= y_bot or x >= crown_x1) and main_mask.get_at((x, sy)):
                roof.set_at((x, sy + pad), pygame.Color(ROOF_SHADE))

    for x in range(crown_x0, crown_x1):
        for y in range(y_top, y_bot + 1):
            if not (0 <= x < w and 0 <= y < h and main_mask.get_at((x, y))):
                continue
            frac = max(0.0, 1.0 - abs(y - y_mid) / half_span)
            rise = 2 + round((CROWN_RISE - 2) * frac)
            west_rim = x <= crown_x0 + 3
            # Signature vertical split slit right at the center of the West gable apex!
            if x <= crown_x0 + 4 and abs(y - y_mid) <= 1.5:
                rise = 1
                col = VOID
            elif crown_x0 + 4 < x <= crown_x0 + 6 and abs(y - y_mid) <= 1.0:
                # Small square dark key-window just behind the split apex.
                col = INK
            elif west_rim:
                col = STONE_LIGHT if y >= y_mid else STONE
            elif x >= crown_x1 - 2:
                col = STONE
            else:
                south = y >= y_mid
                col = "#c79b97" if south else "#ab817f"
                if (x - crown_x0) % 6 == 0:
                    col = "#b88c89" if south else "#9c7372"
                if abs(y - y_mid) <= 1.0:
                    col = STONE_LIGHT
            py = y + pad - rise
            # Fill down to deck so south-sloping steps never leave a 1px seam.
            roof.fill(col, (x, py, 1, rise + 1))
            if y == y_bot:
                wall_fill = ROSE if not west_rim else STONE_DARK
                roof.fill(wall_fill, (x, py + 1, 1, rise))
                if rise >= 3 and not west_rim:
                    roof.set_at((x, py + 1), pygame.Color(BAND_LIGHT))
            elif x == crown_x0 and col != VOID and rise >= 2:
                roof.fill(STONE_DARK, (x, py + 1, 1, rise))

    # 2. North Wing Elevator Machine Penthouse (visible on left of pme_1.jpg).
    if safe.get_at((135, 30)):
        _box_3d(roof, (120, 20 + pad, 34, 22), 7, ROSE, "#cbc6be", STONE_LIGHT)
        for lx in range(125, 149, 4):
            roof.fill("#596266", (lx, 37 + pad, 2, 3))

    # 3. East Wing Gabled Stair/Lab Penthouse (visible on right of pme_1.jpg).
    if safe.get_at((212, 58)):
        gx0, gy0, gw, gh = 196, 44, 34, 32
        roof.fill(ROOF_SHADE, (gx0 + 3, gy0 + pad + 2, gw, gh))
        for dx in range(gw):
            for dy in range(gh):
                frac = 1.0 - abs(dy - (gh - 1) / 2.0) / (gh / 2.0)
                rise = 4 + round(5 * frac)
                c = "#c69996" if dy >= gh / 2 else "#aa7f7d"
                if dx in (0, gw - 1) or abs(dy - (gh - 1) / 2.0) < 0.8:
                    c = STONE_LIGHT
                py = gy0 + dy + pad - rise
                roof.fill(c, (gx0 + dx, py, 1, rise + 1))
                if dy == gh - 1:
                    roof.fill(ROSE_DARK, (gx0 + dx, py + 1, 1, rise))

    # 4. Chemical Engineering Fume-Hood Exhaust Ducts, Scrubbers & Black Stacks.
    # East mechanical bank.
    for dy_duct in (102, 128):
        roof.fill(ROOF_SHADE, (197, dy_duct + pad + 2, 42, 3))
        roof.fill("#cfd3cf", (196, dy_duct + pad - 1, 42, 3))
        roof.fill("#eef1ec", (196, dy_duct + pad - 1, 42, 1))
    for idx, fy in enumerate((98, 122, 146)):
        if safe.get_at((226, fy + 6)):
            _box_3d(roof, (218, fy + pad, 18, 14), 5, "#9a9e9b", "#d6d8d2", STONE_LIGHT)
            cx, cy = 227, fy + pad + 2
            pygame.draw.circle(roof, "#555e63", (cx, cy), 4)
            pygame.draw.circle(roof, INK, (cx, cy), 3)
            roof.set_at((cx, cy), STONE_LIGHT)
            # Paired black vertical fume-hood exhaust stacks (seen in pme_1.jpg).
            for sx in (213, 216):
                roof.fill("#282d32", (sx, fy + pad - 7, 2, 10))
                roof.fill("#505860", (sx, fy + pad - 7, 1, 10))

    # South wing horizontal exhaust duct & condenser bank.
    roof.fill(ROOF_SHADE, (94, 173 + pad, 96, 3))
    roof.fill("#cfd3cf", (93, 170 + pad, 96, 3))
    roof.fill("#eef1ec", (93, 170 + pad, 96, 1))
    for fx in (102, 134, 166):
        if safe.get_at((fx + 6, 176)):
            _box_3d(roof, (fx, 166 + pad, 15, 12), 4, "#949996", "#d7d9d2", STONE_LIGHT)
            pygame.draw.circle(roof, INK, (fx + 7, 168 + pad), 3)
            pygame.draw.circle(roof, "#8c9698", (fx + 7, 168 + pad), 1)
    for sx in (122, 126, 154, 158):
        roof.fill("#272c31", (sx, 161 + pad, 2, 10))
        roof.fill("#535b63", (sx, 161 + pad, 1, 10))

    # Fine metal safety railing along the South-East & North mechanical roof edge.
    for rx0, rx1, ry in ((108, 246, 14), (82, 262, 195)):
        for rx in range(rx0, rx1, 6):
            if 0 <= rx < w and 0 <= ry < h and main_mask.get_at((rx, ry)):
                roof.fill("#666e73", (rx, ry + pad - 4, 1, 4))
        for rail_z in (2, 4):
            for rx in range(rx0, rx1):
                if 0 <= rx < w and 0 <= ry < h and main_mask.get_at((rx, ry)):
                    roof.set_at(
                        (rx, ry + pad - rail_z),
                        pygame.Color("#cfd4d2" if rail_z == 4 else "#7c8488"),
                    )

    return roof, pad


def _bottom_runs(wing_mask):
    """Find contiguous horizontal runs of South-facing lower footprint edges."""
    w, h = wing_mask.get_size()
    runs_by_col = []
    for x in range(w):
        edges = []
        for y in range(h - 1, -1, -1):
            if wing_mask.get_at((x, y)) and (y + 1 >= h or not wing_mask.get_at((x, y + 1))):
                edges.append(y + 1)
        runs_by_col.append(edges)

    segments = []
    for x, bottoms in enumerate(runs_by_col):
        for b in bottoms:
            for seg in segments:
                if seg[2] == x and seg[3] == b:
                    seg[2] = x + 1
                    break
            else:
                segments.append([b, x, x + 1, b])
    return [(x0, x1, bottom) for _, x0, x1, bottom in segments]


def che_props(shape, rings, mask):
    """Render NTHU Chemical Engineering Building within its exact SVG footprint."""
    outer, court = _normalize_rings(rings)
    if outer is None:
        return []
    width, depth = mask.get_size()
    if not (274 <= width <= 282 and 202 <= depth <= 210):
        return []

    rng = Random(seed_for(shape.id))
    portico_mask, main_mask = _partition_masks(mask, outer)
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

    # 1. Pre-paint the full 222px South facade & courtyard North facade.
    south_x0 = round(outer[0].x)
    south_x1 = round(outer[1].x)
    south_tex = _paint_south_facade(max(1, south_x1 - south_x0), south_x0, rng)

    court_x0 = round(court[0].x)
    court_x1 = round(court[1].x)
    court_tex = _paint_courtyard_wall(max(1, court_x1 - court_x0), 0.86, rng)

    # 2. Emit 7-storey main block facades for every exposed lower mask edge.
    # Keep South & courtyard floor courses dead-level in world Y across the 2px
    # mask quantization step, extending the top parapet to meet the roof rim.
    main_runs = _bottom_runs(main_mask)
    south_ref_bottom = max(
        (b for x0, x1, b in main_runs if b >= depth - 6 and x1 > south_x0),
        default=depth,
    )
    court_ref_bottom = max(
        (b for x0, x1, b in main_runs if 90 <= b <= 104 and x1 > court_x0 and x0 < court_x1),
        default=98,
    )
    for x0, x1, bottom in main_runs:
        seg_w = x1 - x0
        if bottom >= depth - 6 and x1 > south_x0:
            dy_shift = max(0, south_ref_bottom - bottom)
            panel = pygame.Surface((seg_w, MAIN_H), pygame.SRCALPHA)
            for x in range(x0, x1):
                sx = max(0, min(south_tex.get_width() - 1, x - south_x0))
                panel.blit(south_tex, (x - x0, dy_shift), (sx, 0, 1, MAIN_H - dy_shift))
                if dy_shift > 0:
                    panel.fill(ROSE, (x - x0, 0, 1, dy_shift + PARAPET))
                    panel.blit(south_tex, (x - x0, 0), (sx, 0, 1, PARAPET))
                    panel.fill("#564345", (x - x0, MAIN_H - 1, 1, 1))
        elif 90 <= bottom <= 104 and x1 > court_x0 and x0 < court_x1:
            dy_shift = max(0, court_ref_bottom - bottom)
            panel = pygame.Surface((seg_w, MAIN_H), pygame.SRCALPHA)
            for x in range(x0, x1):
                cx = max(0, min(court_tex.get_width() - 1, x - court_x0))
                panel.blit(court_tex, (x - x0, dy_shift), (cx, 0, 1, MAIN_H - dy_shift))
                if dy_shift > 0:
                    panel.fill(_tone(ROSE, 0.86), (x - x0, 0, 1, dy_shift + PARAPET))
                    panel.blit(court_tex, (x - x0, 0), (cx, 0, 1, PARAPET))
        elif x1 <= 72:
            if seg_w <= 2 and bottom > 50:
                panel = pygame.Surface((seg_w, MAIN_H), pygame.SRCALPHA)
                panel.fill(ROSE_SHADE)
                panel.fill(STONE, (0, 0, seg_w, 2))
            else:
                panel = _paint_west_return(seg_w, rng, nw_glass=(bottom <= 50))
        else:
            panel = _paint_courtyard_wall(seg_w, 0.88, rng)

        # Slice wide horizontal walls into compact bays for responsive walker sorting.
        for left in range(0, seg_w, 6):
            sw = min(6, seg_w - left)
            emit(panel.subsurface((left, 0, sw, MAIN_H)), x0 + left, bottom - MAIN_H, bottom, "building-wall")

    # 3. Emit 7-storey main roof (including split-gable crown & rooftop equipment).
    main_roof, main_pad = _paint_main_roof(main_mask, outer, court, rng)
    step = 3
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        # Top strip includes any crown/stack pixels rising above row 0.
        sy0 = 0 if gy == 0 else gy + main_pad
        sy1 = y_end + main_pad
        if sy1 > sy0:
            strip = main_roof.subsurface((0, sy0, width, sy1 - sy0))
            emit(strip, 0, sy0 - main_pad - MAIN_H, y_end, "building-roof")

    # 4. Emit 2F projecting dusty-rose return box right above the portico junction.
    j_x = round(outer[17].x) - 4
    j_y = round(outer[17].y)
    if 0 <= j_x < width - 6:
        box2f_h = 15
        box2f = pygame.Surface((6, box2f_h), pygame.SRCALPHA)
        _tile_texture(box2f, (0, 2, 6, box2f_h - 2), 0.98, rng)
        box2f.fill(STONE_LIGHT, (0, 0, 6, 1))
        box2f.fill(STONE, (0, 1, 6, 1))
        box2f.fill(ROSE_SHADE, (0, box2f_h - 1, 6, 1))
        emit(box2f, j_x, j_y - PORTICO_EAVE - box2f_h, j_y - 0.5, "building-wall")

    # 5. Emit 1-storey West classical/postmodern Porte-Cochere walls & pitched roof.
    p_x0 = round(outer[16].x)
    p_x1 = round(outer[17].x)
    p_tex = _paint_portico_south(max(1, p_x1 - p_x0), rng)
    portico_runs = _bottom_runs(portico_mask)
    portico_ref_bottom = max(
        (b for x0, x1, b in portico_runs if b >= round(outer[16].y) - 3),
        default=round(outer[16].y),
    )
    for x0, x1, bottom in portico_runs:
        seg_w = x1 - x0
        if bottom >= round(outer[16].y) - 3:
            dy_shift = max(0, portico_ref_bottom - bottom)
            panel = pygame.Surface((seg_w, PORTICO_EAVE), pygame.SRCALPHA)
            for x in range(x0, x1):
                px = max(0, min(p_tex.get_width() - 1, x - p_x0))
                panel.blit(p_tex, (x - x0, dy_shift), (px, 0, 1, PORTICO_EAVE - dy_shift))
                if dy_shift > 0:
                    panel.fill(BAND, (x - x0, 0, 1, dy_shift + 1))
                    panel.set_at((x - x0, 0), pygame.Color(STONE_LIGHT))
        else:
            # West edge of portico under the gable eave.
            panel = pygame.Surface((seg_w, PORTICO_EAVE), pygame.SRCALPHA)
            _tile_texture(panel, (0, 1, seg_w, 5), 0.94, rng)
            panel.fill(STONE_LIGHT, (0, 0, seg_w, 1))
            panel.fill("#9c958c", (0, 6, seg_w, PORTICO_EAVE - 8))
            panel.fill("#ded7cc", (0, 6, min(2, seg_w), PORTICO_EAVE - 8))
            panel.fill(STONE, (0, PORTICO_EAVE - 2, seg_w, 2))
        for left in range(0, seg_w, 6):
            sw = min(6, seg_w - left)
            emit(
                panel.subsurface((left, 0, sw, PORTICO_EAVE)),
                x0 + left,
                bottom - PORTICO_EAVE,
                bottom,
                "building-wall",
            )

    p_roof, p_pad = _paint_portico_roof(portico_mask, outer, rng)
    for gy in range(0, depth, step):
        y_end = min(depth, gy + step)
        sy0 = 0 if gy == 0 else gy + p_pad
        sy1 = y_end + p_pad
        if sy1 > sy0:
            strip = p_roof.subsurface((0, sy0, width, sy1 - sy0))
            emit(strip, 0, sy0 - p_pad - PORTICO_EAVE, y_end, "building-roof")

    # 6. Single-layer occlusion cull (front-to-back): prevents double-darkening
    # where courtyard walls or the main West facade sit behind foreground roofs.
    headroom = MAX_H + 16
    covered = pygame.Mask((width + 8, depth + headroom + 8))
    ordered = sorted(enumerate(props), key=lambda item: item[1].depth)
    kept = []
    for _, prop in reversed(ordered):
        ox = prop.rect.x - round(origin.x) + 4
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
