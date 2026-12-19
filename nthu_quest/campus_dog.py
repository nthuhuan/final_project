"""A campus dog that wanders the authored ground paths between junctions."""
from collections import deque
from random import Random

import pygame

from .achievements import WOOF_WOOF
from .places import NEARBY
from .player_art import character_frame
from .road_navigation import BRIDGE_PATH


class CampusDog:
    @classmethod
    def spawn(cls, campus, rng=None):
        network = getattr(campus, "road_network", None)
        if not network or not network.nodes:
            return None
        door = next((p.center for p in campus.checkpoints.values() if p.name == "禮齋1"), network.nodes[0])
        node = min(network.adjacency, key=lambda i: network.nodes[i].distance_squared_to(door))
        return cls(campus, node, rng)

    def __init__(self, campus, node, rng=None):
        self.campus = campus
        self.network = campus.road_network
        self.rng = rng or Random()
        self.node = node
        self.position = self.network.nodes[node].copy()
        self.last_edge = None
        self.targets = deque()
        self.pause = 1.5
        self.time = 0.0
        self.left = True

    def _choose_path(self):
        # The graph already excludes construction and fences. Check ground
        # clearance independently of which level the player is currently on.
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
        self.targets.extend(edge.points if self.node == edge.end else reversed(edge.points))
        self.speed = self.rng.uniform(17, 25)

    def _walk(self, dt):
        if not self.targets:
            self._choose_path()
        if not self.targets:
            return
        before = self.position.copy()
        remaining = self.speed * dt
        while self.targets:
            distance = self.position.distance_to(self.targets[0])
            if distance > remaining:
                self.position.move_towards_ip(self.targets[0], remaining)
                break
            self.position.update(self.targets.popleft())
            remaining -= distance
        if abs(self.position.x - before.x) > 0.01:
            self.left = self.position.x < before.x
        if not self.targets and self.rng.random() < 0.18:
            self.pause = self.rng.uniform(0.6, 1.8)

    def update(self, dt, player_position, progress):
        dt = max(0, min(dt, 0.1))
        self.time += dt
        if self.pause > 0:
            self.pause -= dt
        else:
            self._walk(dt)
        if (WOOF_WOOF.id not in progress.achievements and self.campus.elevation == "ground"
                and self.position.distance_squared_to(player_position) <= NEARBY ** 2
                and self.campus.can_move(self.position, player_position, radius=0)):
            self.pause = 1.5
            self.left = player_position[0] < self.position.x
            progress.unlock_achievement(WOOF_WOOF)

    def render(self):
        idle = self.pause > 0
        tick = int(self.time * 9)
        frame = tick % 4
        # The third idle frame blinks. Keep wagging without blinking every cycle.
        if idle and frame == 2 and tick % 28 != 2:
            frame = 0
        return character_frame("dog", frame, int(idle), flip=self.left)
