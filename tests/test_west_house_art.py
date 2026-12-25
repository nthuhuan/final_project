"""Keep the old houses of the west yard on their traced footprints."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import west_house_art as art
from nthu_quest.yard_art import STEEL


class _House(BlockChecks):
    MAKE = staticmethod(art.west_house_props)
    TOP = art.TOP+art.TILE_RISE+12

    def test_lattice_grilles_cover_the_strip_windows(self):
        self.assertGreater(self.find(art.LATTICE).count(), 150)
        self.assertGreater(self.find(*art.GLASS).count(), 150)
        self.assertGreater(self.find(art.PLATE).count(), 1)


class House35Tests(_House, unittest.TestCase):
    NAME, BLOCK = "西院宿舍35", art._House35
    CORNERS, FRONT = art.HOUSE_35, (0, 18)
    PIECES = 50

    def test_the_white_roof_lies_beside_a_dark_one(self):
        share = lambda color, x0, x1: self.on_roof(color, x0, x1, 8, 30, art.TOP, 10)
        self.assertGreater(share(art.WHITE, 14, 55), .6)
        self.assertGreater(share(art.DARK, 68, 90), .4)


class Houses32Tests(_House, unittest.TestCase):
    NAME, BLOCK = "教職員單身宿舍32-34", art._Houses32
    CORNERS, FRONT = art.HOUSES_32, (0, 1)

    def test_one_small_house_has_a_red_tiled_roof(self):
        red = self.find(art.TILE, spread=40)
        corners = [(*self.block.plan(p), art.TOP) for p in art._Houses32.TILED]
        self.assertGreater(self.within(red, *corners), 700)
        self.assertGreater(self.within(red, *corners), red.count()*.8)

    def test_steel_tanks_stand_on_the_dark_roof(self):
        steel = self.find(*STEEL[:2])
        for x, y in ((30, 34), (97, 30)):
            u, v = self.at(*self.block.plan((x, y)), art.TOP)
            self.assertGreater(steel.overlap_area(pygame.Mask((10, 14), fill=True), (u-5, v-11)), 15)


if __name__ == "__main__":
    unittest.main()
