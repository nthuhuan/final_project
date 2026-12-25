"""Check the two 實齋 buildings against the actual campus masks."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.shi_dorm_art import BRICK, FAN, GOLD, HEIGHT, LOUNGE_HEIGHT


class ShiDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.dorm = next(s for s in campus.render_shapes if s.name == "實齋")
        cls.lounge = next(s for s in campus.render_shapes if s.name == "實齋交誼廳")

    def render(self, shape, height):
        expected = _native_mask(shape.mask)
        w, h = expected.get_size()
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        image = pygame.Surface((w, h+height), pygame.SRCALPHA)
        roof = pygame.Mask((w, h))
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", shape.id))
            pos = prop.rect.move(-origin.x, height-origin.y)
            self.assertTrue(image.get_rect().contains(pos))
            image.blit(prop.image, pos)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
                self.assertEqual(prop.rect.bottom+height, prop.depth*ART_SCALE)
            else:
                self.assertEqual(prop.kind, "building-wall")
                self.assertEqual(prop.rect.bottom, prop.depth*ART_SCALE)
                # Every wall strip sorts at its own south-facing ground edge.
                foot = pos.bottom-height
                for x in range(pos.left, pos.right):
                    self.assertTrue(expected.get_at((x, foot-1)))
                    self.assertFalse(foot < h and expected.get_at((x, foot)))
        self.assert_mask_equal(roof, expected)
        full = pygame.Mask(image.get_size())
        for offset in range(height+1):
            full.draw(expected, (0, offset))
        self.assert_mask_equal(pygame.mask.from_surface(image), full)
        self.assert_mask_equal(_native_mask(shape.mask), expected)
        return image

    def assert_mask_equal(self, actual, expected):
        self.assertEqual(actual.count(), expected.count())
        self.assertEqual(actual.overlap_area(expected, (0, 0)), expected.count())

    def test_room_bays_and_banded_storeys(self):
        image = self.render(self.dorm, HEIGHT)
        brick = pygame.mask.from_threshold(image, pygame.Color(BRICK), (1, 1, 1, 255))
        fans = pygame.mask.from_threshold(image, pygame.Color(FAN), (1, 1, 1, 255))
        self.assertEqual(len(brick.get_bounding_rects()), 3*15)
        # The projecting stair wing hides the leftmost condensers.
        self.assertGreaterEqual(len(fans.get_bounding_rects()), 3*14)

    def test_lounge_sign_stays_level_above_the_sloping_path(self):
        image = self.render(self.lounge, LOUNGE_HEIGHT)
        gold = pygame.mask.from_threshold(image, pygame.Color(GOLD), (1, 1, 1, 255))
        first, second = sorted(gold.get_bounding_rects(), key=lambda r: r.x)
        self.assertEqual(first.top, second.top)
        self.assertGreater(first.left, image.get_width()*0.7)
        self.assertGreater(first.top, image.get_height()-LOUNGE_HEIGHT)

    def test_path_order_does_not_change_either_building(self):
        for shape, height in ((self.dorm, HEIGHT), (self.lounge, LOUNGE_HEIGHT)):
            ring, = shape.polygons
            other = replace(shape, polygons=((ring[7:]+ring[:7])[::-1],))
            self.assertEqual(pygame.image.tobytes(self.render(shape, height), "RGBA"),
                             pygame.image.tobytes(self.render(other, height), "RGBA"))

    def test_unfamiliar_outline_falls_back_to_generic_rendering(self):
        for shape, height in ((self.dorm, HEIGHT), (self.lounge, LOUNGE_HEIGHT)):
            other = replace(shape, polygons=(shape.polygons[0][:4],))
            roofs = [p for p in building_props(other) if p.kind == "building-roof"]
            self.assertTrue(roofs)
            self.assertNotEqual(roofs[0].depth*ART_SCALE-roofs[0].rect.bottom, height)


if __name__ == "__main__":
    unittest.main()
