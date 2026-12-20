"""Campus scooter parking, rentals and terrain-dependent speed limits."""
from copy import copy
from dataclasses import dataclass
import math

import pygame

from .map_manager import BRIDGE_PATH
from .player import Player
from .settings import DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS, OlooMotion


FACINGS = ("right", "down_right", "down", "down_left", "left", "up_left", "up", "up_right")


@dataclass
class Station:
    start: pygame.Vector2
    end: pygame.Vector2
    capacity: int
    count: int

    @classmethod
    def from_line(cls, start, end):
        start, end = pygame.Vector2(start), pygame.Vector2(end)
        capacity = max(4, round(start.distance_to(end) / 10))
        return cls(start, end, capacity, round(capacity * .6))

    def nearest(self, position):
        along = self.end - self.start
        t = (position - self.start).dot(along) / along.length_squared()
        return self.start + along * max(0, min(1, t))

    def slots(self):
        for i in range(self.capacity):
            yield self.start.lerp(self.end, (i + .5) / self.capacity)

    def borrow(self):
        # Rebalance at the limits so every row keeps a scooter and a free space.
        self.count = max(1, self.count - 1)

    def accept(self):
        self.count = min(self.capacity - 1, self.count + 1)


class RidingMap:
    """Surfaces that allow mounting and full speed. CampusMap handles collisions."""

    def __init__(self, campus):
        self.campus = campus
        self.ground = pygame.Mask(campus.size)
        stairs = pygame.Mask(campus.size)
        self.fengyun_landing = None
        for shape in campus.render_shapes:
            if shape.kind in ("road", "小徑") and shape.id != BRIDGE_PATH:
                self.ground.draw(shape.mask, shape.bounds.topleft)
            elif shape.kind == "階梯":
                stairs.draw(shape.mask, shape.bounds.topleft)
                if shape.id == "path227" and shape.lines:
                    points = shape.lines[0][0]
                    top, bottom = sorted((pygame.Vector2(points[0]), pygame.Vector2(points[-1])), key=lambda p: p.y)
                    self.fengyun_landing = top, (bottom - top).normalize()
        # Stair endpoints often overlap a through road or path in the SVG.
        # Only the portion outside the rideable surface blocks scooters.
        stairs.erase(self.ground, (0, 0))
        # Share the campus geometry and swept collision solver, but keep the
        # pedestrian masks intact. A bridge above stairs stays traversable.
        self.collision = copy(campus)
        self.collision.walkable = campus.walkable.copy()
        self.collision.walkable.erase(stairs, (0, 0))
        self.collision.bridge_entry_support = campus.bridge_entry_support.copy()
        self.collision.bridge_entry_support.erase(stairs, (0, 0))

    def crossing_fengyun_landing(self, player, movement):
        """Keep cross traffic on the diagonal road; allow deliberate descent."""
        if self.fengyun_landing is None or player.sidestepping or not any(movement):
            return False
        top, downhill = self.fengyun_landing
        if player.position.distance_squared_to(top) > 14 ** 2:
            return False
        # A heading at least 60 degrees from downhill crosses the opening.
        return (abs(pygame.Vector2(movement).normalize().dot(downhill)) <= .5
                and self.can_stand(player.position, player.radius))

    def can_stand(self, position, radius):
        self.collision.elevation = self.campus.elevation
        return self.collision.can_stand(position, radius)

    def move(self, player, movement, dt, wind, progress, speed_scale=1.0, drift=None):
        self.collision.elevation = self.campus.elevation
        wind.apply(player, self.collision, progress, dt, movement, speed_scale=speed_scale, drift=drift)
        self.campus.elevation = self.collision.elevation

    def on_route(self, position):
        x, y = map(round, position)
        if not (0 <= x < self.campus.size[0] and 0 <= y < self.campus.size[1]):
            return False
        if self.campus.elevation == "bridge" and self.campus.bridge_coordinate(position) > 0:
            return bool(self.campus.bridge_walkable.get_at((x, y)))
        return bool(self.ground.get_at((x, y)))

    def can_mount(self, position, radius):
        return self.on_route(position) and self.can_stand(position, radius)


class Oloo:
    REACH = 9
    # Gameplay estimates. The empty scooter presents less area to a crosswind.
    RIDER_KG = 60
    SCOOTER_KG = 20
    EMPTY_AREA_RATIO = .4
    WIND_RESPONSE_SECONDS = .22

    def __init__(self, campus, *, motion=OlooMotion(), off_road_decel_seconds=DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS):
        self.campus = campus
        self.top_speed = motion.top_speed_multiplier
        # Rates are in walking speeds per second, independent of the speed cap.
        self.accel_rate = (3 / .75) * motion.acceleration_strength
        self.coast_rate = (3 / .55) * motion.coast_strength
        self.brake_rate = (3 / .18) * motion.brake_strength
        self.off_road_decel_rate = (self.top_speed - 1) / off_road_decel_seconds
        self.stations = [Station.from_line(*line) for line in getattr(campus, "oloo_lines", ())]
        self.roads = RidingMap(campus) if self.stations else None
        self.mode = "free"
        self._parked_body = None
        self.wind_velocity = pygame.Vector2()
        self.velocity = pygame.Vector2()
        self.facing = "down"
        self.navigation_target = None

    def toggle_navigation(self, position):
        """Keep the selected row stable until pickup or cancellation."""
        if self.navigation_target is not None:
            self.navigation_target = None
        elif self.parked is not None:
            self.navigation_target = ("campus", self.parked, "我的 oloo")
        elif position is not None and self.mode == "free" and self.stations:
            nearest = min(self.stations, key=lambda row: row.nearest(position).distance_squared_to(position))
            self.navigation_target = ("campus", nearest.start.lerp(nearest.end, .5), "oloo 租借站")

    def face_movement(self, movement):
        x, y = movement
        if x or y:
            self.facing = FACINGS[round(math.atan2(y, x) * 4 / math.pi) % 8]

    @property
    def riding(self):
        return self.mode == "riding"

    @property
    def pushing(self):
        return self.mode == "pushing"

    @property
    def parked(self):
        return self._parked_body.position if self._parked_body is not None else None

    @property
    def parked_level(self):
        return self._parked_body.elevation if self._parked_body is not None else "ground"

    def station_at(self, position, radius):
        if not self.stations or self.campus.elevation != "ground":
            return None
        nearest = None
        best = self.REACH ** 2
        for station in self.stations:
            point = station.nearest(position)
            distance = point.distance_squared_to(position)
            if distance <= best and self.campus.can_move(position, point, radius):
                best, nearest = distance, station
        return nearest

    def beside_vehicle(self, player):
        return (self.parked is not None and self.parked_level == self.campus.elevation
                and self.parked.distance_squared_to(player.position) <= self.REACH ** 2
                and self.campus.can_move(player.position, self.parked, player.radius))

    def park(self, player):
        self._park_at(player, player.position, self.campus.elevation)

    def _park_at(self, player, position, level):
        self.mode = "parked"
        # Reuse the swept movement solver, with separate contact and bridge state.
        self._parked_body = Player(position, radius=player.radius, speed=player.speed)
        self._parked_body.elevation = level
        self.velocity.update(0, 0)
        self.wind_velocity.update(0, 0)

    def _wind_drift(self, wind, dt):
        """Integrate force per unit mass with linear drag, in walking speeds."""
        if dt <= 0 or (not wind.active and not self.wind_velocity):
            return pygame.Vector2()
        mass = self.SCOOTER_KG + (self.RIDER_KG if self.riding else 0)
        area = 1.0 if self.riding else self.EMPTY_AREA_RATIO
        target = pygame.Vector2()
        if wind.active:
            target = wind.direction * (wind.STRENGTH * area * self.RIDER_KG / mass)
        # Exact mean velocity over this step, including the tail after a gust.
        t = dt / self.WIND_RESPONSE_SECONDS
        change = (target - self.wind_velocity) * -math.expm1(-t)
        self.wind_velocity += change
        if not wind.active and self.wind_velocity.length_squared() < 1e-6:
            self.wind_velocity.update(0, 0)
        return target - change / t

    def update_parked(self, dt, wind):
        body = self._parked_body
        if body is None or (not wind.active and not self.wind_velocity):
            return
        dt = min(.1, max(0, dt))
        drift = self._wind_drift(wind, dt) * body.speed
        self.roads.collision.elevation = body.elevation
        body.move((0, 0), dt, self.roads.collision, drift=drift)

    def _collect(self):
        self._parked_body = None
        self.wind_velocity.update(0, 0)

    def _return(self, station):
        station.accept()
        self.mode = "free"
        self._collect()
        self.velocity.update(0, 0)

    def toggle_ride(self, player):
        if self.riding:
            station = self.station_at(player.position, player.radius)
            if station is None:
                self.park(player)
            else:
                self._return(station)
            return True
        if not self.pushing and not self.beside_vehicle(player):
            return False
        if not self.roads.can_mount(player.position, player.radius):
            return False
        self.mode = "riding"
        self.navigation_target = None
        self._collect()
        return True

    def space(self, player):
        if self.riding:
            return False
        if self.roads and not self.roads.can_stand(player.position, player.radius):
            return False
        station = self.station_at(player.position, player.radius)
        if self.parked is not None:
            if not self.beside_vehicle(player):
                return False
            if station and self.station_at(self.parked, player.radius) is station:
                self._return(station)
            else:
                self._collect()
                self.mode = "pushing"
        elif self.pushing:
            if station:
                self._return(station)
            else:
                self.park(player)
        elif station:
            station.borrow()
            self.mode = "pushing"
        else:
            return False
        self.navigation_target = None
        return True

    def handles_space(self, player, moving):
        if self.pushing or self.beside_vehicle(player):
            return True
        return self.mode == "free" and not moving and self.station_at(player.position, player.radius) is not None

    def prompt(self, player, world_prompt, moving=False):
        station = self.station_at(player.position, player.radius)
        if (station or self.beside_vehicle(player)) and not self.roads.can_stand(player.position, player.radius):
            return world_prompt or "oloo · 請先離開階梯再牽車"
        if self.riding:
            if station:
                return "oloo · F 下車並還車"
            if world_prompt:
                return "oloo · 先按 F 下車再互動"
            if not self.roads.on_route(player.position):
                if self.velocity.length_squared() > 1.001:
                    return "oloo · 路外減速中　F 下車暫停"
                return "oloo · 路外限步行速度　F 下車暫停"
            return "oloo · F 下車暫停"
        if self.pushing:
            if station:
                return "oloo · 空白鍵還車" + ("　F 上車" if self.roads.can_mount(player.position, player.radius) else "")
            if world_prompt:
                return world_prompt + "（車會停在門外）"
            mount = "F 上車" if self.roads.can_mount(player.position, player.radius) else "牽到道路或小徑再按 F 上車"
            return f"oloo · {mount}　空白鍵放手"
        if self.beside_vehicle(player):
            if world_prompt:
                return world_prompt + "　移動中按空白鍵牽車"
            if station and self.station_at(self.parked, player.radius) is station:
                return "oloo · 空白鍵還車"
            return "oloo · 空白鍵牽車" + ("　F 再騎" if self.roads.can_mount(player.position, player.radius) else "")
        if station and not world_prompt:
            if self.parked is not None:
                return "已有保留的 oloo · 按 G 切換找車導航"
            action = "停下後按空白鍵" if moving else "空白鍵"
            return f"{action}免費借 oloo · {station.count} 台可借　{station.capacity - station.count} 位可還"
        return world_prompt

    def ride(self, player, movement, dt, wind, progress, *, braking=False):
        dt = min(.1, max(0, dt))
        direction = pygame.Vector2() if braking else pygame.Vector2(movement)
        if direction.length_squared():
            direction.normalize_ip()
        start = player.position.copy()
        # Sample speed zones at most one map pixel apart, even while coasting.
        if braking:
            self.wind_velocity.update(0, 0)
        max_speed = self.top_speed + max(self.wind_velocity.length(), wind.STRENGTH if wind.active else 0)
        steps = max(1, math.ceil(max_speed * player.speed * dt))
        step_dt = dt / steps
        for _ in range(steps):
            if braking and not self.velocity:
                break
            on_road = self.roads.on_route(player.position)
            target = direction * (self.top_speed if on_road else 1)
            if braking:
                rate = self.brake_rate
            elif not direction:
                rate = self.coast_rate
            elif not on_road and self.velocity.length_squared() > 1:
                rate = self.off_road_decel_rate
            else:
                rate = self.accel_rate
            previous = self.velocity.copy()
            self.velocity.move_towards_ip(target, rate * step_dt)
            average = (previous + self.velocity) * .5
            drift = pygame.Vector2() if braking else self._wind_drift(wind, step_dt) * player.speed
            self.roads.move(player, average, step_dt, wind, progress, speed_scale=average.length(), drift=drift)
        actual = player.position - start
        if dt and not wind.active and actual.length_squared() < 1e-10:
            self.velocity.update(0, 0)
        heading = actual if actual.length_squared() else direction
        self.face_movement(heading)
        return heading

    def dump(self):
        return {
            "counts": [station.count for station in self.stations],
            "mode": self.mode,
            "facing": self.facing,
            "parked": list(self.parked) if self.parked is not None else None,
            "level": self.parked_level,
        }

    def restore(self, data, player, outdoors):
        if not isinstance(data, dict) or not self.stations:
            return
        counts = data.get("counts")
        if isinstance(counts, list):
            for station, count in zip(self.stations, counts):
                if type(count) is int:
                    station.count = min(station.capacity - 1, max(1, count))
        mode = data.get("mode")
        if data.get("facing") in FACINGS:
            self.facing = data["facing"]
        if outdoors and mode in ("riding", "pushing"):
            if self.roads.can_stand(player.position, player.radius):
                self.mode = mode
            else:
                self.park(player)
        elif mode == "parked":
            point = data.get("parked")
            level = "bridge" if data.get("level") == "bridge" else "ground"
            if (isinstance(point, list) and len(point) == 2
                    and all(type(v) in (int, float) and 0 <= v < limit
                            for v, limit in zip(point, self.campus.size))
                    and self.campus._stand_at_level(point, 0, level)):
                self._park_at(player, point, level)
        # Old saves may have a scooter deep inside a flight of stairs. Park
        # it on the nearest clear edge so the player can collect it on foot.
        if self.parked is not None and self.parked_level == "ground":
            clear = self.roads.collision._stand_at_level
            if not clear(self.parked, player.radius, "ground"):
                for distance in range(1, 65):
                    edge = [self.parked + (dx, dy) for i in range(-distance, distance + 1)
                            for dx, dy in ((i, -distance), (i, distance), (-distance, i), (distance, i))]
                    options = [pt for pt in edge if clear(pt, player.radius, "ground")]
                    if options:
                        self.parked.update(min(options, key=self.parked.distance_squared_to))
                        break
