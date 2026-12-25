"""Keep 藝術學院大樓 a white ring over a terracotta box."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import arts_college_art as art


class ArtsCollegeTests(BlockChecks, unittest.TestCase):
    NAME = "藝術學院大樓"
    TOP = art.RING_TOP+16
    MAKE = staticmethod(art.arts_college_props)
    BLOCK = art._ArtsCollege
    CORNERS = art.OUTLINE
    FRONT = 19, 20

    def wall(self, a, b, low, high):
        a, b = self.block.plan(a), self.block.plan(b)
        return (*a, low), (*b, low), (*b, high), (*a, high)

    def test_the_ring_floats_over_the_terracotta_box(self):
        near = art.OUTLINE[18], art.OUTLINE[19]
        red = self.find(art.TERRACOTTA, art.TERRACOTTA_LIGHT, art.TERRACOTTA_SHADE, spread=22)
        low = self.within(red, *self.wall(*near, 6, art.RING_FLOOR-3))
        high = self.within(red, *self.wall(*near, art.RING_FLOOR+3, art.RING_TOP-1))
        self.assertGreater(low, 250)
        self.assertLess(high, low*.08)

    def test_a_dark_void_opens_at_the_far_end_of_the_road_front(self):
        dark = self.within(self.find(art.VOID, spread=8), *self.wall(art.OUTLINE[10], art.OUTLINE[11], 5, 24))
        self.assertGreater(dark, 90)

    def test_heights_step_down_to_the_link(self):
        self.assertGreater(art.RING_TOP, art.WING_TOP)
        self.assertGreater(art.WING_TOP, art.LINK_TOP)
        self.assertGreater(self.find(*art.SKY_GLASS).count(), 2500)


if __name__ == "__main__":
    unittest.main()
