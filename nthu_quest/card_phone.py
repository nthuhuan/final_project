"""Student-card campus-system pages, rendered by the ordinary phone UI."""
from .profile import PROTAGONIST


def card_page(phone):
    from .phone import Option, PhoneView
    p, c = phone.progress, phone.progress.card
    page = phone.page
    if not page.startswith("card_"):
        return None
    if not c.lost:
        return PhoneView("學生證服務", "校務資訊系統", f"{PROTAGONIST.summary_line}\n\n目前學生證可正常使用，沒有需要掛失的紀錄。")
    if page == "card_system":
        # The real system nests these menus five levels deep; the path is shown
        # for reference, but every hop had a single choice, so go straight there.
        return PhoneView(
            "校務資訊系統", f"{PROTAGONIST.name} · 學號 {PROTAGONIST.student_id}",
            "校內其他系統 › 校園電子票證掛失／補發／密碼變更系統 › 個人資料 › 掛失退費",
            [Option("掛失退費", lambda: phone.go("card_report"), "填寫遺失原因並停用原卡"),
             Option("查看個人資料", lambda: phone.go("card_details"), "學籍資料與卡內餘額")],
        )
    if page == "card_details":
        return PhoneView(
            "個人資料",
            f"{PROTAGONIST.name} · 學籍資料",
            f"{PROTAGONIST.detail_text()}\n\n學生證內餘額：0 元\n獨立電子票證不受影響。",
            [Option("掛失退費", lambda: phone.go("card_report"))],
        )
    if page == "card_report":
        if c.reported:
            return PhoneView("學生證掛失紀錄", "原卡已停用", f"申請人：{PROTAGONIST.summary_line}\n\n" + c.objective() + "\n\n退費方式：不退費（卡內餘額 0 元）。")
        return PhoneView(
            "掛失退費",
            "資料確認後才會送出",
            f"申請人：{PROTAGONIST.summary_line}\n填寫遺失原因與核對基本資料後，選擇立即送出（卡內餘額 0 元，預設不退費）。",
            [
                Option("填寫遺失原因：學生證遺失", lambda: setattr(phone, "card_reason", True), "已填寫" if phone.card_reason else "尚未填寫"),
                Option("核對個人基本資料", lambda: setattr(phone, "card_details", True),
                       f"已確認（{PROTAGONIST.name} · {PROTAGONIST.student_id}）" if phone.card_details else f"{PROTAGONIST.name} · {PROTAGONIST.student_id} · 尚未確認"),
                Option("掛失方式：立即送出", lambda: setattr(phone, "card_immediate", True), "已選擇" if phone.card_immediate else "尚未選擇"),
                Option("預覽掛失資料", lambda: phone.go("card_preview")),
            ],
        )
    if page == "card_preview":
        if c.reported:
            return PhoneView("學生證掛失紀錄", "已正式送出 · 原卡已停用",
                             f"申請人：{PROTAGONIST.summary_line}\n\n" + c.objective() + "\n\n退費方式：不退費（卡內餘額 0 元）。")
        refund = phone.card_refund or "none"
        body = (f"申請人：{PROTAGONIST.summary_line}\n"
                "原因：" + ("學生證遺失" if phone.card_reason else "尚未填寫") +
                "\n基本資料：" + (f"已確認（{PROTAGONIST.name} · {PROTAGONIST.student_id}）" if phone.card_details else "尚未確認") +
                "\n退費：" + {"none": "不退費（卡內 0 元）", "refund": "匯款退費"}[refund] +
                "\n方式：" + ("立即送出" if phone.card_immediate else "尚未選擇") + "\n\n送出成功後，原學生證會停止使用。")
        def confirm_report():
            msg = c.report(p, reason=phone.card_reason, details=phone.card_details,
                           refund=refund, immediate=phone.card_immediate)
            phone.show_result("掛失結果", msg, help_topic=None if c.reported else "card")
        return PhoneView("確認學生證掛失", "尚未送出", body, [Option("確認掛失並停用原卡", confirm_report)])
    raise ValueError(f"未知的學生證頁面：{page}")
