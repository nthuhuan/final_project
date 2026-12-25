"""The 1993 gym beside the plum garden, in native campus pixels.

Facade: https://www.lib.nthu.edu.tw/events/2025/history/image/startingline_14.jpg
Entrance: https://www.walkerland.com.tw/article/view/380330
Roof layout: NLSC PHOTO2 orthophoto, north towards screen bottom right.
"""
import pygame

from ..art_types import ART_SCALE, Prop


HEIGHT = 62
TILE = "#e3e4db"
LIGHT = "#fff7df"
INK = "#273644"


def _windows(wall, x, width, side):
    """Recessed glazing with bevelled reveals and a reflected tree line."""
    right = x+width
    pygame.draw.polygon(wall, "#868e95", [(x-2, 10), (x+1, 7), (right-1, 7),
                                          (right+2, 10), (right+2, 38), (x-2, 38)])
    pygame.draw.polygon(wall, "#586571", [(x-2, 10), (x+1, 7), (right-1, 7),
                                          (right+2, 10)])
    wall.fill(INK, (x, 10, width, 28))
    sky, blue, dark = (("#8db5c8", "#5c85a3", "#425e73") if side else
                       ("#b2d6e1", "#719bc3", "#476780"))
    for i in range(1, width-1):
        if i % 4 == 0:
            continue
        u = x+i
        wall.fill(blue, (u, 12, 1, 25))
        wall.fill(sky, (u, 12, 1, 4+(u//5) % 4))
        wall.fill(sky, (u, 16+(2*u) % 13, 1, 2))
        tree = 3+(u//3*7+u//5) % 7
        wall.fill(dark, (u, 37-tree, 1, tree))
    for y in (16, 23, 30):
        wall.fill("#354859", (x, y, width, 1))
    wall.fill(LIGHT if not side else TILE, (x-2, 38, width+4, 1))
    wall.fill("#848e92", (x-2, 39, width+4, 1))
    wall.fill(INK, (x-1, 46, width+2, 12))
    for u in range(x, right-1, 4):
        wall.fill("#56717e", (u, 48, 3, 9))
        wall.fill("#91aaa9", (u, 49, 3, 1))
    wall.fill(TILE, (x-1, 58, width+2, 1))


def _facade(corner, width):
    # The texture is indexed by screen column. Shear it down to the actual
    # wall foot below, including the round stairwell half way along the side.
    wall = pygame.Surface((width, HEIGHT))
    wall.fill(TILE)
    wall.fill("#b6bfc0", (0, 0, corner, HEIGHT))
    for y in (4, 43, 60):
        wall.fill("#a1a9a9", (0, y, width, 1))
    for x in range(4, width, 5):
        wall.fill("#adb6b7" if x < corner else "#d8d9d1", (x, 6, 1, 35))
    for x in (6, 31, 56, 118, 143, 168):
        _windows(wall, x, 17, True)
    for bay in range(5):
        _windows(wall, corner+6+28*bay, 21, False)
    for x, w, color in ((79, 30, "#819095"), (82, 23, "#b9c2c0"),
                        (87, 14, TILE), (91, 5, LIGHT)):
        wall.fill(color, (x, 0, w, HEIGHT))
    for y in (10, 26, 42):
        wall.fill("#4a6272", (87, y, 13, 6))
        for x in (88, 92, 96):
            wall.fill("#84aaba", (x, y+1, 3, 4))
    # Recessed sliding doors and the pink LED message below the canopy.
    center = corner+72
    wall.fill(INK, (center-15, 39, 31, 23))
    for x in range(center-14, center+14, 5):
        wall.fill("#608488", (x, 51, 4, 10))
        wall.fill("#acc4b4", (x, 51, 4, 3))
    for x in range(center-11, center+11, 3):
        wall.fill("#ff88a8", (x, 46, 2, 3))
        wall.set_at((x, 47), "#fff0dc")
        wall.set_at((x+1, 47), "#893b62")
    wall.fill("#717b7b", (0, HEIGHT-1, width, 1))
    return wall


def _roof(size, ring, point):
    roof = pygame.Surface(size, pygame.SRCALPHA)
    outline = [(round(p.x), round(p.y)) for p in ring]
    pygame.draw.polygon(roof, "#777d84", outline)

    def patch(color, x, d, w, h, z=0):
        pygame.draw.polygon(roof, color, [point(x, d, z), point(x+w, d, z),
                                         point(x+w, d+h, z), point(x, d+h, z)])

    def line(color, x, d, dx, dd):
        pygame.draw.line(roof, color, point(x, d), point(x+dx, d+dd))

    for x in range(12, 187, 20):
        line("#6e757d", x, 5, 0, 288)
    for d in range(10, 296, 24):
        line("#85898c", 5, d, 177, 0)
    # Inside faces of the parapet and the narrow service channels.
    patch("#59606b", 2, 3, 182, 4)
    patch("#606772", 181, 3, 4, 292)
    for x in (50, 137):
        line("#59616b", x+1, 9, 0, 263)
        line("#abaea7", x, 9, 0, 263)

    # Solar arrays in staggered banks, with maintenance aisles and a break
    # around the three red housings. Keep the panel grid below trim contrast.
    def panels(x, d, w, h):
        patch("#4a515e", x+2, d-3, w, h+2)
        patch("#293d56", x, d, w, h)
        for row in range(0, h, 10):
            patch("#38536c" if row % 20 else "#3e5b76", x, d+row, w, 8)
            line("#607f92", x, d+row+1, w, 0)
            glint = (d+x+row//2) % (w-8)
            patch("#547791", x+glint, d+row+2, 6, 5)
        for col in range(0, w+1, 8):
            line("#5d7589", x+col, d, 0, h)
        line("#92a8af", x, d+h, w, 0)
        line("#9caeb1", x, d, 0, h)

    for d in (44, 80, 116, 152, 188):
        panels(142, d, 40, 30)
        panels(101, d, 32, 30)
        if d < 188:
            panels(54, d, 32, 30)
        if d >= 80:
            panels(7, d, 40, 30)
    panels(101, 224, 32, 30)
    panels(142, 224, 40, 20)
    panels(8, 282, 80, 10)
    panels(100, 282, 80, 10)
    line("#abaea7", 93, 29, 0, 245)
    for d in range(30, 276, 18):
        patch("#494f5a", 91, d-2, 6, 6)
        patch("#8db1b7", 91, d, 5, 5, 1)
        patch("#c5d8cc", 91, d, 4, 4, 2)
    for x, d, w, h in ((17, 18, 13, 29), (138, 25, 30, 12),
                       (19, 236, 13, 28), (139, 256, 29, 12)):
        patch("#555963", x, d-5, w+6, h+6)
        patch("#a4a299", x, d, w, h)
        patch("#dedac5", x, d, w, h, 5)
        patch("#57616a", x+2, d+2, w-4, h-4, 5)
        for i in range(4, max(w, h)-3, 4):
            if w > h:
                patch("#979e9e", x+i, d+2, 1, h-4, 5)
            else:
                patch("#979e9e", x+2, d+i, w-4, 1, 5)
    for d in (188, 199, 210):
        patch("#454755", 57, d-2, 24, 9)
        patch("#814d46", 57, d, 21, 8, 2)
        patch("#c77257", 57, d, 21, 7, 5)
        patch("#efad7b", 57, d+5, 21, 1, 5)
    pygame.draw.lines(roof, "#535e67", True, outline, 5)
    pygame.draw.lines(roof, TILE, True, outline, 3)
    pygame.draw.lines(roof, LIGHT, True, outline)
    return roof


def _entrance(walls, point):
    # The projecting white canopy, its shadowed fascia and the low handrails.
    def at(x, d, z=0):
        return point(x, d, z-HEIGHT)

    for z, color in ((23, INK), (24, "#a5a9a5"), (27, TILE), (28, LIGHT)):
        pygame.draw.polygon(walls, color, [at(x, d, z) for x, d in
                                          ((73, 0), (73, -4), (94, -6), (115, -4), (115, 0))])
    pygame.draw.polygon(walls, "#a8aeaa", [at(79, 0), at(79, -7), at(109, -7), at(109, 0)])
    for x in (79, 109):
        for d in (0, -7):
            pygame.draw.line(walls, INK, at(x, d), at(x, d, 5))
        pygame.draw.line(walls, LIGHT, at(x, 0, 5), at(x, -7, 5))
    # A potted palm next to the glass doors.
    x, y = at(70, -1)
    walls.fill("#81574c", (x-3, y-5, 7, 6))
    walls.fill("#df976f", (x-4, y-5, 8, 2))
    for dx, rise in ((-6, 4), (5, 6), (-2, 9), (3, 8), (7, 3), (-5, 7)):
        stem = [(x, y-5), (x+dx//2, y-5-rise), (x+dx, y-3-rise)]
        pygame.draw.lines(walls, "#345946", False, stem, 3)
        pygame.draw.lines(walls, "#90b25d", False, stem)


def gymnasium_props(shape, rings):
    if len(rings) != 1:
        return []
    ring = rings[0]
    front = max(ring, key=lambda p: p.y)
    right = max(ring, key=lambda p: p.x)
    left = min(ring, key=lambda p: p.x)
    back = min(ring, key=lambda p: p.y)
    if any(p.distance_to(expected) > 2 for p, expected in (
            (front, (194, 351)), (right, (338, 232)), (left, (1, 118)), (back, (146, 0)))):
        return []
    # Trace the two visible walls left to right, regardless of path winding.
    if sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1])) > 0:
        ring = ring[::-1]
    start = ring.index(left)
    ring = ring[start:]+ring[:start]
    across, inward = (right-front)/188, (left-front)/302

    def point(x, d, z=0):
        p = front+across*x+inward*d
        return round(p.x), round(p.y-z)

    size = shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE
    roof = _roof(size, ring, point)
    facade = _facade(round(front.x), size[0])
    props = []
    ox, oy = shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE

    def emit(source, area, foot, kind):
        rect = source.subsurface(area).get_bounding_rect().move(area.topleft)
        if rect:
            props.append(Prop(source.subsurface(rect).copy(), rect.move(ox, oy-HEIGHT),
                              (oy+foot)/ART_SCALE, kind, ("building", shape.id)))

    # The far stairwell projects into the same columns as the front doors.
    # Keep its visible lip separate so it cannot set the depth of the lobby.
    split = ring.index(right)
    for is_front, chain in ((True, ring[:split+1]), (False, ring[split:]+[left])):
        walls = pygame.Surface((size[0], size[1]+HEIGHT+10), pygame.SRCALPHA)
        feet = {}
        for a, b in zip(chain, chain[1:]):
            for x in range(round(a.x), round(b.x)):
                foot = round(a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x))
                feet[x] = foot
                walls.blit(facade, (x, foot+1), (x, 0, 1, HEIGHT))
        if is_front:
            _entrance(walls, point)
        walls.blit(roof, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        # Stop a strip early where the near stairwell steps out of the wall.
        x = 0
        while x < size[0]:
            if x not in feet:
                x += 1
                continue
            end = x+1
            while end < x+5 and end in feet and abs(feet[end]-feet[x]) <= 6:
                end += 1
            emit(walls, pygame.Rect(x, 0, end-x, walls.get_height()),
                 feet[(x+end)//2], "building-wall")
            x = end
    for y in range(0, size[1], 3):
        row = pygame.Rect(0, y, size[0], min(3, size[1]-y))
        emit(roof, row, row.bottom, "building-roof")
    return props
