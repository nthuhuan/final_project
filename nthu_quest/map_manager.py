"""Rasterize the authored campus layers and apply explicit traversal priorities."""
from dataclasses import dataclass
import math
import re
import xml.etree.ElementTree as ET

import pygame

from .map_assets import CAMPUS_MAP
from .art_types import RenderShape
from .portals import read_checkpoints
from .tree_species_art import TREE_LAYERS
from svgelements import (
    Path, Circle, Ellipse, Rect, SimpleLine, Polygon, Polyline, Matrix,
    Color, Close, Line, CubicBezier, QuadraticBezier,
)

LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"
SCALE = 0.25
MARKINGS = "路面標線"
# This selects layers only; their paint order comes from the SVG document.
MAP_LAYERS = frozenset({
    "打造未來的清華", "階梯", "小徑", "樹木", "停車位", "特別渲染",
    "buildings", "road", "草皮", "water", "山壁", "terrain", "圍欄障壁", "櫻花樹", "梅樹", "龍柏", "ATM",
    MARKINGS,
}) | TREE_LAYERS
CONSTRUCTION = "打造未來的清華"
BARRIERS = "圍欄障壁"
BRIDGE_PATH = "path149"
BRIDGE_RAILS = frozenset({"path150", "path151"})
WALKWAYS = {"階梯", "小徑", "road"}
OBSTACLES = {"山壁", "water", "buildings", "樹木", "櫻花樹", "梅樹", "龍柏", "ATM"} | TREE_LAYERS
SHAPES = {
    "rect": Rect, "circle": Circle, "ellipse": Ellipse,
    "line": SimpleLine, "polygon": Polygon, "polyline": Polyline,
}
DEFAULT_STYLE = {
    "fill": "black", "fill-rule": "nonzero", "fill-opacity": "1",
    "stroke": "none", "stroke-width": "1", "stroke-opacity": "1",
    "stroke-linecap": "butt", "stroke-linejoin": "miter",
    "stroke-miterlimit": "4", "stroke-dasharray": "none",
    "visibility": "visible", "color": "black",
}


@dataclass
class Landmark:
    name: str
    mask: pygame.Mask
    bounds: pygame.Rect
    entrance: pygame.Vector2 | None = None


def _number(value):
    return float(str(value).removesuffix("px"))


def _opacity(value):
    value = str(value)
    return max(0, min(1, float(value[:-1])/100 if value.endswith("%") else float(value)))


def _style(element, inherited):
    style = dict(inherited)
    declarations = {key: element.get(key) for key in (*DEFAULT_STYLE, "display", "opacity")
                    if element.get(key) is not None}
    for declaration in element.get("style", "").split(";"):
        if ":" in declaration:
            key, value = declaration.split(":", 1)
            declarations[key.strip()] = value.strip()
    style.update({key: value for key, value in declarations.items() if value != "inherit"})
    return style


def _elements(element, inherited=None, transform="", opacity=1):
    """Resolve inherited paints and nested transforms; ignore editor metadata."""
    style = _style(element, DEFAULT_STYLE if inherited is None else inherited)
    if style.get("display") == "none":
        return
    opacity *= _opacity(style.get("opacity", "1"))
    transform = f"{transform} {element.get('transform', '')}".strip()
    tag = element.tag.rsplit("}", 1)[-1]
    if tag in ("g", "svg"):
        child_style = {key: style[key] for key in DEFAULT_STYLE}
        for child in element:
            yield from _elements(child, child_style, transform, opacity)
    elif tag not in ("title", "desc", "metadata", "defs"):
        if style["visibility"] != "hidden" and opacity > 0:
            yield element, style, Matrix(transform), opacity


def _subpaths(shape, resolution=SCALE):
    """Sample in SVG coordinates, retaining open paths for stroked walkways."""
    for subpath in Path(shape).as_subpaths():
        points = []
        closed = False
        for segment in subpath:
            if segment.start is None:
                continue
            closed = isinstance(segment, Close)
            steps = (1 if isinstance(segment, (Line, Close)) else
                     max(1, math.ceil(segment.length(error=0.1) * resolution / 2)))
            for i in range(steps + 1):
                t = i / steps
                if isinstance(segment, (Line, Close)):
                    p = segment.start if i == 0 else segment.end
                elif isinstance(segment, CubicBezier):
                    p = ((1-t)**3 * segment.start + 3*(1-t)**2*t * segment.control1
                         + 3*(1-t)*t*t * segment.control2 + t**3 * segment.end)
                elif isinstance(segment, QuadraticBezier):
                    p = (1-t)**2 * segment.start + 2*(1-t)*t * segment.control + t*t * segment.end
                else:
                    p = segment.point(t)
                point = pygame.Vector2(p.x, p.y)
                if not points or point.distance_squared_to(points[-1]) > 1e-12:
                    points.append(point)
        if len(points) > 1 and points[0].distance_squared_to(points[-1]) < 1e-12:
            closed = True
            points.pop()
        if points:
            yield points, closed


def contours(shape):
    """Compatibility helper: flatten filled contours into game coordinates."""
    for points, _ in _subpaths(shape):
        if len(points) >= 3:
            yield [(round(p.x * SCALE), round(p.y * SCALE)) for p in points]


def _transform(points, matrix):
    return [((matrix.a*p.x + matrix.c*p.y + matrix.e)*SCALE,
             (matrix.b*p.x + matrix.d*p.y + matrix.f)*SCALE) for p in points]


def _oloo_lines(root):
    """Only single, open straight lines in the station layer describe parking rows."""
    for layer in root.findall("{*}g"):
        if layer.get("id") != "campus-oloo" and layer.get(LABEL) != "oloo 站點":
            continue
        for element, style, matrix, _ in _elements(layer, transform=root.get("transform", "")):
            tag = element.tag.rsplit("}", 1)[-1]
            if tag not in ("path", "line", "polyline") or style["stroke"] == "none":
                continue
            _, _, lines = _geometry(element, style, matrix, construction=True)
            if len(lines) == 1:
                points, closed = lines[0]
                if not closed and len(points) == 2:
                    yield tuple(points)


def _stroke_polygons(subpaths, width, style, resolution):
    """Outline strokes before transforming, including rotated/nonuniform scales."""
    half = width / 2
    cap, join = style["stroke-linecap"], style["stroke-linejoin"]
    sides = max(12, math.ceil(math.tau * half * resolution / 2))

    def disk(center):
        return [center + pygame.Vector2(math.cos(i*math.tau/sides),
                                        math.sin(i*math.tau/sides))*half for i in range(sides)]

    for points, closed in subpaths:
        if len(points) < 2:
            if cap == "round":
                yield disk(points[0])
            continue
        pairs = list(zip(points, points[1:] + (points[:1] if closed else [])))
        directions = [(b-a).normalize() for a, b in pairs]
        normals = [direction.rotate(90)*half for direction in directions]
        for (a, b), normal in zip(pairs, normals):
            yield [a+normal, b+normal, b-normal, a-normal]
        corners = range(len(points)) if closed else range(1, len(points)-1)
        for i in corners:
            point = points[i]
            if join == "round":
                yield disk(point)
                continue
            before, after = directions[i-1], directions[i % len(directions)]
            cross = before.cross(after)
            if abs(cross) < 1e-10:
                continue
            for sign in (-1, 1):
                a, b = point+normals[i-1]*sign, point+normals[i % len(normals)]*sign
                tip = a + before*((b-a).cross(after)/cross)
                if join == "miter" and tip.distance_to(point) <= half*_number(style["stroke-miterlimit"]):
                    yield [point, a, tip, b]
                else:
                    yield [point, a, b]
        if not closed:
            for point, direction in ((points[0], -directions[0]), (points[-1], directions[-1])):
                if cap == "round":
                    yield disk(point)
                elif cap == "square":
                    normal = direction.rotate(90)*half
                    yield [point+normal, point+normal+direction*half,
                           point-normal+direction*half, point-normal]


def _fill_mask(polygons, bounds, fill_rule="nonzero", union=False):
    surface = pygame.Surface(bounds.size, pygame.SRCALPHA)
    local = [[(x-bounds.x, y-bounds.y) for x, y in poly] for poly in polygons if len(poly) >= 3]
    if union or len(local) <= 1:
        for polygon in local:
            pygame.draw.polygon(surface, "white", polygon)
    else:
        # Scan all subpaths together. XOR alone incorrectly punches holes in
        # overlapping contours with the same winding under SVG's nonzero rule.
        starts = {}
        for polygon in local:
            for (x1, y1), (x2, y2) in zip(polygon, polygon[1:]+polygon[:1]):
                if y1 == y2:
                    continue
                slope = (x2-x1)/(y2-y1)
                first = max(0, math.ceil(min(y1, y2)-0.5))
                stop = min(bounds.height, math.ceil(max(y1, y2)-0.5))
                if first < stop:
                    starts.setdefault(first, []).append(
                        [stop, x1+(first+0.5-y1)*slope, slope, 1 if y2 > y1 else -1])
        active = []
        for y in range(bounds.height):
            active = [edge for edge in active if y < edge[0]]
            active.extend(starts.get(y, ()))
            winding, left = 0, 0
            for _, x, _, direction in sorted(active, key=lambda edge: edge[1]):
                inside = winding % 2 != 0 if fill_rule == "evenodd" else winding != 0
                if inside:
                    start, stop = max(0, math.ceil(left-0.5)), min(bounds.width-1, math.ceil(x-0.5)-1)
                    if start <= stop:
                        pygame.draw.line(surface, "white", (start, y), (stop, y))
                winding += direction
                left = x
            for edge in active:
                edge[1] += edge[2]
        for polygon in local:
            pygame.draw.lines(surface, "white", True, polygon)
    return pygame.mask.from_surface(surface)


def _geometry(element, style, matrix, construction=False, stroke_only=False):
    tag = element.tag.rsplit("}", 1)[-1]
    if tag == "path":
        shape = Path(element.get("d", ""))
    elif tag in SHAPES:
        attributes = {key: value for key, value in element.attrib.items()
                      if key in ("x", "y", "x1", "y1", "x2", "y2", "width", "height",
                                 "rx", "ry", "cx", "cy", "r", "points")}
        shape = SHAPES[tag](**attributes)
    else:
        raise ValueError(f"Unsupported SVG element: {tag} ({element.get('id')})")
    resolution = SCALE * max(math.hypot(matrix.a, matrix.b), math.hypot(matrix.c, matrix.d))
    subpaths = list(_subpaths(shape, resolution))
    fills = [_transform(points, matrix) for points, _ in subpaths if len(points) >= 3]
    if stroke_only or (not construction and style["fill"] == "none"):
        fills = []
    strokes = []
    if not construction and style["stroke"] != "none" and _number(style["stroke-width"]) > 0:
        if style["stroke-dasharray"] not in ("none", "0", "0, 0"):
            raise ValueError(f"Unsupported dashed stroke: {element.get('id')}")
        strokes = [_transform(poly, matrix) for poly in
                   _stroke_polygons(subpaths, _number(style["stroke-width"]), style, resolution)]
    lines = [(_transform(points, matrix), closed) for points, closed in subpaths]
    return fills, strokes, lines


def _close_road_pinholes(mask):
    """Fill only single pixels surrounded by road on all four sides."""
    neighbors = pygame.Mask(mask.get_size())
    neighbors.draw(mask, (1, 0))
    for offset in ((-1, 0), (0, 1), (0, -1)):
        neighbors = neighbors.overlap_mask(mask, offset)
    mask.draw(neighbors, (0, 0))


def _paint(surface, mask, bounds, color, opacity):
    color = Color(color)
    rgba = (color.red, color.green, color.blue, round(color.alpha*opacity))
    surface.blit(mask.to_surface(setcolor=rgba, unsetcolor=(0, 0, 0, 0)), bounds)


def _segments_intersect(start, end, a, b):
    """Include endpoint contact and collinear overlap for thin fence lines."""
    direction, fence = end-start, b-a
    cross = direction.cross(fence)
    offset = a-start
    epsilon = 1e-9
    if abs(cross) > epsilon:
        along = offset.cross(fence)/cross
        across = offset.cross(direction)/cross
        return -epsilon <= along <= 1+epsilon and -epsilon <= across <= 1+epsilon
    if abs(offset.cross(direction)) > epsilon:
        return False
    length = direction.length_squared()
    if length < epsilon:
        return False
    first, last = (a-start).dot(direction)/length, (b-start).dot(direction)/length
    return max(min(first, last), 0) <= min(max(first, last), 1)+epsilon


class CampusMap:
    def __init__(self, filename=None):
        filename = filename or CAMPUS_MAP
        with open(filename, "rb") as source:
            if source.read(80).startswith(b"version https://git-lfs"):
                raise ValueError("地圖尚未下載，請先執行 git lfs pull。")
        root = ET.parse(filename).getroot()
        viewbox = [float(v) for v in re.split(r"[\s,]+", root.attrib["viewBox"].strip())]
        if len(viewbox) != 4 or viewbox[:2] != [0, 0] or min(viewbox[2:]) <= 0:
            raise ValueError("This map loader expects a positive viewBox starting at 0,0.")
        self.size = (round(viewbox[2] * SCALE), round(viewbox[3] * SCALE))
        self.oloo_lines = tuple(_oloo_lines(root))
        self.checkpoints = read_checkpoints(root, self.size, "互動點")
        self.surface = pygame.Surface(self.size)
        self.surface.fill("white")
        self.walkable = pygame.Mask(self.size)
        terrain, obstacles, walkways, construction, barriers = (pygame.Mask(self.size) for _ in range(5))
        ground_walkways = pygame.Mask(self.size)
        self.collision_edges = {}
        self.barrier_lines = {}
        # Elevated rails never enter the ground collision mask or edge index.
        self.elevation = "ground"
        self.bridge_barrier_lines = {}
        self.bridge_collision_edges = {}
        self.bridge_walkable = pygame.Mask(self.size)
        bridge_rails = pygame.Mask(self.size)
        self.bridge_north = self.bridge_south = None
        self.bridge_portal = None
        self.landmarks = {}
        self.atms = {}
        self.render_shapes = []
        self.shape_count = 0
        # SVG paints siblings in document order: later layers cover earlier
        # ones. Keep each layer in place, including repeated layer names.
        layers = [(layer.get(LABEL), layer) for layer in root.findall("{*}g")
                  if layer.get(LABEL) in MAP_LAYERS]
        self.layer_order = tuple(kind for kind, _ in layers)  # Back to front.
        self.layer_counts = {kind: 0 for kind, _ in layers}
        root_style = _style(root, DEFAULT_STYLE)
        inherited = {key: root_style[key] for key in DEFAULT_STYLE}
        for kind, layer in layers:
            for element, style, matrix, opacity in _elements(
                    layer, inherited, root.get("transform", ""), _opacity(root_style.get("opacity", "1"))):
                fills, strokes, lines = _geometry(element, style, matrix,
                                                  kind == CONSTRUCTION, kind == BARRIERS)
                polygons = fills + strokes
                if not polygons:
                    continue
                xs = [x for poly in polygons for x, _ in poly]
                ys = [y for poly in polygons for _, y in poly]
                bounds = pygame.Rect(math.floor(min(xs)), math.floor(min(ys)),
                                     math.ceil(max(xs))-math.floor(min(xs))+1,
                                     math.ceil(max(ys))-math.floor(min(ys))+1)
                bounds = bounds.clip(pygame.Rect((0, 0), self.size))
                if not bounds.width or not bounds.height:
                    continue
                fill = _fill_mask(fills, bounds, style["fill-rule"])
                stroke = _fill_mask(strokes, bounds, union=True)
                mask = fill.copy()
                mask.draw(stroke, (0, 0))
                if kind == "road":
                    # Diagonal raster seams can otherwise snag a collision
                    # disk. Apply before barriers and construction exclusions.
                    _close_road_pinholes(mask)
                identifier = element.get("id", "")
                bridge_rail = kind == BARRIERS and identifier in BRIDGE_RAILS
                bridge_deck = kind == "小徑" and identifier == BRIDGE_PATH
                if bridge_deck:
                    self.bridge_walkable.draw(mask, bounds.topleft)
                    endpoints = [pygame.Vector2(point) for points, _ in lines
                                 for point in (points[0], points[-1]) if points]
                    if endpoints:
                        self.bridge_north = min(endpoints, key=lambda point: point.y)
                        self.bridge_south = max(endpoints, key=lambda point: point.y)
                render_mask, render_fills = mask, fills
                if kind == "特別渲染":
                    # The stadium's authoring rectangle is stroke-only. Its
                    # interior still describes the full decorative venue.
                    render_fills, _, _ = _geometry(element, style, matrix, construction=True)
                    render_mask = _fill_mask(render_fills, bounds, style["fill-rule"])
                self.render_shapes.append(RenderShape(
                    element.get("id", f"shape-{self.shape_count}"), kind,
                    element.get(LABEL, element.get("id", "")), bounds.copy(), render_mask,
                    tuple(lines), tuple(render_fills)))
                if kind == CONSTRUCTION:
                    _paint(self.surface, mask, bounds, "white", 1)
                    construction.draw(mask, bounds.topleft)
                else:
                    if fills:
                        color = style["color"] if style["fill"] == "currentColor" else style["fill"]
                        _paint(self.surface, fill, bounds, color, opacity*_opacity(style["fill-opacity"]))
                    if strokes:
                        color = style["color"] if style["stroke"] == "currentColor" else style["stroke"]
                        _paint(self.surface, stroke, bounds, color, opacity*_opacity(style["stroke-opacity"]))
                    if kind in OBSTACLES:
                        obstacles.draw(mask, bounds.topleft)
                    elif kind in WALKWAYS:
                        walkways.draw(mask, bounds.topleft)
                        if not bridge_deck:
                            ground_walkways.draw(mask, bounds.topleft)
                    elif kind == BARRIERS:
                        if bridge_rail:
                            bridge_rails.draw(stroke, bounds.topleft)
                        else:
                            barriers.draw(stroke, bounds.topleft)
                        for points, closed in lines:
                            self._index_edges([points], self.bridge_barrier_lines if bridge_rail
                                              else self.barrier_lines, closed)
                    elif kind == "terrain":
                        terrain.draw(fill, bounds.topleft)
                if kind in OBSTACLES | WALKWAYS | {CONSTRUCTION, BARRIERS, "terrain"}:
                    self._index_edges(polygons, self.bridge_collision_edges if bridge_rail or bridge_deck
                                      else self.collision_edges)
                if kind == "buildings":
                    name = element.get(LABEL, element.get("id"))
                    self.landmarks[name] = Landmark(name, mask, bounds)
                elif kind == "ATM":
                    name = element.get(LABEL, element.get("id"))
                    self.atms[name] = Landmark(name, mask, bounds)
                self.shape_count += 1
                self.layer_counts[kind] += 1
        # Traversal is independent of paint order: roads can cross buildings
        # even when a building is visually above the road. Construction and
        # fences still block roads, and no layer can make terrain's exterior walkable.
        if not terrain.count():
            raise ValueError("地圖缺少有效的 terrain 範圍。")
        self.terrain_mask = terrain
        self.construction_mask = construction
        self.walkway_mask = walkways
        self.walkable.draw(terrain, (0, 0))
        self.walkable.erase(obstacles, (0, 0))
        # The elevated deck suppresses decorative forest but cannot turn the
        # mountain beneath it into a ground-level path.
        self.walkable.draw(ground_walkways, (0, 0))
        self.walkable.erase(construction, (0, 0))
        self.walkable.erase(barriers, (0, 0))
        self.walkable = self.walkable.overlap_mask(terrain, (0, 0))
        for checkpoint in self.checkpoints.values():
            if checkpoint.name == "風雲樓2" and self.bridge_north is not None:
                self.bridge_portal = checkpoint
                self.bridge_walkable.draw(checkpoint.mask, checkpoint.bounds.topleft)
        self.bridge_walkable.erase(construction, (0, 0))
        self.bridge_walkable.erase(barriers, (0, 0))
        self.bridge_walkable = self.bridge_walkable.overlap_mask(terrain, (0, 0))
        self.bridge_entry_support = self.walkable.copy()
        self.bridge_entry_support.draw(self.bridge_walkable, (0, 0))
        self.bridge_walkable.erase(bridge_rails, (0, 0))
        self.navigation_mask = self.walkable.copy()
        self.navigation_mask.draw(self.bridge_walkable, (0, 0))
        for name in ("新齋", "第四綜合大樓"):
            if name in self.landmarks:
                landmark = self.landmarks[name]
                landmark.entrance = self.find_entrance(landmark)
        if "郵局" in self.atms:
            atm = self.atms["郵局"]
            atm.entrance = self.find_entrance(atm, radius=3, nearest=True)
        from .road_navigation import RoadNetwork
        self.road_network = RoadNetwork.from_svg(root, self)

    def bridge_coordinate(self, position):
        """Longitudinal distance from the upper-road entrance toward Fengyun."""
        if getattr(self, "bridge_north", None) is None:
            return -math.inf
        direction = (self.bridge_south-self.bridge_north).normalize()
        return (pygame.Vector2(position)-self.bridge_north).dot(direction)

    def movement_elevation(self, start, end):
        """Predict a gate crossing without mutating collision state."""
        if getattr(self, "bridge_north", None) is None:
            return "ground"
        before, after = self.bridge_coordinate(start), self.bridge_coordinate(end)
        level = getattr(self, "elevation", "ground")
        if level == "bridge":
            if after < -1:
                return "ground"
        elif before <= 1 and after > 1:
            # Crossing the north gate is the only ground-to-deck connection.
            direction = (self.bridge_south-self.bridge_north).normalize()
            lateral = abs((pygame.Vector2(end)-self.bridge_north).cross(direction))
            point = tuple(map(round, end))
            if (lateral <= 5 and 0 <= point[0] < self.size[0] and 0 <= point[1] < self.size[1]
                    and self.bridge_walkable.get_at(point)):
                return "bridge"
        return level

    def update_elevation(self, start, end):
        """Commit height changes only after movement succeeds, never during probes."""
        self.elevation = self.movement_elevation(start, end)
        return self.elevation

    def _index_edges(self, polygons, index=None, closed=True):
        index = self.collision_edges if index is None else index
        for polygon in polygons:
            for a, b in zip(polygon, polygon[1:]+(polygon[:1] if closed else [])):
                if pygame.Vector2(a).distance_squared_to(b) < 1e-12:
                    continue
                edge = (pygame.Vector2(a), pygame.Vector2(b))
                for gy in range(max(0, math.floor((min(a[1], b[1])-16)/64)),
                                min((self.size[1]-1)//64, math.floor((max(a[1], b[1])+16)/64))+1):
                    for gx in range(max(0, math.floor((min(a[0], b[0])-16)/64)),
                                    min((self.size[0]-1)//64, math.floor((max(a[0], b[0])+16)/64))+1):
                        index.setdefault((gx, gy), []).append(edge)

    def _walkable_pixel(self, position, elevation=None):
        x, y = round(position[0]), round(position[1])
        if not (0 <= x < self.size[0] and 0 <= y < self.size[1]):
            return False
        level = getattr(self, "elevation", "ground") if elevation is None else elevation
        if level == "entrance":
            return self.bridge_entry_support.get_at((x, y))
        if level == "bridge" and self.bridge_coordinate((x, y)) > 0:
            return self.bridge_walkable.get_at((x, y))
        return self.walkable.get_at((x, y))

    def wall_normal(self, position, radius, direction=None):
        """Find a nearby boundary that actually opposes this movement.

        At a corner the nearest wall can be behind the player.  Only a wall
        being pushed into may constrain the input; roads still remove inactive
        boundaries independently of the SVG's paint order.
        """
        position = pygame.Vector2(position)
        portal = getattr(self, "bridge_portal", None)
        if getattr(self, "elevation", "ground") == "ground" and portal is not None:
            offset = portal.center-position
            if (1e-12 < offset.length_squared() < (radius+8)**2
                    and not portal.touches(position, radius)):
                normal = offset.normalize()
                if ((direction is None or normal.dot(direction) > 1e-10)
                        and portal.touches(position+normal*3, radius)):
                    return normal
        cell = (int(position.x)//64, int(position.y)//64)
        edges = [(edge, False) for edge in getattr(self, "collision_edges", {}).get(cell, ())]
        edges.extend((edge, True) for edge in getattr(self, "barrier_lines", {}).get(cell, ()))
        if getattr(self, "elevation", "ground") == "bridge":
            edges.extend((edge, False) for edge in self.bridge_collision_edges.get(cell, ()))
            edges.extend((edge, True) for edge in self.bridge_barrier_lines.get(cell, ()))
        nearest_distance = (radius + 3)**2
        nearest = None
        for (start, end), fence in edges:
            along = end - start
            fraction = max(0, min(1, (position-start).dot(along)/along.length_squared()))
            contact = start + along*fraction
            offset = contact - position
            distance = offset.length_squared()
            if 1e-12 < distance < nearest_distance:
                across = along.rotate(90).normalize()*1.5
                if not fence and self._walkable_pixel(contact+across) == self._walkable_pixel(contact-across):
                    continue
                normal = offset.normalize()
                if direction is not None and normal.dot(direction) <= 1e-10:
                    continue
                approach = position + normal * 3
                if self.can_move(position, approach, radius):
                    continue
                nearest_distance = distance
                nearest = normal
        return nearest

    def can_stand(self, position, radius=5):
        if self._stand_at_level(position, radius):
            return True
        if getattr(self, "elevation", "ground") == "ground" and self._at_bridge_gate(position):
            # A collision disk straddles the upper road and the deck before
            # its center crosses the height gate. Only this short entrance
            # apron may use the deck; the hillside below the span stays solid.
            return self._stand_at_level(position, radius, "entrance")
        return False

    def _at_bridge_gate(self, position):
        if getattr(self, "bridge_north", None) is None:
            return False
        coordinate = self.bridge_coordinate(position)
        if not -4 <= coordinate <= 1:
            return False
        direction = (self.bridge_south-self.bridge_north).normalize()
        return abs((pygame.Vector2(position)-self.bridge_north).cross(direction)) <= 5

    def _stand_at_level(self, position, radius, elevation=None):
        x, y = round(position[0]), round(position[1])
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx*dx + dy*dy > radius*radius:
                    continue
                px, py = x+dx, y+dy
                if not (0 <= px < self.size[0] and 0 <= py < self.size[1]):
                    return False
                if not self._walkable_pixel((px, py), elevation):
                    return False
        return True

    def can_move(self, start, end, radius=5):
        """Check the swept move so narrow fences and terrain gaps cannot be skipped."""
        start, end = pygame.Vector2(start), pygame.Vector2(end)
        level = getattr(self, "elevation", "ground")
        entering = level == "ground" and self.movement_elevation(start, end) == "bridge"
        supported = (self._stand_at_level(end, radius, "bridge") if entering else
                     self.can_stand(end, radius))
        if not supported:
            return False
        for gy in range(math.floor(min(start.y, end.y)/64), math.floor(max(start.y, end.y)/64)+1):
            for gx in range(math.floor(min(start.x, end.x)/64), math.floor(max(start.x, end.x)/64)+1):
                for a, b in getattr(self, "barrier_lines", {}).get((gx, gy), ()):
                    if _segments_intersect(start, end, a, b):
                        return False
                if level == "bridge" or entering:
                    for a, b in self.bridge_barrier_lines.get((gx, gy), ()):
                        if _segments_intersect(start, end, a, b):
                            return False
        steps = max(1, math.ceil(start.distance_to(end)*2))
        portal = getattr(self, "bridge_portal", None)
        entering_portal = (level == "ground" and not entering and portal is not None and
                           not portal.touches(start, radius))
        for step in range(steps+1):
            point = start.lerp(end, step/steps)
            # Ground-level movement cannot activate a landing on the upper
            # deck. Direct safe_spawn placement remains compatible with tools
            # and legacy portal callers that do not carry movement history.
            if entering_portal and portal.touches(point, radius):
                return False
            if entering and self.bridge_coordinate(point) > 1:
                if not self._stand_at_level(point, radius, "bridge"):
                    return False
            elif not self.can_stand(point, radius):
                return False
        return True

    def find_entrance(self, landmark, radius=9, nearest=False):
        """Choose a walkable approach; the SVG has no real door metadata."""
        candidates = []
        rect = landmark.bounds
        for y in range(rect.top-14, rect.bottom+15, 3):
            for x in range(rect.left-14, rect.right+15, 3):
                if not self.can_stand((x, y), radius=radius):
                    continue
                nearby = landmark.mask.overlap(pygame.Mask((29, 29), fill=True),
                                               (x-14-rect.x, y-14-rect.y))
                if nearby:
                    candidates.append(pygame.Vector2(x, y))
        if not candidates:
            raise ValueError(f"No accessible approach found for {landmark.name}")
        preferred = rect.center if nearest else (rect.centerx, rect.bottom+12)
        return min(candidates, key=lambda p: p.distance_squared_to(preferred))
