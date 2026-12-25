"""Cached SVG anchor graph with continuous, curve-preserving road routes.

Only authored anchors join roads. A crossing between two segment interiors
never creates a junction, which also preserves the Fengyun overpass.
"""
from collections import OrderedDict, defaultdict
from copy import copy
from dataclasses import dataclass, field
import heapq
import math

import pygame
from svgelements import Path, Move, Line, Close, CubicBezier, QuadraticBezier


ROAD_LAYERS = frozenset({"road_mid", "小徑", "階梯"})
BRIDGE_PATH = "path149"
BRIDGE_RAILS = frozenset({"path150", "path151"})
JOIN_DISTANCE = 0.5
SAMPLE_SPACING = 0.5
CELL = 32  # Side of the squares that index centre lines by position.


def _integral(function, left, right, tolerance=1e-6):
    """Adaptive Simpson integration of a Bezier's world-coordinate speed."""
    if right <= left:
        return 0.0
    middle = (left + right) / 2
    a, b, c = function(left), function(middle), function(right)
    whole = (right-left) * (a+4*b+c) / 6

    def split(lo, hi, f_lo, f_mid, f_hi, estimate, error, depth):
        mid = (lo+hi)/2
        q1, q3 = function((lo+mid)/2), function((mid+hi)/2)
        first = (mid-lo)*(f_lo+4*q1+f_mid)/6
        second = (hi-mid)*(f_mid+4*q3+f_hi)/6
        difference = first+second-estimate
        if depth == 0 or abs(difference) <= 15*error:
            return first+second+difference/15
        return (split(lo, mid, f_lo, q1, f_mid, first, error/2, depth-1)
                + split(mid, hi, f_mid, q3, f_hi, second, error/2, depth-1))

    return split(left, right, a, b, c, whole, tolerance, 14)


@dataclass
class CurveEdge:
    path_id: str
    kind: str
    controls: tuple
    start: int = -1
    end: int = -1
    length: float = field(init=False)
    points: tuple = field(init=False)
    bounds: tuple = field(init=False)

    def __post_init__(self):
        self.controls = tuple(pygame.Vector2(point) for point in self.controls)
        self.length = self.arc_length(0, 1)
        # Control polygon length also handles strongly curved and looping paths.
        upper = sum(a.distance_to(b) for a, b in zip(self.controls, self.controls[1:]))
        self.steps = max(1, math.ceil(upper/SAMPLE_SPACING))
        self.points = tuple(self.point(i/self.steps) for i in range(self.steps+1))
        self.bounds = (min(p.x for p in self.controls), min(p.y for p in self.controls),
                       max(p.x for p in self.controls), max(p.y for p in self.controls))

    def point(self, t):
        points = self.controls
        while len(points) > 1:
            points = tuple(a.lerp(b, t) for a, b in zip(points, points[1:]))
        return points[0].copy()

    def speed(self, t):
        degree = len(self.controls)-1
        points = tuple((b-a)*degree for a, b in zip(self.controls, self.controls[1:]))
        while len(points) > 1:
            points = tuple(a.lerp(b, t) for a, b in zip(points, points[1:]))
        return points[0].length()

    def heading(self, t):
        """Unit direction from start to end, also where a control point meets its anchor."""
        chord = self.point(min(1.0, t+.02))-self.point(max(0.0, t-.02))
        return chord.normalize() if chord.length_squared() else pygame.Vector2(1, 0)

    def arc_length(self, first, last):
        if len(self.controls) == 2:
            return self.controls[0].distance_to(self.controls[1])*(last-first)
        return _integral(self.speed, first, last)

    def section(self, first=0.0, last=1.0):
        """Keep the precise projected endpoints and all intervening curve samples."""
        if last < first:
            return tuple(reversed(self.section(last, first)))
        points = [self.point(first)]
        points.extend(self.points[i] for i in range(math.floor(first*self.steps)+1,
                      math.ceil(last*self.steps)) if 0 < i < self.steps)
        if first != last:
            points.append(self.point(last))
        return tuple(points)

    def project(self, position):
        position = pygame.Vector2(position)
        if len(self.controls) == 2:
            vector = self.controls[1]-self.controls[0]
            t = max(0.0, min(1.0, (position-self.controls[0]).dot(vector)/vector.length_squared()))
            return t, self.point(t)
        index = min(range(len(self.points)), key=lambda i: position.distance_squared_to(self.points[i]))
        low, high = max(0, index-1)/self.steps, min(self.steps, index+1)/self.steps
        # Minimize on the original curve, not on its sampled polyline.
        ratio = (math.sqrt(5)-1)/2
        left, right = high-ratio*(high-low), low+ratio*(high-low)
        dl = position.distance_squared_to(self.point(left))
        dr = position.distance_squared_to(self.point(right))
        for _ in range(34):
            if dl < dr:
                high, right, dr = right, left, dl
                left = high-ratio*(high-low)
                dl = position.distance_squared_to(self.point(left))
            else:
                low, left, dl = left, right, dr
                right = low+ratio*(high-low)
                dr = position.distance_squared_to(self.point(right))
        candidates = (0.0, 1.0, (low+high)/2)
        t = min(candidates, key=lambda value: position.distance_squared_to(self.point(value)))
        return t, self.point(t)


@dataclass(frozen=True)
class Projection:
    edge: int
    t: float
    point: pygame.Vector2
    distance: float
    offset: float
    path_id: str


@dataclass
class RouteSection:
    """One directed curve fragment with its authored elevation identity."""
    path_id: str
    points: tuple
    bounds: tuple = field(init=False)

    def __post_init__(self):
        if self.points:
            xs, ys = zip(*self.points)
            self.bounds = min(xs), min(ys), max(xs), max(ys)
        else:
            self.bounds = (0.0, 0.0, 0.0, 0.0)


@dataclass
class RoadRoute:
    points: tuple
    length: float
    start: Projection
    end: Projection
    edge_ids: tuple = ()
    sections: tuple = ()

    def lookahead(self, distance=32.0):
        remaining = max(0.0, distance)
        for a, b in zip(self.points, self.points[1:]):
            length = a.distance_to(b)
            if length and remaining <= length:
                return a.lerp(b, remaining/length)
            remaining -= length
        return self.points[-1].copy()


class RoadNetwork:
    def __init__(self, edges=()):
        self.edges = list(edges)
        self.nodes = []
        self.adjacency = defaultdict(list)
        self._trees = OrderedDict()
        self._cells = None
        self.filtered_edges = []
        self.path_ids = frozenset(edge.path_id for edge in self.edges)
        self._join_anchors()

    @classmethod
    def from_svg(cls, root, campus):
        # Local import avoids making the map loader depend on itself at import time.
        from .map_manager import LABEL, SCALE, _elements, _style, DEFAULT_STYLE, _segments_intersect

        inherited = {key: _style(root, DEFAULT_STYLE)[key] for key in DEFAULT_STYLE}
        edges, rejected = [], []

        def world(point, matrix):
            return pygame.Vector2((matrix.a*point.x+matrix.c*point.y+matrix.e)*SCALE,
                                  (matrix.b*point.x+matrix.d*point.y+matrix.f)*SCALE)

        def blocked(edge):
            construction = getattr(campus, "construction_mask", None)
            if construction is not None:
                width, height = construction.get_size()
                if any(0 <= round(p.x) < width and 0 <= round(p.y) < height
                       and construction.get_at((round(p.x), round(p.y))) for p in edge.points):
                    return True
            barriers = getattr(campus, "barrier_lines", {})
            for a, b in zip(edge.points, edge.points[1:]):
                # Barrier indexing includes a generous margin, so the starting
                # sample's cell contains every thin fence crossed by this step.
                for c, d in barriers.get((int(a.x)//64, int(a.y)//64), ()):
                    if _segments_intersect(a, b, c, d):
                        return True
            return False

        for layer in root.findall("{*}g"):
            kind = layer.get(LABEL)
            if kind not in ROAD_LAYERS:
                continue
            for element, _, matrix, _ in _elements(layer, inherited, root.get("transform", "")):
                if element.tag.rsplit("}", 1)[-1] != "path":
                    continue
                identifier = element.get("id", "")
                for segment in Path(element.get("d", "")):
                    if isinstance(segment, Move) or segment.start is None or segment.end is None:
                        continue
                    if isinstance(segment, (Line, Close)):
                        controls = (segment.start, segment.end)
                    elif isinstance(segment, CubicBezier):
                        controls = (segment.start, segment.control1, segment.control2, segment.end)
                    elif isinstance(segment, QuadraticBezier):
                        controls = (segment.start, segment.control, segment.end)
                    else:
                        # The campus authors use Beziers; retain unsupported SVG
                        # curve geometry as short line edges if one is added.
                        count = max(1, math.ceil(segment.length()*SCALE/SAMPLE_SPACING))
                        for i in range(count):
                            edge = CurveEdge(identifier, kind, (world(segment.point(i/count), matrix),
                                             world(segment.point((i+1)/count), matrix)))
                            (rejected if blocked(edge) else edges).append(edge)
                        continue
                    controls = tuple(world(point, matrix) for point in controls)
                    if all(controls[0].distance_squared_to(p) < 1e-16 for p in controls[1:]):
                        continue
                    edge = CurveEdge(identifier, kind, controls)
                    (rejected if blocked(edge) else edges).append(edge)
        network = cls(edges)
        network.filtered_edges = rejected
        return network

    def without(self, kind):
        """The same centre lines minus one kind, joined into a network of their own."""
        return RoadNetwork(copy(edge) for edge in self.edges if edge.kind != kind)

    def near(self, position, reach):
        """Yield (edge id, t, point, distance) for every centre line within reach."""
        spacing = 16  # Samples between index entries, eight units apart at most.
        if self._cells is None:
            self._cells = defaultdict(set)
            for index, edge in enumerate(self.edges):
                for point in (*edge.points[::spacing], edge.points[-1]):
                    self._cells[int(point.x)//CELL, int(point.y)//CELL].add(index)
        margin = reach+spacing*SAMPLE_SPACING
        found = set()
        for y in range(int(position[1]-margin)//CELL, int(position[1]+margin)//CELL+1):
            for x in range(int(position[0]-margin)//CELL, int(position[0]+margin)//CELL+1):
                found |= self._cells.get((x, y), set())
        for index in sorted(found):
            t, point = self.edges[index].project(position)
            distance = point.distance_to(position)
            if distance <= reach:
                yield index, t, point, distance

    def _join_anchors(self):
        anchors = [point for edge in self.edges for point in (edge.controls[0], edge.controls[-1])]
        parents = list(range(len(anchors)))

        def find(index):
            while parents[index] != index:
                parents[index] = parents[parents[index]]
                index = parents[index]
            return index

        cells = defaultdict(list)
        for index, point in enumerate(anchors):
            cell = math.floor(point.x/JOIN_DISTANCE), math.floor(point.y/JOIN_DISTANCE)
            for y in range(cell[1]-1, cell[1]+2):
                for x in range(cell[0]-1, cell[0]+2):
                    for other in cells[x, y]:
                        if point.distance_squared_to(anchors[other]) <= JOIN_DISTANCE**2+1e-12:
                            parents[find(index)] = find(other)
            cells[cell].append(index)
        groups = {}
        for index, point in enumerate(anchors):
            root = find(index)
            if root not in groups:
                groups[root] = len(self.nodes)
                self.nodes.append(point.copy())
        for index, edge in enumerate(self.edges):
            edge.start, edge.end = groups[find(index*2)], groups[find(index*2+1)]
            self.adjacency[edge.start].append((edge.end, index))
            self.adjacency[edge.end].append((edge.start, index))

    def project(self, position, level="ground", target=False, preferred_path=None):
        position = pygame.Vector2(position)
        candidates = []
        for index, edge in enumerate(self.edges):
            if preferred_path is not None:
                if edge.path_id != preferred_path:
                    continue
            elif not target:
                if level == "bridge" and edge.path_id != BRIDGE_PATH:
                    continue
                if level != "bridge" and edge.path_id == BRIDGE_PATH:
                    continue
            left, top, right, bottom = edge.bounds
            dx, dy = max(left-position.x, 0, position.x-right), max(top-position.y, 0, position.y-bottom)
            candidates.append((dx*dx+dy*dy, index))
        best, result = math.inf, None
        for lower_bound, index in sorted(candidates):
            if lower_bound > best+1e-10:
                break
            edge = self.edges[index]
            t, point = edge.project(position)
            squared = point.distance_squared_to(position)
            if squared < best:
                best = squared
                result = Projection(index, t, point, math.sqrt(squared), edge.arc_length(0, t), edge.path_id)
        return result

    def _tree(self, source):
        if source in self._trees:
            self._trees.move_to_end(source)
            return self._trees[source]
        distances, previous = {source: 0.0}, {}
        queue = [(0.0, source)]
        while queue:
            cost, node = heapq.heappop(queue)
            if cost != distances[node]:
                continue
            for other, edge_id in self.adjacency[node]:
                candidate = cost+self.edges[edge_id].length
                if candidate < distances.get(other, math.inf):
                    distances[other], previous[other] = candidate, (node, edge_id)
                    heapq.heappush(queue, (candidate, other))
        self._trees[source] = distances, previous
        if len(self._trees) > 24:
            self._trees.popitem(last=False)
        return distances, previous

    def _route_choices(self, start, end):
        first, last = self.edges[start.edge], self.edges[end.edge]
        choices = []
        if start.edge == end.edge:
            choices.append((abs(start.offset-end.offset), None, None, None))
        for source, source_cost, source_t in ((first.start, start.offset, 0.0),
                                              (first.end, first.length-start.offset, 1.0)):
            distances, previous = self._tree(source)
            for destination, destination_cost, destination_t in (
                    (last.start, end.offset, 0.0), (last.end, last.length-end.offset, 1.0)):
                if destination in distances:
                    choices.append((source_cost+distances[destination]+destination_cost,
                                    (source, source_t), (destination, destination_t), previous))
        return choices

    def shortest_route(self, start, end):
        if start is None or end is None:
            return None
        first, last = self.edges[start.edge], self.edges[end.edge]
        choices = self._route_choices(start, end)
        if not choices:
            return None
        length, source, destination, previous = min(choices, key=lambda choice: choice[0])
        if source is None:
            points = first.section(start.t, end.t)
            return RoadRoute(points, length, start, end, (start.edge,),
                             (RouteSection(first.path_id, points),))
        chain, node = [], destination[0]
        while node != source[0]:
            parent, edge_id = previous[node]
            chain.append((edge_id, parent, node))
            node = parent
        points = list(first.section(start.t, source[1]))
        sections = [RouteSection(first.path_id, tuple(points))]
        edge_ids = [start.edge]
        for edge_id, parent, node in reversed(chain):
            edge = self.edges[edge_id]
            section = edge.section(0, 1) if edge.start == parent else edge.section(1, 0)
            points.extend(section)
            sections.append(RouteSection(edge.path_id, section))
            edge_ids.append(edge_id)
        section = last.section(destination[1], end.t)
        points.extend(section)
        sections.append(RouteSection(last.path_id, section))
        edge_ids.append(end.edge)
        compact = [points[0]]
        compact.extend(point for i, point in enumerate(points[1:], 1)
                       if point.distance_squared_to(points[i-1]) > 1e-16)
        return RoadRoute(tuple(compact), length, start, end, tuple(edge_ids), tuple(sections))
