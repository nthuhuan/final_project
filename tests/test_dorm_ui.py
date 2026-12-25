"""Player phone flow and real-map room lifecycle, spawn, desk and ending."""
from collections import defaultdict
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import game
from nthu_quest.camera import Camera
from nthu_quest.cutscene import Cutscene
from nthu_quest.dorm import ROOM_SCENE, CAPTCHA, DESCRIPTION, RESIDENCE, desk_position
from nthu_quest.hud import HUD
from nthu_quest.interior import InteriorMap
from nthu_quest.interactions import WorldActions
from nthu_quest.map_assets import indoor_map_path
from nthu_quest.map_manager import CampusMap
from nthu_quest.phone import Phone
from nthu_quest.player import Player
from nthu_quest.progress import Progress
from nthu_quest.scenes import SceneManager
from shared_maps import campus_map, interior_map


class RepairPhoneTests(unittest.TestCase):
    def choose(self, phone, label):
        options = phone.view().options
        phone.indices[phone.path[-1]] = next(i for i, opt in enumerate(options) if opt.label == label)
        phone.choose()

    def problems(self, phone):
        return {row.question.id for row in phone.form.rows if row.problem}

    def test_phone_requires_every_answer_and_corrects_mistakes_in_place(self):
        p = Progress(); phone = Phone(p)
        game.preview_progress(p, "repair-fault")
        # Can enter dorm repair system directly from browser without reading article first.
        phone.go("browser"); self.choose(phone, "宿舍修繕系統")
        self.assertFalse(p.repair.known)
        self.choose(phone, "提出修繕申請"); self.choose(phone, "送出報修")
        self.assertEqual(self.problems(phone), {"place", "item", "fault", "terms", "code"})
        for answer in ("一樓走廊", "冷氣機", "燈壞了。"):
            self.choose(phone, answer)
        self.choose(phone, "看條款")
        self.assertIn("應門", phone.view().body)
        self.choose(phone, "同意並回到表單")
        self.assertEqual(phone.page, "repair_form")
        for key in (pygame.K_1, pygame.K_0, pygame.K_KP3, pygame.K_4):
            self.assertTrue(phone.type_code(key))
        self.choose(phone, "送出報修")
        self.assertFalse(p.repair.completed)
        self.assertEqual(self.problems(phone), {"place", "item", "fault", "code"})
        for answer in ("我的寢室", "日光燈", DESCRIPTION):
            self.choose(phone, answer)
        self.assertTrue(phone.repair_draft.agreed, "Other answers must not silently take back the consent")
        # Closing/reopening and changing tracked tasks preserve an unsubmitted draft.
        phone.opened = False; p.track("english"); phone.opened = True
        phone.type_code(pygame.K_BACKSPACE); phone.type_code(pygame.K_3)
        self.assertEqual(phone.repair_draft.captcha, CAPTCHA)
        self.assertFalse(p.repair.completed)
        self.choose(phone, "送出報修")
        receipt = p.repair.receipt
        self.assertTrue(p.repair.completed)
        self.assertEqual(receipt.draft.residence, RESIDENCE)
        self.assertIn("2 床", phone.view().body)
        phone.go("repair_track"); self.choose(phone, "以保存的案件編號查詢")
        self.assertIn(receipt.number, phone.view().body)
        self.assertIn("等待派工", phone.view().body)
        phone.go("repair_track"); self.choose(phone, "以我的學號查詢")
        self.assertIn(receipt.number, phone.view().body)
        phone.go("repair_form")
        self.assertFalse(any("送出" in o.label for o in phone.view().options))
        self.assertEqual(p.repair.receipt, receipt)
        self.assertEqual((p.cash, p.bank, p.transit), (0, 1000, 10))


class DormWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        cls.maps = {scene: interior_map(scene) for scene in ("li-dorm-1f", ROOM_SCENE)}

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()
        self.p = Progress(); self.ui = HUD(self.p)
        self.s = SceneManager(self.campus, self.foodcourt, Player(self.campus.landmarks['新齋'].entrance, radius=2), Camera(), self.maps)
        self.w = WorldActions(self.s, self.p, self.ui.present)

    def click(self, label):
        next(op for name, op in self.ui.dialog.choices if name == label)()

    def test_lower_left_desk_is_reachable_and_ending_needs_a_fresh_local_confirmation(self):
        desk = self.w.desk
        self.assertLess(desk.x, self.maps[ROOM_SCENE].size[0]/2)
        self.assertGreater(desk.y, self.maps[ROOM_SCENE].size[1]/2)
        self.assertTrue(self.maps[ROOM_SCENE].can_stand(desk, self.s.player.radius))
        self.s.enter_scene(ROOM_SCENE)
        door = self.s.player.position.copy()
        self.assertTrue(self.maps[ROOM_SCENE].can_move(door, (340, desk.y), self.s.player.radius))
        self.assertTrue(self.maps[ROOM_SCENE].can_move((340, desk.y), desk, self.s.player.radius))
        self.s.player.position.update(desk)
        self.w.interact()
        self.assertIn("左下角 2 床", self.ui.dialog.title)
        self.assertFalse(self.p.finished)
        game.preview_progress(self.p, "ending")
        self.s.enter_scene("li-dorm-1f")
        target = self.w.navigation()
        self.assertEqual(target[0], "li-dorm-1f")
        self.assertIn("103", target[2])
        self.s.enter_scene(ROOM_SCENE); self.s.player.position.update(desk)
        self.w.interact()
        self.ui.dismiss()
        self.assertFalse(self.p.finished)
        self.w.interact()
        self.s.enter_scene("li-dorm-1f")
        self.click("收好紀錄，結束這段校園生活")
        self.assertFalse(self.p.finished)
        self.s.enter_scene(ROOM_SCENE); self.s.player.position.update(desk)
        self.w.interact(); self.click("收好紀錄，結束這段校園生活")
        self.assertTrue(self.p.finished)
        self.assertIsNone(self.w.navigation())
        self.ui.draw(pygame.Surface((1200, 820)), "禮齋 103", None, desk, None)

    def test_real_game_starts_at_desk_first_return_discovers_fault_and_reset_clears_it(self):
        record, frames = {}, []
        original_progress = game.Progress
        def create_progress(*args):
            record['p'] = original_progress(*args)
            return record['p']
        def create_scenes(*args):
            record['s'] = SceneManager(*args)
            return record['s']
        index = 0
        def events():
            nonlocal index
            s = record['s']
            if index == 1:
                s.enter_scene("li-dorm-1f")
            elif index == 2:
                s.enter_scene(ROOM_SCENE)
            elif index == 3:
                s.enter_scene("li-dorm-1f")
            result = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)] if index == 4 else [pygame.event.Event(pygame.QUIT)] if index == 5 else []
            index += 1
            return result
        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                p, s = record['p'], record['s']
                frames.append((s.scene, tuple(position), p.repair.left_room, p.repair.broken))
                return camera.transform(self.floor.size, position, viewport)
        with patch.object(sys, 'argv', ['main.py', '--no-card-loss']), \
             patch.object(game, 'INDOOR_SCENES', tuple(self.maps)), \
             patch.object(game, 'CampusMap', return_value=self.campus), \
             patch.object(game, 'InteriorMap', side_effect=lambda filename=None: self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
             patch.object(game, 'SceneManager', side_effect=create_scenes), patch.object(game, 'Progress', side_effect=create_progress), \
             patch.object(game, 'CampusRenderer', Renderer), patch.object(game, 'IndoorRenderer', Renderer), \
             patch.object(pygame.event, 'get', side_effect=events), \
             patch.object(pygame.key, 'get_pressed', return_value=defaultdict(bool)), \
             patch.object(pygame.key, 'get_focused', return_value=True):
            game.main()
        # The game sizes its player from follow_zoom, so use the desk spot for that player.
        self.assertEqual(frames[0], (ROOM_SCENE, tuple(desk_position(record['s'])), False, False))
        self.assertEqual(frames[1][2:], (True, False))
        self.assertEqual(frames[2][2:], (True, True))
        self.assertEqual(frames[4], frames[3])
        self.assertEqual(record['p'].minutes, 540)
        self.assertEqual(record['p'].started, {'campus', 'english', 'repair'})

    def test_real_game_confirms_record_freezes_at_ending_and_restarts_from_desk(self):
        record, frames = {}, []
        original_progress, original_hud = game.Progress, game.HUD
        def create_progress(*args):
            record['p'] = original_progress(*args)
            return record['p']
        def create_hud(*args):
            record['ui'] = original_hud(*args)
            return record['ui']
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE), pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],  # Skip the closing scene.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                p, ui = record['p'], record['ui']
                frames.append((p.finished, ui.phone.opened, tuple(position), p.minutes))
                return camera.transform(self.floor.size, position, viewport)
        with patch.object(sys, 'argv', ['main.py', '--no-card-loss', '--preview', 'ending']), \
             patch.object(game, 'INDOOR_SCENES', tuple(self.maps)), \
             patch.object(game, 'CampusMap', return_value=self.campus), \
             patch.object(game, 'InteriorMap', side_effect=lambda filename=None: self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
             patch.object(game, 'Progress', side_effect=create_progress), patch.object(game, 'HUD', side_effect=create_hud), \
             patch.object(game, 'CampusRenderer', Renderer), patch.object(game, 'IndoorRenderer', Renderer), \
             patch.object(pygame.event, 'get', side_effect=events), patch.object(Cutscene, 'SETTLE', 0), \
             patch.object(pygame.key, 'get_pressed', side_effect=[defaultdict(bool, {pygame.K_d: i > 0}) for i in range(len(events))]), \
             patch.object(pygame.key, 'get_focused', return_value=True):
            game.main()
        self.assertEqual([frame[0] for frame in frames], [False, True, True, True, True])
        self.assertEqual(frames[1], frames[2])
        self.assertEqual(frames[1], frames[3])
        self.assertFalse(any(frame[1] for frame in frames))

    def test_new_game_wakes_up_first_and_an_interrupted_morning_starts_over(self):
        record = {}
        original_hud, original_progress = game.HUD, game.Progress
        def create_hud(*args):
            record['ui'] = original_hud(*args)
            return record['ui']
        def create_progress(*args):
            record['p'] = original_progress(*args)
            return record['p']
        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                record['frames'].append((record['ui'].guide_open, record['p'].minutes))
                return camera.transform(self.floor.size, position, viewport)

        def play(events, save):
            record.update(frames=[], scenes=[])
            def watched(kind):
                def begin(*args):
                    record['scenes'].append(kind.__name__)
                    return kind(*args)
                return begin
            with patch.object(sys, 'argv', ['main.py', '--save-file', save]), \
                 patch.object(game, 'INDOOR_SCENES', tuple(self.maps)), \
                 patch.object(game, 'CampusMap', return_value=self.campus), \
                 patch.object(game, 'InteriorMap', side_effect=lambda filename=None: self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
                 patch.object(game, 'Progress', side_effect=create_progress), patch.object(game, 'HUD', side_effect=create_hud), \
                 patch.object(game, 'CampusRenderer', Renderer), patch.object(game, 'IndoorRenderer', Renderer), \
                 patch.object(game, 'opening', watched(game.opening)), patch.object(game, 'ending', watched(game.ending)), \
                 patch.object(pygame.event, 'get', side_effect=events), patch.object(Cutscene, 'SETTLE', 0), \
                 patch.object(pygame.key, 'get_pressed', return_value=defaultdict(bool)), \
                 patch.object(pygame.key, 'get_focused', return_value=True):
                game.main()
            return record['scenes'], record['frames']

        key = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k)]
        leave = [pygame.event.Event(pygame.QUIT)]
        with TemporaryDirectory() as folder:
            save = str(Path(folder)/"save.json")
            # Closed halfway: the game has not begun, so there is nothing to draw or to save yet.
            self.assertEqual(play([[], [], leave], save), (["opening"], []))
            self.assertEqual(record['p'].minutes, 540)
            self.assertFalse(Path(save).exists())
            # Skipped: the guide follows at once.
            scenes, frames = play([[], key(pygame.K_SPACE), key(pygame.K_ESCAPE), [], leave], save)
            self.assertEqual((scenes, frames), (["opening"], [(True, 540), (True, 540)]))
            # From then on the save is resumed without either of them.
            scenes, frames = play([[], leave], save)
            self.assertEqual((scenes, [guide for guide, _ in frames]), ([], [False, False]))

    def test_escape_never_exits_and_phone_back_ignores_a_repeat_in_real_loop(self):
        record, frames = {}, []
        original_hud = game.HUD

        def create_hud(*args):
            record['ui'] = original_hud(*args)
            return record['ui']

        events = [
            # Normal gameplay: Escape must not exit the game.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            # Open phone, enter tasks, then Esc + repeat Esc returns once to home.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, repeat=1)],
            # Re-enter tasks, then A + repeat A returns once to home; fresh A closes phone.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, repeat=1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)],
            # Trigger ending, verify Escape on ending screen also does not exit.
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],  # Skips the closing scene.
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.QUIT)],
        ]

        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                ui = record['ui']
                frames.append((ui.phone.opened, ui.phone.page, ui.progress.finished))
                return camera.transform(self.floor.size, position, viewport)

        with patch.object(sys, 'argv', ['main.py', '--no-card-loss', '--preview', 'ending']), \
             patch.object(game, 'INDOOR_SCENES', tuple(self.maps)), \
             patch.object(game, 'CampusMap', return_value=self.campus), \
             patch.object(game, 'InteriorMap', side_effect=lambda filename=None: self.foodcourt if filename is None else self.maps[Path(filename).stem]), \
             patch.object(game, 'HUD', side_effect=create_hud), \
             patch.object(game, 'CampusRenderer', Renderer), patch.object(game, 'IndoorRenderer', Renderer), \
             patch.object(pygame.event, 'get', side_effect=events), patch.object(Cutscene, 'SETTLE', 0), \
             patch.object(pygame.key, 'get_pressed', return_value=defaultdict(bool)), \
             patch.object(pygame.key, 'get_focused', return_value=True):
            game.main()

        self.assertEqual(len(frames), len(events)-1)  # The scene takes the place of one frame.
        self.assertEqual(frames[0], (False, "home", False))
        self.assertEqual(frames[2], (True, "tasks", False))
        self.assertEqual(frames[3], (True, "home", False))   # Esc returned once, repeat ignored
        self.assertEqual(frames[4], (True, "tasks", False))
        self.assertEqual(frames[5], (True, "home", False))   # A returned once, repeat ignored
        self.assertEqual(frames[6], (False, "home", False))  # Fresh A closed phone from home
        self.assertEqual(frames[9], (False, "home", True))   # Esc ignored on ending screen
        self.assertEqual(frames[10], (False, "home", True))  # QUIT exited on final frame


if __name__ == '__main__':
    unittest.main()
