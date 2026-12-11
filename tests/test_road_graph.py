"""Authored road anchors, exact Bezier projection and cached shortest paths."""
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.map_manager import CampusMap, MAP_LAYERS, _segments_intersect
from nthu_quest.road_navigation import CurveEdge, RoadNetwork
from shared_maps import campus_map


def network_svg(layers, transform=""):
    body = "".join(f'<g inkscape:label="{name}">{content}</g>' for name, content in layers)
    return ET.fromstring(
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'viewBox="0 0 800 800" transform="{transform}">{body}</svg>')


class RoadGeometryTests(unittest.TestCase):
    def test_projection_uses_the_original_cubic_and_quadratic(self):
        for controls in (((0, 0), (0, 100), (100, 100), (100, 0)),
                         ((0, 0), (50, 100), (100, 0))):
            with self.subTest(controls=controls):
                edge = CurveEdge("curve", "小徑", controls)
                network = RoadNetwork([edge])
                for t in (0, 0.173816, 0.397231, 0.81234, 1):
                    exact = edge.point(t)
                    projection = network.project(exact)
                    self.assertLess(projection.point.distance_to(exact), 1e-6)
                    self.assertAlmostEqual(projection.t, t, places=6)
                self.assertTrue(all(a.distance_to(b) <= 0.501
                                    for a, b in zip(edge.points, edge.points[1:])))
                # The symmetric cubic has an exact arc length of 200.
                if len(controls) == 4:
                    self.assertAlmostEqual(edge.length, 200, places=5)

    def test_transforms_close_segments_and_disconnected_subpaths(self):
        root = network_svg([("road_mid", '<g transform="translate(20 40)">'
                            '<path id="p" d="M0 0 Q40 80 80 0 L0 0 Z M200 0 L240 0"/>'
                            '</g>')], "scale(2)")
        network = RoadNetwork.from_svg(root, SimpleNamespace())
        self.assertEqual(len(network.edges), 3)
        self.assertEqual(network.edges[0].controls[0], pygame.Vector2(10, 20))
        self.assertEqual(network.edges[0].controls[-1], pygame.Vector2(50, 20))
        first = network.project((10, 20))
        last = network.project((120, 20))
        self.assertIsNone(network.shortest_route(first, last), "Move commands must not become roads")

    def test_shared_middle_anchor_joins_but_unanchored_crossing_does_not(self):
        root = network_svg([("road_mid", '<path id="horizontal" d="M0 200 H200 H400"/>'
                            '<path id="junction" d="M201.6 200 V400"/>'
                            '<path id="overpass" d="M300 0 V400"/>')])
        network = RoadNetwork.from_svg(root, SimpleNamespace())
        # 1.6 SVG pixels is 0.4 world pixels, inside the 0.5 join tolerance.
        source = network.project((5, 50), preferred_path="horizontal")
        joined = network.project((50.4, 95), preferred_path="junction")
        crossing = network.project((75, 50), preferred_path="overpass")
        self.assertIsNotNone(network.shortest_route(source, joined))
        self.assertIsNone(network.shortest_route(source, crossing))
        # Moving the junction just outside the threshold disconnects it.
        root = network_svg([("road_mid", '<path id="a" d="M0 200 H200"/>'
                            '<path id="b" d="M202.01 200 V400"/>')])
        network = RoadNetwork.from_svg(root, SimpleNamespace())
        self.assertIsNone(network.shortest_route(network.project((10, 50)), network.project((50.5025, 90))))

    def test_close_command_is_a_real_return_edge(self):
        root = network_svg([("階梯", '<path id="loop" d="M0 0 L80 0 L80 80 Z"/>')])
        network = RoadNetwork.from_svg(root, SimpleNamespace())
        self.assertEqual(len(network.edges), 3)
        closing = network.edges[-1]
        self.assertAlmostEqual(closing.length, math.sqrt(800), places=6)
        self.assertEqual(closing.end, network.edges[0].start)

    def test_arc_length_weights_treat_all_three_road_kinds_equally(self):
        curved = CurveEdge("curved", "road_mid", ((0, 0), (0, 100), (100, 100), (100, 0)))
        low = CurveEdge("short-walkway", "小徑", ((0, 0), (50, 20)))
        high = CurveEdge("short-stairs", "階梯", ((50, 20), (100, 0)))
        network = RoadNetwork([curved, low, high])
        start = network.project((0, 0), preferred_path="curved")
        end = network.project((100, 0), preferred_path="curved")
        route = network.shortest_route(start, end)
        self.assertAlmostEqual(route.length, 2*math.sqrt(2900), places=5)
        self.assertIn(1, route.edge_ids)
        self.assertIn(2, route.edge_ids)
        self.assertLess(max(p.y for p in route.points), 21)

    def test_reprojection_continuously_trims_the_walked_part(self):
        edge = CurveEdge("curve", "小徑", ((0, 0), (0, 100), (100, 100), (100, 0)))
        network = RoadNetwork([edge])
        end = network.project(edge.point(.9))
        first = network.shortest_route(network.project(edge.point(.1)), end)
        second = network.shortest_route(network.project(edge.point(.4)), end)
        self.assertLess(second.length, first.length)
        self.assertLess(second.points[0].distance_to(edge.point(.4)), 1e-6)
        self.assertLess(second.points[-1].distance_to(edge.point(.9)), 1e-6)
        self.assertAlmostEqual(first.length-second.length, edge.arc_length(.1, .4), places=5)
        self.assertLess(second.lookahead(1e6).distance_to(end.point), 1e-6)
        self.assertLess(second.lookahead(0).distance_to(second.points[0]), 1e-6)
        self.assertGreater(second.lookahead(32).distance_to(second.points[0]), 25)

    def test_construction_and_general_fences_filter_roads(self):
        root = network_svg([("road_mid", '<path id="construction" d="M0 40 H400"/>'
                            '<path id="fence" d="M0 120 H400"/>'
                            '<path id="clear" d="M0 240 H400"/>')])
        construction = pygame.Mask((200, 200))
        construction.set_at((40, 10), 1)
        fence = (pygame.Vector2(40, 25), pygame.Vector2(40, 35))
        campus = SimpleNamespace(construction_mask=construction, barrier_lines={(0, 0): [fence]})
        network = RoadNetwork.from_svg(root, campus)
        self.assertEqual(network.path_ids, {"clear"})
        self.assertEqual({edge.path_id for edge in network.filtered_edges}, {"construction", "fence"})

    def test_empty_network_and_unreachable_routes_are_safe(self):
        network = RoadNetwork()
        self.assertIsNone(network.project((10, 10)))
        self.assertIsNone(network.shortest_route(None, None))


class RealCampusRoadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_real_network_is_cached_connected_and_never_a_painted_layer(self):
        campus = self.campus
        network = campus.road_network
        self.assertIs(campus.road_network, network)
        self.assertGreater(len(network.edges), 1000)
        self.assertGreater(len(network.path_ids), 100)
        self.assertEqual({edge.kind for edge in network.edges}, {"road_mid", "小徑", "階梯"})
        self.assertNotIn("road_mid", MAP_LAYERS)
        self.assertNotIn("road_mid", campus.layer_order)
        self.assertFalse(any(shape.kind == "road_mid" for shape in campus.render_shapes))
        reachable, _ = network._tree(0)
        self.assertEqual(len(reachable), len(network.nodes))

    def test_fengyun_crossing_is_open_below_and_graph_disconnected_at_the_crossing(self):
        network = self.campus.road_network
        bridge = next(edge for edge in network.edges if edge.path_id == "path149")
        lower = [edge for edge in network.edges if edge.path_id == "road-mid-048"]
        self.assertEqual(len(lower), 37)
        self.assertFalse(any(edge.path_id == "road-mid-048" for edge in network.filtered_edges))
        bridge_nodes = {bridge.start, bridge.end}
        self.assertFalse(any(bridge_nodes & {edge.start, edge.end} for edge in lower))
        north = next(edge for edge in network.edges if edge.path_id == "path183")
        self.assertTrue(bridge_nodes & {north.start, north.end})
        a, b = bridge.controls
        crossing = None
        for edge in lower:
            for c, d in zip(edge.points, edge.points[1:]):
                if _segments_intersect(a, b, c, d):
                    v, w = b-a, d-c
                    crossing = a+v*((c-a).cross(w)/v.cross(w))
                    break
        self.assertIsNotNone(crossing)
        ground = network.project(crossing, level="ground")
        elevated = network.project(crossing, level="bridge")
        self.assertEqual(ground.path_id, "road-mid-048")
        self.assertEqual(elevated.path_id, "path149")
        self.assertGreater(network.shortest_route(ground, elevated).length, 100)
        portal = next(point for point in self.campus.checkpoints.values() if point.name == "風雲樓2")
        destination = network.project(portal.center, target=True, preferred_path="path149")
        self.assertEqual(destination.path_id, "path149")


if __name__ == "__main__":
    unittest.main()
