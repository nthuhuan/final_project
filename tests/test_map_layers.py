"""Regression scenes for traversal priority and the newly authored SVG geometry."""
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.map_manager import CampusMap, MAP_LAYERS
from nthu_quest.camera import Camera
from nthu_quest.player import Player
from nthu_quest.settings import DEFAULT_FOLLOW_ZOOM, load_follow_zoom


class LayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def scene(self, layers):
        contents = ''.join(f'<g inkscape:label="{name}">{geometry}</g>' for name, geometry in layers)
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "map.svg"
            filename.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                f'viewBox="0 0 800 800">{contents}</svg>', encoding="utf-8")
            return CampusMap(filename)

    def test_all_walkways_override_each_obstacle_but_never_construction(self):
        for obstacle in ("山壁", "water", "buildings"):
            for walkway in ("階梯", "小徑", "road"):
                with self.subTest(obstacle=obstacle, walkway=walkway):
                    road = ('<rect x="40" y="280" width="640" height="40" fill="yellow"/>'
                            if walkway == "road" else
                            '<g fill="none" stroke="yellow" stroke-width="40" stroke-linecap="round">'
                            '<title>an open, stroked walkway</title><path d="M40 300 H680"/></g>')
                    campus = self.scene([
                        (walkway, road),
                        ("terrain", '<rect width="200" height="200" fill="green"/>'),
                        (obstacle, '<rect x="80" y="80" width="480" height="480" fill="red"/>'),
                        ("樹木", '<circle cx="200" cy="400" r="40" fill="green"/>'),
                        ("打造未來的清華", '<path d="M320 240 h80 v120 h-80 z" '
                         'style="fill:none;stroke:yellow;stroke-dasharray:5,15;opacity:0.3"/>'),
                    ])
                    for point in ((40, 75), (110, 75), (160, 130), (190, 190)):
                        self.assertTrue(campus.can_stand(point, radius=2), point)
                    for point in ((50, 100), (90, 75), (-1, 75), (200, 75)):
                        self.assertFalse(campus.can_stand(point, radius=0), point)
                    # Check the whole interior: the dashed source border must
                    # become a solid, opaque white region with no road showing.
                    for x in range(81, 100):
                        for y in range(61, 90):
                            self.assertEqual(campus.surface.get_at((x, y)), pygame.Color("white"))
                            self.assertFalse(campus.can_stand((x, y), radius=0))
                    if obstacle == "buildings" and walkway == "road":
                        self.assertEqual(campus.surface.get_at((40, 75)), pygame.Color("red"))
                    player = Player((15, 75), radius=2)
                    for _ in range(20):
                        player.move((1, 0), 0.1, campus)
                    self.assertGreater(player.position.x, 70)
                    self.assertLess(player.position.x, 80)
                    self.assertTrue(campus.can_stand(player.position, player.radius))

    def test_paint_order_for_every_layer_follows_svg_order(self):
        palette = ["#173b51", "#833254", "#518439", "#7c3e81", "#a06e27", "#d33126",
                   "#838383", "#d6c478", "#3aaf36", "#37b7db", "#364b37", "#a9cda0"]
        colors = dict(zip(sorted(MAP_LAYERS), palette))
        layers = [(name, f'<rect x="80" y="80" width="320" height="320" fill="{color}"/>')
                  for name, color in colors.items()]
        for index in range(len(layers)):
            order = layers[index:]+layers[:index]
            front = order[-1][0]
            with self.subTest(front=front):
                campus = self.scene(order)
                expected = "white" if front == "打造未來的清華" else colors[front]
                self.assertEqual(campus.surface.get_at((50, 50)), pygame.Color(expected))
                self.assertEqual(campus.layer_order, tuple(name for name, _ in order))

    def test_reordering_changes_paint_but_preserves_traversal_priorities(self):
        layers = [
            ("打造未來的清華", '<path d="M240 120 h80 v160 h-80 z" fill="none" stroke="yellow"/>'),
            ("water", '<rect x="80" y="80" width="320" height="320" fill="blue"/>'),
            ("road", '<rect x="40" y="160" width="400" height="40" fill="yellow"/>'),
        ]
        road_on_top = self.scene(layers)
        construction_on_top = self.scene(list(reversed(layers)))
        for campus in (road_on_top, construction_on_top):
            self.assertFalse(campus.can_stand((70, 45), radius=0))  # Construction beats roads.
            self.assertTrue(campus.can_stand((40, 45), radius=2))   # Roads beat water.
            self.assertFalse(campus.can_stand((40, 70), radius=0))  # Water without a road.
        self.assertEqual(road_on_top.surface.get_at((70, 45)), pygame.Color("yellow"))
        self.assertEqual(construction_on_top.surface.get_at((70, 45)), pygame.Color("white"))
        self.assertEqual(road_on_top.surface.get_at((40, 45)), pygame.Color("yellow"))
        self.assertEqual(construction_on_top.surface.get_at((40, 45)), pygame.Color("blue"))
        self.assertEqual(road_on_top.walkable.count(), construction_on_top.walkable.count())
        self.assertEqual(road_on_top.walkable.overlap_area(construction_on_top.walkable, (0, 0)),
                         road_on_top.walkable.count())

    def test_repeated_layer_names_keep_their_individual_svg_positions(self):
        layers = [
            ("樹木", '<rect x="80" y="80" width="320" height="320" fill="red"/>'),
            ("terrain", '<rect x="80" y="80" width="320" height="320" fill="blue"/>'),
            ("樹木", '<rect x="80" y="80" width="320" height="320" fill="yellow"/>'),
        ]
        campus = self.scene(layers)
        self.assertEqual(campus.surface.get_at((50, 50)), pygame.Color("yellow"))
        self.assertEqual(campus.layer_order, ("樹木", "terrain", "樹木"))
        self.assertEqual(campus.layer_counts, {"樹木": 2, "terrain": 1})
        reordered = self.scene([layers[0], layers[2], layers[1]])
        self.assertEqual(reordered.surface.get_at((50, 50)), pygame.Color("blue"))

    def test_inherited_strokes_nested_transforms_rotated_rectangles_and_ellipses(self):
        campus = self.scene([
            ("water", '<rect x="80" y="80" width="400" height="400" fill="blue"/>'),
            ("小徑", '<g style="fill:none;stroke:yellow;stroke-width:16;stroke-linecap:round" '
             'transform="translate(40 80)"><g transform="scale(2)"><title>metadata</title>'
             '<path d="M20 40 H160"/></g></g>'),
            ("階梯", '<path d="M0 0 H200" transform="translate(360 80) rotate(90)" '
             'fill="none" stroke="yellow" stroke-width="32"/>'),
            ("特別渲染", '<rect x="560" y="580" width="80" height="40" '
             'transform="rotate(45 600 600)" fill="red"/>'),
            ("樹木", '<ellipse cx="640" cy="240" rx="80" ry="40" fill="pink"/>'
             '<circle cx="640" cy="400" r="40" fill="green"><desc>a tree</desc></circle>'
             '<circle cx="640" cy="400" r="40" fill="red" style="display: none"/>'),
            ("resources", '<image href="missing.png"/><text>ignored layer</text>'),
            ("腳踏車停靠點", '<text>not in the requested layers</text>'),
        ])
        self.assertTrue(campus.can_stand((60, 40), radius=2))
        self.assertFalse(campus.can_stand((60, 46), radius=0))
        self.assertTrue(campus.can_stand((90, 60), radius=2))
        self.assertFalse(campus.can_stand((95, 60), radius=0))
        for point, color in (((150, 150), "red"), ((160, 60), "pink"), ((160, 100), "#008000")):
            self.assertEqual(campus.surface.get_at(point), pygame.Color(color))
        self.assertEqual(campus.layer_counts["樹木"], 2)

    def test_decorative_layers_do_not_change_traversal(self):
        for layer in ("terrain", "樹木", "停車位", "特別渲染", "草皮"):
            with self.subTest(layer=layer):
                campus = self.scene([
                    ("water", '<rect x="80" y="80" width="160" height="160"/>'),
                    (layer, '<rect x="40" y="40" width="400" height="400" fill="green"/>'),
                ])
                self.assertFalse(campus.can_stand((40, 40), radius=0))
                self.assertTrue(campus.can_stand((90, 90), radius=2))

    def test_nonzero_and_evenodd_holes_do_not_use_blanket_xor(self):
        outer = "M80 80 h320 v320 h-320 z "
        same_winding = "M160 160 h160 v160 h-160 z"
        opposite_winding = "M160 160 v160 h160 v-160 z"
        for rule, inner, hole in (("nonzero", same_winding, False),
                                  ("nonzero", opposite_winding, True),
                                  ("evenodd", same_winding, True)):
            with self.subTest(rule=rule, hole=hole):
                campus = self.scene([("buildings", f'<path d="{outer+inner}" fill="red" fill-rule="{rule}"/>')])
                self.assertEqual(campus.can_stand((60, 60), radius=0), hole)
                self.assertFalse(campus.can_stand((30, 30), radius=0))
                self.assertEqual(campus.surface.get_at((60, 60)), pygame.Color("white" if hole else "red"))


class SettingsTests(unittest.TestCase):
    def test_settings_change_zoom_from_another_working_directory(self):
        project_zoom = load_follow_zoom()
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "map-settings.json"
            filename.write_text(json.dumps({"follow_zoom": 9}), encoding="utf-8")
            original = Path.cwd()
            try:
                os.chdir(directory)
                self.assertEqual(load_follow_zoom(filename), 9)
                self.assertEqual(load_follow_zoom(), project_zoom)
                with patch("nthu_quest.camera.load_follow_zoom", return_value=load_follow_zoom(filename)):
                    camera = Camera()
                zoom, _ = camera.transform((4000, 4000), (2000, 2000), pygame.Rect(0, 0, 880, 660))
                self.assertAlmostEqual(zoom, 9)
                camera.toggle()
                camera.update(2)
                zoom, _ = camera.transform((4000, 4000), (2000, 2000), pygame.Rect(0, 0, 880, 660))
                self.assertAlmostEqual(zoom, 620/4000)
            finally:
                os.chdir(original)

    def test_missing_settings_default_and_invalid_zoom_reports_error(self):
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "settings.json"
            self.assertEqual(load_follow_zoom(filename), DEFAULT_FOLLOW_ZOOM)
            for invalid in (0, -1, True, "6", None, math.inf, math.nan):
                with self.subTest(value=invalid):
                    filename.write_text(json.dumps({"follow_zoom": invalid}), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "follow_zoom"):
                        load_follow_zoom(filename)
            for invalid in ("[]", "{broken json"):
                filename.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_follow_zoom(filename)


if __name__ == "__main__":
    unittest.main()
