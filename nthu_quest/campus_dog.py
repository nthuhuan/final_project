"""巧巧 and 牛排 share junction choices, but walk and stop independently."""
from collections import deque
from math import ceil
from random import Random

from .achievements import WOOF_WOOF
from .map_manager import _segments_intersect
from .places import NEARBY
from .player_art import character_frame
from .road_navigation import BRIDGE_PATH


def _clear(campus, start, end, radius=1):
    # The player can be on the bridge. Both dogs always pass on the ground.
    fences = getattr(campus, "barrier_lines", {}).get((int(start.x)//64, int(start.y)//64), ())
    if any(_segments_intersect(start, end, a, b) for a, b in fences):
        return False
    steps = max(1, ceil(start.distance_to(end)*2))
    return all(campus._stand_at_level(start.lerp(end, i/steps), radius, "ground")
               for i in range(1, steps+1))


class CampusDog:
    def __init__(self, sprite, start, side, pause, phase):
        self.sprite = sprite
        self.position = start.copy()
        self.center = start.copy()
        self.targets = deque()
        self.destination = start.copy()
        self.destination_distance = 0.0
        self.distance = 0.0
        self.side = side
        self.pause = pause
        self.sniffing = False
        self.left = True
        self.phase = phase
        self.moving = False

    def _next_step(self, campus):
        # Aim a few units down the road. Always keep a clear way back to
        # the centerline so passing never strands a dog beside a fence.
        length = 0.0
        point = self.center
        for count, target in enumerate(self.targets, 1):
            length += point.distance_to(target)
            point = target
            if length >= 4:
                break
        direction = point - self.center
        if direction:
            across = direction.normalize().rotate(90) * self.side
            for scale in (1, 0.5, 0):
                candidate = point + across * scale
                if _clear(campus, point, candidate, 2) and _clear(campus, self.position, candidate, 2):
                    self.destination = candidate
                    break
            else:
                if self.position != self.center:
                    self.destination = self.center
                    return
                # Follow individual road samples around a tight bend.
                count = 1
                point = self.targets[0]
                length = self.center.distance_to(point)
                self.destination = point
        else:
            self.destination = point
        for _ in range(count):
            self.targets.popleft()
        self.center = point
        self.destination_distance += length

    def walk(self, campus, step):
        before = self.position.copy()
        while step > 0:
            if self.position == self.destination:
                if not self.targets:
                    break
                self._next_step(campus)
            length = self.position.distance_to(self.destination)
            if length > step:
                self.position.move_towards_ip(self.destination, step)
                self.distance += (self.destination_distance - self.distance) * step / length
                break
            self.position.update(self.destination)
            self.distance = self.destination_distance
            step -= length
        if abs(self.position.x - before.x) > 0.01:
            self.left = self.position.x < before.x

    def update(self, campus, dt, speed):
        before = self.position.copy()
        if self.pause > 0:
            self.pause -= dt
        else:
            self.walk(campus, speed * dt)
        moved = self.position.distance_to(before)
        self.moving = moved > 0.001
        self.phase += moved / 2.5 if self.moving else dt * (7 if self.sniffing else 9)

    def render(self):
        row = 0 if self.moving else (2 if self.sniffing else 1)
        tick = int(self.phase)
        frame = tick % 4
        if row == 1 and frame == 2 and tick % 28 != 2:
            frame = 0
        return character_frame(self.sprite, frame, row, flip=self.left)


class CampusDogs:
    @classmethod
    def spawn(cls, campus, rng=None):
        network = getattr(campus, "road_network", None)
        if not network or not network.adjacency:
            return None
        door = next((p.center for p in campus.checkpoints.values() if p.name == "禮齋1"), network.nodes[0])
        node = min(network.adjacency, key=lambda i: network.nodes[i].distance_squared_to(door))
        return cls(campus, node, rng)

    def __init__(self, campus, node, rng=None):
        self.campus = campus
        self.network = campus.road_network
        self.rng = rng or Random()
        self.node = node
        self.last_edge = None
        start = self.network.nodes[node]
        self.dogs = (CampusDog("dog", start, -4, 1.5, 0),
                     CampusDog("dog_spotted", start, 4, 0.8, 1.7))
        self._choose_path()
        first, second = self.dogs
        second.walk(campus, 17)
        first.left = second.left
        first.sniffing = True
        self.leader = second
        self.change_in = self.rng.uniform(2.5, 4.0)
        self.pace = 19

    def _choose_path(self):
        options = []
        for node, index in self.network.adjacency[self.node]:
            edge = self.network.edges[index]
            if edge.path_id != BRIDGE_PATH and all(
                    self.campus._stand_at_level(p, 1, "ground") for p in edge.points):
                options.append((node, index))
        if not options:
            return
        forward = [option for option in options if option[1] != self.last_edge]
        self.node, self.last_edge = self.rng.choice(forward or options)
        edge = self.network.edges[self.last_edge]
        points = edge.points if self.node == edge.end else edge.points[::-1]
        for dog in self.dogs:
            dog.targets.extend(points)

    def _change_pace(self):
        first, second = self.dogs
        ahead, behind = (first, second) if first.distance > second.distance else (second, first)
        self.leader = behind if self.rng.random() < 0.8 else ahead
        self.change_in = self.rng.uniform(4, 7)
        self.pace = self.rng.uniform(16, 20)
        if self.rng.random() < 0.75:
            ahead.pause = self.rng.uniform(0.65, 1.6)
            ahead.sniffing = self.rng.random() < 0.7

    def update(self, dt, player_position, progress):
        dt = max(0, min(dt, 0.1))
        if any(not dog.targets for dog in self.dogs):
            self._choose_path()
        self.change_in -= dt
        if self.change_in <= 0:
            self._change_pace()
        first, second = self.dogs
        gap = first.distance - second.distance
        for dog, lead in ((first, gap), (second, -gap)):
            # Ease off when well ahead and let a late starter trot past.
            desired = 20 if dog is self.leader else -20
            speed = max(0, min(25, self.pace + (desired - lead) * 0.34, (36 - lead) * 2))
            dog.update(self.campus, dt, speed)
            if (WOOF_WOOF.id not in progress.achievements and self.campus.elevation == "ground"
                    and dog.position.distance_squared_to(player_position) <= NEARBY ** 2
                    and self.campus.can_move(dog.position, player_position, radius=0)):
                dog.pause = 1.5
                dog.moving = dog.sniffing = False
                dog.left = player_position[0] < dog.position.x
                progress.unlock_achievement(WOOF_WOOF)
