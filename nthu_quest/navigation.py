"""Choose the next real portal, respecting disconnected indoor wings."""
from collections import deque


class Navigator:
    def __init__(self, scenes):
        self.scenes = scenes
        self.components = {}
        self.graph = None

    def component(self, scene, position):
        floor = self.scenes.maps[scene]
        point = tuple(map(round, position))
        if not (0 <= point[0] < floor.size[0] and 0 <= point[1] < floor.size[1]):
            return None
        if not floor.walkable.get_at(point):
            return None
        masks = self.components.setdefault(scene, [])
        for index, mask in enumerate(masks):
            if mask.get_at(point):
                return index
        masks.append(floor.walkable.connected_component(point))
        return len(masks)-1

    def _build_graph(self):
        s = self.scenes
        graph = {node: set() for node in s.portal_spawns}
        groups = {}
        for node, position in s.portal_spawns.items():
            scene, _ = node
            component = self.component(scene, position)
            if component is not None:
                groups.setdefault((scene, component), []).append(node)
        for nodes in groups.values():
            for node in nodes:
                graph[node].update(other for other in nodes if other != node)
        for source, destination in s.portal_links.items():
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
        target_component = self.component(scene, position)
        current_component = self.component(s.scene, s.player.position)
        if current_component is None or target_component is None:
            return None
        if scene == s.scene and target_component == current_component:
            return scene, position, label
        if self.graph is None:
            self._build_graph()
        distances = {}
        queue = deque()
        for node, point in s.portal_spawns.items():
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
                      self.component(s.scene, s.portal_spawns[node]) == current_component]
        if not candidates:
            return None
        node = min(candidates, key=lambda key: (distances[key], s.player.position.distance_squared_to(s.portal_spawns[key])))
        point = s.maps[s.scene].checkpoints[node[1]]
        return s.scene, s.portal_spawns[node], f"{point.name} → {label}"
