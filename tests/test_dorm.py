"""Repair transactions, one-time return event and the seven-task ending."""
from pathlib import Path
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
from nthu_quest.dorm import CAPTCHA, DESCRIPTION, ROOM_SCENE, RepairDraft
from nthu_quest.progress import Progress, Status
from nthu_quest.game import preview_progress


def complete_draft():
    return RepairDraft(True, "一二區", "禮齋", "禮齋", "103", "2",
                       ("一二區", "禮齋", "禮齋", "103", "2"), "照明", "日光燈", DESCRIPTION, True, CAPTCHA)


class DormTests(unittest.TestCase):
    def discover(self, p):
        p.repair.transition(p, ROOM_SCENE, "li-dorm-1f")
        p.repair.transition(p, "li-dorm-1f", ROOM_SCENE)

    def test_only_first_return_triggers_fault_without_changing_tracking(self):
        p = Progress(); p.track("english")
        p.repair.transition(p, "campus", ROOM_SCENE)
        self.assertFalse(p.repair.broken)
        p.repair.transition(p, ROOM_SCENE, "li-dorm-1f")
        self.assertNotIn("repair", p.started)
        p.repair.transition(p, "li-dorm-1f", ROOM_SCENE)
        self.assertTrue(p.repair.broken)
        self.assertEqual(p.tracked, "english")
        count = len(p.notifications)
        self.discover(p)
        self.assertEqual(len(p.notifications), count)
        p.reset()
        self.assertFalse(p.repair.left_room or p.repair.broken or p.ending_available or p.finished)

    def test_form_validation_is_atomic_and_receipt_is_retained_once(self):
        p = Progress(); draft = complete_draft()
        p.repair.submit(p, draft)
        self.assertFalse(p.repair.completed)
        self.discover(p)
        for change in (dict(applicant=False), dict(room=""), dict(room="102"), dict(bed="1"),
                       dict(location=("公共走廊",)), dict(category="家具"), dict(equipment="桌燈"),
                       dict(description="壞了"), dict(agreed=False), dict(captcha="0000")):
            with self.subTest(change=change):
                p.repair.submit(p, replace(draft, **change))
                self.assertFalse(p.repair.completed)
                self.assertNotIn("repair_receipt", p.inventory)
        p.repair.submit(p, draft)
        receipt = p.repair.receipt
        self.assertEqual(p.task("repair").status, Status.COMPLETE)
        self.assertTrue(p.repair.broken)
        self.assertIn("等待派工", receipt.render())
        saved = (p.minutes, p.cash, p.bank, p.transit, len(p.notifications))
        p.repair.submit(p, RepairDraft()); self.discover(p)
        self.assertEqual(p.repair.receipt, receipt)
        self.assertEqual((p.minutes, p.cash, p.bank, p.transit, len(p.notifications)), saved)
        self.assertEqual(p.inventory.items.count("repair_receipt"), 1)

    def test_ending_requires_all_seven_including_actual_receipt_and_timetable(self):
        p = Progress()
        preview_progress(p, "enrolled")
        preview_progress(p, "accepted")
        preview_progress(p, "card-replaced")
        p.pickup_notebook(); p.buy_notebook()
        self.assertFalse(p.finish())
        self.discover(p); p.repair.known = True
        self.assertFalse(p.check_completion())
        p.repair.submit(p, complete_draft())
        self.assertTrue(p.check_completion())
        self.assertEqual(len(p.tasks()), 7)
        count = len(p.notifications)
        self.assertTrue(p.check_completion())
        self.assertEqual(len(p.notifications), count)
        self.assertFalse(p.finished)
        self.assertIn("等待維修", p.life_record())
        self.assertTrue(p.finish())
        self.assertIn("等待審查", p.life_record())
        self.assertIn("日光燈修好了", p.life_record())
        self.assertEqual((p.cash, p.bank, p.transit), (240, 500, 8))
        p.reset()
        self.assertFalse(p.ending_available or p.finished)

    def test_six_completed_tasks_guide_player_back_to_dorm_and_trigger_repair(self):
        p = Progress()
        p.schedule_card_loss(9999)
        preview_progress(p, "enrolled")
        preview_progress(p, "accepted")
        p.pickup_notebook(); p.buy_notebook(); p.withdraw(); p.buy_notebook()
        # Safeguard triggers scheduled card loss once the 5 regular tasks are complete.
        self.assertFalse(p.card.lost)
        p.check_completion()
        self.assertTrue(p.card.lost)
        # Finish card replacement without ever returning to room 103.
        p.card.known = True
        p.card.report(p, reason=True, details=True, refund="none", immediate=True)
        p.card.pay(p)
        p.advance(p.card.ready_at - p.minutes)
        p.card.collect(p)
        self.assertTrue(p.ready_to_return_home)
        self.assertFalse(p.return_home_notified)
        self.assertFalse(p.check_completion())
        self.assertTrue(p.return_home_notified)
        note_count = len(p.notifications)
        self.assertFalse(p.check_completion())
        self.assertEqual(len(p.notifications), note_count)
        # Returning to dorm 103 discovers the lamp fault and focuses tracking on repair.
        self.discover(p)
        self.assertFalse(p.ready_to_return_home)
        self.assertTrue(p.repair.broken)
        self.assertEqual(p.tracked, "repair")


if __name__ == "__main__":
    unittest.main()
