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

    def test_reading_and_submitting_are_explicit_actions_with_correctable_form_fields(self):
        p = Progress(); phone = Phone(p)
        phone.go("browser"); self.choose(phone, "英文免修申請")
        self.assertNotIn("english", p.english.known)
        self.choose(phone, "填寫免修申請表")
        self.choose(phone, "選擇 IELTS 6.5"); self.choose(phone, "確認送出申請表")
        self.assertFalse(p.english.form_filed)
        phone.back(); phone.back()
        self.choose(phone, "記下辦理資訊"); phone.back()
        self.choose(phone, "填寫免修申請表")
        self.choose(phone, "選擇 TOEIC 800"); self.choose(phone, "確認送出申請表")
        self.assertFalse(p.english.form_filed)
        phone.back()
        self.choose(phone, "選擇 IELTS 6.5"); self.choose(phone, "確認送出申請表")
        self.assertTrue(p.english.form_filed)

    def test_chat_history_and_notification_history_remain_available_after_waiting(self):
        p = Progress(); phone = Phone(p)
        phone.go("chat")
        self.choose(phone, "請家人寄成績單正本"); phone.back()
        self.choose(phone, "只說寄到清華大學"); phone.back()
        self.assertEqual(p.english.family, "address")
        self.choose(phone, "傳送完整收件資料"); phone.back()
        original_messages = p.english.messages[:]
        phone.back(); phone.go("wait")
        self.choose(phone, "休息一小時"); phone.back()
        self.choose(phone, "休息一小時"); phone.back()
        self.assertEqual(p.english.family, "arrived")
        self.assertEqual(p.english.messages[:len(original_messages)], original_messages)
        phone.back(); phone.go("notifications")
        self.choose(phone, "宿舍包裹到貨")
        self.assertTrue(p.notifications[-1].read)
        phone.back()
        self.assertIn("宿舍包裹到貨", [option.label for option in phone.view().options])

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
        phone.go("article", "chinese")
        self.assertFalse(p.enrollment.course_known)
        self.choose(phone, "記下辦理資訊"); phone.back()
        self.assertTrue(p.enrollment.course_known)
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


if __name__ == "__main__":
    unittest.main()
