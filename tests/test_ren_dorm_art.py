"""Check Ren Dormitory against the authored campus footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.ren_dorm_art import BRICK, HEIGHT


class RenDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "仁齋")

    def render(self, shape):
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = expected.get_size()
        image = pygame.Surface((w, h+HEIGHT+16), pygame.SRCALPHA)
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", shape.id))
            pos = prop.rect.move(-origin.x, HEIGHT-origin.y)
            image.blit(prop.image, pos)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return image

    def test_banded_tower_and_entry_survive_depth_sorting(self):
        original = self.dorm.mask.copy()
        image = self.render(self.dorm)
        # The final red tile courses wrap around the east end, opposite the sign.
        tower = image.subsurface((275, 0, 18, image.get_height()))
        bands = pygame.mask.from_threshold(tower, pygame.Color(BRICK), (1, 1, 1, 255))
        self.assertEqual(len(bands.get_bounding_rects()), 4)
        sign = pygame.mask.from_threshold(image, pygame.Color("#24677c"), (1, 1, 1, 255))
        self.assertTrue(any(60 < b.centerx < 95 and b.width >= 10 for b in sign.get_bounding_rects()))
        self.assertEqual(original.count(), self.dorm.mask.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_path_order_does_not_move_the_facade(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=(list(reversed(ring[9:]+ring[:9])),))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
