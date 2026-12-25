"""Keep the cement walk-ups of the west yard on their traced footprints."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import west_walkup_art as art
from nthu_quest.yard_art import STEEL


class _Block(BlockChecks):
    MAKE = staticmethod(art.west_walkup_props)
    TOP = art.TOP+art._Block.ROOM
    PIECES = 60

    def roof_share(self, color, *places):
        """How much of a footprint polygon wears ``color`` at roof height."""
        corners = [(*self.block.plan(p), art.TOP) for p in places]
        whole = pygame.Mask(self.scene.get_size(), fill=True)
        return self.within(self.find(color), *corners)/self.within(whole, *corners)

    def test_louvres_and_open_balconies_mark_the_walls(self):
        self.assertGreater(self.find(art.LOUVRE).count(), 20)
        self.assertGreater(self.find(art.GRILLE).count(), 40)
        self.assertGreater(self.find(art.DOOR).count(), 5)

    def test_steel_tanks_stand_on_the_stair_roof(self):
        steel = self.find(*STEEL[:2])
        for place in self.block.TANKS:
            u, v = self.at(*self.block.plan(place), art.TOP)
            self.assertGreater(steel.overlap_area(pygame.Mask((10, 12), fill=True), (u-5, v-9)), 15)

    def test_each_flat_has_the_roof_of_its_own_block(self):
        for color, places in self.COATS:
            self.assertGreater(self.roof_share(color, *places), .5, color)


class Block52Tests(_Block, unittest.TestCase):
    NAME, PART, BLOCK = "西院宿舍52-58", 0, art._Block52
    CORNERS, FRONT = art.BLOCK_52, (4, 5)
    COATS = ((art.WHITE, ((14, 52), (34, 38), (56, 68), (34, 84))), (art.WHITE, ((92, 16), (102, 10), (122, 38), (100, 54))))


class Block56Tests(_Block, unittest.TestCase):
    NAME, PART, BLOCK = "西院宿舍52-58", 1, art._Block56
    CORNERS, FRONT = art.BLOCK_56, (4, 5)
    COATS = ((art.WHITE, ((14, 52), (30, 40), (42, 62), (30, 80))), (art.GREY, ((92, 16), (102, 10), (122, 38), (100, 54))))


class Block51Tests(_Block, unittest.TestCase):
    NAME, PART, BLOCK = "西院宿舍51-57", 0, art._Block51
    CORNERS, FRONT = art.BLOCK_51, (6, 7)
    COATS = ((art.WHITE, ((12, 82), (38, 62), (56, 84), (30, 106))), (art.GREY, ((60, 28), (80, 12), (88, 26), (74, 42))))

    def test_glazed_balconies_have_white_frames(self):
        self.assertGreater(self.find(art.WHITE_FRAME, spread=30).count(), 40)


class Block55Tests(_Block, unittest.TestCase):
    NAME, PART, BLOCK = "西院宿舍51-57", 1, art._Block55
    CORNERS, FRONT = art.BLOCK_55, (8, 9)                       # The stair juts out beside the flat's wall.
    COATS = ((art.WHITE, ((12, 58), (40, 38), (56, 62), (32, 82))), (art.SLATE, ((82, 38), (98, 24), (108, 38), (92, 50))))


if __name__ == "__main__":
    unittest.main()
