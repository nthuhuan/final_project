"""Keep 科儀中心 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks

from nthu_quest.buildings import instrument_center_art as art
from nthu_quest.block_art import AC_FAN


class InstrumentCenterArtTests(BlockChecks, unittest.TestCase):
    NAME = "科儀中心"
    TOP = art.PENTHOUSE+30
    MAKE = staticmethod(art.instrument_center_props)
    BLOCK = art._Center
    CORNERS = art.OUTLINE
    FRONT = 3, 2

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_each_roof_stands_at_its_own_height(self):
        self.assertGreater(art.PENTHOUSE, art.MAIN)
        self.assertGreater(art.MAIN, art.GARDEN)
        self.assertGreater(art.GARDEN, art.TERRACE)
        for color, box, z in ((art.ROOF, (56, 88, 30, 150), art.MAIN), (art.TILE, (8, 41, 88, 114), art.PENTHOUSE),
                              (art.GRASS, (128, 154, 40, 130), art.GARDEN), (art.PINK, (196, 228, 46, 150), art.TERRACE)):
            self.assertGreater(self.on_roof(color, *box, z, spread=16), .5, (color, z))

    def test_trees_and_a_path_fill_the_roof_garden(self):
        self.assertGreaterEqual(len(art.TREES), 10)
        self.assertTrue(all(art.TALL < x < art.STRIP for x, _, _ in art.TREES))
        self.assertEqual(list(art.TREES), sorted(art.TREES, key=lambda tree: tree[1]))      # Nearest first.
        self.assertGreater(self.on_roof(art.PATH, 159, 168, 20, 150, art.GARDEN, spread=12), .6)

    def test_the_garden_front_has_three_groups_of_windows(self):
        wall = art._garden_front(96, Random(1))
        row = [wall.get_at((x, 8))[:3] for x in range(96)]
        frame = tuple(int(art.FRAME_GREY[k:k+2], 16) for k in (1, 3, 5))
        hits = [color == frame for color in row]
        self.assertEqual(sum(b and not a for a, b in zip([False]+hits, hits)), 3)

    def test_the_entrance_is_set_back_under_large_windows(self):
        wall = art._tall_front(91, Random(1))
        left, right, _ = art.ENTRANCE
        middle = round((left+right)/2*91/art.TALL)
        hole = [y for y in range(art.MAIN) if wall.get_at((middle, y)).a == 0]
        self.assertEqual((hole[0], hole[-1]+1), (art.MAIN-art.DOOR_TOP, art.MAIN))
        self.assertTrue(all(wall.get_at((x, art.MAIN-3)).a for x in (4, 40, 89)))

    def test_the_portal_frames_the_garden_stairs(self):
        (x0, x1, _), z = art.PORTAL, art.FRAME
        coping = self.find(art.COPING)
        self.assertGreater(self.within(coping, (x0, 0, z), (x1, 0, z), (x1, 5, z), (x0, 5, z)), 50)
        steps = self.find(art.STEP, art.STEP_LIGHT)
        self.assertGreater(self.within(steps, (x0, 0, 0), (x1, 0, 0), (x1, 0, z-6), (x0, 0, z-6)), 200)

    def test_coolers_fill_the_well_and_steel_rails_the_garden(self):
        x0, x1, d0, d1 = art.RECESS
        z = art.WELL+5
        self.assertGreater(self.within(self.find(AC_FAN), (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z)), 60)
        steel = self.within(self.find(art.STEEL), (art.TALL, 0, 20), (art.STRIP, 0, 20), (art.STRIP, 0, 26), (art.TALL, 0, 26))
        self.assertGreater(steel, 60)


if __name__ == "__main__":
    unittest.main()
