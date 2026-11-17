from dataclasses import dataclass
from typing import ClassVar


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


class FirstQuest(Quest):
    title = "校園初探"
    objective = "走到第四綜合大樓"
    hint = "在黃色圓圈附近即可完成"
    completion_message = "已抵達第四綜合大樓"


@dataclass
class ATMQuest(Quest):
    title: ClassVar[str] = "ATM 領錢"
    objective: ClassVar[str] = "前往郵局 ATM 領錢"
    hint: ClassVar[str] = "靠近黃色圓圈後按空白鍵領錢"
    completion_message: ClassVar[str] = "已從郵局 ATM 領出現金"
    arrival_radius: float = 8

    def can_interact(self, position, destination, reachable=True):
        return (not self.completed and reachable and
                position.distance_to(destination) <= self.arrival_radius)

    def update(self, position, destination, *, interact=False, reachable=True):
        if interact and self.can_interact(position, destination, reachable):
            self.completed = True
