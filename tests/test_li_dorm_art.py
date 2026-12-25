"""Keep the Li Dorm facade registered to the campus and its main portal."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.li_dorm_art import HEIGHT


class LiDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.dorm = next(s for s in campus.render_shapes if s.name == "禮齋")
        cls.entry = next(p.center for p in campus.checkpoints.values() if p.name == "禮齋1")

    def render(self, dorm):
        origin = pygame.Vector2(dorm.bounds.topleft)*ART_SCALE
        expected = _native_mask(dorm.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = roof.get_size()
        image = pygame.Surface((w, h+HEIGHT), pygame.SRCALPHA)
        for prop in sorted(building_props(dorm), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", dorm.id))
            pos = prop.rect.move(-origin.x, HEIGHT-origin.y)
            image.blit(prop.image, pos)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return image

    def test_three_brick_screens_above_service_centre_entrance(self):
        original = self.dorm.mask.copy()
        image = self.render(self.dorm)
        x, y = (self.entry-pygame.Vector2(self.dorm.bounds.topleft))*ART_SCALE
        # Inspect the final depth-sorted image so an obscured entrance fails too.
        brick = pygame.mask.from_threshold(image, pygame.Color("#804937"), (1, 1, 1, 255))
        panels = brick.get_bounding_rects()
        self.assertEqual(len(panels), 3)
        for panel in panels:
            self.assertLess(abs(panel.centerx-x), 4)
            self.assertLess(panel.bottom, HEIGHT+y)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_path_order_does_not_move_the_entrance(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=(list(reversed(ring[7:]+ring[:7])),))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
