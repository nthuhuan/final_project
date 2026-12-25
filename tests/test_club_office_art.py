"""Keep 社團辦公室 recognisable and on its two traced outlines."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import club_office_art as art
from nthu_quest.block_art import AC_FAN
from nthu_quest.building_art import _rings


def light(color):
    return sum(color[:3])/3


def colours(wall, row):
    return [tuple(wall.get_at((x, row)))[:3] for x in range(wall.get_width())]


class ClubOfficeArtTests(BlockChecks, unittest.TestCase):
    NAME = "社團辦公室"
    TOP = art.BLOCK_TOP+16
    MAKE = staticmethod(art.club_office_props)
    BLOCK = art._ClubOffice
    CORNERS = art.HOUSE_OUTLINE
    FRONT = 5, 6

    def test_both_parts_must_keep_their_outlines(self):
        rings = _rings(self.shape)
        self.assertEqual(len(rings), 2)
        for changed in (rings[:1], rings[1:], [rings[0], [p+(4, 0) for p in rings[1]]]):
            self.assertEqual(art.club_office_props(self.shape, changed, self.footprint), [])

    def test_the_block_stands_over_the_terrace_and_the_canopies(self):
        self.assertGreater(art.BLOCK_TOP, art.HEAD_TOP)
        self.assertGreater(art.HEAD_TOP, art.TOP)
        self.assertGreater(art.TOP, art.SLAB)
        self.assertGreater(art.SLAB, art.CANOPY)
        for color, box, z in ((art.BLOCK_ROOF, (-24, 14, 190, 245), art.BLOCK_TOP),
                              (art.ROOF, (18, 38, 30, 95), art.TOP), (art.DECK, (3, 9, 20, 44), art.CANOPY),
                              (art.DECK, (50, 60, 40, 85), art.SLAB), (art.CONCRETE, (57, 78, 112, 122), art.HEAD_TOP)):
            self.assertGreater(self.on_roof(color, *box, z, spread=14), .6, (box, z))

    def test_the_white_door_stands_between_green_planters(self):
        x0, x1 = art.STEM[0]-2, art.CORNER
        doors = self.find(art.FRAME)
        middle = (x0+x1)/2
        area = lambda a, b: ((a, art.UNDER, 0), (b, art.UNDER, 0), (b, art.UNDER, 13), (a, art.UNDER, 13))
        self.assertGreater(self.within(doors, *area(middle-4, middle+5)), 35)
        leaves = self.find(*art.LEAVES)
        for a, b in ((x0, middle-3), (middle+3, x1)):
            self.assertGreater(self.within(leaves, *area(a, b)), 12)

    def test_a_canopy_stays_open_below_its_edge(self):
        for texture, height, edge in ((art._canopy_edge, art.CANOPY, art.EDGE), (art._lobby_front, art.SLAB, art.EDGE)):
            wall = texture(38, Random(1))
            self.assertTrue(all(wall.get_at((4, y)).a for y in range(edge)))
            self.assertEqual(wall.get_at((4, height//2)).a, 0)

    def test_the_lobby_is_green_glass_behind_white_columns(self):
        glass = art._curtain_wall(38, Random(4))
        panes = [c for y in (10, 12, 14) for c in colours(glass, y) if light(c) < 110]
        self.assertGreater(len(panes), 60)
        self.assertTrue(all(g > r for r, g, b in panes))
        front = art._lobby_front(38, Random(4))
        columns = [x for x in range(38) if front.get_at((x, 10)) == pygame.Color(art.WHITE[2])]
        self.assertEqual(len(columns), 3)

    def test_brick_turns_the_corner_into_a_white_wall(self):
        brick, white = art._stem_front(33, Random(2)), art._white_side(9, Random(2))
        r, g, b, _ = brick.get_at((28, 20))
        self.assertGreater(r, b+40)
        r, g, b, _ = white.get_at((5, 20))
        self.assertLess(abs(r-b), 15)
        self.assertGreater(light((r, g, b)), 200)

    def test_clerestory_windows_run_above_the_crossbars_canopy(self):
        wall = art._bar_front(36, Random(2))
        row = [c == tuple(pygame.Color(art.CLERESTORY))[:3] for c in colours(wall, art.TOP-art.CANOPY-3)]
        self.assertEqual(sum(b and not a for a, b in zip([False]+row, row)), 3)

    def test_white_railings_and_a_spiral_stair_make_the_roof_a_terrace(self):
        z, rails = art.TOP, self.find(art.RAILING)
        s0, s1, front = art.STEM
        self.assertGreater(self.within(rails, (s0, front, z+2), (s1, front, z+2), (s1, front, z+7), (s0, front, z+7)), 20)
        x, d, r = art.SPIRAL
        self.assertGreater(self.within(rails, (x-r-1, d-r, z+3), (x+r+1, d-r, z+3), (x+r+1, d+r, z+8), (x-r-1, d+r, z+8)), 25)

    def test_the_block_has_a_white_slab_over_framed_brick(self):
        wall = art._block_end(53, Random(3))
        middle = 26
        self.assertGreater(light(wall.get_at((middle, 2))), 170)
        self.assertLess(light(wall.get_at((middle, art.FASCIA))), 130)              # Shade below the eaves.
        for y in (art.FASCIA+8, art.BLOCK_TOP-6):
            r, _, b, _ = wall.get_at((middle, y))
            self.assertGreater(r, b+40, y)
            self.assertGreater(light(wall.get_at((5, y))), 195, y)                  # Its white column.
        self.assertGreater(light(wall.get_at((middle, art.FASCIA+16))), 195)        # The band between the floors.
        awnings = self.find(art.AWNING, art.AWNING_LIGHT, spread=24)
        self.assertGreater(awnings.count(), 20)

    def test_outdoor_units_and_the_passage_hood_are_there(self):
        self.assertGreaterEqual(self.find(AC_FAN).count(), 6)
        self.assertGreater(self.find(*art.HOOD).count(), 40)


if __name__ == "__main__":
    unittest.main()
