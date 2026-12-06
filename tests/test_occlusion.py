"""Verify single-occluder translucency for buildings and individual hillside trees."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE, Prop
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.map_manager import CampusMap
from nthu_quest.road_navigation import RoadRoute
from nthu_quest.settings import (
    DEFAULT_OCCLUDER_OPACITY,
    MAX_OCCLUDER_OPACITY,
    MIN_OCCLUDER_OPACITY,
    load_occluder_opacity,
)


class OccluderTranslucencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def _scene(self, extra=""):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "scene.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'viewBox="0 0 800 800">'
                '<g inkscape:label="terrain"><rect x="0" y="0" width="800" height="800"/></g>'
                f"{extra}</svg>",
                encoding="utf-8",
            )
            return CampusMap(path)

    def test_occluder_opacity_setting_validation(self):
        configured = load_occluder_opacity()
        self.assertGreaterEqual(configured, MIN_OCCLUDER_OPACITY)
        self.assertLessEqual(configured, MAX_OCCLUDER_OPACITY)

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "map-settings.json"
            path.write_text(json.dumps({"follow_zoom": 6.0}), encoding="utf-8")
            self.assertEqual(load_occluder_opacity(path), DEFAULT_OCCLUDER_OPACITY)

            for val in (0, 0.0, 0.35, 1.0):
                path.write_text("\ufeff" + json.dumps({"occluder_opacity": val}), encoding="utf-8")
                self.assertAlmostEqual(load_occluder_opacity(path), float(val))

            for bad in (-0.1, 1.2, True, "0.35", None):
                path.write_text(json.dumps({"occluder_opacity": bad}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_occluder_opacity(path)

    def test_only_the_occluding_building_turns_translucent_and_reveals_actor_and_route(self):
        campus = self._scene(
            '<g inkscape:label="buildings">'
            '<rect id="bldg-a" inkscape:label="建築A" x="160" y="360" width="160" height="120"/>'
            '<rect id="bldg-b" inkscape:label="建築B" x="480" y="360" width="160" height="120"/>'
            "</g>"
        )
        opaque = CampusRenderer(campus, occluder_opacity=1.0)
        translucent = CampusRenderer(campus, occluder_opacity=0.25)

        # Bright magenta player standing right behind bldg-a (north of its footprint)
        player_img = pygame.Surface((16, 24), pygame.SRCALPHA)
        player_img.fill((255, 0, 255, 255))
        pos = pygame.Vector2(60, 88)

        # Gold navigation route running behind bldg-a
        route = RoadRoute(
            points=(pygame.Vector2(30, 88), pygame.Vector2(90, 88)),
            length=60.0,
            start=None,
            end=None,
        )
        opaque.navigation_route = route
        translucent.navigation_route = route

        world = pygame.Rect(0, 0, 200, 200)
        img_opaque = opaque._region(world, pos, player_img)
        img_trans = translucent._region(world, pos, player_img)

        # Behind bldg-a: player pixels (magenta) shine through when translucent
        sample_actor = (round(pos.x * ART_SCALE), round((pos.y - 4) * ART_SCALE))
        c_opaque = img_opaque.get_at(sample_actor)
        c_trans = img_trans.get_at(sample_actor)
        self.assertGreater(c_trans.r - c_trans.g, c_opaque.r - c_opaque.g + 40)

        # Nearby bldg-b (not occluding the player) stays pixel-identical
        sample_bldg_b = (round(140 * ART_SCALE), round(105 * ART_SCALE))
        self.assertEqual(img_opaque.get_at(sample_bldg_b), img_trans.get_at(sample_bldg_b))

    def test_only_single_hillside_tree_turns_translucent_not_neighboring_trees(self):
        campus = self._scene(
            '<g inkscape:label="山壁"><rect x="0" y="0" width="800" height="800"/></g>'
        )
        # Share the exact same cached tree surface between two hillside trees
        shared_tree = pygame.Surface((40, 60), pygame.SRCALPHA)
        shared_tree.fill((20, 120, 40, 255))
        tree_blocking = Prop(shared_tree, pygame.Rect(80, 110, 40, 60), 85.0, "樹木")
        tree_neighbor = Prop(shared_tree, pygame.Rect(160, 110, 40, 60), 85.0, "樹木")

        player_img = pygame.Surface((16, 24), pygame.SRCALPHA)
        player_img.fill((255, 0, 255, 255))
        pos = pygame.Vector2(50, 75)  # Behind tree_blocking (center x=100 art px = 50 world)

        renderer_opaque = CampusRenderer(campus, occluder_opacity=1.0)
        renderer_trans = CampusRenderer(campus, occluder_opacity=0.25)
        world = pygame.Rect(0, 0, 150, 150)

        def fake_forest(cell):
            return [tree_blocking, tree_neighbor] if cell == (0, 0) else []

        with patch.object(renderer_opaque, "_forest", side_effect=fake_forest):
            img_opaque = renderer_opaque._region(world, pos, player_img)
        with patch.object(renderer_trans, "_forest", side_effect=fake_forest):
            img_trans = renderer_trans._region(world, pos, player_img)

        # Tree 1 (blocking) turned translucent so magenta player is visible
        c1_opaque = img_opaque.get_at((100, 140))
        c1_trans = img_trans.get_at((100, 140))
        self.assertEqual(c1_opaque[:3], (20, 120, 40))
        self.assertGreater(c1_trans.r, 140)

        # Tree 2 (same hillside, sharing same cached surface) stayed 100% opaque
        self.assertEqual(img_opaque.get_at((180, 140)), img_trans.get_at((180, 140)))
        self.assertEqual(img_trans.get_at((180, 140))[:3], (20, 120, 40))
        # Cached surface itself was never mutated
        self.assertEqual(shared_tree.get_at((20, 30)).a, 255)


if __name__ == "__main__":
    unittest.main()
