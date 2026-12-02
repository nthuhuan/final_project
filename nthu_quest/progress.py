"""Shared possessions, money and a journal independent of navigation selection."""
from dataclasses import dataclass
from enum import Enum

from .quest import FirstQuest, ATMQuest, NotebookQuest
from .english import EnglishMission
from .course import EnrollmentMission, LECTURE, AFTER_CLASS_STORY
from .student_card import StudentCardMission
from .dorm import DormRepairMission
from .profile import PROTAGONIST


class Status(Enum):
    ACTIVE = "進行中"
    BLOCKED = "暫時受阻"
    WAITING = "等待中"
    COMPLETE = "已完成"


ITEMS = {
    "student_card": ("學生證", f"{PROTAGONIST.name}（{PROTAGONIST.gender} · {PROTAGONIST.department_grade} · 學號 {PROTAGONIST.student_id}）的清大學生證，校園門禁與身分核對使用。"),
    "bank_card": ("金融卡", "可用於郵局 ATM 提款。"),
    "transit_card": ("電子票證", "可用於圖書館影列印等小額感應付款。"),
    "cash": ("現金", "隨身攜帶的現金。"),
    "notebook": ("筆記本", "水木書苑的橫線筆記本，售價 60 元。"),
    "ielts_original": ("英檢成績單正本", "IELTS 6.5 正式成績單正本。"),
    "ielts_copy": ("英檢成績單影本", "已影印完成的 IELTS 成績單影本。"),
    "english_form": ("英文免修申請單", "已列印完成的英文免修申請單。"),
    "english_receipt": ("英文免修受理回條", "語言中心核發的受理回條，申請審查中。"),
    "card_payment_receipt": ("補卡繳費收據", "已繳 200 元補卡費的收據，領取新卡時核對用。"),
    "repair_receipt": ("宿舍報修受理回條", "禮齋 103 室日光燈報修回條；出示可重看完整紀錄。"),
}


class Inventory:
    def __init__(self, items=()):
        self.items = []
        self.index = 0
        self._window_offset = 0
        for item in items:
            self.add(item)

    def __contains__(self, item):
        return item in self.items

    @property
    def selected(self):
        return self.items[self.index] if self.items else None

    def add(self, item):
        if item not in ITEMS:
            raise ValueError(f"未知的物品：{item}")
        if item not in self.items:
            self.items.append(item)

    def remove(self, item):
        if item not in self.items:
            return False
        selected = self.selected
        self.items.remove(item)
        self.index = (self.items.index(selected) if selected in self.items else
                      min(self.index, max(0, len(self.items)-1)))
        return True

    def move(self, delta):
        if self.items:
            self.index = (self.index+delta) % len(self.items)

    def select(self, item):
        if item not in self.items:
            return False
        self.index = self.items.index(item)
        return True

    def window(self, visible):
        """Return the visible start index with 1-item lookahead so off-screen items appear early."""
        total = len(self.items)
        if total <= 0 or visible <= 0 or total <= visible:
            self._window_offset = 0
            return 0
        idx = min(max(0, self.index), total - 1)
        offset = self._window_offset
        margin = 1 if visible >= 3 else 0
        if idx > offset + visible - 1 - margin:
            offset = idx - (visible - 1 - margin)
        elif idx < offset + margin:
            offset = idx - margin
        offset = max(0, min(total - visible, offset))
        self._window_offset = offset
        return offset

    def scroll_window_to(self, target_offset, visible):
        """Scroll inventory window directly to target_offset while keeping index in lookahead bounds."""
        total = len(self.items)
        if total <= 0 or visible <= 0 or total <= visible:
            self._window_offset = 0
            return 0
        max_offset = total - visible
        new_offset = max(0, min(max_offset, int(target_offset)))
        self._window_offset = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        if self.index < lo:
            self.index = lo
        elif self.index > hi:
            self.index = hi
        return new_offset

    def scroll_window(self, delta, visible):
        """Shift inventory window by delta slots and advance selection along with it."""
        total = len(self.items)
        if total <= 0 or visible <= 0 or total <= visible:
            return 0
        current = self.window(visible)
        max_offset = total - visible
        new_offset = max(0, min(max_offset, current + delta))
        self._window_offset = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        idx = max(0, min(total - 1, self.index + delta))
        self.index = max(lo, min(hi, idx))
        return new_offset


@dataclass(frozen=True)
class TaskView:
    id: str
    title: str
    status: Status
    objective: str
    detail: str = ""


@dataclass
class Notification:
    time: int
    title: str
    body: str
    read: bool = False


class CampusChats:
    """Everyday campus contacts so messaging feels like a real student phone."""

    TOPICS = {
        "roommates": (
            ("checkin", "我已經搬進來了，謝謝！", "室友阿翰", "太好了！開學這幾天應該都很忙，有空晚上再一起去小吃部或夜市吃宵夜。"),
            ("parcel", "順便問一下，宿舍包裹要怎麼領？", "室友小凱", "包裹送到禮齋一樓二區服務中心後會有通知，帶著學生證去櫃檯核對就可以領囉。"),
        ),
        "senior": (
            ("chinese", "學長，中文課加簽有什麼要注意的嗎？", "直屬學長", "先去第一堂課旁聽了解規則，寄加簽信時記得自我介紹、寫清楚課名和修課動機，禮貌很重要！老師回信同意後還要去加簽系統送出申請。"),
            ("shop", "校內買文具和領現金要去哪裡比較方便？", "直屬學長", "風雲樓 1F 的水木書苑可以買筆記本跟文具；如果要領現金，郵局旁邊就有 ATM。"),
            ("library", "旺宏館圖書館印東西需要帶什麼嗎？", "直屬學長", "進圖書館要刷學生證，一樓有自助影列印機，影印文件跟列印都可以用電子票證感應付費。"),
        ),
        "campus_group": (
            ("ack", "收到，謝謝學長姐提醒！", "系學會幹部", "開學第一週加油！有任何校園問題都歡迎再問。"),
        ),
    }

    def __init__(self):
        self.messages = {
            "roommates": [
                ("室友阿翰", "嗨！你已經到禮齋 103 了嗎？左下角靠窗那張 2 床書桌留給你喔。"),
                ("室友小凱", "對了，我們寢室的日光燈這幾天開關時偶爾會閃一下，希望不要突然罷工哈哈。"),
            ],
            "senior": [
                ("直屬學長", "歡迎來到清大！開學第一週通常最混亂，加簽、校園設施或生活上有問題都可以問我。"),
            ],
            "campus_group": [
                ("系學會幹部", "【開學週提醒】各門課這週陸續開課，想加簽的同學記得準時去旁聽並留意老師的加簽規定！"),
                ("系學會幹部", "各項手續如果不確定流程，手機瀏覽器也有整理好的校園說明可以查喔。"),
            ],
        }
        self.used = set()
        self.lamp_noted = False
        self.repair_noted = False

    def reply(self, room, topic_id):
        key = f"{room}:{topic_id}"
        for tid, question, speaker, answer in self.TOPICS.get(room, ()):
            if tid == topic_id:
                if key in self.used:
                    return "這個話題剛剛已經聊過囉。"
                self.used.add(key)
                self.messages[room].append(("我", question))
                self.messages[room].append((speaker, answer))
                return f"已收到{speaker}回覆。"
        return "目前沒有可傳送的訊息。"

    def available_topics(self, room):
        return [(tid, question) for tid, question, _, _ in self.TOPICS.get(room, ())
                if f"{room}:{tid}" not in self.used]

    def note_lamp_broken(self):
        if not self.lamp_noted:
            self.lamp_noted = True
            self.messages["roommates"].append(("室友小凱", "欸剛剛聽說我們寢室日光燈真的不會亮了……看來要上宿舍修繕系統報修一下。"))

    def note_repair_submitted(self):
        if not self.repair_noted:
            self.repair_noted = True
            self.messages["roommates"].append(("室友阿翰", "感謝幫忙報修！希望工務這兩天很快就會來換燈管。"))


class Progress:
    """Owns world state; tracking a task never enables or disables its actions."""

    def __init__(self, first=None, atm=None, notebook=None):
        self.first = first if first is not None else FirstQuest()
        self.atm = atm if atm is not None else ATMQuest()
        self.notebook = notebook if notebook is not None else NotebookQuest()
        self._init_world()
        # Keep explicit preview/injected quest states internally consistent.
        if self.first.completed:
            self.started.update(("notebook", "enrollment"))
        if self.atm.completed:
            self.started.add("atm")
            self.cash, self.bank = 500, 500
            self.inventory.add("cash")
        if self.notebook.has_notebook:
            self.started.add("notebook")
            self.inventory.add("notebook")

    def _init_world(self):
        self.inventory = Inventory(("student_card", "bank_card", "transit_card"))
        self.cash, self.bank, self.transit = 0, 1000, 10
        self.minutes = 9*60
        self.started = {"campus", "english"}
        self.tracked = "campus"
        self.resume_after_atm = None
        self.resume_after_card = None
        self.notifications = []
        self.english = EnglishMission()
        self.enrollment = EnrollmentMission()
        self.card = StudentCardMission()
        self.repair = DormRepairMission()
        self.chats = CampusChats()
        self.ending_available = False
        self.return_home_notified = False
        self.finished = False
        self.guide_seen = False
        self.notify(
            "開學第一天 · 禮齋 103",
            f"{PROTAGONIST.name}（{PROTAGONIST.department_grade}，學號 {PROTAGONIST.student_id}），歡迎來到{PROTAGONIST.school_name}（{PROTAGONIST.school_address}）！"
            f"剛搬進{PROTAGONIST.dorm_short}（左下角 {PROTAGONIST.dorm_bed} 床），開學要先處理中文課旁聽與加簽、英文免修等校園待辦，全部忙完再回書桌整理校園生活紀錄。",
        )

    @property
    def time_label(self):
        day, minute = divmod(self.minutes, 24*60)
        hour, minute = divmod(minute, 60)
        return f"第 {day+1} 天 {hour:02}:{minute:02}"

    def advance(self, minutes=15):
        if minutes < 0:
            raise ValueError("遊戲時間不能倒退。")
        self.minutes += minutes
        self.english.tick(self)
        self.enrollment.tick(self)
        self.card.tick(self)

    def schedule_card_loss(self, delay=None):
        if delay is None:
            import random
            delay = random.SystemRandom().randint(1, 240)
        if delay < 0:
            raise ValueError("遺失時間不可早於現在。")
        if not self.card.lost:
            self.card.loss_at = self.minutes+delay

    @property
    def has_student_card(self):
        return "student_card" in self.inventory and (not self.card.lost or self.card.completed)

    @property
    def has_unpaid_notebook(self):
        return self.notebook.has_notebook and not self.notebook.completed

    def require_student_card(self, context, task="english"):
        if self.has_student_card:
            return True
        if not self.card.lost:
            self.card.lose(self)
        if task and task in self.started and self.task(task).status != Status.COMPLETE:
            self.card.blocked[task] = context
            if self.tracked == task:
                self.resume_after_card = task
                self.tracked = "card"
        return False

    def notify(self, title, body):
        self.notifications.append(Notification(self.minutes, title, body))

    def activate(self, task):
        if task not in {"campus", "atm", "notebook", "english", "enrollment", "card", "repair"}:
            raise ValueError(f"未知的任務：{task}")
        if task not in self.started:
            self.started.add(task)
            view = self.task(task)
            self.notify(f"新增任務：{view.title}", view.objective)

    def track(self, task):
        if task not in self.started:
            return False
        self.tracked = task
        self.resume_after_atm = None
        self.resume_after_card = None
        return True

    def task(self, task):
        if task == "repair":
            return TaskView(task, "宿舍燈具報修", Status.COMPLETE if self.repair.completed else Status.ACTIVE,
                            self.repair.objective(), "禮齋一樓 103 室，主角使用左下角的 2 床書桌；取得受理紀錄即完成，不必等燈修好。")
        if task == "card":
            return TaskView(task, "學生證遺失與補發",
                            Status.COMPLETE if self.card.completed else
                            Status.WAITING if self.card.paid and not self.card.ready else
                            Status.BLOCKED if self.card.reported and not self.card.paid and self.cash < 200 else Status.ACTIVE,
                            "現金不足 200 元，先到郵局 ATM 領錢，再回行政大樓繳費。" if self.card.reported and not self.card.paid and self.cash < 200 else
                            self.card.objective(), "補發費 200 元，製卡需一個工作天；領新卡才完成任務。")
        if task == "enrollment":
            mission = self.enrollment
            return TaskView(task, "中文課加簽",
                            Status.COMPLETE if mission.confirmed else
                            Status.WAITING if mission.waiting else Status.ACTIVE,
                            mission.objective(),
                            "收到教師同意後仍須正式申請；確認中文課加入課表才算完成。")
        if task == "english":
            mission = self.english
            if not mission.accepted and task in self.card.blocked and not self.has_student_card:
                return TaskView(task, "申請英文免修", Status.BLOCKED,
                                self.card.blocked[task]+"需要學生證，請先完成掛失與補發。", "已領取及列印的文件會保留。")
            return TaskView(task, "申請英文免修",
                            Status.COMPLETE if mission.accepted else
                            Status.WAITING if mission.waiting and mission.form_filed else Status.ACTIVE,
                            mission.objective(),
                            "已取得的文件會保留；學生證遺失時可先補發再續辦。" if not mission.accepted else
                            "正式受理為本任務完成條件；申請仍在審查中。")
        if task == "campus":
            return TaskView(task, self.first.title,
                            Status.COMPLETE if self.first.completed else Status.ACTIVE,
                            self.first.completion_message if self.first.completed else
                            f"回到劉炯朗館 125，繼續聽第 {self.first.lesson_index+1} 段課程說明。" if self.first.lesson_index else
                            self.first.objective,
                            "主角尚未選上這門課，先來旁聽。聽完第一堂的規則、作業評量與加簽方式後，才會新增課後待辦。")
        if task == "atm":
            return TaskView(task, self.atm.title,
                            Status.COMPLETE if self.atm.completed else Status.ACTIVE,
                            "已提領 500 元" if self.atm.completed else "到郵局 ATM，出示金融卡並確認提領 500 元。",
                            "這項任務只需完成一次，現金可以共用。")
        if task == "notebook":
            needs_cash = not self.notebook.completed and self.cash < 60 and (
                self.notebook.has_notebook or "atm" in self.started
            )
            return TaskView(
                task, self.notebook.title,
                Status.COMPLETE if self.notebook.completed else
                Status.BLOCKED if needs_cash else Status.ACTIVE,
                "已付款並取得筆記本" if self.notebook.completed else
                "現金不足 60 元，先到郵局 ATM 領錢再回來購買。" if needs_cash else
                self.notebook.objective,
                "中文課下課後，決定到風雲樓 1F 水木書苑買本筆記本（售價 60 元）。",
            )
        raise ValueError(f"未知的任務：{task}")

    def tasks(self):
        return [self.task(task) for task in ("campus", "english", "notebook", "enrollment", "atm", "card", "repair") if task in self.started]

    @property
    def ready_to_return_home(self):
        """All non-repair tasks are complete, so guide the player back to dorm 103."""
        if self.ending_available or self.finished or self.repair.broken:
            return False
        pre_repair = ("campus", "english", "notebook", "enrollment", "atm", "card")
        return all(task in self.started and self.task(task).status == Status.COMPLETE for task in pre_repair)

    def check_completion(self):
        # Safeguard: if a random card loss was scheduled and all 5 regular tasks are done, trigger it now.
        if (self.card.loss_at is not None and not self.card.lost and
                all(task in self.started and self.task(task).status == Status.COMPLETE
                    for task in ("campus", "english", "notebook", "enrollment", "atm"))):
            self.card.lose(self)
        if self.ready_to_return_home and not self.return_home_notified:
            self.return_home_notified = True
            self.notify("待辦告一段落", "校內待辦都處理得差不多了！回禮齋 103 室左下角 2 床書桌休息並整理校園生活紀錄吧。")
        if not self.ending_available and len(self.tasks()) == 7 and all(t.status == Status.COMPLETE for t in self.tasks()):
            self.ending_available = True
            self.notify("校園生活待辦完成", "七項待辦都完成了！回禮齋 103 室，在左下角自己的書桌整理校園生活紀錄。")
        return self.ending_available

    def finish(self):
        if not self.check_completion():
            return False
        self.finished = True
        return True

    def life_record(self):
        return (f"主角：{PROTAGONIST.summary_line}\n"
                f"住址：{PROTAGONIST.shipping_address}（{PROTAGONIST.dorm_bed} 床）\n\n"
                "旁聽中文課：聽完規則、作業評量與加簽說明。\n"
                "英文免修：正式受理，等待審查。\n"
                "學生證：完成掛失、繳費與領取新卡。\n"
                "ATM：提領 500 元。\n筆記本：支付 60 元，已放入道具欄。\n"
                "中文課加簽：已確認加入課表。\n"
                "宿舍報修：已受理，日光燈等待維修。\n\n"
                f"現金 {self.cash} 元／銀行 {self.bank} 元／電子票證 {self.transit} 元。")

    def acknowledge_class(self, scene, expected_segment):
        if not self.first.acknowledge(scene, expected_segment):
            return False
        self.advance(10)
        if self.first.completed:
            self.activate("notebook")
            self.activate("enrollment")
            self.notify("中文課下課了", AFTER_CLASS_STORY)
        return True

    def pickup_notebook(self):
        if "notebook" not in self.started:
            return "這項待辦尚未開始。"
        if self.notebook.has_notebook:
            return "已經拿了一本筆記本。"
        self.notebook.has_notebook = True
        self.inventory.add("notebook")
        if self.cash < 60 and not self.atm.completed:
            self.activate("atm")
        return "拿取了一本筆記本（售價 60 元），已放入道具欄。"

    def return_notebook(self):
        if self.notebook.completed:
            return "筆記本已結帳，不需要放回原位。"
        if not self.notebook.has_notebook:
            return "目前沒有未結帳的筆記本需要放回。"
        self.notebook.has_notebook = False
        self.inventory.remove("notebook")
        return "已將筆記本放回書架原位。"

    def buy_notebook(self):
        if self.notebook.completed:
            return "筆記本已結帳，不會重複付款。"
        if "notebook" not in self.started or "notebook" not in self.inventory:
            return "請先從書架拿取筆記本。"
        if self.cash < 60:
            self.activate("atm")
            if self.tracked == "notebook":
                self.resume_after_atm = "notebook"
                self.tracked = "atm"
            return "這本 60 元喔，你身上現金好像不夠耶。\n（看來得先去郵局 ATM 領錢——已新增 ATM 領錢待辦）"
        self.cash -= 60
        self.notebook.completed = True
        self.advance(5)
        self.notify("購買筆記本完成", "已支付 60 元，買到了上課用的筆記本。")
        return "收你 60 元，謝謝光臨！筆記本放進你的道具欄囉。"

    def withdraw(self):
        if self.atm.completed:
            return "已提領過 500 元，不會重複提款。"
        if "atm" not in self.started or "bank_card" not in self.inventory:
            return "請先確認現金需求，並出示金融卡。"
        if self.bank < 500:
            return "銀行餘額不足，沒有扣款。"
        self.bank -= 500
        self.cash += 500
        self.inventory.add("cash")
        self.atm.completed = True
        self.advance(5)
        self.notify("ATM 領錢完成", "已取得 500 元現金，可以返回需要現金的地方。")
        if self.resume_after_atm:
            self.tracked = self.resume_after_atm
            self.resume_after_atm = None
            self.notify(
                "可以繼續原任務",
                "已有足夠現金，回行政大樓繳交補卡費。" if self.tracked == "card" else
                ("已有足夠現金，回水木書苑櫃檯完成付款。" if self.notebook.has_notebook else
                 "已有足夠現金，回水木書苑拿取筆記本並到櫃檯付款。"),
            )
        return "提款成功：500 元。金融卡已取回，現金放入道具欄。"

    def item_label(self, item):
        if item == "student_card" and self.card.completed:
            return "新學生證"
        if item == "notebook" and not self.notebook.completed:
            return "筆記本（未結帳）"
        if item == "cash":
            return f"現金 {self.cash} 元"
        if item == "transit_card":
            return f"電子票證 {self.transit} 元"
        return ITEMS[item][0]

    def reset(self):
        for quest in (self.first, self.atm, self.notebook):
            quest.reset()
        self._init_world()
