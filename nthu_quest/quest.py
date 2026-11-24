from dataclasses import dataclass
from typing import ClassVar
from .course import CLASS_SCENE, LECTURE


@dataclass
class Quest:
    completed: bool = False
    arrival_radius: float = 24

    def can_interact(self, position, destination, reachable=True):
        return False

    def update(self, position, destination, *, interact=False, reachable=True):
        if (position - destination).length() <= self.arrival_radius:
            self.completed = True

    def reset(self):
        self.completed = False


@dataclass
class FirstQuest(Quest):
    title = "旁聽第一堂中文課"
    objective = "還沒選上中文課，先到劉炯朗館 125 找空座位坐下旁聽第一堂課的規則與加簽說明。"
    hint = "進入教室後走到空座位坐下聽課；暫停或離開會保留進度。"
    completion_message = "已聽完中文課說明"
    lesson_index: int = 0

    def update(self, position, destination, *, interact=False, reachable=True):
        # Merely reaching the building or classroom cannot finish a lesson.
        return False

    def acknowledge(self, scene, expected_segment):
        if self.completed or scene != CLASS_SCENE or expected_segment != self.lesson_index:
            return False
        self.lesson_index += 1
        self.completed = self.lesson_index == len(LECTURE)
        return True

    def reset(self):
        super().reset()
        self.lesson_index = 0


@dataclass
class ATMQuest(Quest):
    title: ClassVar[str] = "ATM 領錢"
    objective: ClassVar[str] = "前往郵局 ATM 領錢"
    hint: ClassVar[str] = "靠近黃色圓圈後按空白鍵領錢"
    completion_message: ClassVar[str] = "已從郵局 ATM 領出現金"
    action_prompt: ClassVar[str] = "空白鍵：領錢"
    ready_message: ClassVar[str] = "可以領錢了"
    interaction_hint: ClassVar[str] = "按空白鍵領錢即可完成任務"
    arrival_radius: float = 8

    def can_interact(self, position, destination, reachable=True):
        return (not self.completed and reachable and
                position.distance_to(destination) <= self.arrival_radius)

    def update(self, position, destination, *, interact=False, reachable=True):
        if interact and self.can_interact(position, destination, reachable):
            self.completed = True


@dataclass
class NotebookQuest(Quest):
    title: ClassVar[str] = "買筆記本"
    scene_id: ClassVar[str] = "fengyun-bookshop"
    completion_message: ClassVar[str] = "已買到筆記本並完成結帳"
    has_notebook: bool = False

    @property
    def target_name(self):
        return "櫃檯" if self.has_notebook else "筆記本"

    @property
    def objective(self):
        return "拿著筆記本到櫃檯結帳" if self.has_notebook else "到風雲樓 1F 水木書苑拿筆記本"

    @property
    def hint(self):
        return "靠近「櫃檯」後按空白鍵結帳" if self.has_notebook else "靠近「筆記本」後按空白鍵拿取"

    @property
    def action_prompt(self):
        return "空白鍵：結帳" if self.has_notebook else "空白鍵：拿取筆記本"

    @property
    def ready_message(self):
        return "可以結帳了" if self.has_notebook else "可以拿筆記本了"

    @property
    def interaction_hint(self):
        return "按空白鍵結帳即可完成任務" if self.has_notebook else "拿取後，再前往櫃檯結帳"

    def can_interact(self, position, destination, reachable=True, *, scene=None, radius=0):
        return (not self.completed and reachable and scene == self.scene_id
                and destination.name == self.target_name and destination.touches(position, radius))

    def update(self, position, destination, *, interact=False, reachable=True, scene=None, radius=0):
        if interact and self.can_interact(position, destination, reachable, scene=scene, radius=radius):
            if self.has_notebook:
                self.completed = True
            else:
                self.has_notebook = True

    def reset(self):
        super().reset()
        self.has_notebook = False
