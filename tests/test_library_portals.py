"""Authored learning-center entrances, six library floors and two 5F/6F stairs."""
from collections import defaultdict
import copy
import hashlib
import math
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from nthu_quest.map_assets import MAP_ROOT, indoor_map_path
from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.portals import Checkpoint, safe_spawn
from nthu_quest.quest import FirstQuest, ATMQuest
from nthu_quest.scenes import ACTION_POINTS, INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom

LIBRARY = tuple(f"library-{n}f" for n in range(1, 7))
STAIRS = (
    ("library-1f", "圖書館2樓", "library-2f", "圖書館1樓"),
    ("library-2f", "圖書館3樓", "library-3f", "圖書館2樓"),
    ("library-3f", "圖書館4樓", "library-4f", "圖書館3樓"),
    ("library-4f", "圖書館5樓", "library-5f", "圖書館4樓"),
    ("library-5f", "圖書館6樓1", "library-6f", "圖書館5樓1"),
    ("library-5f", "圖書館6樓2", "library-6f", "圖書館5樓2"),
)


class LibraryPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.assets = [ROOT/"map-settings.json", *MAP_ROOT.rglob("*.svg")]
        cls.hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in cls.assets}
        cls.campus = CampusMap()
        cls.foodcourt = InteriorMap()
        cls.interiors = {scene: InteriorMap(indoor_map_path(scene)) for scene in INDOOR_SCENES}
        cls.maps = {"campus": cls.campus, "foodcourt-1f": cls.foodcourt, **cls.interiors}
        cls.radius = math.ceil(Player.RADIUS/load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()

    def manager(self, interiors=None):
        player = Player(self.campus.landmarks["新齋"].entrance, radius=self.radius)
        return SceneManager(self.campus, self.foodcourt, player, Camera(),
                            self.interiors if interiors is None else interiors)

    @staticmethod
    def point(floor, name):
        matches = [p for p in floor.checkpoints.values() if p.name == name]
        if len(matches) != 1:
            raise AssertionError(f"Expected one {name}: {len(matches)}")
        return matches[0]

    def place(self, manager, scene, name):
        manager.enter_scene(scene)
        p = self.point(manager.active_map, name)
        manager.player.position.update(manager.portal_spawns[scene, p.id])
        self.assertIs(manager.nearby_checkpoint(), p)

    @staticmethod
    def press(manager, callback=None):
        manager.release_space(); manager.begin_frame()
        return manager.press_space(callback)

    def landed(self, manager, scene, name):
        self.assertEqual(manager.scene, scene)
        point = self.point(manager.active_map, name)
        self.assertTrue(point.touches(manager.player.position, self.radius))
        self.assertTrue(manager.active_map.can_stand(manager.player.position, self.radius))

    def choose(self, manager, destination):
        desired = [scene for scene, _ in manager.floor_choices].index(destination)
        while manager.selected_floor != desired:
            manager.move_floor_selection(1)

    def test_all_22_indoor_markers_have_safe_scene_qualified_landings(self):
        manager = self.manager()
        count = 0
        for scene in ("learning-center-1f", *LIBRARY):
            for point in self.maps[scene].checkpoints.values():
                with self.subTest(scene=scene, marker=point.name):
                    if point.name in ACTION_POINTS.get(scene, set()):
                        self.assertNotIn((scene, point.id), manager.portal_spawns)
                        self.assertIn(point.name, manager.action_points[scene])
                        continue
                    self.assertIn((scene, point.id), manager.portal_spawns)
                    spawn = manager.portal_spawns[scene, point.id]
                    self.assertTrue(self.maps[scene].can_stand(spawn, self.radius))
                    self.assertTrue(point.touches(spawn, self.radius))
                    count += 1
        self.assertEqual(count, 22)
        shared = set.intersection(*(set(self.maps[scene].checkpoints) for scene in LIBRARY))
        self.assertTrue(shared)
        for identifier in shared:
            self.assertEqual(sum((s, identifier) in manager.portal_spawns for s in LIBRARY), 6)

    def test_both_campus_doors_go_through_the_center_before_the_library(self):
        for entrance in ("學習資源中心1", "學習資源中心2"):
            manager = self.manager()
            p = self.point(self.campus, entrance)
            manager.player.position.update(manager.portal_spawns["campus", p.id])
            self.assertTrue(self.press(manager)); self.landed(manager, "learning-center-1f", entrance)
            self.assertTrue(self.press(manager)); self.landed(manager, "campus", entrance)
            self.assertTrue(self.press(manager))
            self.place(manager, "learning-center-1f", "圖書館")
            self.assertTrue(self.press(manager)); self.landed(manager, "library-1f", "圖書館")
            self.assertTrue(self.press(manager)); self.landed(manager, "learning-center-1f", "圖書館")
            other = "學習資源中心2" if entrance.endswith("1") else "學習資源中心1"
            self.place(manager, "learning-center-1f", other)
            self.assertTrue(self.press(manager)); self.landed(manager, "campus", other)
            self.assertFalse(p.touches(manager.player.position, self.radius))

    def test_each_stair_returns_at_its_reciprocal_marker(self):
        manager = self.manager()
        for source, marker, destination, reciprocal in STAIRS:
            for first, name, last, arrival in ((source, marker, destination, reciprocal),
                                               (destination, reciprocal, source, marker)):
                with self.subTest(source=first, marker=name):
                    self.place(manager, first, name)
                    self.assertTrue(self.press(manager)); self.landed(manager, last, arrival)

    def test_the_two_5f_6f_routes_have_distinct_landings(self):
        manager = self.manager(); landings = []
        for suffix in ("1", "2"):
            self.place(manager, "library-5f", "圖書館6樓"+suffix)
            self.assertTrue(self.press(manager)); self.landed(manager, "library-6f", "圖書館5樓"+suffix)
            landings.append(manager.player.position.copy())
        self.assertGreater(landings[0].distance_to(landings[1]), 500)

    def test_library_elevators_connect_all_30_directions_without_fengyun(self):
        manager = self.manager()
        for source in LIBRARY:
            for destination in LIBRARY:
                if source == destination:
                    continue
                with self.subTest(source=source, destination=destination):
                    self.place(manager, source, "選擇樓層")
                    self.assertTrue(self.press(manager))
                    self.assertEqual([s for s, _ in manager.floor_choices], list(LIBRARY))
                    self.assertEqual(manager.floor_menu_title, "圖書館 · 選擇樓層")
                    self.choose(manager, destination)
                    self.assertTrue(self.press(manager)); self.landed(manager, destination, "選擇樓層")
        self.place(manager, "fengyun-1f", "選擇樓層")
        self.assertTrue(self.press(manager))
        self.assertEqual([s for s, _ in manager.floor_choices], [f"fengyun-{n}f" for n in (1, 2, 3)])
        self.assertEqual(manager.floor_menu_title, "風雲樓 · 選擇樓層")

    def test_selecting_current_floor_and_cancel_do_not_move_or_bounce(self):
        manager = self.manager()
        self.place(manager, "library-4f", "選擇樓層")
        start = manager.player.position.copy()
        self.assertTrue(self.press(manager))
        self.assertFalse(manager.press_space())
        self.assertTrue(self.press(manager))
        self.assertFalse(manager.floor_menu_open)
        self.assertEqual(manager.player.position, start)
        manager.release_space()
        self.assertFalse(manager.press_space())
        self.assertTrue(self.press(manager))
        manager.focus_lost()
        self.assertFalse(manager.floor_menu_open)
        self.assertFalse(manager.press_space())

    def test_portals_share_a_walkable_component_in_each_real_interior(self):
        manager = self.manager()
        for scene in ("learning-center-1f", *LIBRARY):
            floor = self.maps[scene]; eligible = floor.walkable.copy()
            for dy in range(-self.radius, self.radius+1):
                for dx in range(-self.radius, self.radius+1):
                    if dx*dx+dy*dy <= self.radius*self.radius:
                        eligible = eligible.overlap_mask(floor.walkable, (-dx, -dy))
            points = [tuple(round(v) for v in manager.portal_spawns[scene, p.id])
                      for p in floor.checkpoints.values() if (scene, p.id) in manager.portal_spawns]
            component = eligible.connected_component(points[0])
            with self.subTest(scene=scene):
                self.assertTrue(all(component.get_at(p) for p in points))

    def test_incomplete_and_ambiguous_library_routes_fail_clearly(self):
        missing = {s: m for s, m in self.interiors.items() if s != "library-6f"}
        with self.assertRaisesRegex(ValueError, "缺少樓層地圖"):
            self.manager(missing)
        for scene, name in (("library-5f", "圖書館6樓2"), ("learning-center-1f", "圖書館")):
            broken = copy.copy(self.maps[scene]); point = self.point(broken, name)
            broken.checkpoints = {**broken.checkpoints, "duplicate":
                                  Checkpoint("duplicate", name, point.mask, point.bounds.copy())}
            with self.subTest(scene=scene), self.assertRaisesRegex(ValueError, "名稱重複"):
                self.manager({**self.interiors, scene: broken})

    def test_campus_legend_separates_the_two_buildings(self):
        groups = {title: {p.name for p in points} for title, points in self.manager().campus_groups}
        self.assertEqual(groups["學習資源中心"], {"學習資源中心1", "學習資源中心2"})
        self.assertEqual(groups["風雲樓"], {"風雲樓1", "風雲樓2"})

    def test_real_sdl_menu_reaches_6f_pauses_and_preserves_tasks(self):
        from nthu_quest import game
        record = {"frames": []}
        first, atm = FirstQuest(completed=True), ATMQuest(completed=True)
        start = safe_spawn(self.maps["library-1f"], self.point(self.maps["library-1f"], "選擇樓層"), self.radius)
        events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]]
        events += [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)] for _ in range(5)]
        events += [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
                   [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                   [pygame.event.Event(pygame.QUIT)]]

        def manager(*args):
            record["manager"] = SceneManager(*args)
            return record["manager"]

        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                record["frames"].append((self.floor, position.copy(), record["manager"].floor_menu_open))
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        with patch.object(sys, "argv", ["main.py", "--scene", "library-1f", "--at", *map(str, start)]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
             patch.object(game, "SceneManager", side_effect=manager), \
             patch.object(game, "CampusRenderer", Renderer), patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(game, "FirstQuest", return_value=first), patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(pygame.time, "Clock", return_value=Mock(tick=lambda rate:16)), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, {pygame.K_d:True}) for _ in events]):
            game.main()
        self.assertTrue(all(m is self.maps["library-1f"] and p == start and menu
                            for m, p, menu in record["frames"][:7]))
        self.assertTrue(all(m is self.maps["library-6f"] for m, _, _ in record["frames"][7:]))
        self.assertTrue(first.completed and atm.completed)
        self.landed(record["manager"], "library-6f", "選擇樓層")

    def test_travel_preserves_all_authored_svgs_and_settings(self):
        manager = self.manager()
        for source, marker, _, _ in STAIRS:
            self.place(manager, source, marker); self.assertTrue(self.press(manager))
        self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.assets}, self.hashes)

    def test_library_walk_on_stairs_are_aligned_and_climb_1f_to_6f_and_back(self):
        from nthu_quest.interior import IndoorRenderer

        ref_size = self.interiors["library-1f"].size
        ref_central = self.interiors["library-1f"].stair_transitions["central-stairs"]
        ref_se = self.interiors["library-1f"].stair_transitions["southeast-stairs"]
        for floor_num in range(1, 7):
            scene = f"library-{floor_num}f"
            floor = self.interiors[scene]
            self.assertEqual(floor.size, ref_size, scene)
            self.assertEqual(set(floor.stair_transitions), {"central-stairs", "southeast-stairs"}, scene)
            role = "bottom" if floor_num == 1 else "top" if floor_num == 6 else "middle"
            central = floor.stair_transitions["central-stairs"]
            se = floor.stair_transitions["southeast-stairs"]
            self.assertEqual((central.role, se.role), (role, role))
            # Central stairs keep exact world coordinates and dimensions across all 6 floors.
            self.assertEqual(tuple(central.origin), tuple(ref_central.origin), scene)
            self.assertEqual((central.half_width, central.half_depth, central.flight_length),
                             (ref_central.half_width, ref_central.half_depth, ref_central.flight_length))
            # Southeast stairs keep identical dimensions and stay clear of camera edge clamping.
            self.assertEqual((se.half_width, se.half_depth, se.flight_length),
                             (ref_se.half_width, ref_se.half_depth, ref_se.flight_length))
            self.assertGreater(se.origin.x, 180.0, scene)

        def walk_until(manager, direction, predicate, max_steps=180):
            last_before_switch = manager.player.position.copy()
            for _ in range(max_steps):
                manager.begin_frame()
                before = manager.player.position.copy()
                manager.player.move(direction, 1 / 60, manager.active_map)
                last_before_switch = manager.player.position.copy()
                manager.check_stair_transition(before)
                if predicate():
                    return True, last_before_switch
            return False, last_before_switch

        for stair_id in ("central-stairs", "southeast-stairs"):
            with self.subTest(stair_id=stair_id):
                manager = self.manager()
                manager.enter_scene("library-1f")
                for n in range(1, 6):
                    curr, nxt = f"library-{n}f", f"library-{n+1}f"
                    zone = self.interiors[curr].stair_transitions[stair_id]
                    start_pos = zone.world_point(-zone.half_width * 0.55, -zone.half_depth - 14.0)
                    self.assertTrue(self.interiors[curr].can_stand(start_pos, self.radius))
                    manager.player.position.update(start_pos)
                    manager._stair_approach = None
                    entered, _ = walk_until(manager, zone.into_axis,
                                            lambda: zone.local_coords(manager.player.position)[1] >= 0.0)
                    self.assertTrue(entered)
                    # Exterior dims to full opacity at turning landing.
                    self.assertEqual(zone.dim_factor(manager.player.position), 1.0)
                    switched, pre_switch = walk_until(manager, zone.side_axis, lambda: manager.scene == nxt)
                    self.assertTrue(switched)
                    if stair_id == "central-stairs":
                        self.assertAlmostEqual(manager.player.position.distance_to(pre_switch), 0.0, places=5)
                for n in range(6, 1, -1):
                    curr, prev = f"library-{n}f", f"library-{n-1}f"
                    zone = self.interiors[curr].stair_transitions[stair_id]
                    start_pos = zone.world_point(zone.half_width * 0.55, -zone.half_depth - 14.0)
                    manager.player.position.update(start_pos)
                    manager._stair_approach = None
                    entered, _ = walk_until(manager, zone.into_axis,
                                            lambda: zone.local_coords(manager.player.position)[1] >= 0.0)
                    self.assertTrue(entered)
                    switched, _ = walk_until(manager, -zone.side_axis, lambda: manager.scene == prev)
                    self.assertTrue(switched)

        # Verify 1F closed DOWN side and 6F closed UP side are blocked, and dimming works.
        for stair_id in ("central-stairs", "southeast-stairs"):
            z1 = self.interiors["library-1f"].stair_transitions[stair_id]
            z6 = self.interiors["library-6f"].stair_transitions[stair_id]
            self.assertFalse(self.interiors["library-1f"].can_stand(
                z1.world_point(z1.half_width * 0.55, -z1.half_depth - 20.0), 0))
            self.assertFalse(self.interiors["library-6f"].can_stand(
                z6.world_point(-z6.half_width * 0.55, -z6.half_depth - 20.0), 0))
        renderer = IndoorRenderer(self.interiors["library-2f"])
        self.assertIsNotNone(renderer.stair_dim_state(
            self.interiors["library-2f"].stair_transitions["central-stairs"].origin, Camera()))


if __name__ == "__main__":
    unittest.main()
