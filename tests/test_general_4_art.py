"""Check General Building IV against the actual campus footprint and entrance."""
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.general_4_art import HEIGHT


class GeneralFourArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.hall = next(s for s in campus.render_shapes if s.name == "第四綜合大樓")
        cls.entrance = campus.landmarks[cls.hall.name].entrance
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE

    def test_roof_preserves_courtyard_and_collision(self):
        original = self.hall.mask.copy()
        expected = _native_mask(original)
        roof = pygame.Mask(expected.get_size())
        for prop in building_props(self.hall):
            self.assertEqual(prop.occluder_id, ("building", self.hall.id))
            if prop.kind == "building-roof":
                pos = prop.rect.move(-self.origin.x, HEIGHT-self.origin.y)
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
            else:
                self.assertEqual(prop.rect.bottom, prop.depth*ART_SCALE)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        self.assertEqual(self.hall.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.hall.mask, (0, 0)), original.count())

    def test_entrance_between_post_boxes_and_shop(self):
        w, h = _native_mask(self.hall.mask).get_size()
        image = pygame.Surface((w, h+HEIGHT), pygame.SRCALPHA)
        for prop in sorted(building_props(self.hall), key=lambda p: p.depth):
            image.blit(prop.image, prop.rect.move(-self.origin.x, HEIGHT-self.origin.y))
        x = round(self.entrance.x*ART_SCALE-self.origin.x)
        front = image.subsurface((0, h-8, w, HEIGHT+8))

        def locate(color):
            pixels = pygame.mask.from_threshold(front, pygame.Color(color), (1, 1, 1, 255))
            self.assertGreater(pixels.count(), 0, color)
            return pixels.get_bounding_rects()

        self.assertLess(locate("#df5340")[0].right, x)
        self.assertTrue(any(abs(door.centerx-x) < 7 for door in locate("#547080")))
        sign = locate("#1472ca")[0]
        self.assertGreater(sign.left, x)
        # Metal posts separate the glazed railing into individual panes.
        panes = sorted(locate("#76a5aa"), key=lambda box: box.left)
        self.assertGreater(panes[0].left, sign.right)
        self.assertGreater(panes[-1].right-panes[0].left, 40)
        self.assertLess(panes[-1].top, panes[0].top-12)
