"""Keep 室內網球場 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import indoor_tennis_art as art


def is_red(color):
    return color.r > color.g+60 and color.r > color.b+60


class IndoorTennisArtTests(BlockChecks, unittest.TestCase):
    NAME = "室內網球場"
    TOP = art.CROWN+12
    MAKE = staticmethod(art.indoor_tennis_props)
    BLOCK = art._Hall
    CORNERS = art.OUTLINE
    FRONT = 1, 2

    def lit(self, color, x0, x1, d0, d1):
        """The share of a bent roof rectangle in a colour, whatever its light."""
        ratio = [c/color[1] for c in color[:3]]
        hits = total = 0
        for x in range(x0, x1, 3):
            for d in range(d0, d1, 3):
                found = self.scene.get_at(self.at(x, d, round(art.rise(x))))
                hits += all(abs(c/found[1]-r) < .05 for c, r in zip(found[:3], ratio))
                total += 1
        return hits/total

    def test_one_arch_spans_the_whole_gable(self):
        self.assertAlmostEqual(art.rise(0), art.EAVE)
        self.assertAlmostEqual(art.rise(art.WIDTH), art.EAVE)
        self.assertAlmostEqual(art.rise(art.WIDTH/2), art.CROWN)
        for x, (first, last) in self.block.columns.items():
            rows = [self.block.lifted(x, y) for y in range(first, last+2)]
            self.assertEqual(rows, sorted(rows), x)    # No part of the vault hides another.

    def test_the_vault_is_mint_with_three_tan_patches(self):
        tan, mint = pygame.Color(art.TAN), pygame.Color(art.MINT)
        for x0, x1, d0, d1 in art.PATCHES:
            self.assertGreater(self.lit(tan, x0+3, x1-5, d0+3, d1-2), .85, (x0, d0))
        for box in ((8, 54, 8, 150), (120, 184, 8, 76), (120, 154, 90, 160)):
            self.assertGreater(self.lit(mint, *box), .85, box)

    def test_roller_shutters_stand_between_pairs_of_ladders(self):
        wall = art._gable(148, Random(2))
        shutters, ladders = art._layout(148)
        self.assertEqual((len(shutters), len(ladders)), (4, 10))
        steel = [pygame.Color(c) for c in art.STEEL]
        row = wall.get_height()-(art.SILL+art.HEAD)//2
        for x in shutters:
            self.assertTrue(all(wall.get_at((x+k, row)) in steel for k in range(art.SHUTTER)))
            self.assertEqual(wall.get_at((x, wall.get_height()-art.SILL-1)), pygame.Color(art.VOID))
        for x in ladders:
            cells = [wall.get_at((x, y)) for y in range(wall.get_height()-art.HEAD+1, wall.get_height()-28)]
            self.assertIn(pygame.Color(art.RECESS), cells)
            self.assertIn(pygame.Color(art.TRIM), cells)

    def test_the_gable_stands_on_brick_under_a_ribbon_of_glass(self):
        wall = art._gable(148, Random(2))
        door = range(round(art.DOOR[0]*148)-1, round(art.DOOR[1]*148)+1)
        for x in range(148):
            if x not in door:
                color = wall.get_at((x, wall.get_height()-3))
                self.assertLess(max(color[:3])-min(color[:3]), 16, x)
        glass = [pygame.Color(c) for c in art.GLASS]
        row = wall.get_height()-art.RIBBON[0]-2
        panes = sum(wall.get_at((x, row)) in glass for x in range(9, 112))
        self.assertGreater(panes, 60)

    def test_a_red_apron_leads_to_the_entrance(self):
        red = pygame.Mask(self.scene.get_size())
        for color in (art.APRON, *art.APRON_FLECKS):
            red.draw(self.find(color), (0, 0))
        x0, x1 = (share*art.WIDTH for share in art.DOOR)
        self.assertGreater(self.within(red, (x0, -8, 0), (x1, -8, 0), (x1, 0, 0), (x0, 0, 0)), 50)
        self.assertEqual(self.within(red, (0, -9, 0), (x0-8, -9, 0), (x0-8, 0, 0), (0, 0, 0)), 0)

    def test_the_signboard_and_the_fire_main_stand_by_the_corner(self):
        board = self.find(art.BOARD)
        self.assertGreater(self.within(board, (163, -7, 1), (189, -7, 1), (189, -7, 12), (163, -7, 12)), 60)
        fire = self.find(art.FIRE, art.FIRE_SHADE)
        x = art.WIDTH+3
        self.assertGreater(self.within(fire, (x, 30, 0), (x, 130, 0), (x, 130, 6), (x, 30, 6)), 90)


if __name__ == "__main__":
    unittest.main()
