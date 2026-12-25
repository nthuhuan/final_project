"""Real Fengyun entrances, reciprocal stairs and explicit elevator choices."""
from collections import defaultdict
import copy
import hashlib
import heapq
import math
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/".deps"))

import pygame

from nthu_quest.map_assets import CAMPUS_MAP, indoor_map_path
from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.portals import Checkpoint, safe_spawn
from nthu_quest.quest import FirstQuest, ATMQuest, NotebookQuest
from nthu_quest.scenes import INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom
from nthu_quest.user_settings import UserSettings
from shared_maps import campus_map, interior_map

FLOORS = ("fengyun-1f", "fengyun-2f", "fengyun-3f")
FENGYUN_SCENES = (*FLOORS, "fengyun-bookshop")


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            value.update(chunk)
    return value.hexdigest()


class FengyunPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.svg_files = [CAMPUS_MAP, indoor_map_path("foodcourt-1f"),
                         *(indoor_map_path(scene) for scene in FENGYUN_SCENES)]
        cls.svg_hashes = {path: digest(path) for path in cls.svg_files}
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        cls.floors = {scene: interior_map(scene) for scene in FENGYUN_SCENES}
        cls.maps = {"campus": cls.campus, "foodcourt-1f": cls.foodcourt, **cls.floors}
        cls.game_maps = {**cls.maps, **{scene: interior_map(scene)
                                      for scene in INDOOR_SCENES if scene not in cls.maps}}
        cls.radius = math.ceil(Player.RADIUS/load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()

    def manager(self, campus=None, floors=None, camera=None):
        campus = campus or self.campus
        player = Player(campus.landmarks["新齋"].entrance, radius=self.radius)
        return SceneManager(campus, self.foodcourt, player, camera or Camera(),
                            interiors=self.floors if floors is None else floors)

    @staticmethod
    def point(floor, name):
        points = [point for point in floor.checkpoints.values() if point.name == name]
        if len(points) != 1:
            raise AssertionError(f"Expected exactly one {name}, got {len(points)}")
        return points[0]

    def place(self, manager, name):
        point = self.point(manager.active_map, name)
        manager.player.position.update(safe_spawn(manager.active_map, point, self.radius))
        self.assertIs(manager.nearby_checkpoint(), point)
        return point

    @staticmethod
    def fresh_space(manager, callback=None):
        manager.release_space()
        manager.begin_frame()
        return manager.press_space(callback)

    def enter_floor(self, manager, scene):
        manager.enter_scene(scene)
        self.assertEqual(manager.scene, scene)
        self.assertIs(manager.active_map, self.floors[scene])
        self.assertTrue(manager.indoors)

    def assert_landed(self, manager, scene, name):
        self.assertEqual(manager.scene, scene)
        self.assertIs(manager.active_map, self.maps[scene])
        point = self.point(manager.active_map, name)
        self.assertTrue(point.touches(manager.player.position, self.radius))
        self.assertTrue(manager.active_map.can_stand(manager.player.position, self.radius))

    def choose(self, manager, scene):
        ids = [identifier for identifier, _ in manager.floor_choices]
        desired = ids.index(scene)
        while manager.selected_floor != desired:
            manager.move_floor_selection(1 if manager.selected_floor < desired else -1)

    def test_every_authored_fengyun_marker_has_a_safe_landing_and_qualified_identity(self):
        manager = self.manager()
        expected = {
            "fengyun-1f": {"風雲樓1", "選擇樓層", "水木書苑"},
            "fengyun-2f": {"選擇樓層"},
            "fengyun-3f": {"風雲樓2", "選擇樓層"},
            "fengyun-bookshop": {"水木書苑"},
        }
        for scene, floor in self.floors.items():
            actions = manager.action_points.get(scene, {})
            self.assertEqual({point.name for point in floor.checkpoints.values()}, expected[scene] | set(actions))
            for point in floor.checkpoints.values():
                with self.subTest(scene=scene, marker=point.name):
                    landing = safe_spawn(floor, point, self.radius)
                    self.assertTrue(floor.can_stand(landing, self.radius))
                    self.assertTrue(point.touches(landing, self.radius))
                    if point.name in actions:
                        self.assertNotIn((scene, point.id), manager.portal_spawns)
                        self.assertEqual(manager.action_positions[scene, point.name], landing)
                    else:
                        self.assertIn((scene, point.id), manager.portal_spawns)
        # The author reused these SVG IDs across floors; they are distinct portals.
        shared = set.intersection(*(set(self.floors[scene].checkpoints) for scene in FLOORS))
        self.assertTrue(shared)
        for identifier in shared:
            self.assertEqual(sum((scene, identifier) in manager.portal_spawns for scene in FLOORS), 3)

    def test_bookshop_is_a_separate_scene_entered_from_fengyun_1f(self):
        manager = self.manager()
        # The bookshop area on 1F is sealed; you enter via the 水木書苑 portal.
        self.assertFalse(self.floors["fengyun-1f"].can_stand((490, 412), 0))
        self.place(manager, "風雲樓1")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-1f", "風雲樓1")
        self.place(manager, "水木書苑")
        self.assertEqual(manager.prompt, "空白鍵：前往水木書苑")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-bookshop", "水木書苑")
        self.assertEqual(manager.scene_title, "水木書苑")
        self.assertEqual(manager.prompt, "空白鍵：前往風雲樓 1F")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-1f", "水木書苑")

    def test_both_campus_entrances_reach_their_assigned_floor_and_return(self):
        for exterior_name, scene in (("風雲樓1", "fengyun-1f"), ("風雲樓2", "fengyun-3f")):
            with self.subTest(entrance=exterior_name):
                manager = self.manager()
                self.place(manager, exterior_name)
                self.assertTrue(self.fresh_space(manager))
                self.assert_landed(manager, scene, exterior_name)
                self.assertTrue(self.fresh_space(manager))
                self.assert_landed(manager, "campus", exterior_name)

    def test_enter_first_floor_take_elevator_to_third_and_leave_at_external_entrance_two(self):
        manager = self.manager()
        self.place(manager, "風雲樓1")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-1f", "風雲樓1")
        self.place(manager, "選擇樓層")
        self.assertTrue(self.fresh_space(manager))
        self.choose(manager, "fengyun-3f")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-3f", "選擇樓層")
        self.place(manager, "風雲樓2")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "campus", "風雲樓2")
        self.assertFalse(self.point(self.campus, "風雲樓1").touches(manager.player.position, self.radius))

    def test_elevator_connects_all_six_directions_to_the_destination_elevator(self):
        for source in FLOORS:
            for destination in FLOORS:
                if source == destination:
                    continue
                with self.subTest(source=source, destination=destination):
                    manager = self.manager()
                    self.enter_floor(manager, source)
                    self.place(manager, "選擇樓層")
                    other_action = Mock(return_value=True)
                    self.assertTrue(self.fresh_space(manager, other_action))
                    self.assertTrue(manager.floor_menu_open)
                    self.assertEqual(manager.scene, source)
                    self.assertEqual([scene for scene, _ in manager.floor_choices], list(FLOORS))
                    self.choose(manager, destination)
                    self.assertTrue(self.fresh_space(manager, other_action))
                    self.assertFalse(manager.floor_menu_open)
                    self.assert_landed(manager, destination, "選擇樓層")
                    other_action.assert_not_called()

    def test_selecting_current_floor_closes_the_menu_without_moving(self):
        manager = self.manager()
        self.enter_floor(manager, "fengyun-2f")
        self.place(manager, "選擇樓層")
        original = manager.player.position.copy()
        self.assertTrue(self.fresh_space(manager))
        self.assertEqual(manager.floor_choices[manager.selected_floor][0], "fengyun-2f")
        self.assertTrue(self.fresh_space(manager))
        self.assertFalse(manager.floor_menu_open)
        self.assertEqual(manager.scene, "fengyun-2f")
        self.assertEqual(manager.player.position, original)

    def test_elevator_needs_a_released_new_press_and_never_reopens_in_the_same_frame(self):
        manager = self.manager()
        self.enter_floor(manager, "fengyun-1f")
        self.place(manager, "選擇樓層")
        self.assertTrue(self.fresh_space(manager))
        self.choose(manager, "fengyun-3f")
        manager.release_space()
        self.assertFalse(manager.press_space())
        self.assertTrue(manager.floor_menu_open)
        for _ in range(3):
            manager.begin_frame()
            self.assertFalse(manager.press_space())
            self.assertEqual(manager.scene, "fengyun-1f")
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-3f", "選擇樓層")
        manager.release_space()
        self.assertFalse(manager.press_space())
        self.assertFalse(manager.floor_menu_open)

    def test_cancel_focus_loss_and_reset_close_floor_selection_and_guard_the_frame(self):
        for operation in ("cancel", "focus", "reset"):
            with self.subTest(operation=operation):
                manager = self.manager()
                self.enter_floor(manager, "fengyun-2f")
                self.place(manager, "選擇樓層")
                self.assertTrue(self.fresh_space(manager))
                if operation == "cancel":
                    manager.cancel_floor_selection()
                elif operation == "focus":
                    manager.focus_lost()
                else:
                    manager.reset()
                    self.assertEqual(manager.scene, "campus")
                    self.assertEqual(manager.player.position, self.campus.landmarks["新齋"].entrance)
                self.assertFalse(manager.floor_menu_open)
                callback = Mock(return_value=True)
                manager.release_space()
                self.assertFalse(manager.press_space(callback))
                callback.assert_not_called()
                self.assertFalse(manager.floor_menu_open)

    def test_holding_space_before_arriving_at_an_elevator_does_not_open_the_menu(self):
        manager = self.manager()
        self.enter_floor(manager, "fengyun-1f")
        manager.player.position.update((848, 422))
        self.assertIsNone(manager.nearby_checkpoint())
        self.assertFalse(self.fresh_space(manager))
        self.place(manager, "選擇樓層")
        manager.begin_frame()
        self.assertFalse(manager.press_space())
        self.assertFalse(manager.floor_menu_open)
        self.assertTrue(self.fresh_space(manager))
        self.assertTrue(manager.floor_menu_open)

    def test_floor_cameras_and_titles_are_distinct_and_outdoor_zoom_is_preserved(self):
        campus_camera = Camera()
        campus_camera.overview, campus_camera.blend, campus_camera.velocity = True, .65, .3
        manager = self.manager(camera=campus_camera)
        cameras, titles = [], []
        for scene in FLOORS:
            self.enter_floor(manager, scene)
            cameras.append(manager.camera)
            titles.append(manager.scene_title)
            self.assertIsNot(manager.camera, campus_camera)
            self.assertIn("風雲樓", manager.scene_title)
            manager.camera.toggle()
            manager.camera.update(.15)
        self.assertEqual(len({id(camera) for camera in cameras}), 3)
        self.assertEqual(len(set(titles)), 3)
        self.enter_floor(manager, "fengyun-3f")
        self.place(manager, "風雲樓2")
        self.assertTrue(self.fresh_space(manager))
        self.assertIs(manager.camera, campus_camera)
        self.assertEqual((campus_camera.overview, campus_camera.blend, campus_camera.velocity), (True, .65, .3))

    def test_foodcourt_legacy_pairs_and_constructor_still_work(self):
        for extra_floors in (None, self.floors):
            if extra_floors is None:
                player = Player(self.campus.landmarks["新齋"].entrance, radius=self.radius)
                manager = SceneManager(self.campus, self.foodcourt, player, Camera())
            else:
                manager = self.manager()
            self.assertEqual(len(manager.links), 3)
            for name in ("小吃部1", "小吃部2", "小吃部3"):
                with self.subTest(legacy=extra_floors is None, door=name):
                    self.place(manager, name)
                    self.assertTrue(self.fresh_space(manager))
                    self.assert_landed(manager, "foodcourt-1f", name)
                    self.assertTrue(self.fresh_space(manager))
                    self.assert_landed(manager, "campus", name)

    def test_missing_or_duplicate_fengyun_markers_report_an_error(self):
        broken = copy.copy(self.floors["fengyun-2f"])
        broken.checkpoints = {identifier: point for identifier, point in broken.checkpoints.items()
                              if point.name != "選擇樓層"}
        with self.assertRaises(ValueError):
            self.manager(floors={**self.floors, "fengyun-2f": broken})
        for name in ("風雲樓1", "選擇樓層"):
            broken = copy.copy(self.floors["fengyun-1f"])
            original = self.point(broken, name)
            duplicate = Checkpoint("duplicate-marker", name, original.mask, original.bounds.copy())
            broken.checkpoints = {**broken.checkpoints, duplicate.id: duplicate}
            with self.subTest(duplicate=name), self.assertRaises(ValueError):
                self.manager(floors={**self.floors, "fengyun-1f": broken})

    def test_transitions_leave_all_user_svg_files_untouched(self):
        manager = self.manager()
        self.place(manager, "風雲樓1")
        self.assertTrue(self.fresh_space(manager))
        self.place(manager, "選擇樓層")
        self.assertTrue(self.fresh_space(manager))
        self.choose(manager, "fengyun-3f")
        self.assertTrue(self.fresh_space(manager))
        self.place(manager, "風雲樓2")
        self.assertTrue(self.fresh_space(manager))
        self.assertEqual({path: digest(path) for path in self.svg_files}, self.svg_hashes)

    def run_game(self, scene, events, pressed=None, position=None, first=None, atm=None,
                 notebook=None, quest=1, positions=None):
        from nthu_quest import game

        first, atm = first or FirstQuest(), atm or ATMQuest()
        notebook = notebook or NotebookQuest()
        record = {"frames": [], "managers": []}

        def create_scenes(*args, **kwargs):
            manager = SceneManager(*args, **kwargs)
            record["managers"].append(manager)
            return manager

        original_progress = game.Progress

        def create_progress(*args, **kwargs):
            record["progress"] = original_progress(*args, **kwargs)
            return record["progress"]

        original_hud = game.HUD

        def create_hud(*args, **kwargs):
            record["ui"] = original_hud(*args, **kwargs)
            return record["ui"]

        def load_interior(filename=None):
            return self.foodcourt if filename is None else self.game_maps[Path(filename).stem]

        class FastClock:
            def tick(self, rate):
                return 16

        class Renderer:
            def __init__(self, floor):
                self.floor = floor

            def prepare_overview(self, *args, **kwargs):
                pass

            def apply_construction(self, *args, **kwargs):
                pass

            def draw(self, screen, camera, position, viewport, player_image=None):
                manager = record["managers"][0]
                record["frames"].append({"map": self.floor, "position": position.copy(),
                    "menu": manager.floor_menu_open, "selected": manager.selected_floor,
                    "completed": (first.completed, atm.completed),
                    "notebook": (notebook.has_notebook, notebook.completed)})
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        arguments = ["main.py", "--scene", scene, "--quest", str(quest)]
        if position is not None:
            arguments.extend(["--at", *map(str, position)])
        states = pressed or [{} for _ in events]
        event_frames = iter(events)
        position_frames = iter(positions) if positions is not None else None

        def next_events():
            if position_frames is not None:
                record["managers"][0].player.position.update(next(position_frames))
            return next(event_frames)

        with patch.object(sys, "argv", arguments), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=load_interior), \
             patch.object(game, "CampusRenderer", Renderer), \
             patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(game, "SceneManager", side_effect=create_scenes), \
             patch.object(game, "FirstQuest", return_value=first), \
             patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(game, "NotebookQuest", return_value=notebook), \
             patch.object(game, "Progress", side_effect=create_progress), \
             patch.object(game, "HUD", side_effect=create_hud), \
             patch.object(pygame.time, "Clock", FastClock), \
             patch.object(pygame.event, "get", side_effect=next_events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, state) for state in states]), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()
        return record

    @patch("nthu_quest.game.load_user_settings", new=UserSettings)
    def test_moving_space_dashes_past_shelf_and_exit_without_interacting(self):
        floor = self.floors["fengyun-bookshop"]
        shelf = safe_spawn(floor, self.point(floor, "筆記本"), self.radius)
        door = safe_spawn(floor, self.point(floor, "水木書苑"), self.radius)
        down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        up = pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)
        events = [[down], [down], [up, down], [], [pygame.event.Event(pygame.QUIT)]]
        pressed = [{pygame.K_d: True}, {}, {pygame.K_LEFT: True, pygame.K_UP: True}, {}, {}]
        with patch("nthu_quest.game.play_sidestep_sfx") as dash, patch("nthu_quest.game.play_sfx") as action:
            result = self.run_game("fengyun-bookshop", events, pressed, quest=3,
                                   positions=[shelf, shelf, door, door, door])
        self.assertEqual(dash.call_count, 2)
        action.assert_not_called()
        self.assertEqual(result["progress"].sidesteps, 2)
        self.assertFalse(result["progress"].notebook.has_notebook)
        self.assertTrue(all(frame["map"] is floor for frame in result["frames"]))
        self.assertGreater(result["frames"][0]["position"].x, shelf.x)

    def test_game_elevator_menu_pauses_movement_cancels_confirms_and_preserves_tasks(self):
        first, atm = FirstQuest(completed=True), ATMQuest(completed=True)
        start = safe_spawn(self.floors["fengyun-1f"], self.point(self.floors["fengyun-1f"], "選擇樓層"), self.radius)
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_w),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        pressed = [{pygame.K_d: True, pygame.K_SPACE: True} for _ in events]
        # Stop to open the menu. Direction keys can remain held while confirming.
        for i in (0, 4, 8):
            pressed[i] = {pygame.K_SPACE: True}
        pressed[6] = {pygame.K_d: True}
        pressed[-2:] = [{}, {}]
        result = self.run_game("fengyun-1f", events, pressed, start, first, atm)
        frames = result["frames"]
        self.assertEqual([frame["map"] for frame in frames],
                         [self.floors["fengyun-1f"]]*7+[self.floors["fengyun-2f"]]*4)
        self.assertEqual([frame["menu"] for frame in frames],
                         [True, True, True, False, True, True, True, False, True, True, True])
        self.assertEqual([frames[index]["selected"] for index in (1, 2, 5, 6)], [1, 1, 1, 1])
        self.assertTrue(all(frame["position"] == start for frame in frames[:7]))
        destination = safe_spawn(self.floors["fengyun-2f"], self.point(self.floors["fengyun-2f"], "選擇樓層"), self.radius)
        self.assertEqual(frames[7]["position"], destination)
        self.assertEqual(frames[8]["position"], destination)
        self.assertTrue(all(frame["completed"] == (True, True) for frame in frames))
        self.assertEqual(frames[9]["position"], destination)

    def test_game_fengyun_floors_never_complete_campus_tasks_from_indoor_coordinates(self):
        target = self.campus.landmarks["第四綜合大樓"].entrance
        for scene in FLOORS:
            with self.subTest(scene=scene):
                first, atm = FirstQuest(), ATMQuest()
                events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                          [pygame.event.Event(pygame.QUIT)]]
                with patch.object(first, "update", wraps=first.update) as first_update, \
                     patch.object(atm, "update", wraps=atm.update) as atm_update:
                    result = self.run_game(scene, events, position=target, first=first, atm=atm)
                self.assertTrue(all(frame["map"] is self.floors[scene] for frame in result["frames"]))
                first_update.assert_not_called()
                atm_update.assert_not_called()
                self.assertFalse(first.completed)
                self.assertFalse(atm.completed)

    @patch("nthu_quest.game.load_user_settings", new=UserSettings)
    def test_phone_and_inventory_pause_movement_and_close_without_leaking_actions(self):
        start = pygame.Vector2(848, 422)
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)],  # Chat is right of Tasks.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [],
            [pygame.event.Event(pygame.QUIT)],
        ]
        pressed = [{pygame.K_d: True} for _ in events]
        pressed[-1] = {}
        result = self.run_game("fengyun-1f", events, pressed=pressed, position=start)
        frames = result["frames"]
        self.assertTrue(all(frame["position"] == start for frame in frames[:7]))
        self.assertGreater(frames[7]["position"].distance_to(start), 0)
        self.assertEqual(result["ui"].phone.page, "chat")
        self.assertFalse(result["ui"].modal)
        self.assertEqual(result["progress"].inventory.selected, "transit_card")
        self.assertTrue(all(frame["map"] is self.floors["fengyun-1f"] for frame in frames))

    @patch("nthu_quest.interactions.play_sfx")
    def test_notebook_requires_pickup_then_checkout_and_a_fresh_press_for_each(self, play):
        floor = self.floors["fengyun-bookshop"]
        pickup = safe_spawn(floor, self.point(floor, "筆記本"), self.radius)
        counter = safe_spawn(floor, self.point(floor, "櫃檯"), self.radius)
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d) for _ in range(4)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        notebook = NotebookQuest()
        result = self.run_game("fengyun-bookshop", events, notebook=notebook, quest=3, atm=ATMQuest(completed=True),
                               positions=[counter, counter, pickup, pickup, pickup]+[counter]*11)
        self.assertEqual([frame["notebook"] for frame in result["frames"]],
                         [(False, False)]*4+[(True, False)]*7+[(True, True)]*5)
        self.assertTrue(all(frame["map"] is floor for frame in result["frames"]))
        self.assertTrue(all(frame["completed"] == (False, True) for frame in result["frames"]))
        self.assertEqual(result["progress"].cash, 440)
        play.assert_called_once_with("payment")

    def test_untracked_notebook_progress_survives_ignored_number_keys_and_travel_until_reset(self):
        floor = self.floors["fengyun-bookshop"]
        hall = self.floors["fengyun-1f"]
        pickup = safe_spawn(floor, self.point(floor, "筆記本"), self.radius)
        inside = safe_spawn(floor, self.point(floor, "水木書苑"), self.radius)
        outside = safe_spawn(hall, self.point(hall, "水木書苑"), self.radius)
        counter = safe_spawn(floor, self.point(floor, "櫃檯"), self.radius)
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_KP3)],
            # Unpaid notebook blocks leaving via the bookshop exit portal.
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            # Pay at counter, then leave and re-enter bookshop freely.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)]+
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d) for _ in range(4)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        result = self.run_game(
            "fengyun-bookshop", events, first=FirstQuest(completed=True), atm=ATMQuest(completed=True),
            positions=[pickup, pickup, pickup, inside, inside, counter, counter, counter, counter, counter,
                       inside, outside, inside, inside],
        )
        self.assertEqual([frame["notebook"] for frame in result["frames"]],
                         [(True, False)]*7+[(True, True)]*7)
        self.assertIs(result["frames"][3]["map"], floor)
        self.assertIs(result["frames"][10]["map"], hall)
        self.assertIs(result["frames"][11]["map"], floor)
        self.assertEqual(result["frames"][12]["position"], inside)

    def test_unpaid_notebook_blocks_bookshop_exit_until_returned_to_shelf(self):
        from nthu_quest.interactions import WorldActions
        from nthu_quest.progress import Progress

        manager = self.manager()
        progress = Progress()
        progress.activate("notebook")
        progress.track("notebook")
        dialogs = []
        alarms = []
        world = WorldActions(manager, progress, lambda title, body, *a, **k: dialogs.append((title, body)),
                             on_alarm=lambda: alarms.append(True))

        bookshop = self.floors["fengyun-bookshop"]
        shelf = safe_spawn(bookshop, self.point(bookshop, "筆記本"), self.radius)
        counter = safe_spawn(bookshop, self.point(bookshop, "櫃檯"), self.radius)
        exit_pos = safe_spawn(bookshop, self.point(bookshop, "水木書苑"), self.radius)

        manager.enter_scene("fengyun-bookshop")
        # Before picking up the notebook, leaving works normally.
        manager.player.position.update(exit_pos)
        self.assertIsNone(world.bookshop_exit_gate())
        self.assertTrue(world.before_travel("fengyun-1f", "unused"))

        # Pick up notebook with 0 cash and fail checkout -> switches to ATM.
        manager.player.position.update(shelf)
        self.assertEqual(world.prompt, "空白鍵：拿取筆記本")
        self.assertTrue(world.interact())
        self.assertTrue(progress.has_unpaid_notebook)
        self.assertIn("notebook", progress.inventory)

        manager.player.position.update(counter)
        progress.buy_notebook()
        self.assertEqual(progress.tracked, "atm")
        self.assertEqual(progress.resume_after_atm, "notebook")

        # Navigation points naturally toward ATM without preemptively spoiling the exit rule.
        nav = world.navigation()
        self.assertIsNotNone(nav)
        self.assertNotIn("放回原位", nav[2])

        # Approaching the exit does not over-hint; attempting to leave triggers the anti-theft alarm!
        manager.player.position.update(exit_pos)
        self.assertIsNotNone(world.bookshop_exit_gate())
        self.assertIsNotNone(world.travel_gate())
        self.assertIsNone(world.prompt)
        self.assertNotIn("notebook_thief", progress.achievements)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space(world.interact, before_travel=world.before_travel))
        self.assertEqual(manager.scene, "fengyun-bookshop")
        self.assertEqual(len(alarms), 1)
        self.assertIn("notebook_thief", progress.achievements)
        self.assertIn("警報", dialogs[-1][0])
        self.assertIn("放回", dialogs[-1][1])

        # Return notebook via direct Space at the 筆記本 shelf.
        manager.player.position.update(shelf)
        self.assertEqual(world.prompt, "空白鍵：放回筆記本")
        self.assertTrue(world.interact())
        self.assertFalse(progress.has_unpaid_notebook)
        self.assertNotIn("notebook", progress.inventory)

        # Returning via inventory use_item("notebook") also works.
        self.assertTrue(world.interact())
        self.assertTrue(progress.has_unpaid_notebook)
        self.assertTrue(world.use_item("notebook"))
        self.assertFalse(progress.has_unpaid_notebook)
        self.assertNotIn("notebook", progress.inventory)

        # Navigation now points out of the bookshop toward ATM, and exit is unblocked.
        nav_after = world.navigation()
        self.assertIsNotNone(nav_after)
        self.assertIn("郵局 ATM", nav_after[2])
        manager.player.position.update(exit_pos)
        self.assertIsNone(world.bookshop_exit_gate())
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space(world.interact, before_travel=world.before_travel))
        self.assert_landed(manager, "fengyun-1f", "水木書苑")

        # After withdrawing cash, returning to buy the notebook lets player exit with the paid notebook.
        progress.withdraw()
        self.assertEqual(progress.tracked, "notebook")
        manager.enter_scene("fengyun-bookshop")
        manager.player.position.update(shelf)
        self.assertTrue(world.interact())
        progress.buy_notebook()
        self.assertTrue(progress.notebook.completed)
        self.assertFalse(progress.has_unpaid_notebook)
        manager.player.position.update(exit_pos)
        self.assertIsNone(world.bookshop_exit_gate())
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space(world.interact, before_travel=world.before_travel))
        self.assert_landed(manager, "fengyun-1f", "水木書苑")
        self.assertIn("notebook", progress.inventory)

    def test_notebook_coordinates_in_other_scenes_cannot_pick_up_or_checkout(self):
        floor = self.floors["fengyun-bookshop"]
        for scene in ("campus", "foodcourt", "fengyun-1f", "fengyun-2f", "fengyun-3f", "library-1f"):
            for carrying, marker in ((False, "筆記本"), (True, "櫃檯")):
                with self.subTest(scene=scene, carrying=carrying):
                    notebook = NotebookQuest(has_notebook=carrying)
                    events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                              [pygame.event.Event(pygame.QUIT)]]
                    self.run_game(scene, events, position=self.point(floor, marker).center,
                                  notebook=notebook, quest=3)
                    self.assertEqual(notebook.has_notebook, carrying)
                    self.assertFalse(notebook.completed)

    def test_notebook_walls_block_both_pickup_and_checkout(self):
        floor = self.floors["fengyun-bookshop"]
        for carrying, marker in ((False, "筆記本"), (True, "櫃檯")):
            with self.subTest(carrying=carrying):
                notebook = NotebookQuest(has_notebook=carrying)
                position = safe_spawn(floor, self.point(floor, marker), self.radius)
                events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                          [pygame.event.Event(pygame.QUIT)]]
                with patch.object(floor, "can_move", return_value=False):
                    self.run_game("fengyun-bookshop", events, position=position, notebook=notebook, quest=3)
                self.assertEqual(notebook.has_notebook, carrying)
                self.assertFalse(notebook.completed)

    def test_notebook_requires_arrival_in_its_authored_mask(self):
        floor = self.floors["fengyun-bookshop"]
        notebook = NotebookQuest()
        point = self.point(floor, "筆記本")
        context = {"scene": "fengyun-bookshop", "radius": self.radius}
        notebook.update(point.center, point, **context)
        self.assertFalse(notebook.has_notebook)
        notebook.update(point.center+(50, 0), point, interact=True, **context)
        self.assertFalse(notebook.has_notebook)
        notebook.update(point.center, point, interact=True, reachable=False, **context)
        self.assertFalse(notebook.has_notebook)
        notebook.update(point.center, point, interact=True, **context)
        self.assertTrue(notebook.has_notebook)
        self.assertEqual(notebook.target_name, "櫃檯")
        notebook.reset()
        self.assertFalse(notebook.has_notebook)
        self.assertFalse(notebook.completed)
        self.assertEqual(notebook.target_name, "筆記本")

    def test_walk_from_fengyun_entrance_to_notebook_and_checkout(self):
        manager = self.manager()
        manager.enter_scene("fengyun-1f", self.point(self.floors["fengyun-1f"], "風雲樓1").id)

        def walk_to(point, approach):
            step = 4
            start = manager.player.position.copy()
            frontier = [(start.distance_to(approach)/step, 0, (0, 0))]
            previous, costs = {(0, 0): None}, {(0, 0): 0}
            found = None
            while frontier:
                _, cost, node = heapq.heappop(frontier)
                if cost != costs[node]:
                    continue
                position = start+pygame.Vector2(node)*step
                if (point.touches(position, self.radius)
                        and manager.active_map.can_move(position, approach, self.radius)):
                    found = node
                    break
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    neighbor = (node[0]+dx, node[1]+dy)
                    next_cost = cost+1
                    if next_cost >= costs.get(neighbor, math.inf):
                        continue
                    candidate = start+pygame.Vector2(neighbor)*step
                    if not manager.active_map.can_move(position, candidate, self.radius):
                        continue
                    previous[neighbor], costs[neighbor] = node, next_cost
                    heapq.heappush(frontier, (next_cost+candidate.distance_to(approach)/step,
                                             next_cost, neighbor))
            self.assertIsNotNone(found, f"{point.name} must be reachable on foot")
            route = []
            while found is not None:
                route.append(found)
                found = previous[found]
            for node in reversed(route):
                waypoint = start+pygame.Vector2(node)*step
                manager.player.move(waypoint-manager.player.position, step/manager.player.speed,
                                    manager.active_map)
                self.assertLess(manager.player.position.distance_to(waypoint), .01)

        portal = self.point(self.floors["fengyun-1f"], "水木書苑")
        walk_to(portal, manager.portal_spawns["fengyun-1f", portal.id])
        self.assertTrue(self.fresh_space(manager))
        self.assert_landed(manager, "fengyun-bookshop", "水木書苑")

        notebook = NotebookQuest()
        for name in ("筆記本", "櫃檯"):
            point = manager.action_points["fengyun-bookshop"][name]
            approach = manager.action_positions["fengyun-bookshop", name]
            walk_to(point, approach)
            notebook.update(manager.player.position, point, interact=True,
                            scene=manager.scene, radius=self.radius,
                            reachable=manager.active_map.can_move(manager.player.position, approach, self.radius))
            self.assertTrue(notebook.has_notebook)
            self.assertEqual(notebook.completed, name == "櫃檯")

    def test_fengyun_walk_on_stairs_are_aligned_and_climb_1f_to_3f_and_back(self):
        from nthu_quest.interior import IndoorRenderer

        ref_size = self.floors["fengyun-1f"].size
        ref_stair = self.floors["fengyun-1f"].stair_transitions["core-stairs"]
        for floor_num, role in ((1, "bottom"), (2, "middle"), (3, "top")):
            scene = f"fengyun-{floor_num}f"
            floor = self.floors[scene]
            self.assertEqual(floor.size, ref_size, scene)
            self.assertEqual(set(floor.stair_transitions), {"core-stairs"}, scene)
            stair = floor.stair_transitions["core-stairs"]
            self.assertEqual(stair.role, role, scene)
            self.assertEqual(tuple(stair.origin), tuple(ref_stair.origin), scene)
            self.assertEqual((stair.half_width, stair.half_depth, stair.flight_length),
                             (ref_stair.half_width, ref_stair.half_depth, ref_stair.flight_length), scene)
            self.assertEqual(stair.stairwell_bounds(), ref_stair.stairwell_bounds(), scene)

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

        manager = self.manager()
        manager.enter_scene("fengyun-1f")
        for n in (1, 2):
            curr, nxt = f"fengyun-{n}f", f"fengyun-{n+1}f"
            zone = self.floors[curr].stair_transitions["core-stairs"]
            start_pos = zone.world_point(-zone.half_width * 0.55, -zone.half_depth - 14.0)
            self.assertTrue(self.floors[curr].can_stand(start_pos, self.radius))
            manager.player.position.update(start_pos)
            manager._stair_approach = None
            entered, _ = walk_until(manager, zone.into_axis,
                                    lambda: zone.local_coords(manager.player.position)[1] >= 0.0)
            self.assertTrue(entered, curr)
            self.assertEqual(zone.dim_factor(manager.player.position), 1.0)
            switched, pre_switch = walk_until(manager, zone.side_axis, lambda: manager.scene == nxt)
            self.assertTrue(switched, f"{curr} -> {nxt}")
            self.assertAlmostEqual(manager.player.position.distance_to(pre_switch), 0.0, places=5)

        for n in (3, 2):
            curr, prev = f"fengyun-{n}f", f"fengyun-{n-1}f"
            zone = self.floors[curr].stair_transitions["core-stairs"]
            start_pos = zone.world_point(zone.half_width * 0.55, -zone.half_depth - 14.0)
            self.assertTrue(self.floors[curr].can_stand(start_pos, self.radius))
            manager.player.position.update(start_pos)
            manager._stair_approach = None
            entered, _ = walk_until(manager, zone.into_axis,
                                    lambda: zone.local_coords(manager.player.position)[1] >= 0.0)
            self.assertTrue(entered, curr)
            switched, pre_switch = walk_until(manager, -zone.side_axis, lambda: manager.scene == prev)
            self.assertTrue(switched, f"{curr} -> {prev}")
            self.assertAlmostEqual(manager.player.position.distance_to(pre_switch), 0.0, places=5)

        # 1F closed DOWN side and 3F closed UP side are blocked, and dimming activates in stairwell.
        z1 = self.floors["fengyun-1f"].stair_transitions["core-stairs"]
        z3 = self.floors["fengyun-3f"].stair_transitions["core-stairs"]
        self.assertFalse(self.floors["fengyun-1f"].can_stand(
            z1.world_point(z1.half_width * 0.55, -z1.half_depth - 20.0), 0))
        self.assertFalse(self.floors["fengyun-3f"].can_stand(
            z3.world_point(-z3.half_width * 0.55, -z3.half_depth - 20.0), 0))
        renderer = IndoorRenderer(self.floors["fengyun-2f"])
        self.assertIsNotNone(renderer.stair_dim_state(
            self.floors["fengyun-2f"].stair_transitions["core-stairs"].origin, Camera()))


if __name__ == "__main__":
    unittest.main()
