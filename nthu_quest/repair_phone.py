"""Offline phone rendition of the dorm repair application and tracking forms."""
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
        return "／".join(location) if location else "尚未填寫"

    if page == "repair_home":
        return PhoneView(
            "宿舍修繕系統",
            "住宿服務",
            f"修繕申請不強制登入。\n\n申請人：{PROTAGONIST.summary_line}\n"
            f"住宿：{PROTAGONIST.dorm_full}（左下角書桌）\n學校地址：{PROTAGONIST.school_address}",
            [
                Option("提出修繕申請", lambda: phone.go("repair_form"), "填妥資料、同意條款並確認送出"),
                Option("修繕進度查詢", lambda: phone.go("repair_track"), f"學號 {PROTAGONIST.student_id} 或案件編號任填一項"),
            ],
        )
    if page == "repair_track":
        return PhoneView("修繕進度查詢", "學號或案件編號查詢", "選擇查詢方式（尚未送出報修前查無紀錄）。", [
            Option("以我的學號查詢", lambda: phone.go("repair_record"), f"查詢學號 {PROTAGONIST.student_id}"),
            Option("以保存的案件編號查詢", lambda: phone.go("repair_record")),
            Option("查詢其他案件編號（測試查無資料）", lambda: phone.show_result("查詢結果", "查無此案件，請核對學號或修繕案件編號。")),
        ])
    if page == "repair_record":
        return PhoneView("修繕案件紀錄", "已受理 · 等待派工" if repair.completed else "尚無案件",
                         repair.receipt.render() if repair.completed else "目前沒有已送出的報修紀錄。填寫草稿或預覽不會自動送件。")
    if repair.completed:
        return PhoneView("修繕申請已受理", "不重複建立案件", repair.receipt.render(), [
            Option("查看進度查詢", lambda: phone.go("repair_track"))])
    if not repair.broken:
        return PhoneView("修繕申請", "尚無故障", "目前寢室的燈具正常，沒有需要送出的報修案件。")
    if page == "repair_form":
        return PhoneView("宿舍修繕申請", "草稿保留 · 尚未送出", "按順序核對申請人、住宿地點、修繕位置與故障內容。", [
            Option("申請人基本資料", lambda: phone.go("repair_applicant"), "已填學號、姓名、Email" if draft.applicant else "必填"),
            Option("申請人住宿地點", lambda: phone.go("repair_residence"), location_text(draft.residence)),
            Option("需修繕之地點", lambda: phone.go("repair_location"), location_text(draft.location)),
            Option("修繕內容", lambda: phone.go("repair_content"), draft.equipment or "選項目並描述故障"),
            Option("修繕備註與同意條款", lambda: phone.go("repair_terms"), "已同意" if draft.agreed else "請詳閱並確認"),
            Option("填寫驗證碼", lambda: phone.go("repair_captcha"), "已填寫" if draft.captcha else "必填"),
            Option("預覽修繕申請", lambda: phone.go("repair_preview"), "最後確認後才會送出"),
        ])
    if page == "repair_applicant":
        return PhoneView(
            "申請人基本資料",
            "學號、姓名、E-mail 必填",
            f"姓名：{PROTAGONIST.name}（{PROTAGONIST.gender}）\n學號：{PROTAGONIST.student_id}\n"
            f"系級：{PROTAGONIST.department_grade}\nEmail：{PROTAGONIST.email}\n學校地址：{PROTAGONIST.school_address}",
            [
                Option("填入我的學號、姓名與 Email", lambda: change("applicant", True),
                       f"已填寫（{PROTAGONIST.name} · {PROTAGONIST.student_id}）" if draft.applicant else "尚未填寫"),
            ],
        )
    if page == "repair_residence":
        def fill_mine():
            area, dorm, building, room, bed = RESIDENCE
            for field, value in (("area", area), ("dorm", dorm), ("building", building), ("room", room), ("bed", bed)):
                change(field, value)
        return PhoneView("申請人住宿地點", "全部必填", "禮齋位於一二區，房間 103，床位 2。", [
            Option("帶入我的住宿資料", fill_mine, f"{PROTAGONIST.dorm_area}／{PROTAGONIST.dorm_full}"),
            *(Option(label+"："+(getattr(draft, field) or "尚未選擇"), lambda field=field: phone.go("repair_field", field))
              for field, label in (("area", "區域"), ("dorm", "齋舍"), ("building", "棟別"), ("room", "寢室"), ("bed", "床位"))),
        ])
    if page == "repair_field":
        choices = {
            "area": ("一二區", "三區", "南大", "住宿組"),
            "dorm": ("禮齋", "新齋") if draft.area == "一二區" else (),
            "building": (draft.dorm,) if draft.dorm else (),
            "room": ("103", "102"), "bed": ("2", "1", "3", "4"),
            "category": ("照明", "寢室電器", "家具"),
            "equipment": {"照明": ("日光燈", "桌燈"), "寢室電器": ("冷氣機", "插座"), "家具": ("書桌", "椅子")}.get(draft.category, ()),
            "description": (DESCRIPTION, "燈壞了。", ""),
        }[key]
        return PhoneView("選擇欄位內容", "宿舍修繕申請", "請先選擇上一層區域、齋舍或設備分類。" if not choices else "選錯可以返回修改，原本其他欄位會保留。", [
            Option(value or "暫不填寫", lambda value=value: change(key, value, True))
            for value in p.arrange("repair:"+key, choices)])
    if page == "repair_location":
        def same_location():
            if not all(draft.residence):
                phone.show_result("住宿地點未完整", "請先填妥區域、齋舍、棟別、寢室與床位，才能勾選同住宿地點。")
            else:
                change("location", draft.residence)
        return PhoneView("需修繕之地點", "寢室內的校方日光燈", "目前位置："+location_text(draft.location), [
            Option("同住宿地點", same_location, "完整填妥住宿地點後可帶入"),
            Option("改為一樓公共走廊", lambda: change("location", ("一二區", "禮齋", "禮齋", "公共走廊", ""))),
        ])
    if page == "repair_content":
        return PhoneView("修繕內容", "不同項目請分開報修", "問題描述："+(draft.description or "尚未填寫")+"\n\n相關照片為選填，限 JPG/JPEG/PNG，最多 2 張、每張 5MB。本次可略過照片。", [
            Option("分類："+(draft.category or "尚未選擇"), lambda: phone.go("repair_field", "category")),
            Option("項目："+(draft.equipment or "尚未選擇"), lambda: phone.go("repair_field", "equipment")),
            Option("填寫問題詳細說明", lambda: phone.go("repair_field", "description")),
        ])
    if page == "repair_terms":
        return PhoneView("修繕備註與同意條款", "確認資料並詳閱後再勾選",
                         "不同修繕項目請分別填單。\n\n寢室內修繕原則上由宿舍管理員陪同廠商進入。提出申請表示同意：基於修繕目的，於寢室外應門而無人回應後，校方及廠商可進入寢室修繕。\n\n同意系統記錄申請時間與來源資訊以供處理。", [
            Option("確認資訊正確並同意上述條款", lambda: change("agreed", True), "已同意" if draft.agreed else "尚未同意"),
            Option("暫不同意", lambda: change("agreed", False)),
        ])
    if page == "repair_captcha":
        return PhoneView("驗證碼", "遊戲內表單驗證", "畫面上的驗證碼："+CAPTCHA, [
            *p.arrange("repair:captcha", [
                Option("輸入 "+CAPTCHA, lambda: change("captcha", CAPTCHA)),
                Option("輸入 0000", lambda: change("captcha", "0000")),
            ]),
        ])
    if page == "repair_preview":
        body = ("申請人：" + (f"{PROTAGONIST.name}（{PROTAGONIST.student_id} · {PROTAGONIST.email}）" if draft.applicant else "未填寫") +
                "\n住宿："+location_text(draft.residence)+"\n修繕："+location_text(draft.location)+
                "\n項目："+(draft.category or "未選")+"／"+(draft.equipment or "未選")+
                "\n描述："+(draft.description or "未填")+"\n照片：略過（選填）\n同意條款："+
                ("已同意" if draft.agreed else "未同意")+"\n驗證碼："+(draft.captcha or "未填"))
        def confirm_submit():
            msg = repair.submit(p, phone.repair_draft)
            phone.show_result("修繕申請結果", msg, help_topic=None if repair.completed else "repair")
        return PhoneView("確認修繕申請", "尚未送出", body, [
            Option("確認送出修繕申請", confirm_submit),
            Option("返回表單修改", lambda: phone.go("repair_form")),
        ])
    raise ValueError(f"未知的宿舍修繕頁面：{page}")
