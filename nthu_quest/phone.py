"""Keyboard-operated, persistent in-game apps; no network access is needed."""
from dataclasses import dataclass, field, replace
from .course import COURSE_ID, COURSE_NAME, TEACHER, MAIL_FIELDS, MailDraft
from .card_phone import card_page
from .repair_phone import repair_page
from .dorm import RepairDraft


ARTICLES = {
    "repair": ("宿舍燈具報修", "住宿服務 / 學生宿舍修繕系統",
               "寢室校方燈具故障，可在學生宿舍修繕系統申請，不強制登入。\n\n填寫主角學號、姓名與 Email，再填住宿地點：一二區 → 禮齋 → 禮齋 → 103 室 → 2 床。需修繕之地點可勾同住宿地點。\n\n本次選照明 → 日光燈，清楚說明開關開啟仍未亮；照片為選填。詳閱寢室陪同維修條款，確認同意，輸入驗證碼後送出。\n\n取得案件編號即完成報修，仍須等候派工維修。可用學號或案件編號查詢進度。"),
    "card": ("學生證遺失與補發", "校務服務 / 學生證",
             "1. 校務資訊系統 → 校內其他系統 → 校園電子票證掛失／補發／密碼變更系統 → 個人資料 → 掛失退費。填原因及基本資料，卡內 0 元選不退費，再立即送出。\n\n2. 行政大樓一樓自動繳費機：學位生 → 證號末 6 碼及民國生日驗證 → 學生證遺失補發 → 1 份 → 確認繳 200 元，取得收據。\n\n3. 一個工作天後，攜帶繳費收據到駐警隊發卡中心領新卡。本次製卡於下一個工作日下午 13:00 完成；可在手機推進時間。\n\n補發期間無法出示學生證入館或辦理需學生證的服務。獨立電子票證仍可使用。"),
    "english": ("英文免修申請", "校務服務 / 語言中心",
                "本次申請資格：IELTS 6.5。\n\n準備學生證、英檢成績單正本及影本，以及英文免修申請單。\n\n先填寫線上申請表，再到圖書館列印。備齊文件後，到第二綜合大樓 R206 正式交件。\n\n承辦人檢核後收下影本與申請單，歸還正本和學生證，並發給受理回條。"),
    "parcel": ("宿舍包裹領取", "住宿服務 / 包裹",
               "領取地點：禮齋一樓二區服務中心。\n\n收到到貨通知後，攜帶學生證前往櫃檯核對身分。\n\n請從道具欄出示學生證，再領取包裹。尚未到貨的包裹無法提前領取。"),
    "printing": ("圖書館影列印", "圖書館 / 讀者服務",
                 "旺宏館圖書館一樓設有影印機。先從學習資源中心大廳出示學生證入館。\n\n英文免修需要成績單影本與申請單：先填妥線上表單，再帶成績單正本到影印機。\n\n出示正本準備文件後，使用電子票證支付共 2 元。正本會歸還。"),
    "atm": ("校園 ATM", "校園生活 / 現金服務",
            "本版校園提款地點：郵局 ATM。\n\n準備金融卡，在 ATM 從道具欄出示，選擇提領 500 元並確認。\n\n銀行初始餘額 1,000 元。筆記本售價 60 元，須以現金付款。提款任務只需完成一次。"),
    "chinese": ("中文課與加簽資訊", "課程查詢 / 中文",
                "課程：中文\n上課地點：劉炯朗館 125 教室\n授課教師：中文課授課教師\n聯絡方式：Email App 的校內通訊錄\n\n還沒選上、希望加簽的同學，可以先旁聽第一堂課，了解上課規則、作業評量與加簽程序。\n\n先寄完整、禮貌的加簽 Email，收到並閱讀教師同意回信後，再到加簽系統正式申請。最後確認中文課已加入課表，才算加簽完成。"),
}


@dataclass
class Option:
    label: str
    action: object
    detail: str = ""
    icon: str = ""


@dataclass
class PhoneView:
    title: str
    subtitle: str = ""
    body: str = ""
    options: list = field(default_factory=list)
    latest: bool = False


class Phone:
    def __init__(self, progress):
        self.progress = progress
        self.opened = False
        self.path = [("home", None)]
        self.indices = {}
        self.scroll = 0
        self.exam = None
        self.result = ("", "")
        self.mail_draft = MailDraft()
        self.application_course = ""
        self.application_reason = ""
        self.card_reason = self.card_details = False
        self.card_immediate = None
        self.card_refund = None
        self.repair_draft = RepairDraft()

    @property
    def page(self):
        return self.path[-1][0]

    @property
    def index(self):
        options = self.view().options
        return min(self.indices.get(self.path[-1], 0), max(0, len(options)-1))

    def go(self, page, key=None):
        self.path.append((page, key))
        self.scroll = 100000 if page == "chat" else 0

    def back(self):
        if len(self.path) > 1:
            self.path.pop()
            self.scroll = 100000 if self.page == "chat" else 0
        else:
            self.opened = False

    def move(self, delta):
        options = self.view().options
        if options:
            self.indices[self.path[-1]] = (self.index+delta) % len(options)

    def choose(self):
        options = self.view().options
        if options:
            options[self.index].action()
        return True

    def show_result(self, title, text):
        self.result = (title, text)
        self.go("result")

    def _track(self, task):
        self.progress.track(task)
        self.show_result("已設定導航", "追蹤目標已更新。所有已開始的任務仍可同時進行，進度會保留。")

    def _read(self, topic):
        if topic == "repair":
            self.progress.repair.known = True
        elif topic == "card":
            self.progress.card.known = True
        elif topic == "chinese":
            self.progress.enrollment.course_known = True
        else:
            self.progress.english.read(topic)
        self.show_result("已記下資訊", ARTICLES[topic][2])

    def knows(self, topic):
        if topic == "repair":
            return self.progress.repair.known
        if topic == "card":
            return self.progress.card.known
        return self.progress.enrollment.course_known if topic == "chinese" else topic in self.progress.english.known

    def _mail_field(self, field, value):
        self.mail_draft = replace(self.mail_draft, **{field: value})
        self.back()

    def _read_reply(self, index):
        self.progress.enrollment.read_reply(index)
        self.go("mail_reply", index)

    def _select_course(self):
        self.application_course = COURSE_ID

    def _application_reason(self, reason):
        self.application_reason = reason
        self.back()

    def _wait(self):
        self.progress.advance(60)
        self.show_result("休息了一小時", self.progress.time_label+"\n\n寄件、教師回信與已送出的加簽審核會繼續推進。有新消息時，手機會收到通知。")

    def _notification(self, index):
        notification = self.progress.notifications[index]
        notification.read = True
        self.show_result(notification.title, notification.body)

    def _exam(self, value):
        self.exam = value

    def view(self):
        repair_view = repair_page(self)
        if repair_view is not None:
            return repair_view
        card_view = card_page(self)
        if card_view is not None:
            return card_view
        p, e, enrollment = self.progress, self.progress.english, self.progress.enrollment
        page, key = self.path[-1]
        if page == "home":
            unread = sum(not n.read for n in p.notifications)
            return PhoneView("我的校園", p.time_label,
                             f"現金 {p.cash} 元  /  電子票證 {p.transit} 元", [
                Option("任務", lambda: self.go("tasks"), "查看待辦、下一步與導航", "任"),
                Option("通訊", lambda: self.go("chat"), "家人 / 成績單寄送", "訊"),
                Option("Email", lambda: self.go("email"), f"中文課 / {sum(not reply.read for reply in enrollment.replies)} 則未讀回信", "郵"),
                Option("加簽系統", lambda: self.go("enrollment"), "正式申請與選課結果", "課"),
                Option("瀏覽器", lambda: self.go("browser"), "查詢資訊與填寫申請", "網"),
                Option("通知", lambda: self.go("notifications"), f"{unread} 則未讀 / 保留所有紀錄", "鈴"),
                Option("休息與等待", lambda: self.go("wait"), "推進遊戲內時間", "時"),
            ])
        if page == "tasks":
            tasks = p.tasks()
            complete = sum(t.status.value == "已完成" for t in tasks)
            return PhoneView("任務", "所有已開始的任務都能同時進行", f"已完成 {complete} / 已開放 {len(tasks)}", [
                Option(t.title, lambda task=t.id: self.go("task", task),
                       t.status.value+(" · 正在導航" if p.tracked == t.id else ""), "完" if t.status.value == "已完成" else "任")
                for t in tasks])
        if page == "task":
            task = p.task(key)
            options = ([] if task.status.value == "已完成" else
                       [Option("設為導航目標", lambda: self._track(key), "只改變提示與方向箭頭")])
            if key == "card" and not p.card.completed:
                options.append(Option("查詢補發程序", lambda: self.go("article", "card")))
            if key == "repair":
                options.append(Option("查看報修紀錄" if p.repair.completed else "查詢報修方式", lambda: self.go("repair_record") if p.repair.completed else self.go("article", "repair")))
            return PhoneView(task.title, task.status.value, task.objective+"\n\n"+task.detail, options)
        if page == "email":
            if "enrollment" not in p.started:
                return PhoneView("Email", "中文課加簽", "我還沒選上中文課，要先去劉炯朗館 125 旁聽第一堂課，聽老師說明上課規則與加簽方式。")
            options = []
            if not enrollment.consent and enrollment.pending_mail is None:
                options.append(Option("撰寫加簽 Email", lambda: self.go("compose"), "填妥後先預覽，再確認寄出", "郵"))
            options.extend([
                Option("教授回覆", lambda: self.go("mail_inbox"), f"保留 {len(enrollment.replies)} 封回信", "訊"),
                Option("已寄出的信件", lambda: self.go("mail_outbox"), f"保留 {len(enrollment.sent)} 封寄件紀錄", "郵"),
                Option("查詢授課教師資訊", lambda: self.go("article", "chinese"), "課程、教室與聯絡方式", "網"),
            ])
            if enrollment.consent_read:
                options.append(Option("前往加簽系統", lambda: self.go("enrollment"), "接著完成正式申請", "課"))
            return PhoneView("Email", "中文課 / 加簽往來", enrollment.objective(), options)
        if page == "compose":
            if "enrollment" not in p.started:
                return PhoneView("撰寫加簽 Email", "", "請先旁聽完第一堂中文課。")
            options = [Option(label, lambda name=name: self.go("mail_field", name), self.mail_draft.text(name))
                       for name, (label, _) in MAIL_FIELDS.items()]
            options.append(Option("預覽並寄出", lambda: self.go("mail_preview"), "確認完整信件後才寄出"))
            return PhoneView("撰寫加簽 Email", "草稿會保留", "選擇各欄位的內容，說明自己是誰、想加簽哪門課，以及修課動機。", options)
        if page == "mail_field":
            if key == "recipient" and not enrollment.course_known:
                return PhoneView("選擇收件人", "校內通訊錄", "請先在瀏覽器查詢並記下中文課資訊，確認授課教師的聯絡方式。", [
                    Option("查詢中文課資訊", lambda: self.go("article", "chinese"))])
            label, choices = MAIL_FIELDS[key]
            return PhoneView(label, "加簽 Email", "選擇要放入信件的內容。", [
                Option(text, lambda value=value: self._mail_field(key, value)) for value, text in choices])
        if page == "mail_preview":
            return PhoneView("加簽 Email 預覽", "尚未寄出", self.mail_draft.render(), [
                Option("確認寄出", lambda: self.show_result("Email", enrollment.send_mail(p, self.mail_draft)), "寄出後等待教師回覆")])
        if page == "mail_outbox":
            return PhoneView("已寄出的信件", "寄件紀錄", "尚未寄出信件。" if not enrollment.sent else "選擇信件，查看寄出時的內容。", [
                Option(mail.draft.text("subject"), lambda index=index: self.go("mail_sent", index),
                       f"第 {mail.time//1440+1} 天 {mail.time%1440//60:02}:{mail.time%60:02}", "郵")
                for index, mail in reversed(list(enumerate(enrollment.sent)))])
        if page == "mail_sent":
            return PhoneView("已寄出的 Email", TEACHER, enrollment.sent[key].draft.render())
        if page == "mail_inbox":
            return PhoneView("教授回覆", TEACHER, "尚未收到回覆，可以先處理其他待辦或休息。" if not enrollment.replies else "選擇信件閱讀回覆。", [
                Option("同意加簽中文課" if reply.approved else "請補充加簽資料", lambda index=index: self._read_reply(index),
                       "已讀" if reply.read else "未讀", "訊")
                for index, reply in reversed(list(enumerate(enrollment.replies)))])
        if page == "mail_reply":
            reply = enrollment.replies[key]
            options = ([Option("前往加簽系統", lambda: self.go("enrollment"), "接著完成正式申請")] if reply.approved else
                       [Option("修改並重新寄送", lambda: self.go("compose"), "原有草稿和寄件紀錄都會保留")])
            return PhoneView("同意加簽" if reply.approved else "請補充資料", TEACHER, reply.body, options)
        if page == "enrollment":
            if "enrollment" not in p.started:
                return PhoneView("加簽系統", "中文課", "先旁聽第一堂中文課，了解加簽程序，再寄 Email 向授課教師提出申請。")
            if not enrollment.consent_read:
                return PhoneView("加簽系統", "中文課", "請先收到並閱讀老師同意加簽的 Email，再進行正式申請。", [
                    Option("前往 Email", lambda: self.go("email"), "查看信件或撰寫加簽請求")])
            if enrollment.submitted:
                body = ("課程：中文\n教室：劉炯朗館 125\n加簽理由："+enrollment.reason+"\n\n"+
                        ("已確認中文課正式加入課表，記得帶筆記本來上課。" if enrollment.confirmed else
                         "審核已通過，中文課已列入選課結果。請確認正式課表。" if enrollment.approved else
                         "申請已受理，等待教師審核。"))
                options = ([Option("確認中文課已加入課表", lambda: self.show_result("正式選課結果", enrollment.confirm_timetable(p)))]
                           if enrollment.approved and not enrollment.confirmed else [])
                return PhoneView("中文課加簽結果", "已完成" if enrollment.confirmed else "審核通過" if enrollment.approved else "等待審核", body, options)
            return PhoneView("正式加簽申請", "教師同意已確認", "選擇課程並填寫加簽理由。確認送出後，仍須等待審核及查看正式選課結果。", [
                Option("選擇課程：中文", self._select_course, "已選擇中文" if self.application_course == COURSE_ID else "尚未選擇"),
                Option("填寫加簽理由", lambda: self.go("enrollment_reason"), self.application_reason or "尚未填寫"),
                Option("預覽正式申請", lambda: self.go("enrollment_preview"), "確認後才會送出"),
            ])
        if page == "enrollment_reason":
            reasons = ("希望加強閱讀理解與中文表達，願意配合課程作業。", "想參與課堂閱讀討論，練習清楚表達自己的觀點。")
            return PhoneView("加簽理由", "中文課", "選擇符合自己修課動機的說明。", [
                *[Option(reason, lambda reason=reason: self._application_reason(reason)) for reason in reasons],
                Option("先不填寫", lambda: self._application_reason("")),
            ])
        if page == "enrollment_preview":
            return PhoneView("正式申請預覽", "尚未送出",
                             "課程："+(COURSE_NAME if self.application_course == COURSE_ID else "尚未選擇")+
                             "\n授課教師："+TEACHER+"\n加簽理由："+(self.application_reason or "尚未填寫"), [
                Option("確認送出正式加簽", lambda: self.show_result("正式加簽申請", enrollment.apply(p, self.application_course, self.application_reason)))])
        if page == "chat":
            options = []
            if e.family == "new":
                options = [Option("請家人寄成績單正本", lambda: self.show_result("家人", e.request_original())),
                           Option("先請家人拍照", lambda: self.show_result("家人", e.request_photo()))]
            elif e.family == "address":
                options = [Option("傳送完整收件資料", lambda: self.show_result("家人", e.send_address(p)),
                                  "姓名、學號、禮齋一樓 103 室"),
                           Option("只說寄到清華大學", lambda: self.show_result("家人", e.send_address(p, complete=False)))]
            else:
                states = {"packing": "家人正在整理寄件，稍後會通知。", "shipped": "成績單已寄出，等待宿舍到貨通知。",
                          "arrived": "包裹已到禮齋二區服務中心，請帶學生證領取。", "collected": "成績單已領取，原有訊息可以隨時重看。"}
                options = [Option("查看寄件狀態", lambda: self.show_result("寄件狀態", states[e.family]))]
            return PhoneView("家人", "通訊 / 對話紀錄", "\n\n".join(f"{speaker}\n{body}" for speaker, body in e.messages), options, True)
        if page == "browser":
            return PhoneView("瀏覽器", "校園生活資訊", "選擇要查詢的服務。閱讀後可記下資訊，隨時回來重看。", [
                Option(title, lambda topic=topic: self.go("article", topic),
                       "已記下資訊" if self.knows(topic) else subtitle, "網")
                for topic, (title, subtitle, _) in ARTICLES.items()])
        if page == "article":
            title, subtitle, body = ARTICLES[key]
            options = [Option("記下辦理資訊", lambda: self._read(key), "已記下，可重新閱讀" if self.knows(key) else "更新任務的下一步")]
            if key == "english":
                options.append(Option("填寫免修申請表", lambda: self.go("form"), "線上填寫後，仍須列印及正式交件"))
            elif key == "card":
                options.append(Option("進入校務資訊系統", lambda: self.go("card_system")))
            elif key == "repair":
                options.append(Option("進入宿舍修繕系統", lambda: self.go("repair_home")))
            return PhoneView(title, subtitle, body, options)
        if page == "form":
            if e.form_filed:
                return PhoneView("英文免修申請表", "已送出線上資料", "申請資料已儲存。請取得成績單正本，再到圖書館影列印文件。\n\n正式受理前，仍須前往綜二 R206 出示全部文件。")
            return PhoneView("英文免修申請表", "校務服務 / 線上填寫",
                             "姓名與學號：使用主角的學籍資料\n申請項目：英文免修\n檢定類型："+
                             {None: "尚未選擇", "ielts": "IELTS 6.5", "toeic": "TOEIC 800"}[self.exam], [
                Option("選擇 IELTS 6.5", lambda: self._exam("ielts")),
                Option("選擇 TOEIC 800", lambda: self._exam("toeic")),
                Option("確認送出申請表", lambda: self.show_result("申請表", e.file_form(correct=self.exam == "ielts"))),
            ])
        if page == "notifications":
            return PhoneView("通知", "所有通知會持續保留", "選取通知查看內容。", [
                Option(n.title, lambda index=index: self._notification(index),
                       ("已讀" if n.read else "未讀")+f" · 第 {n.time//1440+1} 天 {n.time%1440//60:02}:{n.time%60:02}", "鈴")
                for index, n in reversed(list(enumerate(p.notifications)))])
        if page == "wait":
            wait_options = [Option("休息一小時", self._wait, "立即推進 60 分鐘遊戲時間")]
            if p.card.paid and not p.card.ready:
                def until_card():
                    p.advance(max(0, p.card.ready_at-p.minutes))
                    self.show_result("已到領卡時間", p.time_label+"\n請帶繳費收據到駐警隊發卡中心。")
                wait_options.append(Option("等到新學生證製作完成", until_card, "前往下一個工作日下午 13:00"))
            return PhoneView("休息與等待", p.time_label,
                             "寄件、製卡、教師回信與加簽審核需要遊戲內時間。\n\n你可以先處理其他待辦，也可以在這裡推進時間。\n\n尚未確認送出的操作，會保留目前進度。", wait_options)
        if page == "result":
            return PhoneView(self.result[0], "", self.result[1], [Option("返回", self.back)])
        raise ValueError(f"未知的手機頁面：{page}")
