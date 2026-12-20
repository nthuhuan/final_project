"""Paired food-court portals, authored collision, and scene switching."""
import math
import os
from collections import defaultdict
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import Mock, patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.map_assets import indoor_map_path
from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap, IndoorRenderer
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.quest import FirstQuest, ATMQuest
from nthu_quest.portals import Checkpoint, pair_checkpoints, read_checkpoints, safe_spawn
from nthu_quest.scenes import INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom
from shared_maps import campus_map, interior_map


def svg(contents):
    return ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg" '
                         'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                         f'viewBox="0 0 240 240">{contents}</svg>')


class RasterMap(CampusMap):
    """Small, authored raster for safe-spawn tests using current collision."""

    def __init__(self, size=(60, 60), filled=True):
        self.size = size
        self.walkable = pygame.Mask(size, fill=filled)
        self.barrier_lines = {}
        self.collision_edges = {}


class PortalGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    @staticmethod
    def point(identifier, name):
        return Checkpoint(identifier, name, pygame.Mask((7, 7), fill=True), pygame.Rect(10, 10, 7, 7))

    def test_checkpoint_resolves_layer_and_nested_transforms(self):
        root = svg('<g inkscape:label="互動點" transform="scale(4)">'
                   '<g transform="translate(10 20)"><circle id="entry" '
                   'inkscape:label="小吃部1" cx="5" cy="6" r="3"/></g></g>')
        points = read_checkpoints(root, (60, 60), "互動點")
        self.assertEqual(set(points), {"entry"})
        point = points["entry"]
        self.assertEqual(point.name, "小吃部1")
        # Integer mask centroids can differ by one raster cell on each axis.
        self.assertLess(point.center.distance_to((15, 26)), 2)
        self.assertTrue(point.touches((15, 26), 1))
        self.assertFalse(point.touches((22, 26), 1))

    def test_hidden_checkpoints_and_unrelated_layers_are_ignored(self):
        root = svg('<g inkscape:label="地板"><circle id="floor" cx="40" cy="40" r="8"/></g>'
                   '<g inkscape:label="互動點" transform="scale(4)">'
                   '<circle id="visible" cx="15" cy="15" r="3"/>'
                   '<g style="display:none"><circle id="hidden" cx="30" cy="30" r="3"/></g>'
                   '</g>')
        self.assertEqual(set(read_checkpoints(root, (60, 60), "互動點")), {"visible"})

    def test_hole_is_not_an_interaction_and_spawn_remains_on_the_ring(self):
        root = svg('<g inkscape:label="互動點" transform="scale(4)">'
                   '<path id="ring" inkscape:label="小吃部1" fill-rule="evenodd" '
                   'd="M10 10 H30 V30 H10 Z M14 14 H26 V26 H14 Z"/></g>')
        point = read_checkpoints(root, (60, 60), "互動點")["ring"]
        self.assertFalse(point.touches((20, 20), 1), "A bounding-box hit must not fill an SVG hole")
        self.assertTrue(point.touches((12, 20), 1))
        landing = safe_spawn(RasterMap(), point, 1)
        self.assertTrue(point.touches(landing, 1))
        self.assertGreater(landing.distance_to((20, 20)), 3)

    def test_safe_spawn_searches_only_standable_positions_that_touch_the_portal(self):
        checkpoint = self.point("entry", "小吃部1")
        floor = RasterMap(filled=False)
        for y in range(8, 20):
            for x in range(8, 13):
                floor.walkable.set_at((x, y), 1)
        self.assertFalse(floor.can_stand(checkpoint.center, 1))
        landing = safe_spawn(floor, checkpoint, 1)
        self.assertTrue(floor.can_stand(landing, 1))
        self.assertTrue(checkpoint.touches(landing, 1))

    def test_safe_spawn_reports_an_unusable_portal_instead_of_jumping_elsewhere(self):
        floor = RasterMap(filled=False)
        for y in range(35, 50):
            for x in range(35, 50):
                floor.walkable.set_at((x, y), 1)
        with self.assertRaises(ValueError):
            safe_spawn(floor, self.point("entry", "小吃部1"), 1)

    def test_pairing_uses_labels_rather_than_unrelated_svg_ids(self):
        outside = {"external-7": self.point("external-7", "小吃部1"),
                   "library": self.point("library", "圖書館1")}
        inside = {"internal-42": self.point("internal-42", "小吃部1")}
        self.assertEqual(pair_checkpoints(outside, inside), {"internal-42": "external-7"})

    def test_missing_or_ambiguous_portal_names_are_rejected(self):
        one = self.point("one", "小吃部1")
        with self.assertRaises(ValueError):
            pair_checkpoints({}, {"one": one})
        with self.assertRaises(ValueError):
            pair_checkpoints({"a": self.point("a", "小吃部1"), "b": self.point("b", "小吃部1")},
                             {"one": one})
        with self.assertRaises(ValueError):
            pair_checkpoints({"one": one}, {"a": self.point("a", "小吃部1"),
                                            "b": self.point("b", "小吃部1")})


class IndoorOverviewCameraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    @staticmethod
    def offset_floor(rect):
        contents = ('<svg xmlns="http://www.w3.org/2000/svg" '
                    'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                    'viewBox="0 0 4000 3040">'
                    '<rect width="4000" height="3040" fill="#253d35"/>'
                    '<g inkscape:label="地板" transform="scale(4)">'
                    f'<rect x="{rect.x}" y="{rect.y}" width="{rect.w}" height="{rect.h}" fill="#e9e5dc"/>'
                    '</g><g inkscape:label="牆面"/><g inkscape:label="裝飾"/>'
                    '<g inkscape:label="文字" transform="scale(4)">'
                    '<text x="500" y="740">畫布外製圖文字</text></g>'
                    '<g inkscape:label="互動點"/></svg>')
        with TemporaryDirectory() as directory:
            path = Path(directory)/"offset-floor.svg"
            path.write_text(contents, encoding="utf-8")
            return InteriorMap(path)

    def assert_balanced(self, bounds, viewport, zoom, origin):
        center = pygame.Vector2(bounds.topleft)+pygame.Vector2(bounds.size)/2
        self.assertLess((center*zoom+origin).distance_to(viewport.center), 1e-7)
        first = pygame.Vector2(bounds.topleft)*zoom+origin
        last = pygame.Vector2(bounds.bottomright)*zoom+origin
        left, right = first.x-viewport.left, viewport.right-last.x
        top, bottom = first.y-viewport.top, viewport.bottom-last.y
        self.assertAlmostEqual(left, right, places=7)
        self.assertAlmostEqual(top, bottom, places=7)
        self.assertGreaterEqual(min(left, top), 20-1e-7)
        self.assertAlmostEqual(min(left, top), 20, places=7)

    def test_offset_floor_bounds_ignore_background_and_editor_text_and_stay_centered(self):
        for rect in (pygame.Rect(0, 0, 151, 91), pygame.Rect(820, 610, 170, 120),
                     pygame.Rect(40, 590, 300, 120), pygame.Rect(810, 30, 150, 160)):
            with self.subTest(floor=tuple(rect)):
                floor = self.offset_floor(rect)
                bounds = floor.overview_bounds
                self.assertEqual(bounds, floor.floor_mask.get_bounding_rects()[0])
                self.assertLess(bounds.w, floor.size[0])
                self.assertLess(bounds.h, floor.size[1])
                camera = Camera(5)
                camera.overview, camera.blend = True, 1
                for viewport in (pygame.Rect(0, 112, 880, 660), pygame.Rect(31, 21, 760, 900),
                                 pygame.Rect(100, 20, 1200, 520)):
                    for position in ((0, 0), (990, 750), rect.center):
                        zoom, origin = camera.transform(floor.size, position, viewport, overview_bounds=bounds)
                        self.assert_balanced(bounds, viewport, zoom, origin)

    def test_bounds_do_not_change_the_follow_endpoint_or_default_canvas_behavior(self):
        size = (1000, 760)
        bounds = pygame.Rect(70, 70, 721, 505)
        camera = Camera(5)
        for viewport in (pygame.Rect(0, 112, 880, 660), pygame.Rect(24, 16, 1600, 1000)):
            for position in ((-100, -100), (500, 380), (990, 750)):
                expected = camera.transform(size, position, viewport)
                with_bounds = camera.transform(size, position, viewport, overview_bounds=bounds)
                self.assertEqual(expected, with_bounds)

    def test_zoom_reversal_and_content_projection_are_continuous(self):
        size, position = (1000, 760), (990, 750)
        bounds = pygame.Rect(70, 70, 721, 505)
        viewport = pygame.Rect(0, 112, 880, 660)
        camera = Camera(5)
        # Probe both sides of intermediate states and the endpoint. This catches
        # a late snap to the floor center without imposing linear interpolation.
        for blend in (0, .01, .125, .25, .5, .75, .99, 1):
            camera.blend = max(0, blend-1e-7)
            first_zoom, first_origin = camera.transform(size, position, viewport, overview_bounds=bounds)
            camera.blend = min(1, blend+1e-7)
            last_zoom, last_origin = camera.transform(size, position, viewport, overview_bounds=bounds)
            self.assertLess(abs(first_zoom-last_zoom), 1e-4)
            self.assertLess(first_origin.distance_to(last_origin), .01)
        camera = Camera(5)
        camera.toggle()
        camera.update(.13)
        before = camera.transform(size, position, viewport, overview_bounds=bounds)
        camera.toggle()
        self.assertEqual(before, camera.transform(size, position, viewport, overview_bounds=bounds))
        camera.update(1e-6)
        after = camera.transform(size, position, viewport, overview_bounds=bounds)
        self.assertLess(abs(after[0]-before[0]), .001)
        self.assertLess(after[1].distance_to(before[1]), .1)
        camera.update(2)
        expected = Camera(5).transform(size, position, viewport)
        self.assertEqual(expected, camera.transform(size, position, viewport, overview_bounds=bounds))


class FoodCourtSceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.indoor = interior_map()
        cls.fengyun = {f"fengyun-{number}f": interior_map(f"fengyun-{number}f")
                       for number in (1, 2, 3)}
        cls.game_maps = {**cls.fengyun, **{scene: interior_map(scene)
                                         for scene in INDOOR_SCENES if scene not in cls.fengyun}}
        cls.links = pair_checkpoints(cls.campus.checkpoints, cls.indoor.checkpoints)
        cls.radius = math.ceil(Player.RADIUS / load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        # game.main() correctly closes pygame; each independent case reopens it.
        pygame.init()

    def manager(self, camera=None):
        player = Player(self.campus.landmarks["新齋"].entrance, radius=self.radius)
        return SceneManager(self.campus, self.indoor, player, camera or Camera())

    def enter(self, manager, inside_id=None):
        inside_id = inside_id or next(iter(self.links))
        outside = self.campus.checkpoints[self.links[inside_id]]
        manager.player.position.update(safe_spawn(self.campus, outside, self.radius))
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())
        self.assertTrue(manager.indoors)
        return inside_id

    def test_three_authored_entrances_have_unique_matches_and_safe_landings(self):
        self.assertEqual(len(self.links), 3)
        self.assertEqual({p.name for p in self.indoor.checkpoints.values()},
                         {"小吃部1", "小吃部2", "小吃部3"})
        for inside_id, outside_id in self.links.items():
            inside, outside = self.indoor.checkpoints[inside_id], self.campus.checkpoints[outside_id]
            self.assertEqual(inside.name, outside.name)
            for floor, point in ((self.indoor, inside), (self.campus, outside)):
                with self.subTest(name=point.name, floor=floor is self.indoor):
                    landing = safe_spawn(floor, point, self.radius)
                    self.assertTrue(floor.can_stand(landing, self.radius))
                    self.assertTrue(point.touches(landing, self.radius))

    def test_every_door_enters_and_returns_to_its_own_external_checkpoint(self):
        for inside_id, outside_id in self.links.items():
            with self.subTest(door=self.indoor.checkpoints[inside_id].name):
                manager = self.manager()
                self.enter(manager, inside_id)
                self.assertIs(manager.active_map, self.indoor)
                self.assertTrue(self.indoor.checkpoints[inside_id].touches(manager.player.position, self.radius))
                manager.release_space()
                manager.begin_frame()
                self.assertTrue(manager.press_space())
                self.assertFalse(manager.indoors)
                self.assertIs(manager.active_map, self.campus)
                self.assertTrue(self.campus.checkpoints[outside_id].touches(manager.player.position, self.radius))

    def test_leaving_through_a_different_door_uses_that_doors_external_match(self):
        first, second = list(self.links)[:2]
        manager = self.manager()
        self.enter(manager, first)
        manager.player.position.update(safe_spawn(self.indoor, self.indoor.checkpoints[second], self.radius))
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())
        self.assertTrue(self.campus.checkpoints[self.links[second]].touches(manager.player.position, self.radius))
        self.assertFalse(self.campus.checkpoints[self.links[first]].touches(manager.player.position, self.radius))

    def test_holding_space_and_repeated_events_cannot_bounce_between_scenes(self):
        manager = self.manager()
        self.enter(manager)
        for _ in range(3):
            manager.begin_frame()
            self.assertFalse(manager.press_space())
            self.assertTrue(manager.indoors)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())
        self.assertFalse(manager.indoors)

    def test_release_and_second_press_in_the_same_frame_still_switch_once(self):
        manager = self.manager()
        self.enter(manager)
        manager.release_space()
        self.assertFalse(manager.press_space())
        self.assertTrue(manager.indoors)

    def test_portal_has_priority_over_other_space_actions(self):
        manager = self.manager()
        outside = self.campus.checkpoints[next(iter(self.links.values()))]
        manager.player.position.update(safe_spawn(self.campus, outside, self.radius))
        other_action = Mock(return_value=True)
        manager.begin_frame()
        self.assertTrue(manager.press_space(other_action))
        self.assertTrue(manager.indoors)
        other_action.assert_not_called()

    def test_one_space_action_per_frame_even_after_release_or_arriving_at_a_portal(self):
        manager = self.manager()
        action = Mock(return_value=True)
        manager.begin_frame()
        self.assertTrue(manager.press_space(action))
        manager.release_space()
        self.assertFalse(manager.press_space(action))
        self.assertEqual(action.call_count, 1)
        outside = self.campus.checkpoints[next(iter(self.links.values()))]
        manager.player.position.update(safe_spawn(self.campus, outside, self.radius))
        manager.release_space()
        self.assertFalse(manager.press_space(action))
        self.assertFalse(manager.indoors)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space(action))
        self.assertTrue(manager.indoors)
        self.assertEqual(action.call_count, 1)

    def test_holding_space_from_far_away_does_not_withdraw_when_arriving_at_atm(self):
        manager = self.manager()
        atm = ATMQuest()
        target = self.campus.atms["郵局"].entrance

        def withdraw():
            reachable = self.campus.can_move(manager.player.position, target, self.radius)
            if not atm.can_interact(manager.player.position, target, reachable):
                return False
            atm.update(manager.player.position, target, interact=True, reachable=reachable)
            return True

        manager.begin_frame()
        self.assertFalse(manager.press_space(withdraw))
        manager.player.position.update(target)
        self.assertIsNone(manager.nearby_checkpoint())
        manager.begin_frame()
        self.assertFalse(manager.press_space(withdraw))
        self.assertFalse(atm.completed)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space(withdraw))
        self.assertTrue(atm.completed)

    def test_pressing_far_away_does_not_trigger_after_walking_into_a_portal(self):
        manager = self.manager()
        self.assertIsNone(manager.nearby_checkpoint())
        manager.begin_frame()
        self.assertFalse(manager.press_space())
        point = self.campus.checkpoints[next(iter(self.links.values()))]
        manager.player.position.update(safe_spawn(self.campus, point, self.radius))
        manager.begin_frame()
        self.assertFalse(manager.press_space())
        self.assertFalse(manager.indoors)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())

    def test_focus_loss_releases_the_key_and_prevents_a_same_frame_transition(self):
        manager = self.manager()
        self.enter(manager)
        manager.focus_lost()
        self.assertFalse(manager.press_space())
        self.assertTrue(manager.indoors)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())
        self.assertFalse(manager.indoors)

    def test_reset_returns_to_campus_and_prevents_another_transition_that_frame(self):
        manager = self.manager()
        self.enter(manager)
        manager.reset()
        self.assertFalse(manager.indoors)
        self.assertIs(manager.active_map, self.campus)
        self.assertEqual(manager.player.position, self.campus.landmarks["新齋"].entrance)
        outside = self.campus.checkpoints[next(iter(self.links.values()))]
        manager.player.position.update(safe_spawn(self.campus, outside, self.radius))
        manager.release_space()
        self.assertFalse(manager.press_space())

    def test_indoor_zoom_is_independent_and_outdoor_camera_state_survives(self):
        camera = Camera()
        camera.overview, camera.blend, camera.velocity = True, .7, .3
        manager = self.manager(camera)
        self.enter(manager)
        self.assertIsNot(manager.camera, camera)
        self.assertFalse(manager.camera.overview)
        manager.camera.toggle()
        manager.camera.update(2)
        manager.release_space()
        manager.begin_frame()
        self.assertTrue(manager.press_space())
        self.assertIs(manager.camera, camera)
        self.assertTrue(camera.overview)
        self.assertEqual((camera.blend, camera.velocity), (.7, .3))

    def test_runtime_keeps_tables_chairs_counters_bins_and_trimmed_boundary(self):
        for point in ((396, 405), (387, 399), (295, 490), (95, 310), (405, 332),
                      (422, 530), (527, 530), (846, 330), (680, 620)):
            with self.subTest(blocked=point):
                self.assertFalse(self.indoor.can_stand(point, 0))
        for point in ((90, 373), (782, 442), (580, 463), (268, 260), (234, 500),
                      (117, 510), (599, 395), (660, 536)):
            with self.subTest(walkable=point):
                self.assertTrue(self.indoor.can_stand(point, self.radius))
        player = Player((310, 490), radius=self.radius)
        for _ in range(60):
            player.move((-1, 0), 1/60, self.indoor)
            self.assertTrue(self.indoor.can_stand(player.position, self.radius))
        self.assertGreater(player.position.x, 302)

    def test_indoor_renderer_keeps_sidebar_clear_and_projects_actor_feet(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        screen = pygame.Surface((1200, 820))
        screen.fill("red")
        camera = Camera()
        position = pygame.Vector2(580, 463)
        actor = pygame.Surface((16, 24), pygame.SRCALPHA)
        actor.fill("magenta")
        renderer = IndoorRenderer(self.indoor)
        zoom, origin = renderer.draw(screen, camera, position, viewport, actor)
        self.assertGreater(zoom, 0)
        self.assertEqual(screen.get_at((900, 400)), pygame.Color("red"))
        point = position*zoom+origin-pygame.Vector2(0, 3*zoom)
        self.assertEqual(screen.get_at(tuple(map(round, point))), pygame.Color("magenta"))
        camera.toggle()
        camera.update(2)
        renderer.draw(screen, camera, position, viewport, actor)
        self.assertEqual(screen.get_at((900, 400)), pygame.Color("red"))

    def test_real_indoor_overview_centers_and_fits_the_floor_not_the_editor_canvas(self):
        bounds = self.indoor.overview_bounds
        floor_rects = self.indoor.floor_mask.get_bounding_rects()
        self.assertEqual(bounds, floor_rects[0].unionall(floor_rects[1:]))
        self.assertLess(bounds.w, self.indoor.size[0])
        self.assertLess(bounds.h, self.indoor.size[1])
        camera = Camera()
        camera.overview, camera.blend = True, 1
        for viewport in (pygame.Rect(0, 112, 880, 660), pygame.Rect(31, 21, 760, 900),
                         pygame.Rect(100, 20, 1200, 520)):
            for point in self.indoor.checkpoints.values():
                zoom, origin = camera.transform(self.indoor.size, point.center, viewport,
                                                overview_bounds=bounds)
                IndoorOverviewCameraTests.assert_balanced(self, bounds, viewport, zoom, origin)
                canvas_zoom = min((viewport.w-40)/self.indoor.size[0],
                                  (viewport.h-40)/self.indoor.size[1])
                self.assertGreater(zoom, canvas_zoom)

    def test_full_map_actor_and_portal_overlays_share_the_centered_projection(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        screen = pygame.Surface((1200, 820))
        screen.fill("red")
        actor = pygame.Surface((16, 24), pygame.SRCALPHA)
        actor.fill("magenta")
        position = pygame.Vector2(580, 463)
        camera = Camera()
        camera.overview, camera.blend = True, 1
        renderer = IndoorRenderer(self.indoor)
        zoom, origin = renderer.draw(screen, camera, position, viewport, actor)
        bounds = self.indoor.overview_bounds
        center = pygame.Vector2(bounds.topleft)+pygame.Vector2(bounds.size)/2
        IndoorOverviewCameraTests.assert_balanced(self, bounds, viewport, zoom, origin)
        actors = pygame.mask.from_threshold(screen, pygame.Color("magenta"), (1, 1, 1, 255)).get_bounding_rects()
        self.assertEqual(len(actors), 1)
        feet = position*zoom+origin
        self.assertLess(pygame.Vector2(actors[0].midbottom).distance_to(feet), 1)
        # World overlays consume the same renderer transform as the actor.
        for point in self.indoor.checkpoints.values():
            projected = point.center*zoom+origin
            expected = pygame.Vector2(viewport.center)+(point.center-center)*zoom
            self.assertLess(projected.distance_to(expected), 1e-7)
            self.assertTrue(viewport.collidepoint(projected))
            pygame.draw.circle(screen, "cyan", projected, 3)
            self.assertEqual(screen.get_at(tuple(map(round, projected))), pygame.Color("cyan"))
        self.assertEqual(screen.get_at((900, 400)), pygame.Color("red"))
        # The margin shows the floor background; smoothscale may round a flat colour down a level or two.
        margin = screen.get_at((viewport.left+2, viewport.centery))
        background = pygame.Color("#253d35")
        self.assertTrue(all(abs(margin[i]-background[i]) <= 3 for i in range(3)), margin)

    def test_authoring_footers_are_removed_without_rebuilding_user_portals(self):
        label = "{http://www.inkscape.org/namespaces/inkscape}label"
        workspace = Path(__file__).resolve().parents[1]
        root = ET.parse(indoor_map_path("foodcourt-1f")).getroot()
        rebuilt = ET.fromstring(runpy.run_path(str(workspace/"tools/build_foodcourt.py"))["build"]())
        for source in (root, rebuilt):
            texts = ["".join(node.itertext()).strip() for node in source.findall(".//{*}text")]
            self.assertFalse(any(text.startswith("依平面圖") for text in texts))
            self.assertFalse(any("內部檢查點圖層留空" in text for text in texts))
        group = next(g for g in root.findall("{*}g") if g.get(label) == "互動點")
        expected = {"小吃部1": ("path113-1", 76.2033, 374.23108),
                    "小吃部2": ("path113-1-5", 326.20331, 565.46716),
                    "小吃部3": ("path113-1-1", 781.19531, 441.31857)}
        self.assertEqual(len(group), 3)
        for point in group:
            identifier, x, y = expected[point.get(label)]
            self.assertEqual(point.get("id"), identifier)
            self.assertTrue(point.get("d"))
            center = self.indoor.checkpoints[identifier].center
            self.assertLess(center.distance_to((x, y)), 20)

    def run_game(self, arguments, events, pressed=None, first=None, atm=None):
        """Run real SDL event handling; rendering itself has a separate test."""
        from nthu_quest import game

        first = first or FirstQuest()
        atm = atm or ATMQuest()
        recorded = {"frames": [], "managers": []}

        def create_scenes(*args):
            manager = SceneManager(*args)
            recorded["managers"].append(manager)
            return manager

        class FastClock:
            def tick(self, rate):
                return 16

        class TestRenderer:
            def __init__(self, floor):
                self.floor = floor

            def prepare_overview(self, *args, **kwargs):
                pass

            def apply_construction(self, *args, **kwargs):
                pass

            def draw(self, screen, camera, position, viewport, player_image=None):
                recorded["frames"].append({"map": self.floor, "position": position.copy(),
                                           "completed": (first.completed, atm.completed)})
                screen.fill("#253d35", viewport)
                return camera.transform(self.floor.size, position, viewport)

        states = pressed or [{} for _ in events]
        def load_interior(filename=None):
            return self.indoor if filename is None else self.game_maps[Path(filename).stem]

        with patch.object(sys, "argv", ["main.py", *arguments]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "InteriorMap", side_effect=load_interior), \
             patch.object(game, "CampusRenderer", TestRenderer), \
             patch.object(game, "IndoorRenderer", TestRenderer), \
             patch.object(game, "SceneManager", side_effect=create_scenes), \
             patch.object(game, "FirstQuest", return_value=first), \
             patch.object(game, "ATMQuest", return_value=atm), \
             patch.object(pygame.time, "Clock", FastClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, state) for state in states]), \
             patch.object(pygame.key, "get_focused", return_value=True), \
             patch.object(pygame.key, "stop_text_input", wraps=pygame.key.stop_text_input) as stop_text:
            game.main()
            recorded["stop_text_count"] = stop_text.call_count
        recorded["quests"] = first, atm
        return recorded

    def test_game_loop_cannot_complete_campus_or_atm_tasks_from_indoor_coordinates(self):
        for selection, target in ((1, self.campus.landmarks["第四綜合大樓"].entrance),
                                  (2, self.campus.atms["郵局"].entrance)):
            with self.subTest(quest=selection):
                first, atm = FirstQuest(), ATMQuest()
                events = [[pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                          [pygame.event.Event(pygame.QUIT)]]
                with patch.object(first, "update", wraps=first.update) as first_update, \
                     patch.object(atm, "update", wraps=atm.update) as atm_update:
                    result = self.run_game(["--scene", "foodcourt", "--quest", str(selection),
                                            "--at", *map(str, target)], events, first=first, atm=atm)
                self.assertTrue(all(frame["map"] is self.indoor for frame in result["frames"]))
                self.assertEqual(first_update.call_count, 0)
                self.assertEqual(atm_update.call_count, 0)
                self.assertFalse(first.completed)
                self.assertFalse(atm.completed)

    def test_game_loop_atm_requires_fresh_space_not_e_shift_hold_or_repeat(self):
        atm = ATMQuest()
        target = self.campus.atms["郵局"].entrance
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LSHIFT)],
            [],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        pressed = [{pygame.K_LSHIFT: True}, {pygame.K_SPACE: True}, {pygame.K_SPACE: True}]+[{}]*8
        result = self.run_game(["--scene", "campus", "--quest", "2", "--at", *map(str, target)], events,
                               pressed=pressed, atm=atm)
        self.assertEqual([frame["completed"][1] for frame in result["frames"]],
                         [False]*7+[True]*4)

    def test_game_loop_switches_preserves_tasks_recovers_focus_and_resets_to_dorm(self):
        inside_id = next(iter(self.links))
        outside = self.campus.checkpoints[self.links[inside_id]]
        outside_position = safe_spawn(self.campus, outside, self.radius)
        first, atm = FirstQuest(completed=True), ATMQuest(completed=True)
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=1),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m),
             pygame.event.Event(pygame.WINDOWFOCUSLOST)],
            [pygame.event.Event(pygame.WINDOWFOCUSGAINED),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        # Stop before each portal press. Focus loss still suppresses movement.
        pressed = [{}, {}, {}, {pygame.K_d: True}, {}, {}, {}, {}]
        result = self.run_game(["--scene", "campus", "--at", *map(str, outside_position)], events, pressed, first, atm)
        self.assertEqual([frame["map"] is self.indoor for frame in result["frames"]],
                         [False, True, True, True, False, False, False, False])
        self.assertEqual(result["frames"][1]["position"],
                         safe_spawn(self.indoor, self.indoor.checkpoints[inside_id], self.radius))
        self.assertEqual(result["frames"][4]["position"], outside_position)
        self.assertTrue(all(frame["completed"] == (True, True) for frame in result["frames"]))
        self.assertEqual(result["managers"][0].scene, "campus")
        self.assertEqual(result["managers"][0].player.position, outside_position)
        self.assertEqual(result["stop_text_count"], 2)


if __name__ == "__main__":
    unittest.main()
