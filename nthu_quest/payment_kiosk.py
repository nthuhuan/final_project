"""Contact-qualified degree-student payment screens, based on the supplied video."""
from .strings import tr
from .profile import PROTAGONIST


class PaymentKiosk:
    def __init__(self, world):
        self.world = world

    def open(self, source):
        p = self.world.progress
        if not p.card.lost:
            self.world.present(tr('payment_kiosk.open_01'), tr('payment_kiosk.open_02'))
        elif p.card.paid:
            self.world.present(tr('payment_kiosk.open_03'), tr('payment_kiosk.open_04', summary_line=(PROTAGONIST.summary_line)))
        elif not p.card.reported:
            self.world.present(tr('payment_kiosk.open_05'), tr('payment_kiosk.open_06'))
        else:
            self.show("category", source)

    def show(self, step, source, code=False, birthday=False):
        w, p = self.world, self.world.progress
        nearby = w.nearby()
        if nearby is None or nearby.id != source:
            w.present(tr('payment_kiosk.show_01'), tr('payment_kiosk.show_02'))
            return
        def go(next_step, c=code, b=birthday):
            self.show(next_step, source, c, b)
        if step == "category":
            w.present(tr('payment_kiosk.show_03'), tr('payment_kiosk.show_04', summary_line=(PROTAGONIST.summary_line)), p.arrange("kiosk:category", [
                (tr('payment_kiosk.show_05'), lambda: go("identity")),
                (tr('payment_kiosk.show_06'), lambda: w.present(tr('payment_kiosk.show_07'), tr('payment_kiosk.show_08', name=(PROTAGONIST.name))))]))
        elif step == "identity":
            w.present(
                tr('payment_kiosk.show_09'),
                tr('payment_kiosk.show_10', summary_line=(PROTAGONIST.summary_line), name=(PROTAGONIST.name)) + (tr('payment_kiosk.show_11') if code else tr('payment_kiosk.show_12')) + tr('payment_kiosk.show_13') + (tr('payment_kiosk.show_11') if birthday else tr('payment_kiosk.show_12')),
                [
                    (tr('payment_kiosk.show_14'), lambda: go("identity", True, birthday)),
                    (tr('payment_kiosk.show_15'), lambda: go("identity", code, True)),
                    (tr('payment_kiosk.show_16'), lambda: go("identity", False, False)),
                    (tr('payment_kiosk.show_17'), lambda: go("service") if code and birthday else w.present(tr('payment_kiosk.show_18'), tr('payment_kiosk.show_19'))),
                ],
            )
        elif step == "service":
            w.present(tr('payment_kiosk.show_20'), tr('payment_kiosk.show_21', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)), p.arrange("kiosk:service", [
                (tr('payment_kiosk.show_22'), lambda: go("quantity")),
                (tr('payment_kiosk.show_23'), lambda: w.present(tr('payment_kiosk.show_24'), tr('payment_kiosk.show_25')))]))
        elif step == "quantity":
            w.present(tr('payment_kiosk.show_26'), tr('payment_kiosk.show_27'), p.arrange("kiosk:quantity", [
                (tr('payment_kiosk.show_28'), lambda: go("confirm")),
                (tr('payment_kiosk.show_29'), lambda: w.present(tr('payment_kiosk.show_30'), tr('payment_kiosk.show_31')))]))
        elif step == "confirm":
            w.present(
                tr('payment_kiosk.show_32'),
                tr('payment_kiosk.show_33', summary_line=(PROTAGONIST.summary_line), cash=(p.cash)),
                [(tr('payment_kiosk.show_34'), lambda: go("pay"))],
            )
        elif step == "pay":
            w.present(tr('payment_kiosk.show_35'), w.transact(lambda: p.card.pay(p)))
        else:
            raise ValueError(tr('payment_kiosk.show_36', step=(step)))
