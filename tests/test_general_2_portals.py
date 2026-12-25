"""Three authored entrances, stairs and elevator shafts; disconnected 2F wings."""
from collections import defaultdict
import copy
import hashlib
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
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.portals import Checkpoint
from nthu_quest.quest import FirstQuest, ATMQuest, NotebookQuest
from nthu_quest.scenes import ACTION_POINTS, INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom
from nthu_quest.progress import Progress
from nthu_quest.interactions import WorldActions
from nthu_quest.hud import HUD
from shared_maps import campus_map, interior_map

FLOORS = ("general-2-1f", "general-2-2f")


class General2PortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.assets = [ROOT/"map-settings.json", *MAP_ROOT.rglob("*.svg")]
        cls.hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in cls.assets}
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        cls.interiors = {scene: interior_map(scene) for scene in INDOOR_SCENES}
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
        matches = [p for p in floor.checkpoints.values() if p.name == name]
        self.assertEqual(len(matches), 1, (scene, name))
        return matches[0]

    def place(self, manager, scene, name):
        manager.enter_scene(scene, self.point(scene, name).id)
        self.assertEqual(manager.nearby_checkpoint().name, name)

    @staticmethod
    def press(manager, callback=None):
        manager.release_space()
        manager.begin_frame()
        return manager.press_space(callback)

    def landed(self, manager, scene, name):
        self.assertEqual(manager.scene, scene)
        self.assertEqual(manager.nearby_checkpoint().name, name)
        self.assertTrue(manager.active_map.can_stand(manager.player.position, self.radius))

    def eligible(self, floor):
        mask = floor.walkable.copy()
        for dy in range(-self.radius, self.radius+1):
            for dx in range(-self.radius, self.radius+1):
                if dx*dx+dy*dy <= self.radius*self.radius:
                    mask = mask.overlap_mask(floor.walkable, (-dx, -dy))
        return mask

    def test_all_nine_active_indoor_points_have_safe_landings(self):
        manager = self.manager()
        for scene, count in zip(FLOORS, (6, 3)):
            self.assertEqual(sum(s == scene for s, _ in manager.portal_spawns), count)
            for name in (p.name for p in self.interiors[scene].checkpoints.values()
                         if p.name not in ACTION_POINTS.get(scene, set())):
                self.place(manager, scene, name)
                self.landed(manager, scene, name)

    def test_three_campus_entrances_round_trip_to_their_own_markers(self):
        for number in (1, 2, 3):
            with self.subTest(entrance=number):
                manager = self.manager()
                name = f"第二綜合大樓{number}"
                self.place(manager, "campus", name)
                self.assertIn("進入第二綜合大樓 1F", manager.prompt)
                self.assertTrue(self.press(manager))
                self.landed(manager, FLOORS[0], name)
                manager.begin_frame()
                self.assertFalse(manager.press_space())
                self.assertTrue(self.press(manager))
                self.landed(manager, "campus", name)

    def test_elevators_keep_the_same_shaft_in_all_six_directions(self):
        for source, destination in (FLOORS, FLOORS[::-1]):
            for number in (1, 2, 3):
                with self.subTest(source=source, shaft=number):
                    manager = self.manager()
                    name = f"選擇樓層{number}"
                    self.place(manager, source, name)
                    self.assertEqual(manager.prompt, "空白鍵：選擇樓層")
                    self.assertTrue(self.press(manager))
                    self.assertEqual(manager.floor_menu_title, "第二綜合大樓 · 選擇樓層")
                    self.assertEqual([s for s, _ in manager.floor_choices], list(FLOORS))
                    manager.move_floor_selection(1)
                    self.assertFalse(manager.press_space())
                    self.assertTrue(self.press(manager))
                    self.landed(manager, destination, name)
                    manager.begin_frame()
                    self.assertFalse(manager.press_space())
                    self.assertFalse(manager.floor_menu_open)

    def test_current_floor_cancel_and_focus_loss_never_move_between_shafts(self):
        for scene in FLOORS:
            for number in (1, 2, 3):
                manager = self.manager()
                self.place(manager, scene, f"選擇樓層{number}")
                start = manager.player.position.copy()
                self.press(manager)
                self.press(manager)
                self.assertFalse(manager.floor_menu_open)
                self.assertEqual(manager.player.position, start)
                self.press(manager)
                self.assertTrue(manager.cancel_floor_selection())
                self.assertEqual(manager.player.position, start)
                self.press(manager)
                manager.focus_lost()
                self.assertFalse(manager.floor_menu_open)
                self.assertEqual(manager.player.position, start)

    def test_first_floor_connects_all_routes_but_second_floor_wings_stay_separate(self):
        manager = self.manager()

        def position(scene, name):
            spawn = manager.portal_spawns[scene, self.point(scene, name).id]
            return tuple(round(v) for v in spawn)

        first = self.eligible(self.interiors[FLOORS[0]])
        component = first.connected_component(position(FLOORS[0], "選擇樓層2"))
        self.assertTrue(all(component.get_at(tuple(round(v) for v in pos))
                            for (scene, _), pos in manager.portal_spawns.items() if scene == FLOORS[0]))
        second = self.eligible(self.interiors[FLOORS[1]])
        left = second.connected_component(position(FLOORS[1], "選擇樓層2"))
        right = second.connected_component(position(FLOORS[1], "選擇樓層1"))
        for name in ("選擇樓層2", "選擇樓層3"):
            self.assertTrue(left.get_at(position(FLOORS[1], name)), name)
            self.assertFalse(right.get_at(position(FLOORS[1], name)), name)
        for name in ("選擇樓層1",):
            self.assertTrue(right.get_at(position(FLOORS[1], name)), name)
            self.assertFalse(left.get_at(position(FLOORS[1], name)), name)

    def test_206_and_copier_are_safe_contextual_actions_and_never_portals(self):
        manager = self.manager()
        for scene, name in ((FLOORS[1], "第二綜合大樓206"), ("library-1f", "影印機")):
            self.place(manager, scene, "選擇樓層1" if scene in FLOORS else "選擇樓層")
            point = self.point(scene, name)
            manager.player.position.update(point.center)
            self.assertNotIn((scene, point.id), manager.portal_links)
            self.assertNotIn((scene, point.id), manager.portal_spawns)
            self.assertIn(name, manager.action_points.get(scene, {}))
            approach = manager.action_positions[scene, name]
            self.assertTrue(manager.active_map.can_stand(approach, self.radius))
            self.assertTrue(point.touches(approach, self.radius))
            self.assertNotIn(point, manager.checkpoints)
            self.assertIsNone(manager.prompt)
            self.assertIsNone(manager.nearby_service_point())
            self.assertFalse(self.press(manager))
            self.assertEqual(manager.scene, scene)
        # These points are required now that gameplay uses them.
        for scene, names in {"general-2-2f": {"第二綜合大樓206"}, "library-1f": {"影印機"}}.items():
            floor = copy.copy(self.interiors[scene])
            floor.checkpoints = {key: p for key, p in floor.checkpoints.items() if p.name not in names}
            with self.subTest(scene=scene), self.assertRaisesRegex(ValueError, "缺少互動點"):
                self.manager({scene: floor})

    def test_missing_duplicate_and_unknown_active_points_are_rejected(self):
        for name in ("選擇樓層3", "選擇樓層1"):
            broken = copy.copy(self.interiors[FLOORS[1]])
            broken.checkpoints = {key: p for key, p in broken.checkpoints.items() if p.name != name}
            with self.subTest(missing=name), self.assertRaisesRegex(ValueError, "缺少互動點"):
                self.manager({FLOORS[1]: broken})
        for name in ("選擇樓層2", "未配對"):
            broken = copy.copy(self.interiors[FLOORS[1]])
            point = self.point(FLOORS[1], "選擇樓層2")
            broken.checkpoints = {**broken.checkpoints, "extra":
                                  Checkpoint("extra", name, point.mask, point.bounds.copy())}
            with self.subTest(extra=name), self.assertRaisesRegex(ValueError, "重複|未配對"):
                self.manager({FLOORS[1]: broken})

    def test_document_handover_uses_authored_contact_and_never_consumes_a_wrong_item(self):
        manager = self.manager()
        p = Progress()
        notices = []
        world = WorldActions(manager, p, lambda *args, **kwargs: notices.append(args))
        manager.enter_scene("general-2-2f")
        manager.player.position.update(manager.action_positions["general-2-2f", "第二綜合大樓206"])
        manager.begin_frame()
        self.assertEqual(world.nearby().id, "english_office")
        original_items = p.inventory.items[:]
        world.use_item("bank_card")
        self.assertEqual(p.inventory.items, original_items)
        with patch.object(manager.active_map, "can_move", return_value=False):
            self.assertIsNone(world.nearby())
            world.use_item("student_card")
        self.assertFalse(p.english.checked)
        self.assertEqual(p.inventory.items, original_items)
        self.assertTrue(notices)

    def test_navigation_leaves_the_disconnected_wing_instead_of_pointing_through_the_wall(self):
        manager = self.manager()
        self.place(manager, "general-2-2f", "選擇樓層3")
        p = Progress()
        p.track("english")
        p.english.read("english")
        p.english.printed = True
        world = WorldActions(manager, p, lambda *args: None)
        target = manager.action_positions["general-2-2f", "第二綜合大樓206"]
        source_component = world.navigator.component(manager.scene, manager.player.position)
        self.assertNotEqual(source_component, world.navigator.component(manager.scene, target))
        navigation = world.navigation()
        self.assertIsNotNone(navigation)
        self.assertNotEqual(navigation[1], target)
        self.assertEqual(world.navigator.component(manager.scene, navigation[1]), source_component)

    def test_library_gate_checks_the_selected_item_and_keeps_the_student_card(self):
        manager = self.manager()
        p = Progress()
        notices = []
        world = WorldActions(manager, p, lambda *args: notices.append(args))
        self.place(manager, "learning-center-1f", "圖書館")
        self.assertFalse(world.before_travel("library-1f", "unused"))
        world.use_item("bank_card")
        self.assertEqual(manager.scene, "learning-center-1f")
        manager.begin_frame()
        world.use_item("student_card")
        self.assertEqual(manager.scene, "library-1f")
        self.assertIn("student_card", p.inventory)

    def test_complete_untracked_exemption_uses_phone_and_actual_service_points(self):
        manager = self.manager()
        p = Progress()
        ui = HUD(p)
        world = WorldActions(manager, p, ui.present)

        def phone_choose(label):
            options = ui.phone.view().options
            ui.phone.indices[ui.phone.path[-1]] = next(i for i, option in enumerate(options) if option.label == label)
            ui.phone.choose()

        def read(topic):
            ui.phone.go("article", topic)
            self.assertTrue(ui.phone.knows(topic), "Opening an article records it immediately")
            ui.phone.back()

        def place_action(scene, name):
            manager.enter_scene(scene)
            manager.player.position.update(manager.action_positions[scene, name])

        def hand(item):
            p.inventory.select(item)
            manager.release_space(); manager.begin_frame()
            self.assertTrue(manager.press_space(item_action=lambda: world.use_item(p.inventory.selected)))

        read("english")
        ui.phone.go("chat")
        phone_choose("家人")
        # Chat quick replies stay in the conversation; no result page to close.
        phone_choose("請家人寄成績單正本")
        phone_choose("傳送完整收件資料")
        ui.phone.go("wait")
        phone_choose("休息一小時")  # waiting reports on the same page
        phone_choose("休息一小時")
        read("parcel")
        place_action("li-dorm-1f", "二區服務中心")
        hand("student_card")
        self.assertIn("ielts_original", p.inventory)
        ui.dismiss()
        ui.phone.go("form")
        for answer in ("IELTS", "6.5", "內容和成績單正本相符", "送出申請表"):
            phone_choose(answer)
        ui.phone.back()
        read("printing")
        place_action("library-1f", "影印機")
        hand("ielts_original"); ui.dismiss()
        with patch("nthu_quest.interactions.play_sfx") as play:
            hand("transit_card")
            self.assertEqual(p.transit, 10, "Opening the payment confirmation must not charge the card")
            play.assert_not_called()
            manager.release_space(); manager.begin_frame()
            manager.press_space(item_action=ui.activate)
            manager.begin_frame()
            self.assertFalse(manager.press_space(item_action=ui.activate))
            play.assert_called_once_with("payment")
        self.assertEqual(p.transit, 8)
        self.assertIn("english_form", p.inventory)
        self.assertNotIn("atm", p.started)
        ui.dismiss()
        place_action("general-2-2f", "第二綜合大樓206")
        hand("english_form")  # with every document in hand, one showing hands over the set
        ui.dismiss()
        self.assertTrue(p.english.accepted)
        self.assertIn("student_card", p.inventory)
        self.assertIn("ielts_original", p.inventory)
        self.assertIn("english_receipt", p.inventory)
        self.assertNotIn("ielts_copy", p.inventory)
        self.assertNotIn("english_form", p.inventory)
        self.assertEqual(p.tracked, "campus")
        self.assertEqual((p.cash, p.bank), (0, 1000))

    def test_campus_legend_groups_all_three_entrances(self):
        groups = {title: {p.name for p in points} for title, points in self.manager().campus_groups}
        self.assertEqual(groups["第二綜合大樓"], {f"第二綜合大樓{n}" for n in (1, 2, 3)})

    def test_real_sdl_elevator_three_reaches_the_left_wing_and_preserves_quests(self):
        from nthu_quest import game
        manager = self.manager()
        start = manager.portal_spawns[FLOORS[0], self.point(FLOORS[0], "選擇樓層3").id]
        first, atm, notebook = FirstQuest(completed=True), ATMQuest(completed=True), NotebookQuest(has_notebook=True)
        frames, record = [], {}
        events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                  [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)],
                  [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
                  [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                   pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                  [pygame.event.Event(pygame.QUIT)]]

        def create_manager(*args):
            record["manager"] = SceneManager(*args)
            return record["manager"]

        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                frames.append((self.floor, position.copy(), record["manager"].floor_menu_open))
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        with patch.object(sys, "argv", ["main.py", "--scene", FLOORS[0], "--at", *map(str, start)]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=lambda filename=None:
                          self.foodcourt if filename is None else self.interiors[Path(filename).stem]), \
             patch.object(game, "SceneManager", side_effect=create_manager), \
             patch.object(game, "CampusRenderer", Renderer), patch.object(game, "IndoorRenderer", Renderer), \
             patch.object(game, "FirstQuest", return_value=first), patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(game, "NotebookQuest", return_value=notebook), \
             patch.object(pygame.time, "Clock", return_value=Mock(tick=lambda rate: 16)), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, {pygame.K_d: i > 0}) for i in range(len(events))]):
            game.main()
        self.assertTrue(all(f is self.interiors[FLOORS[0]] and p == start and menu
                            for f, p, menu in frames[:3]))
        self.landed(record["manager"], FLOORS[1], "選擇樓層3")
        self.assertTrue(first.completed and atm.completed and notebook.has_notebook)
        self.assertFalse(notebook.completed)

    def test_travel_never_changes_authored_maps_or_settings(self):
        manager = self.manager()
        for number in (1, 2, 3):
            self.place(manager, FLOORS[0], f"選擇樓層{number}")
            self.press(manager)
            manager.move_floor_selection(1)
            self.press(manager)
        self.assertEqual({p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.assets}, self.hashes)

    def test_general_2_walk_on_stairs_are_aligned_and_switch_1f_and_2f_without_jump(self):
        from nthu_quest.interior import IndoorRenderer

        stairs = ("west-stairs", "central-stairs", "south-stairs")
        f1, f2 = self.interiors["general-2-1f"], self.interiors["general-2-2f"]
        self.assertEqual(f1.size, f2.size)
        self.assertEqual(set(f1.stair_transitions), set(stairs))
        self.assertEqual(set(f2.stair_transitions), set(stairs))
        for stair_id in stairs:
            z1, z2 = f1.stair_transitions[stair_id], f2.stair_transitions[stair_id]
            self.assertEqual((z1.role, z2.role), ("bottom", "top"), stair_id)
            self.assertEqual(tuple(z1.origin), tuple(z2.origin), stair_id)
            self.assertEqual((z1.half_width, z1.half_depth, z1.flight_length),
                             (z2.half_width, z2.half_depth, z2.flight_length), stair_id)
            self.assertEqual(z1.stairwell_bounds(), z2.stairwell_bounds(), stair_id)

        def walk_until(manager, direction, predicate, max_steps=240):
            last_before_switch = manager.player.position.copy()
            for _ in range(max_steps):
                manager.begin_frame()
                before = manager.player.position.copy()
                manager.player.move(direction, 1 / 60, manager.active_map)
                last_before_switch = manager.player.position.copy()
                manager.check_stair_transition(before)
                if predicate():
                    return True, last_before_switch
            return False, last_before_switch

        for stair_id in stairs:
            with self.subTest(stair_id=stair_id):
                manager = self.manager()
                manager.enter_scene("general-2-1f")
                z1 = f1.stair_transitions[stair_id]
                u_frac = 0.78 if stair_id == "central-stairs" else 0.55
                start_up = z1.world_point(-z1.half_width * u_frac, -z1.half_depth - 14.0)
                self.assertTrue(f1.can_stand(start_up, self.radius))
                manager.player.position.update(start_up)
                manager._stair_approach = None
                entered, _ = walk_until(manager, z1.into_axis,
                                        lambda: z1.local_coords(manager.player.position)[1] >= 0.0)
                self.assertTrue(entered, f"enter 1F {stair_id}")
                self.assertEqual(z1.dim_factor(manager.player.position), 1.0)
                switched, pre_switch = walk_until(manager, z1.side_axis,
                                                  lambda: manager.scene == "general-2-2f")
                self.assertTrue(switched, f"1F -> 2F {stair_id}")
                self.assertAlmostEqual(manager.player.position.distance_to(pre_switch), 0.0, places=5)

                z2 = f2.stair_transitions[stair_id]
                start_dn = z2.world_point(z2.half_width * u_frac, -z2.half_depth - 14.0)
                self.assertTrue(f2.can_stand(start_dn, self.radius))
                manager.player.position.update(start_dn)
                manager._stair_approach = None
                entered, _ = walk_until(manager, z2.into_axis,
                                        lambda: z2.local_coords(manager.player.position)[1] >= 0.0)
                self.assertTrue(entered, f"enter 2F {stair_id}")
                switched, pre_switch = walk_until(manager, -z2.side_axis,
                                                  lambda: manager.scene == "general-2-1f")
                self.assertTrue(switched, f"2F -> 1F {stair_id}")
                self.assertAlmostEqual(manager.player.position.distance_to(pre_switch), 0.0, places=5)

                # 1F closed DOWN side and 2F closed UP side are blocked.
                self.assertFalse(f1.can_stand(
                    z1.world_point(z1.half_width * u_frac, -z1.half_depth - 20.0), 0))
                self.assertFalse(f2.can_stand(
                    z2.world_point(-z2.half_width * u_frac, -z2.half_depth - 20.0), 0))

        # Standing in front of the central elevator does not dim; inside stairwell does dim.
        elev = self.point("general-2-1f", "選擇樓層1").center
        self.assertEqual(f1.stair_transitions["central-stairs"].dim_factor(elev), 0.0)
        renderer = IndoorRenderer(f1)
        self.assertIsNotNone(renderer.stair_dim_state(f1.stair_transitions["central-stairs"].origin, Camera()))

    def test_the_central_lift_opens_onto_the_corridor_between_the_doors_of_the_stairs(self):
        left, middle, right = 1811.4, 1852.35, 1893.3
        for scene, open_door, shut_door in (("general-2-1f", left, right), ("general-2-2f", right, left)):
            floor = self.interiors[scene]
            lift = self.point(scene, "選擇樓層1")
            for x in (left, middle, right):  # One recess of the corridor, without a wall in front.
                self.assertTrue(floor.can_move((x, 315), (x, 345), self.radius), (scene, x))
                self.assertTrue(floor.can_move((x, 345), (middle, 345), self.radius), (scene, x))
            self.assertTrue(lift.touches((middle, 345), self.radius))
            self.assertFalse(floor.can_stand((middle, 375), 0))
            self.assertTrue(floor.can_move((open_door, 345), (open_door, 400), self.radius), scene)
            self.assertFalse(floor.can_move((shut_door, 345), (shut_door, 358), self.radius), scene)
            self.assertFalse(floor.can_stand((shut_door, 385), 0), scene)

    def test_the_central_stairs_run_round_the_lift_from_corridor_to_corridor(self):
        left, right, back = 1811.4, 1893.3, 421
        climb = [(left, 340), (left, 380), (left, back), (right, back), (right, 380), (right, 340), (right, 315)]
        descent = [(right, 340), (right, 380), (right, back), (left, back), (left, 380), (left, 340), (left, 315)]
        for start, route in (("general-2-1f", climb), ("general-2-2f", descent)):
            with self.subTest(start=start):
                manager = self.manager()
                manager.enter_scene(start)
                player = manager.player
                player.position.update(route[0][0], 315)
                manager._stair_approach = None
                switched_at = []
                for target in map(pygame.Vector2, route):
                    for _ in range(400):
                        if player.position.distance_to(target) < 2:
                            break
                        manager.begin_frame()
                        before, scene = player.position.copy(), manager.scene
                        player.move((target - player.position).normalize(), 1 / 60, manager.active_map)
                        if manager.check_stair_transition(before):
                            switched_at.append((scene, manager.scene, player.position.x))
                    self.assertLess(player.position.distance_to(target), 2, (manager.scene, tuple(target)))
                (source, target, x), = switched_at
                self.assertEqual({source, target}, set(FLOORS))
                self.assertEqual(source, start)
                self.assertAlmostEqual(x, 1852.35, delta=8)  # Halfway along the flight behind the lift.


if __name__ == "__main__":
    unittest.main()
