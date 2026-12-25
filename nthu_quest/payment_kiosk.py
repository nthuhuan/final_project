"""Contact-qualified degree-student payment screens, based on the supplied video."""
from .strings import tr
from .profile import PROTAGONIST
from .text_input import DigitField


class PaymentKiosk:
    def __init__(self, world):
        self.world = world

    def open(self, source):
        w, p = self.world, self.world.progress
        if not p.card.lost:
            w.present(tr('payment_kiosk.open_01'), tr('payment_kiosk.open_02'))
        elif p.card.paid:
            w.present(tr('payment_kiosk.open_03'), tr('payment_kiosk.open_04', summary_line=(PROTAGONIST.summary_line)))
        elif not p.card.reported:
            w.present(tr('payment_kiosk.open_05'), tr('payment_kiosk.open_06'))
        elif p.cash < 200:
            # Send the player to the ATM before any typing, not after it.
            w.present(tr('payment_kiosk.show_01'), p.card.pay(p))
        else:
            self.show("category", source)

    def show(self, step, source, *, error="", fields=(), focus=0):
        """Present one page. A wrong answer comes back to the same page with its reason."""
        w, p = self.world, self.world.progress
        nearby = w.nearby()
        if nearby is None or nearby.id != source:
            w.present(tr('payment_kiosk.show_01'), tr('payment_kiosk.show_02'))
            return

        def go(page, **state):
            self.show(page, source, **state)

        if step == "category":
            w.present(tr('payment_kiosk.show_03'), tr('payment_kiosk.show_04', summary_line=(PROTAGONIST.summary_line)), p.arrange("kiosk:category", [
                (tr('payment_kiosk.show_05'), lambda: go("identity")),
                (tr('payment_kiosk.show_06'), lambda: go("category", error=tr('payment_kiosk.show_08', name=(PROTAGONIST.name))))]), error=error)
        elif step == "identity":
            fields = fields or self._identity_fields()
            w.present(
                tr('payment_kiosk.show_09'),
                tr('payment_kiosk.show_10', name=(PROTAGONIST.name), id_code=(PROTAGONIST.id_code), birthday=(PROTAGONIST.birthday)),
                [(tr('payment_kiosk.show_17'), lambda: self._verify(fields, go))],
                fields=fields, focus=focus, error=error,
            )
        elif step == "service":
            w.present(tr('payment_kiosk.show_20'), tr('payment_kiosk.show_21', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)), p.arrange("kiosk:service", [
                (tr('payment_kiosk.show_22'), lambda: go("confirm")),
                (tr('payment_kiosk.show_23'), lambda: go("service", error=tr('payment_kiosk.show_25')))]), error=error)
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

    @staticmethod
    def _identity_fields():
        return [DigitField(tr('payment_kiosk.fields_01'), len(PROTAGONIST.id_code)),
                DigitField(tr('payment_kiosk.fields_02'), len(PROTAGONIST.birthday_code))]

    @staticmethod
    def _verify(fields, go):
        errors = (tr('payment_kiosk.verify_01'), tr('payment_kiosk.verify_02'))
        for index, answer in enumerate((PROTAGONIST.id_code, PROTAGONIST.birthday_code)):
            if fields[index].text != answer:
                fields[index].rejected = True
                go("identity", fields=fields, focus=index, error=errors[index])
                return
        go("service")
