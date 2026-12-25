"""Check 義齋 against the actual campus mask."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.yi_dorm_art import BLUE, GOLD, HEIGHT, SIGN


class YiDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.dorm = next(s for s in campus.render_shapes if s.name == "義齋")

    def setUp(self):
        self.image = self.render(self.dorm)

    def render(self, shape):
        expected = _native_mask(shape.mask)
        w, h = expected.get_size()
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        image = pygame.Surface((w, h+HEIGHT), pygame.SRCALPHA)
        roof = pygame.Mask((w, h))
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", shape.id))
            pos = prop.rect.move(-origin.x, HEIGHT-origin.y)
            self.assertTrue(image.get_rect().contains(pos))
            image.blit(prop.image, pos)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
                self.assertEqual(prop.rect.bottom+HEIGHT, prop.depth*ART_SCALE)
            else:
                self.assertEqual(prop.kind, "building-wall")
                self.assertEqual(prop.rect.bottom, prop.depth*ART_SCALE)
                # Every wall strip sorts at its own south-facing ground edge.
                foot = pos.bottom-HEIGHT
                for x in range(pos.left, pos.right):
                    self.assertTrue(expected.get_at((x, foot-1)))
                    self.assertFalse(foot < h and expected.get_at((x, foot)))
        self.assert_mask_equal(roof, expected)
        full = pygame.Mask(image.get_size())
        for offset in range(HEIGHT+1):
            full.draw(expected, (0, offset))
        self.assert_mask_equal(pygame.mask.from_surface(image), full)
        return image

    def assert_mask_equal(self, actual, expected):
        self.assertEqual(actual.count(), expected.count())
        self.assertEqual(actual.overlap_area(expected, (0, 0)), expected.count())

    def colour(self, color, tolerance=1):
        return pygame.mask.from_threshold(self.image, pygame.Color(color),
                                          (tolerance, tolerance, tolerance, 255))

    def test_gilt_name_reads_top_to_bottom_on_the_service_block(self):
        gold = self.colour(GOLD)
        box = gold.get_bounding_rects()
        left, right = min(r.left for r in box), max(r.right for r in box)
        top, bottom = min(r.top for r in box), max(r.bottom for r in box)
        self.assertLessEqual(right-left, 10)
        self.assertGreaterEqual(bottom-top, 20)
        # The name sits at the west end, above the blue service-centre glass.
        self.assertGreater(left, self.image.get_width()*0.7)
        # The tinted panes stay blue in the shade of the block and the drum.
        lobby = self.colour(BLUE, 40).get_bounding_rects()
        self.assertTrue(lobby)
        self.assertLess(bottom, min(r.top for r in lobby))
        self.assertTrue(self.colour(SIGN).count())

    def test_rooms_have_wall_hung_condensers(self):
        bodies = self.colour("#f9f9f4")
        self.assertGreater(len(bodies.get_bounding_rects()), 40)

    def test_path_order_does_not_change_the_building(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[7:]+ring[:7])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.image, "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_unfamiliar_outline_falls_back_to_generic_rendering(self):
        other = replace(self.dorm, polygons=(self.dorm.polygons[0][:4],))
        roofs = [p for p in building_props(other) if p.kind == "building-roof"]
        self.assertTrue(roofs)
        self.assertNotEqual(roofs[0].depth*ART_SCALE-roofs[0].rect.bottom, HEIGHT)


if __name__ == "__main__":
    unittest.main()
