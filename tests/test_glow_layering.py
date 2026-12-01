"""Road guidance keeps the elevation of each traversed curve fragment."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.map_manager import CampusMap
from nthu_quest.road_navigation import CurveEdge, RoadNetwork, RoadRoute, RouteSection


class GlowLayeringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        with TemporaryDirectory() as directory:
            source = Path(directory)/"crossing.svg"
            source.write_text('''<svg xmlns="http://www.w3.org/2000/svg"
              xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 800 800">
              <g inkscape:label="terrain"><rect width="800" height="800" fill="green"/></g>
              <g inkscape:label="road"><path d="M100 400 H700" fill="none" stroke="gray" stroke-width="60"/></g>
              <g inkscape:label="小徑"><path id="path149" d="M400 200 V600" fill="none" stroke="yellow" stroke-width="40"/></g>
              <g inkscape:label="road_mid"><path id="road-mid-048" d="M100 400 H700" fill="none"/></g>
            </svg>''', encoding="utf-8")
            cls.campus = CampusMap(source)
        cls.renderer = CampusRenderer(cls.campus)
        cls.world = pygame.Rect(70, 70, 60, 60)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def image(self, route=None):
        self.renderer.navigation_route = route
        with patch.object(self.renderer, "visible_props", return_value=[]):
            return self.renderer._region(self.world)

    def pixel(self, image, point):
        return image.get_at(tuple(round((point[i]-self.world[i])*ART_SCALE) for i in (0, 1)))

    def route(self, first, last, path_id):
        network = self.campus.road_network
        start = network.project(first, preferred_path=path_id)
        end = network.project(last, preferred_path=path_id)
        return network.shortest_route(start, end)

    def test_lower_road_light_stops_at_the_bridge_silhouette(self):
        baseline = self.image()
        route = self.route((75, 100), (125, 100), "road-mid-048")
        guided = self.image(route)
        self.assertEqual(self.pixel(guided, (100, 100)), self.pixel(baseline, (100, 100)))
        self.assertNotEqual(self.pixel(guided, (80, 100)), self.pixel(baseline, (80, 100)))
        self.assertGreater(self.pixel(guided, (80, 100)).r, 240)

    def test_bridge_road_light_remains_on_top_of_the_deck(self):
        baseline = self.image()
        route = self.route((100, 80), (100, 120), "path149")
        guided = self.image(route)
        self.assertNotEqual(self.pixel(guided, (100, 100)), self.pixel(baseline, (100, 100)))
        self.assertGreater(self.pixel(guided, (100, 100)).r, 240)

    def test_mixed_route_masks_only_the_lower_section(self):
        ground = tuple(map(pygame.Vector2, ((75, 100), (125, 100), (125, 50), (100, 50))))
        bridge = tuple(map(pygame.Vector2, ((100, 50), (100, 90))))
        route = RoadRoute(ground+bridge, 165, None, None,
                          sections=(RouteSection("road-mid-048", ground), RouteSection("path149", bridge)))
        baseline = self.image()
        guided = self.image(route)
        self.assertEqual(self.pixel(guided, (100, 100)), self.pixel(baseline, (100, 100)))
        self.assertNotEqual(self.pixel(guided, (100, 85)), self.pixel(baseline, (100, 85)))
        self.assertNotEqual(self.pixel(guided, (80, 100)), self.pixel(baseline, (80, 100)))


class RouteSectionTests(unittest.TestCase):
    def test_same_edge_sections_follow_the_projected_direction_and_endpoints(self):
        network = RoadNetwork([CurveEdge("path149", "小徑", ((10, 10), (10, 110)))])
        route = network.shortest_route(network.project((10, 83), level="bridge"),
                                       network.project((10, 27), level="bridge"))
        self.assertEqual(len(route.sections), 1)
        section = route.sections[0]
        self.assertEqual(section.path_id, "path149")
        self.assertEqual(section.points[0], pygame.Vector2(10, 83))
        self.assertEqual(section.points[-1], pygame.Vector2(10, 27))
        for actual, expected in zip(section.bounds, (10, 27, 10, 83)):
            self.assertAlmostEqual(actual, expected)
        self.assertTrue(all(a.y >= b.y for a, b in zip(section.points, section.points[1:])))
        self.assertEqual(route.points, section.points)

    def test_multi_edge_route_keeps_path_identity_through_reverse_traversal(self):
        network = RoadNetwork([
            CurveEdge("road-mid-048", "road_mid", ((10, 10), (50, 10))),
            CurveEdge("path149", "小徑", ((50, 10), (50, 90))),
            CurveEdge("stairs", "階梯", ((50, 90), (90, 90))),
        ])
        start = network.project((80, 90), preferred_path="stairs")
        end = network.project((20, 10), preferred_path="road-mid-048")
        route = network.shortest_route(start, end)
        sections = [section for section in route.sections if len(section.points) > 1]
        self.assertEqual([section.path_id for section in sections], ["stairs", "path149", "road-mid-048"])
        self.assertEqual(sections[0].points[0], start.point)
        self.assertEqual(sections[-1].points[-1], end.point)
        self.assertGreater(sections[1].points[0].y, sections[1].points[-1].y)
        self.assertTrue(all(a.points[-1] == b.points[0] for a, b in zip(sections, sections[1:])))
        self.assertAlmostEqual(route.length, 140)


if __name__ == "__main__":
    unittest.main()
