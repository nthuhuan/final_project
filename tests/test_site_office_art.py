"""Keep the builders' offices white huts under pale green roofs."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import site_office_art as art


class _Office(BlockChecks):
    MAKE = staticmethod(art.site_office_props)
    PIECES = 30

    def test_white_panels_stand_under_green_gables(self):
        self.assertGreater(self.find(art.ROOF, spread=26).count(), self.footprint.count()*.4)
        self.assertGreater(self.find(art.PANEL, art.PANEL_LOW).count(), 60)
        self.assertGreater(self.find(art.RIDGE).count(), 20)


class ArtsOfficeTests(_Office, unittest.TestCase):
    NAME, TOP, BLOCK = "藝術學院工務所", art.TWO+art.RISE+8, art._Arts
    CORNERS, FRONT = art.ARTS, (2, 3)


class MuseumOfficeTests(_Office, unittest.TestCase):
    NAME, TOP, BLOCK, PART = "宏亮美術館工務所", art.TWO+art.RISE+8, art._Museum, 0
    CORNERS, FRONT = art.MUSEUM, (6, 7)


class MuseumStoreTests(_Office, unittest.TestCase):
    NAME, TOP, BLOCK, PART = "宏亮美術館工務所", art.ONE+art.RISE+8, art._Store, 1
    CORNERS, FRONT = art.STORE, (4, 5)


if __name__ == "__main__":
    unittest.main()
