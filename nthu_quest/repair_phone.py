"""Offline phone rendition of the dorm repair application and tracking forms."""
from .strings import tr
from dataclasses import replace

from .dorm import CAPTCHA, COMMON_HALLWAY, DESCRIPTION, RESIDENCE
from .phone_form import Question, form_view
from .profile import PROTAGONIST

# What can be broken, with the category the live system files it under.
EQUIPMENT = (("日光燈", "照明"), ("冷氣機", "寢室電器"), ("書桌", "家具"))


def repair_page(phone):
    from .phone import Option, PhoneView
    page = phone.page
    if not page.startswith("repair_"):
        return None
    repair = phone.progress.repair
    if page == "repair_home":
        return PhoneView(
            tr('repair_phone.repair_page_01'),
            tr('repair_phone.repair_page_02'),
            tr('repair_phone.repair_page_03', summary_line=(PROTAGONIST.summary_line), dorm_full=(PROTAGONIST.dorm_full), school_address=(PROTAGONIST.school_address)),
            [
                Option(tr('repair_phone.repair_page_04'), lambda: phone.go("repair_form"), tr('repair_phone.repair_page_05')),
                Option(tr('repair_phone.repair_page_06'), lambda: phone.go("repair_track"), tr('repair_phone.repair_page_07', student_id=(PROTAGONIST.student_id))),
            ],
        )
    if page == "repair_track":
        return PhoneView(tr('repair_phone.repair_page_06'), tr('repair_phone.repair_page_08'), tr('repair_phone.repair_page_09'), [
            Option(tr('repair_phone.repair_page_10'), lambda: phone.go("repair_record"), tr('repair_phone.repair_page_11', student_id=(PROTAGONIST.student_id))),
            Option(tr('repair_phone.repair_page_12'), lambda: phone.go("repair_record")),
            Option(tr('repair_phone.repair_page_13'), lambda: phone.show_result(tr('repair_phone.repair_page_14'), tr('repair_phone.repair_page_15'))),
        ])
    if page == "repair_record":
        return PhoneView(tr('repair_phone.repair_page_16'), tr('repair_phone.repair_page_17') if repair.completed else tr('repair_phone.repair_page_18'),
                         repair.receipt.render() if repair.completed else tr('repair_phone.repair_page_19'))
    if repair.completed:
        return PhoneView(tr('repair_phone.repair_page_20'), tr('repair_phone.repair_page_21'), repair.receipt.render(), [
            Option(tr('repair_phone.repair_page_22'), lambda: phone.go("repair_track"))])
    if not repair.broken:
        return PhoneView(tr('repair_phone.repair_page_23'), tr('repair_phone.repair_page_24'), tr('repair_phone.repair_page_25'))
    if page == "repair_form":
        return _application(phone)
    if page == "repair_terms":
        def agree():
            phone.back()
            phone.repair_draft = replace(phone.repair_draft, agreed=True)
            phone.next_question("terms")
        return PhoneView(tr('repair_phone.repair_page_36'), tr('repair_phone.repair_page_72'), tr('repair_phone.repair_page_73'),
                         [Option(tr('repair_phone.agree_and_return'), agree)])
    raise ValueError(tr('repair_phone.repair_page_86', page=(page)))


def _application(phone):
    draft, repair = phone.repair_draft, phone.progress.repair

    def store(field):
        return lambda value: setattr(phone, "repair_draft", replace(phone.repair_draft, **{field: value}))

    def choose_item(item):
        phone.repair_draft = replace(phone.repair_draft, equipment=item, category=dict(EQUIPMENT)[item])

    def known(value, answers):
        """Drafts of older versions may hold an answer this form does not offer."""
        return value if value in [answer for _, answer in answers] else None

    arrange = phone.progress.arrange
    places = arrange("repair:place", ((tr('repair_phone.my_room'), RESIDENCE), (tr('repair_phone.hallway'), COMMON_HALLWAY)))
    items = arrange("repair:item", ((item, item) for item, _ in EQUIPMENT))
    faults = arrange("repair:fault", ((text, text) for text in (DESCRIPTION, tr('repair_phone.choices_09'))))
    return form_view(
        phone, tr('repair_phone.repair_page_26'), tr('repair_phone.repair_page_27'),
        (tr('repair_phone.card_01', name=PROTAGONIST.name, student_id=PROTAGONIST.student_id),
         tr('repair_phone.card_02', dorm_full=PROTAGONIST.dorm_full)),
        [Question("place", tr('repair_phone.place_question'), places, known(draft.location, places), store("location")),
         Question("item", tr('repair_phone.item_question'), items, known(draft.equipment, items), choose_item),
         Question("fault", tr('repair_phone.fault_question'), faults, known(draft.description, faults),
                  store("description"), stacked=True),
         Question("terms", "", ((tr('repair_phone.agree'), True),), draft.agreed or None,
                  lambda value: store("agreed")(bool(value)),
                  link=(tr('repair_phone.read_terms'), lambda: phone.go("repair_terms"))),
         Question("code", "", (), draft.captcha[:len(CAPTCHA)], store("captcha"), code=CAPTCHA)],
        tr('repair_phone.repair_page_84'), lambda: repair.problems(phone.repair_draft),
        lambda: repair.submit(phone.progress, phone.repair_draft.for_me()))
