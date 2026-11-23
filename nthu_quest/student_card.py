"""One lost card, online reporting, a single payment and business-day pickup."""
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
            p.notify("新學生證製作完成", "請攜帶補卡繳費收據，到駐警隊發卡中心領取新卡。")

    def lose(self, p):
        if self.lost:
            return False
        self.lost = True
        p.inventory.remove("student_card")
        p.english.checked.discard("student_card")
        p.activate("card")
        p.notify("學生證不見了", "整理隨身物品時，發現學生證遺失。先用手機查詢掛失及補發程序；其他物品與任務進度都會保留。")
        return True

    def report(self, p, *, reason, details, refund, immediate):
        if not self.lost or self.completed:
            return "目前沒有需要掛失的學生證。"
        if self.reported:
            return "原學生證已掛失停用，掛失紀錄會保留，不必重送。"
        if not self.known:
            return "請先查詢並記下學生證遺失處理方式。"
        if not reason or not details:
            return "請填寫遺失原因備註，並確認主角的基本資料。"
        if refund != "none":
            return "學生證卡內餘額為 0 元，請選擇「不退費」。獨立的電子票證不受影響。"
        if not immediate:
            return "排程尚未執行，這次沒有完成掛失。請選擇立即送出，確認原卡停用。"
        self.reported = True
        if p.cash < 200 and not p.atm.completed:
            p.activate("atm")
        p.advance(5)
        p.notify("學生證已掛失", "原卡已停用。接著到行政大樓自動繳費機繳交 200 元補卡費。")
        return "掛失已正式送出，原學生證停止使用。卡內 0 元，不退費；獨立電子票證仍可使用。"

    def pay(self, p):
        if self.completed or self.paid:
            return "補卡費已繳交，不會重複扣款；繳費收據保留在道具欄。"
        if not self.reported:
            return "請先在線上完成掛失，確認原卡停用，再繳補卡費。"
        if p.cash < 200:
            p.activate("atm")
            if p.tracked == "card":
                p.resume_after_atm = "card"
                p.tracked = "atm"
            return "現金不足 200 元。已加入共用 ATM 任務，先到郵局提領現金後再回來繳費。"
        p.cash -= 200
        self.paid = True
        day = p.minutes//1440+1
        while day % 7 in (5, 6):
            day += 1
        self.ready_at = day*1440+13*60
        p.inventory.add("card_payment_receipt")
        p.advance(5)
        p.notify("學生證補發費繳費完成", "已支付 200 元，取得繳費收據。新卡預計下一個工作日下午 13:00 可領。")
        return "已支付補卡費 200 元，列印繳費收據。請等下一個工作日下午，再到駐警隊發卡中心領新卡。"

    def collect(self, p):
        if self.completed:
            return "新學生證已領取，不會重複發卡。"
        if not self.reported or not self.paid:
            return "請先完成掛失與補卡繳費，取得繳費收據。"
        if not self.ready:
            return "學生證尚在製作，請於下一個工作日下午 13:00 後再來。可先處理其他任務或在手機推進時間。"
        if "card_payment_receipt" not in p.inventory:
            return "請出示補卡繳費收據核對身分。"
        self.completed = True
        p.inventory.add("student_card")
        self.blocked.clear()
        p.advance(5)
        p.notify("學生證已補發", "已領到新學生證，可以繼續入館、領包裹或英文免修交件，已準備的文件不需重做。")
        if p.resume_after_card and p.tracked == "card":
            p.tracked = p.resume_after_card
        p.resume_after_card = None
        return "已核對繳費收據，領取新學生證！其他物品、文件與進度都已保留，請返回原辦理地點繼續。"

    def objective(self):
        if self.completed:
            return "已領取新的學生證，可以繼續原本的事務。"
        if not self.known:
            return "用手機查詢學生證遺失處理與補發程序。"
        if not self.reported:
            return "在校務頁面完成掛失，選擇不退費並立即送出。"
        if not self.paid:
            return "到行政大樓 1F 自動繳費機，支付 200 元補卡費。"
        if not self.ready:
            return "等待下一個工作日下午 13:00 製卡完成，保留繳費收據。"
        return "到駐警隊發卡中心，從道具欄出示繳費收據領取新卡。"
