"""The old gym must keep the sloping street and parking bays clear."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.table_tennis_art import HEIGHT


class TableTennisArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hall = next(s for s in campus_map().render_shapes if s.name == "桌球館")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE

    def test_roof_and_walls_follow_the_original_footprint(self):
        expected = _native_mask(self.hall.mask)
        roof = pygame.Mask(expected.get_size())
        walls = pygame.Mask((roof.get_size()[0], roof.get_size()[1]+HEIGHT))
        for prop in building_props(self.hall):
            self.assertEqual(prop.occluder_id, ("building", self.hall.id))
            rect = prop.rect.move(-self.origin.x, HEIGHT-self.origin.y)
            target = roof if prop.kind == "building-roof" else walls
            target.draw(pygame.mask.from_surface(prop.image), rect.topleft)
            foot = rect.bottom if target is roof else rect.bottom-HEIGHT
            self.assertEqual(prop.depth*ART_SCALE, self.origin.y+foot)
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        self.assertFalse(roof.overlap(walls, (0, 0)))
        # A wall extends exactly from each raised eave to its ground edge.
        expected_walls = pygame.Mask(walls.get_size())
        for y in range(1, HEIGHT+1):
            expected_walls.draw(expected, (0, y))
        expected_walls.erase(expected, (0, 0))
        self.assertEqual(walls.count(), expected_walls.count())
        self.assertEqual(walls.overlap_area(expected_walls, (0, 0)), walls.count())

    def test_six_pairs_of_shells_survive_path_reversal(self):
        def render(hall):
            image = pygame.Surface((hall.bounds.w*ART_SCALE, hall.bounds.h*ART_SCALE+HEIGHT),
                                   pygame.SRCALPHA)
            for p in sorted(building_props(hall), key=lambda p: p.depth):
                image.blit(p.image, p.rect.move(-self.origin.x, HEIGHT-self.origin.y))
            return image

        image = render(self.hall)
        drains = pygame.mask.from_threshold(image, pygame.Color("#657777"), (1, 1, 1, 255))
        self.assertEqual(len(drains.get_bounding_rects()), 12)
        ring = self.hall.polygons[0]
        other = replace(self.hall, polygons=((ring[1:]+ring[:1])[::-1],))
        self.assertEqual(pygame.image.tobytes(image, "RGBA"),
                         pygame.image.tobytes(render(other), "RGBA"))
