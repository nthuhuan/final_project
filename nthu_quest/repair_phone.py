"""Offline phone rendition of the dorm repair application and tracking forms."""
from .strings import tr, label as display_name
from .dorm import CAPTCHA, DESCRIPTION, RESIDENCE
from .profile import PROTAGONIST


def repair_page(phone):
    from .phone import Option, PhoneView
    page, key = phone.path[-1]
    if not page.startswith("repair_"):
        return None
    p, repair, draft = phone.progress, phone.progress.repair, phone.repair_draft

    def change(field, value, back=False):
        phone.repair_draft = phone.repair_draft.change(field, value)
        if back:
            phone.back()

    def location_text(location):
        return "／".join(map(display_name, location)) if location else tr('repair_phone.location_text_01')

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
        return PhoneView(tr('repair_phone.repair_page_26'), tr('repair_phone.repair_page_27'), tr('repair_phone.repair_page_28'), [
            Option(tr('repair_phone.repair_page_29'), lambda: phone.go("repair_applicant"), tr('repair_phone.repair_page_30') if draft.applicant else tr('repair_phone.repair_page_31')),
            Option(tr('repair_phone.repair_page_32'), lambda: phone.go("repair_residence"), location_text(draft.residence)),
            Option(tr('repair_phone.repair_page_33'), lambda: phone.go("repair_location"), location_text(draft.location)),
            Option(tr('repair_phone.repair_page_34'), lambda: phone.go("repair_content"), draft.equipment or tr('repair_phone.repair_page_35')),
            Option(tr('repair_phone.repair_page_36'), lambda: phone.go("repair_terms"), tr('repair_phone.repair_page_37') if draft.agreed else tr('repair_phone.repair_page_38')),
            Option(tr('repair_phone.repair_page_39'), lambda: phone.go("repair_captcha"), tr('repair_phone.repair_page_40') if draft.captcha else tr('repair_phone.repair_page_31')),
            Option(tr('repair_phone.repair_page_41'), lambda: phone.go("repair_preview"), tr('repair_phone.repair_page_42')),
        ])
    if page == "repair_applicant":
        return PhoneView(
            tr('repair_phone.repair_page_29'),
            tr('repair_phone.repair_page_43'),
            tr('repair_phone.repair_page_44', name=(PROTAGONIST.name), gender=(PROTAGONIST.gender), student_id=(PROTAGONIST.student_id), department_grade=(PROTAGONIST.department_grade), email=(PROTAGONIST.email), school_address=(PROTAGONIST.school_address)),
            [
                Option(tr('repair_phone.repair_page_45'), lambda: change("applicant", True),
                       tr('repair_phone.repair_page_46', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)) if draft.applicant else tr('repair_phone.location_text_01')),
            ],
        )
    if page == "repair_residence":
        def fill_mine():
            area, dorm, building, room, bed = RESIDENCE
            for field, value in (("area", area), ("dorm", dorm), ("building", building), ("room", room), ("bed", bed)):
                change(field, value)
        return PhoneView(tr('repair_phone.repair_page_32'), tr('repair_phone.repair_page_47'), tr('repair_phone.repair_page_48'), [
            Option(tr('repair_phone.repair_page_49'), fill_mine, f"{PROTAGONIST.dorm_area}／{PROTAGONIST.dorm_full}"),
            *(Option(label+"："+display_name(getattr(draft, field) or tr('repair_phone.repair_page_50')), lambda field=field: phone.go("repair_field", field))
              for field, label in (("area", tr('repair_phone.repair_page_51')), ("dorm", tr('repair_phone.repair_page_52')), ("building", tr('repair_phone.repair_page_53')), ("room", tr('repair_phone.repair_page_54')), ("bed", tr('repair_phone.repair_page_55')))),
        ])
    if page == "repair_field":
        choices = {
            "area": ("一二區", tr('repair_phone.choices_01'), tr('repair_phone.choices_02'), tr('repair_phone.choices_03')),
            "dorm": ("禮齋", "新齋") if draft.area == "一二區" else (),
            "building": (draft.dorm,) if draft.dorm else (),
            "room": ("103", "102"), "bed": ("2", "1", "3", "4"),
            "category": ("照明", "寢室電器", "家具"),
            "equipment": {"照明": ("日光燈", tr('repair_phone.choices_04')), "寢室電器": (tr('repair_phone.choices_05'), tr('repair_phone.choices_06')), "家具": (tr('repair_phone.choices_07'), tr('repair_phone.choices_08'))}.get(draft.category, ()),
            "description": (DESCRIPTION, tr('repair_phone.choices_09'), ""),
        }[key]
        return PhoneView(tr('repair_phone.repair_page_56'), tr('repair_phone.repair_page_26'), tr('repair_phone.repair_page_57') if not choices else tr('repair_phone.repair_page_58'), [
            Option(value or tr('repair_phone.repair_page_59'), lambda value=value: change(key, value, True))
            for value in p.arrange("repair:"+key, choices)])
    if page == "repair_location":
        def same_location():
            if not all(draft.residence):
                phone.show_result(tr('repair_phone.same_location_01'), tr('repair_phone.same_location_02'))
            else:
                change("location", draft.residence)
        return PhoneView(tr('repair_phone.repair_page_33'), tr('repair_phone.repair_page_60'), tr('repair_phone.repair_page_61')+location_text(draft.location), [
            Option(tr('repair_phone.repair_page_62'), same_location, tr('repair_phone.repair_page_63')),
            Option(tr('repair_phone.repair_page_64'), lambda: change("location", ("一二區", "禮齋", "禮齋", tr('repair_phone.repair_page_65'), ""))),
        ])
    if page == "repair_content":
        return PhoneView(tr('repair_phone.repair_page_34'), tr('repair_phone.repair_page_66'), tr('repair_phone.repair_page_67')+display_name(draft.description or tr('repair_phone.location_text_01'))+tr('repair_phone.repair_page_68'), [
            Option(tr('repair_phone.repair_page_69')+display_name(draft.category or tr('repair_phone.repair_page_50')), lambda: phone.go("repair_field", "category")),
            Option(tr('repair_phone.repair_page_70')+display_name(draft.equipment or tr('repair_phone.repair_page_50')), lambda: phone.go("repair_field", "equipment")),
            Option(tr('repair_phone.repair_page_71'), lambda: phone.go("repair_field", "description")),
        ])
    if page == "repair_terms":
        return PhoneView(tr('repair_phone.repair_page_36'), tr('repair_phone.repair_page_72'),
                         tr('repair_phone.repair_page_73'), [
            Option(tr('repair_phone.repair_page_74'), lambda: change("agreed", True), tr('repair_phone.repair_page_37') if draft.agreed else tr('repair_phone.repair_page_75')),
            Option(tr('repair_phone.repair_page_76'), lambda: change("agreed", False)),
        ])
    if page == "repair_captcha":
        return PhoneView(tr('repair_phone.repair_page_77'), tr('repair_phone.repair_page_78'), tr('repair_phone.repair_page_79')+CAPTCHA, [
            *p.arrange("repair:captcha", [
                Option(tr('repair_phone.repair_page_80')+CAPTCHA, lambda: change("captcha", CAPTCHA)),
                Option(tr('repair_phone.repair_page_81'), lambda: change("captcha", "0000")),
            ]),
        ])
    if page == "repair_preview":
        body = (tr('repair_phone.body_01') + (f"{PROTAGONIST.name}（{PROTAGONIST.student_id} · {PROTAGONIST.email}）" if draft.applicant else tr('repair_phone.body_02')) +
                tr('repair_phone.body_03')+location_text(draft.residence)+tr('repair_phone.body_04')+location_text(draft.location)+
                tr('repair_phone.body_05')+display_name(draft.category or tr('repair_phone.body_06'))+"／"+display_name(draft.equipment or tr('repair_phone.body_06'))+
                tr('repair_phone.body_07')+(draft.description or tr('repair_phone.body_08'))+tr('repair_phone.body_09')+
                (tr('repair_phone.repair_page_37') if draft.agreed else tr('repair_phone.body_10'))+tr('repair_phone.body_11')+(draft.captcha or tr('repair_phone.body_08')))
        def confirm_submit():
            msg = repair.submit(p, phone.repair_draft)
            phone.show_result(tr('repair_phone.confirm_submit_01'), msg, help_topic=None if repair.completed else "repair")
        return PhoneView(tr('repair_phone.repair_page_82'), tr('repair_phone.repair_page_83'), body, [
            Option(tr('repair_phone.repair_page_84'), confirm_submit),
            Option(tr('repair_phone.repair_page_85'), lambda: phone.go("repair_form")),
        ])
    raise ValueError(tr('repair_phone.repair_page_86', page=(page)))
