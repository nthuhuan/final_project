"""Keep 學齋水塔 an open frame that carries a tank."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import water_tower_art as art
from nthu_quest.building_art import _native_mask, _rings, building_props
from shared_maps import campus_map


class WaterTowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shape = next(s for s in campus_map().render_shapes if s.kind == "buildings" and s.name == "學齋水塔")
        cls.mask = _native_mask(cls.shape.mask)
        cls.props = building_props(cls.shape)
        origin = pygame.Vector2(cls.shape.bounds.topleft)*2
        width, height = cls.mask.get_size()
        cls.scene = pygame.Surface((width+80, height+art.TOP+80), pygame.SRCALPHA)
        cls.shift = pygame.Vector2(40-origin.x, art.TOP+40-origin.y)
        cls.drawn = pygame.Mask(cls.scene.get_size())
        cls.overlap = 0
        for prop in cls.props:
            place = prop.rect.move(cls.shift)
            piece = pygame.mask.from_surface(prop.image)
            cls.overlap += cls.drawn.overlap_area(piece, place.topleft)
            cls.drawn.draw(piece, place.topleft)
            cls.scene.blit(prop.image, place)

    def test_it_uses_its_own_art_and_fades_as_one(self):
        own = art.water_tower_props(self.shape, _rings(self.shape), self.mask)
        self.assertEqual(len(own), len(self.props))
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shape.id)})
        self.assertEqual(self.overlap, 0)

    def test_the_tank_covers_the_whole_outline_at_the_top(self):
        self.assertEqual(self.drawn.overlap_area(self.mask, (40, 40)), self.mask.count())

    def test_the_ground_shows_between_the_legs(self):
        inside = self.drawn.overlap_area(self.mask, (40, art.TOP+40))
        self.assertGreater(inside, self.mask.count()*.12)
        self.assertLess(inside, self.mask.count()*.75)

    def test_legs_lean_inwards_as_they_rise(self):
        tower = art._Tower(self.shape, self.mask)
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            low, high = tower.station(i, j, 0), tower.station(i, j, art.FLOOR)
            middle = pygame.Vector2(tower.width/2, tower.depth/2)
            self.assertLess(middle.distance_to(high[:2]), middle.distance_to(low[:2]))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        rings = [[p+(6, 0) if i == 0 else p for i, p in enumerate(_rings(self.shape)[0])]]
        self.assertEqual(art.water_tower_props(self.shape, rings, self.mask), [])


if __name__ == "__main__":
    unittest.main()
