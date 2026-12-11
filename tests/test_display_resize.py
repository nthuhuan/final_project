"""Dynamic window sizing, live resize events and responsive HUD rendering."""
from collections import defaultdict
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import game
from nthu_quest.camera import Camera
from nthu_quest.hud import HUD
from nthu_quest.interior import InteriorMap
from nthu_quest.map_assets import indoor_map_path
from nthu_quest.map_manager import CampusMap
from nthu_quest.progress import Progress
from shared_maps import campus_map, interior_map


class DisplayResizeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        cls.maps = {
            scene: interior_map(scene)
            for scene in ("li-dorm-1f", "li-dorm-103")
        }

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()

    def test_initial_window_size_fits_scaled_screens_and_keeps_default_when_space_allows(self):
        # 175%-scaled display work area (smaller than 1200x820 in both axes)
        scaled = game.initial_window_size(work_area=(1170, 731))
        self.assertLess(scaled[0], 1170)
        self.assertLess(scaled[1], 731)
        self.assertGreaterEqual(scaled[0], 640)
        self.assertGreaterEqual(scaled[1], 480)

        # 1080p @ 150% scaling work area
        scaled_150 = game.initial_window_size(work_area=(1280, 680))
        self.assertEqual(scaled_150[0], 1200)
        self.assertLessEqual(scaled_150[1], 600)

        # Large desktop keeps preferred 1200x820
        large = game.initial_window_size(work_area=(1920, 1040))
        self.assertEqual(large, game.DEFAULT_WINDOW_SIZE)

        # Desktop-size fallback (non-Windows) leaves room for taskbar/titlebar
        fallback = game.initial_window_size(desktop_size=(1366, 768))
        self.assertLessEqual(fallback[0], 1200)
        self.assertLess(fallback[1], 768)

        # Dummy driver stays deterministic for tests and smoke previews
        self.assertEqual(game.initial_window_size(), game.DEFAULT_WINDOW_SIZE)

    def test_camera_transform_handles_dynamic_and_tiny_viewports(self):
        camera = Camera()
        camera.toggle()
        camera.update(2)
        small_zoom, _ = camera.transform((4000, 4000), (2000, 2000), pygame.Rect(0, 0, 800, 500))
        large_zoom, _ = camera.transform((4000, 4000), (2000, 2000), pygame.Rect(0, 0, 1600, 1000))
        self.assertGreater(large_zoom, small_zoom)
        tiny_zoom, _ = camera.transform((4000, 4000), (2000, 2000), pygame.Rect(0, 0, 20, 20))
        self.assertGreater(tiny_zoom, 0)

    def test_hud_draws_all_overlays_cleanly_across_window_sizes(self):
        p = Progress()
        game.preview_progress(p, "ending")
        p.notify("測試通知標題很長時也不會超出邊界", "這是一段通知內容，用來確認不同視窗寬高都能安全折行並顯示。")
        ui = HUD(p)
        ui.begin_frame(0.016)
        scenes_stub = Mock(
            scene="library-1f",
            floor_menu_title="圖書館電梯",
            floor_choices=[(f"library-{n}f", f"圖書館 {n} 樓") for n in range(1, 7)],
            selected_floor=2,
        )
        for size in ((640, 480), (900, 580), (1130, 651), (1200, 820), (1600, 960)):
            with self.subTest(size=size):
                surface = pygame.Surface(size)
                # Base HUD + toast + prompt + compass
                ui.phone.opened = False
                ui.bag_open = False
                ui.dialog = None
                p.finished = False
                ui.draw(surface, "旺宏館圖書館 1 樓", ("campus", pygame.Vector2(300, 300), "目標"),
                        pygame.Vector2(100, 100), "按空白鍵與櫃檯互動")
                # Phone home & long article
                ui.phone.opened = True
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)
                ui.phone.go("article", "card")
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)
                ui.phone.back()
                ui.phone.opened = False
                # Inventory tray
                ui.bag_open = True
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)
                ui.bag_open = False
                # Controls guide
                ui.open_guide()
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)
                ui.close_guide()
                # Event dialog
                ui.present("確認操作", "這是一段對話框說明文字，測試在不同視窗大小下不會裁切或報錯。",
                           [("選項一", lambda: None), ("選項二", lambda: None)])
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)
                ui.dismiss()
                # RPG speech dialog
                ui.present("中文課 1/4", "歡迎來到第一堂中文課，今天先說明上課規則與加簽方式。",
                           [("繼續", lambda: None)], cancel_label="暫停聽課",
                           kind="speech", speaker="中文課老師", portrait="teacher", progress_badge="1/4")
                ui.draw(surface, "劉炯朗館 125室", None, pygame.Vector2(100, 100), None)
                ui.dismiss()
                # Floor menu (6 floors)
                ui.draw_floor_menu(surface, scenes_stub)
                # Ending screen
                p.finished = True
                ui.draw(surface, "禮齋 103", None, pygame.Vector2(100, 100), None)

    def test_game_loop_resizes_viewport_clamps_minimum_and_ignores_minimize(self):
        viewports = []
        set_mode_calls = []
        real_set_mode = pygame.display.set_mode

        def recording_set_mode(size, flags=0, *args, **kwargs):
            set_mode_calls.append((tuple(size), flags))
            return real_set_mode(size, flags, *args, **kwargs)

        events = [
            [],
            [pygame.event.Event(pygame.VIDEORESIZE, size=(960, 600), w=960, h=600)],
            [pygame.event.Event(pygame.WINDOWSIZECHANGED, x=1400, y=900)],
            [pygame.event.Event(pygame.VIDEORESIZE, size=(320, 200), w=320, h=200)],
            [pygame.event.Event(pygame.WINDOWSIZECHANGED, x=0, y=0)],
            [pygame.event.Event(pygame.QUIT)],
        ]

        class Renderer:
            def __init__(self, floor):
                self.floor = floor

            def prepare_overview(self, *args, **kwargs):
                pass

            def apply_construction(self, *args):
                pass

            def draw(self, screen, camera, position, viewport, player_image=None):
                viewports.append((screen.get_size(), viewport.size))
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        with patch.object(sys, "argv", ["main.py", "--no-card-loss"]), \
             patch.object(game, "INDOOR_SCENES", tuple(self.maps)), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
             patch.object(game, "CampusRenderer", Renderer), \
             patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(pygame.display, "set_mode", side_effect=recording_set_mode), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", return_value=defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()

        self.assertTrue(set_mode_calls[0][1] & pygame.RESIZABLE)
        self.assertEqual(
            viewports,
            [
                ((1200, 820), (1200, 820)),
                ((960, 600), (960, 600)),
                ((1400, 900), (1400, 900)),
                ((640, 480), (640, 480)),
                ((640, 480), (640, 480)),
                ((640, 480), (640, 480)),
            ],
        )


if __name__ == "__main__":
    unittest.main()
