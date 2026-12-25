"""Check the finished Hua Dorm elevations against the campus footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.hua_dorm_art import CANOPY, FAN, HEIGHT, LETTERS, STOREY


class HuaDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "華齋")

    def render(self, dorm):
        origin = pygame.Vector2(dorm.bounds.topleft)*ART_SCALE
        footprint = _native_mask(dorm.mask)
        roof = pygame.Mask(footprint.get_size())
        w, h = roof.get_size()
        image = pygame.Surface((w+24, h+HEIGHT+24), pygame.SRCALPHA)
        props = building_props(dorm)
        self.assertGreater(len({p.depth for p in props if p.kind == "building-wall"}), 30)
        for prop in sorted(props, key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", dorm.id))
            pos = prop.rect.move(-origin.x, HEIGHT-origin.y)
            image.blit(prop.image, pos.move(12, 0))
            if prop.kind == "building-roof":
                self.assertEqual(prop.rect.bottom+HEIGHT, prop.depth*ART_SCALE)
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
        self.assertEqual(roof.count(), footprint.count())
        self.assertEqual(roof.overlap_area(footprint, (0, 0)), footprint.count())
        return image

    def test_three_storeys_entry_and_stair_survive_depth_sorting(self):
        original = self.dorm.mask.copy()
        image = self.render(self.dorm)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(self.dorm.mask.overlap_area(original, (0, 0)), original.count())

        def details(color):
            return pygame.mask.from_threshold(image, pygame.Color(color), (1, 1, 1, 255))

        # Aligned condensers in the first window bay on each of three floors.
        fans = details(FAN).get_bounding_rects()
        left = min(box.x for box in fans)
        rows = sorted(box.top for box in fans if box.x == left)
        self.assertEqual(rows, [rows[0]+i*STOREY for i in range(3)])
        self.assertGreater(details(LETTERS).count(), 90)
        self.assertGreater(details(CANOPY).count(), 180)

    def test_winding_and_start_point_do_not_move_the_stair(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[1:]+ring[:1])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
