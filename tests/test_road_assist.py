"""Eight key directions are enough to stay on slanted, curved and branching roads."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.campus_weather import WindGust
from nthu_quest.map_manager import CampusMap
from nthu_quest.navigation import Navigator
from nthu_quest.oloo import Oloo
from nthu_quest.player import Player
from nthu_quest.progress import Progress
from nthu_quest.road_assist import RoadAssist, turn
from nthu_quest.road_navigation import CurveEdge, RoadNetwork
from nthu_quest.settings import OlooMotion
from shared_maps import campus_map

KEYS = [pygame.Vector2(1, 0).rotate(45 * i) for i in range(8)]


def road_campus(*paths, stairs=""):
    """Roads 14 units wide with their centre lines, on open ground."""
    lines = "".join(f'<path id="line{i}" d="{d}" fill="none" stroke="#555" stroke-width="{{0}}"/>'
                    for i, d in enumerate(paths))
    with TemporaryDirectory() as directory:
        source = Path(directory) / "campus.svg"
        source.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 2400 2400">'
            '<g inkscape:label="terrain"><rect width="2400" height="2400" fill="white"/></g>'
            f'<g inkscape:label="road">{lines.format(56)}</g>'
            f'<g inkscape:label="road_mid">{lines.format(4)}</g>'
            f'<g inkscape:label="階梯">{stairs}</g>'
            '<g id="campus-oloo" stroke="green"><path d="M40 2300 h200"/></g></svg>', encoding="utf-8")
        return CampusMap(source)


def rider(campus, position, velocity=(0, 0), **motion):
    rental = Oloo(campus, motion=OlooMotion(**motion))
    rental.mode = "riding"
    rental.velocity.update(velocity)
    return rental, Player(position, radius=1, speed=45)


def ride(rental, player, key, seconds, fps=60):
    """Share of the frames spent off the road while one key direction is held."""
    wind, progress, off = WindGust(), Progress(), 0
    for _ in range(round(seconds * fps)):
        rental.ride(player, key, 1 / fps, wind, progress)
        off += not rental.roads.on_route(player.position)
    return off / round(seconds * fps)


class RoadAssistTests(unittest.TestCase):
    def test_one_key_follows_a_slanted_road_only_with_the_assist(self):
        campus = road_campus("M200 400 L2200 1100")  # 19 degrees below east.
        for fps in (15, 60):
            with self.subTest(fps=fps):
                rental, player = rider(campus, (60, 103))
                self.assertEqual(ride(rental, player, (1, 0), 4, fps), 0)
                self.assertGreater(player.position.x, 350)
        rental, player = rider(campus, (60, 103), road_assist=0)
        self.assertGreater(ride(rental, player, (1, 0), 4), .4)

    def test_both_neighbouring_keys_keep_to_a_road_between_them(self):
        campus = road_campus("M200 400 L2200 1228")  # Half way between east and south-east.
        for key in ((1, 0), (1, 1)):
            rental, player = rider(campus, (60, 104))
            self.assertEqual(ride(rental, player, key, 3), 0)
            self.assertEqual(ride(rental, player, key, 1), 0)

    def test_a_bend_is_followed_and_the_view_does_not_flicker(self):
        campus = road_campus("M200 400 C1000 400 1600 700 2200 1200")
        rental, player = rider(campus, (55, 100))
        wind, progress, views = WindGust(), Progress(), []
        for _ in range(300):
            rental.ride(player, (1, 0), 1 / 60, wind, progress)
            self.assertTrue(rental.roads.on_route(player.position))
            if not views or views[-1] != rental.facing:
                views.append(rental.facing)
        self.assertEqual(views[0], "right")
        self.assertLessEqual(len(views), 2)

    def test_keys_pointing_well_away_from_the_road_are_left_alone(self):
        campus = road_campus("M200 400 H2200")
        assist = RoadAssist(campus.road_network)
        position = pygame.Vector2(200, 103)
        for key in KEYS:
            along = turn(key, pygame.Vector2(1, 0)) in (0, -180)
            steered = assist.steer(position, key, 20)
            self.assertEqual(steered == key, not along)
        rental, player = rider(campus, (200, 100), (2, 0))
        ride(rental, player, (0, 1), .5)
        self.assertFalse(rental.roads.on_route(player.position))
        # Off the road nothing pulls the rider back.
        self.assertEqual(rental.roads.steer(player, pygame.Vector2(1, 0), 2, 1), (1, 0))

    def test_a_junction_takes_the_branch_nearest_the_keys(self):
        campus = road_campus("M200 800 H1200", "M1200 800 L2200 500", "M1200 800 L2200 1500")
        for key, side in (((1, 0), -1), ((1, 1), 1)):
            with self.subTest(key=key):
                rental, player = rider(campus, (230, 200), (2, 0))
                self.assertEqual(ride(rental, player, (1, 0), .7), 0)
                self.assertLess(player.position.x, 300)
                self.assertEqual(ride(rental, player, key, 2.3), 0)
                self.assertGreater((player.position.y - 200) * side, 30)
                self.assertGreater(player.position.x, 380)

    def test_strength_scales_the_correction(self):
        campus = road_campus("M200 400 L2200 1100")
        player = Player((200, 152.5), radius=1, speed=45)
        roads = Oloo(campus).roads
        east = pygame.Vector2(1, 0)
        full, half, none = (east.angle_to(roads.steer(player, east, 2, strength)) for strength in (1, .5, 0))
        self.assertGreater(full, 15)
        self.assertAlmostEqual(half, full / 2, places=4)
        self.assertEqual(none, 0)

    def test_the_bridge_and_the_road_below_never_steer_each_other(self):
        ground = CurveEdge("road", "road_mid", ((0, 0), (100, 30)))
        bridge = CurveEdge("path149", "小徑", ((0, 0), (100, -30)))
        assist = RoadAssist(RoadNetwork([ground, bridge]))
        east = pygame.Vector2(1, 0)
        self.assertGreater(assist.steer(pygame.Vector2(10, 0), east, 20, "ground").y, 0)
        self.assertLess(assist.steer(pygame.Vector2(10, 0), east, 20, "bridge").y, 0)

    def test_it_aims_closer_round_a_corner_and_backs_off_when_wedged(self):
        bend = RoadNetwork([CurveEdge("a", "road_mid", ((0, 0), (40, 0))), CurveEdge("b", "road_mid", ((40, 0), (60, 25)))])
        assist, east = RoadAssist(bend), pygame.Vector2(1, 0)
        start = pygame.Vector2(30, 5)
        tried = []

        def clear(position, aim):
            tried.append(aim.copy())
            return aim.x < 45

        self.assertGreater(assist.steer(start, east, 28).y, .3)
        self.assertLess(assist.steer(start, east, 28, clear=clear).y, 0)
        self.assertEqual([round(aim.x) for aim in tried], [51, 42])
        # Every aim blocked: turn just far enough to get past the corner.
        wedged = assist.steer(start, east, 28,
                              clear=lambda position, aim: position.distance_to(aim) < 3.1 and aim.y > 5.5)
        self.assertAlmostEqual(turn(east, wedged), 20, places=3)
        # Boxed in, it leaves the keys alone.
        self.assertEqual(assist.steer(start, east, 28, clear=lambda *way: False), east)

    def test_dead_ends_and_empty_networks_are_safe(self):
        east = pygame.Vector2(1, 0)
        self.assertEqual(RoadAssist(RoadNetwork()).steer(pygame.Vector2(), east, 20), east)
        assist = RoadAssist(RoadNetwork([CurveEdge("a", "road_mid", ((0, 0), (30, 10)))]))
        self.assertGreater(assist.steer(pygame.Vector2(5, 2), east, 500).x, 0)
        self.assertEqual(assist.steer(pygame.Vector2(30, 10), east, 20), east)

    def test_near_matches_a_full_search_on_the_real_campus(self):
        network = campus_map().road_network
        for node in network.nodes[::60]:
            position = node + (3, -4)
            found = {index for index, *_ in network.near(position, 15)}
            expected = {index for index, edge in enumerate(network.edges)
                        if edge.project(position)[1].distance_to(position) <= 15}
            self.assertEqual(found, expected)


class RealRoadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.rental = Oloo(cls.campus)
        cls.network = cls.rental.roads.network

    def stops(self):
        return [station.start.lerp(station.end, .5) for station in self.rental.stations]

    def test_holding_the_nearest_key_keeps_to_the_roads_across_campus(self):
        stops = [self.network.project(stop) for stop in self.stops()]
        for start, goal in ((6, 1), (0, 9), (8, 5)):
            route = self.network.shortest_route(stops[start], stops[goal])
            rental, player = rider(self.campus, route.points[0])
            wind, progress = WindGust(), Progress()
            place, off, frames = 0, 0, 0
            while player.position.distance_to(route.points[-1]) > 14 and frames < 1800:
                window = range(place, min(len(route.points), place + 160))
                place = min(window, key=lambda i: route.points[i].distance_squared_to(player.position))
                wish = route.points[min(len(route.points) - 1, place + 80)] - player.position
                key = min(KEYS, key=lambda k: abs(turn(k, wish)))
                rental.ride(player, key, 1 / 30, wind, progress)
                off += not rental.roads.on_route(player.position)
                frames += 1
            with self.subTest(start=start, goal=goal, length=round(route.length)):
                self.assertLess(frames, 1800)
                self.assertLess(off / frames, .05)

    def test_the_fork_behind_the_food_court_does_not_stop_the_scooter(self):
        for fps in (30, 60):
            with self.subTest(fps=fps):
                rental, player = rider(self.campus, (2025.3, 2508.5), (-1.5, 1.2))
                self.assertEqual(ride(rental, player, (-1, 1), 1, fps), 0)
                self.assertGreater(player.position.distance_to((2025.3, 2508.5)), 50)

    def test_scooter_guidance_avoids_stairs_and_can_be_ridden(self):
        campus, rental = self.campus, self.rental
        doors = {point.name: point.center for point in campus.checkpoints.values()}
        scenes = SimpleNamespace(
            campus=campus, scene="campus", maps={"campus": campus}, oloo=rental,
            player=Player(self.stops()[1], radius=1), portal_spawns={}, portal_links={},
            elevator_stops={}, elevator_buildings={})
        navigator = Navigator(scenes)

        def kinds(mode):
            rental.mode = mode
            navigator.clear()
            navigator.toward("campus", doors["風雲樓1"], "風雲樓1")
            route = navigator.road_route
            network = self.network if mode != "free" else campus.road_network
            return route, {network.edges[index].kind for index in route.edge_ids}

        self.addCleanup(setattr, rental, "mode", "free")
        walking, walked = kinds("free")
        self.assertIn("階梯", walked)
        for mode in ("riding", "pushing"):
            with self.subTest(mode=mode):
                route, used = kinds(mode)
                self.assertNotIn("階梯", used)
                self.assertGreater(route.length, walking.length)
                for a, b in zip(route.points[::2], route.points[2::2]):
                    self.assertTrue(rental.roads.can_move(a, b, 1), a)
        self.assertEqual(kinds("free")[0].length, walking.length)

    def test_every_entrance_stays_on_the_stair_free_roads(self):
        network = self.network
        self.assertFalse([edge for edge in network.edges if edge.kind == "階梯"])
        start = network.project(self.stops()[0])
        for point in self.campus.checkpoints.values():
            preferred = "path149" if point.name == "風雲樓2" else None
            end = network.project(point.center, target=True, preferred_path=preferred)
            self.assertIsNotNone(network.shortest_route(start, end), point.name)

    def test_no_tree_stands_on_a_scooter_centre_line(self):
        roads = self.rental.roads
        for edge in self.network.edges:
            if edge.path_id == "path149":
                continue
            ends = len(self.network.adjacency[edge.start]), len(self.network.adjacency[edge.end])
            if 1 in ends:
                continue  # Stubs that only lead to the top of removed stairs.
            for a, b in zip(edge.points, edge.points[1:]):
                self.assertTrue(roads.can_move(a, b, 1), (edge.path_id, a))

    def test_straight_line_guidance_never_crosses_stairs_with_a_scooter(self):
        campus = road_campus("M200 400 H2200", stairs='<path d="M1200 500 V1000" fill="none" stroke="#777" stroke-width="600"/>')
        rental = Oloo(campus)
        scenes = SimpleNamespace(campus=campus, scene="campus", maps={"campus": campus}, oloo=rental,
                                 player=Player((205, 170), radius=1), portal_spawns={}, portal_links={},
                                 elevator_stops={}, elevator_buildings={})
        navigator = Navigator(scenes)
        for mode, expected in (("free", "foot"), ("riding", "road")):
            with self.subTest(mode=mode):
                rental.mode = mode
                navigator.clear()
                navigator.toward("campus", (395, 170), "對面")
                self.assertEqual(navigator.mode, expected)
                points = navigator.road_route.points
                self.assertEqual(all(rental.roads.can_move(a, b, 1) for a, b in zip(points, points[1:])), mode == "riding")


if __name__ == "__main__":
    unittest.main()
