"""Shared possessions, money and a journal independent of navigation selection."""
from dataclasses import dataclass
from enum import Enum

from .quest import FirstQuest, ATMQuest, NotebookQuest
from .english import EnglishMission
from .course import EnrollmentMission, LECTURE, AFTER_CLASS_STORY
from .student_card import StudentCardMission
from .dorm import DormRepairMission
from .profile import PROTAGONIST
from .achievements import ACHIEVEMENTS
from .settings import DEFAULT_REAL_SECONDS_PER_GAME_MINUTE


# Display order in the phone; every task id in the game comes from here.
TASK_IDS = ("campus", "english", "notebook", "enrollment", "atm", "card", "repair")
# The lamp only breaks back in room 103, so these lead the player home first.
PRE_REPAIR_TASKS = tuple(task for task in TASK_IDS if task != "repair")
# A scheduled card loss happens no later than finishing these.
CORE_TASKS = ("campus", "english", "notebook", "enrollment", "atm")
STARTING_CASH, STARTING_BANK, STARTING_TRANSIT = 0, 1000, 10
STARTING_MONEY = STARTING_CASH + STARTING_BANK + STARTING_TRANSIT


CHAT_ROOM_TITLES = {
    "roommates": "禮齋 103 室友群",
    "senior": "直屬學長",
    "family": "家人",
    "campus_group": "系上新生通知群",
}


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
    badge: str = ""  # achievement id when the notice announces an unlock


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

    def __init__(self, on_message=lambda: None):
        self.on_message = on_message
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
                self.on_message()
                return f"已收到{speaker}回覆。"
        return "目前沒有可傳送的訊息。"

    def available_topics(self, room):
        return [(tid, question) for tid, question, _, _ in self.TOPICS.get(room, ())
                if f"{room}:{tid}" not in self.used]

    def note_lamp_broken(self):
        if not self.lamp_noted:
            self.lamp_noted = True
            self.messages["roommates"].append(("室友小凱", "欸剛剛聽說我們寢室日光燈真的不會亮了……看來要上宿舍修繕系統報修一下。"))
            self.on_message()

    def note_repair_submitted(self):
        if not self.repair_noted:
            self.repair_noted = True
            self.messages["roommates"].append(("室友阿翰", "感謝幫忙報修！希望工務這兩天很快就會來換燈管。"))
            self.on_message()


class Progress:
    """Owns world state; tracking a task never enables or disables its actions."""

    def __init__(self, first=None, atm=None, notebook=None):
        self.real_seconds_per_game_minute = DEFAULT_REAL_SECONDS_PER_GAME_MINUTE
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
        self.cash, self.bank, self.transit = STARTING_CASH, STARTING_BANK, STARTING_TRANSIT
        self.minutes = 9*60
        self.started = {"campus", "english"}
        self.tracked = "campus"
        self.resume_after_atm = None
        self.resume_after_card = None
        self.notifications = []
        self.phone_alert_pending = False
        self.english = EnglishMission(on_message=self.signal_phone_message)
        self.enrollment = EnrollmentMission()
        self.card = StudentCardMission()
        self.repair = DormRepairMission()
        self.chats = CampusChats(on_message=self.signal_phone_message)
        self.ending_available = False
        self.return_home_notified = False
        self.finished = False
        self.guide_seen = False
        # 0 keeps authored option order (tests, previews, old saves); a new
        # game picks a seed so the right answer is not always listed first.
        self.choice_seed = 0
        self.completed_at = {}  # task id -> game minute it was first seen complete
        self.achievements = set()  # unlocked achievement ids
        self.visited = set()  # ids from places.PLACES the player has been to
        self.sidesteps = 0
        self.notify(
            "開學第一天 · 禮齋 103",
            f"{PROTAGONIST.name}（{PROTAGONIST.department_grade}，學號 {PROTAGONIST.student_id}），歡迎來到{PROTAGONIST.school_name}（{PROTAGONIST.school_address}）！"
            f"剛搬進{PROTAGONIST.dorm_short}（左下角 {PROTAGONIST.dorm_bed} 床），開學要先處理中文課旁聽與加簽、英文免修等校園待辦，全部忙完再回書桌整理校園生活紀錄。",
        )

    @staticmethod
    def clock_label(minutes):
        day, minute = divmod(minutes, 24*60)
        hour, minute = divmod(minute, 60)
        return f"第 {day+1} 天 {hour:02}:{minute:02}"

    @property
    def time_label(self):
        return self.clock_label(self.minutes)

    def advance_elapsed(self, seconds):
        """Consume accumulated real seconds and return the unused fraction of a game minute."""
        # Avoid losing a tick to floating-point drift when adding frame milliseconds.
        rate = self.real_seconds_per_game_minute
        minutes = int(round(seconds / rate, 12))
        if minutes:
            self.advance(minutes)
        return round(seconds - minutes * rate, 9)

    def advance(self, minutes):
        if minutes < 0:
            raise ValueError("遊戲時間不能倒退。")
        target = self.minutes + minutes
        # Long frames, offline time and phone rests can cross multiple deadlines.
        deadlines = (self.english.dispatch_at, self.english.arrival_at,
                     self.enrollment.reply_at, self.enrollment.review_at,
                     self.card.loss_at, self.card.ready_at)
        milestones = {t for t in deadlines if t is not None and self.minutes < t < target}
        for minute in sorted(milestones) + [target]:
            self.minutes = minute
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

    def arrange(self, key, items):
        """Answer choices in a per-game order that stays the same for this save."""
        items = list(items)
        if self.choice_seed:
            import random
            random.Random(f"{self.choice_seed}:{key}").shuffle(items)
        return items

    def detour_to_atm(self, task):
        """Short of cash: add the shared ATM task and, if `task` was guided, guide to the ATM first."""
        self.activate("atm")
        if self.tracked == task:
            self.resume_after_atm = task
            self.tracked = "atm"

    def signal_phone_message(self):
        # One alert for a batch of arrivals (e.g. after resting or loading).
        # Saved chat history is restored directly and never sets this flag.
        self.phone_alert_pending = True

    def notify(self, title, body, badge="", *, incoming=False):
        self.notifications.append(Notification(self.minutes, title, body, badge=badge))
        if incoming:
            self.signal_phone_message()

    def activate(self, task):
        if task not in TASK_IDS:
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
        view = getattr(self, f"_view_{task}", None) if task in TASK_IDS else None
        if view is None:
            raise ValueError(f"未知的任務：{task}")
        return view()

    def _view_repair(self):
        return TaskView("repair", "宿舍燈具報修", Status.COMPLETE if self.repair.completed else Status.ACTIVE,
                        self.repair.objective(), "禮齋一樓 103 室，主角使用左下角的 2 床書桌；取得受理紀錄即完成，不必等燈修好。")

    def _view_card(self):
        card = self.card
        short_of_cash = card.reported and not card.paid and self.cash < 200
        return TaskView("card", "學生證遺失與補發",
                        Status.COMPLETE if card.completed else
                        Status.WAITING if card.paid and not card.ready else
                        Status.BLOCKED if short_of_cash else Status.ACTIVE,
                        "現金不足 200 元，先到郵局 ATM 領錢，再回行政大樓繳費。" if short_of_cash else card.objective(),
                        "補發費 200 元，製卡需一個工作天；領新卡才完成任務。")

    def _view_enrollment(self):
        mission = self.enrollment
        return TaskView("enrollment", "中文課加簽",
                        Status.COMPLETE if mission.confirmed else
                        Status.WAITING if mission.waiting else Status.ACTIVE,
                        mission.objective(),
                        "收到教師同意後仍須正式申請；確認中文課加入課表才算完成。")

    def _view_english(self):
        mission = self.english
        if not mission.accepted and "english" in self.card.blocked and not self.has_student_card:
            return TaskView("english", "申請英文免修", Status.BLOCKED,
                            self.card.blocked["english"]+"需要學生證，請先完成掛失與補發。", "已領取及列印的文件會保留。")
        return TaskView("english", "申請英文免修",
                        Status.COMPLETE if mission.accepted else
                        Status.WAITING if mission.waiting and mission.form_filed else Status.ACTIVE,
                        mission.objective(),
                        "已取得的文件會保留；學生證遺失時可先補發再續辦。" if not mission.accepted else
                        "正式受理為本任務完成條件；申請仍在審查中。")

    def _view_campus(self):
        first = self.first
        return TaskView("campus", first.title,
                        Status.COMPLETE if first.completed else Status.ACTIVE,
                        first.completion_message if first.completed else
                        f"回到劉炯朗館 125，繼續聽第 {first.lesson_index+1} 段課程說明。" if first.lesson_index else
                        first.objective,
                        "主角尚未選上這門課，先來旁聽。聽完第一堂的規則、作業評量與加簽方式後，才會新增課後待辦。")

    def _view_atm(self):
        return TaskView("atm", self.atm.title,
                        Status.COMPLETE if self.atm.completed else Status.ACTIVE,
                        "已提領 500 元" if self.atm.completed else "到郵局 ATM，出示金融卡並確認提領 500 元。",
                        "這項任務只需完成一次，現金可以共用。")

    def _view_notebook(self):
        notebook = self.notebook
        needs_cash = not notebook.completed and self.cash < 60 and (
            notebook.has_notebook or "atm" in self.started
        )
        return TaskView(
            "notebook", notebook.title,
            Status.COMPLETE if notebook.completed else
            Status.BLOCKED if needs_cash else Status.ACTIVE,
            "已付款並取得筆記本" if notebook.completed else
            "現金不足 60 元，先到郵局 ATM 領錢再回來購買。" if needs_cash else
            notebook.objective,
            "中文課下課後，決定到風雲樓 1F 水木書苑買本筆記本（售價 60 元）。",
        )

    def tasks(self):
        return [self.task(task) for task in TASK_IDS if task in self.started]

    def phone_step(self, task=None):
        """Where on the phone the next step of `task` (default: tracked) happens, or None if it is on foot."""
        task = self.tracked if task is None else task
        if task not in self.started or self.task(task).status == Status.COMPLETE:
            return None
        if task == "enrollment":
            m = self.enrollment
            if m.approved or (m.consent and m.consent_read):
                return "加簽系統"
            if m.waiting:
                return None
            return "Email"
        if task == "english":
            e = self.english
            if e.family in {"new", "address"}:
                return "通訊 → 家人"
            if not e.form_filed and e.family in {"packing", "shipped", "collected"}:
                return "瀏覽器 → 英文免修線上申請表"
            return None
        if task == "card":
            return "瀏覽器 → 校務資訊系統" if not self.card.reported else None
        if task == "repair":
            return "瀏覽器 → 宿舍修繕系統"
        return None

    def waiting_hint(self):
        """When the tracked task is waiting, suggest another open task or resting."""
        if self.tracked not in self.started or self.task(self.tracked).status != Status.WAITING:
            return None
        others = [view for view in self.tasks()
                  if view.id != self.tracked and view.status in {Status.ACTIVE, Status.BLOCKED}]
        if others:
            return f"等待期間可以先做「{others[0].title}」（T → 任務 → 設為導航目標）。"
        return "其他待辦也在等待中：按 T → 休息與等待推進時間。"

    @property
    def ready_to_return_home(self):
        """All non-repair tasks are complete, so guide the player back to dorm 103."""
        if self.ending_available or self.finished or self.repair.broken:
            return False
        return self._all_complete(PRE_REPAIR_TASKS)

    def is_complete(self, task):
        return task in self.started and self.task(task).status == Status.COMPLETE

    def _all_complete(self, task_ids):
        return all(self.is_complete(task) for task in task_ids)

    def unlock_achievement(self, achievement, *, announce=True):
        if achievement.id in self.achievements:
            return
        self.achievements.add(achievement.id)
        if announce:
            self.notify(f"解鎖成就：{achievement.name}", achievement.condition, badge=achievement.id)

    def unlock_achievements(self, *, announce=True):
        for achievement in ACHIEVEMENTS:
            if achievement.earned and achievement.id not in self.achievements and achievement.earned(self):
                self.unlock_achievement(achievement, announce=announce)

    def check_completion(self):
        for task in self.started - self.completed_at.keys():
            if self.task(task).status == Status.COMPLETE:
                self.completed_at[task] = self.minutes
        self.unlock_achievements()
        # Safeguard: if a random card loss was scheduled and all 5 regular tasks are done, trigger it now.
        if self.card.loss_at is not None and not self.card.lost and self._all_complete(CORE_TASKS):
            self.card.lose(self)
        if self.ready_to_return_home and not self.return_home_notified:
            self.return_home_notified = True
            self.notify("待辦告一段落", "校內待辦都處理得差不多了！回禮齋 103 室左下角 2 床書桌休息並整理校園生活紀錄吧。")
        if not self.ending_available and self._all_complete(TASK_IDS):
            self.ending_available = True
            self.notify("校園生活待辦完成", "七項待辦都完成了！回禮齋 103 室，在左下角自己的書桌整理校園生活紀錄。")
        return self.ending_available

    def finish(self):
        if not self.check_completion():
            return False
        self.finished = True
        return True

    def life_record(self):
        def done(task):
            minute = self.completed_at.get(task)
            return "" if minute is None else f"（{self.clock_label(minute)}）"
        spent = STARTING_MONEY - (self.cash + self.bank + self.transit)
        return (f"主角：{PROTAGONIST.summary_line}\n"
                f"住址：{PROTAGONIST.shipping_address}（{PROTAGONIST.dorm_bed} 床）\n\n"
                f"旁聽中文課：聽完規則、作業評量與加簽說明。{done('campus')}\n"
                f"英文免修：正式受理，等待審查。{done('english')}\n"
                f"學生證：完成掛失、繳費與領取新卡。{done('card')}\n"
                f"ATM：提領 500 元。{done('atm')}\n"
                f"筆記本：支付 60 元，已放入道具欄。{done('notebook')}\n"
                f"中文課加簽：已確認加入課表。{done('enrollment')}\n"
                f"宿舍報修：已受理，日光燈等待維修。{done('repair')}\n\n"
                f"開學到{self.time_label}，共花費 {max(0, spent)} 元。\n"
                f"現金 {self.cash} 元／銀行 {self.bank} 元／電子票證 {self.transit} 元。")

    def acknowledge_class(self, scene, expected_segment):
        if not self.first.acknowledge(scene, expected_segment):
            return False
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
            self.detour_to_atm("notebook")
            return "這本 60 元喔，你身上現金好像不夠耶。\n（看來得先去郵局 ATM 領錢——已新增 ATM 領錢待辦）"
        self.cash -= 60
        self.notebook.completed = True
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
