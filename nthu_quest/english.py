"""English exemption: explicit queries, shipping, printing and document review."""


class EnglishMission:
    def __init__(self):
        self.known = set()
        self.family = "new"
        self.dispatch_at = None
        self.arrival_at = None
        self.form_filed = False
        self.printer_loaded = False
        self.printed = False
        self.checked = set()
        self.accepted = False
        self.messages = [("家人", "成績單正本放在家裡，需要的話跟我們說。")]

    def say(self, speaker, message):
        self.messages.append((speaker, message))

    def request_photo(self):
        self.say("我", "可以先拍一張英檢成績單給我嗎？")
        self.say("家人", "可以，但照片不能代替申請所需的正本。確認文件規定後，也可以請我們寄正本。")
        return "已收到家人回覆，可以重新選擇寄送正本。"

    def request_original(self):
        if self.family != "new":
            return "已經提出寄件需求，可在對話中查看進度。"
        self.family = "address"
        self.say("我", "請幫我寄出 IELTS 成績單正本，我要辦英文免修。")
        self.say("家人", "好，請給我們收件姓名、學號、宿舍和寢室資料。")
        return "請回覆完整收件資料。"

    def send_address(self, progress, complete=True):
        if self.family != "address":
            return "目前沒有等待確認的收件資料。"
        if not complete:
            self.say("我", "寄到清華大學就好了。")
            self.say("家人", "還需要你的姓名、學號、禮齋和寢室資料，才能正確寄送。")
            return "收件資料不完整，請重新回覆。"
        self.say("我", "傳送我的收件姓名、學號，以及禮齋一樓 103 室的收件資料。")
        self.say("家人", "收到！已找到 IELTS 6.5 成績單正本，整理好就幫你寄出。")
        self.family = "packing"
        self.dispatch_at = progress.minutes+20
        self.arrival_at = progress.minutes+80
        return "家人開始準備寄件。你可以先做其他事，或在手機推進遊戲時間。"

    def tick(self, progress):
        if self.family == "packing" and progress.minutes >= self.dispatch_at:
            self.family = "shipped"
            self.say("家人", "成績單正本已寄出，收到包裹通知後再去領取。")
            progress.notify("家人傳來訊息", "IELTS 成績單正本已寄出。")
        if self.family == "shipped" and progress.minutes >= self.arrival_at:
            self.family = "arrived"
            progress.notify("宿舍包裹到貨", "成績單包裹已到，請先查詢包裹領取資訊。")

    def read(self, topic):
        self.known.add(topic)

    def file_form(self, correct=True):
        if "english" not in self.known:
            return "請先閱讀英文免修申請說明，再進入申請表。"
        if self.form_filed:
            return "線上資料已送出，可到圖書館列印，不需要重送。"
        if not correct:
            return "檢定類型不符。請將檢定改為 IELTS 6.5，再確認送出。"
        self.form_filed = True
        return "申請資料已送出。接著取得成績單正本，並到圖書館影印及列印。"

    def collect(self, progress):
        if self.family == "collected":
            return "包裹已領取，成績單正本就在道具欄。"
        if "parcel" not in self.known:
            return "請先用手機查詢宿舍包裹領取方式。"
        if self.family != "arrived":
            return "目前沒有可領取的包裹。寄出及到貨時，手機會通知你。"
        if not progress.require_student_card("領取成績單包裹"):
            return "學生證遺失，需要先補發再核對身分領包裹。"
        self.family = "collected"
        progress.inventory.add("ielts_original")
        progress.advance(5)
        progress.notify("包裹已領取", "取得 IELTS 成績單正本，學生證已歸還。")
        return "身分核對完成，已領到成績單正本；學生證保留在道具欄。"

    def load_printer(self, progress):
        if self.printed:
            return "所需文件已影列印完成，不需要再次付費。"
        if "printing" not in self.known:
            return "請先用手機查詢圖書館影列印服務。"
        if not self.form_filed:
            return "請先在手機瀏覽器填妥並送出英文免修申請表。"
        if "ielts_original" not in progress.inventory:
            return "需要先取得成績單正本。"
        self.printer_loaded = True
        return "已放妥成績單並找到申請表。請出示電子票證，確認支付影列印費 2 元。"

    def print_documents(self, progress):
        if self.printed:
            return "文件已印好，不會重複扣除影列印費。"
        if not self.printer_loaded or not self.form_filed or "ielts_original" not in progress.inventory:
            return "請先出示成績單正本，準備好影列印內容。"
        if "transit_card" not in progress.inventory or progress.transit < 2:
            return "電子票證餘額不足 2 元，尚未扣款或列印。"
        progress.transit -= 2
        progress.inventory.add("ielts_copy")
        progress.inventory.add("english_form")
        self.printed = True
        progress.advance(5)
        progress.notify("免修文件備齊", "已取得成績單影本與申請單，請到綜二 R206 正式交件。")
        return "已支付 2 元，取得成績單影本及申請單；成績單正本與電子票證已取回。"

    def submit(self, progress, item):
        if self.accepted:
            return "英文免修已正式受理，正在審查中。受理回條可在道具欄查看。"
        if "english" not in self.known:
            return "請先透過手機查詢英文免修的辦理方式與所需文件。"
        if not progress.require_student_card("英文免修正式交件"):
            return "需要先補發學生證；已備妥的正本、影本與申請單都會保留。"
        required = ("student_card", "ielts_original", "ielts_copy", "english_form")
        missing = [progress.item_label(name) for name in required if name not in progress.inventory]
        if missing:
            return "文件尚未備齊，還需要："+"、".join(missing)+"。已準備的文件會保留。"
        if item not in required:
            return "這項物品不是免修申請文件，請出示學生證、成績單正本與影本，以及申請單。"
        if item not in progress.inventory:
            return "這項物品不在道具欄。"
        self.checked.add(item)
        remaining = [progress.item_label(name) for name in required if name not in self.checked]
        if remaining:
            return f"已檢核{progress.item_label(item)}。接著請出示："+"、".join(remaining)+"。"
        # Commit the submission as one transaction after every document is checked.
        progress.inventory.remove("ielts_copy")
        progress.inventory.remove("english_form")
        progress.inventory.add("english_receipt")
        self.accepted = True
        progress.advance(10)
        progress.notify("英文免修正式受理", "成績單正本與學生證已歸還；申請審查中，受理回條已放入道具欄。")
        return "申請已正式受理！已繳交影本與申請單，正本與學生證歸還。取得受理回條，目前審查中。"

    @property
    def waiting(self):
        return self.family in {"packing", "shipped"} and not self.accepted

    def objective(self):
        if self.accepted:
            return "英文免修申請已正式受理，審查中。"
        if "english" not in self.known:
            return "先確認英文免修需要哪些文件，以及辦理地點。"
        if self.family == "new":
            return "開啟通訊，請家人寄送 IELTS 成績單正本。"
        if self.family == "address":
            return "回覆家人完整的收件資料。"
        if self.family in {"packing", "shipped"}:
            if not self.form_filed:
                return "等待寄件／到貨，同時可以填寫線上申請表。"
            return "等待包裹到貨；可以處理其他任務或推進遊戲時間。"
        if self.family == "arrived":
            return ("到禮齋二區服務中心，出示學生證領包裹。" if "parcel" in self.known else
                    "包裹已到，先查詢宿舍包裹領取資訊。")
        if not self.form_filed:
            return "在手機瀏覽器填寫並送出英文免修申請表。"
        if not self.printed:
            return ("到圖書館 1F，出示正本並用電子票證支付 2 元影列印。" if "printing" in self.known else
                    "查詢圖書館影列印服務，準備申請文件。")
        return "到綜二 R206，逐一出示學生證、正本、影本及申請單。"
