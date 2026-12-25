"""Regression tests for first-time player UX improvements across loading, DPI, phone, and AI."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from nthu_quest.game import draw_loading_screen, enable_windows_dpi_awareness, initial_window_size
from nthu_quest.hud import HUD
from nthu_quest.llm import ROOM_PERSONAS
from nthu_quest.progress import Progress
from nthu_quest.settings import (
    DEFAULT_PLAYER_SCALE,
    DEFAULT_TEXT_SCALE,
    DEFAULT_UI_SCALE,
    MAX_PLAYER_SCALE,
    MAX_TEXT_SCALE,
    MAX_UI_SCALE,
    MIN_PLAYER_SCALE,
    MIN_TEXT_SCALE,
    MIN_UI_SCALE,
    load_player_scale,
    load_text_scale,
    load_ui_scale,
)
from nthu_quest.text_input import reset_ime_rect_cache, set_ime_input_rect, set_ime_scale
from nthu_quest.user_settings import UserSettings


class LoadingScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.font = pygame.font.Font(None, 22)
        cls.small_font = pygame.font.Font(None, 16)

    def test_loading_screen_renders_progress_bar_and_advances_fill(self):
        surf_start = pygame.Surface((900, 600))
        surf_mid = pygame.Surface((900, 600))
        surf_full = pygame.Surface((900, 600))

        draw_loading_screen(surf_start, self.font, self.small_font, "正在載入校園地圖", 0.0, detail="步驟 0", step_index=0)
        draw_loading_screen(surf_mid, self.font, self.small_font, "正在載入室內場景", 0.5, detail="步驟 5", step_index=1)
        draw_loading_screen(surf_full, self.font, self.small_font, "載入完成", 1.0, detail="準備完成", step_index=2)

        gold = pygame.Color("#f2cc77")[:3]
        def count_gold_on_bar(surface):
            # Progress bar is near vertical center + 18..34
            cy = surface.get_height() // 2 + 26
            return sum(surface.get_at((x, cy))[:3] == gold for x in range(200, 700, 2))

        self.assertEqual(count_gold_on_bar(surf_start), 0)
        self.assertGreater(count_gold_on_bar(surf_mid), 0)
        self.assertGreater(count_gold_on_bar(surf_full), count_gold_on_bar(surf_mid))

    def test_enable_windows_dpi_awareness_is_safe(self):
        result = enable_windows_dpi_awareness()
        self.assertIsInstance(result, bool)


class ChatScrollTests(unittest.TestCase):
    def online_hud(self, progress):
        settings = UserSettings(openai_api_key="sk-test")
        settings.begin_llm_check()
        settings.finish_llm_check(None)
        return HUD(progress, user_settings=settings)

    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_chat_auto_scrolls_to_bottom_on_quick_reply_and_reentry(self):
        p = Progress()
        ui = self.online_hud(p)
        surf = pygame.Surface((1200, 820))
        ui.phone.opened = True
        ui.phone.go("chat")
        ui.phone.go("chat_room", "family")
        ui.draw_phone(surf)

        # Trigger quick replies until messages overflow stream height
        def pick(label):
            opts = ui.phone.view().options
            ui.phone.indices[ui.phone.path[-1]] = next(i for i, o in enumerate(opts) if o.label == label)
            ui.phone.choose()

        pick("請家人寄成績單正本")
        ui.draw_phone(surf)
        pick("傳送完整收件資料")
        ui.draw_phone(surf)

        self.assertGreater(ui.modern_phone._chat_max_scroll, 0)
        self.assertEqual(ui.modern_phone.chat_scroll_px, ui.modern_phone._chat_max_scroll)

        # Scroll up, leave chat room, and re-enter -> pinned back to latest message
        ui.modern_phone.chat_scroll_px = 0
        ui.phone.back()
        ui.begin_frame(0.016)
        ui.phone.go("chat_room", "family")
        ui.draw_phone(surf)
        self.assertEqual(ui.modern_phone.chat_scroll_px, ui.modern_phone._chat_max_scroll)

    def test_chat_ws_navigation_matches_top_to_bottom_visual_order(self):
        p = Progress()
        ui = self.online_hud(p)
        ui.phone.opened = True
        ui.phone.go("chat")
        ui.phone.go("chat_room", "roommates")
        opts = ui.phone.view().options
        # Bottom input bar is last and initially focused
        self.assertEqual(opts[-1].label, "自由輸入訊息")
        self.assertEqual(ui.phone.index, len(opts) - 1)
        # Pressing W moves UP from input bar to the quick reply right above it
        ui.key(pygame.K_w)
        self.assertEqual(ui.phone.index, len(opts) - 2)
        ui.key(pygame.K_w)
        self.assertEqual(ui.phone.index, 0)
        # Pressing S moves DOWN back toward the input bar
        ui.key(pygame.K_s)
        ui.key(pygame.K_s)
        self.assertEqual(ui.phone.index, len(opts) - 1)

    def test_llm_prompts_are_grounded_in_real_navigation_and_delivery_timing(self):
        self.assertIn("沒有", ROOM_PERSONAS["senior"]["prompt"])
        self.assertIn("M", ROOM_PERSONAS["senior"]["prompt"])
        self.assertIn("一兩個小時", ROOM_PERSONAS["family"]["prompt"])
        self.assertIn("3~5", ROOM_PERSONAS["family"]["prompt"])

    def test_modern_email_home_displays_prerequisite_before_attending_class(self):
        p = Progress()
        ui = self.online_hud(p)
        ui.phone.opened = True
        ui.phone.go("email")
        captured = []
        orig_paragraph = ui.type.paragraph

        def spy_paragraph(screen, text, rect, *args, **kwargs):
            captured.append(text)
            return orig_paragraph(screen, text, rect, *args, **kwargs)

        ui.type.paragraph = spy_paragraph
        ui.draw_phone(pygame.Surface((1200, 820)))
        self.assertTrue(any("旁聽" in txt and "劉炯朗館 125" in txt for txt in captured))

    def test_card_preview_updates_after_submission_on_back(self):
        p = Progress()
        p.card.lose(p)
        ui = HUD(p)
        phone = ui.phone
        phone.go("card_report")
        phone.card_reason = True
        phone.card_details = True
        phone.card_immediate = True
        phone.go("card_preview")
        self.assertEqual(phone.view().subtitle, "尚未送出")
        phone.choose()  # 確認掛失並停用原卡 -> goes to result
        self.assertTrue(p.card.reported)
        phone.back()  # back to card_preview
        view = phone.view()
        self.assertNotIn("尚未送出", view.subtitle)
        self.assertEqual(view.options, [])

    def test_phone_home_button_and_bottom_bar_return_directly_to_home(self):
        p = Progress()
        p.card.lose(p)
        ui = HUD(p)
        surf = pygame.Surface((1200, 820))
        ui.phone.opened = True
        for page in ("browser", "card_system", "card_details", "card_report"):
            ui.phone.go(page)
        self.assertEqual(len(ui.phone.path), 5)
        ui.draw_phone(surf)
        self.assertIsNotNone(ui._phone_home_btn)
        self.assertIsNotNone(ui._phone_home_bar)
        self.assertTrue(ui.handle_mouse_down(ui._phone_home_btn.center))
        self.assertEqual(ui.phone.page, "home")
        self.assertEqual(len(ui.phone.path), 1)

        # Bottom home bar also works from modern pages
        ui.phone.go("chat")
        ui.phone.go("chat_room", "roommates")
        ui.draw_phone(surf)
        self.assertIsNotNone(ui.modern_phone._home_bar)
        self.assertTrue(ui.handle_mouse_down(ui.modern_phone._home_bar.center))
        self.assertEqual(ui.phone.page, "home")

    def test_wait_page_updates_inline_with_3h_option_and_new_notification_summary(self):
        p = Progress()
        p.english.request_original()
        p.english.send_address(p)
        ui = HUD(p)
        ui.phone.opened = True
        ui.phone.go("wait")
        labels = [o.label for o in ui.phone.view().options]
        self.assertIn("休息一小時", labels)
        self.assertIn("休息三小時", labels)
        idx_3h = labels.index("休息三小時")
        ui.phone.indices[ui.phone.path[-1]] = idx_3h
        ui.phone.choose()
        # Stays right on wait page and summarizes newly arrived notifications
        self.assertEqual(ui.phone.page, "wait")
        self.assertIn("宿舍包裹到貨", ui.phone.view().body)
        self.assertTrue(any(o.label.startswith("查看未讀通知") for o in ui.phone.view().options))

    def test_notifications_show_badges_task_titles_mark_all_read_and_reset_cursor(self):
        p = Progress()
        p.activate("atm")
        self.assertTrue(p.notifications[-1].title.startswith("新增任務："))
        self.assertIn("ATM", p.notifications[-1].title)

        ui = HUD(p)
        ui.phone.opened = True
        home_opts = ui.phone.view().options
        notif_opt = next(o for o in home_opts if o.label == "通知")
        self.assertEqual(notif_opt.badge, 2)

        ui.phone.go("notifications")
        # Move cursor down, leave, add a new notification, and re-enter -> cursor resets to top
        ui.phone.move(2)
        self.assertEqual(ui.phone.index, 2)
        ui.phone.back()
        p.notify("測試新通知", "內容")
        ui.phone.go("notifications")
        self.assertEqual(ui.phone.index, 0)
        opts = ui.phone.view().options
        self.assertTrue(opts[0].label.startswith("全部標為已讀"))
        self.assertTrue(opts[1].unread)

        # Render phone to verify red badges draw cleanly
        surf = pygame.Surface((1200, 820))
        ui.draw_phone(surf)
        # Clicking "全部標為已讀" clears every unread flag
        ui.phone.choose()
        self.assertTrue(all(n.read for n in p.notifications))
        self.assertFalse(any(o.label.startswith("全部標為已讀") for o in ui.phone.view().options))


class TypographyWrapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_wrap_keeps_english_words_numbers_and_closing_punctuation_intact(self):
        ui = HUD(Progress())
        t = ui.type
        for width in range(140, 320, 15):
            lines_mail = t.wrap("先旁聽第一堂中文課，了解加簽程序，再寄 Email 向授課教師提出申請。", width, 16)
            self.assertTrue(any("Email" in ln for ln in lines_mail), f"Email split at width={width}: {lines_mail}")
            self.assertFalse(any(ln.startswith("。") for ln in lines_mail), f"Orphan period at width={width}: {lines_mail}")

            lines_id = t.wrap("林程桓（男性），資工系一年級，學號 191104029", width, 16)
            self.assertTrue(any("191104029" in ln for ln in lines_id), f"Student ID split at width={width}: {lines_id}")

            lines_addr = t.wrap("地址：300044 新竹市光復路二段101號 國立清華大學", width, 14)
            self.assertTrue(any("101" in ln for ln in lines_addr), f"Address number split at width={width}: {lines_addr}")

    def test_settings_delete_api_key_requires_two_step_confirmation(self):
        settings = UserSettings(openai_api_key="sk-keep-me-safe")
        ui = HUD(Progress(), user_settings=settings)
        ui.key(pygame.K_o)
        ui.key(pygame.K_s)
        ui.key(pygame.K_s)  # move to api_key row
        # First Delete only warns and preserves key
        ui.key(pygame.K_DELETE)
        self.assertEqual(settings.openai_api_key, "sk-keep-me-safe")
        self.assertIn("再按一次", ui.settings_modal.status_message)
        # Moving away cancels pending confirmation
        ui.key(pygame.K_s)
        ui.key(pygame.K_w)
        ui.key(pygame.K_DELETE)
        self.assertEqual(settings.openai_api_key, "sk-keep-me-safe")
        # Second consecutive Delete clears the key
        ui.key(pygame.K_DELETE)
        self.assertEqual(settings.openai_api_key, "")


class UIScaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_load_ui_scale_defaults_bounds_bom_and_validation(self):
        # Project map-settings.json provides a valid ui_scale
        configured = load_ui_scale()
        self.assertGreaterEqual(configured, MIN_UI_SCALE)
        self.assertLessEqual(configured, MAX_UI_SCALE)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "map-settings.json"
            # Legacy file without ui_scale falls back to DEFAULT_UI_SCALE
            path.write_text(json.dumps({"follow_zoom": 1.35}), encoding="utf-8")
            self.assertEqual(load_ui_scale(path), DEFAULT_UI_SCALE)

            # UTF-8 BOM + valid boundary values
            for val in (0.5, 1, 1.4, 3.0):
                path.write_text("\ufeff" + json.dumps({"ui_scale": val}), encoding="utf-8")
                self.assertAlmostEqual(load_ui_scale(path), float(val))

            # Invalid values raise ValueError
            for bad in (0, -1, 0.2, 5.0, True, "1.4", None, []):
                path.write_text(json.dumps({"ui_scale": bad}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_ui_scale(path)

    def test_hud_ui_scale_maps_mouse_clicks_clamps_small_windows_and_scales_ime(self):
        p = Progress()
        ui = HUD(p, ui_scale=1.5)
        surf = pygame.Surface((1800, 1230))
        ui.draw(surf, "禮齋 103", None, pygame.Vector2(100, 100), None)
        self.assertAlmostEqual(ui._active_ui_scale, 1.5)
        self.assertIsNotNone(ui._hud_phone_btn)

        # Clicking the scaled screen coordinates of the phone button opens the phone
        btn_screen = ui.to_screen_rect(ui._hud_phone_btn)
        self.assertNotEqual(btn_screen.center, ui._hud_phone_btn.center)
        self.assertTrue(ui.handle_mouse_down(btn_screen.center, 1))
        self.assertTrue(ui.phone.opened)

        # Draw with phone open and click the scaled close pill button
        ui.draw(surf, "禮齋 103", None, pygame.Vector2(100, 100), None)
        close_screen = ui.to_screen_rect(ui._phone_close_btn)
        self.assertTrue(ui.handle_mouse_down(close_screen.center, 1))
        self.assertFalse(ui.phone.opened)

        # Small windows clamp effective_ui_scale so logical HUD stays at least 640x480
        ui.set_ui_scale(2.0)
        self.assertAlmostEqual(ui.effective_ui_scale((800, 600)), 1.25)
        self.assertAlmostEqual(ui.effective_ui_scale((640, 480)), 1.0)

        # Initial window sizing scales with ui_scale while fitting inside work area
        scaled_win = initial_window_size(work_area=(2048, 1210), ui_scale=1.4)
        self.assertEqual(scaled_win, (1680, 1130))

        # IME candidate anchor scales by active UI scale
        set_ime_scale(1.5)
        reset_ime_rect_cache()
        with patch.object(pygame.key, "set_text_input_rect") as mock_ime:
            set_ime_input_rect(pygame.Rect(100, 200, 40, 20))
            mock_ime.assert_called_once_with(pygame.Rect(150, 300, 60, 36))
        set_ime_scale(1.0)
        reset_ime_rect_cache()

        # Scaled loading screen renders cleanly without errors
        font = pygame.font.Font(None, 31)
        small = pygame.font.Font(None, 22)
        draw_loading_screen(surf, font, small, "正在載入校園地圖", 0.5, detail="測試", step_index=1, ui_scale=1.4)

    def test_text_scale_and_player_scale_settings_and_rendering(self):
        from nthu_quest.campus_renderer import CampusRenderer
        from nthu_quest.interior import IndoorRenderer, InteriorMap
        from nthu_quest.map_manager import CampusMap
        from nthu_quest.player_art import PlayerArt

        configured_text = load_text_scale()
        configured_player = load_player_scale()
        self.assertGreaterEqual(configured_text, MIN_TEXT_SCALE)
        self.assertLessEqual(configured_text, MAX_TEXT_SCALE)
        self.assertGreaterEqual(configured_player, MIN_PLAYER_SCALE)
        self.assertLessEqual(configured_player, MAX_PLAYER_SCALE)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "map-settings.json"
            path.write_text(json.dumps({"follow_zoom": 6.0}), encoding="utf-8")
            self.assertEqual(load_text_scale(path), DEFAULT_TEXT_SCALE)
            self.assertEqual(load_player_scale(path), DEFAULT_PLAYER_SCALE)

            for val in (0.5, 1.0, 1.5, 2.5):
                path.write_text("\ufeff" + json.dumps({"text_scale": val, "player_scale": val}), encoding="utf-8")
                self.assertAlmostEqual(load_text_scale(path), float(val))
                self.assertAlmostEqual(load_player_scale(path), float(val))

            for bad in (0, -1, 0.2, 5.0, True, "1.2", None):
                path.write_text(json.dumps({"text_scale": bad}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_text_scale(path)
                path.write_text(json.dumps({"player_scale": bad}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_player_scale(path)

        # HUD Type scales rendered text dimensions according to text_scale
        p = Progress()
        ui_normal = HUD(p, text_scale=1.0)
        ui_large = HUD(p, text_scale=1.5)
        img_normal = ui_normal.type.image("清大冒險島", 18)
        img_large = ui_large.type.image("清大冒險島", 18)
        self.assertGreater(img_large.get_height(), img_normal.get_height())
        surf = pygame.Surface((1200, 820))
        ui_large.draw(surf, "校園", None, pygame.Vector2(100, 100), "空白鍵：互動")
        ui_large.phone.opened = True
        ui_large.draw(surf, "校園", None, pygame.Vector2(100, 100), None)

        # CampusRenderer scales player sprite visually by player_scale
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "tiny.svg"
            svg_path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'viewBox="0 0 400 400"><g inkscape:label="terrain">'
                '<rect x="0" y="0" width="400" height="400"/></g></svg>',
                encoding="utf-8",
            )
            cmap = CampusMap(svg_path)
            r1 = CampusRenderer(cmap, player_scale=1.0)
            r2 = CampusRenderer(cmap, player_scale=2.0)
            sprite = PlayerArt().render()
            self.assertEqual(r1._scale_actor(sprite).get_size(), sprite.get_size())
            self.assertEqual(r2._scale_actor(sprite).get_size(), (sprite.get_width() * 2, sprite.get_height() * 2))

            # IndoorRenderer stores text_scale and player_scale cleanly
            indoor_svg = Path(tmp) / "room.svg"
            indoor_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'viewBox="0 0 400 400">'
                '<g inkscape:label="地板"><rect x="40" y="40" width="320" height="320" fill="#eee"/></g>'
                '<g inkscape:label="牆面"/><g inkscape:label="裝飾"/>'
                '<g inkscape:label="文字"><text x="200" y="200" font-size="10">教室</text></g>'
                '<g inkscape:label="互動點"/></svg>',
                encoding="utf-8",
            )
            imap = InteriorMap(indoor_svg)
            ir = IndoorRenderer(imap, text_scale=1.5, player_scale=1.8)
            self.assertAlmostEqual(ir.text_scale, 1.5)
            self.assertAlmostEqual(ir.player_scale, 1.8)


if __name__ == "__main__":
    unittest.main()
