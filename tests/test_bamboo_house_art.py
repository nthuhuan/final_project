"""Keep 竹屋 recognisable by its bamboo roofs and its arched crown."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import bamboo_house_art as art


class BambooHouseTests(BlockChecks, unittest.TestCase):
    NAME = "原住民族科學發展中心（竹屋）"
    TOP = art.CROWN+art.ARCH+10
    MAKE = staticmethod(art.bamboo_house_props)
    BLOCK = art._BambooHouse
    CORNERS = art.OUTLINE
    FRONT = 17, 16      # The corridor stands in front of the main house.
    PIECES = 90

    def test_the_arched_roof_is_highest_in_the_middle(self):
        x0, x1, d0, _ = art.UPPER
        edge = self.find(art.FASCIA)

        def height(x):
            u, v = self.at(x, d0-4)
            return max(z for z in range(art.SKIRT, art.CROWN+art.ARCH+3) if edge.get_at((u, v-z)))

        middle = height((x0+x1)//2)
        self.assertGreater(middle, height(x0)+1)
        self.assertGreater(middle, height(x1-1)+1)

    def test_split_bamboo_covers_the_front_and_old_brown_the_back(self):
        golden = self.on_roof(art.BAMBOO, 40, 85, 28, 40, art.EAVE+2, 40)
        self.assertGreater(golden, .6)
        self.assertGreater(self.on_roof(art.AGED, 5, 75, 130, 142, art.FAR_EAVE+3, 24), .6)

    def test_a_brown_door_stands_between_bamboo_panels(self):
        front = (22, 27, 0), (101, 28, 0), (101, 28, art.EAVE), (22, 27, art.EAVE)
        self.assertGreater(self.within(self.find(art.DOOR, art.DOOR_LIGHT), *front), 40)
        self.assertGreater(self.within(self.find(*art.STRIPS), *front), 80)
        self.assertGreater(self.within(self.find(art.BASE), *front), 90)


if __name__ == "__main__":
    unittest.main()
