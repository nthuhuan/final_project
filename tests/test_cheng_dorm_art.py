"""Check the folded facade and low entrance against the actual 誠齋 footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.cheng_dorm_art import FAN, GOLD, GREEN, HEIGHT, PORCH


class ChengDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shape = next(s for s in campus_map().render_shapes if s.name == "誠齋")
        cls.mask = _native_mask(cls.shape.mask)
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE

    def render(self, shape):
        w, h = self.mask.get_size()
        image = pygame.Surface((w, h+HEIGHT), pygame.SRCALPHA)
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            pos = prop.rect.move(-self.origin.x, HEIGHT-self.origin.y)
            self.assertTrue(image.get_rect().contains(pos))
            image.blit(prop.image, pos)
        return image

    def assert_same_mask(self, a, b):
        self.assertEqual(a.count(), b.count())
        self.assertEqual(a.overlap_area(b, (0, 0)), a.count())

    def test_two_roofs_partition_the_original_mask_without_gaps(self):
        planes = {z: pygame.Mask(self.mask.get_size()) for z in (HEIGHT, PORCH)}
        for prop in building_props(self.shape):
            self.assertEqual(prop.occluder_id, ("building", self.shape.id))
            z = prop.depth*ART_SCALE-prop.rect.bottom
            if prop.kind == "building-roof":
                pos = prop.rect.move(-self.origin.x, z-self.origin.y)
                planes[z].draw(pygame.mask.from_surface(prop.image), pos.topleft)
            else:
                self.assertEqual(prop.kind, "building-wall")
                self.assertEqual(z, 0)
        self.assertFalse(planes[HEIGHT].overlap(planes[PORCH], (0, 0)))
        combined = pygame.Mask(self.mask.get_size())
        image = self.render(self.shape)
        solid = pygame.Mask(image.get_size())
        for z, plane in planes.items():
            self.assertEqual(len(plane.get_bounding_rects()), 1)
            combined.draw(plane, (0, 0))
            for y in range(HEIGHT-z, HEIGHT+1):
                solid.draw(plane, (0, y))
        self.assert_same_mask(combined, self.mask)
        self.assert_same_mask(_native_mask(self.shape.mask), self.mask)
        self.assert_same_mask(pygame.mask.from_surface(image), solid)

    def test_condensers_end_lettering_and_glazed_entrance(self):
        image = self.render(self.shape)

        def details(color):
            return pygame.mask.from_threshold(image, pygame.Color(color), (1, 1, 1, 255))

        # Three ground-floor bays are hidden by the entrance canopy.
        self.assertEqual(len(details(FAN).get_bounding_rects()), 3*13-3)
        self.assertGreater(details(GOLD).count(), 90)
        self.assertEqual(len(details(GREEN).get_bounding_rects()), 2)

    def test_path_order_and_winding_do_not_move_the_entrance(self):
        ring, = self.shape.polygons
        other = replace(self.shape, polygons=((ring[7:]+ring[:7])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(other), "RGBA"),
                         pygame.image.tobytes(self.render(self.shape), "RGBA"))

    def test_unrecognized_outline_uses_the_default_profile(self):
        other = replace(self.shape, polygons=(self.shape.polygons[0][:4],))
        roofs = [p for p in building_props(other) if p.kind == "building-roof"]
        self.assertTrue(roofs)
        self.assertNotIn(roofs[0].depth*ART_SCALE-roofs[0].rect.bottom, (HEIGHT, PORCH))


if __name__ == "__main__":
    unittest.main()
