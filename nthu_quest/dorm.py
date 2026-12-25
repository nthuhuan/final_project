"""Dorm repair state and the protagonist's authored lower-left desk."""
from .strings import tr
from dataclasses import dataclass, replace

import pygame

from .profile import PROTAGONIST

ROOM_SCENE = "li-dorm-103"
RESIDENCE = ("一二區", "禮齋", "禮齋", "103", "2")
COMMON_HALLWAY = ("一二區", "禮齋", "禮齋", "公共走廊", "")
DESCRIPTION = tr('dorm.description_01')
CAPTCHA = "1033"


def desk_position(scenes):
    """Approach the lower-left desk (bed 2); the SVG's group index is 3."""
    room = scenes.maps.get(ROOM_SCENE)
    if room is None:
        return None
    desk = next((el for el in room.root.iter()
                 if el.get("data-kind") == "study-desk" and el.get("data-under-bed") == "3"), None)
    bounds = next((bounds for identifier, bounds in room.geometry_bounds
                   if desk is not None and identifier == desk.get("id")), None)
    if bounds is None:
        raise ValueError(tr('dorm.desk_position_01'))
    x0, y0, x1, y1 = bounds
    preferred = pygame.Vector2(x1+scenes.player.radius+5, y0+(y1-y0)*.75)
    for offset in range(24):
        point = preferred+pygame.Vector2(offset, 0)
        if room.can_stand(point, scenes.player.radius):
            return point
    raise ValueError(tr('dorm.desk_position_02'))


@dataclass(frozen=True)
class RepairDraft:
    applicant: bool = False
    area: str = ""
    dorm: str = ""
    building: str = ""
    room: str = ""
    bed: str = ""
    location: tuple = ()
    category: str = ""
    equipment: str = ""
    description: str = ""
    agreed: bool = False
    captcha: str = ""

    @property
    def residence(self):
        return self.area, self.dorm, self.building, self.room, self.bed

    def for_me(self):
        """The form knows who applies and where they live, so nobody has to type that."""
        area, dorm, building, room, bed = RESIDENCE
        return replace(self, applicant=True, area=area, dorm=dorm, building=building, room=room, bed=bed)


@dataclass(frozen=True)
class RepairReceipt:
    number: str
    time: int
    draft: RepairDraft

    def render(self):
        return (tr('dorm.render_01', number=(self.number), summary_line=(PROTAGONIST.summary_line), email=(PROTAGONIST.email), school_address=(PROTAGONIST.school_address))+self.draft.description+
                tr('dorm.render_02', value=(self.time//1440+1), value_2=(self.time%1440//60), value_3=(self.time%60)))


class DormRepairMission:
    def __init__(self):
        self.left_room = False
        self.broken = False
        self.known = False
        self.receipt = None

    @property
    def completed(self):
        return self.receipt is not None

    def transition(self, progress, origin, destination):
        if origin == ROOM_SCENE and destination != ROOM_SCENE:
            self.left_room = True
        if destination == ROOM_SCENE and self.left_room and not self.broken:
            self.broken = True
            progress.activate("repair")
            progress.chats.note_lamp_broken()
            if progress.return_home_notified:
                progress.tracked = "repair"
                progress.notify(tr('dorm.transition_01'), tr('dorm.transition_02'))
            else:
                progress.notify(tr('dorm.transition_01'), tr('dorm.transition_03'))

    def objective(self):
        if self.completed:
            return tr('dorm.objective_01')+self.receipt.number+tr('dorm.objective_02')
        return tr('dorm.objective_03')

    def problems(self, draft):
        """What is wrong with a draft, by question of the form."""
        checks = (("place", draft.location == RESIDENCE, tr('dorm.wrong_place')),
                  ("item", (draft.category, draft.equipment) == ("照明", "日光燈"), tr('dorm.wrong_item')),
                  ("fault", draft.description == DESCRIPTION, tr('dorm.wrong_fault')),
                  ("terms", draft.agreed, tr('dorm.wrong_terms')),
                  ("code", draft.captcha == CAPTCHA, tr('dorm.wrong_code')))
        return {question: text for question, right, text in checks if not right}

    def submit(self, progress, draft):
        """File the repair, once. A draft with any mistake changes nothing."""
        if (self.completed or not self.broken or not draft.applicant or draft.residence != RESIDENCE
                or self.problems(draft)):
            return False
        self.receipt = RepairReceipt(f"DR-{progress.minutes//1440+1:04}-103", progress.minutes, draft)
        progress.inventory.add("repair_receipt")
        progress.chats.note_repair_submitted()
        progress.notify(tr('dorm.submit_10'), tr('dorm.submit_11'))
        return True
