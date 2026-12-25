"""Player-visible app operations, including retries and persistent information."""
from pathlib import Path
import os
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
from nthu_quest import inventory_art, phone_art
from nthu_quest.phone import Phone
from nthu_quest.profile import PROTAGONIST
from nthu_quest.progress import ITEMS, Progress
from nthu_quest.hud import HUD
from nthu_quest.course import CLASS_SCENE, GOOD_MAIL, LECTURE, MAIL_FIELDS, TEACHER, MailDraft


class PhoneTests(unittest.TestCase):
    def finish_class(self, progress):
        for index in range(len(LECTURE)):
            progress.acknowledge_class(CLASS_SCENE, index)

    def choose(self, phone, label):
        options = phone.view().options
        index = next(i for i, option in enumerate(options) if option.label == label)
        phone.indices[phone.path[-1]] = index
        phone.choose()

    def test_reading_is_optional_and_a_wrong_answer_is_marked_in_place(self):
        p = Progress(); phone = Phone(p)
        # Can enter the form directly from browser without reading any article first.
        phone.go("browser"); self.choose(phone, "英文免修線上申請表")
        self.assertNotIn("english", p.english.known)
        # A wrong exam stays on the page, with the reason beside the question.
        for answer in ("TOEIC", "800", "內容和成績單正本相符", "送出申請表"):
            self.choose(phone, answer)
        self.assertFalse(p.english.form_filed)
        self.assertEqual(phone.page, "form")
        self.assertEqual([row.question.id for row in phone.form.rows if row.problem], ["exam"])
        for answer in ("IELTS", "6.5", "送出申請表"):
            self.choose(phone, answer)
        self.assertTrue(p.english.form_filed)
        self.assertEqual(phone.view().options, [])
        self.assertEqual([state for _, state in phone.form.steps], ["done", "now", "later", "later"])

    def test_rest_skips_time_and_preserves_event_timestamps(self):
        p = Progress()
        phone = Phone(p)
        p.schedule_card_loss(15)
        phone.go("wait")
        self.choose(phone, "休息一小時")
        self.assertEqual(p.minutes, 600)
        self.assertEqual(p.notifications[-1].time, 555)
        self.choose(phone, "休息三小時")
        self.assertEqual(p.minutes, 780)

    def test_chat_history_and_notification_history_remain_available_after_waiting(self):
        p = Progress(); phone = Phone(p)
        phone.go("chat")
        contact_labels = [option.label for option in phone.view().options]
        self.assertEqual(contact_labels, ["禮齋 103 室友群", "直屬學長", "家人", "系上新生通知群"])
        self.choose(phone, "家人")
        self.assertNotIn("成績單", p.english.messages[0][1])
        self.choose(phone, "報平安：已安頓好，一切順利")
        self.assertEqual(phone.page, "chat_room")
        self.assertTrue(p.english.greeted)
        self.choose(phone, "請家人寄成績單正本")
        self.assertEqual(phone.page, "chat_room")
        self.choose(phone, "只說寄到清華大學")
        self.assertEqual(phone.page, "chat_room")
        self.assertEqual(p.english.family, "address")
        self.choose(phone, "傳送完整收件資料")
        self.assertEqual(phone.page, "chat_room")
        original_messages = p.english.messages[:]
        phone.back(); phone.back(); phone.go("wait")
        self.choose(phone, "休息一小時")
        self.assertEqual(phone.page, "wait")
        self.choose(phone, "休息一小時")
        self.assertEqual(phone.page, "wait")
        self.assertEqual(p.english.family, "arrived")
        self.assertEqual(p.english.messages[:len(original_messages)], original_messages)
        phone.back(); phone.go("notifications")
        self.choose(phone, "宿舍包裹到貨")
        self.assertTrue(p.notifications[-1].read)
        phone.back()
        self.assertIn("宿舍包裹到貨", [option.label for option in phone.view().options])

    def test_campus_chat_rooms_support_everyday_replies_and_dorm_lamp_reactions(self):
        p = Progress(); phone = Phone(p)
        phone.go("chat"); self.choose(phone, "禮齋 103 室友群")
        self.assertIn("日光燈", phone.view().body)
        self.choose(phone, "我已經搬進來了，謝謝！")
        self.assertEqual(phone.page, "chat_room")
        self.assertIn("宵夜", phone.view().body)
        # Roommate chat reacts when the dorm lamp breaks.
        p.repair.transition(p, "li-dorm-103", "li-dorm-1f")
        p.repair.transition(p, "li-dorm-1f", "li-dorm-103")
        self.assertIn("宿舍修繕系統", phone.view().body)
        phone.back()
        self.choose(phone, "直屬學長")
        self.choose(phone, "校內買文具和領現金要去哪裡比較方便？")
        self.assertEqual(phone.page, "chat_room")
        self.assertIn("水木書苑", phone.view().body)

    def test_tracking_changes_navigation_without_disabling_other_started_tasks(self):
        p = Progress(); phone = Phone(p)
        phone.go("tasks"); self.choose(phone, "申請英文免修")
        self.choose(phone, "設為導航目標")
        self.assertEqual(p.tracked, "english")
        p.activate("notebook"); p.pickup_notebook()
        self.assertTrue(p.notebook.has_notebook)
        self.assertEqual(p.tracked, "english")

    def test_focus_loss_cancels_a_pending_purchase_and_overlays_do_not_share_controls(self):
        p = Progress(); ui = HUD(p)
        p.activate("atm")
        ui.present("ATM", "確認提款", [("確認", p.withdraw)])
        ui.focus_lost()
        self.assertIsNone(ui.dialog)
        self.assertEqual((p.cash, p.bank), (0, 1000))
        ui.key(pygame.K_t)
        self.assertTrue(ui.phone.opened)
        self.assertFalse(ui.bag_open)
        ui.key(pygame.K_b)
        self.assertFalse(ui.phone.opened)
        self.assertTrue(ui.bag_open)
        ui.key(pygame.K_a)
        self.assertEqual(p.inventory.selected, "transit_card")
        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.modal)

    def test_phone_supports_enter_confirm_and_a_left_escape_back(self):
        p = Progress(); ui = HUD(p)
        ui.key(pygame.K_t)
        # Enter confirms the selected app (tasks at index 0).
        ui.key(pygame.K_RETURN)
        self.assertEqual(ui.phone.page, "tasks")
        ui.key(pygame.K_ESCAPE)
        self.assertEqual(ui.phone.page, "home")
        self.assertTrue(ui.phone.opened)

        ui.phone.go("browser")
        ui.phone.go("article", "english")
        # Esc, A, and Left all navigate back one page, and close the phone from home.
        ui.key(pygame.K_ESCAPE)
        self.assertTrue(ui.phone.opened)
        self.assertEqual(ui.phone.page, "browser")
        ui.key(pygame.K_LEFT)
        self.assertEqual(ui.phone.page, "home")
        self.assertTrue(ui.phone.opened)
        ui.key(pygame.K_a)
        self.assertFalse(ui.phone.opened)

    def test_email_and_application_are_unavailable_until_the_first_class_has_finished(self):
        p = Progress(); phone = Phone(p)
        phone.go("email")
        self.assertIn("旁聽", phone.view().body)
        self.assertFalse(phone.view().options)
        phone.go("enrollment")
        self.assertFalse(phone.view().options)
        self.assertFalse(p.enrollment.sent or p.enrollment.submitted)

    def test_full_phone_enrollment_requires_preview_reply_reading_and_final_confirmation(self):
        p = Progress(); phone = Phone(p)
        self.finish_class(p)
        # Reading the chinese course article is optional; player can compose directly.
        self.assertFalse(p.enrollment.course_known)
        phone.go("email"); self.choose(phone, "撰寫加簽 Email")
        for field, (label, choices) in MAIL_FIELDS.items():
            self.choose(phone, label)
            self.choose(phone, choices[0][1])
        self.choose(phone, "預覽並寄出")
        self.assertFalse(p.enrollment.sent)
        self.assertIn(TEACHER, phone.view().body)
        self.choose(phone, "確認寄出")
        self.assertEqual(len(p.enrollment.sent), 1)
        saved = p.enrollment.sent[0].draft
        p.advance(30)
        self.assertTrue(p.enrollment.consent)
        self.assertFalse(p.enrollment.consent_read)
        self.assertFalse(p.enrollment.confirmed)
        phone.go("email"); self.choose(phone, "教授回覆")
        self.choose(phone, "同意加簽中文課")
        self.assertTrue(p.enrollment.consent_read)
        self.choose(phone, "前往加簽系統")
        self.choose(phone, "選擇課程：中文")
        self.choose(phone, "填寫加簽理由")
        self.choose(phone, "希望加強閱讀理解與中文表達，願意配合課程作業。")
        self.choose(phone, "預覽正式申請")
        self.assertFalse(p.enrollment.submitted)
        self.choose(phone, "確認送出正式加簽")
        self.assertTrue(p.enrollment.submitted)
        self.assertFalse(p.enrollment.confirmed)
        p.advance(60)
        phone.go("enrollment")
        self.assertIn("中文", phone.view().body)
        self.assertFalse(p.enrollment.confirmed)
        self.choose(phone, "確認中文課已加入課表")
        self.assertTrue(p.enrollment.confirmed)
        self.assertEqual(p.enrollment.sent[0].draft, saved)
        self.assertEqual((p.cash, p.bank, p.transit), (0, 1000, 10))

    def test_incomplete_email_can_be_reopened_and_corrected_without_losing_the_original(self):
        p = Progress(); phone = Phone(p)
        self.finish_class(p)
        p.enrollment.course_known = True
        phone.go("compose")
        self.choose(phone, "收件人"); self.choose(phone, TEACHER)
        self.choose(phone, "預覽並寄出"); self.choose(phone, "確認寄出")
        original = p.enrollment.sent[0].draft
        p.advance(30)
        phone.go("mail_inbox"); self.choose(phone, "請補充加簽資料")
        self.choose(phone, "修改並重新寄送")
        self.assertEqual(phone.mail_draft.recipient, "teacher")
        for _, (label, choices) in MAIL_FIELDS.items():
            self.choose(phone, label); self.choose(phone, choices[0][1])
        self.choose(phone, "預覽並寄出"); self.choose(phone, "確認寄出")
        p.advance(30)
        self.assertTrue(p.enrollment.consent)
        self.assertEqual(len(p.enrollment.sent), 2)
        self.assertEqual(p.enrollment.sent[0].draft, original)

    def test_home_grid_shows_all_apps_and_opens_the_dock_without_scrolling(self):
        pygame.init()
        for size, scale in (((640, 480), 1.2), ((640, 480), 2.5), ((1200, 820), 1.0)):
            with self.subTest(size=size, scale=scale):
                ui = HUD(Progress(), text_scale=scale)
                screen = pygame.Surface(size)
                ui.key(pygame.K_t)
                ui.draw_phone(screen)
                boxes = ui._phone_option_hitboxes
                self.assertEqual(len(boxes), 11)
                self.assertEqual([i for _, i in boxes], list(range(len(ui.phone.view().options))))
                self.assertIsNone(ui._phone_overflow_badge)
                self.assertIsNone(ui._phone_list_scrollbar)
                for i, (rect, _) in enumerate(boxes):
                    self.assertTrue(phone_art.phone_rects(size)[1].contains(rect))
                    self.assertGreaterEqual(rect.h, 44)
                    self.assertFalse(any(rect.colliderect(other) for other, _ in boxes[:i]))
                self.assertTrue(ui.handle_mouse_down(boxes[8][0].center))
                self.assertEqual(ui.phone.page, "wait")
                ui.key(pygame.K_ESCAPE)
                ui.draw_phone(screen)
                ui.phone_wheel(-1)
                ui.key(pygame.K_RETURN)
                self.assertEqual(ui.phone.page, "guide")

    def test_phone_shell_leaves_the_display_clear_even_on_odd_window_sizes(self):
        for size in ((640, 480), (851, 555), (1200, 820)):
            with self.subTest(size=size):
                screen = pygame.Surface(size, pygame.SRCALPHA)
                case, display = phone_art.phone_rects(size)
                self.assertTrue(screen.get_rect().contains(case))
                phone_art.draw_case(screen, case)
                for x, y, dx, dy in (
                    (display.centerx, display.top, 0, -1),
                    (display.centerx, display.bottom - 1, 0, 1),
                    (display.left, display.centery, -1, 0),
                    (display.right - 1, display.centery, 1, 0),
                ):
                    self.assertEqual(screen.get_at((x, y)).a, 0)
                    self.assertEqual(screen.get_at((x + dx, y + dy)).a, 255)

    def test_contact_list_fits_above_footer_at_large_text_scale(self):
        pygame.init()
        ui = HUD(Progress(), text_scale=1.2)
        ui.key(pygame.K_t)
        ui.key(pygame.K_d)
        ui.key(pygame.K_RETURN)
        ui.draw_phone(pygame.Surface((640, 480)))
        self.assertEqual(ui.phone.page, "chat")
        cards = ui.modern_phone._option_hitboxes
        self.assertEqual(len(cards), 4)
        self.assertLessEqual(cards[-1][0].bottom, ui.modern_phone._inner_rect.bottom - 34)
        self.assertTrue(ui.handle_mouse_down(cards[-1][0].center))
        self.assertEqual(ui.phone.path[-1], ("chat_room", "campus_group"))

    def test_phone_option_window_uses_lookahead_and_hud_renders_overflow_indicators(self):
        pygame.init()
        p = Progress()
        self.finish_class(p)
        ui = HUD(p)
        phone = ui.phone
        phone.opened = True
        phone.go("compose")  # 8 options

        # With 5 visible slots out of 8, moving to index 3 (4th item) already scrolls to reveal index 5.
        self.assertEqual(phone.option_window(8, 5), 0)
        phone.indices[phone.path[-1]] = 3
        self.assertEqual(phone.option_window(8, 5), 0)
        phone.indices[phone.path[-1]] = 4
        self.assertEqual(phone.option_window(8, 5), 1)
        phone.indices[phone.path[-1]] = 7
        self.assertEqual(phone.option_window(8, 5), 3)
        # Moving back up reveals previous item early.
        phone.indices[phone.path[-1]] = 3
        self.assertEqual(phone.option_window(8, 5), 2)

        # Render across small and default windows and verify scrollbar + indicator badge appear when overflowing.
        for size in ((640, 480), (1200, 820)):
            screen = pygame.Surface(size)
            ui.draw_phone(screen)
            colors = {
                screen.get_at((x, y))[:3]
                for y in range(0, size[1], 2)
                for x in range(size[0] - 400 if size[0] > 400 else 0, size[0], 2)
            }
            self.assertIn(pygame.Color(phone_art.SCROLL_THUMB)[:3], colors)
            self.assertIn(pygame.Color(phone_art.SCROLL_HINT)[:3], colors)

        # Mouse wheel steps options when body does not overflow, and scrolls body when body overflows.
        phone.indices[phone.path[-1]] = 1
        ui.draw_phone(pygame.Surface((1200, 820)))
        self.assertEqual(ui._phone_body_max, 0)
        ui.phone_wheel(-1)
        self.assertEqual(phone.index, 2)
        phone.go("article", "card")
        ui.draw_phone(pygame.Surface((640, 480)))
        self.assertGreater(ui._phone_body_max, 0)
        before_scroll = phone.scroll
        ui.phone_wheel(-1)
        self.assertGreater(phone.scroll, before_scroll)

    def test_inventory_icons_and_controls_fit_at_large_text_scale(self):
        pygame.init()
        p = Progress()
        icons = set()
        for item in ITEMS:
            p.inventory.add(item)
            icon = inventory_art.icon(item, 64)
            self.assertGreater(icon.get_bounding_rect().width, 0)
            icons.add(pygame.image.tostring(icon, "RGBA"))
        self.assertEqual(len(icons), len(ITEMS))

        ui = HUD(p, text_scale=2.5)
        for size in ((640, 480), (857, 586), (1200, 820)):
            screen = pygame.Surface(size)
            for i in range(len(ITEMS)):
                p.inventory.index = i
                ui.draw_inventory(screen)
                self.assertGreaterEqual(ui._bag_rect.top, size[1] // 2)
                self.assertIn(i, [idx for _, idx in ui._bag_slot_hitboxes])
                controls = [ui._bag_close_btn, ui._bag_use_btn, ui._bag_overflow_badge,
                            ui._bag_scrollbar, ui._bag_left_peek, ui._bag_right_peek]
                controls.extend(rect for rect, _ in ui._bag_slot_hitboxes)
                controls = [rect for rect in controls if rect is not None]
                for idx, rect in enumerate(controls):
                    self.assertTrue(ui._bag_rect.contains(rect))
                    self.assertEqual(rect.collidelist(controls[:idx]), -1)

    def test_inventory_window_uses_lookahead_and_hud_renders_overflow_indicators(self):
        pygame.init()
        p = Progress()
        ui = HUD(p)
        ui.bag_open = True

        # Non-overflowing bag (3 items) renders without peeks, scrollbar, or overflow badge.
        screen = pygame.Surface((1200, 820))
        ui.draw_inventory(screen)
        self.assertIsNone(ui._bag_left_peek)
        self.assertIsNone(ui._bag_right_peek)
        self.assertIsNone(ui._bag_scrollbar)
        self.assertIsNone(ui._bag_overflow_badge)
        colors_small = {
            screen.get_at((x, y))[:3]
            for y in range(600, 820, 2)
            for x in range(0, 1200, 4)
        }
        self.assertNotIn(pygame.Color("#89ae97")[:3], colors_small)

        # Fill all 11 items so both 640x480 and 1200x820 overflow.
        for item in ITEMS:
            p.inventory.add(item)
        bag = p.inventory
        self.assertEqual(len(bag.items), len(ITEMS))

        # Lookahead sliding window matches phone behavior and handles wrap-around cleanly.
        bag.index = 0
        self.assertEqual(bag.window(7), 0)
        bag.index = 5
        self.assertEqual(bag.window(7), 0)
        bag.index = 6
        self.assertEqual(bag.window(7), 1)
        bag.index = 10
        self.assertEqual(bag.window(7), 4)
        bag.index = 5
        self.assertEqual(bag.window(7), 4)
        bag.index = 4
        self.assertEqual(bag.window(7), 3)
        bag.index = 0
        self.assertEqual(bag.window(7), 0)
        bag.move(-1)  # wraps to last item
        self.assertEqual(bag.index, 10)
        self.assertEqual(bag.window(7), 4)
        bag.move(1)  # wraps back to first item
        self.assertEqual(bag.index, 0)
        self.assertEqual(bag.window(7), 0)

        # Render across small and default windows and verify peeks, scrollbar, and badge.
        for size in ((640, 480), (1200, 820)):
            bag.index = 0
            bag.window(7)
            surf = pygame.Surface(size)
            ui.draw_inventory(surf)
            self.assertIsNone(ui._bag_left_peek)
            self.assertIsNotNone(ui._bag_right_peek)
            colors = {
                surf.get_at((x, y))[:3]
                for y in range(max(0, size[1] - 240), size[1], 2)
                for x in range(0, size[0], 4)
            }
            self.assertIn(pygame.Color("#89ae97")[:3], colors)
            self.assertIn(pygame.Color("#2b4f42")[:3], colors)

            # Middle item shows both left and right peeks.
            bag.index = 6
            ui.draw_inventory(surf)
            self.assertIsNotNone(ui._bag_left_peek)
            self.assertIsNotNone(ui._bag_right_peek)

            # Last item shows left peek only.
            bag.index = len(bag.items) - 1
            ui.draw_inventory(surf)
            self.assertIsNotNone(ui._bag_left_peek)
            self.assertIsNone(ui._bag_right_peek)

        # Mouse wheel and clicks step or select items when bag is open.
        # Stepping back to index 4 from the end shifts window to 3..9 so both peeks appear.
        bag.index = 4
        ui.draw_inventory(pygame.Surface((1200, 820)))
        self.assertIsNotNone(ui._bag_left_peek)
        self.assertIsNotNone(ui._bag_right_peek)
        ui.phone_wheel(-1)
        self.assertEqual(bag.index, 5)
        ui.phone_wheel(1)
        self.assertEqual(bag.index, 4)
        self.assertTrue(ui.handle_mouse_down(ui._bag_right_peek.center))
        self.assertEqual(bag.index, 5)
        self.assertTrue(ui.handle_mouse_down(ui._bag_left_peek.center))
        self.assertEqual(bag.index, 4)
        slot_rect, target_idx = ui._bag_slot_hitboxes[0]
        self.assertTrue(ui.handle_mouse_down(slot_rect.center))
        self.assertEqual(bag.index, target_idx)

        # Active dialog blocks click-through to inventory slots.
        ui.present("提示", "確認對話框")
        ui.handle_mouse_down(ui._bag_right_peek.center)
        self.assertEqual(bag.index, target_idx)

    def test_full_mouse_controls_for_hud_inventory_phone_and_dialogs(self):
        pygame.init()
        p = Progress()
        for item in ITEMS:
            p.inventory.add(item)
        used_items = []
        ui = HUD(p, on_use_item=used_items.append)
        surf = pygame.Surface((1200, 820))

        # 1. HUD bottom-right launcher buttons open inventory and phone by click.
        ui.draw(surf, "禮齋 103", None, pygame.Vector2(100, 100), None)
        self.assertIsNotNone(ui._hud_bag_btn)
        self.assertIsNotNone(ui._hud_phone_btn)
        self.assertTrue(ui.handle_mouse_down(ui._hud_bag_btn.center))
        self.assertTrue(ui.bag_open)
        self.assertFalse(ui.phone.opened)

        # 2. Inventory mouse controls: select, re-click / use button, peek/badge/scrollbar scroll, close button.
        p.inventory.index = 0
        ui.draw_inventory(surf)
        self.assertIsNotNone(ui._bag_use_btn)
        self.assertIsNotNone(ui._bag_close_btn)
        self.assertIsNotNone(ui._bag_scrollbar)
        self.assertIsNotNone(ui._bag_overflow_badge)

        # Clicking an unselected slot selects it without immediately using it.
        second_rect, second_idx = ui._bag_slot_hitboxes[1]
        self.assertTrue(ui.handle_mouse_down(second_rect.center))
        self.assertEqual(p.inventory.index, second_idx)
        self.assertEqual(used_items, [])

        # Clicking the already-selected slot presents/uses the item.
        self.assertTrue(ui.handle_mouse_down(second_rect.center))
        self.assertEqual(used_items, [p.inventory.items[second_idx]])

        # Clicking the explicit gold "出示 / 交付" button presents/uses the selected item.
        self.assertTrue(ui.handle_mouse_down(ui._bag_use_btn.center))
        self.assertEqual(len(used_items), 2)

        # Clicking the overflow badge scrolls right immediately when right items are hidden.
        ui.draw_inventory(surf)
        before_offset = p.inventory._window_offset
        self.assertTrue(ui.handle_mouse_down(ui._bag_overflow_badge.center))
        self.assertGreater(p.inventory._window_offset, before_offset)

        # Dragging the horizontal scrollbar scrubs to the far right end cleanly.
        ui.draw_inventory(surf)
        sb = ui._bag_scrollbar
        self.assertTrue(ui.handle_mouse_down((sb.right - 2, sb.centery)))
        self.assertEqual(p.inventory._window_offset, len(p.inventory.items) - ui._bag_visible_slots)
        ui.handle_mouse_motion((sb.left + 2, sb.centery))
        self.assertEqual(p.inventory._window_offset, 0)
        ui.handle_mouse_up(1)

        # Clicking "× 收起" closes the inventory tray.
        self.assertTrue(ui.handle_mouse_down(ui._bag_close_btn.center))
        self.assertFalse(ui.bag_open)

        # 3. Clicking the phone shortcut opens the home grid.
        ui.draw(surf, "禮齋 103", None, pygame.Vector2(100, 100), None)
        self.assertTrue(ui.handle_mouse_down(ui._hud_phone_btn.center))
        self.assertTrue(ui.phone.opened)
        self.assertEqual(ui.phone.page, "home")

        ui.draw_phone(surf)
        self.assertIsNotNone(ui._phone_back_btn)
        self.assertIsNotNone(ui._phone_close_btn)
        browser_rect = next(rect for rect, idx in ui._phone_option_hitboxes if idx == 4)
        self.assertTrue(ui.handle_mouse_down(browser_rect.center))
        self.assertEqual(ui.phone.page, "browser")

        # Long lists inside apps still have a peek, a scrollbar and a clickable badge.
        small = pygame.Surface((640, 480))
        ui.draw_phone(small)
        self.assertIsNotNone(ui._phone_overflow_badge)
        self.assertIsNotNone(ui._phone_list_scrollbar)
        self.assertIsNotNone(ui._phone_peek_rect)
        self.assertEqual(ui.phone.list_offsets.get(("browser", None), 0), 0)
        self.assertTrue(ui.handle_mouse_down(ui._phone_overflow_badge.center))
        self.assertGreater(ui.phone.list_offsets[("browser", None)], 0)

        # Dragging options scrollbar back to top restores offset 0.
        ui.draw_phone(small)
        lsb = ui._phone_list_scrollbar
        self.assertTrue(ui.handle_mouse_down((lsb.centerx, lsb.top + 1)))
        self.assertEqual(ui.phone.list_offsets[("browser", None)], 0)
        ui.handle_mouse_up(1)

        # Clicking top-left back arrow icon returns from "browser" to "home".
        ui.draw_phone(surf)
        self.assertIsNotNone(ui._phone_back_btn)
        self.assertTrue(ui.handle_mouse_down(ui._phone_back_btn.center))
        self.assertEqual(ui.phone.page, "home")

        # Scrollable article body supports clicking body cue & dragging body scrollbar.
        ui.phone.go("article", "card")
        ui.draw_phone(small)
        self.assertGreater(ui._phone_body_max, 0)
        self.assertIsNotNone(ui._phone_body_scrollbar)
        self.assertIsNotNone(ui._phone_body_cue_rect)
        self.assertTrue(ui.handle_mouse_down(ui._phone_body_cue_rect.center))
        self.assertGreater(ui.phone.scroll, 0)
        bsb = ui._phone_body_scrollbar
        self.assertTrue(ui.handle_mouse_down((bsb.centerx, bsb.bottom - 1)))
        self.assertEqual(ui.phone.scroll, ui._phone_body_max)
        ui.handle_mouse_up(1)

        # Right-click inside phone navigates back.
        self.assertTrue(ui.handle_mouse_down(ui._phone_rect.center, button=3))
        self.assertEqual(ui.phone.page, "home")

        # 4. Modern phone page ("chat") shares top-left back arrow icon & clickable top-right close pill.
        ui.phone.go("chat")
        ui.draw_phone(surf)
        self.assertIsNotNone(ui.modern_phone._back_btn)
        self.assertIsNotNone(ui.modern_phone._close_btn)
        self.assertTrue(ui.handle_mouse_down(ui.modern_phone._back_btn.center))
        self.assertEqual(ui.phone.page, "home")
        ui.phone.go("chat")
        ui.draw_phone(surf)
        self.assertTrue(ui.handle_mouse_down(ui.modern_phone._close_btn.center))
        self.assertFalse(ui.phone.opened)

        # Top-left back arrow on home page also closes phone cleanly.
        ui.phone.opened = True
        ui.phone.path = [("home", None)]
        ui.draw_phone(surf)
        self.assertTrue(ui.handle_mouse_down(ui._phone_back_btn.center))
        self.assertFalse(ui.phone.opened)

        # 5. Event dialogs & speech dialogs opened from inventory/phone can be completed with mouse clicks.
        confirmed = []
        ui.present("確認操作", "是否確認執行？", [("確認", lambda: (confirmed.append(True), ui.dismiss()))])
        ui.draw_dialog(surf)
        self.assertEqual(len(ui._dialog_option_hitboxes), 2)
        self.assertTrue(ui.handle_mouse_down(ui._dialog_option_hitboxes[0][0].center))
        self.assertEqual(confirmed, [True])
        self.assertIsNone(ui.dialog)

        advanced = []
        ui.present("對話", "測試對話內容", [("繼續", lambda: (advanced.append(True), ui.dismiss()))],
                   cancel_label="暫停", kind="speech", speaker="老師", portrait="teacher")
        ui.draw_speech_dialog(surf)
        self.assertTrue(ui.handle_mouse_down(ui._speech_box_rect.center))
        self.assertEqual(advanced, [])
        self.assertFalse(ui.dialog.typing)
        self.assertTrue(ui.handle_mouse_down(ui._speech_box_rect.center))
        self.assertEqual(advanced, [True])
        self.assertIsNone(ui.dialog)

    def test_protagonist_profile_is_propagated_across_forms_and_prominent_hud_displays(self):
        pygame.init()
        self.assertEqual(PROTAGONIST.name, "林程桓")
        self.assertEqual(PROTAGONIST.gender, "男性")
        self.assertEqual(PROTAGONIST.student_id, "191104029")
        self.assertEqual(PROTAGONIST.department_grade, "資工系一年級")
        self.assertEqual(PROTAGONIST.school_address, "300044 新竹市光復路二段101號")
        self.assertIn("禮齋一樓 103", PROTAGONIST.dorm_short)

        p = Progress()
        ui = HUD(p)

        # Opening notification, student card description, and ending life record carry protagonist info.
        self.assertIn("林程桓", p.notifications[0].body)
        self.assertIn("191104029", p.notifications[0].body)
        self.assertIn("300044 新竹市光復路二段101號", p.notifications[0].body)
        self.assertIn("林程桓", ITEMS["student_card"][1])
        self.assertIn("191104029", ITEMS["student_card"][1])
        self.assertIn("林程桓", p.life_record())

        # Enrollment Email draft, English form & family shipping address use real profile.
        mail_body = MailDraft(**GOOD_MAIL).render()
        self.assertIn("林程桓", mail_body)
        self.assertIn("191104029", mail_body)
        self.assertIn("資工系一年級", mail_body)

        p.english.request_original()
        p.english.send_address(p)
        sent_addr_msg = p.english.messages[-2][1]
        self.assertIn("林程桓", sent_addr_msg)
        self.assertIn("191104029", sent_addr_msg)
        self.assertIn("300044 新竹市光復路二段101號", sent_addr_msg)
        self.assertIn("禮齋一樓 103", sent_addr_msg)

        # Phone home & dedicated profile page, English form, card system, and dorm repair show real info.
        self.assertIn("林程桓", ui.phone.view().body)
        self.assertIn("191104029", ui.phone.view().body)
        ui.phone.go("profile")
        profile_body = ui.phone.view().body
        for expected in ("林程桓", "男性", "191104029", "資工系一年級", "300044 新竹市光復路二段101號", "禮齋一樓 103"):
            self.assertIn(expected, profile_body)
        ui.phone.back()
        for page in ("form", "repair_form"):
            p.repair.broken = True
            ui.phone.go(page)
            card = "\n".join(ui.phone.form.card)
            self.assertIn("林程桓", card)
            self.assertIn("191104029", card)
            ui.phone.back()
        p.card.lose(p)
        ui.phone.go("card_details")
        self.assertIn("林程桓", ui.phone.view().body)
        self.assertIn("191104029", ui.phone.view().body)
        ui.phone.back()
        ui.phone.go("repair_home")
        self.assertIn("林程桓", ui.phone.view().body)
        self.assertIn("300044 新竹市光復路二段101號", ui.phone.view().body)

        # Top-right HUD profile badge and P shortcut open/close the prominent Student Profile Card modal.
        for size in ((640, 480), (1200, 820)):
            surf = pygame.Surface(size)
            ui.phone.opened = False
            ui.draw(surf, "禮齋 103 室", None, pygame.Vector2(100, 100), None)
            self.assertIsNotNone(ui._hud_profile_btn)
            self.assertTrue(ui.handle_mouse_down(ui._hud_profile_btn.center))
            self.assertTrue(ui.profile_open)
            self.assertTrue(ui.modal)
            ui.draw(surf, "禮齋 103 室", None, pygame.Vector2(100, 100), None)
            self.assertIsNotNone(ui._profile_ok_btn)
            self.assertTrue(ui.handle_mouse_down(ui._profile_ok_btn.center))
            self.assertFalse(ui.profile_open)

        ui.key(pygame.K_p)
        self.assertTrue(ui.profile_open)
        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.profile_open)

    def test_phone_home_moves_by_row_and_returns_from_dock_to_original_column(self):
        ui = HUD(Progress())
        ui.key(pygame.K_t)
        for col, dock in enumerate((8, 9, 9, 10)):
            with self.subTest(col=col):
                ui.key(pygame.K_UP)
                self.assertEqual(ui.phone.index, col)
                ui.key(pygame.K_s)
                self.assertEqual(ui.phone.index, 4 + col)
                ui.key(pygame.K_DOWN)
                ui.key(pygame.K_s)
                self.assertEqual(ui.phone.index, dock)
                ui.key(pygame.K_w)
                self.assertEqual(ui.phone.index, 4 + col)
                ui.key(pygame.K_UP)
                self.assertEqual(ui.phone.index, col)
                ui.key(pygame.K_RIGHT)
        self.assertEqual(ui.phone.index, 3)

    def test_left_only_closes_phone_at_left_edge_of_each_row(self):
        for row, width in enumerate((4, 4, 3)):
            for left, right in ((pygame.K_a, pygame.K_d), (pygame.K_LEFT, pygame.K_RIGHT)):
                with self.subTest(row=row, left=left):
                    ui = HUD(Progress())
                    ui.key(pygame.K_t)
                    for _ in range(row):
                        ui.key(pygame.K_DOWN)
                    for _ in range(width):
                        ui.key(right)
                    self.assertEqual(ui.phone.index, row * 4 + width - 1)
                    for col in range(width - 2, -1, -1):
                        ui.key(left)
                        self.assertTrue(ui.phone.opened)
                        self.assertEqual(ui.phone.index, row * 4 + col)
                    ui.key(left)
                    self.assertFalse(ui.phone.opened)

    def test_left_in_app_goes_back_and_escape_closes_from_any_home_column(self):
        ui = HUD(Progress())
        ui.key(pygame.K_t)
        ui.key(pygame.K_d)
        ui.key(pygame.K_RETURN)
        self.assertEqual(ui.phone.page, "chat")
        ui.key(pygame.K_a)
        self.assertEqual(ui.phone.page, "home")
        self.assertEqual(ui.phone.index, 1)
        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.phone.opened)

    def test_guide_overlay_pagination_shortcut_and_phone_guide_page(self):
        pygame.init()
        p = Progress()
        ui = HUD(p)
        self.assertFalse(p.guide_seen)
        self.assertFalse(ui.guide_open)
        ui.key(pygame.K_h)
        self.assertTrue(ui.guide_open)
        self.assertTrue(ui.modal)
        self.assertEqual(ui.guide_page, 0)
        # Render both pages across small and default window sizes.
        for size in ((640, 480), (1200, 820)):
            ui.draw_guide(pygame.Surface(size))
        ui.activate()
        self.assertTrue(ui.guide_open)
        self.assertEqual(ui.guide_page, 1)
        for size in ((640, 480), (1200, 820)):
            ui.draw_guide(pygame.Surface(size))
        ui.key(pygame.K_a)
        self.assertEqual(ui.guide_page, 0)
        ui.key(pygame.K_d)
        self.assertEqual(ui.guide_page, 1)
        ui.activate()
        self.assertFalse(ui.guide_open)
        self.assertTrue(p.guide_seen)
        # Pressing H reopens and Esc closes cleanly.
        ui.key(pygame.K_h)
        self.assertTrue(ui.guide_open)
        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.guide_open)
        # Phone home also exposes the guide page.
        ui.phone.go("guide")
        self.assertEqual(ui.phone.view().title, "操作說明")
        self.assertIn("道具欄", ui.phone.view().body)

    def test_speech_dialog_is_distinct_from_event_dialog_and_advances_on_space(self):
        pygame.init()
        p = Progress()
        ui = HUD(p)
        advanced = []
        ui.present("中文課 1/4", "歡迎來到第一堂中文課。", [("繼續", lambda: advanced.append(True))],
                   cancel_label="暫停聽課", kind="speech", speaker="中文課老師", portrait="teacher",
                   progress_badge="1/4 · 第一堂課說明")
        self.assertEqual(ui.dialog.kind, "speech")
        self.assertEqual(ui.dialog.portrait, "teacher")
        # W/S never changes the speech choice. Space completes the line before advancing.
        ui.key(pygame.K_s)
        self.assertEqual(ui.dialog.index, 0)
        for size in ((640, 480), (1200, 820)):
            surf = pygame.Surface(size)
            ui.draw(surf, "劉炯朗館 125室", None, pygame.Vector2(100, 100), None)
            # Top RPG speech box uses the dark espresso fill (#361c0c).
            self.assertEqual(surf.get_at((size[0] // 2, 30))[:3], pygame.Color("#361c0c")[:3])
        ui.activate()
        self.assertFalse(ui.dialog.typing)
        self.assertEqual(advanced, [])
        ui.activate()
        self.assertEqual(advanced, [True])
        ui.key(pygame.K_ESCAPE)
        self.assertIsNone(ui.dialog)
        # Event dialogs keep the centered paper modal style.
        ui.present("圖書館感應閘門", "入館需要感應學生證。")
        self.assertEqual(ui.dialog.kind, "event")
        surf = pygame.Surface((1200, 820))
        ui.draw(surf, "學習資源中心 1F", None, pygame.Vector2(100, 100), None)
        self.assertEqual(surf.get_at((600, 410))[:3], pygame.Color("#f3f1e6")[:3])


if __name__ == "__main__":
    unittest.main()
