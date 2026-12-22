"""Scene portals and continuously updated campus road guidance."""
from .strings import tr
from collections import deque
import math

import pygame


def _clip_segment(x1, y1, x2, y2, bounds):
    """Clip a boundary-crossing segment; most dense samples avoid this work."""
    left, top, right, bottom = bounds
    dx, dy = x2-x1, y2-y1
    first, last = 0.0, 1.0
    for direction, distance in ((-dx, x1-left), (dx, right-x1),
                                (-dy, y1-top), (dy, bottom-y1)):
        if direction == 0:
            if distance < 0:
                return None
            continue
        ratio = distance/direction
        if direction < 0:
            first = max(first, ratio)
        else:
            last = min(last, ratio)
        if first > last:
            return None
    return ((x1+first*dx, y1+first*dy), (x1+last*dx, y1+last*dy))


def _visible_polylines(points, bounds):
    """Preserve separate visible visits without joining across offscreen bends."""
    left, top, right, bottom = bounds

    def code(x, y):
        return ((1 if x < left else 2 if x > right else 0) |
                (4 if y < top else 8 if y > bottom else 0))

    lines, current = [], None
    x1, y1 = points[0]
    before = code(x1, y1)
    for point in points[1:]:
        x2, y2 = point
        after = code(x2, y2)
        if not (before | after):
            segment = ((x1, y1), (x2, y2))
        elif before & after:
            segment = None
        else:
            segment = _clip_segment(x1, y1, x2, y2, bounds)
        if segment is None:
            current = None
        else:
            a, b = segment
            if current is not None and current[-1] == a:
                current.append(b)
            else:
                current = [a, b]
                lines.append(current)
        x1, y1, before = x2, y2, after
    return lines


def _rounding_points(points):
    """Cap ends and real corners, rather than every half-world-pixel sample."""
    corners = [points[0], points[-1]]
    for a, b, c in zip(points, points[1:], points[2:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        ex, ey = c[0]-b[0], c[1]-b[1]
        cross = dx*ey-dy*ex
        # Smooth Bezier samples join naturally; a turn of >=15 degrees needs
        # an explicit round join. The squared comparison avoids square roots.
        if cross*cross >= .067*(dx*dx+dy*dy)*(ex*ex+ey*ey) and (dx or dy) and (ex or ey):
            corners.append(b)
        elif dx*ex+dy*ey < 0:
            corners.append(b)
    return corners


def draw_road_glow(image, route, scale, origin, *, bridge_mask=None):
    """Paint only visible gold guidance, with ground light below the bridge."""
    if route is None or len(route.points) < 2:
        return
    clip = image.get_clip()
    if not clip.w or not clip.h:
        return
    ox, oy = origin
    padding = 4+1/scale
    bounds = ((clip.left-ox)/scale-padding, (clip.top-oy)/scale-padding,
              (clip.right-ox)/scale+padding, (clip.bottom-oy)/scale+padding)
    left, top, right, bottom = bounds
    batches = ([], [])  # Ground first, then elevated deck light.
    sections = getattr(route, "sections", ())
    parts = ((section.path_id == "path149", section.points, getattr(section, "bounds", None))
             for section in sections) if sections else ((False, route.points, None),)
    for elevated, points, part_bounds in parts:
        if len(points) < 2:
            continue
        if part_bounds is not None:
            x1, y1, x2, y2 = part_bounds
            if x2 < left or x1 > right or y2 < top or y1 > bottom:
                continue
            visible = ([points] if left <= x1 and x2 <= right and top <= y1 and y2 <= bottom
                       else _visible_polylines(points, bounds))
        else:
            visible = _visible_polylines(points, bounds)
        batch = batches[elevated]
        for line in visible:
            screen_points = [(point[0]*scale+ox, point[1]*scale+oy) for point in line]
            if batch and batch[-1][-1] == screen_points[0]:
                batch[-1].extend(screen_points[1:])
            else:
                batch.append(screen_points)
    for elevated, lines in enumerate(batches):
        if not lines:
            continue
        radius = max(1, round(8*scale))/2+1
        xs = [point[0] for line in lines for point in line]
        ys = [point[1] for line in lines for point in line]
        region = pygame.Rect(math.floor(min(xs)-radius), math.floor(min(ys)-radius),
                             math.ceil(max(xs)+radius)-math.floor(min(xs)-radius)+1,
                             math.ceil(max(ys)+radius)-math.floor(min(ys)-radius)+1)
        # Keep the stroke center inside this small scratch surface even when
        # only its halo enters the viewport. SDL clips lines by their centers.
        region = region.clip(clip.inflate(math.ceil(radius)*2, math.ceil(radius)*2))
        if not region.w or not region.h:
            continue
        # The alpha allocation and final blit cover the visible light's bounds,
        # rather than the entire native viewport on every frame.
        glow = pygame.Surface(region.size, pygame.SRCALPHA)
        local_lines = [[(x-region.x, y-region.y) for x, y in line] for line in lines]
        caps = [_rounding_points(line) for line in local_lines]
        for width, color in ((8, (255, 184, 38, 25)), (5, (255, 195, 48, 55)),
                             (2, (255, 213, 79, 235)), (1, (255, 241, 162, 255))):
            pixels = max(1, round(width*scale))
            for line, corners in zip(local_lines, caps):
                pygame.draw.lines(glow, color, False, line, pixels)
                for point in corners:
                    pygame.draw.circle(glow, color, point, pixels/2)
        if not elevated and bridge_mask is not None:
            covered = pygame.Mask(region.size)
            covered.draw(bridge_mask, (-region.x, -region.y))
            if covered.count():
                glow.blit(covered.to_surface(setcolor=(0, 0, 0, 0),
                                             unsetcolor=(255, 255, 255, 255)),
                          (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(glow, region)


class Navigator:
    def __init__(self, scenes):
        self.scenes = scenes
        self.components = {}
        self.graph = None
        self.mode = "traditional"
        self.road_route = None
        self.arrow_position = None
        self._target_key = None
        self._traditional_reason = None
        self._approach_point = None
        self._destination_projections = {}
        self._scooter_projection = None

    def clear(self):
        self.mode = "traditional"
        self.road_route = None
        self.arrow_position = None
        self._target_key = None
        self._traditional_reason = None
        self._approach_point = None

    def _road_destination(self, network, position):
        """The elevated entrance must never snap to the road below it."""
        s = self.scenes
        preferred = None
        for point in s.maps["campus"].checkpoints.values():
            if point.name != "風雲樓2":
                continue
            spawn = s.portal_spawns.get(("campus", point.id), point.center)
            if pygame.Vector2(position).distance_to(spawn) <= 1:
                preferred = "path149"
                break
        rental = getattr(s, "oloo", None)
        # A scooter can be directly underneath the elevated road.
        level = rental.parked_level if rental and rental.navigation_target and position == rental.parked else None
        key = (id(network), tuple(position), preferred, level)
        if level:
            # A gust can move the destination every frame. Only keep its latest projection.
            if self._scooter_projection is None or self._scooter_projection[0] != key:
                self._scooter_projection = (key, network.project(position, level=level))
            return self._scooter_projection[1]
        if key not in self._destination_projections:
            self._destination_projections[key] = network.project(position, target=True, preferred_path=preferred)
        return self._destination_projections[key]

    def _plan_road(self, network, start, position):
        end = self._road_destination(network, position)
        return None if start is None or end is None else network.shortest_route(start, end)

    def _guide(self, target, route=None, start=None):
        self.road_route = None
        self.arrow_position = None if target is None else pygame.Vector2(target[1])
        s = self.scenes
        if target is None or s.scene != "campus":
            self.mode = "traditional"
            return target
        network = getattr(s.maps["campus"], "road_network", None)
        if network is None:
            self.mode = "traditional"
            return target
        if start is None:
            start = network.project(s.player.position, level=getattr(s.campus, "elevation", "ground"))
        if route is None:
            route = self._plan_road(network, start, target[1])
        if route is None:
            self.mode = "traditional"
            self._traditional_reason = None
            return target
        position = pygame.Vector2(s.player.position)
        destination = pygame.Vector2(target[1])
        arrival_distance = position.distance_to(route.end.point)
        total = start.distance+route.length+route.end.point.distance_to(destination)
        direct = position.distance_to(destination)
        destination_level = "bridge" if route.end.path_id == "path149" else "ground"
        same_level = getattr(s.campus, "elevation", "ground") == destination_level
        # Separate entry/exit thresholds keep the final approach stable while
        # the player crosses the edge of a plaza or a road projection changes.
        if not same_level:
            self._traditional_reason = None
        elif arrival_distance <= 14:
            self._traditional_reason = "arrival"
            self._approach_point = route.end.point.copy()
        elif (self._traditional_reason == "arrival" and self._approach_point is not None
              and position.distance_to(self._approach_point) <= 20):
            pass
        elif self._traditional_reason == "shortcut" and start.distance > 4:
            if not s.campus.can_move(position, destination, s.player.radius):
                self._traditional_reason = None
        else:
            self._traditional_reason = None
        # A straight chord is shorter than almost every curved road. Apply the
        # comparison after leaving the road, with a clear same-height approach.
        if (same_level and self._traditional_reason is None and start.distance > 8 and direct+6 < total
                and s.campus.can_move(position, destination, s.player.radius)):
            self._traditional_reason = "shortcut"
        self.mode = "traditional" if self._traditional_reason else "road"
        if self.mode == "road":
            self.road_route = route
            self.arrow_position = route.lookahead(32)
        return target

    def component(self, scene, position):
        floor = self.scenes.maps[scene]
        walkable = getattr(floor, "navigation_mask", floor.walkable)
        point = tuple(map(round, position))
        if not (0 <= point[0] < floor.size[0] and 0 <= point[1] < floor.size[1]):
            return None
        if not walkable.get_at(point):
            return None
        masks = self.components.setdefault(scene, [])
        for index, mask in enumerate(masks):
            if mask.get_at(point):
                return index
        masks.append(walkable.connected_component(point))
        return len(masks)-1

    def _node_positions(self):
        s = self.scenes
        positions = dict(s.portal_spawns)
        for (scene, stair_id), pos in getattr(s, "stair_spawns", {}).items():
            positions[scene, f"stair:{stair_id}"] = pos
        return positions

    def _build_graph(self):
        s = self.scenes
        positions = self._node_positions()
        graph = {node: set() for node in positions}
        groups = {}
        for node, position in positions.items():
            scene, _ = node
            component = self.component(scene, position)
            if component is not None:
                groups.setdefault((scene, component), []).append(node)
        for nodes in groups.values():
            for node in nodes:
                graph[node].update(other for other in nodes if other != node)
        for source, destination in s.portal_links.items():
            graph[source].add(destination)
        for (scene, stair_id, _direction), (target_scene, target_stair_id) in getattr(s, "stair_links", {}).items():
            source = (scene, f"stair:{stair_id}")
            destination = (target_scene, f"stair:{target_stair_id}")
            if source in graph and destination in graph:
                graph[source].add(destination)
        shafts = {}
        for scene, stops in s.elevator_stops.items():
            for name, identifier in stops.items():
                shafts.setdefault((s.elevator_buildings[scene], name), []).append((scene, identifier))
        for nodes in shafts.values():
            for node in nodes:
                graph[node].update(other for other in nodes if other != node)
        self.graph = graph

    def toward(self, scene, position, label):
        s = self.scenes
        key = (s.scene, scene, tuple(position), label)
        if key != self._target_key:
            self._traditional_reason = None
            self._approach_point = None
            self.mode = "road" if s.scene == "campus" else "traditional"
            self._target_key = key
        target_component = self.component(scene, position)
        current_component = self.component(s.scene, s.player.position)
        if current_component is None or target_component is None:
            return self._guide(None)
        if scene == s.scene and target_component == current_component:
            return self._guide((scene, position, label))
        if self.graph is None:
            self._build_graph()
        positions = self._node_positions()
        distances = {}
        queue = deque()
        for node, point in positions.items():
            if node[0] == scene and self.component(scene, point) == target_component:
                distances[node] = 0
                queue.append(node)
        while queue:
            node = queue.popleft()
            for other in self.graph[node]:
                if other not in distances:
                    distances[other] = distances[node]+1
                    queue.append(other)
        candidates = [node for node in distances if node[0] == s.scene and
                      self.component(s.scene, positions[node]) == current_component]
        if not candidates:
            return self._guide(None)
        hops = min(distances[node] for node in candidates)
        candidates = sorted(node for node in candidates if distances[node] == hops)
        road_costs = {}
        start = None
        network = getattr(s.maps[s.scene], "road_network", None) if s.scene == "campus" else None
        if network is not None and self.mode != "traditional":
            start = network.project(s.player.position, level=getattr(s.campus, "elevation", "ground"))
            # Compare candidate doors by length only; build geometry for the winner.
            for node in candidates:
                end = self._road_destination(network, positions[node])
                length = None if start is None or end is None else network.route_length(start, end)
                if length is not None:
                    road_costs[node] = length+end.point.distance_to(positions[node])

        def cost(node):
            if node in road_costs:
                return road_costs[node]
            if road_costs:
                return float("inf")
            return s.player.position.distance_to(positions[node])

        node = min(candidates, key=cost)
        route = self._plan_road(network, start, positions[node]) if node in road_costs else None
        if node[1].startswith("stair:"):
            hop_name = tr('navigation.hop_name_01')
        else:
            hop_name = s.maps[s.scene].checkpoints[node[1]].name
        return self._guide((s.scene, positions[node], tr('navigation.next_hop', hop_name=hop_name, destination=label)), route, start)
