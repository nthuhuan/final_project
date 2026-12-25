"""Check the rendered Shui Mu facade against the authored campus footprint."""
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.shuimu_art import HEIGHT


class ShuiMuArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.shape = next(s for s in campus.render_shapes if s.name == "水木生活中心")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        checkpoint = next(p for p in campus.checkpoints.values() if p.name == "水木生活中心2")
        cls.door = checkpoint.center*ART_SCALE-cls.origin

    def test_projected_roof_matches_original_ground_mask(self):
        expected = _native_mask(self.shape.mask)
        roof = pygame.Mask(expected.get_size())
        for prop in building_props(self.shape):
            self.assertEqual(prop.occluder_id, ("building", self.shape.id))
            if prop.kind == "building-roof":
                rect = prop.rect.move(-self.origin.x, HEIGHT-self.origin.y)
                roof.draw(pygame.mask.from_surface(prop.image), rect.topleft)
                self.assertLessEqual(abs(prop.depth*ART_SCALE-self.origin.y-rect.bottom), 1)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        actual = _native_mask(self.shape.mask)
        self.assertEqual(actual.count(), expected.count())
        self.assertEqual(actual.overlap_area(expected, (0, 0)), expected.count())

    def test_recessed_door_and_lettering_flank_the_street_checkpoint(self):
        size = _native_mask(self.shape.mask).get_size()
        scene = pygame.Surface(size)
        for prop in sorted(building_props(self.shape), key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(-self.origin.x, -self.origin.y))
        x, y = round(self.door.x), round(self.door.y)
        for color, area, minimum in (
            ("#ff5746", (x-12, y-34, 28, 12), 25),  # LED sign
            ("#583d64", (x-36, y-26, 26, 48), 90),  # purple vertical lettering
            ("#41967f", (x+20, y-36, 90, 20), 60),  # three shop awnings
        ):
            pixels = pygame.mask.from_threshold(scene.subsurface(area), pygame.Color(color),
                                                (1, 1, 1, 255))
            self.assertGreater(pixels.count(), minimum, color)
