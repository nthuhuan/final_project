"""Authored Liu Hall entrances and the separate, right-facing R125 classroom."""
from collections import defaultdict
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from nthu_quest.map_assets import MAP_ROOT, indoor_map_path
from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap
from nthu_quest.interactions import WorldActions
from nthu_quest.map_manager import CampusMap
from nthu_quest.navigation import Navigator
from nthu_quest.player import Player
from nthu_quest.portals import Checkpoint
from nthu_quest.progress import Progress
from nthu_quest.scenes import INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom
from nthu_quest.hud import HUD
from nthu_quest.course import CLASS_SCENE, LECTURE


class EEPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.assets = [ROOT/"map-settings.json", *MAP_ROOT.rglob("*.svg")]
        cls.hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in cls.assets}
        cls.campus = CampusMap()
        cls.foodcourt = InteriorMap()
        cls.interiors = {scene: InteriorMap(indoor_map_path(scene)) for scene in INDOOR_SCENES}
        cls.radius = math.ceil(Player.RADIUS/load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        pygame.init()

    def manager(self, overrides=None):
        player = Player(self.campus.landmarks["新齋"].entrance, radius=self.radius)
        return SceneManager(self.campus, self.foodcourt, player, Camera(),
                            {**self.interiors, **(overrides or {})})

    def point(self, scene, name):
        floor = self.campus if scene == "campus" else self.interiors[scene]
        points = [p for p in floor.checkpoints.values() if p.name == name]
        self.assertEqual(len(points), 1)
        return points[0]

    def place(self, manager, scene, name):
        manager.enter_scene(scene, self.point(scene, name).id)
        self.assertEqual(manager.nearby_checkpoint().name, name)

    @staticmethod
    def press(manager, *args, **kwargs):
        manager.release_space()
        manager.begin_frame()
        return manager.press_space(*args, **kwargs)

    def landed(self, manager, scene, name):
        self.assertEqual(manager.scene, scene)
        self.assertEqual(manager.nearby_checkpoint().name, name)
        self.assertTrue(manager.active_map.can_stand(manager.player.position, self.radius))

    def eligible(self, floor):
        result = floor.walkable.copy()
        for dy in range(-self.radius,self.radius+1):
            for dx in range(-self.radius,self.radius+1):
                if dx*dx+dy*dy <= self.radius*self.radius:
                    result = result.overlap_mask(floor.walkable,(-dx,-dy))
        return result

    def test_all_three_campus_entrances_return_to_the_same_authored_entrance(self):
        for n in (1,2,3):
            manager = self.manager()
            name = f"劉炯朗館{n}"
            self.place(manager,"campus",name)
            self.assertIn("進入劉炯朗館 1F",manager.prompt)
            self.assertTrue(self.press(manager))
            self.landed(manager,"ee-1f",name)
            manager.begin_frame()
            self.assertFalse(manager.press_space())
            self.assertTrue(self.press(manager))
            self.landed(manager,"campus",name)

    def test_classroom_uses_its_single_door_for_both_directions(self):
        manager = self.manager()
        self.place(manager,"ee-1f","劉炯朗館125")
        self.assertIn("前往劉炯朗館 125室",manager.prompt)
        self.assertTrue(self.press(manager))
        self.landed(manager,"ee-125","劉炯朗館125")
        self.assertTrue(self.press(manager))
        self.landed(manager,"ee-1f","劉炯朗館125")
        self.assertEqual(sum(scene=="ee-125" for scene,_ in manager.portal_spawns),1)

    def test_every_first_floor_portal_and_all_classroom_aisles_are_reachable(self):
        manager = self.manager()
        for scene in ("ee-1f","ee-125"):
            points = [tuple(map(round,p)) for (s,_),p in manager.portal_spawns.items() if s==scene]
            component = self.eligible(self.interiors[scene]).connected_component(points[0])
            self.assertTrue(all(component.get_at(p) for p in points),scene)
            if scene=="ee-125":
                cases = json.loads((indoor_map_path("ee-125").with_suffix(".validation.json")).read_text(encoding="utf-8"))
                for item in cases["walkable_points"]:
                    with self.subTest(aisle=item["name"]):
                        self.assertTrue(component.get_at(tuple(map(round,item["point"]))))

    def test_overview_room_is_solid_and_detail_is_entered_only_by_pressing_space(self):
        manager = self.manager()
        self.place(manager,"ee-1f","劉炯朗館125")
        floor = manager.active_map
        self.assertFalse(floor.can_stand((175,282.5),0))
        for _ in range(120):
            manager.player.move((0,1),1/60,floor)
        self.assertEqual(manager.scene,"ee-1f")
        self.assertLess(manager.player.position.y,225)
        self.assertTrue(self.press(manager))
        self.landed(manager,"ee-125","劉炯朗館125")

    def test_48_chairs_face_the_right_hand_boards_and_lectern(self):
        floor = self.interiors["ee-125"]
        groups = {}
        for element in floor.root.iter():
            if element.get("data-kind"):
                groups.setdefault(element.get("data-kind"),[]).append(element)
        self.assertEqual(len(groups["double-desk"]),24)
        self.assertEqual(len(groups["student-chair"]),48)
        self.assertTrue(all(e.get("data-facing")=="right" for e in groups["student-chair"]))
        self.assertTrue(all(e.get("data-seats")=="2" for e in groups["double-desk"]))
        for kind in ("chalkboard","projection-screen","lectern"):
            self.assertEqual(len(groups[kind]),1)
            element = groups[kind][0]
            point = (float(element.get("x"))+float(element.get("width"))/2,
                     float(element.get("y"))+float(element.get("height"))/2)
            self.assertGreater(point[0],600)
            self.assertFalse(floor.can_stand(point,0))
            if kind=="lectern":
                self.assertGreater(point[1],400)

    def test_future_elevator_markers_are_preserved_but_inactive(self):
        manager = self.manager()
        manager.enter_scene("ee-1f")
        self.assertEqual(len(self.interiors["ee-1f"].checkpoints),7)
        self.assertNotIn("ee-1f",manager.elevators)
        for n in (1,2,3):
            point = self.point("ee-1f",f"選擇樓層{n}")
            self.assertNotIn(("ee-1f",point.id),manager.portal_spawns)
            manager.player.position.update(point.center)
            self.assertIsNone(manager.prompt)
            self.assertFalse(self.press(manager))
        self.assertFalse(any(f"ee-{n}f" in INDOOR_SCENES for n in range(2,9)))

    def test_navigation_and_current_missions_can_leave_the_classroom(self):
        manager = self.manager()
        manager.enter_scene("ee-125")
        manager.player.position.update(590,260)
        nav = Navigator(manager)
        destination = manager.campus.atms["郵局"].entrance
        result = nav.toward("campus",destination,"郵局 ATM")
        self.assertEqual(result[0],"ee-125")
        self.assertTrue(self.point("ee-125","劉炯朗館125").touches(result[1],self.radius))
        self.place(manager,"ee-1f","劉炯朗館125")
        result = nav.toward("campus",destination,"郵局 ATM")
        names = {self.point("ee-1f",f"劉炯朗館{n}").name for n in (1,2,3)}
        self.assertIn(result[2].split(" → ")[0],names)
        progress = Progress()
        world = WorldActions(manager,progress,Mock())
        before = (progress.cash,progress.bank,progress.transit,progress.inventory.items[:])
        self.press(manager,world.interact,before_travel=world.before_travel)
        self.assertEqual((progress.cash,progress.bank,progress.transit,progress.inventory.items[:]),before)

    def test_unpaired_or_duplicated_room_markers_still_fail_clearly(self):
        for name in ("劉炯朗館125","未配對"):
            floor = copy.copy(self.interiors["ee-125"])
            p = self.point("ee-125","劉炯朗館125")
            floor.checkpoints = {**floor.checkpoints,"duplicate":
                                  Checkpoint("duplicate",name,p.mask,p.bounds.copy())}
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,"重複|未配對"):
                self.manager({"ee-125":floor})

    def test_real_sdl_input_enters_the_hall_and_classroom_without_bouncing(self):
        from nthu_quest import game
        manager = self.manager()
        start = manager.portal_spawns["campus",self.point("campus","劉炯朗館2").id]
        hall_door = manager.portal_spawns["ee-1f",self.point("ee-1f","劉炯朗館125").id]
        down=lambda:pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE)
        up=lambda:pygame.event.Event(pygame.KEYUP,key=pygame.K_SPACE)
        repeat=lambda:pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE,repeat=1)
        events=[[down()],[repeat()],[up(),down()],[up(),down()],
                [up(),down()],[repeat()],
                [pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)],
                [up(),down()],
                [pygame.event.Event(pygame.QUIT)]]
        record,frames={"frame":0},[]

        def create_manager(*args):
            record["manager"]=SceneManager(*args)
            return record["manager"]

        def next_events():
            index=record["frame"];record["frame"]+=1
            if index==4:
                record["manager"].player.position.update(hall_door)
            return events[index]

        class Renderer:
            def __init__(self,floor):self.floor=floor
            def prepare_overview(self,*args,**kwargs):pass
            def apply_construction(self,*args):pass
            def draw(self,screen,camera,position,viewport,player_image=None):
                frames.append(record["manager"].scene)
                screen.fill("#253d35",viewport)
                return camera.transform(self.floor.size,position,viewport)

        with patch.object(sys,"argv",["main.py","--scene","campus","--at",*map(str,start)]), \
             patch.object(game,"CampusMap",return_value=self.campus), \
             patch.object(game,"InteriorMap",side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.interiors[Path(filename).stem]), \
             patch.object(game,"SceneManager",side_effect=create_manager), \
             patch.object(game,"CampusRenderer",Renderer),patch.object(game,"IndoorRenderer",Renderer), \
             patch.object(pygame.time,"Clock",return_value=Mock(tick=lambda rate:16)), \
             patch.object(pygame.event,"get",side_effect=next_events), \
             patch.object(pygame.key,"get_focused",return_value=True), \
             patch.object(pygame.key,"get_pressed",return_value=defaultdict(bool)):
            game.main()
        self.assertEqual(frames,["ee-1f","ee-1f","campus","ee-1f","ee-125","ee-125","ee-125","ee-1f","ee-1f"])
        self.landed(record["manager"],"ee-1f","劉炯朗館125")

    def test_lecture_requires_sitting_at_empty_seat_and_classmates_leave_after_class(self):
        from nthu_quest.course import classroom_npcs
        manager = self.manager()
        p = Progress(); p.track("english")
        ui = HUD(p)
        seated_facing = []
        world = WorldActions(manager, p, ui.present, on_sit=lambda: seated_facing.append("right"))
        npcs = classroom_npcs(manager)
        self.assertGreaterEqual(len(npcs), 10)
        self.assertIsNotNone(world.seat)
        self.assertTrue(self.interiors[CLASS_SCENE].can_stand(world.seat, self.radius))

        # Entering the classroom does not auto-start the lecture; player must walk to the seat.
        manager.enter_scene(CLASS_SCENE)
        world.on_scene_entered()
        self.assertIsNone(ui.dialog)
        self.assertFalse(world.seated_in_class)
        self.assertFalse(world.show_class())

        # Walk to the empty seat and press Space to sit down and start listening.
        manager.player.position.update(world.seat)
        self.assertIn("坐下", world.prompt)
        self.assertTrue(world.interact())
        self.assertTrue(world.seated_in_class)
        self.assertEqual(seated_facing, ["right"])
        self.assertIn("中文課 1/4", ui.dialog.title)
        self.assertEqual(ui.dialog.kind, "speech")
        self.assertEqual(ui.dialog.portrait, "teacher")
        self.assertFalse(p.first.completed)
        self.press(manager, item_action=ui.activate)
        self.assertEqual(p.first.lesson_index, 1)
        manager.release_space()
        self.assertFalse(manager.press_space(item_action=ui.activate))
        self.assertEqual(p.first.lesson_index, 1)
        ui.dismiss()
        manager.enter_scene("ee-1f")
        world.on_scene_changed(CLASS_SCENE)
        self.assertFalse(world.seated_in_class)
        self.assertIsNone(ui.dialog)
        self.assertNotIn("notebook", p.started)

        # Returning and sitting back down resumes from section 2.
        manager.enter_scene(CLASS_SCENE)
        manager.player.position.update(world.seat)
        self.assertTrue(world.interact())
        self.assertIn("中文課 2/4", ui.dialog.title)
        for _ in range(1, len(LECTURE)):
            self.press(manager, item_action=ui.activate)
        self.assertTrue(p.first.completed)
        self.assertFalse(world.seated_in_class)
        self.assertEqual(ui.dialog.kind, "speech")
        self.assertEqual(ui.dialog.portrait, "protagonist")
        self.assertIn("抄筆記", ui.dialog.body)
        self.assertTrue({"notebook", "enrollment"} <= p.started)
        self.assertNotIn("notebook", p.inventory)
        self.assertEqual(p.tracked, "english")
        # After class finishes, the seat interaction is no longer active.
        self.assertIsNone(world.nearby())
        before = len(p.notifications)
        self.assertFalse(world.interact())
        self.assertEqual(len(p.notifications), before)

    def test_initial_class_navigation_uses_the_liu_hall_portals_then_guides_to_seat(self):
        manager = self.manager()
        world = WorldActions(manager, Progress(), Mock())
        target = world.navigation()
        self.assertIsNotNone(target)
        self.assertEqual(target[0], "campus")
        self.assertIn(target[2].split(" → ")[0], {f"劉炯朗館{n}" for n in (1, 2, 3)})
        self.assertIn("125", target[2])
        manager.enter_scene(CLASS_SCENE)
        seat_target = world.navigation()
        self.assertIsNotNone(seat_target)
        self.assertEqual(seat_target[0], CLASS_SCENE)
        self.assertIn("空座位", seat_target[2])

    def test_sdl_enrollment_confirmation_and_reset_use_the_phone_controls(self):
        from nthu_quest import game
        record, frames = {}, []
        original_progress = game.Progress

        def create_progress(*args):
            record["progress"] = original_progress(*args)
            return record["progress"]

        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]

        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                p = record["progress"]
                frames.append((p.first.completed, p.enrollment.confirmed,
                               sum(n.title == "中文課加簽完成" for n in p.notifications)))
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        with patch.object(sys, "argv", ["main.py", "--quest", "5", "--preview", "enrollment-approved", "--phone", "enrollment"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.interiors[Path(filename).stem]), \
             patch.object(game, "CampusRenderer", Renderer), patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(game, "Progress", side_effect=create_progress), \
             patch.object(pygame.time, "Clock", return_value=Mock(tick=lambda rate:16)), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "get_pressed", return_value=defaultdict(bool)):
            game.main()
        self.assertEqual(frames, [(True, True, 1)]*6)
        self.assertTrue(record["progress"].enrollment.sent)
        self.assertIn("enrollment", record["progress"].started)

    def test_campus_legend_and_travel_preserve_all_authored_assets(self):
        manager = self.manager()
        groups = {title:{p.name for p in points} for title,points in manager.campus_groups}
        self.assertEqual(groups["劉炯朗館"],{f"劉炯朗館{n}" for n in (1,2,3)})
        self.place(manager,"ee-1f","劉炯朗館125")
        self.press(manager)
        self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.assets},self.hashes)


if __name__=="__main__":
    unittest.main()
