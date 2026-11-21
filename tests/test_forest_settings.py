"""Editable forest density, stable thinning, and renderer integration."""
from collections import Counter
import json
import math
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

from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.map_manager import CampusMap
from nthu_quest.settings import DEFAULT_FOREST_COVERAGE, load_forest_coverage
from nthu_quest.vegetation_art import forest_cell_props


class ForestSettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_missing_legacy_and_bom_settings_and_coverage_limits(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_forest_coverage(path), DEFAULT_FOREST_COVERAGE)
            path.write_text('{"move_speed": 45}', encoding="utf-8")
            self.assertEqual(load_forest_coverage(path), DEFAULT_FOREST_COVERAGE)
            for value in (0, .25, .65, 1):
                with self.subTest(value=value):
                    path.write_text(json.dumps({"forest_coverage": value}), encoding="utf-8-sig")
                    self.assertEqual(load_forest_coverage(path), value)
            for value in (-.01, 1.01, True, "0.65", None, math.inf, math.nan):
                path.write_text(json.dumps({"forest_coverage": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "forest_coverage"):
                    load_forest_coverage(path)
            for contents in ("[]", '{"forest_coverage":'):
                path.write_text(contents, encoding="utf-8")
                with self.subTest(contents=contents), self.assertRaises(ValueError):
                    load_forest_coverage(path)

    @staticmethod
    def plants(props):
        return {(tuple(p.rect), p.depth, p.kind, pygame.image.tobytes(p.image, "RGBA")) for p in props}

    def test_lower_coverage_preserves_plants_and_is_independent_of_cell_boundaries(self):
        for cx, cy in ((0, 0), (-1, 0), (-1, -1)):
            with self.subTest(cell=(cx, cy)):
                full = self.plants(forest_cell_props(cx, cy, 256, coverage=1))
                medium = self.plants(forest_cell_props(cx, cy, 256, coverage=.65))
                sparse = self.plants(forest_cell_props(cx, cy, 256, coverage=.25))
                self.assertTrue(sparse < medium < full)
                self.assertEqual(forest_cell_props(cx, cy, 256, coverage=0), [])
                subdivided = self.plants(p for sy in (cy * 2 + 1, cy * 2)
                                        for sx in (cx * 2 + 1, cx * 2)
                                        for p in forest_cell_props(sx, sy, coverage=.65))
                self.assertEqual(medium, subdivided)

    def test_local_distribution_limits_bare_patches_and_canopy_pileups(self):
        world = pygame.Rect(112, 112, 672, 448)
        props = [p for cy in range(6) for cx in range(8)
                 for p in forest_cell_props(cx, cy, coverage=.65)]
        counts = Counter()
        opaque = pygame.Mask((world.w * 2, world.h * 2))
        for prop in props:
            root = (prop.rect.x + prop.image.get_width() * 24 / 50) / 2, prop.depth
            if world.collidepoint(root):
                counts[math.floor((root[0] - world.x) / 28),
                       math.floor((root[1] - world.y) / 28)] += 1
            opaque.draw(pygame.mask.from_surface(prop.image),
                        (prop.rect.x - world.x * 2, prop.rect.y - world.y * 2))
        # Check actual root positions and opaque artwork, including block
        # boundaries, rather than the internal selection ranks.
        for y in range(world.h // 28):
            for x in range(world.w // 28):
                self.assertGreaterEqual(counts[x, y], 1)
                self.assertLessEqual(counts[x, y], 5)
        coverages = []
        for y in range(world.h // 56):
            for x in range(world.w // 56):
                patch = pygame.Mask((112, 112))
                patch.draw(opaque, (-x * 112, -y * 112))
                coverages.append(patch.count() / 112**2)
        self.assertGreater(min(coverages), .55)
        self.assertLess(max(coverages), .90)

    def test_renderer_reads_json_density_without_changing_walkability(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "forest.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" '
                            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                            'viewBox="0 0 800 800">'
                            '<g inkscape:label="terrain"><rect width="800" height="800"/></g>'
                            '<g inkscape:label="山壁"><rect width="800" height="800"/></g>'
                            '<g inkscape:label="road"><rect x="320" width="80" height="800"/></g>'
                            '</svg>', encoding="utf-8")
            campus = CampusMap(path)
            before = campus.walkable.copy()
            self.assertGreater(before.count(), 0)
            settings = Path(directory) / "settings.json"
            counts = []
            for coverage in (0, .65, 1):
                settings.write_text(json.dumps({"forest_coverage": coverage}), encoding="utf-8")
                with patch("nthu_quest.campus_renderer.load_forest_coverage",
                           side_effect=lambda: load_forest_coverage(settings)):
                    renderer = CampusRenderer(campus)
                counts.append(len(renderer._forest((0, 0))))
                renderer._region(pygame.Rect(0, 0, 200, 200))
                self.assertEqual(campus.walkable.count(), before.count())
                self.assertEqual(campus.walkable.overlap_area(before, (0, 0)), before.count())
            self.assertEqual(counts[0], 0)
            self.assertLess(0, counts[1])
            self.assertLess(counts[1], counts[2])


if __name__ == "__main__":
    unittest.main()
