"""Scene/contact checks shared by prompts, ordinary actions and item handovers."""
from dataclasses import dataclass

import pygame

from .audio import play_sfx
from .scenes import SERVICE_POINTS
from .navigation import Navigator
from .portals import box_touches, make_interaction_box
from .course import CLASS_SCENE, LECTURE, AFTER_CLASS_STORY, classroom_seat, classroom_seats
from .payment_kiosk import PaymentKiosk
from .dorm import ROOM_SCENE, desk_position


@dataclass(frozen=True)
class Interaction:
    id: str
    name: str
    position: pygame.Vector2
    point: object = None
    box: tuple = None
    data: object = None


class WorldActions:
    def __init__(self, scenes, progress, present, on_alarm=None, on_sit=None):
        self.scenes = scenes
        self.progress = progress
        self.present = present
        self.on_alarm = on_alarm
        self.on_sit = on_sit
        self.navigator = Navigator(scenes)
        self.kiosk = PaymentKiosk(self)
        self.desk = desk_position(scenes)
        self.seats = classroom_seats(scenes)
        self.seat, self.seat_chair = classroom_seat(scenes)
        self.seated_in_class = False

    def nearest_seat(self, position=None):
        if not self.seats:
            return None
        origin = self.scenes.player.position if position is None else pygame.Vector2(position)
        return min(self.seats, key=lambda seat: origin.distance_squared_to(seat.approach))

    def _navigation_target(self):
        p, s, e = self.progress, self.scenes, self.progress.english
        if p.finished:
            return None
        rental = getattr(s, "oloo", None)
        if rental and rental.navigation_target:
            return rental.navigation_target
        if (p.ending_available or p.ready_to_return_home) and self.desk is not None:
            return ROOM_SCENE, self.desk, "禮齋 103 · 左下角 2 床書桌"
        if p.tracked == "campus" and not p.first.completed:
            if s.scene == CLASS_SCENE:
                nearest = self.nearest_seat()
                if nearest is not None:
                    return CLASS_SCENE, nearest.approach, "空座位 · 坐下聽課"
                return (CLASS_SCENE, self.seat, "空座位 · 坐下聽課") if self.seat is not None else None
            points = s.maps.get(CLASS_SCENE)
            if points is None:
                return None
            door = next(point for point in points.checkpoints.values() if point.name == "劉炯朗館125")
            return CLASS_SCENE, s.portal_spawns[CLASS_SCENE, door.id], "劉炯朗館 125 · 中文課"
        if p.tracked == "atm" and not p.atm.completed:
            return "campus", s.campus.atms["郵局"].entrance, "郵局 ATM"
        if p.tracked == "card" and not p.card.completed:
            if p.card.reported and not p.card.paid:
                if p.cash < 200:
                    return "campus", s.campus.atms["郵局"].entrance, "郵局 ATM · 補卡需要現金"
                scene, name = "administration-1f-main", "繳費機1"
            elif p.card.ready:
                scene, name = "campus-security-1f", "發卡中心"
            else:
                return None
        elif p.tracked == "notebook" and not p.notebook.completed:
            scene, name = p.notebook.scene_id, p.notebook.target_name
        elif p.tracked == "english" and not e.accepted:
            if e.printed:
                scene, name = "general-2-2f", "第二綜合大樓206"
            elif e.family == "arrived":
                scene, name = "li-dorm-1f", "二區服務中心"
            elif e.family == "collected" and e.form_filed:
                scene, name = "library-1f", "影印機"
            else:
                return None
        else:
            return None
        position = s.action_positions.get((scene, name))
        return (scene, position, name) if position is not None else None

    def navigation(self):
        target = self._navigation_target()
        if target is None:
            self.navigator.clear()
            return None
        scene, position, label = target
        return self.navigator.toward(scene, position, label)

    def candidates(self):
        s, p = self.scenes, self.progress
        scale = max(0.5, getattr(s, "active_visual_scale", getattr(s, "active_scale", 1.0))) if s.indoors else 1.0
        if s.scene == ROOM_SCENE and self.desk is not None:
            yield Interaction("desk", "我的書桌（左下角・2 床）", self.desk,
                              box=make_interaction_box(self.desk, scale=scale))
        if s.scene == CLASS_SCENE and not p.first.completed:
            if self.seats:
                for seat in self.seats:
                    yield Interaction("class", "空座位", seat.approach, box=seat.box, data=seat)
            elif self.seat is not None:
                yield Interaction("class", "空座位", self.seat,
                                  box=make_interaction_box(self.seat, width=16.0, height=12.0, scale=scale))
        names = {
            "li-dorm-1f": {"二區服務中心": "parcel"},
            "library-1f": {"影印機": "printer"},
            "general-2-2f": {"第二綜合大樓206": "english_office"},
            "administration-1f-main": {"繳費機1": "card_payment:1", "繳費機2": "card_payment:2"},
            "campus-security-1f": {"發卡中心": "card_center"},
        }.get(s.scene, {}).copy()
        if s.scene == p.notebook.scene_id and "notebook" in p.started and not p.notebook.completed:
            names["櫃檯"] = "checkout"
            names["筆記本"] = "notebook_return" if p.notebook.has_notebook else "notebook_pickup"
        for name, code in names.items():
            point = s.action_points.get(s.scene, {}).get(name)
            if point is not None:
                yield Interaction(code, name, s.action_positions[s.scene, name], point)
        if s.scene == "campus" and "atm" in p.started:
            atm_pos = s.campus.atms["郵局"].entrance
            yield Interaction("atm", "郵局 ATM", atm_pos, box=make_interaction_box(atm_pos, scale=1.0))

    def nearby(self):
        s = self.scenes
        if not s.active_map.can_stand(s.player.position, s.player.radius):
            return None
        matches = []
        scale = max(1.0, getattr(s, "active_scale", 1.0)) if s.indoors else 1.0
        for action in self.candidates():
            reach = (14 if action.id == "class" else 8) * scale
            if action.box is not None:
                touching = (box_touches(action.box, s.player.position, s.player.radius)
                            or (action.point is not None and action.point.touches(s.player.position, s.player.radius)))
            elif action.point is not None:
                touching = action.point.touches(s.player.position, s.player.radius)
            else:
                touching = s.player.position.distance_to(action.position) <= reach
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

    def bookshop_exit_gate(self):
        s, p = self.scenes, self.progress
        point = s.nearby_checkpoint()
        bookshop = p.notebook.scene_id
        if point is None or s.scene != bookshop or not p.has_unpaid_notebook:
            return None
        destination = s.portal_links.get((s.scene, point.id))
        return destination if destination and destination[0] != bookshop else None

    def travel_gate(self):
        return self.library_gate() or self.bookshop_exit_gate()

    def before_travel(self, scene, checkpoint):
        if self.library_gate():
            if not self.progress.require_student_card("進入圖書館"):
                self.present("圖書館感應閘門", "「嗶——」閘門沒有反應。\n摸了摸口袋才發現學生證不見了……得先辦好掛失與補發才能入館。")
            else:
                self.present("圖書館感應閘門", "「嗶——」閘門亮起紅燈，入館需要感應學生證。\n（可按 B 開啟道具欄出示學生證）")
            return False
        if self.bookshop_exit_gate():
            if self.on_alarm is not None:
                self.on_alarm()
            self.present(
                "水木書苑 · 防盜門警報",
                "「嗶——嗶——！」\n門口的防盜感應門突然響了起來！\n\n店員從櫃檯探頭說：「同學不好意思，你手上的筆記本還沒結帳喔！如果暫時不買，可以先放回原本的書架。」",
            )
            return False
        return True

    @property
    def prompt(self):
        if self.library_gate() or self.bookshop_exit_gate():
            return None
        action = self.nearby()
        if action is None:
            return None
        if action.id == "notebook_pickup":
            return "空白鍵：拿取筆記本"
        if action.id == "notebook_return":
            return "空白鍵：放回筆記本"
        if action.id == "class":
            if self.progress.first.lesson_index == 0:
                return "空白鍵：坐下聽中文課"
            return f"空白鍵：坐下繼續聽中文課（{self.progress.first.lesson_index+1}/{len(LECTURE)}）"
        if action.id == "desk":
            return "空白鍵：整理校園生活紀錄" if self.progress.ending_available else "空白鍵：查看書桌（2 床）"
        if action.id.startswith("card_payment"):
            return "空白鍵：操作自動繳費機"
        return f"空白鍵：互動（{action.name}）"

    def say(self, title, body, speaker, portrait, choices=(), *, cancel_label=None, progress_badge=""):
        self.present(
            title, body, choices,
            cancel_label=cancel_label, kind="speech",
            speaker=speaker, portrait=portrait, progress_badge=progress_badge,
        )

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
                lamp = ("日光燈已經報修了，等派工來修就好。" if p.repair.completed else
                        "日光燈怎麼沒有亮……先用手機的宿舍修繕系統報修吧。" if p.repair.broken else
                        "這是我在禮齋 103 室的 2 床書桌，日光燈目前正常。")
                done = sum(t.status.value == "已完成" for t in p.tasks())
                total = len(p.tasks())
                self.say("我的書桌 · 左下角 2 床",
                         f"{lamp}\n目前待辦進度 {done} / {total} 項，等開學的事情都忙完，再回來把校園生活紀錄整理好。",
                         "我（內心）", "protagonist")
        elif action.id.startswith("card_payment"):
            self.kiosk.open(action.id)
        elif action.id == "card_center":
            self.say("駐警隊發卡中心",
                     "新學生證已經做好囉！請出示補卡繳費收據讓我核對一下。" if p.card.ready else
                     p.card.objective() if p.card.lost else
                     "這裡是學生證發卡中心，完成掛失、繳費並等製卡完成後，可以憑收據來領取新卡。",
                     "發卡中心人員", "security_staff")
        elif action.id == "class":
            self.show_class(action.data)
        elif action.id == "notebook_pickup":
            self.present("水木書苑", p.pickup_notebook())
        elif action.id == "notebook_return":
            self.present("水木書苑", p.return_notebook())
        elif action.id == "checkout":
            self.say("水木書苑櫃檯", "這本筆記本 60 元，拿給我結帳就可以了。\n（按 B 開啟道具欄出示筆記本）",
                     "水木書苑店員", "clerk")
        elif action.id == "atm":
            self.present("郵局 ATM", "ATM 螢幕顯示：「請插入金融卡」。\n（按 B 開啟道具欄出示金融卡）" if not p.atm.completed else
                         "剛剛已經提領過 500 元現金了。")
        elif action.id == "parcel":
            if e.family == "arrived" and not p.require_student_card("領取成績單包裹"):
                self.say("二區服務中心", "領包裹需要核對學生證喔，等你補發完再過來領，包裹會幫你保留。",
                         "二區服務中心人員", "dorm_staff")
                return True
            spoken = ("有你的掛號包裹到了！請出示學生證讓我核對一下身分。" if e.family == "arrived" else
                      "你的包裹剛剛已經領走囉。" if e.family == "collected" else
                      "目前沒有你的待領包裹喔，到貨時手機會收到通知。")
            self.say("宿舍包裹服務", spoken, "二區服務中心人員", "dorm_staff")
        elif action.id == "printer":
            self.present("圖書館影列印", "自助影列印機待機中。可放入成績單正本準備影列印，再以電子票證感應付費（共 2 元）。" if not e.printed else
                         "所需文件都已經影列印完成了。")
        elif action.id == "english_office":
            if not e.accepted and not p.require_student_card("英文免修交件"):
                self.say("綜二 R206", "交件時需要核對學生證喔，等你補發好再過來，已準備的文件不用重做。",
                         "綜二 R206 承辦人", "office_staff")
                return True
            self.say("綜二 R206 · 英文免修",
                     "辦理英文免修要備齊學生證、成績單正本與影本，以及申請單；從道具欄出示任一份，我會一起檢核喔。" if not e.accepted else
                     "你的免修申請已經正式受理，目前正在審查中囉。",
                     "綜二 R206 承辦人", "office_staff")
        return True

    def on_scene_entered(self):
        return

    def on_scene_changed(self, origin):
        self.seated_in_class = False
        if (origin == "campus") != (self.scenes.scene == "campus"):
            play_sfx("door")
        self.progress.repair.transition(self.progress, origin, self.scenes.scene)

    def _matching_seat(self, preferred=None):
        s = self.scenes
        if not self.seats:
            if self.seat is None:
                return None
            seat_reach = 14 * max(1.0, getattr(s, "active_scale", 1.0))
            return self.seat_chair if s.player.position.distance_to(self.seat) <= seat_reach else None
        candidates = [preferred] if preferred is not None else []
        candidates.extend(seat for seat in self.seats if seat is not preferred)
        matched = [
            seat for seat in candidates
            if box_touches(seat.box, s.player.position, s.player.radius)
            and s.active_map.can_move(s.player.position, seat.approach, s.player.radius)
        ]
        if not matched:
            return None
        return min(matched, key=lambda seat: s.player.position.distance_squared_to(seat.approach))

    def show_class(self, seat=None):
        s, p = self.scenes, self.progress
        if s.scene != CLASS_SCENE or p.first.completed or not s.active_map.can_stand(s.player.position, s.player.radius):
            return False
        chosen = self._matching_seat(seat)
        if chosen is None:
            return False
        if hasattr(chosen, "chair_pos"):
            self.seat_chair = chosen.chair_pos
        self.seated_in_class = True
        if self.on_sit is not None:
            self.on_sit()
        index = p.first.lesson_index
        title, body = LECTURE[index]
        spoken = body.removeprefix("老師：")

        def acknowledge():
            if (not s.active_map.can_stand(s.player.position, s.player.radius) or
                    self._matching_seat(chosen if hasattr(chosen, "box") else None) is None or
                    not p.acknowledge_class(s.scene, index)):
                self.seated_in_class = False
                self.say("中文課", "先回劉炯朗館 125 教室的任意空座位坐下繼續聽課吧，剛剛聽完的部分都有記下來。",
                         "我（內心）", "protagonist")
            elif p.first.completed:
                self.seated_in_class = False
                self.say("下課後的打算", AFTER_CLASS_STORY, "我（內心）", "protagonist")
            else:
                self.show_class(chosen if hasattr(chosen, "box") else None)

        label = "聽完說明，準備下課" if index == len(LECTURE)-1 else "聽完這段，繼續上課"
        self.say(
            f"中文課 {index+1}/{len(LECTURE)} · {title}",
            spoken,
            "中文課老師",
            "teacher",
            [(label, acknowledge)],
            cancel_label="暫停聽課",
            progress_badge=f"{index+1}/{len(LECTURE)} · {title}",
        )
        return True

    def transact(self, operation):
        """Only a real debit of cash or transit credit rings the register."""
        p = self.progress
        before = p.cash + p.transit
        result = operation()
        if p.cash + p.transit < before:
            play_sfx("payment")
        return result

    def _confirm(self, action_id, title, body, label, operation, *, result_speech=None):
        def commit():
            nearby = self.nearby()
            if nearby is None or nearby.id != action_id:
                self.present(title, "已離開辦理位置，這次操作尚未完成。請回到互動點再試。")
            else:
                msg = self.transact(operation)
                if result_speech is not None:
                    speaker, portrait = result_speech
                    self.say(title, msg, speaker, portrait)
                else:
                    self.present(title, msg)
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
                self.present("圖書館", "學生證核對完成，歡迎入館。學生證仍保留在道具欄。")
            else:
                self.present("圖書館入口", "請出示學生證。這項物品已保留，沒有交出。")
            return True
        if self.bookshop_exit_gate() and item == "notebook":
            self.present("水木書苑出入口", "請回到「筆記本」書架把筆記本放回原位，或到「櫃檯」結帳後再離開書苑。")
            return True
        action = self.nearby()
        if action is None:
            self.present(p.item_label(item), "附近沒有可接受這項物品的人員或設備。物品已保留。")
            return True
        if action.id == "notebook_return" and item == "notebook":
            self.present("水木書苑", p.return_notebook())
        elif action.id == "card_center" and item == "card_payment_receipt":
            self.say("駐警隊發卡中心", p.card.collect(p), "發卡中心人員", "security_staff")
        elif action.id == "parcel" and not p.has_student_card:
            p.require_student_card("領取成績單包裹")
            self.say("二區服務中心", "領包裹需要核對學生證喔，等你補發好再來，包裹會幫你保留。", "二區服務中心人員", "dorm_staff")
        elif action.id == "atm" and item == "bank_card":
            self._confirm("atm", "郵局 ATM", f"提款金額：500 元\n銀行餘額：{p.bank} 元\n現金：{p.cash} 元\n確認後才會扣除帳戶金額。",
                          "確認提領 500 元", p.withdraw)
        elif action.id == "checkout" and item == "notebook":
            self._confirm("checkout", "購買筆記本", f"筆記本：60 元\n目前現金：{p.cash} 元\n確認付款後，筆記本會保留在道具欄。",
                          "確認支付 60 元", p.buy_notebook, result_speech=("水木書苑店員", "clerk"))
        elif action.id == "parcel" and item == "student_card":
            self.say("二區服務中心", p.english.collect(p), "二區服務中心人員", "dorm_staff")
        elif action.id == "printer" and item == "ielts_original":
            self.present("影列印內容", p.english.load_printer(p))
        elif action.id == "printer" and item == "transit_card":
            self._confirm("printer", "影列印付款", f"成績單影本及免修申請單共 2 元\n電子票證餘額：{p.transit} 元",
                          "確認支付 2 元並列印", lambda: p.english.print_documents(p))
        elif action.id == "english_office":
            self.say("綜二 R206 · 文件檢核", p.english.submit(p, item), "綜二 R206 承辦人", "office_staff")
        else:
            self.present(action.name, "這裡不接受這項物品。物品已保留，請選擇正確的物品再試。")
        return True
