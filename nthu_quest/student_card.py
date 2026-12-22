"""One lost card, online reporting, a single payment and business-day pickup."""
from .strings import tr
class StudentCardMission:
    def __init__(self):
        self.loss_at = None
        self.lost = False
        self.known = False
        self.reported = False
        self.paid = False
        self.ready_at = None
        self.ready = False
        self.completed = False
        self.blocked = {}

    def tick(self, p):
        if self.loss_at is not None and p.minutes >= self.loss_at and not self.lost:
            self.lose(p)
        if self.paid and not self.ready and p.minutes >= self.ready_at:
            self.ready = True
            p.notify(tr('student_card.tick_01'), tr('student_card.tick_02'), incoming=True)

    def lose(self, p):
        if self.lost:
            return False
        self.lost = True
        p.inventory.remove("student_card")
        p.english.checked.discard("student_card")
        p.activate("card")
        p.notify(tr('student_card.lose_01'), tr('student_card.lose_02'))
        return True

    def report(self, p, *, reason, details, refund="none", immediate):
        if not self.lost or self.completed:
            return tr('student_card.report_01')
        if self.reported:
            return tr('student_card.report_02')
        if not reason or not details:
            return tr('student_card.report_03')
        if refund != "none":
            return tr('student_card.report_04')
        if not immediate:
            return tr('student_card.report_05')
        self.reported = True
        if p.cash < 200 and not p.atm.completed:
            p.activate("atm")
        p.notify(tr('student_card.report_06'), tr('student_card.report_07'))
        return tr('student_card.report_08')

    def pay(self, p):
        if self.completed or self.paid:
            return tr('student_card.pay_01')
        if not self.reported:
            return tr('student_card.pay_02')
        if p.cash < 200:
            p.detour_to_atm("card")
            return tr('student_card.pay_03')
        p.cash -= 200
        self.paid = True
        day = p.minutes//1440+1
        while day % 7 in (5, 6):
            day += 1
        self.ready_at = day*1440+13*60
        p.inventory.add("card_payment_receipt")
        p.notify(tr('student_card.pay_04'), tr('student_card.pay_05'))
        return tr('student_card.pay_06')

    def collect(self, p):
        if self.completed:
            return tr('student_card.collect_01')
        if not self.reported or not self.paid:
            return tr('student_card.collect_02')
        if not self.ready:
            return tr('student_card.collect_03')
        if "card_payment_receipt" not in p.inventory:
            return tr('student_card.collect_04')
        self.completed = True
        p.inventory.add("student_card")
        self.blocked.clear()
        p.notify(tr('student_card.collect_05'), tr('student_card.collect_06'))
        if p.resume_after_card and p.tracked == "card":
            p.tracked = p.resume_after_card
        p.resume_after_card = None
        return tr('student_card.collect_07')

    def objective(self):
        if self.completed:
            return tr('student_card.objective_01')
        if not self.reported:
            return tr('student_card.objective_02')
        if not self.paid:
            return tr('student_card.objective_03')
        if not self.ready:
            return tr('student_card.objective_04')
        return tr('student_card.objective_05')
