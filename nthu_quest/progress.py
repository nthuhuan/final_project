"""Shared possessions, money and a journal independent of navigation selection."""
from .strings import tr
from dataclasses import dataclass
from enum import Enum

from .quest import FirstQuest, ATMQuest, NotebookQuest
from .english import EnglishMission
from .course import EnrollmentMission, AFTER_CLASS_STORY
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
    "roommates": tr('progress.chat_room_titles_01'),
    "senior": "直屬學長",
    "family": "家人",
    "campus_group": tr('progress.chat_room_titles_02'),
}


class Status(Enum):
    ACTIVE = tr('progress.active_01')
    BLOCKED = tr('progress.blocked_01')
    WAITING = tr('progress.waiting_01')
    COMPLETE = "已完成"


ITEMS = {
    "student_card": (tr('progress.items_01'), tr('progress.items_02', name=(PROTAGONIST.name), gender=(PROTAGONIST.gender), department_grade=(PROTAGONIST.department_grade), student_id=(PROTAGONIST.student_id))),
    "bank_card": (tr('progress.items_03'), tr('progress.items_04')),
    "transit_card": (tr('progress.items_05'), tr('progress.items_06')),
    "cash": (tr('progress.items_07'), tr('progress.items_08')),
    "notebook": ("筆記本", tr('progress.items_09')),
    "ielts_original": (tr('progress.items_10'), tr('progress.items_11')),
    "ielts_copy": (tr('progress.items_12'), tr('progress.items_13')),
    "english_form": (tr('progress.items_14'), tr('progress.items_15')),
    "english_receipt": (tr('progress.items_16'), tr('progress.items_17')),
    "card_payment_receipt": (tr('progress.items_18'), tr('progress.items_19')),
    "repair_receipt": (tr('progress.items_20'), tr('progress.items_21')),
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
            raise ValueError(tr('progress.add_01', item=(item)))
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
            ("checkin", tr('progress.topics_01'), "室友阿翰", tr('progress.topics_02')),
            ("parcel", tr('progress.topics_03'), "室友小凱", tr('progress.topics_04')),
        ),
        "senior": (
            ("chinese", tr('progress.topics_05'), "直屬學長", tr('progress.topics_06')),
            ("shop", tr('progress.topics_07'), "直屬學長", tr('progress.topics_08')),
            ("library", tr('progress.topics_09'), "直屬學長", tr('progress.topics_10')),
        ),
        "campus_group": (
            ("ack", tr('progress.topics_11'), "系學會幹部", tr('progress.topics_12')),
        ),
    }

    def __init__(self, on_message=lambda: None):
        self.on_message = on_message
        self.messages = {
            "roommates": [
                ("室友阿翰", tr('progress.self_messages_01')),
                ("室友小凱", tr('progress.self_messages_02')),
            ],
            "senior": [
                ("直屬學長", tr('progress.self_messages_03')),
            ],
            "campus_group": [
                ("系學會幹部", tr('progress.self_messages_04')),
                ("系學會幹部", tr('progress.self_messages_05')),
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
                    return tr('progress.reply_01')
                self.used.add(key)
                self.messages[room].append(("我", question))
                self.messages[room].append((speaker, answer))
                self.on_message()
                return tr('progress.reply_02', speaker=(speaker))
        return tr('progress.reply_03')

    def available_topics(self, room):
        return [(tid, question) for tid, question, _, _ in self.TOPICS.get(room, ())
                if f"{room}:{tid}" not in self.used]

    def note_lamp_broken(self):
        if not self.lamp_noted:
            self.lamp_noted = True
            self.messages["roommates"].append(("室友小凱", tr('progress.note_lamp_broken_01')))
            self.on_message()

    def note_repair_submitted(self):
        if not self.repair_noted:
            self.repair_noted = True
            self.messages["roommates"].append(("室友阿翰", tr('progress.note_repair_submitted_01')))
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
        self.navigation_on = True  # Hiding the guidance keeps the tracked task.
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
            tr('progress.init_world_01'),
            tr('progress.init_world_02', name=(PROTAGONIST.name), department_grade=(PROTAGONIST.department_grade), student_id=(PROTAGONIST.student_id), school_name=(PROTAGONIST.school_name), school_address=(PROTAGONIST.school_address), dorm_short=(PROTAGONIST.dorm_short), dorm_bed=(PROTAGONIST.dorm_bed)),
        )

    @staticmethod
    def clock_label(minutes):
        day, minute = divmod(minutes, 24*60)
        hour, minute = divmod(minute, 60)
        return tr('progress.clock_label_01', value=(day+1), hour=(hour), minute=(minute))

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
            raise ValueError(tr('progress.advance_01'))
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
            raise ValueError(tr('progress.schedule_card_loss_01'))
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
            raise ValueError(tr('progress.activate_01', task=(task)))
        if task not in self.started:
            self.started.add(task)
            view = self.task(task)
            self.notify(tr('progress.activate_02', title=(view.title)), view.objective)

    def track(self, task):
        if task not in self.started:
            return False
        self.tracked = task
        self.navigation_on = True
        self.resume_after_atm = None
        self.resume_after_card = None
        return True

    def task(self, task):
        view = getattr(self, f"_view_{task}", None) if task in TASK_IDS else None
        if view is None:
            raise ValueError(tr('progress.activate_01', task=(task)))
        return view()

    def _view_repair(self):
        return TaskView("repair", tr('progress.view_repair_01'), Status.COMPLETE if self.repair.completed else Status.ACTIVE,
                        self.repair.objective(), tr('progress.view_repair_02'))

    def _view_card(self):
        card = self.card
        short_of_cash = card.reported and not card.paid and self.cash < 200
        return TaskView("card", tr('progress.view_card_01'),
                        Status.COMPLETE if card.completed else
                        Status.WAITING if card.paid and not card.ready else
                        Status.BLOCKED if short_of_cash else Status.ACTIVE,
                        tr('progress.view_card_02') if short_of_cash else card.objective(),
                        tr('progress.view_card_03'))

    def _view_enrollment(self):
        mission = self.enrollment
        return TaskView("enrollment", tr('progress.view_enrollment_01'),
                        Status.COMPLETE if mission.confirmed else
                        Status.WAITING if mission.waiting else Status.ACTIVE,
                        mission.objective(),
                        tr('progress.view_enrollment_02'))

    def _view_english(self):
        mission = self.english
        if not mission.accepted and "english" in self.card.blocked and not self.has_student_card:
            return TaskView("english", tr('progress.view_english_01'), Status.BLOCKED,
                            self.card.blocked["english"]+tr('progress.view_english_02'), tr('progress.view_english_03'))
        return TaskView("english", tr('progress.view_english_01'),
                        Status.COMPLETE if mission.accepted else
                        Status.WAITING if mission.waiting and mission.form_filed else Status.ACTIVE,
                        mission.objective(),
                        tr('progress.view_english_04') if not mission.accepted else
                        tr('progress.view_english_05'))

    def _view_campus(self):
        first = self.first
        return TaskView("campus", first.title,
                        Status.COMPLETE if first.completed else Status.ACTIVE,
                        first.completion_message if first.completed else
                        tr('progress.view_campus_01', value=(first.lesson_index+1)) if first.lesson_index else
                        first.objective,
                        tr('progress.view_campus_02'))

    def _view_atm(self):
        return TaskView("atm", self.atm.title,
                        Status.COMPLETE if self.atm.completed else Status.ACTIVE,
                        tr('progress.view_atm_01') if self.atm.completed else tr('progress.view_atm_02'),
                        tr('progress.view_atm_03'))

    def _view_notebook(self):
        notebook = self.notebook
        needs_cash = not notebook.completed and self.cash < 60 and (
            notebook.has_notebook or "atm" in self.started
        )
        return TaskView(
            "notebook", notebook.title,
            Status.COMPLETE if notebook.completed else
            Status.BLOCKED if needs_cash else Status.ACTIVE,
            tr('progress.view_notebook_01') if notebook.completed else
            tr('progress.view_notebook_02') if needs_cash else
            notebook.objective,
            tr('progress.view_notebook_03'),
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
                return tr('progress.phone_step_01')
            if m.waiting:
                return None
            return tr('phone.email_title')
        if task == "english":
            e = self.english
            if e.family in {"new", "address"}:
                return tr('progress.phone_step_02')
            if not e.form_filed and e.family in {"packing", "shipped", "collected"}:
                return tr('progress.phone_step_03')
            return None
        if task == "card":
            return tr('progress.phone_step_04') if not self.card.reported else None
        if task == "repair":
            return tr('progress.phone_step_05')
        return None

    def waiting_hint(self):
        """When the tracked task is waiting, suggest another open task or resting."""
        if self.tracked not in self.started or self.task(self.tracked).status != Status.WAITING:
            return None
        others = [view for view in self.tasks()
                  if view.id != self.tracked and view.status in {Status.ACTIVE, Status.BLOCKED}]
        if others:
            return tr('progress.waiting_hint_01', title=(others[0].title))
        return tr('progress.waiting_hint_02')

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
            self.notify(tr('progress.unlock_achievement_01', name=(achievement.name)), achievement.condition, badge=achievement.id)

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
            self.notify(tr('progress.check_completion_01'), tr('progress.check_completion_02'))
        if not self.ending_available and self._all_complete(TASK_IDS):
            self.ending_available = True
            self.notify(tr('progress.check_completion_03'), tr('progress.check_completion_04'))
        return self.ending_available

    def finish(self):
        if not self.check_completion():
            return False
        self.finished = True
        return True

    def life_record(self):
        def done(task):
            minute = self.completed_at.get(task)
            return "" if minute is None else tr('progress.format_01', value=(self.clock_label(minute)))
        spent = STARTING_MONEY - (self.cash + self.bank + self.transit)
        lamp = tr('progress.lamp_fixed') if self.finished else tr('progress.lamp_waiting')
        return (tr('progress.life_record_01', lamp=lamp, summary_line=(PROTAGONIST.summary_line), shipping_address=(PROTAGONIST.shipping_address), dorm_bed=(PROTAGONIST.dorm_bed), value=(done('campus')), value_2=(done('english')), value_3=(done('card')), value_4=(done('atm')), value_5=(done('notebook')), value_6=(done('enrollment')), value_7=(done('repair')), time_label=(self.time_label), value_8=(max(0, spent)), cash=(self.cash), bank=(self.bank), transit=(self.transit)))

    def acknowledge_class(self, scene, expected_segment):
        if not self.first.acknowledge(scene, expected_segment):
            return False
        if self.first.completed:
            self.activate("notebook")
            self.activate("enrollment")
            self.notify(tr('progress.acknowledge_class_01'), AFTER_CLASS_STORY)
        return True

    def pickup_notebook(self):
        if "notebook" not in self.started:
            return tr('progress.pickup_notebook_01')
        if self.notebook.has_notebook:
            return tr('progress.pickup_notebook_02')
        self.notebook.has_notebook = True
        self.inventory.add("notebook")
        if self.cash < 60 and not self.atm.completed:
            self.activate("atm")
        return tr('progress.pickup_notebook_03')

    def return_notebook(self):
        if self.notebook.completed:
            return tr('progress.return_notebook_01')
        if not self.notebook.has_notebook:
            return tr('progress.return_notebook_02')
        self.notebook.has_notebook = False
        self.inventory.remove("notebook")
        return tr('progress.return_notebook_03')

    def buy_notebook(self):
        if self.notebook.completed:
            return tr('progress.buy_notebook_01')
        if "notebook" not in self.started or "notebook" not in self.inventory:
            return tr('progress.buy_notebook_02')
        if self.cash < 60:
            self.detour_to_atm("notebook")
            return tr('progress.buy_notebook_03')
        self.cash -= 60
        self.notebook.completed = True
        self.notify(tr('progress.buy_notebook_04'), tr('progress.buy_notebook_05'))
        return tr('progress.buy_notebook_06')

    def withdraw(self):
        if self.atm.completed:
            return tr('progress.withdraw_01')
        if "atm" not in self.started or "bank_card" not in self.inventory:
            return tr('progress.withdraw_02')
        if self.bank < 500:
            return tr('progress.withdraw_03')
        self.bank -= 500
        self.cash += 500
        self.inventory.add("cash")
        self.atm.completed = True
        self.notify(tr('progress.withdraw_04'), tr('progress.withdraw_05'))
        if self.resume_after_atm:
            self.tracked = self.resume_after_atm
            self.resume_after_atm = None
            self.notify(
                tr('progress.withdraw_06'),
                tr('progress.withdraw_07') if self.tracked == "card" else
                (tr('progress.withdraw_08') if self.notebook.has_notebook else
                 tr('progress.withdraw_09')),
            )
        return tr('progress.withdraw_10')

    def item_label(self, item):
        if item == "student_card" and self.card.completed:
            return tr('progress.item_label_01')
        if item == "notebook" and not self.notebook.completed:
            return tr('progress.item_label_02')
        if item == "cash":
            return tr('progress.item_label_03', cash=(self.cash))
        if item == "transit_card":
            return tr('progress.item_label_04', transit=(self.transit))
        return ITEMS[item][0]

    def reset(self):
        for quest in (self.first, self.atm, self.notebook):
            quest.reset()
        self._init_world()
