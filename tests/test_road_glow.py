"""Visible-only, rounded route light and height-aware occlusion regressions."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))

import pygame

from nthu_quest.navigation import Navigator, draw_road_glow
from nthu_quest.road_navigation import RouteSection


def route(points, path_id="road-mid-test"):
    points = tuple(pygame.Vector2(point) for point in points)
    return SimpleNamespace(points=points, sections=(RouteSection(path_id, points),))


class RoadGlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_offscreen_sections_allocate_and_draw_nothing(self):
        image = pygame.Surface((200, 100), pygame.SRCALPHA)
        long_route = route((i*.5, 2000) for i in range(2351))
        with patch("nthu_quest.navigation.pygame.Surface") as surface, \
                patch("pygame.draw.lines") as lines, patch("pygame.draw.circle") as circle:
            draw_road_glow(image, long_route, 1, (0, 0))
        surface.assert_not_called()
        lines.assert_not_called()
        circle.assert_not_called()

    def test_dense_long_route_draws_only_visible_points_and_sparse_round_caps(self):
        image = pygame.Surface((200, 100), pygame.SRCALPHA)
        long_route = route((i*.5, 40) for i in range(2351))
        original_lines, original_circle = pygame.draw.lines, pygame.draw.circle
        with patch("pygame.draw.lines", wraps=original_lines) as lines, \
                patch("pygame.draw.circle", wraps=original_circle) as circle:
            draw_road_glow(image, long_route, 1, (-500, 0))
        self.assertEqual(lines.call_count, 4)
        self.assertLessEqual(circle.call_count, 8, "Straight roads need only two caps per glow layer")
        self.assertTrue(all(len(call.args[3]) <= 450 for call in lines.call_args_list),
                        "Offscreen samples must not reach the draw calls")
        self.assertGreater(image.get_at((100, 40)).a, 0)

    def test_alpha_allocation_is_limited_to_the_visible_light_bounds(self):
        image = pygame.Surface((1400, 1000), pygame.SRCALPHA)
        original_surface = pygame.Surface
        with patch("nthu_quest.navigation.pygame.Surface", wraps=original_surface) as allocate:
            draw_road_glow(image, route(((100, 100), (200, 100))), 1, (0, 0))
        self.assertEqual(allocate.call_count, 1)
        width, height = allocate.call_args.args[0]
        self.assertLess(width, 120)
        self.assertLess(height, 20)

    def test_segment_crossing_the_view_is_drawn_even_with_both_endpoints_outside(self):
        image = pygame.Surface((200, 100), pygame.SRCALPHA)
        draw_road_glow(image, route(((-100, 40), (300, 40))), 1, (0, 0))
        self.assertGreater(image.get_at((0, 40)).a, 0)
        self.assertGreater(image.get_at((100, 40)).a, 0)
        self.assertGreater(image.get_at((199, 40)).a, 0)

    def test_reentering_route_never_draws_a_chord_across_an_offscreen_bend(self):
        image = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_road_glow(image, route(((20, 20), (20, -20), (80, -20), (80, 20))), 1, (0, 0))
        self.assertGreater(image.get_at((20, 10)).a, 0)
        self.assertGreater(image.get_at((80, 10)).a, 0)
        self.assertEqual(image.get_at((50, 20)).a, 0)

    def test_view_padding_keeps_the_outer_glow_from_a_nearby_offscreen_line(self):
        image = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_road_glow(image, route(((10, -2), (90, -2))), 1, (0, 0))
        self.assertGreater(image.get_at((50, 0)).a, 0)

    def test_destination_surface_clip_is_respected(self):
        image = pygame.Surface((100, 100), pygame.SRCALPHA)
        image.set_clip((20, 20, 40, 40))
        draw_road_glow(image, route(((0, 40), (100, 40))), 1, (0, 0))
        self.assertEqual(image.get_at((10, 40)).a, 0)
        self.assertGreater(image.get_at((40, 40)).a, 0)
        self.assertEqual(image.get_at((70, 40)).a, 0)

    def test_real_turns_have_round_outer_corners_and_steady_brightness(self):
        road = route(((20, 80), (20, 20), (80, 20)))
        first = pygame.Surface((100, 100), pygame.SRCALPHA)
        second = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_road_glow(first, road, 1, (0, 0))
        draw_road_glow(second, road, 1, (0, 0))
        self.assertGreater(first.get_at((18, 18)).a, 0)
        self.assertEqual(pygame.image.tobytes(first, "RGBA"), pygame.image.tobytes(second, "RGBA"))

    def test_bridge_mask_hides_only_ground_sections(self):
        ground = route(((10, 40), (90, 40)))
        bridge = route(((10, 60), (90, 60)), "path149")
        road = SimpleNamespace(points=ground.points+bridge.points,
                               sections=ground.sections+bridge.sections)
        cover = pygame.Mask((100, 100))
        cover.draw(pygame.Mask((20, 100), fill=True), (40, 0))
        image = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_road_glow(image, road, 1, (0, 0), bridge_mask=cover)
        self.assertGreater(image.get_at((30, 40)).a, 0)
        self.assertEqual(image.get_at((50, 40)).a, 0)
        self.assertGreater(image.get_at((50, 60)).a, 0)

    def test_legacy_route_without_sections_remains_supported(self):
        road = SimpleNamespace(points=((10, 40), (90, 40)))
        image = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_road_glow(image, road, 1, (0, 0))
        self.assertGreater(image.get_at((50, 40)).a, 0)

    def test_components_use_the_scene_navigation_mask_without_opening_ground_collision(self):
        ground = pygame.Mask((20, 10))
        ground.draw(pygame.Mask((5, 10), fill=True), (0, 0))
        ground.draw(pygame.Mask((5, 10), fill=True), (15, 0))
        connections = ground.copy()
        connections.draw(pygame.Mask((20, 1), fill=True), (0, 5))
        campus = SimpleNamespace(size=(20, 10), walkable=ground, navigation_mask=connections)
        navigator = Navigator(SimpleNamespace(maps={"campus": campus}))
        self.assertEqual(navigator.component("campus", (2, 5)), navigator.component("campus", (17, 5)))
        self.assertIsNotNone(navigator.component("campus", (10, 5)))
        self.assertFalse(campus.walkable.get_at((10, 5)))


if __name__ == "__main__":
    unittest.main()
