"""One-page forms: few keys, answers in place, and everything visible at any window size."""
import os
from pathlib import Path
import sys
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import form_art
from nthu_quest.dorm import CAPTCHA, RepairDraft
from nthu_quest.game import preview_progress
from nthu_quest.hud import HUD
from nthu_quest.progress import Progress

DIGITS = {digit: getattr(pygame, f"K_{digit}") for digit in "0123456789"}


class FormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def open(self, page, seed=0, *, ui_scale=1.4):
        progress = Progress()
        progress.choice_seed = seed
        preview_progress(progress, "repair-fault")
        ui = HUD(progress, ui_scale=ui_scale, text_scale=1.2)
        ui.phone.opened = True
        ui.phone.go(page)
        return ui

    def draw(self, ui, size=(1680, 1010)):
        screen = pygame.Surface(size)
        ui.draw(screen, "校園", None, pygame.Vector2(), None)
        return screen

    def press(self, ui, *keys):
        for key in keys:
            if key == pygame.K_SPACE:
                ui.activate()
            else:
                self.assertTrue(ui.key(key))

    def steer(self, ui, label):
        """Reach an answer with the arrow keys alone and return how many it took."""
        phone, keys = ui.phone, 0
        goal = next(i for i, option in enumerate(phone.view().options) if option.label == label)
        row = phone.form.row_at(goal)
        stacked = row.question is not None and row.question.stacked
        while phone.index != goal:
            here = phone.form.row_at(phone.index)
            if here.first != row.first or stacked:
                key = pygame.K_DOWN if phone.index < goal else pygame.K_UP
            else:
                key = pygame.K_RIGHT if phone.index < goal else pygame.K_LEFT
            self.press(ui, key)
            keys += 1
            self.assertLess(keys, 20)
        self.press(ui, pygame.K_SPACE)
        return keys + 1

    def test_whole_repair_takes_about_ten_keys_instead_of_thirty_six(self):
        for seed in range(1, 40):
            with self.subTest(seed=seed):
                ui = self.open("repair_form", seed)
                keys = sum(self.steer(ui, label) for label in
                           ("我的寢室", "日光燈", "開關打開後燈仍不亮，請派人檢查。", "同意維修人員進寢室"))
                self.press(ui, *(DIGITS[digit] for digit in CAPTCHA), pygame.K_SPACE)
                self.assertTrue(ui.progress.repair.completed)
                self.assertLessEqual(keys + len(CAPTCHA) + 1, 14)

    def test_whole_english_form_by_keyboard(self):
        ui = self.open("form", seed=5)
        for label in ("IELTS", "6.5", "內容和成績單正本相符", "送出申請表"):
            self.steer(ui, label)
        self.assertTrue(ui.progress.english.form_filed)
        self.assertTrue(ui.phone.form.banner)
        self.draw(ui)
        self.assertEqual(ui._phone_option_hitboxes, [])

    def test_changing_the_exam_offers_its_scores_and_forgets_the_old_one(self):
        ui = self.open("form")
        scores = next(row for row in ui.phone.form.rows if row.question.id == "score")
        self.assertEqual(scores.count, 0)
        self.press(ui, pygame.K_SPACE, pygame.K_SPACE)
        self.assertEqual((ui.phone.exam, ui.phone.exam_score), ("ielts", "5.5"))
        self.steer(ui, "TOEFL")
        self.assertEqual((ui.phone.exam, ui.phone.exam_score), ("toefl", None))
        self.assertIn("105", [option.label for option in ui.phone.view().options])

    def test_wrong_answers_are_marked_and_visited_one_after_the_other(self):
        ui = self.open("repair_form")
        for label in ("一樓走廊", "日光燈", "燈壞了。", "同意維修人員進寢室"):
            self.steer(ui, label)
        self.press(ui, *(DIGITS[digit] for digit in "9999"), pygame.K_SPACE)
        phone = ui.phone
        marked = [row.question.id for row in phone.form.rows if row.problem]
        self.assertEqual(marked, ["place", "fault", "code"])
        for expected, label in (("place", "我的寢室"), ("fault", "開關打開後燈仍不亮，請派人檢查。")):
            self.assertEqual(phone.form.row_at(phone.index).question.id, expected)
            self.steer(ui, label)
        self.assertEqual(phone.form.row_at(phone.index).question.id, "code")
        self.press(ui, pygame.K_DELETE, *(DIGITS[digit] for digit in CAPTCHA))
        self.assertIsNone(phone.form.row_at(phone.index).question, "The button is next once all is well")
        self.press(ui, pygame.K_SPACE)
        self.assertTrue(ui.progress.repair.completed)

    def all_but_the_code(self):
        ui = self.open("repair_form")
        for label in ("我的寢室", "日光燈", "開關打開後燈仍不亮，請派人檢查。", "同意維修人員進寢室"):
            self.steer(ui, label)
        return ui

    def place(self, ui):
        """The focused question and the number of the answer or box within it."""
        row = ui.phone.form.row_at(ui.phone.index)
        return (row.question.id if row.question else "button"), ui.phone.index - row.first

    def test_a_mistyped_code_is_corrected_by_typing_again(self):
        for sent in (False, True):
            for typed in ("1", CAPTCHA):  # Only the wrong first digit, or the whole code once more.
                with self.subTest(sent=sent, typed=typed):
                    ui = self.all_but_the_code()
                    self.press(ui, *(DIGITS[digit] for digit in "7033"))
                    self.assertEqual(self.place(ui), ("button", 0))
                    if sent:
                        self.press(ui, pygame.K_SPACE)
                        self.assertEqual(set(ui.phone.form_problems), {"code"})
                        self.assertEqual(self.place(ui), ("code", 0))
                    self.press(ui, *(DIGITS[digit] for digit in typed))
                    self.assertEqual(ui.phone.repair_draft.captcha, CAPTCHA)
                    self.assertFalse(ui.phone.form_problems)
                    if typed == "1":
                        self.assertEqual(self.place(ui), ("code", 1))
                        self.press(ui, pygame.K_SPACE)  # Nothing left to change here.
                    self.assertEqual(self.place(ui), ("button", 0))
                    self.press(ui, pygame.K_SPACE)
                    self.assertTrue(ui.progress.repair.completed)

    def test_single_boxes_of_the_code_are_reached_by_mouse_and_arrows(self):
        ui = self.all_but_the_code()
        self.press(ui, *(DIGITS[digit] for digit in "1073"))
        self.draw(ui)
        first = next(row.first for row in ui.phone.form.rows if row.question and row.question.code)
        boxes = {index: rect for rect, index in ui._phone_option_hitboxes}
        ui.handle_mouse_down(ui.to_screen_rect(boxes[first+2]).center)
        self.assertEqual(self.place(ui), ("code", 2))
        self.press(ui, DIGITS["3"])
        self.assertEqual(ui.phone.repair_draft.captcha, CAPTCHA)
        self.press(ui, *[pygame.K_LEFT]*5)
        self.assertEqual((ui.phone.page, self.place(ui)), ("repair_form", ("code", 0)), "The first box is no way out")
        self.press(ui, pygame.K_RIGHT, pygame.K_BACKSPACE)
        self.assertEqual((ui.phone.repair_draft.captcha, self.place(ui)), ("103", ("code", 3)))
        self.press(ui, pygame.K_SPACE)
        self.assertEqual(self.place(ui), ("code", 3), "An empty box has to be filled first")
        self.press(ui, DIGITS["3"])
        self.assertEqual((ui.phone.repair_draft.captcha, self.place(ui)), (CAPTCHA, ("button", 0)))
        # A box in the middle of an empty code still begins on the left.
        self.press(ui, pygame.K_DELETE)
        self.draw(ui)
        ui.handle_mouse_down(ui.to_screen_rect(boxes[first+2]).center)
        self.press(ui, DIGITS["1"])
        self.assertEqual((ui.phone.repair_draft.captcha, self.place(ui)), ("1", ("code", 1)))

    def test_backspace_walks_back_through_the_code_and_delete_empties_it(self):
        ui = self.all_but_the_code()
        self.press(ui, *(DIGITS[digit] for digit in "7033"))
        for left in ("703", "70", "7", "", ""):
            self.press(ui, pygame.K_BACKSPACE)
            self.assertEqual(ui.phone.repair_draft.captcha, left)
        self.assertEqual(self.place(ui), ("code", 0))
        self.press(ui, DIGITS["1"], DIGITS["0"])
        self.assertEqual(self.place(ui), ("code", 2))
        self.press(ui, pygame.K_DELETE)
        self.assertEqual((ui.phone.repair_draft.captcha, self.place(ui)), ("", ("code", 0)))

    def test_digits_of_the_picture_cannot_be_mixed_up(self):
        dots = {digit: "".join(rows) for digit, rows in form_art.DIGITS.items()}
        self.assertEqual(set(dots), set("0123456789"))
        for a, first in dots.items():
            self.assertEqual((len(first), set(first)), (35, {"0", "1"}))
            for b, second in dots.items():
                if a < b:
                    self.assertGreaterEqual(sum(x != y for x, y in zip(first, second)), 2, (a, b))
        self.assertGreater(sum(x != y for x, y in zip(dots["1"], dots["7"])), 12)

    def test_left_goes_back_only_from_the_first_answer_of_a_row(self):
        for key in (pygame.K_a, pygame.K_LEFT):
            ui = self.open("repair_form")
            self.press(ui, pygame.K_RIGHT, key)
            self.assertEqual(ui.phone.page, "repair_form")
            self.press(ui, key)
            self.assertEqual(ui.phone.page, "home")
        ui.phone.go("repair_form")
        self.press(ui, pygame.K_ESCAPE)
        self.assertEqual(ui.phone.page, "home")

    def test_a_check_box_can_be_cleared_and_digits_leave_other_pages_alone(self):
        ui = self.open("repair_form")
        self.steer(ui, "同意維修人員進寢室")
        self.steer(ui, "同意維修人員進寢室")
        self.assertFalse(ui.phone.repair_draft.agreed)
        ui.phone.go("repair_home")
        self.assertFalse(ui.phone.type_code(pygame.K_1))
        self.assertEqual(ui.phone.repair_draft.captcha, "")

    def test_draft_of_an_older_version_only_asks_again_for_what_changed(self):
        ui = self.open("repair_form")
        ui.phone.repair_draft = RepairDraft(True, "一二區", "禮齋", "禮齋", "102", "2", ("一二區", "禮齋", "禮齋", "103", "2"),
                                            "照明", "桌燈", "禮齋一樓 103 室的校方日光燈，返回寢室後開啟開關仍未亮，請協助檢查。", True, CAPTCHA)
        blank = [row.question.id for row in ui.phone.form.rows if row.question and not row.question.answered]
        self.assertEqual(blank, ["item", "fault"])
        for label in ("日光燈", "開關打開後燈仍不亮，請派人檢查。", "送出報修"):
            self.steer(ui, label)
        self.assertTrue(ui.progress.repair.completed)
        self.assertEqual(ui.progress.repair.receipt.draft.room, "103")

    def test_focus_stays_on_screen_and_every_answer_can_be_clicked(self):
        for size in ((640, 480), (900, 640), (1200, 820), (1680, 1010)):
            for page in ("form", "repair_form"):
                with self.subTest(size=size, page=page):
                    ui = self.open(page, ui_scale=1.4 if size[0] > 640 else 1.0)
                    for _ in range(12):
                        self.draw(ui, size)
                        focus = [rect for rect, index in ui._phone_option_hitboxes if index == ui.phone.index]
                        self.assertTrue(focus)
                        self.assertTrue(ui._phone_options_rect.inflate(8, 8).contains(focus[0]), focus)
                        self.press(ui, pygame.K_DOWN)
                    self.assertIsNone(ui.phone.form.row_at(ui.phone.index).question)
        ui = self.open("repair_form")
        self.draw(ui)
        boxes = dict((index, rect) for rect, index in ui._phone_option_hitboxes)
        self.assertEqual(len(boxes), len(ui.phone.view().options))
        labels = [option.label for option in ui.phone.view().options]
        ui.handle_mouse_down(ui.to_screen_rect(boxes[labels.index("日光燈")]).center)
        self.assertEqual(ui.phone.repair_draft.equipment, "日光燈")
        ui.handle_mouse_down(ui.to_screen_rect(boxes[labels.index("看條款")]).center)
        self.assertEqual(ui.phone.page, "repair_terms", "The link lies on top of the check box")


if __name__ == "__main__":
    unittest.main()
