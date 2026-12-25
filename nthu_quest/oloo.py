"""Campus scooter parking, rentals and terrain-dependent speed limits."""
from .strings import tr
from copy import copy
from dataclasses import dataclass
import math
from random import Random

import pygame

from .map_manager import BRIDGE_PATH
from .oloo_art import FACINGS, facing_axis
from .player import Player
from .road_assist import RoadAssist, turn
from .settings import DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS, OlooMotion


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
        self.asphalt = pygame.Mask(campus.size)
        stairs = pygame.Mask(campus.size)
        self.fengyun_landing = None
        for shape in campus.render_shapes:
            if shape.kind in ("road", "小徑") and shape.id != BRIDGE_PATH:
                self.ground.draw(shape.mask, shape.bounds.topleft)
                if shape.kind == "road":
                    self.asphalt.draw(shape.mask, shape.bounds.topleft)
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
        self.network = campus.road_network.without("階梯")
        self.assist = RoadAssist(self.network)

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

    def can_move(self, start, end, radius):
        self.collision.elevation = self.campus.elevation
        return self.collision.can_move(start, end, radius)

    def move(self, player, movement, dt, wind, progress, speed_scale=1.0, drift=None, *, sprint=False):
        self.collision.elevation = self.campus.elevation
        wind.apply(player, self.collision, progress, dt, movement, sprint=sprint, speed_scale=speed_scale, drift=drift)
        self.campus.elevation = self.collision.elevation

    def on_route(self, position):
        x, y = map(round, position)
        if not (0 <= x < self.campus.size[0] and 0 <= y < self.campus.size[1]):
            return False
        if self.campus.elevation == "bridge" and self.campus.bridge_coordinate(position) > 0:
            return bool(self.campus.bridge_walkable.get_at((x, y)))
        return bool(self.ground.get_at((x, y)))

    def on_asphalt(self, position):
        """On a road surface in the open, not on the bridge or in its shade."""
        x, y = map(round, position)
        return (self.campus.elevation == "ground" and 0 <= x < self.campus.size[0] and 0 <= y < self.campus.size[1]
                and bool(self.asphalt.get_at((x, y))) and not self.campus.bridge_walkable.get_at((x, y)))

    def steer(self, player, heading, speed, strength):
        """Bend the pressed heading towards the road ahead, while on that road."""
        if not strength or not self.on_route(player.position):
            return heading
        # Look further ahead when faster, so the way into a bend stays smooth.
        lookahead = 10 + speed * player.speed * .16

        def clear(start, end):
            # Road all the way, and nothing solid within the next few steps.
            steps = max(1, math.ceil(start.distance_to(end) / 2))
            return (all(self.on_route(start.lerp(end, i / steps)) for i in range(1, steps + 1))
                    and self.can_move(start, start.move_towards(end, 6), player.radius))

        ahead = self.assist.steer(player.position, heading, lookahead, self.campus.elevation, clear)
        return heading.rotate(turn(heading, ahead) * strength)

    def can_mount(self, position, radius):
        return self.on_route(position) and self.can_stand(position, radius)


class Oloo:
    REACH = 9
    # Gameplay estimates. The empty scooter presents less area to a crosswind.
    RIDER_KG = 60
    SCOOTER_KG = 20
    EMPTY_AREA_RATIO = .4
    WIND_RESPONSE_SECONDS = .22
    # Released faster than walking pace, the empty scooter rolls on and slows
    # like a coasting rider. Above this share of top speed it loses balance:
    # it stays up until it slows to walking pace, then topples and scrapes.
    FALL_SPEED_RATIO = .7
    SCRAPE_FRICTION_RATIO = 3
    # Wheels roll only along the deck. A gust closer to square-on than 45
    # degrees tips a standing scooter over; at 45 degrees it still rolls.
    TIP_COSINE = math.cos(math.radians(45)) - 1e-6
    # Toppling shows 30 and 60 degree frames before the scooter lies flat.
    TOPPLE_FRAME_SECONDS = .06
    # Degrees per second the roll swings towards the pressed heading. Going
    # back the way it came brakes first instead of swinging round.
    TURN_RATE = 540
    REVERSE_ANGLE = 150

    def __init__(self, campus, *, motion=OlooMotion(), off_road_decel_seconds=DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS,
                 rng=None):
        self.campus = campus
        self.rng = rng or Random()
        self.top_speed = motion.top_speed_multiplier
        # Rates are in walking speeds per second, independent of the speed cap.
        self.accel_rate = (3 / .75) * motion.acceleration_strength
        self.coast_rate = (3 / .55) * motion.coast_strength
        self.brake_rate = (3 / .18) * motion.brake_strength
        self.turn_rate = self.TURN_RATE * motion.turn_strength
        self.road_assist = motion.road_assist
        self.off_road_decel_rate = (self.top_speed - 1) / off_road_decel_seconds
        self.stations = [Station.from_line(*line) for line in getattr(campus, "oloo_lines", ())]
        self.roads = RidingMap(campus) if self.stations else None
        self.mode = "free"
        self._parked_body = None
        self.wind_velocity = pygame.Vector2()
        self.velocity = pygame.Vector2()
        # The unattended scooter's own roll, in walking speeds.
        self.slide_velocity = pygame.Vector2()
        # 0 while standing, else the side it lies on: +1 or -1 times the
        # heading turned 90 degrees clockwise on screen.
        self.fallen = 0
        self._topple_side = 0
        self.fall_time = 0.0
        self.facing = "down"
        self.navigation_target = None

    def toggle_navigation(self, position):
        """Keep the selected row stable until pickup or cancellation."""
        if self.navigation_target is not None:
            self.navigation_target = None
        elif self.parked is not None:
            self.navigation_target = ("campus", self.parked, tr('oloo.self_navigation_target_01'))
        elif position is not None and self.mode == "free" and self.stations:
            nearest = min(self.stations, key=lambda row: row.nearest(position).distance_squared_to(position))
            self.navigation_target = ("campus", nearest.start.lerp(nearest.end, .5), tr('oloo.self_navigation_target_02'))

    def face_movement(self, movement):
        x, y = movement
        # Following a road that runs between two of the eight views would
        # otherwise flicker between them.
        if (x or y) and abs(turn(facing_axis(self.facing), pygame.Vector2(x, y))) > 30:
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

    def park_beside(self, player, doors):
        """Leave the scooter a few steps from the doors, so Space can take it along again.

        Inside the reach of a door Space always goes in, and the player comes
        back out exactly there."""
        near = [door for door in doors if door.bounds.inflate(80, 80).collidepoint(player.position)]
        spots = []
        for distance in range(8, 31):
            for angle in range(0, 360, 15):
                spot = player.position + pygame.Vector2(distance, 0).rotate(angle)
                if (not any(door.touches(spot, player.radius + 2) for door in near)
                        and self.roads.can_stand(spot, player.radius)
                        and self.campus.can_move(player.position, spot, player.radius)):
                    # A spot below the door is not hidden by the building or the player.
                    spots.append((distance - (spot.y - player.position.y) * .4, tuple(spot)))
            if spots and distance >= spots[0][0] + 6:
                break
        self._park_at(player, min(spots)[1] if spots else player.position, self.campus.elevation)

    def _park_at(self, player, position, level):
        self.mode = "parked"
        # Reuse the swept movement solver, with separate contact and bridge state.
        self._parked_body = Player(position, radius=player.radius, speed=player.speed)
        self._parked_body.elevation = level
        self.velocity.update(0, 0)
        self.wind_velocity.update(0, 0)
        self._settle()

    def _settle(self, fallen=0):
        self.slide_velocity.update(0, 0)
        self.fallen = fallen
        self._topple_side = 0
        self.fall_time = 3 * self.TOPPLE_FRAME_SECONDS

    def _topple(self, side):
        self.fallen = side
        self._topple_side = 0
        self.fall_time = 0.0

    @property
    def fallen_lean(self):
        """Degrees from upright for the lying sprite, animating a fresh fall."""
        return min(90, 30 * (1 + int(self.fall_time / self.TOPPLE_FRAME_SECONDS)))

    def falls_at(self, speed):
        return speed > self.FALL_SPEED_RATIO * self.top_speed

    def _crosswind_side(self, wind):
        """The side a gust tips a standing scooter onto, or 0 if it rolls instead."""
        if not wind.active or not wind.direction:
            return 0
        axis = facing_axis(self.facing)
        gust = wind.direction.normalize()
        if abs(gust.dot(axis)) >= self.TIP_COSINE:
            return 0
        return 1 if gust.dot(axis.rotate(90)) > 0 else -1

    def _wind_drift(self, wind, dt):
        """Integrate force per unit mass with linear drag, in walking speeds."""
        if dt <= 0 or (not wind.active and not self.wind_velocity):
            return pygame.Vector2()
        mass = self.SCOOTER_KG + (self.RIDER_KG if self.riding else 0)
        area = 1.0 if self.riding else self.EMPTY_AREA_RATIO
        target = pygame.Vector2()
        if wind.active and not self.fallen:
            target = wind.direction * (wind.strength * area * self.RIDER_KG / mass)
            if not self.riding:
                # A standing scooter's wheels let it roll only along the deck.
                axis = facing_axis(self.facing)
                target = axis * target.dot(axis)
        # Exact mean velocity over this step, including the tail after a gust.
        t = dt / self.WIND_RESPONSE_SECONDS
        change = (target - self.wind_velocity) * -math.expm1(-t)
        self.wind_velocity += change
        if not target and self.wind_velocity.length_squared() < 1e-6:
            self.wind_velocity.update(0, 0)
        return target - change / t

    def _slide(self, dt):
        """Mean roll velocity over dt under constant friction, exact at any frame rate."""
        speed = self.slide_velocity.length()
        if not speed:
            return pygame.Vector2()
        heading = self.slide_velocity / speed
        travelled, remaining = 0.0, dt
        while remaining > 0 and speed > 0:
            if self._topple_side and speed <= 1:
                self._topple(self._topple_side)
            # A balancing scooter only topples once it has slowed to walking pace.
            floor = 1 if self._topple_side else 0
            rate = self.coast_rate * (self.SCRAPE_FRICTION_RATIO if self.fallen else 1)
            stop = (speed - floor) / rate
            if stop <= remaining:
                t, end = stop, floor
            else:
                t, end = remaining, speed - rate * remaining
            travelled += (speed + end) * t / 2
            speed, remaining = end, remaining - t
        if self._topple_side and speed <= 1:
            self._topple(self._topple_side)
        self.slide_velocity.update(heading * speed)
        return heading * (travelled / dt)

    def _hit_obstacle(self, moved):
        """Keep only the part of the roll that the wall let through."""
        if moved.length_squared() < 1e-10:
            self.slide_velocity.update(0, 0)
        else:
            along = moved.normalize()
            self.slide_velocity.update(along * max(0.0, self.slide_velocity.dot(along)))
        if self._topple_side and self.slide_velocity.length() <= 1:
            self._topple(self._topple_side)

    def update_parked(self, dt, wind):
        body = self._parked_body
        if body is None:
            return
        dt = min(.1, max(0, dt))
        if not dt:
            return
        if self.fallen:
            self.fall_time = min(1.0, self.fall_time + dt)
        else:
            side = self._crosswind_side(wind)
            if side:
                self._topple(side)
        if not (wind.active or self.wind_velocity or self.slide_velocity):
            return
        drift = (self._wind_drift(wind, dt) + self._slide(dt)) * body.speed
        self.roads.collision.elevation = body.elevation
        start = body.position.copy()
        body.move((0, 0), dt, self.roads.collision, drift=drift)
        moved = body.position - start
        if self.slide_velocity and moved.distance_squared_to(drift * dt) > 1e-8:
            self._hit_obstacle(moved)

    def _collect(self):
        self._parked_body = None
        self.wind_velocity.update(0, 0)
        self._settle()

    def _return(self, station):
        station.accept()
        self.mode = "free"
        self._collect()
        self.velocity.update(0, 0)

    def _dismount(self, player, falls):
        velocity = self.velocity.copy()
        self.park(player)
        if falls or velocity.length() > 1.001:
            self.slide_velocity.update(velocity)
        if falls:
            self._topple_side = self.rng.choice((-1, 1))

    def throw_rider(self, player):
        """The scooter rolls on without its rider, then falls over."""
        self._dismount(player, True)

    def toggle_ride(self, player):
        if self.riding:
            # A scooter that would fall over is not accepted by the row.
            falls = self.falls_at(self.velocity.length())
            station = self.station_at(player.position, player.radius)
            if station is None or falls:
                self._dismount(player, falls)
            else:
                self._return(station)
            return True
        if not self.pushing and not self.beside_vehicle(player):
            return False
        if not self.roads.can_mount(player.position, player.radius):
            # Off the roads F still takes the scooter along, also at a door where Space goes in.
            if self.pushing or not self.roads.can_stand(player.position, player.radius):
                return False
            self.mode = "pushing"
            self.navigation_target = None
            self._collect()
            return True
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

    def prompt(self, player, world_prompt, moving=False, at_door=False):
        station = self.station_at(player.position, player.radius)
        if (station or self.beside_vehicle(player)) and not self.roads.can_stand(player.position, player.radius):
            return world_prompt or tr('oloo.prompt_01')
        if self.riding:
            if station:
                return tr('oloo.prompt_16') if self.falls_at(self.velocity.length()) else tr('oloo.prompt_02')
            if world_prompt:
                return tr('oloo.prompt_03')
            if not self.roads.on_route(player.position):
                if self.velocity.length_squared() > 1.001:
                    return tr('oloo.prompt_04')
                return tr('oloo.prompt_05')
            return tr('oloo.prompt_06')
        if self.pushing:
            if station:
                return tr('oloo.prompt_07') + (tr('oloo.prompt_08') if self.roads.can_mount(player.position, player.radius) else "")
            if world_prompt:
                return world_prompt + (tr('oloo.prompt_09') if at_door else "")
            mount = tr('oloo.mount_01') if self.roads.can_mount(player.position, player.radius) else tr('oloo.mount_02')
            return tr('oloo.prompt_10', mount=(mount))
        if self.beside_vehicle(player):
            # Collecting a fallen scooter stands it up first, in the same press.
            fallen = bool(self.fallen)
            if world_prompt:
                if self.roads.can_mount(player.position, player.radius):
                    return world_prompt + (tr('oloo.prompt_20') if fallen else tr('oloo.prompt_13'))
                return world_prompt + (tr('oloo.prompt_17') if fallen else tr('oloo.prompt_11'))
            if station and self.station_at(self.parked, player.radius) is station:
                return tr('oloo.prompt_18') if fallen else tr('oloo.prompt_07')
            collect = tr('oloo.prompt_19') if fallen else tr('oloo.prompt_12')
            mount = tr('oloo.prompt_20') if fallen else tr('oloo.prompt_13')
            return collect + (mount if self.roads.can_mount(player.position, player.radius) else "")
        if station and not world_prompt:
            if self.parked is not None:
                return tr('oloo.prompt_14')
            action = tr('oloo.action_01') if moving else tr('oloo.action_02')
            return tr('oloo.prompt_15', action=(action), count=(station.count), value=(station.capacity - station.count))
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
        max_speed = self.top_speed + max(self.wind_velocity.length(), wind.strength if wind.active else 0)
        steps = max(1, math.ceil(max_speed * player.speed * dt))
        step_dt = dt / steps
        for _ in range(steps):
            if braking and not self.velocity:
                break
            on_road = self.roads.on_route(player.position)
            previous = self.velocity.copy()
            heading, reversing = direction, False
            if direction:
                heading = self.roads.steer(player, direction, previous.length(), self.road_assist)
                angle = turn(previous, heading) if previous else 0
                reversing = abs(angle) > self.REVERSE_ANGLE
                if not reversing:
                    limit = self.turn_rate * step_dt
                    self.velocity.rotate_ip(max(-limit, min(limit, angle)))
            target = heading * (self.top_speed if on_road else 1)
            if braking or reversing:
                rate = self.brake_rate
            elif not direction:
                rate = self.coast_rate
            elif not on_road and self.velocity.length_squared() > 1:
                rate = self.off_road_decel_rate
            else:
                rate = self.accel_rate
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
            # A save mid-roll keeps the scooter where it is, without its speed.
            "fallen": self.fallen or self._topple_side,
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
                fallen = data.get("fallen")
                if type(fallen) is int and fallen in (-1, 1):
                    self._settle(fallen)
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
