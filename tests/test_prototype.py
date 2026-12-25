import os
import math
import sys
from pathlib import Path
import unittest
import heapq
from collections import defaultdict
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame
from nthu_quest.map_manager import CampusMap, MAP_LAYERS, contours
from nthu_quest.player import Player
from nthu_quest.quest import Quest, FirstQuest, ATMQuest
from svgelements import Path as SvgPath
from nthu_quest.camera import Camera
from nthu_quest.settings import load_follow_zoom
from nthu_quest.user_settings import UserSettings
from nthu_quest import game
from shared_maps import campus_map


class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_real_svg_and_approaches(self):
        self.assertEqual(self.campus.size, (4000, 4000))
        self.assertEqual(set(self.campus.layer_counts), MAP_LAYERS)
        self.assertTrue(all(count > 0 for count in self.campus.layer_counts.values()))
        for name in ("新齋", "第四綜合大樓"):
            self.assertIn(name, self.campus.landmarks)
            self.assertTrue(self.campus.can_stand(self.campus.landmarks[name].entrance))
        atm = self.campus.atms["郵局"]
        self.assertTrue(self.campus.can_stand(atm.entrance, radius=3))
        self.assertLess(pygame.Vector2(atm.bounds.center).distance_to((1975.53, 2559.82)), 2)
        self.assertLess(atm.entrance.distance_to(atm.bounds.center), 18)
        self.assertFalse(self.campus.can_stand((-1, 0)))
        self.assertFalse(self.campus.can_stand((0, 0)))
        self.assertFalse(self.campus.can_stand((20, 20)))  # Inside the canvas, outside terrain.

    def test_curves_and_separate_contours(self):
        polygons = list(contours(SvgPath("M0 0 h100 v100 h-100 z M20 20 h20 v20 h-20 z")))
        self.assertEqual(len(polygons), 2)
        curve = list(contours(SvgPath("M0 0 C0 100 100 100 100 0 Z")))[0]
        self.assertGreater(len(curve), 10)
        self.assertGreater(max(y for _, y in curve), 15)

    def test_normalized_speed_and_collision(self):
        class EmptyMap:
            def can_stand(self, p, radius):
                return p.x <= 20 and p.y <= 20
        cardinal, diagonal = Player((0, 0)), Player((0, 0))
        cardinal.move((1, 0), 0.1, EmptyMap())
        diagonal.move((1, 1), 0.1, EmptyMap())
        self.assertAlmostEqual(cardinal.position.length(), 135*0.65*0.1)
        self.assertAlmostEqual(cardinal.position.length(), diagonal.position.length())
        cardinal.move((1, 1), 10, EmptyMap(), sprint=True)
        self.assertLessEqual(cardinal.position.x, 20)
        self.assertGreater(cardinal.position.y, 0)  # Slide along the wall.
        self.assertLessEqual(cardinal.position.length(), 40)

    def test_arrival_latches_and_resets(self):
        quest = Quest()
        destination = pygame.Vector2(100, 100)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertFalse(quest.completed)
        quest.update(destination + (24, 0), destination)
        self.assertTrue(quest.completed)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertTrue(quest.completed)
        quest.reset()
        self.assertFalse(quest.completed)

    def test_atm_requires_nearby_interaction_and_reachable_approach(self):
        quest = ATMQuest()
        target = self.campus.atms["郵局"].entrance
        quest.update(target, target)
        self.assertFalse(quest.completed, "Arriving alone must not withdraw cash")
        quest.update(target+(9, 0), target, interact=True)
        self.assertFalse(quest.completed, "An action must not complete a distant ATM")
        quest.update(target, target, interact=True, reachable=False)
        self.assertFalse(quest.completed, "Walls must prevent interaction")
        self.assertTrue(quest.can_interact(target+(8, 0), target))
        quest.update(target, target, interact=True)
        self.assertTrue(quest.completed)
        self.assertFalse(quest.can_interact(target, target))
        quest.update(target+(100, 0), target, interact=True)
        self.assertTrue(quest.completed)
        quest.reset()
        self.assertFalse(quest.completed)

    def test_untracked_atm_requires_item_and_confirmation_and_resets_in_game_loop(self):
        atm = ATMQuest()
        first = FirstQuest()
        progress = game.Progress(first=first, atm=atm)
        progress.activate("atm")
        snapshots = []
        frames = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]

        def events():
            snapshots.append((first.completed, atm.completed, progress.cash, progress.tracked))
            return frames.pop(0)

        with patch.object(sys, "argv", ["main.py", "--scene", "campus", "--at", *map(str, self.campus.atms["郵局"].entrance)]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "FirstQuest", return_value=first), \
             patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(game, "Progress", return_value=progress), \
             patch.object(game.CampusRenderer, "prepare_overview"), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", return_value=defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()
        self.assertEqual(snapshots[:6], [(False, False, 0, "campus")]*6)
        self.assertEqual(snapshots[6:10], [(False, True, 500, "campus")]*4)

    def test_real_postal_atm_screen_is_visible_on_its_supporting_facade(self):
        renderer = game.CampusRenderer(self.campus)
        atm = self.campus.atms["郵局"]
        region = atm.bounds.inflate(30, 40)
        image = renderer._region(region)
        colors = [image.get_at((x, y)) for y in range(image.get_height())
                  for x in range(image.get_width())]
        self.assertIn(pygame.Color("#88c7bc"), colors)
        self.assertIn(pygame.Color("#f0ce62"), colors)

    def test_wall_slide_uses_only_tangential_velocity(self):
        for wall_angle in (0, 27, 45, 90, 180):
            normal = pygame.Vector2(1, 0).rotate(wall_angle)
            tangent = normal.rotate(90)

            class Wall:
                def can_stand(self, p, radius):
                    return p.dot(normal) <= 1e-9

            for incidence in (15, 30, 45, 75):
                for sprint in (False, True):
                    with self.subTest(wall=wall_angle, incidence=incidence, sprint=sprint):
                        player = Player((0, 0))
                        direction = normal.rotate(incidence)
                        for _ in range(20):
                            player.move(direction, 0.05, Wall(), sprint=sprint)
                            self.assertTrue(Wall().can_stand(player.position, player.radius))
                        expected = Player.SPEED * (1.5 if sprint else 1) * math.sin(math.radians(incidence))
                        self.assertAlmostEqual(player.position.dot(tangent), expected, delta=0.05)
                        before = player.position.copy()
                        player.move((0, 0), 1, Wall())
                        self.assertEqual(player.position, before)

    def test_head_on_dead_zone_prevents_unwanted_sideways_movement(self):
        for wall_angle in (0, 27, 45, 90, 180):
            normal = pygame.Vector2(1, 0).rotate(wall_angle)

            class Wall:
                def can_stand(self, p, radius):
                    return p.dot(normal) <= 1e-9

            for incidence in (0, -1, 1, -2.9, 2.9):
                with self.subTest(wall=wall_angle, incidence=incidence):
                    player = Player((0, 0))
                    for _ in range(30):
                        player.move(normal.rotate(incidence), 1/60, Wall())
                    self.assertLess(player.position.length(), 0.001)
            for incidence in (-4, 4):
                player = Player((0, 0))
                player.move(normal.rotate(incidence), 0.1, Wall())
                self.assertGreater(player.position.length(), Player.SPEED*0.1*math.sin(math.radians(4))*0.95)

    def test_raster_walls_slide_without_sticking_or_penetration(self):
        for wall_angle in (0, 5, 10, 15, 20, 27, 45, 70, 85, 90, 180):
            normal = pygame.Vector2(1, 0).rotate(wall_angle)
            tangent = normal.rotate(90)
            campus = CampusMap.__new__(CampusMap)
            campus.size = (400, 400)
            campus.walkable = pygame.Mask(campus.size)
            center = pygame.Vector2(200, 200)
            # The real loader indexes these SVG edges into nearby map cells.
            edge = (center-tangent*500, center+tangent*500)
            campus.collision_edges = {(x, y): [edge] for x in range(7) for y in range(7)}
            for y in range(400):
                for x in range(400):
                    if (pygame.Vector2(x, y)-center).dot(normal) <= 0:
                        campus.walkable.set_at((x, y))
            for incidence in (15, 45, 75):
                with self.subTest(wall=wall_angle, incidence=incidence):
                    player = Player(center-normal*5, radius=3)
                    start = player.position.copy()
                    for _ in range(60):
                        player.move(normal.rotate(incidence), 1/60, campus)
                        self.assertTrue(campus.can_stand(player.position, player.radius))
                    expected = Player.SPEED * math.sin(math.radians(incidence))
                    self.assertAlmostEqual((player.position-start).dot(tangent), expected, delta=expected*0.05)
                    before = player.position.copy()
                    for _ in range(30):
                        player.move(normal, 1/60, campus)
                    self.assertAlmostEqual((player.position-before).dot(tangent), 0, delta=0.001)

    def test_camera_zoom_and_boundary_clamping(self):
        class Map:
            size = (1000, 1000)
            surface = pygame.Surface(size)

        screen = pygame.Surface((900, 800))
        viewport = pygame.Rect(0, 112, 880, 660)
        camera = Camera()
        zoom, origin = camera.draw(screen, Map(), (500, 500), viewport)
        self.assertAlmostEqual(zoom, load_follow_zoom())
        self.assertEqual(pygame.Vector2(500, 500)*zoom+origin, viewport.center)
        self.assertAlmostEqual(camera.follow_zoom, zoom)
        _, origin = camera.draw(screen, Map(), (0, 0), viewport)
        self.assertEqual(origin, viewport.topleft)
        _, origin = camera.draw(screen, Map(), (1000, 1000), viewport)
        self.assertEqual(pygame.Vector2(1000, 1000)*zoom+origin, viewport.bottomright)

    def test_zoom_animation_is_smooth_reversible_and_frame_rate_independent(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        camera = Camera()
        camera.toggle()
        self.assertEqual(camera.blend, 0)  # Toggling must not jump the view.
        values = []
        for _ in range(60):
            camera.update(1/60)
            values.append(camera.blend)
        self.assertTrue(all(0 <= a <= b <= 1 for a, b in zip(values, values[1:])))
        self.assertGreater(values[-1], 0.999)
        other = Camera()
        other.toggle()
        for _ in range(30):
            other.update(1/30)
        self.assertAlmostEqual(camera.blend, other.blend, places=7)
        before, velocity = camera.blend, camera.velocity
        camera.toggle()
        self.assertEqual((camera.blend, camera.velocity), (before, velocity))
        for _ in range(120):
            camera.update(1/60)
        self.assertEqual(camera.blend, 0)
        camera.toggle()
        camera.update(2)
        zoom, origin = camera.transform((4000, 4000), (200, 300), viewport)
        self.assertLessEqual(4000*zoom, viewport.height-40+0.001)
        self.assertEqual(pygame.Vector2(2000, 2000)*zoom+origin, viewport.center)
        camera = Camera()
        for _ in range(20):
            before = camera.blend
            camera.toggle()
            self.assertEqual(camera.blend, before)
            for _ in range(6):
                camera.update(1/60)
                self.assertTrue(0 <= camera.blend <= 1)

    def test_zoom_rendering_at_intermediate_scales_preserves_ui_and_projection(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        screen = pygame.Surface((1200, 820))
        screen.fill("red")
        camera = Camera()
        for blend in (0, 0.1, 0.3, 0.5, 0.7, 0.9, 1):
            camera.blend = blend
            zoom, origin = camera.draw(screen, self.campus, (30, 30), viewport)
            self.assertGreater(zoom, 0)
            self.assertEqual(screen.get_at((900, 400)), pygame.Color("red"))
            if blend == 1:
                self.assertEqual(pygame.Vector2(self.campus.size)/2*zoom+origin, viewport.center)

    def test_space_sidesteps_left_shift_runs_and_focus_recovers_in_game_loop(self):
        deltas = []
        sidestep_triggers = []

        class RecordingPlayer(Player):
            def start_sidestep(self, direction=(0, 0)):
                result = super().start_sidestep(direction)
                sidestep_triggers.append((tuple(result[0]), result[1]))
                return result

            def move(self, *args, **kwargs):
                before = self.position.copy()
                super().move(*args, **kwargs)
                deltas.append(self.position - before)

            def update_sidestep(self, dt, campus, **kwargs):
                before = self.position.copy()
                active = super().update_sidestep(dt, campus, **kwargs)
                deltas.append(self.position - before)
                return active

        class FixedClock:
            def tick(self, rate):
                return 20

        # Space alone sidesteps left then right; Space+A sidesteps left faster
        # than walking; walking back with D is faster only with the left Shift.
        # Focus recovery and window close use the real loop.
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)],
            *([[]] * 12),
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYUP, key=pygame.K_a),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LSHIFT)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_LSHIFT),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RSHIFT)],
            [pygame.event.Event(pygame.WINDOWFOCUSGAINED)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        states = [
            {pygame.K_SPACE: True},
            {pygame.K_SPACE: True},
            {pygame.K_SPACE: True, pygame.K_a: True},
            *([{pygame.K_a: True}] * 12),
            {pygame.K_LSHIFT: True, pygame.K_d: True},
            {pygame.K_RSHIFT: True, pygame.K_d: True},
            {pygame.K_d: True},
            {},
        ]
        with patch.object(sys, "argv", ["main.py", "--scene", "campus"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Player", RecordingPlayer), \
             patch.object(game, "load_user_settings", UserSettings), \
             patch.object(game, "play_sidestep_sfx") as play_sfx, \
             patch.object(game, "load_sprint_multiplier", return_value=1.8), \
             patch.object(pygame.time, "Clock", FixedClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, s) for s in states]), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "stop_text_input", wraps=pygame.key.stop_text_input) as stop_text:
            game.main()
            self.assertEqual(stop_text.call_count, 2)
        self.assertEqual(
            sidestep_triggers,
            [((-1.0, 0.0), True), ((1.0, 0.0), True), ((-1.0, 0.0), False)],
        )
        self.assertEqual(play_sfx.call_count, 3)
        self.assertLess(deltas[0].x, 0)
        self.assertGreater(deltas[1].x, 0)
        self.assertGreater(abs(deltas[2].x), deltas[15].x)
        # Holding the right key would bring up the Filter Keys prompt of Windows.
        self.assertGreater(deltas[17].x, 0)
        self.assertAlmostEqual(deltas[15].x, deltas[17].x * 1.8)
        self.assertAlmostEqual(deltas[16].x, deltas[17].x)
        self.assertEqual(deltas[18].length(), 0)

    def test_walk_from_start_to_destination(self):
        self.walk_route(self.campus.landmarks["第四綜合大樓"].entrance, Quest())

    def test_walk_from_start_to_atm_and_withdraw(self):
        self.walk_route(self.campus.atms["郵局"].entrance, ATMQuest())

    def walk_route(self, target, quest):
        """Find a real route, then replay it through the actual movement system."""
        campus = self.campus
        start = campus.landmarks["新齋"].entrance
        radius = math.ceil(Player.RADIUS / load_follow_zoom())
        step = 4
        frontier = [(start.distance_to(target)/step, 0, (0, 0))]
        previous = {(0, 0): None}
        costs = {(0, 0): 0}
        found = None
        while frontier:
            _, cost, node = heapq.heappop(frontier)
            if cost != costs[node]:
                continue
            point = start + pygame.Vector2(node) * step
            if point.distance_to(target) <= min(18, quest.arrival_radius) and campus.can_move(point, target, radius):
                found = node
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor = (node[0]+dx, node[1]+dy)
                next_cost = cost + 1
                if next_cost >= costs.get(neighbor, math.inf):
                    continue
                candidate = start + pygame.Vector2(neighbor)*step
                # Use the same character radius as the configured game. The
                # extra half-step covers the swept corridor between samples.
                if not campus.can_stand(candidate, radius=radius+step//2):
                    continue
                previous[neighbor] = node
                costs[neighbor] = next_cost
                heapq.heappush(frontier, (next_cost+candidate.distance_to(target)/step,
                                         next_cost, neighbor))
        self.assertIsNotNone(found, f"{getattr(quest, 'title', '目的地')} must have a traversable route")
        route = []
        while found is not None:
            route.append(found)
            found = previous[found]
        player = Player(start, radius=radius)
        for node in reversed(route):
            waypoint = start + pygame.Vector2(node)*step
            for _ in range(2):
                player.move(waypoint-player.position, step / player.SPEED / 2, campus)
            self.assertLess(player.position.distance_to(waypoint), 0.01)
            quest.update(player.position, target, interact=True,
                         reachable=campus.can_move(player.position, target, radius))
        self.assertTrue(quest.completed)


if __name__ == "__main__":
    unittest.main()
