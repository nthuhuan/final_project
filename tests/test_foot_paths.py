"""The last stretch between the roads and a door follows ground one can really walk on."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.foot_paths import PAVED, FootPaths
from nthu_quest.navigation import Navigator
from nthu_quest.oloo import Oloo
from nthu_quest.player import Player
from nthu_quest.portals import safe_spawn
from shared_maps import campus_map
from test_road_navigation import road_map, scene_stub

# A hall with a court open to the south, a lakeside path behind it and a road below.
HALL = '<g inkscape:label="buildings"><path id="hall" d="M200 100 H600 V400 H480 V220 H320 V400 H200 Z"/></g>'
LAKESIDE = "M80 640 H720 V60"


def walkable(solver, points):
    return all(solver.can_move(a, b, 1) for a, b in zip(points, points[1:]))


class SyntheticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = road_map(LAKESIDE, HALL)
        cls.door = pygame.Vector2(100, 62)  # At the inner wall of the court.

    def lead(self, start, target, campus=None):
        navigator = Navigator(scene_stub(campus or self.campus, start))
        navigator.toward("campus", target, "中庭的門")
        return navigator

    def test_door_in_a_court_is_not_reached_from_the_path_behind_the_building(self):
        network = self.campus.road_network
        behind = network.project((self.door.x, self.door.y), target=True)
        self.assertGreater(behind.point.x, 175, "By straight distance the lakeside path is the nearest road")
        for start in ((20, 160), (180, 20)):
            with self.subTest(start=start):
                navigator = self.lead(start, self.door)
                route = navigator.road_route
                self.assertEqual(route.points[-1], self.door)
                self.assertTrue(walkable(self.campus, route.points))
                self.assertGreater(max(point[1] for point in route.points), 100, "Only the south side is open")

    def test_leaving_the_court_leads_out_before_joining_a_road(self):
        navigator = self.lead(self.door, (20, 160))
        self.assertTrue(walkable(self.campus, navigator.road_route.points))
        self.assertEqual(navigator.road_route.points[0], self.door)
        self.assertGreater(navigator.arrow_position.y, self.door.y + 20, "The arrow points out of the court")

    def test_following_the_line_reaches_the_door_without_switching_back_and_forth(self):
        scenes = scene_stub(self.campus, (180, 20))
        navigator, player, modes = Navigator(scenes), scenes.player, []
        for _ in range(900):
            navigator.toward("campus", self.door, "中庭的門")
            if modes[-1:] != [navigator.mode]:
                modes.append(navigator.mode)
            ahead = self.door if navigator.road_route is None else navigator.road_route.lookahead(8)
            if player.position.distance_to(self.door) < 2:
                break
            player.move(ahead - player.position, 1 / 60, self.campus)
        self.assertLess(player.position.distance_to(self.door), 2)
        self.assertLessEqual(len(modes), 3, modes)

    def test_lawn_is_crossed_only_when_the_paved_way_is_much_longer(self):
        # A block between start and door, with grass along its left side only.
        block = ('<g inkscape:label="草皮"><rect id="lawn" x="0" y="0" width="240" height="800"/></g>'
                 '<g inkscape:label="buildings"><rect id="block" x="240" y="240" width="{}" height="320"/></g>')
        for width, over_the_lawn in ((320, False), (520, True)):
            with self.subTest(width=width):
                campus = road_map("M40 40 V60", block.format(width))
                leg = FootPaths.of(campus.road_network, campus, 1).approach((100, 180)).leg((100, 20))
                self.assertTrue(walkable(campus, leg))
                self.assertEqual(min(point.x for point in leg) < 60, over_the_lawn)

    def test_a_fence_beside_the_door_is_not_reached_through(self):
        fence = '<g inkscape:label="圍欄障壁"><path id="fence" d="M400 0 V480" fill="none" stroke="black" stroke-width="2"/></g>'
        campus = road_map("M80 80 V720", fence)
        navigator = self.lead((97, 40), (103, 40), campus)  # Six units apart, on both sides.
        self.assertNotEqual(navigator.mode, "traditional", "A door behind a fence has not been reached")
        self.assertGreater(navigator.road_route.length, 150)
        self.assertTrue(walkable(campus, navigator.road_route.points))


class RealCampusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.doors = {point.name: safe_spawn(cls.campus, point, 1) for point in cls.campus.checkpoints.values()
                     if point.name != "風雲樓2"}
        cls.scenes = SimpleNamespace(campus=cls.campus, scene="campus", maps={"campus": cls.campus}, oloo=None,
                                     player=Player((0, 0), radius=1), portal_spawns={}, portal_links={},
                                     elevator_stops={}, elevator_buildings={})

    def setUp(self):
        self.campus.elevation = "ground"

    def route(self, start, goal):
        self.scenes.player.position.update(self.doors[start])
        navigator = Navigator(self.scenes)
        navigator.toward("campus", self.doors[goal], goal)
        return navigator.road_route

    def test_from_the_learning_centre_the_court_doors_are_reached_through_the_court(self):
        # Doors 2 and 3 open onto the court, with the whole building between them and the lake.
        for door in ("第二綜合大樓2", "第二綜合大樓3"):
            with self.subTest(door):
                route = self.route("學習資源中心1", door)
                self.assertLess(route.length, 450)
                self.assertNotIn("path97", {section.path_id for section in route.sections}, "The path along the lake")
                self.assertLess(max(point[0] for point in route.points), 2260)

    def test_lines_from_every_door_can_be_walked_all_the_way(self):
        goals = ("第二綜合大樓3", "第一綜合大樓3", "禮齋2", "劉炯朗館1", "小吃部3")
        for start in self.doors:
            for goal in goals:
                if self.doors[start].distance_to(self.doors[goal]) < 30:
                    continue  # So close that the marker takes over.
                with self.subTest(start=start, goal=goal):
                    route = self.route(start, goal)
                    self.assertEqual(route.points[-1], self.doors[goal])
                    self.assertTrue(walkable(self.campus, route.points))

    def test_scooters_are_led_around_stairs_on_the_last_stretch_too(self):
        roads = Oloo(self.campus).roads
        paths = FootPaths.of(roads.network, roads.collision, 1)
        for name, door in self.doors.items():
            approach = paths.approach(door)
            if approach is None:
                continue
            with self.subTest(name):
                start = roads.network.project((2016, 3137))
                cost, link = approach.from_road(start)
                leg = approach.leg(link.projection.point)
                self.assertTrue(all(roads.can_move(a, b, 1) for a, b in zip(leg, leg[1:])))
                self.assertGreaterEqual(cost, link.cost)
                self.assertGreaterEqual(link.cost, link.projection.point.distance_to(door) * PAVED - 5)


if __name__ == "__main__":
    unittest.main()
