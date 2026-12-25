"""Keep 西院宿舍45-50 recognisable and on its traced footprint."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest import solar_art as solar
from nthu_quest.buildings import west_slab_art as art


class WestSlabArtTests(BlockChecks, unittest.TestCase):
    NAME = "西院宿舍45-50"
    TOP = art.TOP+art._Slab.ROOM
    MAKE = staticmethod(art.west_slab_props)
    BLOCK = art._Slab
    CORNERS, FRONT = art.OUTLINE, (38, 39)

    def test_solar_panels_cover_the_roof(self):
        navy = self.find(solar.SOLAR_EAST, solar.SOLAR_WEST, solar.SOLAR_ROW, solar.SOLAR_GLINT, solar.SOLAR_GRID,
                         spread=10)
        near, _, back = art.SOLAR_D
        x0, x1 = art.SOLAR_X
        roof = (x0, near, art.SOLAR_EAVE), (x1, near, art.SOLAR_EAVE), (x1, back, art.SOLAR_EAVE), (x0, back, art.SOLAR_EAVE)
        whole = self.within(pygame.Mask(self.scene.get_size(), fill=True), *roof)
        self.assertGreater(self.within(navy, *roof), whole*.8)

    def test_white_piers_part_the_six_homes(self):
        pier = self.find(*art.PIER)
        ends = [k*self.block.width/art.HOMES for k in range(art.HOMES)]
        for x in ends:
            wall = (x, 0, art.TOP-8), (x+6, 0, art.TOP-8), (x+6, 0, 8), (x, 0, 8)
            self.assertGreater(self.within(pier, *wall), 45, x)

    def test_awnings_and_grilles_stay_on_the_ground_floor(self):
        low = (0, 0, art.STOREY+4), (338, 0, art.STOREY+4), (338, 0, 0), (0, 0, 0)
        for colors in ((art.AWNING,), (art.GRILLE, art.WHITE_FRAME)):
            found = self.find(*colors)
            self.assertGreater(self.within(found, *low), 20)
        green = self.find(art.AWNING)
        self.assertGreater(self.within(green, *low), green.count()*.9)

    def test_stair_heads_show_behind_the_panels(self):
        for x0, x1 in art.TOWERS:
            self.assertGreater(self.on_roof(art.WELL, x0+4, x1-4, art.TOWER_D+1, art.TOWER_D+7, art.TOP), .5)


if __name__ == "__main__":
    unittest.main()
