"""Height-aware Fengyun traversal and actor/deck compositing regressions."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE, Prop
from nthu_quest.camera import Camera
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.interior import InteriorMap
from nthu_quest.map_assets import indoor_map_path
from nthu_quest.map_manager import CampusMap
from nthu_quest.navigation import Navigator
from nthu_quest.campus_weather import WindGust
from nthu_quest.oloo import Oloo
from nthu_quest.player import Player
from nthu_quest.scenes import SceneManager
from shared_maps import campus_map, interior_map


class BridgeLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.real = campus_map()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.real.elevation = "ground"

    def campus(self):
        with TemporaryDirectory() as directory:
            filename = Path(directory)/"bridge.svg"
            filename.write_text('''<svg xmlns="http://www.w3.org/2000/svg"
              xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 800 800">
              <g inkscape:label="terrain"><rect width="800" height="800"/></g>
              <g inkscape:label="road"><path d="M100 400 H700" fill="none" stroke="gray" stroke-width="60"/></g>
              <g inkscape:label="小徑"><path id="path149" d="M400 200 V600" fill="none" stroke="yellow" stroke-width="40"/></g>
              <g inkscape:label="圍欄障壁" fill="none" stroke="black" stroke-width="5">
                <path id="path150" d="M376 205 V595"/><path id="path151" d="M424 205 V595"/>
              </g></svg>''', encoding="utf-8")
            return CampusMap(filename)

    def test_ground_crosses_both_rails_without_collision_or_wall_normal(self):
        campus = self.campus()
        self.assertFalse(campus.barrier_lines)
        self.assertTrue(campus.bridge_barrier_lines)
        self.assertTrue(campus.can_move((80, 100), (120, 100), 2))
        for x in (94, 106):
            self.assertTrue(campus.walkable.get_at((x, 100)))
            self.assertTrue(campus.can_stand((x, 100), 2))
            self.assertIsNone(campus.wall_normal((x-2, 100), 2, pygame.Vector2(1, 0)))
        player = Player((80, 100), radius=2, speed=80)
        for _ in range(6):
            player.move((1, 0), .1, campus)
        self.assertGreater(player.position.x, 120)
        self.assertEqual(player.elevation, "ground")

    def test_bridge_cannot_leave_side_and_probes_never_change_height(self):
        campus = self.campus()
        campus.elevation = "bridge"
        self.assertTrue(campus.can_stand((100, 100), 2))
        self.assertFalse(campus.can_stand((94, 100), 2))
        self.assertFalse(campus.can_stand((110, 100), 2))
        self.assertFalse(campus.can_move((100, 100), (115, 100), 2))
        self.assertIsNotNone(campus.wall_normal((103, 100), 2, pygame.Vector2(1, 0)))
        campus.can_move((100, 55), (100, 45), 2)
        self.assertEqual(campus.elevation, "bridge")
        player = Player((100, 100), radius=2, speed=80)
        for _ in range(10):
            player.move((1, 0), .1, campus)
        self.assertLess(player.position.x, 105)
        self.assertEqual(player.elevation, "bridge")

    def test_parked_scooter_uses_its_own_elevation_in_wind(self):
        campus = self.campus()
        campus.oloo_lines = [((20, 20), (40, 20))]
        rental = Oloo(campus)
        rental.facing = "right"
        campus.elevation = "bridge"
        rental.park(Player((100, 100), radius=1, speed=45))
        campus.elevation = "ground"
        wind = WindGust()
        wind.remaining = 3
        wind.direction.update(1, 0)
        for _ in range(10):
            rental.update_parked(.1, wind)
        self.assertTrue(100 < rental.parked.x < 105)
        self.assertEqual(rental.parked_level, "bridge")
        self.assertEqual(campus.elevation, "ground")

    def test_north_gate_enters_bridge_and_exits_to_upper_road(self):
        campus = self.campus()
        player = Player((100, 45), radius=2, speed=80)
        for _ in range(5):
            player.move((0, 1), .1, campus)
        self.assertEqual((campus.elevation, player.elevation), ("bridge", "bridge"))
        for _ in range(6):
            player.move((0, -1), .1, campus)
        self.assertEqual((campus.elevation, player.elevation), ("ground", "ground"))

    def test_north_gate_validates_the_entire_collision_disk_before_raising(self):
        campus = self.real
        direction = (campus.bridge_south-campus.bridge_north).normalize()
        normal = direction.rotate(90)
        for radius, lateral in ((1, 4), (2, -2.5), (2, 3.5), (2, 4.5)):
            with self.subTest(radius=radius, lateral=lateral):
                campus.elevation = "ground"
                start = campus.bridge_north+direction*.5+normal*lateral
                end = campus.bridge_north+direction*2+normal*lateral
                self.assertTrue(campus.can_stand(start, radius))
                self.assertFalse(campus.can_move(start, end, radius))
                self.assertEqual(campus.elevation, "ground")

    def test_ground_movement_cannot_enter_the_upstairs_portal(self):
        campus = self.real
        direction = (campus.bridge_south-campus.bridge_north).normalize()
        player = Player(campus.bridge_south-direction*14, radius=2, speed=80)
        for _ in range(12):
            player.move(direction, .1, campus)
        self.assertEqual(player.elevation, "ground")
        self.assertFalse(campus.bridge_portal.touches(player.position, player.radius))
        # Established portal tools place directly at safe_spawn without moving.
        landing = campus.bridge_portal.center
        self.assertTrue(campus.can_stand(landing, player.radius))
        self.assertTrue(campus.can_move(landing, landing, player.radius))

    def test_actual_lower_road_remains_walkable_under_fengyun_bridge(self):
        campus = self.real
        region = next(shape.bounds for shape in campus.render_shapes if shape.id == "path149").inflate(20, 20)
        points = [point for edge in campus.road_network.edges if edge.path_id == "road-mid-048"
                  for point in edge.points if region.collidepoint(point)]
        self.assertGreater(len(points), 10)
        self.assertTrue(all(campus.can_stand(point, 2) for point in points))
        for a, b in zip(points, points[1:]):
            self.assertTrue(campus.can_move(a, b, 2))

    def test_ground_cannot_use_the_elevated_deck_to_climb_the_hillside(self):
        campus = self.real
        start = pygame.Vector2(1514.4, 2632.0)
        self.assertTrue(campus.can_stand(start, 1))
        hillside = next(shape for shape in campus.render_shapes if shape.id == "path35")
        for t in (.1, .2, .3, .4, .5):
            point = campus.bridge_north.lerp(campus.bridge_south, t)
            pixel = tuple(map(round, point))
            self.assertTrue(hillside.mask.get_at((pixel[0]-hillside.bounds.x,
                                                 pixel[1]-hillside.bounds.y)))
            self.assertTrue(campus.walkway_mask.get_at(pixel), "Deck still excludes decorative forest")
            self.assertTrue(campus.bridge_walkable.get_at(pixel))
            self.assertFalse(campus.walkable.get_at(pixel), "Only the elevated deck crosses this hillside")
            self.assertFalse(campus.can_stand(point, 1))
        player = Player(start, radius=1, speed=80)
        direction = (campus.bridge_north-start).normalize()
        for _ in range(20):
            player.move(direction, .05, campus)
            self.assertEqual(player.elevation, "ground")
            self.assertTrue(campus.can_stand(player.position, player.radius))
        self.assertGreater(campus.bridge_coordinate(player.position), 20)
        self.assertFalse(campus.can_move(start, (1521, 2573.2), 1))

    def test_actual_north_gate_crosses_the_hillside_on_the_deck_and_returns(self):
        campus = self.real
        direction = (campus.bridge_south-campus.bridge_north).normalize()
        player = Player(campus.bridge_north-direction*7, radius=1, speed=80)
        self.assertTrue(campus.can_move(player.position, campus.bridge_portal.center, player.radius))
        self.assertEqual(campus.elevation, "ground", "Swept probes must not commit a height change")
        for _ in range(12):
            player.move(direction, .02, campus)
            self.assertTrue(campus.can_stand(player.position, player.radius))
        self.assertEqual((player.elevation, campus.elevation), ("bridge", "bridge"))
        self.assertGreater(campus.bridge_coordinate(player.position), 10)
        self.assertFalse(campus.walkable.get_at(tuple(map(round, player.position))))
        for _ in range(12):
            player.move(-direction, .02, campus)
            self.assertTrue(campus.can_stand(player.position, player.radius))
        self.assertEqual((player.elevation, campus.elevation), ("ground", "ground"))
        self.assertLess(campus.bridge_coordinate(player.position), -5)

    def test_abstract_navigation_connects_the_deck_and_portal_to_campus(self):
        campus = self.real
        navigator = Navigator(SimpleNamespace(maps={"campus": campus}))
        ground = navigator.component("campus", campus.landmarks["新齋"].entrance)
        self.assertIsNotNone(ground)
        for position in (campus.bridge_north.lerp(campus.bridge_south, .3),
                         campus.bridge_north.lerp(campus.bridge_south, .5),
                         campus.bridge_portal.center):
            self.assertEqual(navigator.component("campus", position), ground)

    def test_return_portal_and_reset_restore_the_right_height(self):
        campus = self.real
        floors = {scene: interior_map(scene) for scene in
                  ("fengyun-1f", "fengyun-2f", "fengyun-3f", "fengyun-bookshop")}
        player = Player(campus.landmarks["新齋"].entrance, radius=2)
        manager = SceneManager(campus, interior_map(), player, Camera(), floors)
        portal = next(point for point in campus.checkpoints.values() if point.name == "風雲樓2")
        manager.enter_scene("campus", portal.id)
        self.assertEqual((campus.elevation, player.elevation), ("bridge", "bridge"))
        self.assertTrue(campus.can_stand(player.position, player.radius))
        self.assertIs(manager.nearby_checkpoint(), portal)
        manager.reset()
        self.assertEqual((campus.elevation, player.elevation), ("ground", "ground"))
        manager.enter_scene("campus", portal.id)
        manager.enter_scene("fengyun-3f")
        self.assertEqual((campus.elevation, player.elevation), ("ground", "ground"))

    def test_larger_players_get_a_bridge_safe_portal_landing(self):
        campus = self.real
        floors = {scene: interior_map(scene) for scene in
                  ("fengyun-1f", "fengyun-2f", "fengyun-3f", "fengyun-bookshop")}
        portal = next(point for point in campus.checkpoints.values() if point.name == "風雲樓2")
        for radius in (3, 4):
            with self.subTest(radius=radius):
                player = Player(campus.landmarks["新齋"].entrance, radius=radius)
                manager = SceneManager(campus, interior_map(), player, Camera(), floors)
                self.assertEqual(campus.elevation, "ground")
                manager.enter_scene("campus", portal.id)
                self.assertEqual(campus.elevation, "bridge")
                self.assertTrue(campus.can_stand(player.position, radius))
                self.assertTrue(portal.touches(player.position, radius))

    def test_ground_actor_is_below_deck_and_bridge_actor_above_it(self):
        campus = self.campus()
        renderer = CampusRenderer(campus)
        actor = pygame.Surface((12, 20), pygame.SRCALPHA)
        actor.fill("magenta")
        world = pygame.Rect(80, 80, 40, 40)
        with patch.object(renderer, "visible_props", return_value=[]):
            ground = renderer._region(world, (100, 100), actor)
            campus.elevation = "bridge"
            bridge = renderer._region(world, (100, 100), actor)
        pixel = (40, 35)
        self.assertNotEqual(ground.get_at(pixel), pygame.Color("magenta"))
        self.assertEqual(bridge.get_at(pixel), pygame.Color("magenta"))

    def test_foreground_roofs_still_cover_actor_and_bridge(self):
        campus = self.campus()
        renderer = CampusRenderer(campus)
        actor = pygame.Surface((12, 20), pygame.SRCALPHA)
        actor.fill("magenta")
        roof = pygame.Surface((20, 30), pygame.SRCALPHA)
        roof.fill("cyan")
        foreground = Prop(roof, pygame.Rect(190, 175, 20, 30), 110, "building-roof")
        with patch.object(renderer, "visible_props", return_value=[foreground]):
            image = renderer._region(pygame.Rect(80, 80, 40, 40), (100, 100), actor)
        self.assertEqual(image.get_at((40, 35)), pygame.Color("cyan"))

    def test_transparent_actor_does_not_change_finished_bridge_material(self):
        renderer = CampusRenderer(self.real)
        actor = pygame.Surface((12, 20), pygame.SRCALPHA)
        world = pygame.Rect(1494, 2611, 40, 40)
        native = pygame.Rect(*(value*ART_SCALE for value in world))
        for props in ([], renderer.visible_props(native)):
            with self.subTest(with_props=bool(props)), patch.object(renderer, "visible_props", return_value=props):
                static = renderer._region(world)
                moving = renderer._region(world, (1514.13, 2631.25), actor)
            self.assertEqual(pygame.image.tobytes(static, "RGBA"), pygame.image.tobytes(moving, "RGBA"))


if __name__ == "__main__":
    unittest.main()
