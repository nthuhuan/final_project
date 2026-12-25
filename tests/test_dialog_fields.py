"""Numbers typed into a dialog come from the keys, not from an input method."""
import os
from pathlib import Path
import sys
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.hud import HUD
from nthu_quest.progress import Progress
from nthu_quest.text_input import DigitField


class DigitFieldTests(unittest.TestCase):
    def test_both_rows_of_digits_a_fixed_length_and_corrections(self):
        item = DigitField("", 4)
        for key in (pygame.K_1, pygame.K_KP0, pygame.K_a, pygame.K_9, pygame.K_KP5, pygame.K_7):
            item.handle_key(key)
        self.assertEqual(item.text, "1095")
        self.assertTrue(item.complete)
        item.handle_key(pygame.K_BACKSPACE)
        self.assertEqual(item.text, "109")
        item.handle_key(pygame.K_DELETE)
        item.handle_key(pygame.K_BACKSPACE)
        self.assertEqual(item.text, "")

    def test_a_rejected_number_gives_way_to_the_next_digit(self):
        item = DigitField("", 4, "7033", rejected=True)
        item.handle_key(pygame.K_a)
        self.assertEqual(item.text, "7033")
        for key in (pygame.K_1, pygame.K_0, pygame.K_3, pygame.K_3, pygame.K_9):
            item.handle_key(key)
        self.assertEqual(item.text, "1033")
        item = DigitField("", 4, "1034", rejected=True)
        item.handle_key(pygame.K_BACKSPACE)  # Correcting just the end works as well.
        item.handle_key(pygame.K_3)
        self.assertEqual(item.text, "1033")


class DialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def setUp(self):
        self.ui = HUD(Progress(), ui_scale=1.4, text_scale=1.2)
        self.fields = [DigitField("前", 2), DigitField("後", 2)]
        self.done = []
        self.ui.present("標題", "內容", [("確定", lambda: self.done.append(True))], fields=self.fields)

    def type(self, *keys):
        for key in keys:
            self.ui.key(key)

    def test_no_input_method_is_started_while_typing(self):
        self.assertTrue(self.ui.modal)
        self.assertFalse(self.ui.text_input_active)

    def test_enter_moves_on_from_a_finished_number_and_submits_the_last(self):
        self.type(pygame.K_1, pygame.K_2, pygame.K_RETURN)
        self.assertEqual((self.ui.dialog.focus, self.done), (1, []))
        self.type(pygame.K_3, pygame.K_4)
        self.ui.activate()  # The space bar goes the same way.
        self.assertEqual([item.text for item in self.fields], ["12", "34"])
        self.assertEqual(self.done, [True])

    def test_arrows_and_tab_go_through_fields_and_choices(self):
        dialog = self.ui.dialog
        places = []
        for _ in range(5):
            places.append((dialog.focus, dialog.index))
            self.type(pygame.K_DOWN)
        self.assertEqual(places, [(0, 0), (1, 0), (None, 0), (None, 1), (0, 1)])
        self.ui.key(pygame.K_TAB, pygame.KMOD_SHIFT)
        self.assertEqual(dialog.focus, 0)
        self.type(pygame.K_TAB, pygame.K_TAB)
        self.assertEqual((dialog.focus, dialog.index), (None, 0))
        self.type(pygame.K_5)  # A selected button does not take digits.
        self.assertEqual([item.text for item in self.fields], ["", ""])
        self.type(pygame.K_RETURN)
        self.assertEqual(self.done, [True])

    def test_mouse_selects_a_field_and_losing_focus_keeps_the_numbers(self):
        self.type(pygame.K_1)
        self.ui.draw(pygame.Surface((1200, 820)), "", None, pygame.Vector2(), "")
        rect, index = self.ui._dialog_field_hitboxes[1]
        self.ui.handle_mouse_down(self.ui.to_screen_rect(rect).center)
        self.assertEqual((self.ui.dialog.focus, index), (1, 1))
        self.type(pygame.K_7)
        self.ui.focus_lost()
        self.assertEqual([item.text for item in self.ui.dialog.fields], ["1", "7"])
        self.type(pygame.K_ESCAPE)
        self.assertIsNone(self.ui.dialog)

    def test_fields_errors_and_choices_do_not_overlap_in_any_window(self):
        for size in ((640, 480), (900, 640), (1680, 1148)):
            for error in ("", "這是一段會換行的錯誤說明，用來確認按鈕、欄位和文字之間不會互相蓋住。"):
                with self.subTest(size=size, error=bool(error)):
                    self.ui.present("標題", "第一行\n第二行", [("確定", None)], fields=self.fields, error=error)
                    self.ui.draw(pygame.Surface(size), "", None, pygame.Vector2(), "")
                    rows = [rect for rect, _ in self.ui._dialog_field_hitboxes + self.ui._dialog_option_hitboxes]
                    self.assertEqual(len(rows), 4)
                    self.assertTrue(all(a.bottom <= b.top for a, b in zip(rows, rows[1:])))
                    if error:
                        self.assertGreater(rows[2].top - rows[1].bottom, self.ui.type.line_height(16))

    def test_enter_also_confirms_ordinary_choices_and_speech(self):
        self.ui.present("標題", "內容", [("甲", lambda: self.done.append("甲")), ("乙", lambda: self.done.append("乙"))])
        self.type(pygame.K_s, pygame.K_RETURN)
        self.assertEqual(self.done, ["乙"])
        self.ui.present("老師", "下課", kind="speech")
        self.type(pygame.K_RETURN)
        self.assertFalse(self.ui.dialog.typing)
        self.type(pygame.K_KP_ENTER)
        self.assertIsNone(self.ui.dialog)


if __name__ == "__main__":
    unittest.main()
