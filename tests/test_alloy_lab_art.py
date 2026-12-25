"""Keep 合金實驗室 recognisable and on its two traced outlines."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import alloy_lab_art as art


def colors(*names):
    return {tuple(pygame.Color(c)) for c in names}


class AlloyLabArtTests(BlockChecks, unittest.TestCase):
    NAME = "合金實驗室"
    TOP = art.BAY+14
    MAKE = staticmethod(art.alloy_lab_props)
    BLOCK = art._AlloyLab
    CORNERS = art.OUTLINE
    FRONT = 15, 16

    def front(self, names, x0, x1, z0, z1, d=art.FRONT):
        """Painted pixels of these colours on a wall parallel to the lane."""
        return self.within(self.find(*names), (x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1))

    def test_the_bay_rises_above_the_dark_asphalt_hall(self):
        self.assertLess(art.LOW, art.HALL)
        self.assertLess(art.CORNER_TOP, art.BAY)
        self.assertLess(art.HALL, art.BAY)
        for color, box, z in ((art.ASPHALT, (90, 205, 14, 90), art.HALL), (art.BAY_DECK, (28, 68, 8, 90), art.BAY)):
            self.assertGreater(self.on_roof(color, *box, z, spread=22), .75, color)
        self.assertGreater(self.on_roof(art.RIM, art.TALL-3, art.TALL-1, 6, 90, art.BAY, spread=6), .6)

    def test_sooty_sheet_hangs_over_an_open_ground_floor(self):
        wall = art._cladding(45, Random(3))
        soot = colors(*art.SOOT)
        low = sum(tuple(wall.get_at((x, y))) in soot for x in range(36) for y in range(12, 23))
        high = sum(tuple(wall.get_at((x, y))) in soot for x in range(36) for y in range(1, 12))
        self.assertGreater(low, 40)
        self.assertGreater(low, high*1.5)
        dark = self.front((art.VOID, art.VOID_LIGHT), 20, 60, 0, art.OPEN, art.UNDER)
        self.assertGreater(dark, 80)

    def test_the_porch_shelters_a_yellow_shutter(self):
        self.assertGreater(self.front((art.SHUTTER, art.SHUTTER_ROW), 131, 144, 0, 14), 45)
        self.assertGreater(self.on_roof(art.PALE, 130, 148, 1, 7, art.PORCH_TOP, spread=16), .6)
        for x in (4, 40, 100, 180, 205):
            self.assertEqual(self.front((art.SHUTTER, art.SHUTTER_ROW), x, x+8, 0, art.HALL), 0)

    def test_the_board_spells_five_characters(self):
        self.assertEqual(len(art.GLYPHS), 5)
        self.assertEqual(len(set(art.GLYPHS)), 5)
        ink = sum(row.count("#") for glyph in art.GLYPHS for row in glyph)
        x, y = self.at(94, 0)
        text = self.find(art.SIGN_TEXT, spread=1)
        board = pygame.Mask((art.BOARD, 34), fill=True)
        self.assertGreaterEqual(text.overlap_area(board, (x, y-34)), ink)

    def test_units_stand_on_the_parapet_ledge(self):
        fans = self.find(art.AC_FAN)
        for x in (91, 172, 179, 186, 193, 200):
            found = self.within(fans, (x-1, art.FRONT-3, art.HALL-2), (x+6, art.FRONT-3, art.HALL-2),
                                (x+6, art.FRONT-3, art.HALL+4), (x-1, art.FRONT-3, art.HALL+4))
            self.assertGreaterEqual(found, 2, x)

    def test_a_yard_wall_with_rusty_eaves_runs_below_the_west_windows(self):
        x0, x1 = art.FENCE
        self.assertGreater(self.front((art.EAVES, art.RUST), x0, x1-10, 3, art.WALL+1, 1), 40)
        self.assertGreater(self.front((art.GATE,), x1-10, x1, 0, art.WALL, 1), 25)
        self.assertGreater(self.front(art.GLASS, 167, 204, 10, 20), 40)


if __name__ == "__main__":
    unittest.main()
