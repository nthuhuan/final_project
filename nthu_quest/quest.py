from .strings import tr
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
    title = tr('quest.title_01')
    objective = tr('quest.objective_01')
    hint = tr('quest.hint_01')
    completion_message = tr('quest.completion_message_01')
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
    title: ClassVar[str] = tr('quest.title_02')
    objective: ClassVar[str] = tr('quest.objective_02')
    hint: ClassVar[str] = tr('quest.hint_02')
    completion_message: ClassVar[str] = tr('quest.completion_message_02')
    action_prompt: ClassVar[str] = tr('quest.action_prompt_01')
    ready_message: ClassVar[str] = tr('quest.ready_message_01')
    interaction_hint: ClassVar[str] = tr('quest.interaction_hint_01')
    arrival_radius: float = 8

    def can_interact(self, position, destination, reachable=True):
        return (not self.completed and reachable and
                position.distance_to(destination) <= self.arrival_radius)

    def update(self, position, destination, *, interact=False, reachable=True):
        if interact and self.can_interact(position, destination, reachable):
            self.completed = True


@dataclass
class NotebookQuest(Quest):
    title: ClassVar[str] = tr('quest.title_03')
    scene_id: ClassVar[str] = "fengyun-bookshop"
    completion_message: ClassVar[str] = tr('quest.completion_message_03')
    has_notebook: bool = False

    @property
    def target_name(self):
        return "櫃檯" if self.has_notebook else "筆記本"

    @property
    def objective(self):
        return tr('quest.objective_03') if self.has_notebook else tr('quest.objective_04')

    @property
    def hint(self):
        return tr('quest.hint_03') if self.has_notebook else tr('quest.hint_04')

    @property
    def action_prompt(self):
        return tr('quest.action_prompt_02') if self.has_notebook else tr('quest.action_prompt_03')

    @property
    def ready_message(self):
        return tr('quest.ready_message_02') if self.has_notebook else tr('quest.ready_message_03')

    @property
    def interaction_hint(self):
        return tr('quest.interaction_hint_02') if self.has_notebook else tr('quest.interaction_hint_03')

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
