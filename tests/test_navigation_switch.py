"""N, the task card and the phone all hide guidance without touching the task."""
from collections import defaultdict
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

from nthu_quest import game
from nthu_quest.hud import HUD
from nthu_quest.phone import Phone
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress
from nthu_quest.savegame import apply_state, dump_state, load_game, save_game
from shared_maps import campus_map, interior_map
from test_savegame import _StubScenes


def drawn(ui, size=(1200, 820)):
    screen = pygame.Surface(size)
    ui.draw(screen, "校園", None, pygame.Vector2(), "")
    return screen


def click(ui, rect):
    ui.handle_mouse_down(ui.to_screen_rect(rect).center)


class SwitchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def hud(self, **rental):
        ui = HUD(Progress(), ui_scale=1.4, text_scale=1.2)
        ui.oloo = SimpleNamespace(**{"riding": False, "pushing": False, "parked": None, "navigation_target": None, **rental})
        return ui

    def test_key_and_task_card_switch_guidance_and_keep_the_task(self):
        ui = self.hud()
        p = ui.progress
        ui.key(pygame.K_n)
        self.assertFalse(p.navigation_on)
        self.assertEqual(p.tracked, "campus")
        drawn(ui)
        click(ui, ui._hud_navigation_btn)
        self.assertTrue(p.navigation_on)
        self.assertFalse(ui.modal)

    def test_card_stays_clickable_beside_the_phone_and_the_item_tray(self):
        for opened in ("phone", "bag"):
            with self.subTest(opened):
                ui = self.hud()
                ui.phone.opened, ui.bag_open = opened == "phone", opened == "bag"
                drawn(ui)
                click(ui, ui._hud_navigation_btn)
                self.assertFalse(ui.progress.navigation_on)
                self.assertTrue(ui.modal)

    def test_switch_fits_the_task_card_at_every_window_size(self):
        for size in ((640, 480), (900, 640), (1680, 1148)):
            with self.subTest(size):
                ui = self.hud()
                drawn(ui, size)
                switch = ui._hud_navigation_btn
                title = ui.type.image("NTHU / CAMPUS QUEST", 13).get_width()
                self.assertGreater(switch.left, 36 + title)
                self.assertLess(switch.bottom, 54 + 8)  # Above the task title.

    def test_turning_off_also_drops_a_scooter_search_and_never_turns_tasks_on(self):
        for navigation_on in (True, False):
            with self.subTest(navigation_on=navigation_on):
                ui = self.hud(navigation_target=("campus", (1, 2), "oloo 租借站"))
                ui.progress.navigation_on = navigation_on
                self.assertTrue(ui.guiding)
                ui.key(pygame.K_n)
                self.assertIsNone(ui.oloo.navigation_target)
                self.assertFalse(ui.guiding)
                ui.key(pygame.K_n)
                self.assertTrue(ui.progress.navigation_on)

    def test_phone_offers_to_stop_for_the_current_target_only(self):
        p = Progress()
        phone = Phone(p)

        def labels(task):
            phone.path = [("home", None), ("tasks", None), ("task", task)]
            return [option.label for option in phone.view().options]

        self.assertEqual(labels("campus"), ["關閉導航"])
        self.assertEqual(labels("english"), ["設為導航目標"])
        labels("campus")
        phone.choose()
        self.assertFalse(p.navigation_on)
        self.assertEqual(p.tracked, "campus")
        phone.path = [("home", None), ("tasks", None)]
        self.assertFalse(any("正在導航" in option.detail for option in phone.view().options))
        # Choosing a target, even the same one, brings guidance back.
        self.assertEqual(labels("campus"), ["設為導航目標"])
        phone.choose()
        self.assertTrue(p.navigation_on)
        phone.path = [("home", None), ("tasks", None)]
        self.assertTrue(any("正在導航" in option.detail for option in phone.view().options))

    def test_choice_survives_saving_and_older_saves_keep_guidance(self):
        p, art, scenes = Progress(), PlayerArt(), _StubScenes()
        p.navigation_on = False
        with TemporaryDirectory() as folder:
            path = Path(folder) / "savegame.json"
            save_game(path, scenes, p, Phone(p), art, saved_at=100)
            loaded = Progress()
            self.assertTrue(load_game(path, _StubScenes(), loaded, Phone(loaded), PlayerArt(), now=100)[0])
        self.assertFalse(loaded.navigation_on)
        loaded.reset()
        self.assertTrue(loaded.navigation_on)
        state = dump_state(scenes, p, Phone(p), art, saved_at=100)
        del state["progress"]["navigation_on"]
        older = Progress()
        apply_state(state, _StubScenes(), older, Phone(older), PlayerArt(), now=100)
        self.assertTrue(older.navigation_on)


class SwitchGameTests(unittest.TestCase):
    def test_guidance_disappears_from_the_world_and_the_map(self):
        pygame.init()
        self.addCleanup(pygame.init)
        progress, targets, routes = Progress(), [], []
        progress.tracked = "atm"
        progress.started.add("atm")
        keys = defaultdict(bool)

        def press(code):
            return [pygame.event.Event(kind, key=code) for kind in (pygame.KEYDOWN, pygame.KEYUP)]

        original_markers, original_map = game.draw_markers, game.CampusSchematicMap.draw

        def markers(screen, scenes, art, renderer, viewport, zoom, origin, target, *args, **kwargs):
            targets.append(target)
            routes.append(renderer.navigation_route)
            return original_markers(screen, scenes, art, renderer, viewport, zoom, origin, target, *args, **kwargs)

        def schematic(self, *args, **kwargs):
            targets.append(kwargs["target"])
            routes.append(kwargs["route"])
            return original_map(self, *args, **kwargs)

        frames = [[], press(pygame.K_n), press(pygame.K_m), press(pygame.K_n), press(pygame.K_ESCAPE),
                  [pygame.event.Event(pygame.QUIT)]]
        with patch.object(game, "CampusMap", return_value=campus_map()), \
             patch.object(game, "Progress", return_value=progress), \
             patch.object(game, "INDOOR_SCENES", ()), \
             patch.object(game, "InteriorMap", return_value=interior_map()), \
             patch.object(game, "draw_markers", side_effect=markers), \
             patch.object(game.CampusSchematicMap, "draw", schematic), \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(pygame.event, "get", side_effect=frames), \
             patch.object(pygame.key, "get_pressed", return_value=keys), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main(["--scene", "campus", "--no-card-loss", "--quest", "2"])
        shown = [target is not None for target in targets]
        self.assertEqual(shown, [True, False, False, True, True, True])
        self.assertEqual([route is not None for route in routes], shown)


if __name__ == "__main__":
    unittest.main()
