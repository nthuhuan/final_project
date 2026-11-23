"""Loss at different stages, shared cash, business days and safe resumption."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
from nthu_quest.progress import Progress, Status


class StudentCardTests(unittest.TestCase):
    def report(self, p):
        p.card.known = True
        return p.card.report(p, reason=True, details=True, refund="none", immediate=True)

    def replace(self, p):
        self.report(p)
        p.card.pay(p)
        p.withdraw()
        p.card.pay(p)
        p.advance(p.card.ready_at-p.minutes)
        p.card.collect(p)

    def test_scheduled_loss_happens_once_and_leaves_the_other_card_and_documents(self):
        p = Progress(); p.inventory.add("ielts_original")
        p.schedule_card_loss(30); p.advance(29)
        self.assertTrue(p.has_student_card)
        p.advance(1)
        self.assertFalse(p.has_student_card)
        self.assertIn("card", p.started)
        self.assertIn("ielts_original", p.inventory)
        self.assertIn("transit_card", p.inventory)
        self.assertEqual(p.transit, 10)
        p.advance(3000); p.card.lose(p)
        self.assertEqual(sum(n.title == "學生證不見了" for n in p.notifications), 1)
        self.replace(p)
        p.advance(5000); p.card.lose(p)
        self.assertTrue(p.has_student_card)
        self.assertEqual(sum(n.title == "學生證不見了" for n in p.notifications), 1)

    def test_report_requires_explicit_complete_immediate_submission(self):
        p = Progress(); p.card.lose(p)
        for values in ((False, True, "none", True), (True, False, "none", True),
                       (True, True, "refund", True), (True, True, "none", False)):
            p.card.known = True
            p.card.report(p, reason=values[0], details=values[1], refund=values[2], immediate=values[3])
            self.assertFalse(p.card.reported)
        self.report(p)
        self.assertTrue(p.card.reported)
        before = p.minutes
        self.report(p)
        self.assertEqual(p.minutes, before)

    def test_payment_and_collection_are_distinct_idempotent_transactions(self):
        p = Progress(); p.card.lose(p)
        p.card.pay(p)
        self.assertEqual(p.cash, 0)
        self.report(p); p.card.pay(p)
        self.assertIn("atm", p.started)
        self.assertFalse(p.card.paid)
        p.withdraw(); p.card.pay(p); p.card.pay(p)
        self.assertEqual((p.cash, p.bank, p.transit), (300, 500, 10))
        self.assertEqual(p.inventory.items.count("card_payment_receipt"), 1)
        p.card.collect(p)
        self.assertFalse(p.card.completed)
        p.advance(p.card.ready_at-p.minutes-1)
        self.assertFalse(p.card.ready)
        p.advance(1); p.card.collect(p); p.card.collect(p)
        self.assertTrue(p.card.completed)
        self.assertEqual(p.inventory.items.count("student_card"), 1)
        self.assertEqual(p.task("card").status, Status.COMPLETE)

    def test_next_working_day_skips_the_weekend(self):
        p = Progress(); p.minutes = 4*1440+10*60  # Friday.
        p.card.lose(p); self.report(p); p.activate("atm"); p.withdraw(); p.card.pay(p)
        self.assertEqual(p.card.ready_at, 7*1440+13*60)

    def test_nested_english_card_atm_dependencies_resume_without_redoing_documents(self):
        p = Progress(); p.track("english")
        for item in ("ielts_original", "ielts_copy", "english_form"):
            p.inventory.add(item)
        p.english.read("english"); p.english.printed = True
        p.english.checked.update(("student_card", "ielts_original"))
        p.card.lose(p)
        self.assertNotIn("student_card", p.english.checked)
        p.english.submit(p, "english_form")
        self.assertEqual(p.task("english").status, Status.BLOCKED)
        self.assertEqual(p.tracked, "card")
        self.report(p); p.card.pay(p)
        self.assertEqual(p.tracked, "atm")
        p.withdraw()
        self.assertEqual(p.tracked, "card")
        p.card.pay(p); p.advance(p.card.ready_at-p.minutes); p.card.collect(p)
        self.assertEqual(p.tracked, "english")
        self.assertIn("english_form", p.inventory)
        self.assertIn("ielts_copy", p.inventory)
        for item in ("student_card", "ielts_original", "ielts_copy", "english_form"):
            p.english.submit(p, item)
        self.assertTrue(p.english.accepted)

    def test_manual_tracking_and_completed_exemption_are_preserved(self):
        p = Progress(); p.english.accepted = True
        p.card.lose(p)
        self.assertEqual(p.task("english").status, Status.COMPLETE)
        p.track("card"); self.report(p); p.card.pay(p)
        p.track("campus"); p.withdraw(); p.card.pay(p)
        p.advance(p.card.ready_at-p.minutes); p.card.collect(p)
        self.assertEqual(p.tracked, "campus")
        p.reset()
        self.assertTrue(p.has_student_card)
        self.assertFalse(p.card.lost or p.card.paid)
        self.assertNotIn("card", p.started)

    def test_notebook_and_replacement_share_the_single_withdrawal_in_both_orders(self):
        for notebook_first in (True, False):
            p = Progress(); p.activate('notebook')
            if notebook_first:
                p.pickup_notebook(); p.buy_notebook(); p.withdraw(); p.buy_notebook()
            p.card.lose(p); self.replace(p)
            if not notebook_first:
                p.pickup_notebook(); p.buy_notebook()
            p.withdraw()
            self.assertEqual((p.cash, p.bank, p.transit), (240, 500, 10))
            self.assertTrue(p.notebook.completed and p.card.completed)

    def test_default_random_deadline_is_in_game_time(self):
        p = Progress(); p.schedule_card_loss()
        self.assertGreaterEqual(p.card.loss_at-p.minutes, 1)
        self.assertLessEqual(p.card.loss_at-p.minutes, 240)
        p.advance(p.card.loss_at-p.minutes)
        self.assertFalse(p.has_student_card)


if __name__ == "__main__":
    unittest.main()
