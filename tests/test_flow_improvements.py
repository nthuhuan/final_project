"""Gameplay-flow helpers: shuffled choices, phone hints, ending stats and restart."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import game
from nthu_quest.course import CLASS_SCENE, GOOD_MAIL, LECTURE, MailDraft
from nthu_quest.dorm import ROOM_SCENE
from nthu_quest.hud import HUD
from nthu_quest.phone import Phone
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress, Status
from nthu_quest.savegame import load_game, save_game
from nthu_quest.settings import load_text_scale, load_ui_scale
from nthu_quest.text import Type

from test_savegame import _StubScenes


def finish_class(p):
    for index in range(len(LECTURE)):
        p.acknowledge_class(CLASS_SCENE, index)


class ChoiceOrderTests(unittest.TestCase):
    def test_seed_zero_keeps_authored_order(self):
        self.assertEqual(Progress().arrange("form", "abcdef"), list("abcdef"))

    def test_order_is_stable_per_save_and_differs_between_keys(self):
        p = Progress()
        p.choice_seed = 12345
        first = p.arrange("form", "abcdefgh")
        self.assertEqual(first, p.arrange("form", "abcdefgh"))
        self.assertEqual(sorted(first), list("abcdefgh"))
        orders = {tuple(p.arrange(f"key{i}", "abcdefgh")) for i in range(10)}
        self.assertGreater(len(orders), 1)

    def test_seed_and_completion_times_survive_save(self):
        p1 = Progress()
        p1.choice_seed = 777
        finish_class(p1)
        p1.check_completion()
        self.assertIn("campus", p1.completed_at)
        scenes, art = _StubScenes(), PlayerArt()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            save_game(path, scenes, p1, Phone(p1), art, saved_at=100)
            p2 = Progress()
            loaded, _, _ = load_game(path, scenes, p2, Phone(p2), art, now=100)
        self.assertTrue(loaded)
        self.assertEqual(p2.choice_seed, 777)
        self.assertEqual(p2.completed_at, p1.completed_at)


class PhoneHintTests(unittest.TestCase):
    def test_enrollment_steps_point_at_email_then_system(self):
        p = Progress()
        finish_class(p)
        p.track("enrollment")
        self.assertEqual(p.phone_step(), "Email")
        p.enrollment.course_known = True
        p.enrollment.send_mail(p, MailDraft(**GOOD_MAIL))
        self.assertIsNone(p.phone_step())  # waiting for the reply
        p.advance(30)
        p.enrollment.read_reply(0)
        self.assertEqual(p.phone_step(), "加簽系統")

    def test_on_foot_and_complete_tasks_have_no_phone_step(self):
        p = Progress()
        self.assertIsNone(p.phone_step("campus"))
        self.assertEqual(p.phone_step("english"), "通訊 → 家人")
        self.assertIsNone(p.phone_step("repair"))  # not started yet
        p.repair.transition(p, ROOM_SCENE, "li-dorm-1f")
        p.repair.transition(p, "li-dorm-1f", ROOM_SCENE)
        self.assertEqual(p.phone_step("repair"), "瀏覽器 → 宿舍修繕系統")

    def test_waiting_hint_suggests_another_task_then_rest(self):
        p = Progress()
        e = p.english
        e.read("english"); e.request_original(); e.send_address(p); e.file_form()
        p.track("english")
        self.assertEqual(p.task("english").status, Status.WAITING)
        self.assertIn(p.task("campus").title, p.waiting_hint())
        finish_class(p)
        p.started -= {"notebook", "enrollment"}
        self.assertIn("休息與等待", p.waiting_hint())
        p.track("campus")
        self.assertIsNone(p.waiting_hint())


class EndingTests(unittest.TestCase):
    def test_life_record_lists_completion_times_and_spending(self):
        p = Progress()
        game.preview_progress(p, "ending")
        record = p.life_record()
        self.assertIn(f"（{p.clock_label(p.completed_at['repair'])}）", record)
        spent = 1010 - (p.cash + p.bank + p.transit)
        self.assertIn(f"共花費 {spent} 元", record)

    def test_the_whole_life_record_is_visible_at_the_desk_and_in_the_ending(self):
        pygame.init()
        hidden, paragraph = {}, Type.paragraph

        def watched(self, screen, text, *args, **kwargs):
            result = paragraph(self, screen, text, *args, **kwargs)
            hidden[text] = result[1]
            return result

        for size in ((1200, 820), (1680, 952), (1680, 1148), (1920, 1040)):
            for view in ("desk", "ending"):
                with self.subTest(size=size, view=view), patch.object(Type, "paragraph", watched):
                    p = Progress()
                    game.preview_progress(p, "ending")
                    ui = HUD(p)
                    ui.set_ui_scale(load_ui_scale())
                    ui.set_text_scale(load_text_scale())
                    if view == "desk":
                        ui.present("我的校園生活紀錄", p.life_record(), [("收好紀錄", lambda: None)])
                    else:
                        self.assertTrue(p.finish())
                    ui.draw(pygame.Surface(size), "禮齋103", None, pygame.Vector2(), None)
                    self.assertEqual(hidden[p.life_record()], 0)

    def test_a_dialog_keeps_its_size_while_the_text_fits(self):
        pygame.init()
        ui = HUD(Progress())
        sizes, paragraph = [], Type.paragraph

        def watched(self, screen, text, rect, size=18, *args, **kwargs):
            sizes.append((rect.w, size))
            return paragraph(self, screen, text, rect, size, *args, **kwargs)

        with patch.object(Type, "paragraph", watched):
            for lines in (3, 40):
                ui.present("標題", "\n".join(["很長的一行"]*lines))
                ui.draw_dialog(pygame.Surface((1200, 820)))
        self.assertEqual(sizes[0], (512, 19))
        self.assertGreater(sizes[1][0], 512)
        self.assertLess(sizes[1][1], 19)

    def test_main_restarts_with_new_game_flag_when_ending_asks(self):
        calls = []

        def fake_run(argv):
            calls.append(list(argv))
            return "new-game" if len(calls) == 1 else None

        with patch.object(game, "_run", side_effect=fake_run):
            game.main(["--save-file", "x.json"])
        self.assertEqual(calls, [["--save-file", "x.json"], ["--save-file", "x.json", "--new-game"]])


if __name__ == "__main__":
    unittest.main()
