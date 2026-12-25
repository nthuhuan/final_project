"""Keep 莊敬樓 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest import solar_art as solar
from nthu_quest.buildings import zhuangjing_art as art


def light(color):
    return sum(color[:3])/3


class ZhuangjingArtTests(BlockChecks, unittest.TestCase):
    NAME = "莊敬樓"
    TOP = art.SOLAR_RIDGE+12
    MAKE = staticmethod(art.zhuangjing_props)
    BLOCK = art._Dormitory
    CORNERS = art.OUTLINE
    FRONT = 2, 3

    def test_nine_columns_of_windows_rise_through_five_floors(self):
        width = 145
        wall = art._east_wall(width, Random(2))
        frame = pygame.Color(art.WINDOW_FRAME)
        w, h = art.WINDOW
        bays = art._bays(width)
        self.assertEqual((len(bays), art.FLOORS), (9, 5))
        self.assertLessEqual(bays[-1]+w, width)
        for floor in range(art.FLOORS):
            y = art._window_row(floor)
            row = [wall.get_at((x, y)) == frame for x in range(width)]
            starts = [x for x in range(width) if row[x] and (x == 0 or not row[x-1])]
            top = floor == art.FLOORS-1
            self.assertEqual(starts, sorted(bays+[bays[art.SPLIT]+4]*top), floor)
            self.assertGreaterEqual(y, art.PARAPET)

    def test_white_piers_stand_out_from_the_grey_recesses(self):
        wall = art._east_wall(145, Random(2))
        w = art.WINDOW[0]
        rows = range(art.PARAPET+2, art.ROOF-2)
        mean = lambda x: sum(light(wall.get_at((x, y))) for y in rows)/len(rows)
        bays = art._bays(145)
        for k, (left, right) in enumerate(zip(bays, bays[1:])):
            if k not in art.VENTED:
                self.assertGreater(mean((left+w+right)//2), mean(left+w)+25, k)

    def test_every_other_pier_carries_a_pair_of_vents_on_each_floor(self):
        wall = art._east_wall(145, Random(2))
        bays, w, vent = art._bays(145), art.WINDOW[0], pygame.Color(art.VENT)
        for k, (left, right) in enumerate(zip(bays, bays[1:])):
            found = sum(wall.get_at((x, y)) == vent for x in range(left+w+1, right-1) for y in range(art.ROOF))
            self.assertEqual(found, 2*art.FLOORS if k in art.VENTED else 0, k)

    def test_the_north_end_is_blank_and_white(self):
        wall = art._north_wall(40, Random(2))
        body = [light(wall.get_at((x, y))) for x in range(36) for y in range(1, art.ROOF-1)]
        self.assertGreater(min(body), 185)
        self.assertGreater(sum(body)/len(body), 215)

    def test_solar_panels_cover_both_slopes_of_the_roof(self):
        near, ridge, back = art.SOLAR_D
        navy = self.find(solar.SOLAR_EAST, solar.SOLAR_WEST, solar.SOLAR_ROW, solar.SOLAR_GLINT, solar.SOLAR_GRID, spread=10)
        low, high = art.SOLAR_EAVE, art.SOLAR_RIDGE
        for a, za, b, zb in ((near, low, ridge, high), (ridge, high, back, low)):
            area = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
            corners = (10, a, za), (210, a, za), (210, b, zb), (10, b, zb)
            pygame.draw.polygon(area, "white", [self.at(*p) for p in corners])
            whole = pygame.mask.from_surface(area).count()
            self.assertGreater(self.within(navy, *corners)/whole, .85)
        self.assertGreater(high, low)
        self.assertGreater(low, art.ROOF)

    def test_stair_heads_and_their_open_wells_show_behind_the_panels(self):
        z = art.TOWER_TOP
        self.assertGreater(z, art.ROOF)
        for x0, x1 in art.TOWERS:
            self.assertGreater(self.on_roof(art.TOWER_ROOF, x0+3, x1-3, 55, 59, z, spread=22), .6, x0)
        x0, x1 = art.FRAME
        self.assertGreater(self.on_roof(art.WELL, x0+2, x1-2, 53.5, 56, z), .5)

    def test_the_annexe_stays_low_under_a_white_roof(self):
        self.assertLess(art.ANNEX, art.STOREY)
        self.assertGreater(self.on_roof(art.METAL, -34, -12, 9, 20, art.ANNEX, spread=30), .8)


if __name__ == "__main__":
    unittest.main()
