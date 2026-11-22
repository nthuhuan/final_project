"""Authored Li Dorm entrances and the corridor-facing service counter."""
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

from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.quest import FirstQuest, ATMQuest, NotebookQuest
from nthu_quest.scenes import INDOOR_SCENES, SERVICE_POINTS, SceneManager
from nthu_quest.settings import load_follow_zoom

SCENE = "li-dorm-1f"
COUNTER = "二區服務中心"


class LiDormPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.assets = [ROOT/"map-settings.json", *ROOT.glob("nthu_map/*.svg")]
        cls.hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in cls.assets}
        cls.campus = CampusMap()
        cls.foodcourt = InteriorMap()
        cls.interiors = {scene: InteriorMap(ROOT/f"nthu_map/{scene}.svg") for scene in INDOOR_SCENES}
        cls.floor = cls.interiors[SCENE]
        cls.radius = math.ceil(Player.RADIUS/load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()

    def manager(self, campus=None, floor=None):
        campus = campus or self.campus
        player = Player(campus.landmarks["新齋"].entrance, radius=self.radius)
        return SceneManager(campus, self.foodcourt, player, Camera(),
                            {SCENE: self.floor if floor is None else floor})

    @staticmethod
    def point(floor, name):
        return next(point for point in floor.checkpoints.values() if point.name == name)

    @staticmethod
    def press(manager, callback=None):
        manager.release_space()
        manager.begin_frame()
        return manager.press_space(callback)

    def test_each_campus_entrance_returns_to_its_own_marker_without_bouncing(self):
        for name in ("禮齋1", "禮齋2"):
            with self.subTest(entrance=name):
                manager = self.manager()
                outside = self.point(self.campus, name)
                inside = self.point(self.floor, name)
                manager.enter_scene("campus", outside.id)
                self.assertIn("進入禮齋 1F", manager.prompt)
                self.assertTrue(self.press(manager))
                self.assertEqual(manager.scene, SCENE)
                self.assertTrue(inside.touches(manager.player.position, self.radius))
                self.assertTrue(self.floor.can_stand(manager.player.position, self.radius))
                self.assertEqual(manager.prompt, "空白鍵：返回校園")
                # Held space and a second press in the same frame cannot bounce.
                manager.begin_frame()
                self.assertFalse(manager.press_space())
                manager.release_space()
                self.assertTrue(manager.press_space())
                self.assertEqual(manager.scene, "campus")
                self.assertTrue(outside.touches(manager.player.position, self.radius))
                self.assertTrue(self.campus.can_stand(manager.player.position, self.radius))
                manager.release_space()
                self.assertFalse(manager.press_space())
                self.assertEqual(manager.scene, "campus")

    def test_both_entrances_reach_the_counter_along_the_actual_corridor(self):
        manager = self.manager()
        counter = manager.action_positions[SCENE, COUNTER]
        for name in ("禮齋1", "禮齋2"):
            point = self.point(self.floor, name)
            start = manager.portal_spawns[SCENE, point.id]
            self.assertTrue(self.floor.can_move(start, counter, self.radius), name)
        manager.enter_scene(SCENE)
        manager.player.position.update(counter)
        service = manager.nearby_service_point()
        self.assertEqual(service.name, COUNTER)
        self.assertIsNone(manager.nearby_checkpoint())
        self.assertNotIn((SCENE, service.id), manager.portal_links)
        callback = Mock(return_value=True)
        self.assertTrue(self.press(manager, callback))
        self.assertEqual(manager.scene, SCENE)
        self.assertEqual(manager.player.position, counter)
        manager.begin_frame()
        self.assertFalse(manager.press_space(callback))
        self.assertEqual(callback.call_count, 1)

    def test_service_requires_contact_a_standable_position_and_an_unblocked_path(self):
        manager = self.manager()
        manager.enter_scene(SCENE)
        manager.player.position.update(650, 600)
        self.assertIsNone(manager.nearby_service_point())
        manager.player.position.update(680, 756)  # Counter wall / office envelope.
        self.assertFalse(self.floor.can_stand(manager.player.position, self.radius))
        self.assertIsNone(manager.nearby_service_point())
        manager.player.position.update(manager.action_positions[SCENE, COUNTER])
        with patch.object(self.floor, "can_move", return_value=False):
            self.assertIsNone(manager.nearby_service_point())
        manager.enter_scene("campus")
        manager.player.position.update(669, 756)
        self.assertIsNone(manager.nearby_service_point())

    def test_missing_duplicate_and_unpaired_markers_fail_clearly(self):
        for name in ("禮齋1", "禮齋2", COUNTER):
            broken = copy.copy(self.floor)
            broken.checkpoints = {key: p for key, p in self.floor.checkpoints.items() if p.name != name}
            with self.subTest(missing=name), self.assertRaisesRegex(ValueError, "缺少互動點"):
                self.manager(floor=broken)
        for duplicate_name in ("禮齋1", COUNTER, "未配對"):
            broken = copy.copy(self.floor)
            duplicate = copy.copy(self.point(self.floor, "禮齋1"))
            duplicate.id, duplicate.name = "duplicate", duplicate_name
            broken.checkpoints = {**self.floor.checkpoints, duplicate.id: duplicate}
            with self.subTest(extra=duplicate_name), self.assertRaisesRegex(ValueError, "重複|未配對"):
                self.manager(floor=broken)
        broken = copy.copy(self.campus)
        broken.checkpoints = {key: p for key, p in self.campus.checkpoints.items() if p.name != "禮齋2"}
        with self.assertRaisesRegex(ValueError, "找不到互動點「禮齋2」"):
            self.manager(campus=broken)

    def test_campus_legend_and_preview_register_only_the_authored_first_floor(self):
        manager = self.manager()
        groups = {title: {p.name for p in points} for title, points in manager.campus_groups}
        self.assertEqual(groups["禮齋"], {"禮齋1", "禮齋2"})
        self.assertIn(SCENE, INDOOR_SCENES)
        self.assertNotIn("li-dorm-2f", INDOOR_SCENES)
        self.assertNotIn("li-dorm-3f", INDOOR_SCENES)
        manager.enter_scene(SCENE)
        self.assertEqual(manager.scene_title, "禮齋 1F")
        self.assertNotIn(SCENE, manager.elevators)

    def test_real_game_requires_a_fresh_press_to_view_the_counter_and_preserves_quests(self):
        from nthu_quest import game

        manager = self.manager()
        start = manager.action_positions[SCENE, COUNTER]
        first, atm, notebook = FirstQuest(completed=True), ATMQuest(completed=True), NotebookQuest(has_notebook=True)
        captured, states, record = [], [], {}
        events = [[], [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
                  [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                   pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                  [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
                  [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)]]

        def create_manager(*args):
            record["manager"] = SceneManager(*args)
            return record["manager"]

        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                captured.append([])
                states.append((first.completed, atm.completed, notebook.has_notebook, notebook.completed))
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        original_font = pygame.font.Font

        class RecordingFont:
            def __init__(self, *args): self.font = original_font(*args)
            def render(self, message, *args, **kwargs):
                if captured:
                    captured[-1].append(message)
                return self.font.render(message, *args, **kwargs)

        with patch.object(sys, "argv", ["main.py", "--scene", SCENE, "--at", *map(str, start)]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.interiors[Path(filename).stem]), \
             patch.object(game, "SceneManager", side_effect=create_manager), \
             patch.object(game, "CampusRenderer", Renderer), patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(game, "FirstQuest", return_value=first), patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(game, "NotebookQuest", return_value=notebook), \
             patch.object(pygame.font, "Font", RecordingFont), \
             patch.object(pygame.time, "Clock", return_value=Mock(tick=lambda rate: 16)), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "get_pressed", return_value=defaultdict(bool)):
            game.main()
        prompt = f"空白鍵：查看{COUNTER}"
        notice = SERVICE_POINTS[SCENE][COUNTER]
        self.assertIn(prompt, captured[0])
        self.assertIn(prompt, captured[1])
        self.assertIn(notice, captured[2])
        self.assertEqual(states[:3], [(True, True, True, False)]*3)
        self.assertNotIn(notice, captured[3])
        self.assertEqual(record["manager"].scene, "campus")
        self.assertFalse(first.completed or atm.completed or notebook.has_notebook or notebook.completed)

    def test_travel_and_service_lookup_leave_all_authored_files_untouched(self):
        manager = self.manager()
        for name in ("禮齋1", "禮齋2"):
            manager.enter_scene("campus", self.point(self.campus, name).id)
            self.press(manager)
            manager.player.position.update(manager.action_positions[SCENE, COUNTER])
            self.assertEqual(manager.nearby_service_point().name, COUNTER)
        self.assertEqual({p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.assets}, self.hashes)


if __name__ == "__main__":
    unittest.main()
