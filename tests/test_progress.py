"""State transitions that must remain independent of the tracked task."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
import pygame

from nthu_quest.progress import Inventory, Progress, Status


class ProgressTests(unittest.TestCase):
    def test_frame_time_accumulates_to_one_minute_and_triggers_due_events(self):
        p = Progress()
        p.schedule_card_loss(1)
        remaining = 0.0
        for _ in range(499):
            remaining = p.advance_elapsed(remaining + 0.016)
        self.assertEqual(p.minutes, 540)
        self.assertFalse(p.card.lost)
        self.assertEqual(p.advance_elapsed(remaining + 0.016), 0)
        self.assertEqual(p.minutes, 541)
        self.assertTrue(p.card.lost)

    def test_items_are_unique_and_selection_survives_other_items_being_removed(self):
        bag = Inventory(("student_card", "bank_card", "transit_card"))
        bag.select("bank_card")
        bag.add("bank_card")
        bag.remove("student_card")
        self.assertEqual(bag.selected, "bank_card")
        bag.move(-1)
        self.assertEqual(bag.selected, "transit_card")
        bag.remove("bank_card"); bag.remove("transit_card")
        self.assertIsNone(bag.selected)
        bag.move(1)
        bag.add("english_form")
        self.assertEqual(bag.selected, "english_form")

    def test_cash_dependency_resumes_only_when_player_has_not_manually_changed_tracking(self):
        p = Progress()
        for index in range(4):
            p.acknowledge_class("ee-125", index)
        p.track("notebook")
        p.pickup_notebook()
        p.buy_notebook()
        self.assertEqual(p.task("notebook").status, Status.BLOCKED)
        self.assertEqual(p.tracked, "atm")
        p.withdraw()
        self.assertEqual(p.tracked, "notebook")
        p.buy_notebook(); p.buy_notebook(); p.withdraw()
        self.assertEqual((p.cash, p.bank), (440, 500))
        self.assertEqual(p.minutes, 540)
        self.assertIn("notebook", p.inventory)
        self.assertTrue(p.notebook.completed)

        p.reset()
        p.activate("notebook"); p.track("notebook")
        p.pickup_notebook(); p.buy_notebook()
        p.track("campus")
        p.withdraw()
        self.assertEqual(p.tracked, "campus")

    def test_untracked_started_task_can_progress_but_unstarted_task_cannot(self):
        p = Progress()
        p.pickup_notebook()
        self.assertNotIn("notebook", p.inventory)
        p.activate("notebook")
        p.pickup_notebook()
        self.assertIn("atm", p.started, "The cash dependency must be available when the journal calls it blocked")
        p.buy_notebook(); p.withdraw(); p.buy_notebook()
        self.assertTrue(p.notebook.completed)
        self.assertEqual(p.tracked, "campus")

    def test_return_notebook_clears_unpaid_item_and_allows_repickup_after_atm(self):
        p = Progress()
        p.activate("notebook"); p.track("notebook")
        p.pickup_notebook()
        self.assertTrue(p.has_unpaid_notebook)
        self.assertIn("notebook", p.inventory)
        reply = p.buy_notebook()
        self.assertIn("現金", reply)
        self.assertNotIn("放回", reply)
        self.assertEqual(p.tracked, "atm")
        self.assertEqual(p.task("notebook").status, Status.BLOCKED)
        msg = p.return_notebook()
        self.assertIn("放回", msg)
        self.assertFalse(p.notebook.has_notebook)
        self.assertFalse(p.has_unpaid_notebook)
        self.assertNotIn("notebook", p.inventory)
        self.assertEqual(p.task("notebook").status, Status.BLOCKED)
        p.withdraw()
        self.assertEqual(p.tracked, "notebook")
        self.assertEqual(p.task("notebook").status, Status.ACTIVE)
        p.pickup_notebook()
        p.buy_notebook()
        self.assertTrue(p.notebook.completed)
        self.assertFalse(p.has_unpaid_notebook)
        self.assertIn("notebook", p.inventory)
        # Paid notebook cannot be put back on the shelf.
        self.assertIn("已結帳", p.return_notebook())
        self.assertIn("notebook", p.inventory)

    def test_reset_clears_wallet_progress_and_notifications_but_restores_student_card(self):
        p = Progress()
        p.activate("atm"); p.withdraw(); p.advance(1000)
        p.reset()
        self.assertEqual((p.cash, p.bank, p.transit, p.minutes), (0, 1000, 10, 540))
        self.assertEqual(p.started, {"campus", "english"})
        self.assertEqual(p.inventory.items, ["student_card", "bank_card", "transit_card"])
        self.assertFalse(p.atm.completed)
        self.assertEqual(len(p.notifications), 1)


if __name__ == "__main__":
    unittest.main()
