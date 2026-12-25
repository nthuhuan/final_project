"""Verify the lake-facing elevation against the actual campus footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.liu_art import HEIGHT


class LiuArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hall = next(s for s in campus_map().render_shapes if s.name == "劉炯朗館")

    def render(self, hall):
        props = building_props(hall)
        self.assertEqual({p.occluder_id for p in props}, {("building", hall.id)})
        origin = pygame.Vector2(hall.bounds.topleft)*ART_SCALE
        width, height = pygame.Vector2(hall.bounds.size)*ART_SCALE
        image = pygame.Surface((width, height+HEIGHT), pygame.SRCALPHA)
        roof = pygame.Mask((width, height))
        for p in sorted(props, key=lambda item: item.depth):
            pos = p.rect.move(-origin.x, HEIGHT-origin.y)
            image.blit(p.image, pos)
            if p.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(p.image), pos.topleft)
        expected = _native_mask(hall.mask)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return image

    def test_entry_remains_visible_between_wings(self):
        original = self.hall.mask.copy()
        image = self.render(self.hall)
        self.assertEqual(original.count(), self.hall.mask.count())
        self.assertEqual(original.overlap_area(self.hall.mask, (0, 0)), original.count())
        # The foreground wing must leave the planted median and the approach open.
        self.assertEqual(image.get_at((90, HEIGHT+265)).a, 0)
        median = image.subsurface((124, HEIGHT+240, 35, 25))
        pixels = (median.get_at((x, y)) for x in range(median.get_width())
                  for y in range(median.get_height()))
        self.assertGreater(sum(g > max(r, b)+25 for r, g, b, _ in pixels), 50)

    def test_reversing_and_restarting_the_path_preserves_the_facade(self):
        ring, = self.hall.polygons
        moved = list(reversed(ring[11:]+ring[:11]))
        other = replace(self.hall, polygons=(moved,))
        self.assertEqual(pygame.image.tobytes(self.render(self.hall), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
