"""Keep 李存敏館 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks  # First: it puts .deps on the path.

import pygame

from nthu_quest.buildings import green_energy_art as art


def rgb(color):
    return tuple(pygame.Color(color)[:3])


def runs(row):
    return sum(b and not a for a, b in zip([False]+row, row))


class GreenEnergyArtTests(BlockChecks, unittest.TestCase):
    NAME = "綠色低碳能源教學研究大樓（李存敏館）"
    TOP = art.HEIGHT+20
    MAKE = staticmethod(art.green_energy_props)
    BLOCK = art._Block
    CORNERS = art.OUTLINE
    FRONT = 4, 3

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_openings_dance_over_every_floor(self):
        """High, low and full-height holes alternate and never touch."""
        for openings, width in ((art.NORTH_OPENINGS, 131), (art.EAST_OPENINGS, 101)):
            self.assertEqual(len(openings), art.FLOORS)
            for row in openings:
                self.assertEqual({kind for _, kind in row}, {"B", "t", "b"})
                spans = [(round(s*width)-(3 if k == "B" else 2)-1, 8 if k == "B" else 5) for s, k in row]
                for (x, w), (following, _) in zip(spans, spans[1:]):
                    self.assertLessEqual(x+w, following, row)
            self.assertEqual(len(set(openings)), art.FLOORS)

    def test_the_block_stands_on_columns_over_an_open_passage(self):
        wall = art._east_front(101, Random(1))
        row = [wall.get_at((x, art.HEIGHT-3)).a > 0 for x in range(101)]
        self.assertEqual(runs(row), len(art.EAST_COLUMNS))
        self.assertLess(sum(row), 40)

    def test_the_hem_climbs_to_the_entrance_and_to_the_west(self):
        wall = art._east_front(101, Random(1))
        def lowest(x):
            return max(y for y in range(art.HEIGHT) if wall.get_at((x, y)).a)
        self.assertLess(lowest(6), lowest(22))
        self.assertEqual(lowest(33), art.HEIGHT-art.GROUND-1)
        self.assertGreater(art._hem(art.NORTH_HEM, 1), art._hem(art.NORTH_HEM, .5)+5)

    def test_an_orange_balcony_stands_out_from_the_east_side(self):
        d0, d1, z0, z1, out = art.BOX
        orange = self.find(art.ORANGE, art.ORANGE_LIGHT, art.ORANGE_SHADE)
        self.assertGreater(self.within(orange, (-out, d1, z0), (-out, d0, z0), (0, d0, z1), (-out, d1, z1)), 180)
        self.assertGreater(z1-z0, 1.5*art.STOREY)

    def test_the_passage_shows_the_orange_hall_and_boxed_windows(self):
        wall = art._passage_wall(98, Random(1))
        self.assertEqual(wall.get_at((1, 5))[:3], rgb(art.ORANGE))
        colors = {wall.get_at((x, y))[:3] for x in range(98) for y in range(wall.get_height())}
        for _, color in art.BOX_COLORS:
            self.assertIn(rgb(color), colors)
        self.assertEqual(len({color for _, color in art.BOX_COLORS}), 3)

    def test_vent_windows_line_up_on_the_upper_floors(self):
        wall = art._east_front(101, Random(1))
        x = round(art.VENTS*101)-2
        column = [wall.get_at((x+3, y))[:3] == rgb(art.VENT[1]) for y in range(art.HEIGHT)]
        self.assertEqual(runs(column), art.FLOORS-1)

    def test_red_valves_and_a_railing_on_the_north_side(self):
        self.assertGreater(self.find(art.VALVE, spread=16).count(), 4)
        x0, x1 = art.PASSAGE*self.block.width, self.block.width-6
        rail = self.within(self.find(art.RAIL, art.PANEL), (x0, -4, 0), (x1, -4, 0), (x1, -4, 7), (x0, -4, 7))
        self.assertGreater(rail, 250)

    def test_a_ribbed_skylight_sits_on_the_dark_roof(self):
        x0, x1, d0, d1 = art.SKYLIGHT
        top = art.HEIGHT+art.LANTERN
        share = sum(self.on_roof(color, x0, x1, d0, d1, top) for color in (*art.SKY, art.SKY_RIB))
        self.assertGreater(share, .8)
        self.assertGreater(self.on_roof(art.ROOF, 60, 120, 6, 40, art.HEIGHT, spread=16), .5)

    def test_the_wing_shows_its_terrace_behind_the_block(self):
        self.assertGreater(self.find(art.TERRACE, *art.TERRACE_FLECKS).count(), 150)


if __name__ == "__main__":
    unittest.main()
