"""Scene/contact checks shared by prompts, ordinary actions and item handovers."""
from dataclasses import dataclass

import pygame

from .scenes import SERVICE_POINTS
from .navigation import Navigator
from .course import CLASS_SCENE, LECTURE, AFTER_CLASS_STORY
from .payment_kiosk import PaymentKiosk
from .dorm import ROOM_SCENE, desk_position


@dataclass(frozen=True)
class Interaction:
    id: str
    name: str
    position: pygame.Vector2
    point: object = None


class WorldActions:
    def __init__(self, scenes, progress, present):
        self.scenes = scenes
        self.progress = progress
        self.present = present
        self.navigator = Navigator(scenes)
        self.kiosk = PaymentKiosk(self)
        self.desk = desk_position(scenes)

    def navigation(self):
        p, s, e = self.progress, self.scenes, self.progress.english
        if p.finished:
            return None
        if p.ending_available and self.desk is not None:
            return self.navigator.toward(ROOM_SCENE, self.desk, "禮齋 103 · 左下角 2 床書桌")
        if p.tracked == "campus" and not p.first.completed:
            if s.scene == CLASS_SCENE:
                return None
            points = s.maps.get(CLASS_SCENE)
            if points is None:
                return None
            door = next(point for point in points.checkpoints.values() if point.name == "劉炯朗館125")
            return self.navigator.toward(CLASS_SCENE, s.portal_spawns[CLASS_SCENE, door.id], "劉炯朗館 125 · 中文課")
        if p.tracked == "atm" and not p.atm.completed:
            return self.navigator.toward("campus", s.campus.atms["郵局"].entrance, "郵局 ATM")
        if p.tracked == "card" and not p.card.completed:
            if p.card.reported and not p.card.paid:
                if p.cash < 200:
                    return self.navigator.toward("campus", s.campus.atms["郵局"].entrance, "郵局 ATM · 補卡需要現金")
                scene, name = "administration-1f-main", "繳費機1"
            elif p.card.ready:
                scene, name = "campus-security-1f", "發卡中心"
            else:
                return None
        elif p.tracked == "notebook" and not p.notebook.completed:
            scene, name = "fengyun-1f", p.notebook.target_name
        elif p.tracked == "english" and not e.accepted and "english" in e.known:
            if e.printed:
                scene, name = "general-2-2f", "第二綜合大樓206"
            elif e.family == "arrived" and "parcel" in e.known:
                scene, name = "li-dorm-1f", "二區服務中心"
            elif e.family == "collected" and e.form_filed and "printing" in e.known:
                scene, name = "library-1f", "影印機"
            else:
                return None
        else:
            return None
        position = s.action_positions.get((scene, name))
        return self.navigator.toward(scene, position, name) if position is not None else None

    def candidates(self):
        s, p = self.scenes, self.progress
        if s.scene == ROOM_SCENE and self.desk is not None:
            yield Interaction("desk", "我的書桌（左下角・2 床）", self.desk)
        if s.scene == CLASS_SCENE and not p.first.completed:
            # The lecture is audible throughout the classroom; no new SVG point is invented.
            yield Interaction("class", "中文課", s.player.position.copy())
        names = {
            "li-dorm-1f": {"二區服務中心": "parcel"},
            "library-1f": {"影印機": "printer"},
            "general-2-2f": {"第二綜合大樓206": "english_office"},
            "administration-1f-main": {"繳費機1": "card_payment:1", "繳費機2": "card_payment:2"},
            "campus-security-1f": {"發卡中心": "card_center"},
        }.get(s.scene, {}).copy()
        if s.scene == "fengyun-1f" and "notebook" in p.started and not p.notebook.completed:
            names["櫃檯"] = "checkout"
            if not p.notebook.has_notebook:
                names["筆記本"] = "notebook_pickup"
        for name, code in names.items():
            point = s.action_points.get(s.scene, {}).get(name)
            if point is not None:
                yield Interaction(code, name, s.action_positions[s.scene, name], point)
        if s.scene == "campus" and "atm" in p.started:
            yield Interaction("atm", "郵局 ATM", s.campus.atms["郵局"].entrance)

    def nearby(self):
        s = self.scenes
        if not s.active_map.can_stand(s.player.position, s.player.radius):
            return None
        matches = []
        for action in self.candidates():
            touching = (action.point.touches(s.player.position, s.player.radius) if action.point is not None else
                        s.player.position.distance_to(action.position) <= 8)
            if touching and s.active_map.can_move(s.player.position, action.position, s.player.radius):
                matches.append(action)
        return min(matches, key=lambda action: s.player.position.distance_squared_to(action.position), default=None)

    def library_gate(self):
        s = self.scenes
        point = s.nearby_checkpoint()
        if point is None or s.scene != "learning-center-1f":
            return None
        destination = s.portal_links.get((s.scene, point.id))
        return destination if destination and destination[0] == "library-1f" else None

    def before_travel(self, scene, checkpoint):
        if self.library_gate():
            if not self.progress.require_student_card("進入圖書館"):
                self.present("圖書館入口", "學生證已遺失，請先完成掛失與補發，再回來入館。已準備的文件會保留。")
            else:
                self.present("圖書館入口", "請按 B 開啟道具欄，選擇學生證並按空白鍵出示，再進入圖書館。")
            return False
        return True

    @property
    def prompt(self):
        if self.library_gate():
            return "學生證遺失 · 空白鍵查看補發提示" if not self.progress.has_student_card else "B 道具欄 → 出示學生證入館"
        action = self.nearby()
        if action is None:
            return None
        if action.id == "notebook_pickup":
            return "空白鍵：拿取筆記本"
        if action.id == "class":
            return f"空白鍵：繼續聽中文課（{self.progress.first.lesson_index+1}/{len(LECTURE)}）"
        if action.id == "desk":
            return "空白鍵：整理校園生活紀錄" if self.progress.ending_available else "空白鍵：查看自己的書桌（2 床）"
        if action.id.startswith("card_payment"):
            return "空白鍵：操作自動繳費機"
        return f"空白鍵：查看{action.name} · B 出示物品"

    def interact(self):
        action = self.nearby()
        if action is None:
            return False
        p, e = self.progress, self.progress.english
        if action.id == "desk":
            if p.check_completion():
                self._confirm("desk", "我的校園生活紀錄", p.life_record(), "收好紀錄，結束這段校園生活",
                              lambda: "校園生活紀錄已收好。" if p.finish() else "還有待辦尚未完成。")
            else:
                lamp = "日光燈等待維修。" if p.repair.completed else "日光燈沒有亮，可用手機報修。" if p.repair.broken else "日光燈目前正常。"
                self.present("我的書桌 · 左下角 2 床", lamp+"\n\n七項待辦完成後，回到這張書桌整理校園生活紀錄。")
        elif action.id.startswith("card_payment"):
            self.kiosk.open(action.id)
        elif action.id == "card_center":
            self.present("駐警隊發卡中心", "請從道具欄出示補卡繳費收據核對並領取新卡。" if p.card.ready else p.card.objective() if p.card.lost else "學生證補發服務：完成掛失、繳費並等待製卡後，攜繳費收據領卡。")
        elif action.id == "class":
            self.show_class()
        elif action.id == "notebook_pickup":
            self.present("水木書苑", p.pickup_notebook())
        elif action.id == "checkout":
            self.present("水木書苑櫃檯", "筆記本售價 60 元。請按 B，選擇筆記本並按空白鍵交給櫃檯，再確認付款。")
        elif action.id == "atm":
            self.present("郵局 ATM", "請從道具欄出示金融卡，再確認提領 500 元。" if not p.atm.completed else
                         "已完成提款；現金與金融卡都在道具欄，不會重複提款。")
        elif action.id == "parcel":
            if e.family == "arrived" and not p.require_student_card("領取成績單包裹"):
                self.present("二區服務中心", "請先補發學生證，再核對身分領包裹。包裹會保留。")
                return True
            body = SERVICE_POINTS[self.scenes.scene][action.name]+"\n"
            body += ("成績單包裹已到，請從道具欄出示學生證核對身分。" if e.family == "arrived" else
                     "包裹已領取，成績單正本在道具欄。" if e.family == "collected" else
                     "目前沒有可領取的包裹。可在手機通訊查看寄件進度，收到通知後出示學生證領取。")
            self.present("宿舍包裹服務", body)
        elif action.id == "printer":
            self.present("圖書館影列印", "請先在手機查詢服務並填妥免修申請表。出示成績單正本後，再出示電子票證確認支付 2 元。" if not e.printed else
                         "文件已影列印完成，正本、影本與申請單都已交還，不需要再次付費。")
        elif action.id == "english_office":
            if not e.accepted and not p.require_student_card("英文免修交件"):
                self.present("綜二 R206", "學生證遺失，需先補辦後才能繼續正式交件。已備妥文件與檢核進度會保留。")
                return True
            self.present("綜二 R206 · 英文免修", e.objective()+"\n"+
                         ("正式受理後，正本與學生證會歸還，影本與申請單會收下。請從道具欄逐一出示。" if not e.accepted else
                          "申請審查中，受理回條可在道具欄查看。"))
        return True

    def on_scene_entered(self):
        if self.scenes.scene == CLASS_SCENE and not self.progress.first.completed:
            self.show_class()

    def on_scene_changed(self, origin):
        self.progress.repair.transition(self.progress, origin, self.scenes.scene)

    def show_class(self):
        s, p = self.scenes, self.progress
        if s.scene != CLASS_SCENE or p.first.completed or not s.active_map.can_stand(s.player.position, s.player.radius):
            return False
        index = p.first.lesson_index
        title, body = LECTURE[index]

        def acknowledge():
            if (not s.active_map.can_stand(s.player.position, s.player.radius) or
                    not p.acknowledge_class(s.scene, index)):
                self.present("中文課", "請回到劉炯朗館 125 教室繼續聽課，已聽完的部分會保留。")
            elif p.first.completed:
                self.present("下課後的打算", AFTER_CLASS_STORY)
            else:
                self.show_class()

        label = "聽完說明，準備下課" if index == len(LECTURE)-1 else "聽完這段，繼續上課"
        self.present(f"中文課 {index+1}/{len(LECTURE)} · {title}", body, [(label, acknowledge)], cancel_label="暫停聽課")
        return True

    def _confirm(self, action_id, title, body, label, operation):
        def commit():
            nearby = self.nearby()
            if nearby is None or nearby.id != action_id:
                self.present(title, "已離開辦理位置，這次操作尚未完成。請回到互動點再試。")
            else:
                self.present(title, operation())
        self.present(title, body, [(label, commit)])

    def use_item(self, item):
        p, s = self.progress, self.scenes
        if item is None or item not in p.inventory:
            self.present("道具欄", "目前沒有選擇可使用的物品。")
            return True
        if item == "repair_receipt" and p.repair.completed:
            self.present("宿舍報修受理回條", p.repair.receipt.render())
            return True
        gate = self.library_gate()
        if gate:
            if not p.require_student_card("進入圖書館"):
                self.present("圖書館入口", "請先補發學生證，再回來入館。其他物品已保留。")
            elif item == "student_card":
                s.enter_scene(*gate)
                p.advance(5)
                self.present("圖書館", "學生證核對完成，歡迎入館。學生證仍保留在道具欄。")
            else:
                self.present("圖書館入口", "請出示學生證。這項物品已保留，沒有交出。")
            return True
        action = self.nearby()
        if action is None:
            self.present(p.item_label(item), "附近沒有可接受這項物品的人員或設備。物品已保留。")
            return True
        if action.id == "card_center" and item == "card_payment_receipt":
            self.present("駐警隊發卡中心", p.card.collect(p))
        elif action.id == "parcel" and not p.has_student_card:
            p.require_student_card("領取成績單包裹")
            self.present("二區服務中心", "請先補發學生證，包裹與其他物品會保留。")
        elif action.id == "atm" and item == "bank_card":
            self._confirm("atm", "郵局 ATM", f"提款金額：500 元\n銀行餘額：{p.bank} 元\n現金：{p.cash} 元\n確認後才會扣除帳戶金額。",
                          "確認提領 500 元", p.withdraw)
        elif action.id == "checkout" and item == "notebook":
            self._confirm("checkout", "購買筆記本", f"筆記本：60 元\n目前現金：{p.cash} 元\n確認付款後，筆記本會保留在道具欄。",
                          "確認支付 60 元", p.buy_notebook)
        elif action.id == "parcel" and item == "student_card":
            self.present("二區服務中心", p.english.collect(p))
        elif action.id == "printer" and item == "ielts_original":
            self.present("影列印內容", p.english.load_printer(p))
        elif action.id == "printer" and item == "transit_card":
            self._confirm("printer", "影列印付款", f"成績單影本及免修申請單共 2 元\n電子票證餘額：{p.transit} 元",
                          "確認支付 2 元並列印", lambda: p.english.print_documents(p))
        elif action.id == "english_office":
            self.present("綜二 R206 · 文件檢核", p.english.submit(p, item))
        else:
            self.present(action.name, "這裡不接受這項物品。物品已保留，請選擇正確的物品再試。")
        return True
