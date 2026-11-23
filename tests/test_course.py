"""Class attendance and enrollment must finish through explicit player actions."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
from nthu_quest.course import CLASS_SCENE, COURSE_ID, GOOD_MAIL, LECTURE, MailDraft
from nthu_quest.progress import Progress, Status


class CourseTests(unittest.TestCase):
    def finish_class(self, progress):
        for index in range(len(LECTURE)):
            self.assertTrue(progress.acknowledge_class(CLASS_SCENE, index))

    def approved_mail(self, progress):
        self.finish_class(progress)
        progress.enrollment.course_known = True
        progress.enrollment.send_mail(progress, MailDraft(**GOOD_MAIL))
        progress.advance(30)
        progress.enrollment.read_reply(0)

    def test_arrival_and_time_cannot_finish_class_or_unlock_notebook(self):
        p = Progress()
        p.first.update(None, None, interact=True)
        p.advance(2000)
        self.assertFalse(p.first.completed)
        self.assertNotIn("notebook", p.started)
        self.assertNotIn("enrollment", p.started)
        self.assertFalse(p.acknowledge_class("campus", 0))
        self.assertFalse(p.acknowledge_class("ee-1f", 0))
        self.assertFalse(p.acknowledge_class(CLASS_SCENE, 1))
        self.assertEqual(p.first.lesson_index, 0)

    def test_class_can_resume_and_only_full_attendance_adds_post_class_story_once(self):
        p = Progress(); p.track("english")
        self.assertTrue(p.acknowledge_class(CLASS_SCENE, 0))
        self.assertFalse(p.acknowledge_class(CLASS_SCENE, 0), "A stale dialog cannot skip the next section")
        self.assertFalse(p.acknowledge_class("campus", 1))
        self.assertEqual(p.first.lesson_index, 1)
        for index in range(1, len(LECTURE)):
            self.assertNotIn("notebook", p.started)
            p.acknowledge_class(CLASS_SCENE, index)
        self.assertTrue(p.first.completed)
        self.assertTrue({"notebook", "enrollment"} <= p.started)
        self.assertEqual(p.tracked, "english")
        notices = len(p.notifications)
        self.assertFalse(p.acknowledge_class(CLASS_SCENE, len(LECTURE)-1))
        self.assertEqual(len(p.notifications), notices)
        self.assertIn("抄筆記", p.notifications[-1].body)

    def test_mail_requires_attendance_contact_lookup_and_the_correct_recipient(self):
        p = Progress(); e = p.enrollment
        e.send_mail(p, MailDraft(**GOOD_MAIL))
        self.assertFalse(e.sent)
        self.finish_class(p)
        e.send_mail(p, MailDraft(**GOOD_MAIL))
        self.assertFalse(e.sent)
        e.course_known = True
        e.send_mail(p, replace(MailDraft(**GOOD_MAIL), recipient="office"))
        self.assertFalse(e.sent)
        e.send_mail(p, MailDraft(**GOOD_MAIL)); e.send_mail(p, MailDraft(**GOOD_MAIL))
        self.assertEqual(len(e.sent), 1)
        self.assertEqual(p.task("enrollment").status, Status.WAITING)

    def test_incomplete_mail_gets_a_specific_reply_and_can_be_corrected(self):
        p = Progress(); self.finish_class(p)
        e = p.enrollment; e.course_known = True
        draft = replace(MailDraft(**GOOD_MAIL), introduction="missing", course="unspecified", request="greeting")
        e.send_mail(p, draft)
        p.advance(24)
        self.assertFalse(e.replies)
        p.advance(1)
        self.assertFalse(e.consent)
        self.assertIn("自我介紹", e.replies[0].body)
        self.assertIn("課程資料", e.replies[0].body)
        self.assertIn("加簽請求", e.replies[0].body)
        e.send_mail(p, MailDraft(**GOOD_MAIL)); p.advance(30)
        self.assertTrue(e.consent)
        self.assertEqual(e.sent[0].draft, draft)
        self.assertEqual(len(e.sent), 2)
        self.assertEqual(len(e.replies), 2)
        self.assertFalse(e.confirmed)

    def test_teacher_consent_requires_reading_and_is_not_formal_enrollment(self):
        p = Progress(); self.finish_class(p)
        e = p.enrollment; e.course_known = True
        e.send_mail(p, MailDraft(**GOOD_MAIL)); p.advance(300)
        e.apply(p, COURSE_ID, "希望加強中文表達")
        self.assertFalse(e.submitted)
        e.read_reply(0)
        e.apply(p, "other", "希望加強中文表達")
        e.apply(p, COURSE_ID, "   ")
        self.assertFalse(e.submitted)
        self.assertFalse(e.confirmed)

    def test_application_requires_waiting_then_explicit_timetable_confirmation(self):
        p = Progress(); self.approved_mail(p)
        e = p.enrollment
        e.apply(p, COURSE_ID, "希望加強閱讀與寫作")
        due = e.review_at
        e.apply(p, COURSE_ID, "重複申請")
        self.assertEqual(e.review_at, due)
        e.confirm_timetable(p)
        self.assertFalse(e.confirmed)
        p.advance(54)
        self.assertFalse(e.approved)
        p.advance(1)
        self.assertTrue(e.approved)
        self.assertFalse(e.confirmed)
        self.assertEqual(p.task("enrollment").status, Status.ACTIVE)
        e.confirm_timetable(p)
        self.assertEqual(p.task("enrollment").status, Status.COMPLETE)
        notices = len(p.notifications)
        e.confirm_timetable(p); p.advance(200)
        self.assertEqual(len(p.notifications), notices)
        self.assertEqual((p.cash, p.bank, p.transit), (0, 1000, 10))

    def test_waiting_allows_other_tasks_and_reset_clears_all_course_records(self):
        p = Progress(); self.finish_class(p)
        e = p.enrollment; e.course_known = True
        e.send_mail(p, MailDraft(**GOOD_MAIL))
        p.track("notebook"); p.pickup_notebook(); p.buy_notebook(); p.withdraw(); p.buy_notebook()
        self.assertTrue(p.notebook.completed)
        p.advance(60)
        self.assertTrue(e.consent)
        self.assertEqual(p.tracked, "notebook")
        p.reset()
        self.assertFalse(p.first.completed)
        self.assertEqual(p.first.lesson_index, 0)
        self.assertFalse(p.enrollment.sent or p.enrollment.replies)
        self.assertFalse(p.enrollment.course_known)
        self.assertEqual(p.started, {"campus", "english"})


if __name__ == "__main__":
    unittest.main()
