"""Scene/contact checks shared by prompts, ordinary actions and item handovers."""
from .strings import tr
from dataclasses import dataclass

import pygame

from .achievements import NOTEBOOK_THIEF
from .audio import play_sfx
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
        if not p.navigation_on:
            return None
        if (p.ending_available or p.ready_to_return_home) and self.desk is not None:
            return ROOM_SCENE, self.desk, tr('interactions.navigation_target_01')
        if p.tracked == "campus" and not p.first.completed:
            if s.scene == CLASS_SCENE:
                nearest = self.nearest_seat()
                if nearest is not None:
                    return CLASS_SCENE, nearest.approach, tr('interactions.navigation_target_02')
                return (CLASS_SCENE, self.seat, tr('interactions.navigation_target_02')) if self.seat is not None else None
            points = s.maps.get(CLASS_SCENE)
            if points is None:
                return None
            door = next(point for point in points.checkpoints.values() if point.name == "劉炯朗館125")
            return CLASS_SCENE, s.portal_spawns[CLASS_SCENE, door.id], tr('interactions.navigation_target_03')
        if p.tracked == "atm" and not p.atm.completed:
            return "campus", s.campus.atms["郵局"].entrance, tr('interactions.navigation_target_04')
        if p.tracked == "card" and not p.card.completed:
            if p.card.reported and not p.card.paid:
                if p.cash < 200:
                    return "campus", s.campus.atms["郵局"].entrance, tr('interactions.navigation_target_05')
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
            yield Interaction("desk", tr('interactions.candidates_01'), self.desk,
                              box=make_interaction_box(self.desk, scale=scale))
        if s.scene == CLASS_SCENE and not p.first.completed:
            if self.seats:
                for seat in self.seats:
                    yield Interaction("class", tr('interactions.candidates_02'), seat.approach, box=seat.box, data=seat)
            elif self.seat is not None:
                yield Interaction("class", tr('interactions.candidates_02'), self.seat,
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
            yield Interaction("atm", tr('interactions.navigation_target_04'), atm_pos, box=make_interaction_box(atm_pos, scale=1.0))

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
            if not self.progress.require_student_card(tr('interactions.before_travel_01')):
                self.present(tr('interactions.before_travel_02'), tr('interactions.before_travel_03'))
            else:
                self.present(tr('interactions.before_travel_02'), tr('interactions.before_travel_04'))
            return False
        if self.bookshop_exit_gate():
            self.progress.unlock_achievement(NOTEBOOK_THIEF)
            if self.on_alarm is not None:
                self.on_alarm()
            self.present(
                tr('interactions.before_travel_05'),
                tr('interactions.before_travel_06'),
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
            return tr('interactions.prompt_01')
        if action.id == "notebook_return":
            return tr('interactions.prompt_02')
        if action.id == "class":
            if self.progress.first.lesson_index == 0:
                return tr('interactions.prompt_03')
            return tr('interactions.prompt_04', value=(self.progress.first.lesson_index+1), value_2=(len(LECTURE)))
        if action.id == "desk":
            return tr('interactions.prompt_05') if self.progress.ending_available else tr('interactions.prompt_06')
        if action.id.startswith("card_payment"):
            return tr('interactions.prompt_07')
        return tr('interactions.prompt_08', name=(action.name))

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
                self._confirm("desk", tr('interactions.interact_01'), p.life_record(), tr('interactions.interact_02'),
                              lambda: tr('interactions.interact_03') if p.finish() else tr('interactions.interact_04'))
            else:
                lamp = (tr('interactions.lamp_01') if p.repair.completed else
                        tr('interactions.lamp_02') if p.repair.broken else
                        tr('interactions.lamp_03'))
                done = sum(t.status.value == "已完成" for t in p.tasks())
                total = len(p.tasks())
                self.say(tr('interactions.interact_05'),
                         tr('interactions.interact_06', lamp=(lamp), done=(done), total=(total)),
                         tr('interactions.interact_07'), "protagonist")
        elif action.id.startswith("card_payment"):
            self.kiosk.open(action.id)
        elif action.id == "card_center":
            self.say(tr('interactions.interact_08'),
                     tr('interactions.interact_09') if p.card.ready else
                     p.card.objective() if p.card.lost else
                     tr('interactions.interact_10'),
                     tr('interactions.interact_11'), "security_staff")
        elif action.id == "class":
            self.show_class(action.data)
        elif action.id == "notebook_pickup":
            self.present("水木書苑", p.pickup_notebook())
        elif action.id == "notebook_return":
            self.present("水木書苑", p.return_notebook())
        elif action.id == "checkout":
            self.say(tr('interactions.interact_12'), tr('interactions.interact_13'),
                     tr('interactions.interact_14'), "clerk")
        elif action.id == "atm":
            self.present(tr('interactions.navigation_target_04'), tr('interactions.interact_15') if not p.atm.completed else
                         tr('interactions.interact_16'))
        elif action.id == "parcel":
            if e.family == "arrived" and not p.require_student_card(tr('interactions.interact_17')):
                self.say("二區服務中心", tr('interactions.interact_18'),
                         tr('interactions.interact_19'), "dorm_staff")
                return True
            spoken = (tr('interactions.spoken_01') if e.family == "arrived" else
                      tr('interactions.spoken_02') if e.family == "collected" else
                      tr('interactions.spoken_03'))
            self.say(tr('interactions.interact_20'), spoken, tr('interactions.interact_19'), "dorm_staff")
        elif action.id == "printer":
            self.present(tr('interactions.interact_21'), tr('interactions.interact_22') if not e.printed else
                         tr('interactions.interact_23'))
        elif action.id == "english_office":
            if not e.accepted and not p.require_student_card(tr('interactions.interact_24')):
                self.say(tr('interactions.interact_25'), tr('interactions.interact_26'),
                         tr('interactions.interact_27'), "office_staff")
                return True
            self.say(tr('interactions.interact_28'),
                     tr('interactions.interact_29') if not e.accepted else
                     tr('interactions.interact_30'),
                     tr('interactions.interact_27'), "office_staff")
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
        spoken = body.removeprefix(tr('interactions.spoken_04'))

        def acknowledge():
            if (not s.active_map.can_stand(s.player.position, s.player.radius) or
                    self._matching_seat(chosen if hasattr(chosen, "box") else None) is None or
                    not p.acknowledge_class(s.scene, index)):
                self.seated_in_class = False
                self.say(tr('interactions.acknowledge_01'), tr('interactions.acknowledge_02'),
                         tr('interactions.interact_07'), "protagonist")
            elif p.first.completed:
                self.seated_in_class = False
                self.say(tr('interactions.acknowledge_03'), AFTER_CLASS_STORY, tr('interactions.interact_07'), "protagonist")
            else:
                self.show_class(chosen if hasattr(chosen, "box") else None)

        label = tr('interactions.label_01') if index == len(LECTURE)-1 else tr('interactions.label_02')
        self.say(
            tr('interactions.show_class_01', value=(index+1), value_2=(len(LECTURE)), title=(title)),
            spoken,
            tr('interactions.show_class_02'),
            "teacher",
            [(label, acknowledge)],
            cancel_label=tr('interactions.show_class_03'),
            progress_badge=tr('interactions.format_01', value=(index + 1), value_2=(len(LECTURE)), title=(title)),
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
                self.present(title, tr('interactions.commit_01'))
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
            self.present(tr('interactions.use_item_01'), tr('interactions.use_item_02'))
            return True
        if item == "repair_receipt" and p.repair.completed:
            self.present(tr('interactions.use_item_03'), p.repair.receipt.render())
            return True
        gate = self.library_gate()
        if gate:
            if not p.require_student_card(tr('interactions.before_travel_01')):
                self.present(tr('interactions.use_item_04'), tr('interactions.use_item_05'))
            elif item == "student_card":
                s.enter_scene(*gate)
                self.present("圖書館", tr('interactions.use_item_06'))
            else:
                self.present(tr('interactions.use_item_04'), tr('interactions.use_item_07'))
            return True
        if self.bookshop_exit_gate() and item == "notebook":
            self.present(tr('interactions.use_item_08'), tr('interactions.use_item_09'))
            return True
        action = self.nearby()
        if action is None:
            self.present(p.item_label(item), tr('interactions.use_item_10'))
            return True
        if action.id == "notebook_return" and item == "notebook":
            self.present("水木書苑", p.return_notebook())
        elif action.id == "card_center" and item == "card_payment_receipt":
            self.say(tr('interactions.interact_08'), p.card.collect(p), tr('interactions.interact_11'), "security_staff")
        elif action.id == "parcel" and not p.has_student_card:
            p.require_student_card(tr('interactions.interact_17'))
            self.say("二區服務中心", tr('interactions.use_item_11'), tr('interactions.interact_19'), "dorm_staff")
        elif action.id == "atm" and item == "bank_card":
            self._confirm("atm", tr('interactions.navigation_target_04'), tr('interactions.use_item_12', bank=(p.bank), cash=(p.cash)),
                          tr('interactions.use_item_13'), p.withdraw)
        elif action.id == "checkout" and item == "notebook":
            self._confirm("checkout", tr('interactions.use_item_14'), tr('interactions.use_item_15', cash=(p.cash)),
                          tr('interactions.use_item_16'), p.buy_notebook, result_speech=(tr('interactions.interact_14'), "clerk"))
        elif action.id == "parcel" and item == "student_card":
            self.say("二區服務中心", p.english.collect(p), tr('interactions.interact_19'), "dorm_staff")
        elif action.id == "printer" and item == "ielts_original":
            self.present(tr('interactions.use_item_17'), p.english.load_printer(p))
        elif action.id == "printer" and item == "transit_card":
            self._confirm("printer", tr('interactions.use_item_18'), tr('interactions.use_item_19', transit=(p.transit)),
                          tr('interactions.use_item_20'), lambda: p.english.print_documents(p))
        elif action.id == "english_office":
            self.say(tr('interactions.use_item_21'), p.english.submit(p, item), tr('interactions.interact_27'), "office_staff")
        else:
            self.present(action.name, tr('interactions.use_item_22'))
        return True
