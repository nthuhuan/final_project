from dataclasses import dataclass


@dataclass
class FirstQuest:
    completed: bool = False
    arrival_radius: float = 24

    def update(self, position, destination):
        if (position - destination).length() <= self.arrival_radius:
            self.completed = True

    def reset(self):
        self.completed = False
