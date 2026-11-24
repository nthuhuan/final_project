"""Player-visible app operations, including retries and persistent information."""
from pathlib import Path
import os
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
from nthu_quest.phone import Phone
from nthu_quest.progress import Progress
from nthu_quest.hud import HUD
from nthu_quest.course import CLASS_SCENE, LECTURE, MAIL_FIELDS, TEACHER


class PhoneTests(unittest.TestCase):
    def finish_class(self, progress):
        for index in range(len(LECTURE)):
            progress.acknowledge_class(CLASS_SCENE, index)

    def choose(self, phone, label):
        options = phone.view().options
        index = next(i for i, option in enumerate(options) if option.label == label)
        phone.indices[phone.path[-1]] = index
        phone.choose()

    def test_reading_is_optional_and_wrong_submission_offers_guide_link(self):
        p = Progress(); phone = Phone(p)
        # Can enter the form directly from browser without reading any article first.
        phone.go("browser"); self.choose(phone, "英文免修線上申請表")
        self.assertNotIn("english", p.english.known)
        # Wrong exam fails and offers a shortcut to the relevant guide article.
        self.choose(phone, "選擇 TOEIC 800"); self.choose(phone, "確認送出申請表")
        self.assertFalse(p.english.form_filed)
        self.assertIn("查看相關辦理說明", [o.label for o in phone.view().options])
        self.choose(phone, "查看相關辦理說明")
        self.assertEqual(phone.page, "article")
        self.assertIn("english", p.english.known)
        phone.back(); phone.back()
        self.choose(phone, "選擇 IELTS 6.5"); self.choose(phone, "確認送出申請表")
        self.assertTrue(p.english.form_filed)
        self.assertNotIn("查看相關辦理說明", [o.label for o in phone.view().options])

    def test_chat_history_and_notification_history_remain_available_after_waiting(self):
        p = Progress(); phone = Phone(p)
        phone.go("chat")
        contact_labels = [option.label for option in phone.view().options]
        self.assertEqual(contact_labels, ["禮齋 103 室友群", "直屬學長", "家人", "系上新生通知群"])
        self.choose(phone, "家人")
        self.assertNotIn("成績單", p.english.messages[0][1])
        self.choose(phone, "報平安：已安頓好，一切順利"); phone.back()
        self.assertTrue(p.english.greeted)
        self.choose(phone, "請家人寄成績單正本"); phone.back()
        self.choose(phone, "只說寄到清華大學"); phone.back()
        self.assertEqual(p.english.family, "address")
        self.choose(phone, "傳送完整收件資料"); phone.back()
        original_messages = p.english.messages[:]
        phone.back(); phone.back(); phone.go("wait")
        self.choose(phone, "休息一小時"); phone.back()
        self.choose(phone, "休息一小時"); phone.back()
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
        self.choose(phone, "我已經搬進來了，謝謝！"); phone.back()
        self.assertIn("宵夜", phone.view().body)
        # Roommate chat reacts when the dorm lamp breaks.
        p.repair.transition(p, "li-dorm-103", "li-dorm-1f")
        p.repair.transition(p, "li-dorm-1f", "li-dorm-103")
        self.assertIn("宿舍修繕系統", phone.view().body)
        phone.back()
        self.choose(phone, "直屬學長")
        self.choose(phone, "校內買文具和領現金要去哪裡比較方便？"); phone.back()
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

    def test_phone_back_uses_a_instead_of_escape(self):
        p = Progress(); ui = HUD(p)
        ui.key(pygame.K_t)
        ui.phone.go("browser")
        ui.phone.go("article", "english")
        # Escape no longer navigates back or closes the phone.
        ui.key(pygame.K_ESCAPE)
        self.assertTrue(ui.phone.opened)
        self.assertEqual(ui.phone.page, "article")
        # A returns to the parent menu, and closes the phone from home.
        ui.key(pygame.K_a)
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
            self.assertIn(pygame.Color("#7a9782")[:3], colors)
            self.assertIn(pygame.Color("#dfe8d8")[:3], colors)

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

    def test_phone_selection_clamps_at_top_and_bottom_without_wrapping(self):
        p = Progress()
        ui = HUD(p)
        ui.key(pygame.K_t)
        total = len(ui.phone.view().options)
        self.assertEqual(ui.phone.index, 0)
        # Pressing W / Up at the top stays at index 0.
        ui.key(pygame.K_w)
        ui.key(pygame.K_UP)
        self.assertEqual(ui.phone.index, 0)
        # Moving down past the end stays at the last option.
        for _ in range(total + 5):
            ui.key(pygame.K_s)
        self.assertEqual(ui.phone.index, total - 1)
        ui.key(pygame.K_DOWN)
        self.assertEqual(ui.phone.index, total - 1)
        # Moving back up past the top stops at 0 again.
        for _ in range(total + 5):
            ui.key(pygame.K_UP)
        self.assertEqual(ui.phone.index, 0)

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
        # W/S does not shift selection away from advancing speech; Space always advances.
        ui.key(pygame.K_s)
        self.assertEqual(ui.dialog.index, 0)
        for size in ((640, 480), (1200, 820)):
            surf = pygame.Surface(size)
            ui.draw(surf, "劉炯朗館 125室", None, pygame.Vector2(100, 100), None)
            # Top RPG speech box uses the dark espresso fill (#361c0c).
            self.assertEqual(surf.get_at((size[0] // 2, 30))[:3], pygame.Color("#361c0c")[:3])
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
