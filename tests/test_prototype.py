import heapq
import math
import os
import sys
from pathlib import Path
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame
from nthu_quest.map_manager import CampusMap, contours
from nthu_quest.building_styles import BUILDING_STYLES
from nthu_quest.player import Player
from nthu_quest.player_art import StudentSprite
from nthu_quest.quest import FirstQuest
from svgelements import Path as SvgPath
from nthu_quest.camera import FOLLOW_ZOOM, Camera
from nthu_quest import game


class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = CampusMap()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_real_svg_and_approaches(self):
        self.assertEqual(self.campus.size, (4000, 4000))
        self.assertEqual(self.campus.layer_counts, {
            "terrain": 1, "road": 1, "water": 6, "buildings": 101,
            "山壁": 12, "草皮": 23, "樹木": 93, "停車位": 65,
            "打造未來的清華": 1, "小徑與階梯": 18, "腳踏車停靠點": 9,
        })
        self.assertEqual(len(self.campus.landmarks), 101)
        self.assertEqual(BUILDING_STYLES.keys(),
                         {name for name in self.campus.landmarks if not name.startswith("unknown ")})
        for name in ("新齋", "第四綜合大樓"):
            self.assertTrue(self.campus.can_stand(self.campus.landmarks[name].entrance))
        self.assertFalse(self.campus.can_stand((-1, 0)))
        self.assertFalse(self.campus.can_stand((0, 0)))

    def test_chenggong_lake_boardwalk_and_solid_terrain(self):
        campus = self.campus
        # A segment of footpath-chenggong-loop that crosses the shoreline.
        shore = pygame.Vector2(1660, 2732)
        over_water = pygame.Vector2(1650, 2734)
        player = Player(shore, radius=math.ceil(Player.RADIUS / FOLLOW_ZOOM))
        distance = shore.distance_to(over_water)
        for _ in range(2):
            player.move(over_water - player.position, distance / player.SPEED / 2, campus)
        self.assertLess(player.position.distance_to(over_water), 0.01)
        for name, point in (("open water", (1650, 3010)), ("cliff", (1648, 2089)),
                            ("tree", (1871, 3445))):
            with self.subTest(terrain=name):
                self.assertFalse(campus.can_stand(point, radius=0))

    def test_curves_and_separate_contours(self):
        polygons = list(contours(SvgPath("M0 0 h100 v100 h-100 z M20 20 h20 v20 h-20 z")))
        self.assertEqual(len(polygons), 2)
        curve = list(contours(SvgPath("M0 0 C0 100 100 100 100 0 Z")))[0]
        self.assertGreater(len(curve), 10)
        self.assertGreater(max(y for _, y in curve), 15)

    def test_student_faces_each_direction_and_walks(self):
        class OpenMap:
            def can_stand(self, position, radius):
                return True

        player = Player((100, 100))
        sprite = StudentSprite()
        images = set()
        for direction, facing in (((0, 1), "down"), ((0, -1), "up"),
                                  ((-1, 0), "left"), ((1, 0), "right")):
            player.move(direction, 0.04, OpenMap())
            self.assertEqual(player.facing, facing)
            walking = sprite.place(player).image
            player.move((0, 0), 0.04, OpenMap())
            idle = sprite.place(player)
            self.assertEqual(idle.rect.midbottom, (round(player.position.x), round(player.position.y) + 2))
            self.assertIsNot(walking, idle.image)
            images.add(pygame.image.tobytes(idle.image, "RGBA"))
        self.assertEqual(len(images), 4)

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
        quest = FirstQuest()
        destination = pygame.Vector2(100, 100)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertFalse(quest.completed)
        quest.update(destination + (24, 0), destination)
        self.assertTrue(quest.completed)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertTrue(quest.completed)
        quest.reset()
        self.assertFalse(quest.completed)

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
                        expected = Player.SPEED * (1.65 if sprint else 1) * math.sin(math.radians(incidence))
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
        self.assertAlmostEqual(zoom, 3)
        self.assertEqual(pygame.Vector2(500, 500)*zoom+origin, viewport.center)
        self.assertAlmostEqual(FOLLOW_ZOOM, zoom)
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

    def test_shift_release_focus_recovery_and_escape_in_game_loop(self):
        distances = []

        class RecordingPlayer(Player):
            def move(self, *args, **kwargs):
                before = self.position.copy()
                super().move(*args, **kwargs)
                distances.append(self.position.distance_to(before))

        # Exercise the real loop: Shift alone, accelerated move, release,
        # focus recovery, normal move, and Escape. Native IME behavior still
        # requires a Windows desktop check; dummy SDL has no Chinese IME.
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LSHIFT)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_LSHIFT)],
            [pygame.event.Event(pygame.WINDOWFOCUSGAINED)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
        ]
        states = [
            {pygame.K_LSHIFT: True},
            {pygame.K_LSHIFT: True, pygame.K_d: True},
            {pygame.K_d: True},
            {pygame.K_d: True},
            {},
        ]
        with patch.object(sys, "argv", ["main.py"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Player", RecordingPlayer), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, s) for s in states]), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "stop_text_input", wraps=pygame.key.stop_text_input) as stop_text:
            game.main()
            self.assertEqual(stop_text.call_count, 2)
        self.assertEqual(distances[0], 0)
        self.assertTrue(all(d > 0 for d in distances[1:4]))
        self.assertEqual(distances[4], 0)

    def test_walk_from_start_to_destination(self):
        """Find a real route, then replay it through the actual movement system."""
        campus = self.campus
        start = campus.landmarks["新齋"].entrance
        target = campus.landmarks["第四綜合大樓"].entrance
        # Use the radius in the live game and a grid fine enough for the
        # corridors between the newly solid slopes and buildings.
        radius = math.ceil(Player.RADIUS / FOLLOW_ZOOM)
        step = 4
        frontier = [(start.distance_to(target), (0, 0))]
        previous = {(0, 0): None}
        found = None
        while frontier:
            distance, node = heapq.heappop(frontier)
            point = start + pygame.Vector2(node) * step
            if distance <= 18:
                found = node
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor = (node[0]+dx, node[1]+dy)
                if neighbor in previous:
                    continue
                candidate = start + pygame.Vector2(neighbor)*step
                if not all(campus.can_stand(p, radius) for p in (point.lerp(candidate, 0.5), candidate)):
                    continue
                previous[neighbor] = node
                heapq.heappush(frontier, (candidate.distance_to(target), neighbor))
        self.assertIsNotNone(found, "The first quest must have a traversable route")
        route = []
        while found is not None:
            route.append(found)
            found = previous[found]
        player = Player(start, radius=radius)
        quest = FirstQuest()
        for node in reversed(route):
            waypoint = start + pygame.Vector2(node)*step
            for _ in range(2):
                player.move(waypoint-player.position, step / player.SPEED / 2, campus)
            self.assertLess(player.position.distance_to(waypoint), 0.01)
            quest.update(player.position, target)
        self.assertTrue(quest.completed)


if __name__ == "__main__":
    unittest.main()
