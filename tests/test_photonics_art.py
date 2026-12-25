"""Keep 高能光電實驗室 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import photonics_art as art


def is_brick(color):
    return color.r > color.g+35 and color.r > color.b+35


class PhotonicsArtTests(BlockChecks, unittest.TestCase):
    NAME = "高能光電實驗室"
    TOP = art.STAIR_TOP+12
    MAKE = staticmethod(art.photonics_props)
    BLOCK = art._Laboratory
    CORNERS = art.OUTLINE
    FRONT = 11, 10

    def test_roof_structures_step_up_from_the_eave(self):
        self.assertLess(art.EAVE, art.ROOF)
        self.assertLess(art.ROOF, art.BLOCK_TOP)
        self.assertLess(art.BLOCK_TOP, art.TOWER_TOP)
        self.assertLess(art.TOWER_TOP, art.STAIR_TOP)
        for color, box, z in ((art.BLOCK_DECK, (100, 130, 14, 36), art.BLOCK_TOP), (art.DECK, (42, 56, 48, 72), art.TOWER_TOP),
                              (art.DECK, (48, 76, 14, 34), art.ROOF), (art.EAVE_DECK, (10, 124, 2, 5), art.EAVE)):
            self.assertGreater(self.on_roof(color, *box, z, spread=14), .6, (color, z))

    def test_two_balconies_carry_red_rails_along_the_east_side(self):
        red = self.find(art.RED, art.RED_LIGHT, art.RED_SHADE)
        for storey in (2, 3):
            z = storey*art.STOREY
            for x in range(4, 130, 18):
                self.assertGreater(self.within(red, (x, 0, z), (x+12, 0, z), (x+12, 0, z+art.RAIL), (x, 0, z+art.RAIL)), 20,
                                   (storey, x))
        for storey in (0, 1):
            z = storey*art.STOREY+3
            self.assertEqual(self.within(red, (4, 0, z), (130, 0, z), (130, 0, z+8), (4, 0, z+8)), 0)

    def test_every_bay_has_brick_or_a_door_below_and_glass_above(self):
        wall = art._east_wall(83, Random(2))
        glass = {tuple(pygame.Color(c)) for c in (*art.GLASS, art.GLINT, art.CURTAIN)}
        bays = list(art._bays(83))
        self.assertEqual(len(bays), art.BAYS)
        for k, x, w in bays:
            foot = [wall.get_at((u, art.EAVE-3)) for u in range(x+1, x+w)]
            shutter = sum(c in (pygame.Color(art.SHUTTER), pygame.Color(art.SHUTTER_ROW)) for c in foot)
            self.assertGreater(max(shutter, sum(map(is_brick, foot)))/len(foot), .6, k)
            for storey in (1, 2, 3):
                row = art.EAVE-storey*art.STOREY-4
                self.assertGreater(sum(tuple(wall.get_at((u, row))) in glass for u in range(x, x+w)), w*.4, (k, storey))

    def test_the_north_end_is_blank_concrete_over_brick(self):
        wall = art._north_wall(34, Random(2))
        self.assertGreater(sum(is_brick(wall.get_at((x, art.ROOF-4))) for x in range(34)), 15)
        self.assertFalse(any(is_brick(wall.get_at((x, y))) for x in range(34) for y in range(art.ROOF-art.STOREY)))

    def test_open_stairs_have_a_landing_and_a_rail_on_every_floor(self):
        stairs = art._stairs(art.STAIR_TOP, 17)(10, Random(1))
        void = pygame.Color(art.VOID)
        for storey in range(4):
            foot = art.STAIR_TOP-storey*art.STOREY
            rows = range(max(17, foot-art.STOREY), foot)
            self.assertGreater(sum(stairs.get_at((x, y)) == void for x in range(10) for y in rows), 25, storey)
            if storey:
                self.assertEqual(stairs.get_at((4, foot-6)), pygame.Color(art.IRON))
                self.assertEqual(stairs.get_at((4, foot-1)), pygame.Color(art.CONCRETE_LIGHT))
        self.assertFalse(any(stairs.get_at((x, y)) == void for x in range(10) for y in range(17)))

    def test_the_stair_house_is_open_to_the_sky(self):
        x0, x1, d0, d1 = art.WELL
        dark = self.find(art.UNDERSIDE, art.CONCRETE_SHADE)
        z = art.TOWER_TOP
        found = self.within(dark, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))
        self.assertGreater(found/((x1-x0)*(d1-d0)), .7)


if __name__ == "__main__":
    unittest.main()
