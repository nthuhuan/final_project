"""Keep 自強樓 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import ziqiang_art as art

GLASS = {tuple(pygame.Color(c)) for c in (*art.GLASS, art.GLINT, art.CURTAIN)}


def glass(wall, x, rows):
    return [y for y in rows if tuple(wall.get_at((x, y))) in GLASS]


class ZiqiangArtTests(BlockChecks, unittest.TestCase):
    NAME = "自強樓"
    TOP = art.TALL_TOP+6
    MAKE = staticmethod(art.ziqiang_props)
    BLOCK = art._Residence
    CORNERS = art.OUTLINE
    FRONT = 16, 15

    def test_the_middle_block_stands_above_its_neighbours(self):
        self.assertLess(art.FIN_TOP, art.ROOF)
        self.assertLess(art.ROOF, art.BAY_TOP)
        self.assertLess(art.BAY_TOP, art.TALL_TOP)
        self.assertLess(art.STAIR_TOP, art.TALL_TOP)

    def test_only_the_west_wing_and_stairs_keep_dark_roofs(self):
        for color, box, z in ((art.WHITE, (6, 24, 6, 22), art.ROOF), (art.WHITE, (40, 72, 46, 60), art.ROOF),
                              (art.WHITE, (97, 122, 52, 78), art.TALL_TOP), (art.DARK, (152, 188, 45, 70), art.ROOF),
                              (art.STAIR_DECK, (129, 134, 30, 40), art.STAIR_TOP)):
            self.assertGreater(self.on_roof(color, *box, z, spread=26), .6, (color, box))

    def test_window_bands_run_from_corner_to_corner(self):
        wall = art._folds(art.ROOF)(24, Random(2))
        for storey in range(3):
            top = art._row(art.ROOF, storey)
            columns = sum(bool(glass(wall, x, range(top, top+6))) for x in range(24))
            self.assertGreaterEqual(columns, 17, storey)

    def test_stair_windows_climb_towards_the_west(self):
        wall = art._stair_wall(22, Random(2))
        for storey in (1, 2):
            top = art._row(art.STAIR_TOP, storey)
            rows = range(top, top+art.STOREY)
            first = [min(glass(wall, x, rows)) for x in (1, 5, 9, 18)]
            self.assertEqual(first, sorted(first, reverse=True), storey)
            self.assertGreater(first[0]-first[-1], art.STOREY//2)

    def test_the_passage_is_open_below_the_windows(self):
        wall = art._passage(art.ROOF)(12, Random(2))
        void = pygame.Color(art.VOID)
        self.assertGreater(sum(wall.get_at((x, art.ROOF-6)) == void for x in range(12)), 8)
        self.assertGreater(self.within(self.find(art.VOID), (66, 38, 1), (81, 38, 1), (81, 38, 11), (66, 38, 11)), 40)

    def test_the_fins_flare_over_the_open_garage(self):
        wall = art._fins(16, Random(2))
        slot = pygame.Color(art.CEMENT_SHADE)
        dark = lambda y: sum(wall.get_at((x, y)) == slot for x in range(16))
        floor = art.FIN_TOP-art.STOREY+1
        self.assertGreater(dark(3), dark(floor-2))
        void = pygame.Color(art.VOID)
        self.assertGreater(sum(wall.get_at((x, floor+3)) == void for x in range(16)), 10)

    def test_the_scooter_shed_leans_on_the_east_end(self):
        roof = self.find(art.SHED_ROOF)
        depth, d = art.SHED_DEPTH, art.FIN_LINE[1]
        self.assertGreater(self.within(roof, (-depth, 0, art.SHED-2), (0, 0, art.SHED), (0, d, art.SHED), (-depth, d, art.SHED-2)), 80)
        self.assertEqual(self.within(roof, (4, 0, 0), (28, 0, 0), (28, 0, art.ROOF), (4, 0, art.ROOF)), 0)


if __name__ == "__main__":
    unittest.main()
