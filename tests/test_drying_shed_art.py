"""Keep 義齋曬衣場 a slatted shed with washing inside."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import drying_shed_art as art


class DryingShedTests(BlockChecks, unittest.TestCase):
    NAME = "義齋曬衣場"
    TOP = art.EAVE+art.RISE+6
    MAKE = staticmethod(art.drying_shed_props)
    BLOCK = art._Shed
    CORNERS = art.OUTLINE
    FRONT = 2, 1
    PIECES = 40

    def test_cream_sheets_give_way_to_green_ones_on_the_right(self):
        w, joint = self.block.width, art.JOINTS[0]
        z = art.EAVE+art.RISE//2
        cream = self.on_roof(art.CREAM, 5, w*joint-4, 2, 9, z, 18)
        green = self.on_roof(art.GREEN, w*joint+4, w-4, 2, 9, z, 18)
        self.assertGreater(cream, .6)
        self.assertGreater(green, .5)

    def test_washing_hangs_behind_brown_slats(self):
        front = (0, 0, 1), (self.block.width, 0, 1), (self.block.width, 0, art.EAVE), (0, 0, art.EAVE)
        self.assertGreater(self.within(self.find(*art.SLATS), *front), 300)
        self.assertGreater(self.within(self.find(*art.WASHING), *front), 60)


if __name__ == "__main__":
    unittest.main()
