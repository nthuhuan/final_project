"""Keyboard-operated, persistent in-game apps; no network access is needed."""
from dataclasses import dataclass, field, replace
from .course import COURSE_ID, COURSE_NAME, TEACHER, MAIL_FIELDS, MailDraft
from .achievements import ACHIEVEMENTS
from .card_phone import card_page
from .repair_phone import repair_page
from .dorm import RepairDraft
from .profile import PROTAGONIST


# Indices into the home options, shared by keyboard navigation and hitboxes.
HOME_ROWS = ((0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10))
MAIL_TEMPLATE_PAGES = ("compose", "mail_field", "mail_preview")


ARTICLES = {
    "repair": ("宿舍燈具報修", "住宿服務 / 學生宿舍修繕系統",
               "寢室校方燈具故障，可在學生宿舍修繕系統申請，不強制登入。\n\n填寫主角學號、姓名與 Email，再填住宿地點：一二區 → 禮齋 → 禮齋 → 103 室 → 2 床。需修繕之地點可勾同住宿地點。\n\n本次選照明 → 日光燈，清楚說明開關開啟仍未亮；照片為選填。詳閱寢室陪同維修條款，確認同意，輸入驗證碼後送出。\n\n取得案件編號即完成報修，仍須等候派工維修。可用學號或案件編號查詢進度。"),
    "card": ("學生證遺失與補發", "校務服務 / 學生證",
             "1. 校務資訊系統 → 校內其他系統 → 校園電子票證掛失／補發／密碼變更系統 → 個人資料 → 掛失退費。填原因及核對基本資料（卡內 0 元，預設不退費），再選擇立即送出。\n\n2. 行政大樓一樓自動繳費機：學位生 → 證號末 6 碼及民國生日驗證 → 學生證遺失補發 → 1 份 → 確認繳 200 元，取得收據。\n\n3. 一個工作天後，攜帶繳費收據到駐警隊發卡中心領新卡。本次製卡於下一個工作日下午 13:00 完成；可在手機推進時間。\n\n補發期間無法出示學生證入館或辦理需學生證的服務。獨立電子票證仍可使用。"),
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
    badge: int = 0
    unread: bool = False


@dataclass
class PhoneView:
    title: str
    subtitle: str = ""
    body: str = ""
    options: list = field(default_factory=list)
    latest: bool = False


class Phone:
    def __init__(self, progress, *, user_settings=None, on_open_settings=None,
                 on_open_chat_input=None, on_open_free_email=None, is_room_busy=None):
        self.progress = progress
        self.user_settings = user_settings
        self._on_open_settings = on_open_settings
        self._on_open_chat_input = on_open_chat_input
        self._on_open_free_email = on_open_free_email
        self._is_room_busy = is_room_busy
        self.opened = False
        self.path = [("home", None)]
        self.indices = {}
        self._dock_center_column = 1
        self.list_offsets = {}
        self.scroll = 0
        self.exam = None
        self.result = ("", "")
        self.result_help = None
        self.wait_feedback = ""
        self.mail_draft = MailDraft()
        self.application_course = ""
        self.application_reason = ""
        self.card_reason = self.card_details = False
        self.card_immediate = None
        self.card_refund = "none"
        self.repair_draft = RepairDraft()

    @property
    def llm_configured(self):
        return bool(self.user_settings is not None and self.user_settings.llm_configured)

    @property
    def llm_enabled(self):
        return bool(self.user_settings is not None and self.user_settings.llm_enabled)

    @property
    def llm_notice(self):
        status = self.user_settings.llm_status if self.user_settings is not None else "offline"
        if status in ("untested", "testing"):
            return "正在測試 AI 連線與模型…"
        if status == "failed":
            return "AI 測試失敗，請到設定檢查模型或重試"
        return ""

    def _open_settings(self):
        if self._on_open_settings is not None:
            self._on_open_settings()

    def _open_chat_input(self, room):
        if self._on_open_chat_input is not None:
            self._on_open_chat_input(room)

    def _compose_option(self, verdict=None):
        """Offer exactly one writing mode, including when replying to a rejection."""
        if not self.llm_configured:
            label = "修改並重新寄送" if verdict else "撰寫加簽 Email"
            detail = "原有草稿和寄件紀錄都會保留" if verdict else "填妥後先預覽，再確認寄出"
            return Option(label, lambda: self.go("compose"), detail, "郵")
        if not self.llm_enabled:
            failed = self.user_settings.llm_status == "failed"
            detail = "測試失敗，點此檢查 API 設定" if failed else "正在測試模型，點此查看連線狀態"
            return Option("撰寫加簽 Email", self._open_settings, detail, "郵")
        label, detail = {
            "impolite": ("重新寫信道歉並申請", "重新用有禮貌的語氣寫信給教授"),
            "incomplete": ("回信補充缺少資訊", "只需補充漏掉的資訊，已給過的不用重寫"),
        }.get(verdict, ("撰寫加簽 Email", "自行輸入主旨與內文，由教授審核回覆"))
        return Option(label, self._on_open_free_email or self._open_settings, detail, "郵")

    def _room_busy(self, room):
        return bool(self._is_room_busy is not None and self._is_room_busy(room))

    @property
    def page(self):
        return self.path[-1][0]

    @property
    def index(self):
        options = self.view().options
        return min(self.indices.get(self.path[-1], 0), max(0, len(options)-1))

    def option_window(self, total, visible):
        """Return the visible start index with 1-item lookahead so upcoming items appear early."""
        if total <= 0 or visible <= 0 or total <= visible:
            self.list_offsets[self.path[-1]] = 0
            return 0
        key = self.path[-1]
        idx = min(self.indices.get(key, 0), total - 1)
        offset = self.list_offsets.get(key, 0)
        margin = 1 if visible >= 3 else 0
        if idx > offset + visible - 1 - margin:
            offset = idx - (visible - 1 - margin)
        elif idx < offset + margin:
            offset = idx - margin
        offset = max(0, min(total - visible, offset))
        self.list_offsets[key] = offset
        return offset

    def scroll_options_to(self, target_offset, visible):
        """Scroll option list window directly to target_offset while keeping selection in lookahead bounds."""
        options = self.view().options
        total = len(options)
        if total <= 0 or visible <= 0 or total <= visible:
            self.list_offsets[self.path[-1]] = 0
            return 0
        key = self.path[-1]
        max_offset = total - visible
        new_offset = max(0, min(max_offset, int(target_offset)))
        self.list_offsets[key] = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        idx = self.index
        if idx < lo:
            idx = lo
        elif idx > hi:
            idx = hi
        self.indices[key] = idx
        return new_offset

    def scroll_options(self, delta, visible):
        """Shift option list window by delta rows and move selection along with it."""
        options = self.view().options
        total = len(options)
        if total <= 0 or visible <= 0 or total <= visible:
            return 0
        key = self.path[-1]
        current = self.option_window(total, visible)
        max_offset = total - visible
        new_offset = max(0, min(max_offset, current + delta))
        self.list_offsets[key] = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        idx = max(0, min(total - 1, self.index + delta))
        self.indices[key] = max(lo, min(hi, idx))
        return new_offset

    def sync_email_mode(self):
        # Closing the phone with T preserves the page stack. Leave any old
        # template open in the background only while the player is offline.
        if self.llm_configured:
            for i, (page, _) in enumerate(self.path):
                if page in MAIL_TEMPLATE_PAGES:
                    del self.path[i:]
                    if self.page not in ("email", "mail_reply"):
                        self.go("email")
                    self.scroll = 0
                    break

    def go(self, page, key=None):
        if self.llm_configured and page in MAIL_TEMPLATE_PAGES:
            page, key = "email", None
        if page == "article" and key in ARTICLES:
            self._mark_read(key)
        if page == "wait":
            self.wait_feedback = ""
        if page == "notifications":
            self.indices[(page, key)] = 0
            self.list_offsets[(page, key)] = 0
        self.path.append((page, key))
        self.scroll = 100000 if page == "chat_room" else 0
        if page == "chat_room" and self.llm_enabled:
            opts = self.view().options
            if opts and opts[-1].icon in ("聊", "…"):
                self.indices[(page, key)] = len(opts) - 1

    def back(self):
        if len(self.path) > 1:
            self.path.pop()
            self.scroll = 100000 if self.page == "chat_room" else 0
        else:
            self.opened = False

    def go_home(self):
        self.path = [("home", None)]
        self.scroll = 0

    @property
    def left_goes_back(self):
        return self.page != "home" or self.index in (row[0] for row in HOME_ROWS)

    def move_home(self, dx, dy):
        index = self.index
        row = next(i for i, items in enumerate(HOME_ROWS) if index in items)
        col = HOME_ROWS[row].index(index)
        if dx:
            col = max(0, min(col + dx, len(HOME_ROWS[row]) - 1))
        elif 0 <= row + dy < len(HOME_ROWS):
            # The two inner columns share the middle dock icon. Up should
            # return to the same column that Down came from.
            if row == 1 and dy > 0:
                self._dock_center_column = 1 if col < 2 else 2
                col = (0, 1, 1, 2)[col]
            elif row == 2 and dy < 0:
                col = (0, self._dock_center_column, 3)[col]
            row += dy
        self.indices[self.path[-1]] = HOME_ROWS[row][col]

    def move(self, delta):
        options = self.view().options
        if options:
            self.indices[self.path[-1]] = max(0, min(len(options) - 1, self.index + delta))
        elif self.page == "achievements":
            self.scroll = max(0, self.scroll + delta * 3)  # the badge wall has nothing to select

    def choose(self):
        options = self.view().options
        if options:
            options[self.index].action()
        return True

    def show_result(self, title, text, help_topic=None):
        self.result = (title, text)
        self.result_help = help_topic
        self.go("result")

    def _track(self, task):
        self.progress.track(task)
        self.show_result("已設定導航", "追蹤目標已更新。所有已開始的任務仍可同時進行，進度會保留。")

    def _mark_read(self, topic):
        if topic == "repair":
            self.progress.repair.known = True
        elif topic == "card":
            self.progress.card.known = True
        elif topic == "chinese":
            self.progress.enrollment.course_known = True
        else:
            self.progress.english.read(topic)

    def _read(self, topic):
        self._mark_read(topic)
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

    def _wait(self, minutes=60, label="一小時"):
        before = len(self.progress.notifications)
        self.progress.advance(minutes)
        new_notes = self.progress.notifications[before:]
        if new_notes:
            titles = "、".join(n.title for n in new_notes)
            self.wait_feedback = f"已休息{label}（{self.progress.time_label}），收到 {len(new_notes)} 則新通知：{titles}。"
        else:
            self.wait_feedback = f"已休息{label}（{self.progress.time_label}），目前尚無新通知。"

    def _notification(self, index):
        notification = self.progress.notifications[index]
        notification.read = True
        self.show_result(notification.title, notification.body)

    def _mark_all_notifications_read(self):
        for notification in self.progress.notifications:
            notification.read = True
        self.indices[("notifications", None)] = 0
        self.list_offsets[("notifications", None)] = 0

    def _exam(self, value):
        self.exam = value

    def _chat_quick_reply(self, fn):
        fn()
        self.scroll = 100000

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
            unread_mail = sum(not reply.read for reply in enrollment.replies)
            return PhoneView("我的校園", p.time_label,
                             f"{PROTAGONIST.name} · {PROTAGONIST.department_grade} · {PROTAGONIST.student_id}\n現金 {p.cash} 元  /  電子票證 {p.transit} 元", [
                Option("任務", lambda: self.go("tasks"), "查看待辦、下一步與導航", "任"),
                Option("通訊", lambda: self.go("chat"), "室友、學長姐與家人訊息", "訊"),
                Option("Email", lambda: self.go("email"), f"中文課 / {unread_mail} 則未讀回信", "郵", badge=unread_mail),
                Option("加簽系統", lambda: self.go("enrollment"), "正式申請與選課結果", "課"),
                Option("瀏覽器", lambda: self.go("browser"), "查詢資訊與填寫申請", "網"),
                Option("成就", lambda: self.go("achievements"), f"已解鎖 {len(p.achievements)} / {len(ACHIEVEMENTS)}", "獎"),
                Option("個人資料", lambda: self.go("profile"), f"{PROTAGONIST.name} · {PROTAGONIST.student_id} · 地址與學籍", "資"),
                Option("通知", lambda: self.go("notifications"), f"{unread} 則未讀 / 保留所有紀錄", "鈴", badge=unread),
                Option("休息與等待", lambda: self.go("wait"), "推進遊戲內時間", "時"),
                Option("操作說明", lambda: self.go("guide"), "查看按鍵與核心機制", "說"),
                Option("設定", self._open_settings, "音樂、音效與 OpenAI API 設定", "設"),
            ])
        if page == "profile":
            return PhoneView(
                "個人資料",
                f"{PROTAGONIST.school_name} · 學位生",
                f"{PROTAGONIST.detail_text()}\n\n加簽 Email、自動繳費機、學生證掛失、英文免修、寄件與宿舍報修皆使用以上學籍資料。",
            )
        if page == "achievements":
            # The HUD draws the badge wall itself; there is nothing to choose.
            return PhoneView("成就", f"已解鎖 {len(p.achievements)} / {len(ACHIEVEMENTS)}", "")
        if page == "tasks":
            tasks = p.tasks()
            complete = sum(t.status.value == "已完成" for t in tasks)
            summary = f"已完成 {complete} / 已開放 {len(tasks)}"
            if p.ending_available:
                summary += "\n所有待辦完成，可回禮齋 103 室 2 床書桌整理紀錄。"
            elif p.ready_to_return_home:
                summary += "\n校內待辦已完成，回禮齋 103 室 2 床書桌休息並整理紀錄。"
            else:
                summary += "\n開學待辦全部忙完後，回禮齋 103 室書桌整理紀錄。"
            return PhoneView("任務", "所有已開始的任務都能同時進行", summary, [
                Option(t.title, lambda task=t.id: self.go("task", task),
                       t.status.value+(" · 正在導航" if p.tracked == t.id else ""), "完" if t.status.value == "已完成" else "任")
                for t in tasks])
        if page == "task":
            task = p.task(key)
            options = ([] if task.status.value == "已完成" else
                       [Option("設為導航目標", lambda: self._track(key), "只改變提示與方向箭頭")])
            if key == "card" and not p.card.completed:
                options.append(Option("進入校務資訊系統", lambda: self.go("card_system"), "線上辦理學生證掛失"))
                options.append(Option("查詢補發程序", lambda: self.go("article", "card"), "辦理說明（選讀）"))
            if key == "repair":
                if p.repair.completed:
                    options.append(Option("查看報修紀錄", lambda: self.go("repair_record")))
                else:
                    options.append(Option("進入宿舍修繕系統", lambda: self.go("repair_home"), "直接填寫報修單"))
                    options.append(Option("查詢報修方式", lambda: self.go("article", "repair"), "辦理說明（選讀）"))
            return PhoneView(task.title, task.status.value, task.objective+"\n\n"+task.detail, options)
        if page == "email":
            if "enrollment" not in p.started:
                return PhoneView("Email", "中文課加簽", "我還沒選上中文課，要先去劉炯朗館 125 旁聽第一堂課，聽老師說明上課規則與加簽方式。")
            options = []
            if not enrollment.consent and enrollment.pending_mail is None:
                options.append(self._compose_option())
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
            label, choices = MAIL_FIELDS[key]
            return PhoneView(label, "加簽 Email", "選擇要放入信件的內容。", [
                Option(text, lambda value=value: self._mail_field(key, value))
                for value, text in p.arrange("mail:"+key, choices)])
        if page == "mail_preview":
            if enrollment.consent or enrollment.pending_mail is not None:
                return PhoneView("加簽 Email", "已寄出", "加簽信件已送出，請等待或前往收件匣查看教授回覆。")
            def send_now():
                before = len(enrollment.sent)
                msg = enrollment.send_mail(p, self.mail_draft)
                self.show_result("Email", msg, help_topic=None if len(enrollment.sent) > before else "chinese")
            return PhoneView("加簽 Email 預覽", "尚未寄出", self.mail_draft.render(), [
                Option("確認寄出", send_now, "寄出後等待教師回覆")])
        if page == "mail_outbox":
            return PhoneView("已寄出的信件", "寄件紀錄", "尚未寄出信件。" if not enrollment.sent else "選擇信件，查看寄出時的內容。", [
                Option(mail.draft.text("subject"), lambda index=index: self.go("mail_sent", index),
                       f"第 {mail.time//1440+1} 天 {mail.time%1440//60:02}:{mail.time%60:02}", "郵")
                for index, mail in reversed(list(enumerate(enrollment.sent)))])
        if page == "mail_sent":
            return PhoneView("已寄出的 Email", TEACHER, enrollment.sent[key].draft.render())
        if page == "mail_inbox":
            def reply_title(rep):
                if rep.approved:
                    return "同意加簽中文課"
                if rep.verdict == "impolite":
                    return "教授回覆（態度遭拒）"
                return "請補充加簽資料"
            return PhoneView("教授回覆", TEACHER, "尚未收到回覆，可以先處理其他待辦或休息。" if not enrollment.replies else "選擇信件閱讀回覆。", [
                Option(reply_title(reply), lambda index=index: self._read_reply(index),
                       "已讀" if reply.read else "未讀", "訊")
                for index, reply in reversed(list(enumerate(enrollment.replies)))])
        if page == "mail_reply":
            reply = enrollment.replies[key]
            verdict = reply.verdict or ("approved" if reply.approved else "incomplete")
            if reply.approved:
                options = [Option("前往加簽系統", lambda: self.go("enrollment"), "接著完成正式申請")]
                title = "同意加簽"
            else:
                options = []
                if not enrollment.consent and enrollment.pending_mail is None:
                    options.append(self._compose_option(verdict))
                options.append(Option("查看加簽說明", lambda: self.go("article", "chinese"), "確認信件內容與程序"))
                title = "態度遭拒" if verdict == "impolite" else "請補充資料"
            return PhoneView(title, TEACHER, reply.body, options)
        if page == "enrollment":
            if "enrollment" not in p.started:
                return PhoneView("加簽系統", "中文課", "先旁聽第一堂中文課，了解加簽程序，再寄 Email 向授課教師提出申請。")
            if not enrollment.consent_read:
                return PhoneView("加簽系統", "中文課", "請先收到並閱讀老師同意加簽的 Email，再進行正式申請。", [
                    Option("前往 Email", lambda: self.go("email"), "查看信件或撰寫加簽請求")])
            if enrollment.submitted:
                body = (f"申請人：{PROTAGONIST.summary_line}\n課程：中文\n教室：劉炯朗館 125\n加簽理由："+enrollment.reason+"\n\n"+
                        ("已確認中文課正式加入課表，記得帶筆記本來上課。" if enrollment.confirmed else
                         "審核已通過，中文課已列入選課結果。請確認正式課表。" if enrollment.approved else
                         "申請已受理，等待教師審核。"))
                options = ([Option("確認中文課已加入課表", lambda: self.show_result("正式選課結果", enrollment.confirm_timetable(p)))]
                           if enrollment.approved and not enrollment.confirmed else [])
                return PhoneView("中文課加簽結果", "已完成" if enrollment.confirmed else "審核通過" if enrollment.approved else "等待審核", body, options)
            return PhoneView("正式加簽申請", "教師同意已確認", f"申請人：{PROTAGONIST.summary_line}\n選擇課程並填寫加簽理由。確認送出後，仍須等待審核及查看正式選課結果。", [
                Option("選擇課程：中文", self._select_course, "已選擇中文" if self.application_course == COURSE_ID else "尚未選擇"),
                Option("填寫加簽理由", lambda: self.go("enrollment_reason"), self.application_reason or "尚未填寫"),
                Option("預覽正式申請", lambda: self.go("enrollment_preview"), "確認後才會送出"),
            ])
        if page == "enrollment_reason":
            reasons = ("希望加強閱讀理解與中文表達，願意配合課程作業。", "想參與課堂閱讀討論，練習清楚表達自己的觀點。")
            return PhoneView("加簽理由", "中文課", "選擇符合自己修課動機的說明。", [
                *[Option(reason, lambda reason=reason: self._application_reason(reason))
                  for reason in p.arrange("enrollment_reason", reasons)],
                Option("先不填寫", lambda: self._application_reason("")),
            ])
        if page == "enrollment_preview":
            if enrollment.submitted:
                return PhoneView("正式加簽申請", "已送出申請",
                                 f"申請人：{PROTAGONIST.summary_line}\n課程：{COURSE_NAME}\n加簽理由：{enrollment.reason}\n\n申請已正式送出，可回加簽系統查看審核結果。")
            return PhoneView("正式申請預覽", "尚未送出",
                             f"申請人：{PROTAGONIST.summary_line}\n課程："+(COURSE_NAME if self.application_course == COURSE_ID else "尚未選擇")+
                             "\n授課教師："+TEACHER+"\n加簽理由："+(self.application_reason or "尚未填寫"), [
                Option("確認送出正式加簽", lambda: self.show_result("正式加簽申請", enrollment.apply(p, self.application_course, self.application_reason)))])
        if page == "chat":
            chats = p.chats
            contacts = (
                ("roommates", "禮齋 103 室友群", chats.messages["roommates"][-1][1], "室"),
                ("senior", "直屬學長", chats.messages["senior"][-1][1], "學"),
                ("family", "家人", e.messages[-1][1], "家"),
                ("campus_group", "系上新生通知群", chats.messages["campus_group"][-1][1], "群"),
            )
            return PhoneView("通訊", "聊天室列表", "選擇聯絡人查看訊息或傳送回覆。", [
                Option(name, lambda room=room: self.go("chat_room", room), preview, icon)
                for room, name, preview, icon in contacts
            ])
        if page == "chat_room":
            llm_chat_option = []
            if self.llm_enabled and self._on_open_chat_input is not None:
                if self._room_busy(key):
                    llm_chat_option.append(Option("對方正在輸入中…", lambda: None, "等待 AI 回覆中，請稍候", "…"))
                else:
                    llm_chat_option.append(Option("自由輸入訊息", lambda room=key: self._open_chat_input(room), "自行打字與對方互動（AI）", "聊"))
            if key == "family":
                options = []
                if not e.greeted:
                    options.append(Option("報平安：已安頓好，一切順利", lambda: self._chat_quick_reply(e.greet_family)))
                if e.family == "new":
                    options.extend(p.arrange("family:new", [
                        Option("請家人寄成績單正本", lambda: self._chat_quick_reply(e.request_original), "辦理英文免修使用"),
                        Option("先請家人拍照", lambda: self._chat_quick_reply(e.request_photo)),
                    ]))
                elif e.family == "address":
                    options.extend(p.arrange("family:address", [
                        Option("傳送完整收件資料", lambda: self._chat_quick_reply(lambda: e.send_address(p)),
                               f"{PROTAGONIST.name} · {PROTAGONIST.student_id} · {PROTAGONIST.shipping_address}"),
                        Option("只說寄到清華大學", lambda: self._chat_quick_reply(lambda: e.send_address(p, complete=False))),
                    ]))
                else:
                    states = {"packing": "家人正在整理寄件，稍後會通知。", "shipped": "成績單已寄出，等待宿舍到貨通知。",
                              "arrived": "包裹已到禮齋二區服務中心，請帶學生證領取。", "collected": "成績單已領取，原有訊息可以隨時重看。"}
                    options.append(Option("查看寄件狀態", lambda: self.show_result("寄件狀態", states[e.family])))
                options.extend(llm_chat_option)
                return PhoneView("家人", "通訊 / 對話紀錄", "\n\n".join(f"{speaker}\n{body}" for speaker, body in e.messages), options, True)
            titles = {
                "roommates": ("禮齋 103 室友群", "3 位成員 · 宿舍群組"),
                "senior": ("直屬學長", "校園生活交流"),
                "campus_group": ("系上新生通知群", "開學週公告"),
            }
            if key not in titles:
                raise ValueError(f"未知的聊天室：{key}")
            title, subtitle = titles[key]
            messages = p.chats.messages[key]
            options = [
                Option(question, lambda r=key, tid=tid: self._chat_quick_reply(lambda r=r, tid=tid: p.chats.reply(r, tid)))
                for tid, question in p.chats.available_topics(key)
            ] + list(llm_chat_option)
            return PhoneView(title, subtitle, "\n\n".join(f"{speaker}\n{body}" for speaker, body in messages), options, True)
        if page == "browser":
            system_options = [
                Option("英文免修線上申請表", lambda: self.go("form"), "線上系統 · 直接填寫申請", "表"),
                Option("校務資訊系統", lambda: self.go("card_system"), "線上系統 · 學生證掛失補發", "校"),
                Option("宿舍修繕系統", lambda: self.go("repair_home"), "線上系統 · 寢室報修與查詢", "修"),
            ]
            article_options = [
                Option(title, lambda topic=topic: self.go("article", topic),
                       "已閱讀 · 辦理說明" if self.knows(topic) else f"{subtitle}（選讀）", "網")
                for topic, (title, subtitle, _) in ARTICLES.items()
            ]
            return PhoneView("瀏覽器", "校內系統與生活指南", "可直接進入校內線上系統，需要時再查閱下方辦理說明。",
                             system_options + article_options)
        if page == "article":
            title, subtitle, body = ARTICLES[key]
            options = []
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
            def submit_form():
                msg = e.file_form(correct=self.exam == "ielts")
                self.show_result("申請表", msg, help_topic=None if e.form_filed else "english")
            return PhoneView("英文免修申請表", "校務服務 / 線上填寫",
                             f"姓名：{PROTAGONIST.name}（{PROTAGONIST.gender}）\n系級：{PROTAGONIST.department_grade}\n學號：{PROTAGONIST.student_id}\n申請項目：英文免修\n檢定類型："+
                             {None: "尚未選擇", "ielts": "IELTS 6.5", "toeic": "TOEIC 800"}[self.exam] +
                             "\n（可於個人資料或瀏覽器「英文免修申請」確認資格）", [
                *p.arrange("exam", [
                    Option("選擇 IELTS 6.5", lambda: self._exam("ielts")),
                    Option("選擇 TOEIC 800", lambda: self._exam("toeic")),
                ]),
                Option("確認送出申請表", submit_form),
            ])
        if page == "notifications":
            unread = sum(not n.read for n in p.notifications)
            opts = []
            if unread:
                opts.append(Option(f"全部標為已讀（{unread} 則）", self._mark_all_notifications_read, "一鍵清除所有未讀通知紅點", "讀"))
            opts.extend(
                Option(n.title, lambda index=index: self._notification(index),
                       ("已讀" if n.read else "未讀") + f" · 第 {n.time // 1440 + 1} 天 {n.time % 1440 // 60:02}:{n.time % 60:02}",
                       "獎" if n.badge else "鈴", unread=not n.read)
                for index, n in reversed(list(enumerate(p.notifications)))
            )
            return PhoneView("通知", f"{unread} 則未讀 · 所有通知會持續保留" if unread else "所有通知均已讀", "選取通知查看內容。", opts)
        if page == "wait":
            unread = sum(not n.read for n in p.notifications)
            wait_options = [
                Option("休息一小時", lambda: self._wait(60, "一小時"), "立即推進 60 分鐘遊戲時間"),
                Option("休息三小時", lambda: self._wait(180, "三小時"), "立即推進 180 分鐘遊戲時間"),
            ]
            if p.card.paid and not p.card.ready:
                def until_card():
                    before = len(p.notifications)
                    p.advance(max(0, p.card.ready_at - p.minutes))
                    new_notes = p.notifications[before:]
                    extra = f"（收到 {len(new_notes)} 則新通知）" if new_notes else ""
                    self.wait_feedback = f"已到領卡時間（{p.time_label}），請帶繳費收據到駐警隊發卡中心。{extra}"
                wait_options.append(Option("等到新學生證製作完成", until_card, "前往下一個工作日下午 13:00"))
            if unread:
                wait_options.append(Option(f"查看未讀通知（{unread} 則）", lambda: self.go("notifications"), "立即查看剛收到的通知", "鈴"))
            base_body = "寄件、製卡、教師回信與加簽審核需要遊戲內時間。你可以先處理其他待辦，或在這裡推進時間。"
            body = f"{self.wait_feedback}\n\n{base_body}" if self.wait_feedback else (
                f"{base_body}\n\n尚未確認送出的操作，會保留目前進度。"
            )
            return PhoneView("休息與等待", p.time_label, body, wait_options)
        if page == "guide":
            return PhoneView("操作說明", "基本操作與遊戲機制",
                             "【移動與視角】\n"
                             "WASD / 方向鍵：移動角色\n"
                             "空白鍵：移動中朝移動方向使出閃身步，靜止且附近沒有互動對象時左右交替閃身\n"
                             "M：開啟地圖並停下角色。滾輪縮放，方向鍵或滑鼠左鍵拖曳平移，M 或 Esc 關閉。\n\n"
                             "【oloo 滑板車】\n"
                             "在薄荷綠站牌旁停下，按空白鍵免費借車。只有道路或小徑能按 F 上車，騎到路外會逐漸降到步行速度。放開方向鍵滑行，按住空白鍵煞車。\n"
                             "站外按 F 下車保留，靠近後按 F 再騎，或按空白鍵牽車、放手。保留車可能被風吹走，校園內按 G 導航到保留車或最近的站，再按一次取消。\n"
                             "騎車和牽車都不能走階梯。騎車時不能閃身或進門。牽車進門會把車停在外面。到站按 F 下車或牽車按空白鍵還車。\n\n"
                             "【互動與出示物品】\n"
                             "停下後按空白鍵可與門、櫃檯、機器互動\n"
                             "B：開啟道具欄，A/D 選物品後按空白鍵出示或交付\n\n"
                             "【手機、個人資料與時間】\n"
                             "T：開啟／收起手機。首頁用 WASD 或方向鍵選圖示，在每排最左側按 A 或 ← 收起。\n"
                             "空白／Enter 確認。App 內用 W/S 選擇，A／←／Esc 返回，底部橫條回首頁。\n"
                             "P：開啟主角個人資料卡（姓名、學號、系級、學校與宿舍地址）\n"
                             "H：隨時開啟全螢幕操作指南\n"
                             "所有已開始的任務可同時進行，遊戲會自動存檔。")
        if page == "result":
            options = []
            if self.result_help in ARTICLES:
                topic = self.result_help
                options.append(Option("查看相關辦理說明", lambda topic=topic: self.go("article", topic), ARTICLES[topic][0]))
            options.append(Option("返回", self.back))
            return PhoneView(self.result[0], "", self.result[1], options)
        raise ValueError(f"未知的手機頁面：{page}")
