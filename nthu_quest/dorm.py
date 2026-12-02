"""Dorm repair state and the protagonist's authored lower-left desk."""
from dataclasses import dataclass, replace

import pygame

from .profile import PROTAGONIST

ROOM_SCENE = "li-dorm-103"
RESIDENCE = ("一二區", "禮齋", "禮齋", "103", "2")
DESCRIPTION = "禮齋一樓 103 室的校方日光燈，返回寢室後開啟開關仍未亮，請協助檢查。"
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
        raise ValueError("禮齋 103 室找不到左下角 2 床的書桌。")
    x0, y0, x1, y1 = bounds
    preferred = pygame.Vector2(x1+scenes.player.radius+5, y0+(y1-y0)*.75)
    for offset in range(24):
        point = preferred+pygame.Vector2(offset, 0)
        if room.can_stand(point, scenes.player.radius):
            return point
    raise ValueError("禮齋 103 室左下角書桌前沒有安全站立位置。")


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

    def change(self, field, value):
        changes = {field: value}
        # Match the live form's cascading location selectors.
        if field == "area":
            changes.update(dorm="", building="")
        elif field == "dorm":
            changes["building"] = value
        elif field == "category":
            changes["equipment"] = ""
        if field not in {"agreed", "captcha"}:
            changes["agreed"] = False
        return replace(self, **changes)


@dataclass(frozen=True)
class RepairReceipt:
    number: str
    time: int
    draft: RepairDraft

    def render(self):
        return (f"修繕案件編號：{self.number}\n申請人：{PROTAGONIST.summary_line}\n"
                f"Email：{PROTAGONIST.email}\n學校地址：{PROTAGONIST.school_address}\n"
                "住宿與修繕地點：一二區／禮齋／103 室／2 床\n"
                "修繕項目：照明／日光燈\n問題："+self.draft.description+
                f"\n申請時間：第 {self.time//1440+1} 天 {self.time%1440//60:02}:{self.time%60:02}\n"
                "狀態：已受理，等待派工。\n\n送出報修不代表燈已修好，請勿自行拆修校方燈具。")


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
                progress.notify("寢室燈沒有亮", "正準備回書桌整理校園生活紀錄，一開燈卻發現日光燈沒有亮！先把宿舍燈具報修完成吧。")
            else:
                progress.notify("寢室燈沒有亮", "回到禮齋 103 室，試著開燈卻沒有亮。需要向住宿組報修；原本的待辦可以繼續。")

    def objective(self):
        if self.completed:
            return "報修已受理，編號 "+self.receipt.number+"；燈具等待維修。"
        return "在手機的宿舍修繕系統填妥禮齋 103 室日光燈報修並送出（不確定填法可查瀏覽器）。"

    def submit(self, progress, draft):
        if self.completed:
            return "此故障已受理，不會重複送件。\n\n"+self.receipt.render()
        if not self.broken:
            return "目前沒有發現需要報修的寢室設備。"
        if not draft.applicant:
            return "請填妥主角的學號、姓名與 Email（不確定填法可查看「宿舍燈具報修」說明）。"
        if not all(draft.residence):
            return "住宿地點尚未完整，請填妥區域、齋舍、棟別、寢室與床位（可查看「宿舍燈具報修」說明）。"
        if draft.residence != RESIDENCE or draft.location != RESIDENCE:
            return "請確認住宿與修繕地點均為一二區／禮齋／103 室／2 床；主角使用左下角床桌（可查看說明確認）。"
        if (draft.category, draft.equipment) != ("照明", "日光燈"):
            return "本次故障是校方日光燈，請選照明 → 日光燈（可查看「宿舍燈具報修」說明）。"
        if draft.description != DESCRIPTION:
            return "請清楚描述故障設備、位置，以及開啟開關後仍未亮的情形（可查看說明參考）。"
        if not draft.agreed:
            return "請詳閱修繕備註及寢室陪同維修條款，確認資料後勾選同意。"
        if draft.captcha != CAPTCHA:
            return "驗證碼不符，請重新輸入畫面上的遊戲驗證碼。"
        self.receipt = RepairReceipt(f"DR-{progress.minutes//1440+1:04}-103", progress.minutes, draft)
        progress.inventory.add("repair_receipt")
        progress.chats.note_repair_submitted()
        progress.advance(5)
        progress.notify("宿舍報修已受理", "已取得修繕編號與受理回條，燈具仍等待維修；紀錄可在手機與道具欄重看。")
        return self.receipt.render()
