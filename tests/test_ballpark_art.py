"""Keep the dugout and the batting shed of the baseball field apart."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import ballpark_art as art
from nthu_quest.block_art import split_shape
from nthu_quest.building_art import ART_SCALE


class _Ballpark(BlockChecks):
    NAME = "棒球場休息區與打擊練習場"
    MAKE = staticmethod(art.ballpark_props)
    PIECES = 25


class DugoutTests(_Ballpark, unittest.TestCase):
    PART, TOP, BLOCK = 0, art.DUGOUT_TOP+6, art._Dugout
    CORNERS, FRONT = art.DUGOUT, (1, 2)

    def test_two_white_panels_cover_the_dugout(self):
        w = self.block.width
        for a, b in art.PANELS:
            self.assertGreater(self.on_roof(art.WHITE, w*a+3, w*b-2, 3, 29, art.DUGOUT_TOP, 14), .6)


class CageTests(_Ballpark, unittest.TestCase):
    PART, TOP, BLOCK = 1, art.CAGE_EAVE+art.CAGE_RISE+6, art._Cage
    CORNERS, FRONT = art.CAGE, (2, 3)

    @staticmethod
    def cover(shape, props):
        """Every pixel the props paint, around the whole footprint."""
        mask = pygame.Mask((shape.bounds.w*ART_SCALE+200, shape.bounds.h*ART_SCALE+200))
        for prop in props:
            mask.draw(pygame.mask.from_surface(prop.image),
                      (prop.rect.x-shape.bounds.x*ART_SCALE+100, prop.rect.y-shape.bounds.y*ART_SCALE+100))
        return mask

    def test_green_frames_and_a_net_stand_under_the_navy_roof(self):
        self.assertGreater(self.find(art.NAVY, spread=14).count(), 1500)
        self.assertGreater(self.find(art.FRAME, art.FRAME_LIGHT).count(), 150)
        self.assertGreater(self.find(art.NET, art.tone(art.NET, .86)).count(), 150)

    def test_both_parts_are_drawn_and_fade_together(self):
        whole = next(s for s in self.campus.render_shapes if s.name == self.NAME)
        parts = split_shape(whole)
        self.assertEqual(sum(p.mask.count() for p in parts), whole.mask.count())
        own = art.ballpark_props(whole, None, None)
        apart = [prop for part in parts for prop in art.ballpark_props(part, None, None)]
        drawn, alone = self.cover(whole, own), self.cover(whole, apart)
        self.assertEqual(drawn.count(), alone.count())
        self.assertEqual(drawn.overlap_area(alone, (0, 0)), alone.count())
        # Nothing is drawn twice: the shed is cut out where the dugout stands before it.
        self.assertEqual(drawn.count(), sum(pygame.mask.from_surface(p.image).count() for p in own))
        self.assertEqual({p.occluder_id for p in own}, {("building", whole.id)})


if __name__ == "__main__":
    unittest.main()
