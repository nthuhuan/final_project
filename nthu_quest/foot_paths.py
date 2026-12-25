"""Walks between the road network and a door, around whatever is in the way.

Centre lines stop at the kerb. Taking the rest of the way as a straight line once
led to a lakeside path with a whole building between it and the door. Here every
door spreads out over the ground one can really walk on until it meets the roads.
That gives an honest cost for each way in, and the line to draw there.
"""
from array import array
from collections import OrderedDict, defaultdict
from dataclasses import dataclass
import heapq
import math

import pygame

from .road_navigation import BRIDGE_PATH, Projection, RoadRoute, RouteSection

CELL = 3  # World units between grid points; the gaps between most trees stay open.
# Costs per unit on foot against 1 along a centre line, so guidance keeps to the
# roads until close by and crosses a lawn only when the paved way is much longer.
PAVED, GRASS = 1.5, 2.1
REACH = 300  # The surroundings of a door extend at least this far, in cost,
BEYOND = 120  # and this much past the first road,
LIMIT = 700  # but never further.
SOFT_GROUND = frozenset(("疏林草地", "樹林地面", "裸土地面", "黑網整地", "淺水濕地", "草澤"))
ROOT = 255  # Marks the grid points where a walk ends, among the numbers of the eight steps.


def _disk(radius):
    return [(x, y) for y in range(-radius, radius+1) for x in range(-radius, radius+1)
            if x*x+y*y <= radius*radius]


class Ground:
    """Where the collision disk of a walker fits, and which of it is grass."""

    def __init__(self, walkable, radius, shapes=()):
        self.clear = walkable.copy()
        for offset in _disk(radius):
            self.clear = self.clear.overlap_mask(walkable, offset)
        # Straightened lines keep one more pixel away from walls and trunks.
        self.roomy = self.clear.copy()
        for offset in _disk(1):
            self.roomy = self.roomy.overlap_mask(self.clear, offset)
        self.steps = []
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)):
            way = self.clear.copy()
            for i in range(1, CELL+1):
                way = way.overlap_mask(self.clear, (-dx*i, -dy*i))
            self.steps.append((dx, dy, CELL*math.hypot(dx, dy), way.get_at))
        self.grass = pygame.Mask(walkable.get_size())
        for shape in shapes:  # In paint order, so paving laid over a lawn wins.
            if shape.kind == "草皮" or shape.kind == "特別渲染" and shape.name in SOFT_GROUND:
                self.grass.draw(shape.mask, shape.bounds.topleft)
            elif shape.kind in ("特別渲染", "road", "小徑", "階梯", "停車位"):
                self.grass.erase(shape.mask, shape.bounds.topleft)

    def open(self, start, end):
        """Whether the short step between two points stays clear."""
        steps = max(1, math.ceil(start.distance_to(end)))
        return all(self.clear.get_at(tuple(map(round, start.lerp(end, i/steps)))) for i in range(1, steps+1))

    def corners(self, point):
        """The grid points one can step onto from anywhere: the four around it, or the nearest ones."""
        width, height = self.clear.get_size()
        point = pygame.Vector2(point)
        left, top = math.floor(point.x/CELL), math.floor(point.y/CELL)
        for margin in (0, 3):
            found = []
            for y in range(top-margin, top+margin+2):
                for x in range(left-margin, left+margin+2):
                    corner = pygame.Vector2(x*CELL, y*CELL)
                    if 0 <= corner.x < width and 0 <= corner.y < height and self.open(point, corner):
                        found.append((point.distance_to(corner), (x, y)))
            if found:
                return sorted(found)[:4]
        return []

    def straight(self, start, end, budget):
        """Whether the direct way fits and costs no more than the grid path it replaces."""
        span = start.distance_to(end)
        steps = max(1, math.ceil(span/1.5))
        cost = 0.0
        for i in range(1, steps+1):
            point = tuple(map(round, start.lerp(end, i/steps)))
            if i < steps and not self.roomy.get_at(point):
                return False
            cost += GRASS if self.grass.get_at(point) else PAVED
        return cost*span/steps <= budget*1.02+1


@dataclass(frozen=True, eq=False)
class Link:
    """A point on a centre line and what the rest of the way costs from there."""
    projection: Projection
    cost: float


class Walk:
    """The cheapest ways on foot from everywhere around a spot to one of several ends."""

    def __init__(self, ground, centre, radius, ends, roads=None):
        """`ends` are (point, cost there). With `roads`, grid cell -> samples of centre
        lines, stop a little past the first of them and collect them as links."""
        self.ground = ground
        self.ends = ends
        self.links = []
        span = math.ceil(radius/CELL)+2
        self.side = side = 2*span+1
        self.left, self.top = round(centre[0]/CELL)-span, round(centre[1]/CELL)-span
        self.costs = array("f", [math.inf])*side**2
        self.back = bytearray(side**2)
        self._end_at = {}
        self._traces = {}
        self._spread(roads)

    def _index(self, cell):
        x, y = cell[0]-self.left, cell[1]-self.top
        return x+y*self.side if 0 < x < self.side-1 and 0 < y < self.side-1 else None

    def _spread(self, roads):
        side, costs, back = self.side, self.costs, self.back
        # The rim counts as visited, so no step ever leaves the window.
        done = bytearray(side**2)
        done[:side] = done[-side:] = b"\1"*side
        done[::side] = done[side-1::side] = b"\1"*side
        grass = self.ground.grass.get_at
        steps = [(number, dx+dy*side, length, way) for number, (dx, dy, length, way) in enumerate(self.ground.steps)]
        queue = []
        for number, (point, cost) in enumerate(self.ends):
            for distance, cell in self.ground.corners(point):
                index, total = self._index(cell), cost+distance*PAVED
                if index is not None and total < costs[index]:
                    costs[index], back[index], self._end_at[index] = total, ROOT, number
                    queue.append((total, index))
        heapq.heapify(queue)
        limit = math.inf if roads is None else LIMIT
        while queue:
            cost, index = heapq.heappop(queue)
            if cost > limit:
                break
            if done[index]:
                continue
            done[index] = 1
            row, column = divmod(index, side)
            cell = column+self.left, row+self.top
            point = cell[0]*CELL, cell[1]*CELL
            if roads is not None and cell in roads:
                if not self.links:
                    limit = min(LIMIT, max(REACH, cost+BEYOND))
                self.links.extend(Link(sample, cost+sample.point.distance_to(point)*PAVED) for sample in roads[cell])
            rate = GRASS if grass(point) else PAVED
            for number, offset, length, way in steps:
                other = index+offset
                if not done[other] and way(point):
                    total = cost+length*rate
                    if total < costs[other]:
                        costs[other], back[other] = total, number
                        heapq.heappush(queue, (total, other))

    def _nearest(self, point):
        """The best way onto the grid as (cost, index), never through a fence to its far side."""
        ways = [(math.inf, None)]
        for distance, cell in self.ground.corners(point):
            index = self._index(cell)
            if index is not None and self.costs[index] < math.inf:
                ways.append((self.costs[index]+PAVED*distance, index))
        return min(ways, key=lambda way: way[0])

    def cost_from(self, point):
        return self._nearest(point)[0]

    def path(self, point):
        """(points from there to an end, number of that end), straight wherever nothing is in the way."""
        point = pygame.Vector2(point)
        cost, index = self._nearest(point)
        if index is None:
            return [point], None
        if index not in self._traces:
            if len(self._traces) > 64:
                self._traces.clear()
            self._traces[index] = self._trace(index)
        (corner, *rest), end = self._traces[index]
        return ([point, *rest] if self.ground.straight(point, rest[0], cost) else [point, corner, *rest]), end

    def _trace(self, index):
        points, costs = [], []
        while True:
            row, column = divmod(index, self.side)
            points.append(pygame.Vector2((column+self.left)*CELL, (row+self.top)*CELL))
            costs.append(self.costs[index])
            if self.back[index] == ROOT:
                break
            dx, dy, _, _ = self.ground.steps[self.back[index]]
            index -= dx+dy*self.side
        end = self._end_at[index]
        points.append(pygame.Vector2(self.ends[end][0]))
        costs.append(self.ends[end][1])
        # Pull the line tight, leaping further ahead for as long as that works.
        result, at, last = [points[0]], 0, len(points)-1
        while at < last:
            ahead, leap = at+1, 1
            while leap:
                far = ahead+leap
                if far <= last and self.ground.straight(points[at], points[far], costs[at]-costs[far]):
                    ahead, leap = far, leap*2
                else:
                    leap //= 2
            at = ahead
            result.append(points[at])
        return result, end


class Approach:
    """What it costs to reach one door from any road, or on foot from nearby."""

    def __init__(self, network, position, links, walk=None):
        self.network = network
        self.position = pygame.Vector2(position)
        self.walk = walk  # None for a door up on the bridge.
        self.on_edge = defaultdict(list)
        self.nodes = {}  # node -> (cost, the link where that way leaves the roads)
        queue = []
        for number, link in enumerate(links):
            edge, offset = network.edges[link.projection.edge], link.projection.offset
            self.on_edge[link.projection.edge].append(link)
            queue.append((link.cost+offset, number, edge.start))
            queue.append((link.cost+edge.length-offset, number, edge.end))
        heapq.heapify(queue)
        while queue:
            cost, number, node = heapq.heappop(queue)
            if node in self.nodes:
                continue
            self.nodes[node] = cost, links[number]
            for other, index in network.adjacency[node]:
                if other not in self.nodes:
                    heapq.heappush(queue, (cost+network.edges[index].length, number, other))

    def from_road(self, start):
        """(cost, link) for the way from a point on a centre line, or infinity and None."""
        edge = self.network.edges[start.edge]
        ways = [(abs(start.offset-link.projection.offset)+link.cost, link) for link in self.on_edge.get(start.edge, ())]
        for node, along in ((edge.start, start.offset), (edge.end, edge.length-start.offset)):
            if node in self.nodes:
                cost, link = self.nodes[node]
                ways.append((along+cost, link))
        return min(ways, key=lambda way: way[0], default=(math.inf, None))

    def on_foot(self, position):
        return self.walk.cost_from(position) if self.walk is not None else math.inf

    def leg(self, start):
        """The last stretch, from a point on a road or near the door."""
        return self.walk.path(start)[0] if self.walk is not None else [pygame.Vector2(start), self.position.copy()]


class Surroundings:
    """The ground around the player, where every spot knows its best way to a road and on to a door."""
    MARGIN = 80  # Look this much further than the nearest centre line,
    DRIFT = 40  # and look again once the player has moved this far.

    def __init__(self, paths, player, distance, approaches):
        self.paths, self.approaches = paths, approaches
        self.centre = pygame.Vector2(player)
        radius = distance+self.MARGIN
        while True:
            self.ways = []  # (cost, door, point on the road, link) for every road sample around.
            for sample in paths.samples_near(player, radius):
                (cost, link), door = min(((approach.from_road(sample), door) for door, approach in approaches.items()),
                                         key=lambda way: way[0][0])
                if link is not None:
                    self.ways.append((cost, door, sample, link))
            self.walk = Walk(paths.ground, player, radius, [(sample.point, cost) for cost, _, sample, _ in self.ways])
            if self.walk.cost_from(player) < math.inf or radius >= LIMIT/PAVED:
                break
            radius *= 2

    def serve(self, paths, player, approaches):
        return (paths is self.paths and approaches == self.approaches
                and self.centre.distance_to(player) <= self.DRIFT)

    def way(self, player):
        """(points up to the road, door, point on the road, link), or None when no road can be reached."""
        points, end = self.walk.path(player)
        return None if end is None else (points, *self.ways[end][1:])


class FootPaths:
    """Doors around one road network. Scooters have a network of their own, without stairs."""
    KEPT = 64

    def __init__(self, network, walkable, radius, shapes=()):
        self.network = network
        self.ground = Ground(walkable, radius, shapes)
        self.roads = defaultdict(list)
        for index, edge in enumerate(network.edges):
            if edge.path_id != BRIDGE_PATH:
                for sample in self._samples(index, edge):
                    self.roads[round(sample.point.x/CELL), round(sample.point.y/CELL)].append(sample)
        self._approaches = OrderedDict()

    @classmethod
    def of(cls, network, solver, radius):
        """The paths that belong to a network, built once and shared by every navigator."""
        kept = network.__dict__.setdefault("foot_paths", {})
        if radius not in kept:
            kept[radius] = cls(network, solver.walkable, radius, getattr(solver, "render_shapes", ()))
        return kept[radius]

    @staticmethod
    def _samples(index, edge, spacing=12):
        """Every sixth unit of a centre line, measured along its fine points."""
        lengths, total = [0.0], 0.0
        for a, b in zip(edge.points, edge.points[1:]):
            total += a.distance_to(b)
            lengths.append(total)
        for i in sorted({*range(0, len(edge.points), spacing), len(edge.points)-1}):
            yield Projection(index, i/edge.steps, edge.points[i], 0.0, lengths[i]*edge.length/max(total, 1e-9), edge.path_id)

    def samples_near(self, position, radius):
        for cell, samples in self.roads.items():
            if abs(cell[0]*CELL-position[0]) <= radius and abs(cell[1]*CELL-position[1]) <= radius:
                yield from samples

    def _kept(self, key, build):
        if key in self._approaches:
            self._approaches.move_to_end(key)
        else:
            self._approaches[key] = build()
            if len(self._approaches) > self.KEPT:
                self._approaches.popitem(last=False)
        return self._approaches[key]

    def approach(self, position):
        """The ways to a spot on the ground, or None when no road is near it."""
        def build():
            walk = Walk(self.ground, position, LIMIT/PAVED, [(pygame.Vector2(position), 0.0)], self.roads)
            return Approach(self.network, position, walk.links, walk) if walk.links else None
        return self._kept(("ground", *position), build)

    def upstairs(self, position):
        """The way to a spot on the bridge, which must never snap to the road below it."""
        def build():
            end = self.network.project(position, target=True, preferred_path=BRIDGE_PATH)
            return None if end is None else Approach(self.network, position, [Link(end, end.distance*PAVED)])
        return self._kept(("bridge", *position), build)


def foot_route(points):
    """A route that never touches the roads, in the shape every map expects."""
    points = tuple(points)
    ends = [Projection(-1, 0.0, point, 0.0, 0.0, "foot") for point in (points[0], points[-1])]
    length = sum(a.distance_to(b) for a, b in zip(points, points[1:]))
    return RoadRoute(points, length, *ends, (), (RouteSection("foot", points),))


def join_routes(lead, road, tail):
    """Walk to the road, along it, and from it to the door."""
    parts = [foot_route(lead)] if len(lead) > 1 else []
    parts.append(road)
    if len(tail) > 1:
        parts.append(foot_route(tail))
    points = [parts[0].points[0]]
    for part in parts:
        points.extend(point for point in part.points if point.distance_squared_to(points[-1]) > 1e-16)
    return RoadRoute(tuple(points), sum(part.length for part in parts), road.start, road.end, road.edge_ids,
                     tuple(section for part in parts for section in part.sections))
