"""國立清華大學碩齋 (Shuo Dormitory, 1985): a five-storey bent boomerang slab.

Photographs and aerial views the model follows:
- NTHU Student Housing exterior, main entrance, laundry and drying shed photos:
  https://sthousing.site.nthu.edu.tw/p/404-1254-13738.php?Lang=zh-tw
- North (West Wing) primary entrance portico, 5-storey mosaic-tiled concrete
  grid, 3-pane bronze windows, symmetric AC sills, fire standpipe, steps & ramp:
  Google Street View along the north plaza (24.79138°N, 120.99668°E).
- Northeast (SE Wing) secondary entrance, elbow alcove/piers, dark charcoal
  roof with two pale-cream waterproofed patches, stairhead penthouses, water
  tanks, and the 5x3 gridded roof canopy on the SE Wing:
  Google Maps 2D/3D satellite imagery at 24.79127°N, 120.99668°E.

map.svg turns the campus ~155° clockwise so that real north-northeast faces
down toward the game camera:
- Left wing (edges 10..11) is the SE Wing's real Northeast facade, reading
  left-to-right from the SE end corner (3 window bays -> secondary 2F portico
  with 4 steps & steel rail -> 4 window bays -> deep 5-storey bend alcove).
- Central obtuse elbow (edges 11..16) turns through solid tiled piers,
  transition window bays and a narrow vertical slot.
- Right wing (edges 16..17) is the West Wing's real North primary facade,
  reading left-to-right from the bend (6 window bays -> main 2F portico with
  vertical dark-brown "碩齋" signage, rustic wood plaque, blue payphone, 6-pane
  glass storefront, 4 steps & washed-stone ramp -> 4 window bays with red fire
  connection & standpipe -> NW stairwell recess & solid corner pier).
- Ring 1 behind the West Wing is the single-storey corrugated-metal outdoor
  clothes-drying shed (曬衣場) tucked along the wooded south slope.
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..plan_canvas import rim, shade, tone


# Vertical dimensions in native art pixels.
PARAPET = 6
STOREY = 12
UPPER = 4
GROUND = 14
HEIGHT = PARAPET + UPPER * STOREY + GROUND  # 68 px (matches neighboring 仁齋/信齋).
LAP = 2                                      # Spare coping rows tucked under the roof.
SHED_H = 16                                  # 1F corrugated-metal clothes-drying shed.
PENTHOUSE_H = 10                             # Square rooftop stairhead/water-tank blocks.
GRID_H = 5                                   # 5x3 gridded roof canopy on the SE Wing.
HEADROOM = HEIGHT + PENTHOUSE_H + 14
MARGIN = 20

# Entrance portico geometry.
PORTICO_TOP = PARAPET + 3 * STOREY           # 2F ceiling / thick concrete canopy slab.
PORTICO_DEPTH = 6
STEPS = 4

# Pale cool-grey mosaic tile concrete grid (sampled from Street View).
TILE = "#d6d4cb"
TILE_LIGHT = "#ecebe3"
TILE_MID = "#c6c5bc"
TILE_JOINT = "#bdbcb3"
TILE_STAIN = "#aba99f"
REVEAL = "#8f8f87"
SOFFIT = "#6d6e68"
SILL_SHADE = "#96958c"
PLINTH = "#b5b4ab"
PLINTH_DARK = "#85857e"

# Dark-bronze anodized aluminum windows, mullions and dorm curtains.
FRAME = "#2f2b27"
MULLION = "#433e38"
GLASS = "#37464e"
GLASS_DARK = "#243036"
GLASS_LIGHT = "#6f8a92"
CURTAINS = ("#4b6570", "#5a747d", "#6e7e7d", "#858379", "#3f535c", "#7a6f64")

# Split-type AC outdoor units and vertical conduits on the window sills.
AC = "#efefe8"
AC_TOP = "#fafaf4"
AC_SHADE = "#a4a69f"
AC_FAN = "#4c5459"
CONDUIT = "#9ca09e"

# Recessed porticos, storefront doors, signage, steps, ramp and ground accents.
PORTICO_WALL = "#c2c1b8"
PORTICO_DEEP = "#565752"
DOOR_GLASS = "#2a353b"
DOOR_REFLECT = "#5c7580"
STRIPE_RED = "#b83c36"
STRIPE_BLUE = "#3369a6"
SIGN_BROWN = "#5b3629"
WOOD_PLAQUE = "#8e5f3c"
WOOD_LIGHT = "#b07f55"
PAYPHONE = "#2d649e"
GLOBE = "#f7f5e8"
RED_BIN = "#c8382e"
FIRE_RED = "#b9332c"
FIRE_LIGHT = "#dc544a"
STEP = "#cfcec6"
STEP_LIGHT = "#e6e5de"
STEP_SHADE = "#97968f"
RAMP = "#bab9b0"
RAMP_LIGHT = "#d2d1c8"
RAMP_DARK = "#8b8a82"
RAIL = "#c9cfd1"
RAIL_DARK = "#7d8689"

# Roof surfaces, pale-cream waterproofed patches, penthouses and SE 5x3 grid.
ROOF_DARK = "#4a4d4c"
ROOF_MID = "#585b5a"
ROOF_SPECK = "#3e4140"
ROOF_CREAM = "#d8d1c2"
ROOF_CREAM_LIGHT = "#e6e0d2"
ROOF_CREAM_SHADE = "#b9b1a1"
COPING = "#e8e7df"
PARAPET_INNER = "#888780"
PENT_TOP = "#c6c5bc"
PENT_SIDE = "#d6d4cb"
PENT_SHADE = "#999890"
PENT_CAP = "#ecebe3"
TANK = "#dde1e0"
TANK_LIGHT = "#f5f7f6"
TANK_SHADE = "#9aa2a4"
GRID_RIB = "#4e514f"
GRID_PANEL = "#c8c5b8"
GRID_PANEL_LIGHT = "#dddad0"
GRID_SHADOW = "#353736"

# 1F outdoor clothes-drying shed (曬衣場) behind the West Wing.
SHED_METAL = "#aeb5b8"
SHED_LIGHT = "#cdd4d6"
SHED_RIB = "#7d868a"
SHED_GUTTER = "#626b6f"
SHED_SLAB = "#b4b2a9"
SHED_POST = "#7e8588"
LAUNDRY = ("#e8e6dc", "#6f92b0", "#c4685e", "#d6be6b", "#7fa078")

# Traced native-pixel vertices of 碩齋 from building_art._rings.
# Ring 0 (22 pts): main 5-storey bent building; Ring 1 (5 pts): 1F drying shed.
OUTLINE = (
    (399.2, 1.6), (245.1, 104.5), (235.2, 111.6), (224.9, 115.5),
    (212.9, 116.5), (8.9, 75.5), (3.9, 97.1), (16.7, 99.6),
    (14.5, 108.7), (4.3, 106.3), (0.4, 125.4), (170.1, 160.4),
    (182.1, 163.5), (195.9, 165.7), (222.1, 166.4), (242.9, 164.6),
    (261.3, 155.1), (430.7, 43.7), (416.9, 26.4), (410.2, 31.3),
    (405.2, 25.0), (413.4, 20.0),
)
SHED_OUTLINE = (
    (298.1, 28.3), (208.8, 87.5), (221.7, 106.4), (319.3, 41.4), (309.6, 29.9),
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
    """Recognise 碩齋's two rings regardless of vertex order or winding."""
    if len(rings) != 2:
        return None
    main = shed = None
    for ring in rings:
        if main is None:
            matched = _match_ring(ring, OUTLINE)
            if matched is not None:
                main = matched
                continue
        if shed is None:
            matched = _match_ring(ring, SHED_OUTLINE)
            if matched is not None:
                shed = matched
                continue
    if main is None or shed is None:
        return None
    return main, shed


def shuo_dorm_props(shape, rings, mask):
    """Build 碩齋 on its traced boomerang + drying-shed footprint; [] if changed."""
    matched = _canonical(rings)
    if matched is None:
        return []
    main_ring, shed_ring = matched
    return _ShuoDorm(shape, main_ring, shed_ring, mask).build()


# -- Pixel-art elevation helpers --------------------------------------------

def _storey_top(floor):
    """Top row of floor ``floor`` (0 = ground floor, 4 = 5th floor)."""
    return PARAPET + (UPPER - floor) * STOREY


def _lapped(wall):
    """Prepend coping rows above a wall so diagonal roofs never leave a gap."""
    image = pygame.Surface((wall.get_width(), wall.get_height() + LAP), pygame.SRCALPHA)
    image.fill(TILE_LIGHT, (0, 0, wall.get_width(), LAP))
    image.blit(wall, (0, LAP))
    return image


def _mosaic(surface, rect, rng):
    """Pale off-white / cool-grey small mosaic tiles with faint grout and streaks."""
    rect = pygame.Rect(rect)
    surface.fill(TILE, rect)
    for y in range(rect.top, rect.bottom):
        if y % 3 == 2:
            surface.fill(TILE_JOINT, (rect.x, y, rect.w, 1))
    for _ in range(max(1, rect.w * rect.h // 38)):
        x = rng.randrange(rect.left, rect.right)
        y = rng.randrange(rect.top, rect.bottom)
        surface.fill(rng.choice((TILE_LIGHT, TILE_MID, TILE_JOINT)), (x, y, 1, 1))
    for _ in range(max(1, rect.w // 11)):
        x = rng.randrange(rect.left, rect.right)
        surface.fill(TILE_STAIN, (x, rect.top, 1, min(rect.h, rng.randint(4, 11))))


def _ac_unit(surface, x, y):
    """White split-type AC outdoor condenser sitting on the concrete window sill."""
    surface.fill(AC_SHADE, (x, y + 3, 4, 1))
    surface.fill(AC, (x, y, 4, 3))
    surface.fill(AC_TOP, (x, y, 4, 1))
    surface.fill(AC_FAN, (x + 1, y + 1, 2, 2))
    surface.set_at((x + 1, y + 1), pygame.Color("#6b747a"))


def _three_pane_window(surface, x, y, width, height, rng):
    """Dark-bronze 3-pane sliding window over a lower horizontal transom."""
    surface.fill(FRAME, (x, y, width, height))
    inner_w = max(1, width - 2)
    inner_h = max(1, height - 2)
    surface.fill(GLASS, (x + 1, y + 1, inner_w, inner_h))
    surface.fill(GLASS_DARK, (x + 1, y + 1, inner_w, 1))
    # Subtle interior curtains in muted teal-blue and warm grey.
    for pane in range(3):
        px = x + 1 + (pane * inner_w) // 3
        pw = max(1, ((pane + 1) * inner_w) // 3 - (pane * inner_w) // 3)
        if rng.random() < 0.72:
            surface.fill(rng.choice(CURTAINS), (px, y + 2, pw, max(1, inner_h - 1)))
        if rng.random() < 0.45:
            surface.fill(GLASS_LIGHT, (px, y + 1, 1, min(2, inner_h)))
    # Two vertical dark-bronze mullions and the lower horizontal transom bar.
    for k in (1, 2):
        mx = x + 1 + (k * inner_w) // 3
        if x < mx < x + width - 1:
            surface.fill(MULLION, (mx, y + 1, 1, inner_h))
    transom = y + max(2, height - 3)
    if transom < y + height - 1:
        surface.fill(MULLION, (x + 1, transom, inner_w, 1))


def _window_bay(surface, x, width, floor, ac_side, rng):
    """One recessed bay of 碩齋's deep concrete structural grid.

    ``ac_side`` is 'left', 'right', or None (symmetric around the entrance).
    """
    top = _storey_top(floor)
    pier_w = 2
    reveal_w = 1
    win_x = x + pier_w + reveal_w
    win_w = max(5, width - pier_w - reveal_w)
    win_h = 8 if floor > 0 else 8

    # Vertical pier sunlit arris on the left edge.
    surface.fill(TILE_LIGHT, (x, top, 1, STOREY if floor > 0 else GROUND - 2))
    # Deep shadow under the upper concrete spandrel/soffit and inside left reveal.
    surface.fill(SOFFIT, (x + pier_w, top, width - pier_w, 1))
    surface.fill(REVEAL, (x + pier_w, top + 1, reveal_w, win_h))

    _three_pane_window(surface, win_x, top + 1, win_w, win_h, rng)

    # Projecting concrete sill ledge and sharp horizontal shadow line below it.
    sill = top + 1 + win_h
    surface.fill(TILE_LIGHT, (x + pier_w, sill, width - pier_w, 1))
    surface.fill(SILL_SHADE, (x + pier_w, sill + 1, width - pier_w, 1))
    if floor == 0:
        surface.fill(PLINTH, (x, sill + 2, width, HEIGHT - (sill + 2)))
        surface.fill(PLINTH_DARK, (x, HEIGHT - 2, width, 2))
    else:
        surface.fill(TILE_MID, (x + pier_w, sill + 2, width - pier_w, 1))

    # Split-AC outdoor unit sitting on the sill, mirrored around the entrance.
    if ac_side == "left":
        _ac_unit(surface, win_x, sill - 4)
        surface.fill(CONDUIT, (x + pier_w, top + 1, 1, win_h))
    elif ac_side == "right":
        _ac_unit(surface, win_x + win_w - 4, sill - 4)
        surface.fill(CONDUIT, (x + width - 1, top + 1, 1, win_h))


def _ribbon_window(surface, x0, x1, floor, rng):
    """Deeply recessed 5-pane horizontal ribbon window on 3F-5F over a portico."""
    top = _storey_top(floor)
    width = x1 - x0
    surface.fill(SOFFIT, (x0, top, width, 2))
    surface.fill(REVEAL, (x0, top + 2, 2, 6))
    surface.fill(FRAME, (x0 + 2, top + 2, width - 2, 6))
    panes = 5
    inner_x, inner_w = x0 + 3, max(5, width - 4)
    surface.fill(GLASS, (inner_x, top + 3, inner_w, 4))
    surface.fill(GLASS_DARK, (inner_x, top + 3, inner_w, 1))
    for i in range(panes):
        px = inner_x + (i * inner_w) // panes
        pw = max(1, ((i + 1) * inner_w) // panes - (i * inner_w) // panes)
        if rng.random() < 0.65:
            surface.fill(rng.choice(CURTAINS), (px, top + 4, pw, 3))
        if rng.random() < 0.5:
            surface.fill(GLASS_LIGHT, (px, top + 3, 1, 2))
        if i > 0:
            surface.fill(MULLION, (px, top + 3, 1, 4))
    surface.fill(TILE_LIGHT, (x0, top + 8, width, 1))
    surface.fill(SILL_SHADE, (x0, top + 9, width, 1))
    surface.fill(TILE_MID, (x0, top + 10, width, 2))


def _stair_slot(surface, x0, x1, rng):
    """Narrow full-height vertical stairwell recess with small square windows."""
    w = x1 - x0
    surface.fill(REVEAL, (x0, PARAPET, w, HEIGHT - PARAPET))
    surface.fill(SOFFIT, (x0, PARAPET, 1, HEIGHT - PARAPET))
    for floor in range(UPPER + 1):
        top = _storey_top(floor)
        surface.fill(TILE_MID, (x0, top + 8, w, 3))
        surface.fill(TILE_LIGHT, (x0, top + 8, w, 1))
        wx, ww = x0 + 1, max(2, w - 2)
        surface.fill(FRAME, (wx, top + 2, ww, 6))
        surface.fill(GLASS, (wx + 1, top + 3, max(1, ww - 2), 4))
        if rng.random() < 0.6:
            surface.fill(GLASS_LIGHT, (wx + 1, top + 3, 1, 2))


def _portico_cutout(surface, x0, x1, rng, *, primary=True):
    """Frame a double-width 2-storey recessed portico with 3F-5F ribbons above."""
    # Thick outer framing piers flanking the portico opening.
    for px in (x0, x1 - 3):
        surface.fill(TILE, (px, PARAPET, 3, HEIGHT - PARAPET))
        surface.fill(TILE_LIGHT, (px, PARAPET, 1, HEIGHT - PARAPET - 2))
        surface.fill(TILE_MID, (px + 2, PARAPET, 1, HEIGHT - PARAPET - 2))
    inner0, inner1 = x0 + 3, x1 - 3
    # 3F, 4F, 5F recessed 5-pane ribbon windows above the canopy slab.
    for floor in (4, 3, 2):
        _ribbon_window(surface, inner0, inner1, floor, rng)
    # Thick integral tiled concrete lintel/canopy beam at the 2F ceiling line.
    beam_y = PORTICO_TOP - 3
    surface.fill(TILE_LIGHT, (x0, beam_y, x1 - x0, 1))
    surface.fill(TILE, (x0, beam_y + 1, x1 - x0, 2))
    surface.fill(SOFFIT, (inner0, beam_y + 3, inner1 - inner0, 2))
    # Clear 1F-2F opening so the recessed inner portico shows through cleanly.
    surface.fill((0, 0, 0, 0), (inner0, PORTICO_TOP + 2, inner1 - inner0, HEIGHT - PORTICO_TOP - 2))
    # Two angled exterior floodlight arms mounted on the outer 1F portico piers.
    if primary:
        fy = _storey_top(0) - 2
        surface.fill("#8f9594", (x0 - 1, fy, 2, 2))
        surface.fill(TILE_LIGHT, (x0 - 1, fy, 1, 1))
        surface.fill("#8f9594", (x1 - 1, fy, 2, 2))
        surface.fill(TILE_LIGHT, (x1, fy, 1, 1))


def _portico_back(width, rng, *, primary=True):
    """Recessed 1F-2F back wall: 2F 5-pane window over 1F 6-pane glass storefront."""
    height = HEIGHT - PORTICO_TOP
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(PORTICO_WALL)
    wall.fill(PORTICO_DEEP, (0, 0, width, 3))

    # 2F 5-pane dark-bronze ribbon window inside the upper half of the portico.
    w2_top, w2_h = 4, 8
    wall.fill(FRAME, (1, w2_top, width - 2, w2_h))
    wall.fill(GLASS, (2, w2_top + 1, width - 4, w2_h - 2))
    wall.fill(GLASS_DARK, (2, w2_top + 1, width - 4, 1))
    for i in range(1, 5):
        mx = 2 + (i * (width - 4)) // 5
        wall.fill(MULLION, (mx, w2_top + 1, 1, w2_h - 2))
    wall.fill(GLASS_LIGHT, (3, w2_top + 2, max(2, width // 4), 1))
    # Concrete beam separating 2F window from 1F glass storefront.
    beam = w2_top + w2_h
    wall.fill(TILE_LIGHT, (0, beam, width, 1))
    wall.fill(PORTICO_WALL, (0, beam + 1, width, 3))
    wall.fill(PORTICO_DEEP, (0, beam + 4, width, 1))

    # 1F 6-pane dark-bronze glass storefront with central double glass doors.
    s_top = beam + 5
    s_h = max(6, height - s_top - 3)
    wall.fill(FRAME, (1, s_top, width - 2, s_h))
    wall.fill(DOOR_GLASS, (2, s_top + 1, width - 4, s_h - 1))
    for i in range(1, 6):
        mx = 2 + (i * (width - 4)) // 6
        wall.fill(MULLION, (mx, s_top + 1, 1, s_h - 1))
    # Transom bar across top of the 1F storefront.
    wall.fill(MULLION, (2, s_top + 2, width - 4, 1))
    # Central double doors: subtle sky reflection and red/blue safety stripes.
    mid = width // 2
    door_w = max(6, (width - 4) // 3)
    dx0 = mid - door_w // 2
    wall.fill(DOOR_REFLECT, (dx0 + 1, s_top + 3, max(1, door_w // 2 - 1), 2))
    wall.fill(STRIPE_RED, (dx0 + 1, s_top + s_h - 4, door_w - 2, 1))
    wall.fill(STRIPE_BLUE, (dx0 + 1, s_top + s_h - 3, door_w - 2, 1))
    wall.fill(FRAME, (mid, s_top + 2, 1, s_h - 2))
    wall.fill(RAIL, (mid - 1, s_top + s_h - 5, 1, 2))
    wall.fill(RAIL, (mid + 1, s_top + s_h - 5, 1, 2))
    # Two white spherical globe sconces at the upper inner corners of 1F portico.
    for gx in (2, width - 4):
        wall.fill(GLOBE, (gx, s_top, 2, 2))
    # Red recycling bin visible inside the right storefront pane of main entrance.
    if primary and width >= 18:
        wall.fill(RED_BIN, (width - 5, s_top + s_h - 4, 2, 3))
    return wall


def _west_wing_front(width, rng):
    """Real North primary facade (east bend on left -> west corner on right)."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _mosaic(wall, (0, 0, width, HEIGHT), rng)
    # Parapet coping highlight and subtle drip line.
    wall.fill(TILE_LIGHT, (0, 0, width, 2))
    wall.fill(TILE_STAIN, (0, PARAPET - 1, width, 1))

    # Narrow full-height vertical slot at the east bend join.
    _stair_slot(wall, 0, 4, rng)

    # 6 standard 3-pane window bays east of the main entrance (AC on left side).
    bay_w = 12
    for i in range(6):
        bx = 4 + i * bay_w
        for floor in range(UPPER + 1):
            _window_bay(wall, bx, bay_w, floor, "left", rng)

    # Double-width Main Entrance Portico (x = 76..106).
    p0, p1 = 76, 106
    _portico_cutout(wall, p0, p1, rng, primary=True)

    # 4 standard 3-pane window bays west of the main entrance (AC on right side).
    for i in range(4):
        bx = p1 + i * bay_w
        for floor in range(UPPER + 1):
            _window_bay(wall, bx, bay_w, floor, "right", rng)

    # NW full-height stairwell recess + solid mosaic-tiled west corner pier.
    slot_x0 = p1 + 4 * bay_w + 2
    slot_x1 = min(width - 6, slot_x0 + 6)
    _stair_slot(wall, slot_x0, slot_x1, rng)
    wall.fill(TILE_LIGHT, (slot_x1, PARAPET, 1, HEIGHT - PARAPET - 2))
    wall.fill(PLINTH, (slot_x1, HEIGHT - 4, width - slot_x1, 2))
    wall.fill(PLINTH_DARK, (slot_x1, HEIGHT - 2, width - slot_x1, 2))

    # Red twin fire department connection (消防送水口) + horizontal red standpipe
    # running west along the 1F base plinth right of the entrance ramp.
    pipe_x0, pipe_x1 = p1 + 4, min(width - 14, p1 + 36)
    wall.fill(FIRE_RED, (pipe_x0, HEIGHT - 3, pipe_x1 - pipe_x0, 1))
    wall.fill(FIRE_RED, (pipe_x0 + 2, HEIGHT - 5, 4, 3))
    wall.fill(FIRE_LIGHT, (pipe_x0 + 2, HEIGHT - 5, 1, 2))
    wall.fill(FIRE_LIGHT, (pipe_x0 + 4, HEIGHT - 5, 1, 2))

    return _lapped(wall), (p0 + 3, p1 - 3)


def _se_wing_front(width, rng):
    """Real Northeast secondary facade (SE corner on left -> bend on right)."""
    wall = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
    _mosaic(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(TILE_LIGHT, (0, 0, width, 2))
    wall.fill(TILE_STAIN, (0, PARAPET - 1, width, 1))

    # Solid pale-grey mosaic-tiled SE corner pier.
    pier_end = 10
    wall.fill(TILE_LIGHT, (0, 0, 2, HEIGHT - 2))
    wall.fill(PLINTH, (0, HEIGHT - 4, pier_end, 2))
    wall.fill(PLINTH_DARK, (0, HEIGHT - 2, pier_end, 2))

    # 3 standard 3-pane window bays SE of the secondary entrance (AC on left).
    bay_w = 15
    for i in range(3):
        bx = pier_end + i * bay_w
        for floor in range(UPPER + 1):
            _window_bay(wall, bx, bay_w, floor, "left", rng)

    # Double-width Secondary Entrance Portico (x = 55..91).
    p0, p1 = pier_end + 3 * bay_w, pier_end + 3 * bay_w + 36
    _portico_cutout(wall, p0, p1, rng, primary=False)

    # 4 standard 3-pane window bays NW of the secondary entrance (AC on right).
    for i in range(4):
        bx = p1 + i * bay_w
        for floor in range(UPPER + 1):
            _window_bay(wall, bx, bay_w, floor, "right", rng)

    # Transition pier & vertical trim into the deep bend alcove at v11.
    tail = p1 + 4 * bay_w
    if tail < width:
        wall.fill(TILE_LIGHT, (tail, PARAPET, 1, HEIGHT - PARAPET - 2))
        wall.fill(PLINTH, (tail, HEIGHT - 4, width - tail, 2))
        wall.fill(PLINTH_DARK, (tail, HEIGHT - 2, width - tail, 2))
        if width - tail >= 6:
            _stair_slot(wall, width - 4, width, rng)

    return _lapped(wall), (p0 + 3, p1 - 3)


def _bend_segment(width, kind, rng):
    """One segment of the obtuse central elbow (alcove, solid pier, or bay)."""
    wall = pygame.Surface((max(1, width), HEIGHT), pygame.SRCALPHA)
    _mosaic(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(TILE_LIGHT, (0, 0, width, 2))
    wall.fill(TILE_STAIN, (0, PARAPET - 1, width, 1))
    wall.fill(PLINTH, (0, HEIGHT - 4, width, 2))
    wall.fill(PLINTH_DARK, (0, HEIGHT - 2, width, 2))

    if kind == "alcove":
        # Deep 5-storey recessed vertical open alcove between SE Wing and bend.
        wall.fill(SOFFIT, (1, PARAPET, max(1, width - 2), HEIGHT - PARAPET))
        wall.fill(REVEAL, (max(1, width - 3), PARAPET, 2, HEIGHT - PARAPET - 2))
        wall.fill(PORTICO_DEEP, (1, HEIGHT - 4, max(1, width - 2), 4))
        for floor in range(UPPER + 1):
            top = _storey_top(floor)
            wall.fill(TILE_MID, (1, top + 8, max(1, width - 2), 2))
            wall.fill(FRAME, (2, top + 2, max(2, width - 5), 6))
            wall.fill(GLASS_DARK, (3, top + 3, max(1, width - 7), 4))
    elif kind == "pier":
        wall.fill(TILE_LIGHT, (0, PARAPET, 1, HEIGHT - PARAPET - 2))
        wall.fill(TILE_MID, (max(0, width - 2), PARAPET, 2, HEIGHT - PARAPET - 2))
    elif kind == "bays":
        count = max(1, round(width / 13))
        for i in range(count):
            x0 = round(i * width / count)
            x1 = round((i + 1) * width / count)
            for floor in range(UPPER + 1):
                _window_bay(wall, x0, x1 - x0, floor, "left" if i == 0 else "right", rng)
    elif kind == "bay_slot":
        bay_w = max(8, width - 5)
        for floor in range(UPPER + 1):
            _window_bay(wall, 0, bay_w, floor, "left", rng)
        _stair_slot(wall, bay_w, width, rng)
    return _lapped(wall)


def _notch_wall(width, rng):
    """Recessed inner stairwell wall inside the SE and West end notches."""
    wall = pygame.Surface((max(1, width), HEIGHT), pygame.SRCALPHA)
    _mosaic(wall, (0, 0, width, HEIGHT), rng)
    wall.fill(TILE_LIGHT, (0, 0, width, 2))
    wall.fill(PLINTH_DARK, (0, HEIGHT - 2, width, 2))
    if width >= 5:
        _stair_slot(wall, max(1, width // 2 - 2), min(width - 1, width // 2 + 3), rng)
    return _lapped(wall)


# -- Wing coordinate frame & direct native-pixel canvas ---------------------

class _WingFrame:
    """Local orthonormal plan frame (u along front edge, v inward into wing)."""
    def __init__(self, origin, along_target, inward_target):
        self.origin = pygame.Vector2(origin)
        self.ex = (pygame.Vector2(along_target) - self.origin).normalize()
        raw_v = pygame.Vector2(inward_target) - self.origin
        raw_v = raw_v - self.ex * raw_v.dot(self.ex)
        self.ev = raw_v.normalize()
        self.length = self.origin.distance_to(along_target)
        self.depth = abs((pygame.Vector2(inward_target) - self.origin).dot(self.ev))

    def to_native(self, u, v):
        return self.origin + self.ex * u + self.ev * v


class _ShuoDorm:
    def __init__(self, shape, main_ring, shed_ring, mask):
        self.shape = shape
        self.main_ring = main_ring
        self.shed_ring = shed_ring
        self.mask = mask
        self.rng = Random(seed_for((shape.id, "shuo-dorm")))

        w, h = mask.get_size()
        self.offset = pygame.Vector2(MARGIN, HEADROOM)
        self.ink = pygame.Surface((w + 2 * MARGIN, h + HEADROOM + MARGIN), pygame.SRCALPHA)
        self.world = pygame.Vector2(shape.bounds.topleft) * ART_SCALE - self.offset
        self.occluder = ("building", shape.id)
        self.props = []

        # Partition exact native mask into main 5F building vs 1F drying shed.
        self.main_mask, self.shed_mask = self._partition_masks(w, h)

        # Orthonormal local frames for each straight wing and the drying shed.
        self.se_wing = _WingFrame(main_ring[10], main_ring[11], main_ring[5])
        self.west_wing = _WingFrame(main_ring[16], main_ring[17], main_ring[0])
        self.shed_frame = _WingFrame(shed_ring[2], shed_ring[3], shed_ring[1])

    def _partition_masks(self, w, h):
        """Split ``self.mask`` into disjoint main and shed masks with exact union."""
        def poly_mask(ring):
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(surf, (255, 255, 255, 255),
                                [(round(p.x), round(p.y)) for p in ring])
            return pygame.mask.from_surface(surf)

        main_poly = poly_mask(self.main_ring)
        shed_poly = poly_mask(self.shed_ring)
        main_mask = pygame.Mask((w, h))
        shed_mask = pygame.Mask((w, h))
        for comp in self.mask.connected_components():
            if comp.overlap_area(shed_poly, (0, 0)) > comp.overlap_area(main_poly, (0, 0)):
                shed_mask.draw(comp, (0, 0))
            else:
                main_mask.draw(comp, (0, 0))
        return main_mask, shed_mask

    # -- Drawing primitives in native coordinates (px, py, z) ---------------

    def pt(self, p, z=0):
        return round(p.x + self.offset.x), round(p.y + self.offset.y - z)

    def face(self, color, points, z=0):
        pts = [self.pt(p, z) if not isinstance(p, tuple) or len(p) == 2
               else self.pt(pygame.Vector2(p[0], p[1]), p[2]) for p in points]
        pygame.draw.polygon(self.ink, color, pts)

    def poly3(self, color, verts):
        """Draw a 3D polygon from ``(Vector2, z)`` pairs."""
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

    def flush_wall(self, path, clip_mask=None, clip_z=HEIGHT):
        if clip_mask is not None:
            self.erase(clip_mask, clip_z)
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
            self._emit(rect, a.y + (b.y - a.y) * max(0.0, min(1.0, t)), "building-wall")
        self.ink.fill(0, bounds)

    def flush_roof(self, z):
        bounds = self.ink.get_bounding_rect()
        for y in range(bounds.top, bounds.bottom, 3):
            rect = pygame.Rect(bounds.left, y, bounds.w, min(3, bounds.bottom - y))
            box = self.ink.subsurface(rect).get_bounding_rect()
            if box:
                self._emit(rect, y + box.bottom + z, "building-roof")
        self.ink.fill(0, bounds)

    def flush_fixture(self, anchor_point):
        bounds = self.ink.get_bounding_rect()
        if bounds:
            self._emit(bounds, anchor_point.y + self.offset.y, "building-fixture")
            self.ink.fill(0, bounds)

    # -- Build pipeline -----------------------------------------------------

    def build(self):
        self._build_shed()
        self._build_end_notches()
        self._build_se_wing_wall()
        self._build_bend_walls()
        self._build_west_wing_wall()
        self._build_main_roof()
        self._build_rooftop_fixtures()
        return self.props

    # -- 1F Outdoor Clothes-Drying Shed (Ring 1, 曬衣場) ---------------------

    def _build_shed(self):
        s = self.shed_ring
        f = self.shed_frame
        # Open-sided concrete slab, round steel pipe posts and hanging laundry lines.
        self.poly3(SHED_SLAB, [(p, 0) for p in s])
        front_a, front_b = s[2], s[3]
        end_a, end_b = s[1], s[2]
        # Slender steel posts along the SE end and front eave.
        for a, b, count in ((end_a, end_b, 2), (front_a, front_b, 6)):
            for i in range(count + 1):
                p = a.lerp(b, i / count)
                self.line3(SHED_POST, p, 0, p, SHED_H - 1, 1)
        # Hanging clotheslines tucked beneath the corrugated roof eave.
        for line_v in (4, 10):
            p0, p1 = f.to_native(6, line_v), f.to_native(f.length - 8, line_v)
            self.line3("#5d6264", p0, SHED_H - 4, p1, SHED_H - 4, 1)
            for u in range(10, int(f.length) - 10, 9):
                gp = f.to_native(u, line_v)
                ux, uy = self.pt(gp, SHED_H - 4)
                self.ink.fill(self.rng.choice(LAUNDRY), (ux, uy, 3, 5))
        self.flush_wall([end_a, front_a, front_b], clip_mask=self.shed_mask, clip_z=SHED_H)

        # Single-pitch corrugated galvanized metal roof clipped strictly to shed_mask.
        self.stamp(self.shed_mask, SHED_H, SHED_METAL)
        for u in range(2, int(f.length) + 4, 4):
            a = f.to_native(u, -2)
            b = f.to_native(u, f.depth + 2)
            self.line3(SHED_RIB if (u // 4) % 2 else SHED_LIGHT, a, SHED_H, b, SHED_H, 1)
        # Metal rain gutter along the front lower eave.
        self.line3(SHED_GUTTER, front_a, SHED_H, front_b, SHED_H, 2)
        self.clip(self.shed_mask, SHED_H)
        self.stamp(rim(self.shed_mask, 0, 1), SHED_H, SHED_LIGHT)
        self.flush_roof(SHED_H)

    # -- Main 5-Storey Elevations -------------------------------------------

    def _build_end_notches(self):
        # SE end stairwell notch inner reveal (edge 6 -> 7).
        a, b = self.main_ring[6], self.main_ring[7]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = shade(_notch_wall(cols, self.rng), 0.94)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self.flush_wall([a, b], clip_mask=self.main_mask, clip_z=HEIGHT)

        # West end stairwell notch inner reveal (edge 20 -> 21).
        a, b = self.main_ring[20], self.main_ring[21]
        cols = round(b.x) - round(a.x)
        if cols > 0:
            wall = shade(_notch_wall(cols, self.rng), 0.88)
            self.sheet(wall, a, b, HEIGHT + LAP)
            self.flush_wall([a, b], clip_mask=self.main_mask, clip_z=HEIGHT)

    def _draw_portico_interior(self, frame, u0, u1, *, primary, light_scale):
        """Draw the recessed 2-storey portico back wall, jambs, signage, steps & ramp."""
        back_a = frame.to_native(u0, PORTICO_DEPTH)
        back_b = frame.to_native(u1, PORTICO_DEPTH)
        front_a = frame.to_native(u0, 0)
        front_b = frame.to_native(u1, 0)
        top_z = HEIGHT - PORTICO_TOP
        floor_z = 3

        # Recessed lobby floor & soffit.
        self.poly3(tone(STEP, light_scale), [
            (front_a, floor_z), (front_b, floor_z), (back_b, floor_z), (back_a, floor_z),
        ])
        # Back 1F-2F storefront + 2F 5-pane window.
        cols = max(1, round(back_b.x) - round(back_a.x))
        back_img = shade(_portico_back(cols, self.rng, primary=primary), light_scale)
        self.sheet(back_img, back_a, back_b, top_z)

        # Left (east/SE) inner jamb wall of the recessed portico.
        self.poly3(tone(PORTICO_WALL, light_scale * 0.86), [
            (front_a, floor_z), (back_a, floor_z), (back_a, top_z), (front_a, top_z),
        ])
        self.line3(tone(PORTICO_DEEP, light_scale), back_a, floor_z, back_a, top_z)

        # Right (west/NW) inner jamb wall.
        self.poly3(tone(PORTICO_WALL, light_scale * 0.78), [
            (front_b, floor_z), (back_b, floor_z), (back_b, top_z), (front_b, top_z),
        ])

        if primary:
            # Vertical dark-brown 3D "碩齋" calligraphy, wood "Dormitory Shuo" plaque,
            # and blue public payphone on the east (left) inner tiled jamb wall.
            mid_jamb = frame.to_native(u0 + 0.6, PORTICO_DEPTH * 0.42)
            sx, sy = self.pt(mid_jamb, 12)
            # "碩" and "齋" crisp vertical dark-brown 3D characters.
            self.ink.fill(SIGN_BROWN, (sx, sy - 6, 2, 3))
            self.ink.set_at((sx + 1, sy - 5), pygame.Color("#7d4d3a"))
            self.ink.fill(SIGN_BROWN, (sx, sy - 2, 2, 3))
            self.ink.set_at((sx + 1, sy - 1), pygame.Color("#7d4d3a"))
            # Rustic irregular wood plaque ("Dormitory Shuo") directly below.
            self.ink.fill(WOOD_PLAQUE, (sx, sy + 2, 3, 2))
            self.ink.fill(WOOD_LIGHT, (sx + 1, sy + 2, 1, 1))
            # Blue public payphone tucked inside below the plaque.
            px, py = self.pt(frame.to_native(u0 + 1.2, PORTICO_DEPTH * 0.72), 6)
            self.ink.fill(PAYPHONE, (px, py, 2, 3))
        else:
            # Stainless steel pipe handrail on the NW (right) inner wall of SE entrance.
            self.line3(RAIL_DARK, front_b, floor_z + 2, back_b, floor_z + 2, 1)
            self.line3(RAIL, front_b, floor_z + 3, back_b, floor_z + 3, 1)

    def _draw_portico_steps(self, frame, u0, u1, *, with_ramp, light_scale):
        """Four light-grey stone steps (plus washed-stone ramp on main entrance)."""
        ramp_split = u0 + (u1 - u0) * 0.70 if with_ramp else u1
        # Keep steps/ramp strictly within walker clearance (<= 4.5 px outward).
        for i in range(STEPS):
            z = 3.0 * (STEPS - i) / STEPS
            d0 = -1.1 * i
            d1 = -1.1 * (i + 1)
            a0, b0 = frame.to_native(u0, d0), frame.to_native(ramp_split, d0)
            a1, b1 = frame.to_native(u0, d1), frame.to_native(ramp_split, d1)
            self.poly3(tone(STEP, light_scale), [(a0, z), (b0, z), (b1, z), (a1, z)])
            self.line3(tone(STEP_LIGHT, light_scale), a1, z, b1, z)
            self.line3(tone(STEP_SHADE, light_scale), a1, max(0, z - 0.8), b1, max(0, z - 0.8))

        if with_ramp:
            # Smooth grey washed-stone concrete ramp without handrails on west side.
            ra0, rb0 = frame.to_native(ramp_split, 0), frame.to_native(u1, 0)
            ra1, rb1 = frame.to_native(ramp_split, -4.4), frame.to_native(u1, -4.4)
            self.poly3(tone(RAMP, light_scale), [(ra0, 3), (rb0, 3), (rb1, 0), (ra1, 0)])
            self.line3(tone(RAMP_LIGHT, light_scale), ra0, 3, ra1, 0)
            self.line3(tone(RAMP_DARK, light_scale), rb0, 3, rb1, 0)

    def _draw_bicycles(self, frame, positions):
        """Parked bicycles nose-in along the base plinth, within walker clearance."""
        for u, color in positions:
            p_back = frame.to_native(u, -1.0)
            p_front = frame.to_native(u, -4.2)
            for p in (p_back, p_front):
                ux, uy = self.pt(p, 0)
                self.ink.fill("#2c3135", (ux - 1, uy - 2, 3, 2))
                self.ink.set_at((ux, uy - 1), pygame.Color("#9ea4a6"))
            a, b = self.pt(p_back, 2), self.pt(p_front, 3)
            pygame.draw.line(self.ink, color, a, b, 1)
            self.ink.fill("#2a2d30", (a[0] - 1, a[1] - 1, 2, 1))
            self.ink.fill(RAIL_DARK, (b[0], b[1] - 2, 1, 2))
            self.ink.fill("#2a2d30", (b[0] - 1, b[1] - 2, 3, 1))

    def _build_se_wing_wall(self):
        a, b = self.main_ring[10], self.main_ring[11]
        cols = round(b.x) - round(a.x)
        wall, (p0, p1) = _se_wing_front(cols, self.rng)
        u0 = self.se_wing.length * (p0 / cols)
        u1 = self.se_wing.length * (p1 / cols)
        self._draw_portico_interior(self.se_wing, u0, u1, primary=False, light_scale=1.0)
        self.sheet(wall, a, b, HEIGHT + LAP)
        self._draw_portico_steps(self.se_wing, u0, u1, with_ramp=False, light_scale=1.0)
        self._draw_bicycles(self.se_wing, ((24, "#5c9eb8"), (33, "#c4453d"), (116, "#e3e5df")))
        self.flush_wall([a, b], clip_mask=self.main_mask, clip_z=HEIGHT)

    def _build_bend_walls(self):
        # Five obtuse elbow segments from SE Wing (v11) to West Wing (v16).
        specs = (
            (11, 12, "alcove", 0.98),
            (12, 13, "pier", 0.97),
            (13, 14, "bays", 0.95),
            (14, 15, "pier", 0.94),
            (15, 16, "bay_slot", 0.93),
        )
        for i0, i1, kind, light_scale in specs:
            a, b = self.main_ring[i0], self.main_ring[i1]
            cols = round(b.x) - round(a.x)
            if cols <= 0:
                continue
            seg = shade(_bend_segment(cols, kind, self.rng), light_scale)
            self.sheet(seg, a, b, HEIGHT + LAP)
        self.flush_wall([self.main_ring[i] for i in range(11, 17)],
                        clip_mask=self.main_mask, clip_z=HEIGHT)

    def _build_west_wing_wall(self):
        a, b = self.main_ring[16], self.main_ring[17]
        cols = round(b.x) - round(a.x)
        light_scale = 0.92
        wall, (p0, p1) = _west_wing_front(cols, self.rng)
        u0 = self.west_wing.length * (p0 / cols)
        u1 = self.west_wing.length * (p1 / cols)
        self._draw_portico_interior(self.west_wing, u0, u1, primary=True, light_scale=light_scale)
        self.sheet(shade(wall, light_scale), a, b, HEIGHT + LAP)
        self._draw_portico_steps(self.west_wing, u0, u1, with_ramp=True, light_scale=light_scale)
        self._draw_bicycles(
            self.west_wing,
            ((34, "#4f94b0"), (44, "#e6e8e4"), (62, "#b83b36"), (144, "#3b4247"), (156, "#d49a46")),
        )
        self.flush_wall([a, b], clip_mask=self.main_mask, clip_z=HEIGHT)

    # -- Main 5-Storey Roof (from Google Maps 2D/3D satellite) --------------

    def _wing_quad(self, frame, color, u0, u1, v0, v1, z=HEIGHT):
        pts = [
            frame.to_native(u0, v0), frame.to_native(u1, v0),
            frame.to_native(u1, v1), frame.to_native(u0, v1),
        ]
        self.poly3(color, [(p, z) for p in pts])

    def _build_main_roof(self):
        rng = self.rng
        # Dark charcoal-grey waterproofed roof deck.
        self.stamp(self.main_mask, HEIGHT, ROOF_DARK)

        # Weathered surface speckles & subtle expansion seams across both wings.
        for frame in (self.se_wing, self.west_wing):
            for _ in range(260):
                p = frame.to_native(rng.uniform(2, frame.length - 2),
                                    rng.uniform(3, frame.depth - 3))
                ux, uy = self.pt(p, HEIGHT)
                self.ink.fill(rng.choice((ROOF_MID, ROOF_SPECK, "#515453")),
                              (ux, uy, rng.randint(1, 3), 1))
            for u in range(16, int(frame.length), 24):
                self.line3(ROOF_SPECK, frame.to_native(u, 3), HEIGHT,
                           frame.to_native(u, frame.depth - 3), HEIGHT)

        # 1) Large pale-cream waterproofed rectangular patch on West Wing (central-east).
        self._wing_quad(self.west_wing, ROOF_CREAM, 36, 106, 6, 44)
        self._wing_quad(self.west_wing, ROOF_CREAM_LIGHT, 40, 102, 9, 38)
        for u in (58, 82):
            self.line3(ROOF_CREAM_SHADE, self.west_wing.to_native(u, 6), HEIGHT,
                       self.west_wing.to_native(u, 44), HEIGHT)

        # 2) Smaller pale-cream waterproofed rectangular patch near SE end of SE Wing.
        self._wing_quad(self.se_wing, ROOF_CREAM, 22, 60, 6, 42)
        self._wing_quad(self.se_wing, ROOF_CREAM_LIGHT, 25, 57, 9, 36)
        self.line3(ROOF_CREAM_SHADE, self.se_wing.to_native(41, 6), HEIGHT,
                   self.se_wing.to_native(41, 42), HEIGHT)

        # Cast shadows under rooftop penthouses and the SE Wing 5x3 gridded canopy.
        for frame, u0, u1, v0, v1, rise in self._fixture_specs():
            du, dv = rise * 0.45, rise * 0.55
            self._wing_quad(frame, GRID_SHADOW, u0 + du, u1 + du, v0 + dv, v1 + dv)

        # Clip cleanly to the exact 5F footprint and stamp continuous pale parapet.
        self.clip(self.main_mask, HEIGHT)
        self.stamp(rim(self.main_mask, 2, 3), HEIGHT, PARAPET_INNER)
        self.stamp(rim(self.main_mask, 0, 2), HEIGHT, COPING)
        self.stamp(rim(self.main_mask, 1, 2), HEIGHT, TILE_MID)
        self.flush_roof(HEIGHT)

    def _fixture_specs(self):
        """Plan boxes (frame, u0, u1, v0, v1, rise) for every major rooftop block."""
        return (
            # SE end small enclosed utility block with two dark vents.
            (self.se_wing, 5, 19, 15, 33, 7),
            # SE Wing mid-section 5-bay x 3-row gridded roof canopy/pergola.
            (self.se_wing, 64, 136, 8, 40, GRID_H),
            # Central-SE square stairhead / water-tank penthouse near bend.
            (self.se_wing, 141, 165, 13, 37, PENTHOUSE_H),
            # Central-West square stairhead / water-tank penthouse just past bend.
            (self.west_wing, 6, 28, 13, 37, PENTHOUSE_H),
            # West end square stairhead / utility penthouse with white roof cap.
            (self.west_wing, 165, 190, 14, 38, 9),
        )

    def _draw_box(self, frame, u0, u1, v0, v1, rise, *, top, front_c, side_c, edge=COPING):
        """A clean orthographic box aligned to a wing frame, rising above HEIGHT."""
        z0, z1 = HEIGHT, HEIGHT + rise
        p00 = frame.to_native(u0, v0)
        p10 = frame.to_native(u1, v0)
        p11 = frame.to_native(u1, v1)
        p01 = frame.to_native(u0, v1)
        # Draw whichever vertical sides face forward (+y outward).
        if p10.x > p00.x:
            self.poly3(front_c, [(p00, z0), (p10, z0), (p10, z1), (p00, z1)])
        if p00.x > p01.x:
            self.poly3(side_c, [(p01, z0), (p00, z0), (p00, z1), (p01, z1)])
        if p11.x > p10.x:
            self.poly3(side_c, [(p10, z0), (p11, z0), (p11, z1), (p10, z1)])
        self.poly3(top, [(p00, z1), (p10, z1), (p11, z1), (p01, z1)])
        if edge:
            for a, b in ((p00, p10), (p10, p11), (p11, p01), (p01, p00)):
                self.line3(edge, a, z1, b, z1)

    def _draw_gridded_canopy(self, frame, u0, u1, v0, v1, rise):
        """Signature 5-bay x 3-row gridded rooftop pergola/skylight on SE Wing."""
        z0, z1 = HEIGHT, HEIGHT + rise
        # Supporting posts along the near edge.
        for i in range(6):
            u = u0 + (u1 - u0) * i / 5
            p = frame.to_native(u, v0)
            self.line3(GRID_RIB, p, z0, p, z1, 1)
        # Dark outer frame and 5x3 pale translucent panels separated by dark ribs.
        self._wing_quad(frame, GRID_RIB, u0, u1, v0, v1, z=z1)
        bays, rows = 5, 3
        for bi in range(bays):
            bu0 = u0 + (u1 - u0) * bi / bays + 1.2
            bu1 = u0 + (u1 - u0) * (bi + 1) / bays - 1.2
            for ri in range(rows):
                rv0 = v0 + (v1 - v0) * ri / rows + 1.2
                rv1 = v0 + (v1 - v0) * (ri + 1) / rows - 1.2
                self._wing_quad(frame, GRID_PANEL if (bi + ri) % 2 else GRID_PANEL_LIGHT,
                                bu0, bu1, rv0, rv1, z=z1)
        # Crisp frame lines over the bays.
        for bi in range(bays + 1):
            u = u0 + (u1 - u0) * bi / bays
            self.line3(GRID_RIB, frame.to_native(u, v0), z1, frame.to_native(u, v1), z1)
        for ri in range(rows + 1):
            v = v0 + (v1 - v0) * ri / rows
            self.line3(GRID_RIB, frame.to_native(u0, v), z1, frame.to_native(u1, v), z1)

    def _draw_water_tank(self, point, base=HEIGHT):
        """Small cylindrical white/silver rooftop water tank."""
        ux, uy = self.pt(point, base)
        self.ink.fill(TANK_SHADE, (ux - 3, uy - 5, 6, 5))
        self.ink.fill(TANK, (ux - 3, uy - 6, 5, 5))
        self.ink.fill(TANK_LIGHT, (ux - 2, uy - 6, 3, 2))
        self.ink.fill("#747b7d", (ux - 3, uy - 1, 6, 1))

    def _build_rooftop_fixtures(self):
        se_end, grid_spec, se_pent, west_pent, west_end = self._fixture_specs()

        # 1) SE end utility block with two small dark rooftop vents.
        f, u0, u1, v0, v1, rise = se_end
        self._draw_box(f, u0, u1, v0, v1, rise, top=PENT_TOP, front_c=PENT_SIDE, side_c=PENT_SHADE)
        for dv in (5, 11):
            vx, vy = self.pt(f.to_native((u0 + u1) / 2, v0 + dv), HEIGHT + rise)
            self.ink.fill(ROOF_SPECK, (vx - 2, vy - 1, 4, 2))
        self.flush_fixture(f.to_native((u0 + u1) / 2, v0 - 2))

        # 2) Signature 5-bay x 3-row gridded rooftop canopy on mid-SE Wing.
        f, u0, u1, v0, v1, rise = grid_spec
        self._draw_gridded_canopy(f, u0, u1, v0, v1, rise)
        self.flush_fixture(f.to_native((u0 + u1) / 2, v0 - 2))

        # 3) Central-SE square stairhead / water-tank penthouse.
        f, u0, u1, v0, v1, rise = se_pent
        self._draw_box(f, u0, u1, v0, v1, rise, top=PENT_TOP, front_c=PENT_SIDE, side_c=PENT_SHADE)
        self._wing_quad(f, "#9f9d95", u0 + 4, u1 - 4, v0 + 4, v1 - 4, z=HEIGHT + rise)
        self.flush_fixture(f.to_native((u0 + u1) / 2, v0 - 2))

        # 4) Central-West square stairhead penthouse + twin cylindrical water tanks.
        f, u0, u1, v0, v1, rise = west_pent
        self._draw_box(f, u0, u1, v0, v1, rise, top=PENT_TOP, front_c=tone(PENT_SIDE, 0.92),
                       side_c=PENT_SHADE)
        self._wing_quad(f, "#9f9d95", u0 + 4, u1 - 4, v0 + 4, v1 - 4, z=HEIGHT + rise)
        self.flush_fixture(f.to_native((u0 + u1) / 2, v0 - 2))

        for du, dv in ((33, 14), (33, 27)):
            tp = self.west_wing.to_native(du, dv)
            self._draw_water_tank(tp)
            self.flush_fixture(self.west_wing.to_native(du, dv - 6))

        # 5) West end stairhead penthouse with small square white roof cap/hatch.
        f, u0, u1, v0, v1, rise = west_end
        self._draw_box(f, u0, u1, v0, v1, rise, top=PENT_TOP, front_c=tone(PENT_SIDE, 0.92),
                       side_c=PENT_SHADE)
        self._wing_quad(f, PENT_CAP, u0 + 6, u1 - 6, v0 + 6, v1 - 6, z=HEIGHT + rise)
        self.flush_fixture(f.to_native((u0 + u1) / 2, v0 - 2))
