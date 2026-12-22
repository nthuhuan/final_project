"""Student-card campus-system pages, rendered by the ordinary phone UI."""
from .strings import tr
from .profile import PROTAGONIST


def card_page(phone):
    from .phone import Option, PhoneView
    p, c = phone.progress, phone.progress.card
    page = phone.page
    if not page.startswith("card_"):
        return None
    if not c.lost:
        return PhoneView(tr('card_phone.card_page_01'), tr('card_phone.card_page_02'), tr('card_phone.card_page_03', summary_line=(PROTAGONIST.summary_line)))
    if page == "card_system":
        # The real system nests these menus five levels deep; the path is shown
        # for reference, but every hop had a single choice, so go straight there.
        return PhoneView(
            tr('card_phone.card_page_02'), tr('card_phone.card_page_04', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)),
            tr('card_phone.card_page_05'),
            [Option(tr('card_phone.card_page_06'), lambda: phone.go("card_report"), tr('card_phone.card_page_07')),
             Option(tr('card_phone.card_page_08'), lambda: phone.go("card_details"), tr('card_phone.card_page_09'))],
        )
    if page == "card_details":
        return PhoneView(
            tr('card_phone.card_page_10'),
            tr('card_phone.card_page_11', name=(PROTAGONIST.name)),
            tr('card_phone.card_page_12', value=(PROTAGONIST.detail_text())),
            [Option(tr('card_phone.card_page_06'), lambda: phone.go("card_report"))],
        )
    if page == "card_report":
        if c.reported:
            return PhoneView(tr('card_phone.card_page_13'), tr('card_phone.card_page_14'), tr('card_phone.card_page_15', summary_line=(PROTAGONIST.summary_line)) + c.objective() + tr('card_phone.card_page_16'))
        return PhoneView(
            tr('card_phone.card_page_06'),
            tr('card_phone.card_page_17'),
            tr('card_phone.card_page_18', summary_line=(PROTAGONIST.summary_line)),
            [
                Option(tr('card_phone.card_page_19'), lambda: setattr(phone, "card_reason", True), tr('card_phone.card_page_20') if phone.card_reason else tr('card_phone.card_page_21')),
                Option(tr('card_phone.card_page_22'), lambda: setattr(phone, "card_details", True),
                       tr('card_phone.card_page_23', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)) if phone.card_details else tr('card_phone.card_page_24', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id))),
                Option(tr('card_phone.card_page_25'), lambda: setattr(phone, "card_immediate", True), tr('card_phone.card_page_26') if phone.card_immediate else tr('card_phone.card_page_27')),
                Option(tr('card_phone.card_page_28'), lambda: phone.go("card_preview")),
            ],
        )
    if page == "card_preview":
        if c.reported:
            return PhoneView(tr('card_phone.card_page_13'), tr('card_phone.card_page_29'),
                             tr('card_phone.card_page_15', summary_line=(PROTAGONIST.summary_line)) + c.objective() + tr('card_phone.card_page_16'))
        refund = phone.card_refund or "none"
        body = (tr('card_phone.body_01', summary_line=(PROTAGONIST.summary_line)) + (tr('card_phone.body_02') if phone.card_reason else tr('card_phone.card_page_21')) +
                tr('card_phone.body_03') + (tr('card_phone.card_page_23', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)) if phone.card_details else tr('card_phone.body_04')) +
                tr('card_phone.body_05') + {"none": tr('card_phone.body_06'), "refund": tr('card_phone.body_07')}[refund] +
                tr('card_phone.body_08') + (tr('card_phone.body_09') if phone.card_immediate else tr('card_phone.card_page_27')) + tr('card_phone.body_10'))
        def confirm_report():
            msg = c.report(p, reason=phone.card_reason, details=phone.card_details,
                           refund=refund, immediate=phone.card_immediate)
            phone.show_result(tr('card_phone.confirm_report_01'), msg, help_topic=None if c.reported else "card")
        return PhoneView(tr('card_phone.card_page_30'), tr('card_phone.card_page_31'), body, [Option(tr('card_phone.card_page_32'), confirm_report)])
    raise ValueError(tr('card_phone.card_page_33', page=(page)))
