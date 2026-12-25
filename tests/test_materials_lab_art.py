"""Keep 材料實驗室 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import materials_lab_art as art


class MaterialsLabArtTests(BlockChecks, unittest.TestCase):
    NAME = "材料實驗室"
    TOP = art.TOWER_TOP+12
    MAKE = staticmethod(art.materials_lab_props)
    BLOCK = art._Laboratory
    CORNERS = art.OUTLINE
    FRONT = 6, 7

    def test_stair_towers_stand_above_the_blocks(self):
        self.assertLess(art.SOUTH_TOP, art.ROOF)
        self.assertLess(art.ROOF, art.TOWER_TOP)
        for color, box, z in ((art.SLATE, (155, 172, 3, 16), art.TOWER_TOP), (art.SLATE, (158, 170, 110, 122), art.TOWER_TOP),
                              (art.DECK, (92, 104, 40, 90), art.ROOF), (art.TIN, (-28, -4, 38, 60), art.ANNEXE)):
            self.assertGreater(self.on_roof(color, *box, z, spread=14), .6, (color, box))

    def test_roofs_are_half_painted_white(self):
        for box, z in (((50, 80, 6, 50), art.SOUTH_TOP), ((160, 178, 30, 90), art.ROOF)):
            self.assertGreater(self.on_roof(art.PAINT, *box, z, spread=24), .7, box)
        self.assertLess(self.on_roof(art.PAINT, 28, 56, 74, 110, art.SOUTH_TOP, spread=24), .1)
        self.assertGreater(self.on_roof(art.BLUE, 60, 78, 100, 116, art.SOUTH_TOP, spread=14), .5)

    def test_the_road_front_has_five_windows_on_three_floors(self):
        wall = art._north_wall(64, Random(2))
        frame = pygame.Color(art.FRAME)
        for storey in range(3):
            row = art.ROOF-storey*art.STOREY-10             # The transom bar.
            runs = [x for x in range(60) if all(wall.get_at((x+k, row)) == frame for k in range(5))]
            self.assertEqual(runs, list(art.WINDOWS), storey)

    def test_coloured_hoods_shelter_units_on_the_road_front(self):
        for kind, count in (("green", 2), ("orange", 1), ("rust", 1)):
            wall = art._north_wall(64, Random(2))
            hood = pygame.mask.from_threshold(wall, pygame.Color(art.HOODS[kind][0]), (1, 1, 1, 255))
            self.assertEqual(len(hood.connected_components()), count, kind)

    def test_stair_towers_are_blank_towards_the_road(self):
        wall = art._blank(art.TOWER_TOP)(17, Random(2))
        dark = [wall.get_at((x, y)) for x in range(17) for y in range(art.TOWER_TOP-2) if wall.get_at((x, y)).r < 120]
        self.assertEqual(dark, [])

    def test_the_entrance_shows_its_doorway_below_the_canopy(self):
        door = self.find(art.VOID)
        x0, x1 = art.TOWER+6, art.TOWER+18
        near = self.block.corners[6].y
        self.assertGreater(self.within(door, (x0, near, 0), (x1, near, 0), (x1, near, art.CANOPY), (x0, near, art.CANOPY)), 8)

    def test_the_name_board_stands_by_the_entrance(self):
        x, y = self.at(*art.BOARD_AT)
        letters = sum(self.scene.get_at((x+dx, y-7)) == pygame.Color(art.LETTER) for dx in range(-6, 6))
        self.assertEqual(letters, 5)

    def test_the_south_block_is_blank_above_its_ground_floor(self):
        wall = art._south_side(53, Random(2))
        glass = {tuple(pygame.Color(c)) for c in art.GLASS}
        rows = {y for x in range(53) for y in range(art.SOUTH_TOP) if tuple(wall.get_at((x, y))) in glass}
        self.assertTrue(rows)
        self.assertGreater(min(rows), art.SOUTH_TOP//2)


if __name__ == "__main__":
    unittest.main()
