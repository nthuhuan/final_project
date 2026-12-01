"""Outdoor route guidance, entrance choice, and presentation regressions."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.camera import Camera
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.hud import GOLD, HUD
from nthu_quest.map_manager import CampusMap
from nthu_quest.navigation import Navigator, draw_road_glow
from nthu_quest.player import Player
from nthu_quest.progress import Progress


def road_map(path):
    """Real loader and real curves, with an unobstructed synthetic plaza."""
    with TemporaryDirectory() as directory:
        source = Path(directory) / "campus.svg"
        source.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            'viewBox="0 0 800 800">'
            '<g inkscape:label="terrain"><rect width="800" height="800" fill="white"/></g>'
            f'<g inkscape:label="road_mid"><path id="route" d="{path}" '
            'fill="none" stroke="blue" stroke-width="20"/></g></svg>',
            encoding="utf-8")
        return CampusMap(source)


def scene_stub(campus, position=(20, 20)):
    return SimpleNamespace(
        campus=campus, scene="campus", maps={"campus": campus},
        player=Player(position, radius=1), portal_spawns={}, portal_links={},
        elevator_stops={}, elevator_buildings={})


class RoadNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = road_map("M80 80 V400 H640")

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.campus.elevation = "ground"
        self.campus.checkpoints = {}
        self.scenes = scene_stub(self.campus)
        self.navigator = Navigator(self.scenes)
        self.target = pygame.Vector2(160, 125)

    def guide(self):
        return self.navigator.toward("campus", self.target, "廣場入口")

    def test_on_road_keeps_route_and_hud_looks_along_the_next_leg(self):
        target = self.guide()
        self.assertEqual(target[1], self.target)
        self.assertEqual(self.navigator.mode, "road")
        self.assertIsNotNone(self.navigator.road_route)
        self.assertEqual(self.navigator.road_route.start.point, pygame.Vector2(20, 20))
        self.assertAlmostEqual(self.navigator.arrow_position.x, 20, places=4)
        self.assertGreater(self.navigator.arrow_position.y, 40)
        self.assertLess(self.navigator.arrow_position.y, 65)

    def test_moving_forward_removes_the_walked_road(self):
        self.guide()
        old_length = self.navigator.road_route.length
        self.scenes.player.position.update(20, 60)
        self.guide()
        route = self.navigator.road_route
        self.assertEqual(self.navigator.mode, "road")
        self.assertAlmostEqual(route.length, old_length - 40, places=3)
        self.assertLess(pygame.Vector2(route.points[0]).distance_to((20, 60)), 0.01)
        self.assertTrue(all(pygame.Vector2(point).y >= 60 - 0.01 for point in route.points))

    def test_arrival_hysteresis_and_return_to_road_guidance(self):
        self.guide()
        self.scenes.player.position.update(148, 100)
        self.guide()
        self.assertEqual(self.navigator.mode, "traditional")
        self.assertIsNone(self.navigator.road_route)
        self.assertEqual(self.navigator.arrow_position, self.target)
        self.scenes.player.position.update(143, 100)
        self.guide()
        self.assertEqual(self.navigator.mode, "traditional", "Small endpoint jitter must not flicker")
        self.scenes.player.position.update(132, 100)
        self.guide()
        self.assertEqual(self.navigator.mode, "road")

    def test_indoor_scene_restores_direct_arrow(self):
        self.guide()
        floor = SimpleNamespace(size=(200, 200), walkable=pygame.Mask((200, 200), fill=True))
        self.scenes.maps["inside"] = floor
        self.scenes.scene = "inside"
        result = self.navigator.toward("inside", self.target, "室內目的地")
        self.assertEqual(result[1], self.target)
        self.assertEqual(self.navigator.mode, "traditional")
        self.assertIsNone(self.navigator.road_route)
        self.assertEqual(self.navigator.arrow_position, self.target)

    def test_plaza_shortcut_changes_mode_and_uses_distance_hysteresis(self):
        self.guide()
        self.scenes.player.position.update(80, 111)
        self.guide()
        self.assertEqual(self.navigator.mode, "traditional")
        self.assertEqual(self.navigator.arrow_position, self.target)
        self.scenes.player.position.update(80, 106)
        self.guide()
        self.assertEqual(self.navigator.mode, "traditional")
        self.scenes.player.position.update(80, 102)
        self.guide()
        self.assertEqual(self.navigator.mode, "road")

    def test_shorter_straight_line_through_obstacles_does_not_disable_road_guidance(self):
        self.guide()
        self.scenes.player.position.update(80, 111)
        with patch.object(self.campus, "can_move", return_value=False):
            self.guide()
        self.assertEqual(self.navigator.mode, "road")
        self.assertIsNotNone(self.navigator.road_route)

    def test_start_projection_uses_elevation_and_bridge_entrance_is_explicit(self):
        self.campus.checkpoints = {
            "bridge-door": SimpleNamespace(id="bridge-door", name="風雲樓2", center=self.target)}
        for level in ("ground", "bridge"):
            with self.subTest(level=level):
                self.campus.elevation = level
                navigator = Navigator(self.scenes)
                with patch.object(self.campus.road_network, "project",
                                  wraps=self.campus.road_network.project) as project:
                    navigator.toward("campus", self.target, "風雲樓2")
                self.assertTrue(any(call.kwargs.get("level") == level
                                    for call in project.call_args_list))
                self.assertTrue(any(call.kwargs.get("preferred_path") == "path149"
                                    and call.kwargs.get("target")
                                    for call in project.call_args_list))

    def test_switching_targets_resets_arrival_and_clearing_removes_guidance(self):
        self.scenes.player.position.update(148, 100)
        self.guide()
        self.assertEqual(self.navigator.mode, "traditional")
        self.navigator.toward("campus", (20, 20), "另一棟建築")
        self.assertEqual(self.navigator.mode, "road")
        self.assertIsNotNone(self.navigator.road_route)
        self.navigator.clear()
        self.assertIsNone(self.navigator.road_route)
        self.assertIsNone(self.navigator.arrow_position)
        self.assertEqual(self.navigator.mode, "traditional")

    def test_equal_portal_hops_choose_shorter_road_over_closer_straight_line(self):
        campus = road_map("M80 80 V600 H640 V80 H160")
        scenes = scene_stub(campus)
        first, second = pygame.Vector2(40, 20), pygame.Vector2(20, 100)
        campus.checkpoints = {
            "a": SimpleNamespace(name="近卻繞遠入口"),
            "b": SimpleNamespace(name="道路最近入口")}
        inside = SimpleNamespace(size=(200, 200), walkable=pygame.Mask((200, 200), fill=True))
        scenes.maps["inside"] = inside
        for identifier, point in (("a", first), ("b", second)):
            scenes.portal_spawns["campus", identifier] = point
            scenes.portal_spawns["inside", identifier] = point.copy()
            scenes.portal_links["campus", identifier] = ("inside", identifier)
            scenes.portal_links["inside", identifier] = ("campus", identifier)
        navigator = Navigator(scenes)
        result = navigator.toward("inside", (100, 100), "建築內部")
        self.assertEqual(result[1], second)
        self.assertIn("道路最近入口", result[2])
        self.assertEqual(navigator.mode, "road")
        # Once the player is using final-approach guidance, entrance comparison
        # follows straight distance as it did before road navigation existed.
        navigator.mode = "traditional"
        result = navigator.toward("inside", (100, 100), "建築內部")
        self.assertEqual(result[1], first)
        self.assertIn("近卻繞遠入口", result[2])

    def test_final_approach_does_not_oscillate_between_two_entrances(self):
        campus = road_map("M80 240 V600 H640 V240 H200")
        scenes = scene_stub(campus, (20, 60))
        entrances = {"a": pygame.Vector2(50, 60), "b": pygame.Vector2(20, 10)}
        campus.checkpoints = {key: SimpleNamespace(name=key) for key in entrances}
        scenes.maps["inside"] = SimpleNamespace(
            size=(200, 200), walkable=pygame.Mask((200, 200), fill=True))
        for key, point in entrances.items():
            scenes.portal_spawns["campus", key] = point
            scenes.portal_spawns["inside", key] = point.copy()
            scenes.portal_links["campus", key] = ("inside", key)
            scenes.portal_links["inside", key] = ("campus", key)
        navigator = Navigator(scenes)
        first = navigator.toward("inside", (100, 100), "建築內部")
        self.assertEqual(first[1], entrances["b"], "Road distance selects B before final approach")
        self.assertEqual(navigator.mode, "traditional")
        for frame in range(6):
            with self.subTest(frame=frame):
                result = navigator.toward("inside", (100, 100), "建築內部")
                self.assertEqual(result[1], entrances["a"], "Final approach compares straight distance")
                self.assertEqual(navigator.mode, "traditional", "Standing still must not flicker guidance modes")

    def test_same_coordinates_on_another_height_are_not_arrival_or_shortcut(self):
        position = self.scenes.player.position.copy()
        start = SimpleNamespace(point=position + (12, 0), distance=12, path_id="surface")
        end = SimpleNamespace(point=position.copy(), distance=0, path_id="path149")
        ahead = position + (0, 32)
        route = SimpleNamespace(start=start, end=end, length=300,
                                points=(start.point, ahead, end.point),
                                lookahead=lambda distance: ahead)
        network = SimpleNamespace(
            project=lambda point, *, target=False, **kwargs: end if target else start,
            shortest_route=lambda source, destination: route)
        with patch.object(self.campus, "road_network", network):
            for level, end_path in (("ground", "path149"), ("bridge", "surface")):
                with self.subTest(level=level, destination_path=end_path):
                    self.campus.elevation = level
                    end.path_id = end_path
                    navigator = Navigator(self.scenes)
                    navigator.toward("campus", position, "另一高度的入口")
                    self.assertEqual(navigator.mode, "road")
                    self.assertIs(navigator.road_route, route)
                    self.assertEqual(navigator.arrow_position, ahead)

    def test_hud_arrow_uses_route_direction_then_returns_to_target(self):
        self.guide()
        screen = pygame.Surface((1200, 820))
        hud = HUD(Progress())
        original = pygame.draw.polygon

        def heading(navigation_position):
            with patch("pygame.draw.polygon", wraps=original) as draw:
                hud.draw(screen, "校園", ("campus", self.target, "目的地"),
                         self.scenes.player.position, None,
                         navigation_position=navigation_position)
            arrows = [call.args[2] for call in draw.call_args_list if call.args[1] == GOLD]
            self.assertTrue(arrows, "HUD must draw its golden direction arrow")
            tip, left, right = map(pygame.Vector2, arrows[0])
            return (tip - (left + right) / 2).normalize()

        route_heading = heading(self.navigator.arrow_position)
        self.assertAlmostEqual(route_heading.x, 0, places=4)
        self.assertGreater(route_heading.y, 0.99)
        # The game also supports HUD subclasses that retain the old draw API.
        hud.navigation_position = self.navigator.arrow_position
        self.assertLess(heading(None).distance_to(route_heading), 1e-4)
        hud.navigation_position = None
        direct_heading = heading(None)
        expected = (self.target - self.scenes.player.position).normalize()
        self.assertLess(direct_heading.distance_to(expected), 1e-4)

    def test_overview_never_draws_road_glow(self):
        self.guide()
        renderer = CampusRenderer(self.campus)
        renderer.navigation_route = self.navigator.road_route
        screen = pygame.Surface((480, 360))
        viewport = screen.get_rect()
        camera = Camera(2)
        renderer.prepare_overview()
        for overview, blend in ((True, 0), (True, 1), (False, 0.3)):
            with self.subTest(overview=overview, blend=blend):
                camera.overview, camera.blend = overview, blend
                with patch("nthu_quest.navigation.draw_road_glow") as glow:
                    renderer.draw(screen, camera, self.scenes.player.position, viewport)
                self.assertFalse(glow.called)
        camera.overview, camera.blend = False, 0
        with patch("nthu_quest.navigation.draw_road_glow") as glow:
            renderer.draw(screen, camera, self.scenes.player.position, viewport)
        self.assertTrue(glow.called, "Follow camera should show remaining road guidance")

    def test_road_glow_is_steady_and_follows_only_remaining_route(self):
        self.scenes.player.position.update(20, 60)
        self.guide()
        first = pygame.Surface((400, 400), pygame.SRCALPHA)
        second = pygame.Surface((400, 400), pygame.SRCALPHA)
        draw_road_glow(first, self.navigator.road_route, 2, (0, 0))
        draw_road_glow(second, self.navigator.road_route, 2, (0, 0))
        self.assertEqual(pygame.image.tobytes(first, "RGBA"), pygame.image.tobytes(second, "RGBA"))
        self.assertEqual(first.get_at((40, 50)).a, 0, "Walked road must have no light")
        self.assertGreater(first.get_at((40, 160)).a, 0)
        self.assertGreater(first.get_at((160, 200)).r, 240)


if __name__ == "__main__":
    unittest.main()
