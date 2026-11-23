"""Student-card campus-system pages, rendered by the ordinary phone UI."""
def card_page(phone):
    from .phone import Option, PhoneView
    p, c = phone.progress, phone.progress.card
    page = phone.page
    if not page.startswith("card_"):
        return None
    if not c.lost:
        return PhoneView("學生證服務", "校務資訊系統", "目前學生證可正常使用，沒有需要掛失的紀錄。")
    if page == "card_system":
        return PhoneView("校務資訊系統", "使用主角的校務帳號", "選擇校內服務。", [Option("校內其他系統", lambda: phone.go("card_services"))])
    if page == "card_services":
        return PhoneView("校內其他系統", "校務資訊系統", "", [Option("校園電子票證掛失／補發／密碼變更系統", lambda: phone.go("card_personal"))])
    if page == "card_personal":
        return PhoneView("校園電子票證系統", "學生證服務", "", [Option("個人資料", lambda: phone.go("card_details"))])
    if page == "card_details":
        return PhoneView("個人資料", "主角學籍資料", "學生證內餘額：0 元\n獨立電子票證不受影響。", [Option("掛失退費", lambda: phone.go("card_report"))])
    if page == "card_report":
        if c.reported:
            return PhoneView("學生證掛失紀錄", "原卡已停用", c.objective()+"\n\n退費方式：不退費（卡內餘額 0 元）。")
        return PhoneView("掛失退費", "資料確認後才會送出", "填寫遺失原因、基本資料與退費選項，再選擇立即送出。", [
            Option("填寫遺失原因：學生證遺失", lambda: setattr(phone, "card_reason", True), "已填寫" if phone.card_reason else "尚未填寫"),
            Option("核對主角基本資料", lambda: setattr(phone, "card_details", True), "已確認" if phone.card_details else "尚未確認"),
            Option("不退費", lambda: setattr(phone, "card_refund", "none"), "卡內 0 元"),
            Option("匯款退費", lambda: setattr(phone, "card_refund", "refund"), "有卡內餘額才適用"),
            Option("立即送出", lambda: setattr(phone, "card_immediate", True), "已選擇" if phone.card_immediate else "尚未選擇"),
            Option("排程作業", lambda: setattr(phone, "card_immediate", False)),
            Option("預覽掛失資料", lambda: phone.go("card_preview")),
        ])
    if page == "card_preview":
        body = ("原因："+("學生證遺失" if phone.card_reason else "尚未填寫")+
                "\n基本資料："+("已確認" if phone.card_details else "尚未確認")+
                "\n退費："+{"none":"不退費", "refund":"匯款退費", None:"尚未選擇"}[phone.card_refund]+
                "\n方式："+{True:"立即送出", False:"排程作業", None:"尚未選擇"}[phone.card_immediate]+"\n\n送出成功後，原學生證會停止使用。")
        return PhoneView("確認學生證掛失", "尚未送出", body, [Option("確認掛失並停用原卡", lambda: phone.show_result("掛失結果", c.report(p,
            reason=phone.card_reason, details=phone.card_details, refund=phone.card_refund, immediate=phone.card_immediate)))])
    raise ValueError(f"未知的學生證頁面：{page}")
