"""Scene portals and continuously updated guidance across the campus."""
from .strings import tr
from collections import deque
import math

import pygame

from .foot_paths import PAVED, FootPaths, Surroundings, foot_route, join_routes
from .place_names import door_label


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
    ARRIVE, LEAVE = 14, 20  # So close on foot, the line gives way to the marker of the destination.
    LOYALTY = 8  # Another door or way has to save this much before guidance switches to it.
    KERB = 12  # Nobody nearer to a centre line than this needs leading to the road.

    def __init__(self, scenes):
        self.scenes = scenes
        self.components = {}
        self.graph = None
        self._surroundings = None
        self._scooter = None
        self.clear()

    def clear(self):
        self.mode = "traditional"  # "road" and "foot" draw a line; this one is an arrow alone.
        self.road_route = None
        self.arrow_position = None
        self._target_key = None
        self._choice = None  # The door and mode in use.

    @property
    def _paths(self):
        """Ways for a walker, or for a scooter while one is ridden or pushed: it cannot use stairs."""
        rental = getattr(self.scenes, "oloo", None)
        if rental is not None and (rental.riding or rental.pushing):
            network, solver = rental.roads.network, rental.roads.collision
        else:
            solver = self.scenes.maps["campus"]
            network = getattr(solver, "road_network", None)
        return FootPaths.of(network, solver, self.scenes.player.radius) if network is not None else None

    def _is_parked_scooter(self, position):
        rental = getattr(self.scenes, "oloo", None)
        return bool(rental is not None and rental.navigation_target and position == rental.parked)

    def _approach(self, paths, position):
        s = self.scenes
        if self._is_parked_scooter(position):
            if s.oloo.parked_level == "bridge":
                return paths.upstairs(position)
            # A gust moves the scooter a little every frame; lead to where it stood a moment ago.
            kept = self._scooter
            if kept is None or kept.network is not paths.network or kept.position.distance_to(position) > 8:
                kept = self._scooter = paths.approach(position)
            return kept
        for point in s.maps["campus"].checkpoints.values():
            if point.name == "風雲樓2":
                spawn = s.portal_spawns.get(("campus", point.id), point.center)
                if pygame.Vector2(position).distance_to(spawn) <= 1:
                    return paths.upstairs(position)
        return paths.approach(position)

    def prepare(self):
        """Work out the walk to every campus door while the loading screen is still up."""
        paths = self._paths
        if paths is not None:
            for (scene, _), position in self.scenes.portal_spawns.items():
                if scene == "campus":
                    self._approach(paths, position)

    def _ways(self, paths, player, on_ground, doors):
        """Yield (cost, door, mode, how to build its route) for every way to any of the doors."""
        start = paths.network.project(player, level="ground" if on_ground else "bridge")
        found = ((door, self._approach(paths, position)) for door, position in doors.items())
        approaches = {door: approach for door, approach in found if approach is not None}
        if start is None or not approaches:
            return

        def by_road(lead, join, link, approach):
            road = paths.network.shortest_route(join, link.projection)
            return join_routes(lead, road, approach.leg(link.projection.point))

        if on_ground:
            for door, approach in approaches.items():
                yield approach.on_foot(player), door, "foot", lambda approach=approach: foot_route(approach.leg(player))
            if start.distance > self.KERB:
                around = self._surroundings
                if around is None or not around.serve(paths, player, approaches):
                    around = self._surroundings = Surroundings(paths, player, start.distance, approaches)
                way = around.way(player)
                if way is not None:
                    lead, door, join, link = way
                    yield (around.walk.cost_from(player), door, "road",
                           lambda: by_road(lead, join, link, approaches[door]))
                    return
        for door, approach in approaches.items():
            cost, link = approach.from_road(start)
            yield (start.distance*PAVED+cost, door, "road",
                   lambda link=link, approach=approach: by_road((), start, link, approach))

    def _outdoors(self, doors):
        """Choose among doors (key -> position), lay the golden line and return the key."""
        s, paths = self.scenes, self._paths
        player = pygame.Vector2(s.player.position)
        on_ground = getattr(s.campus, "elevation", "ground") == "ground"
        ways = list(self._ways(paths, player, on_ground, doors)) if paths is not None else ()
        cost, door, mode, route = min(
            ways, key=lambda way: way[0]-(self.LOYALTY if way[1:3] == self._choice else 0), default=(math.inf,)*4)
        if cost == math.inf:
            door = min(doors, key=lambda door: player.distance_to(doors[door]))
            self._point_at(doors[door])
            return door
        same_door = self._choice is not None and self._choice[0] == door
        near = self.LEAVE if self.mode == "traditional" and same_door else self.ARRIVE
        self._choice = door, mode
        if self._left(paths, player, on_ground, doors[door]) <= near*PAVED:
            self._point_at(doors[door])
        else:
            self.mode, self.road_route = mode, route()
            self.arrow_position = self.road_route.lookahead(32)
        return door

    def _left(self, paths, player, on_ground, position):
        """The cost of the last steps to a door, or infinity from another height."""
        approach = self._approach(paths, position)
        if approach.walk is not None:
            return approach.on_foot(player) if on_ground else math.inf
        return math.inf if on_ground else player.distance_to(position)*PAVED

    def _point_at(self, position):
        """The arrow alone, once a line would no longer help."""
        self.mode = "traditional"
        self.road_route = None
        self.arrow_position = None if position is None else pygame.Vector2(position)

    def _lead(self, doors):
        if self.scenes.scene == "campus":
            return self._outdoors(doors)
        door = min(doors, key=lambda door: self.scenes.player.position.distance_to(doors[door]))
        self._point_at(doors[door])
        return door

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
        # The wind keeps moving a parked scooter without making it another destination.
        spot = None if self._is_parked_scooter(position) else tuple(position)
        key = (s.scene, scene, spot, label)
        if key != self._target_key:
            self._choice = None
            self.mode = "road" if s.scene == "campus" else "traditional"
            self._target_key = key
        target_component = self.component(scene, position)
        current_component = self.component(s.scene, s.player.position)
        if current_component is None or target_component is None:
            return self._point_at(None)
        if scene == s.scene and target_component == current_component:
            self._lead({None: position})
            return scene, position, label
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
            return self._point_at(None)
        hops = min(distances[node] for node in candidates)
        node = self._lead({node: positions[node] for node in sorted(candidates) if distances[node] == hops})
        if node[1].startswith("stair:"):
            hop_name = tr('navigation.hop_name_01')
        else:
            hop_name = door_label(s, s.scene, s.maps[s.scene].checkpoints[node[1]])
        return s.scene, positions[node], tr('navigation.next_hop', hop_name=hop_name, destination=label)
