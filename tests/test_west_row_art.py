"""Keep the two-storey rows of the west yard on their traced footprints."""
import unittest

from block_checks import BlockChecks

from nthu_quest.buildings import west_row_art as art


class _Row(BlockChecks):
    MAKE = staticmethod(art.west_row_props)
    TOP = art.TOP+art._Row.ROOM
    PIECES = 40


class _Brick(_Row):
    NAME = "西院宿舍1-16"

    def test_brick_and_stucco_take_turns_below_dark_eaves(self):
        x0, x1 = self.span
        front = (x0, 0, art.TOP), (x1, 0, art.TOP), (x1, 0, 0), (x0, 0, 0)
        area = (x1-x0)*art.TOP*.77                              # Screen pixels of the sheared wall.
        self.assertGreater(self.within(self.find(*art.BRICK), *front), area*.2)
        self.assertGreater(self.within(self.find(*art.STUCCO), *front), area*.1)
        self.assertGreater(self.find(art.EAVE).count(), 30)

    def test_the_roof_has_its_own_coating(self):
        self.assertGreater(self.on_roof(self.ROOF, 8, 60, 4, 26, art.TOP), .45)


class Row13Tests(_Brick, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 0, art._Row13, art.ROW_13, (2, 3)
    ROOF, span = art.PATCHY, (0, 98)


class Row9Tests(_Brick, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 1, art._Row9, art.ROW_9, (4, 5)
    ROOF, span = art.SLATE, (0, 100)

    def test_the_end_has_a_patch_of_olive_render(self):
        self.assertGreater(self.find(art.OLIVE, spread=22).count(), 25)


class Row5Tests(_Brick, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 2, art._Row5, art.ROW_5, (3, 4)
    ROOF, span = art.BLUE_GREY, (0, 110)


class Row1Tests(_Brick, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 3, art._Row1, art.ROW_1, (2, 3)
    ROOF, span = art.CREAM, (0, 62)


class _Cement(_Row):
    NAME = "西院宿舍26-32"

    def test_the_walls_are_bare_cement_with_fins(self):
        self.assertGreater(self.find(*art.CEMENT).count(), 500)
        self.assertGreater(self.find(art.CEMENT_FIN).count(), 60)
        self.assertEqual(self.find(*art.BRICK, spread=0).count(), 0)


class Row29Tests(_Cement, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 0, art._Row29, art.ROW_29, (4, 5)

    def test_a_lean_to_of_rusty_iron_runs_along_the_foot(self):
        self.assertGreater(self.find(art.IRON).count(), 60)
        self.assertGreater(self.find(art.RUST).count(), 20)


class Row25Tests(_Cement, unittest.TestCase):
    PART, BLOCK, CORNERS, FRONT = 1, art._Row25, art.ROW_25, (4, 5)


if __name__ == "__main__":
    unittest.main()
