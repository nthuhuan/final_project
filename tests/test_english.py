"""Complete and out-of-order exemption flows, including retries and waiting."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
from nthu_quest.progress import Progress, Status


class EnglishTests(unittest.TestCase):
    def prepare_documents(self, p):
        e = p.english
        e.read("english"); e.read("parcel"); e.read("printing")
        e.request_original(); e.send_address(p)
        p.advance(80)
        e.collect(p); e.file_form(); e.load_printer(p); e.print_documents(p)

    def test_shipping_requires_complete_address_and_uses_only_game_time(self):
        p = Progress(); e = p.english
        e.request_photo()
        self.assertEqual(e.family, "new")
        e.request_original(); e.send_address(p, complete=False)
        p.advance(200)
        self.assertEqual(e.family, "address")
        e.send_address(p); e.file_form()
        p.advance(19)
        self.assertEqual(e.family, "packing")
        p.advance(1)
        self.assertEqual(e.family, "shipped")
        p.advance(59)
        self.assertEqual(e.family, "shipped")
        p.advance(1)
        self.assertEqual(e.family, "arrived")
        self.assertEqual(len([n for n in p.notifications if n.title == "宿舍包裹到貨"]), 1)
        p.advance(500)
        self.assertEqual(len([n for n in p.notifications if n.title == "宿舍包裹到貨"]), 1)

    def test_forms_shipping_and_actual_payment_cannot_be_skipped_even_without_reading(self):
        p = Progress(); e = p.english
        # Cannot collect before arrival or print before form/original, even though reading is optional.
        e.collect(p); e.load_printer(p); e.print_documents(p)
        self.assertFalse(e.form_filed or e.printed or e.printer_loaded)
        self.assertEqual(p.transit, 10)
        for answers in ((None, None, None), ("toeic", "800", True), ("ielts", "7.0", True), ("ielts", "6.5", None)):
            self.assertTrue(e.problems(*answers), answers)
        self.assertEqual(e.problems("ielts", "6.5", True), {})
        self.assertFalse(e.form_filed)
        e.file_form()
        self.assertTrue(e.form_filed)
        self.assertNotIn("english", e.known)
        e.request_original(); e.send_address(p); p.advance(80)
        e.collect(p)
        self.assertIn("ielts_original", p.inventory)
        e.load_printer(p)
        self.assertTrue(e.printer_loaded)
        p.transit = 1
        e.print_documents(p)
        self.assertFalse(e.printed)
        self.assertEqual(p.transit, 1)
        p.transit = 10
        e.print_documents(p); e.print_documents(p)
        self.assertEqual((p.transit, p.cash, p.bank), (8, 0, 1000))
        self.assertNotIn("atm", p.started)

    def test_every_document_must_be_present_before_one_shot_acceptance(self):
        p = Progress(); e = p.english
        e.read("english")
        e.submit(p, "student_card")
        self.assertFalse(e.checked)
        self.assertFalse(e.accepted)
        self.prepare_documents(p)
        e.submit(p, "bank_card")
        self.assertFalse(e.checked)
        self.assertFalse(e.accepted)
        # With every document in hand, showing any one of them hands over the whole set.
        e.submit(p, "english_form")
        self.assertTrue(e.accepted)
        self.assertEqual(e.checked, {"student_card", "ielts_original", "ielts_copy", "english_form"})
        self.assertEqual(p.task("english").status, Status.COMPLETE)
        self.assertIn("student_card", p.inventory)
        self.assertIn("ielts_original", p.inventory)
        self.assertIn("english_receipt", p.inventory)
        self.assertNotIn("english_form", p.inventory)
        self.assertNotIn("ielts_copy", p.inventory)
        old_items, old_time = p.inventory.items[:], p.minutes
        e.submit(p, "student_card"); e.collect(p); e.print_documents(p)
        self.assertEqual(p.inventory.items, old_items)
        self.assertEqual(p.minutes, old_time)

    def test_waiting_still_allows_other_tasks_and_manual_tracking_is_preserved(self):
        p = Progress(); e = p.english
        e.read("english"); e.request_original(); e.send_address(p); e.file_form()
        self.assertEqual(p.task("english").status, Status.WAITING)
        p.track("campus")
        p.activate("notebook"); p.pickup_notebook(); p.buy_notebook(); p.withdraw(); p.buy_notebook()
        self.assertTrue(p.notebook.completed)
        p.advance(80)
        self.assertEqual(p.tracked, "campus")
        self.assertEqual(p.task("english").status, Status.ACTIVE)
        p.reset()
        self.assertEqual(p.english.family, "new")
        self.assertFalse(p.english.checked)
        self.assertIn("student_card", p.inventory)


if __name__ == "__main__":
    unittest.main()
