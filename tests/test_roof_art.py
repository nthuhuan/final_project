"""Roof details must fit complete wings, including rotated/concave footprints."""
import math
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.building_art import (
    _erode, _native_mask, _roof, _roof_features, _roof_layout, building_props,
)
from nthu_quest.building_styles import BuildingStyle


class RoofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def fixture(self, name):
        polygons = {
            "L": ((0, 0), (132, 0), (132, 35), (43, 35), (43, 112), (0, 112)),
            "U": ((0, 0), (132, 0), (132, 112), (95, 112), (95, 35),
                  (37, 35), (37, 112), (0, 112)),
            "tiny": ((0, 0), (9, 0), (9, 7), (0, 7)),
            "hole": ((0, 0), (140, 0), (140, 115), (0, 115)),
        }
        if name == "rotated":
            polygon = [pygame.Vector2(p).rotate(31) for p in ((0, 0), (132, 0), (132, 65), (0, 65))]
            origin = pygame.Vector2(min(p.x for p in polygon), min(p.y for p in polygon))
            polygon = [p-origin for p in polygon]
        elif name == "round":
            polygon = [pygame.Vector2(62+61*math.cos(i*math.tau/96),
                                      52+51*math.sin(i*math.tau/96)) for i in range(96)]
        else:
            polygon = [pygame.Vector2(p) for p in polygons[name]]
        size = (math.ceil(max(p.x for p in polygon))+1, math.ceil(max(p.y for p in polygon))+1)
        image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", polygon)
        rings = [polygon]
        if name == "hole":
            hole = [pygame.Vector2(p) for p in ((39, 34), (101, 34), (101, 81), (39, 81))]
            pygame.draw.polygon(image, (0, 0, 0, 0), hole)
            rings.append(list(reversed(hole)))
        return pygame.mask.from_surface(image), rings

    def profile(self, treatment):
        return BuildingStyle(5, "pale", "ribbon", treatment, "blue")

    def test_every_fixture_and_shadow_fits_the_inset_footprint(self):
        for name in ("L", "U", "rotated", "round", "hole", "tiny"):
            mask, rings = self.fixture(name)
            safe = _erode(mask, 4)
            for treatment in ("parapet", "terrace", "mechanical", "garden", "skylight", "library"):
                with self.subTest(shape=name, treatment=treatment):
                    features = _roof_features(mask, rings, self.profile(treatment), name)
                    for _, image in features:
                        ink = pygame.mask.from_surface(image)
                        self.assertEqual(safe.overlap_area(ink, (0, 0)), ink.count())
                    if name == "tiny":
                        self.assertFalse(features)
                    else:
                        self.assertTrue(features, "usable roofs must keep architectural details")

    def test_wing_regions_do_not_bridge_the_l_cutout_or_courtyard(self):
        for name in ("L", "U", "hole", "rotated"):
            mask, rings = self.fixture(name)
            safe, regions, point = _roof_layout(mask, rings)
            with self.subTest(shape=name):
                self.assertGreaterEqual(len(regions), 2 if name in ("L", "U", "hole") else 1)
                for region in regions:
                    # The partition may have a one-pixel rotation sampling
                    # error; fixtures have their own exact native fit check.
                    center = point(*region.center)
                    self.assertTrue(mask.get_at((round(center.x), round(center.y))))
                if name == "hole":
                    self.assertFalse(safe.get_at((70, 57)))

    def test_roof_alpha_preserves_every_footprint_and_hole(self):
        for name in ("L", "U", "rotated", "round", "hole", "tiny"):
            mask, rings = self.fixture(name)
            for treatment in ("ridge", "barrel", "metal", "terrace", "skylight", "library"):
                with self.subTest(shape=name, treatment=treatment):
                    image = _roof(mask, rings, self.profile(treatment), name)
                    result = pygame.mask.from_surface(image)
                    self.assertEqual(result.count(), mask.count())
                    self.assertEqual(result.overlap_area(mask, (0, 0)), mask.count())

    def test_styles_stay_distinct_and_repeatable(self):
        mask, rings = self.fixture("rotated")
        outputs = []
        for treatment in ("ridge", "metal", "terrace", "garden", "skylight", "library"):
            first = _roof(mask, rings, self.profile(treatment), "same-building")
            second = _roof(mask, rings, self.profile(treatment), "same-building")
            data = pygame.image.tobytes(first, "RGBA")
            self.assertEqual(data, pygame.image.tobytes(second, "RGBA"))
            outputs.append(data)
        self.assertEqual(len(set(outputs)), len(outputs))

    def test_library_reading_hall_follows_the_curved_wing(self):
        # Simplified real library trace: round northwestern reading hall and
        # the large straight southeastern wing. A box-centered circle is wrong.
        polygon = [pygame.Vector2(p) for p in ((403, 378), (392, 41), (259, 40),
            (262, 73), (206, 51), (204, 32), (195, 17), (183, 7), (169, 0),
            (145, 0), (109, 15), (87, 31), (66, 50), (48, 67), (32, 92),
            (21, 109), (6, 103), (1, 118), (1, 144), (10, 169), (25, 187),
            (45, 200), (55, 201), (60, 203), (61, 222), (65, 387))]
        ink = pygame.Surface((406, 390), pygame.SRCALPHA)
        pygame.draw.polygon(ink, "white", polygon)
        features = _roof_features(pygame.mask.from_surface(ink), [polygon],
                                  self.profile("library"), "library")
        hall = next(image for kind, image in features if kind == "library-hall")
        bounds = pygame.mask.from_surface(hall).get_bounding_rects()[0]
        self.assertLess(bounds.centerx, ink.get_width()/2)
        self.assertLess(bounds.centery, ink.get_height()/2)
        self.assertGreater(bounds.width, ink.get_width()*.3)
        self.assertGreater(bounds.height, ink.get_height()*.3)

    def test_prop_depth_and_self_roof_clipping_survive_the_new_details(self):
        mask, rings = self.fixture("L")
        bounds = pygame.Rect(120, 180, *mask.get_size())
        shape = RenderShape("depth-fixture", "buildings", "新齋", bounds, mask,
                            (), tuple(tuple((p.x+bounds.x, p.y+bounds.y) for p in ring) for ring in rings))
        props = building_props(shape)
        self.assertGreater(len({p.depth for p in props}), 10)
        roof_origin = (bounds.x*ART_SCALE-2, bounds.y*ART_SCALE-(5+7*7))
        roof = _native_mask(mask)
        for prop in props:
            if prop.kind == "building-wall":
                wall = pygame.mask.from_surface(prop.image)
                self.assertIsNone(wall.overlap(roof, (roof_origin[0]-prop.rect.x,
                                                    roof_origin[1]-prop.rect.y)))


if __name__ == "__main__":
    unittest.main()
