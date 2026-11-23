"""Shared possessions, money and a journal independent of navigation selection."""
from dataclasses import dataclass
from enum import Enum

from .quest import FirstQuest, ATMQuest, NotebookQuest
from .english import EnglishMission
from .course import EnrollmentMission, LECTURE, AFTER_CLASS_STORY
from .student_card import StudentCardMission
from .dorm import DormRepairMission


class Status(Enum):
    ACTIVE = "進行中"
    BLOCKED = "暫時受阻"
    WAITING = "等待中"
    COMPLETE = "已完成"


ITEMS = {
    "student_card": ("學生證", "證明學生身分；出示後仍保留在道具欄。"),
    "bank_card": ("金融卡", "在郵局 ATM 使用，可提領 500 元。"),
    "transit_card": ("電子票證", "用於支付圖書館影列印費用。"),
    "cash": ("現金", "購買筆記本時使用。"),
    "notebook": ("筆記本", "從書架取下後，需到櫃檯付款。"),
    "ielts_original": ("英檢成績單正本", "IELTS 6.5；影印及正式交件時出示。"),
    "ielts_copy": ("英檢成績單影本", "英文免修正式受理時繳交。"),
    "english_form": ("英文免修申請單", "填妥線上申請後，在圖書館列印。"),
    "english_receipt": ("英文免修受理回條", "申請已正式受理，審查中。"),
    "card_payment_receipt": ("補卡繳費收據", "已支付 200 元；新卡製作完成後，向駐警隊發卡中心出示領卡。"),
    "repair_receipt": ("宿舍報修受理回條", "禮齋 103 室校方日光燈報修已受理，等待派工；可出示重看完整紀錄。"),
}


class Inventory:
    def __init__(self, items=()):
        self.items = []
        self.index = 0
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
        self.ending_available = False
        self.finished = False
        self.notify("新生待辦", "還沒選上中文課，先去劉炯朗館 125 旁聽第一堂的上課規則與加簽說明。也可以先申請英文免修；旁聽不設倒數。")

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
            title = self.task(task).title
            self.notify("新增任務", title)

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
            blocked = self.notebook.has_notebook and not self.notebook.completed and self.cash < 60
            return TaskView(task, self.notebook.title,
                            Status.COMPLETE if self.notebook.completed else
                            Status.BLOCKED if blocked else Status.ACTIVE,
                            "已付款並取得筆記本" if self.notebook.completed else
                            "現金不足，先到郵局 ATM 領錢。" if blocked else self.notebook.objective,
                            "中文課下課後，決定買本筆記本抄筆記。售價 60 元，在櫃檯出示筆記本並確認付款。")
        raise ValueError(f"未知的任務：{task}")

    def tasks(self):
        return [self.task(task) for task in ("campus", "english", "notebook", "enrollment", "atm", "card", "repair") if task in self.started]

    def check_completion(self):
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
        return ("旁聽中文課：聽完規則、作業評量與加簽說明。\n"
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
            return "已經拿取筆記本，不需要再拿一本。"
        self.notebook.has_notebook = True
        self.inventory.add("notebook")
        if self.cash < 60 and not self.atm.completed:
            self.activate("atm")
        self.notify("已拿取筆記本", "請到櫃檯開啟道具欄，出示筆記本並付款。")
        return "已將筆記本放入道具欄，尚未付款。"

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
            return "現金不足 60 元；已加入 ATM 領錢任務，筆記本與進度會保留。"
        self.cash -= 60
        self.notebook.completed = True
        self.advance(5)
        self.notify("購買筆記本完成", "已支付 60 元，筆記本留在道具欄。")
        return "付款成功：60 元。你已買到筆記本！"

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
            self.notify("可以繼續原任務", "已有足夠現金，回行政大樓繳交補卡費。" if self.tracked == "card" else "已有足夠現金，回水木書苑櫃檯完成付款。")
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
