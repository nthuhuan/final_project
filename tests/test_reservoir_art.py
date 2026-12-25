"""Keep the covered reservoirs and the open pool on their traced outlines."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import reservoir_art as art


class _Reservoir(BlockChecks):
    MAKE = staticmethod(art.reservoir_props)
    PIECES = 30


class CampusReservoirTests(_Reservoir, unittest.TestCase):
    NAME, TOP, BLOCK = "清華大學配水池", art.CAMPUS_TOP+14, art._Campus
    CORNERS, FRONT = art.CAMPUS, (2, 3)

    def test_the_roof_is_bright_green_with_worn_seams(self):
        w, d = self.block.width, self.block.depth
        self.assertGreater(self.on_roof(art.GREEN, 10, w-10, 10, d-10, art.CAMPUS_TOP, 24), .7)
        self.assertGreater(self.find(*art.WORN).count(), 200)


class SquareReservoirTests(_Reservoir, unittest.TestCase):
    NAME, TOP, BLOCK, PART = "齋區配水池", art.SQUARE_TOP+14, art._Square, 0
    CORNERS, FRONT = art.SQUARE, (2, 3)

    def test_white_paint_peels_from_the_walls(self):
        paint, bare = self.find(*art.PAINT), self.find(*art.BARE)
        self.assertGreater(paint.count(), 300)
        self.assertGreater(bare.count(), 200)

    def test_leaves_lie_on_the_dark_roof(self):
        w, d = self.block.width, self.block.depth
        self.assertGreater(self.on_roof(art.DARK, 10, w-10, 10, d-10, art.SQUARE_TOP, 12), .6)
        self.assertGreater(self.find(*art.LITTER).count(), 300)


class RoundReservoirTests(_Reservoir, unittest.TestCase):
    NAME, TOP, BLOCK, PART = "齋區配水池", art.ROUND_TOP+18, art._Round, 1
    CORNERS, FRONT = art.ROUND, (23, 11)

    def test_the_red_door_faces_the_viewer(self):
        door = self.find(art.DOOR, art.DOOR_LIGHT, spread=12)
        box = door.get_bounding_rects()[0]
        self.assertLess(abs(box.centerx-self.at(art.ROUND_RADIUS, 0)[0]), 14)


class PoolTests(_Reservoir, unittest.TestCase):
    NAME, TOP, BLOCK = "儒齋蓄水池", art.POOL_TOP+18, art._Pool
    CORNERS, FRONT = art.POOL, (14, 6)
    PIECES = 15

    def test_the_pool_is_open_and_full_of_green_water(self):
        water = self.find(*art.POND)
        self.assertGreater(water.count(), self.footprint.count()*.45)


if __name__ == "__main__":
    unittest.main()
