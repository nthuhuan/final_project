"""Keep 廢水處理場 recognisable and on its traced footprint."""
from random import Random
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import wastewater_art as art


def rgb(color):
    return tuple(pygame.Color(color))[:3]


class WastewaterArtTests(BlockChecks, unittest.TestCase):
    NAME = "廢水處理場"
    TOP = art.TOP+20
    MAKE = staticmethod(art.wastewater_props)
    BLOCK = art._Plant
    CORNERS = art.OUTLINE
    FRONT = 3, 2

    def front(self):
        width = round(self.block.width)
        return art._front(width, Random(1)), lambda share: round(share*width)

    def band(self, shares, z0, z1, d=0):
        """A stretch of the front between two heights."""
        a, b = (share*self.block.width for share in shares)
        return (a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1)

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_the_roof_is_green_with_a_bare_yard_and_a_white_kerb(self):
        self.assertGreater(self.on_roof(art.GREEN, 34, 58, 24, 60, art.TOP, spread=16), .7)
        x0, x1, back = art.YARD
        self.assertGreater(self.on_roof(art.YARD_COLOR, 41, x1-2, back+3, 90, art.TOP, spread=16), .9)
        x, d, _ = art.KERB
        kerb = self.within(self.find(art.KERB_LIGHT), (x-3, 6, art.TOP), (x+4, 6, art.TOP), (x+4, d, art.TOP), (x-3, d, art.TOP))
        self.assertGreater(kerb, d)

    def test_white_tanks_and_dark_ventilators_stand_near_the_road(self):
        for spots, color in ((art.TANKS, art.TANK), (art.DRUMS, art.DRUM)):
            found = self.find(color)
            for x, d in spots:
                self.assertLess(x, 60)
                z = art.TOP+6
                self.assertGreater(self.within(found, (x-6, d-6, z), (x+6, d-6, z), (x+6, d+6, z), (x-6, d+6, z)), 25)

    def test_the_slab_oversails_the_front(self):
        front, end = art.EAVE
        self.assertGreater(front, end)
        fascia = self.within(self.find(art.FASCIA), (0, -front, art.TOP-art.SLAB), (124, -front, art.TOP-art.SLAB),
                             (124, -front, art.TOP), (0, -front, art.TOP))
        self.assertGreater(fascia, 124)

    def test_the_front_has_four_framed_windows_between_two_slots(self):
        wall, at = self.front()
        row = [wall.get_at((x, art.TOP-art.SILL-5))[:3] == rgb(art.FRAME) for x in range(wall.get_width())]
        for share in art.WINDOWS:
            self.assertTrue(row[at(share)-5] and row[at(share)+4])
            self.assertFalse(row[at(share)])
        for share in art.SLOTS:
            self.assertEqual(wall.get_at((at(share), art.TOP-33))[:3], rgb(art.GLASS))
            self.assertEqual(wall.get_at((at(share), art.TOP-23))[:3], rgb(art.FRAME))
        self.assertAlmostEqual(sum(art.WINDOWS)/4, sum(art.SLOTS)/2, delta=.02)

    def test_white_courses_cross_the_brick_plinth(self):
        wall, at = self.front()
        colors = [wall.get_at((at(.05), art.TOP-z))[:3] for z in range(art.PLINTH, 0, -1)]
        self.assertEqual(colors.count(rgb(art.COURSE)), 2)
        self.assertGreaterEqual(colors.count(rgb(art.BRICK[0])), 4)

    def test_the_porch_shows_doors_between_the_canopy_and_the_steps(self):
        doors = self.find(art.tone(art.GLASS_SHADE, .85), "#5d483d", spread=4)
        self.assertGreater(self.within(doors, *self.band(art.PORCH, art.FLOOR, art.LINTEL)), 85)
        steps = self.find(art.STEP, art.STEP_LIGHT)
        self.assertGreater(self.within(steps, *self.band(art.STEPS, -art.REACH-1, art.FLOOR)), 500)
        tips = self.find(art.HOOD_EDGE, art.HOOD_TIP)
        self.assertGreater(self.within(tips, *self.band(art.HOOD, art.CANOPY-3, art.CANOPY+2, -art.SHADE)), 60)

    def test_the_blue_board_names_the_plant(self):
        board = self.within(self.find(art.BOARD), (6, -8, 0), (32, -8, 0), (32, -8, 18), (6, -8, 18))
        self.assertGreater(board, 60)
        self.assertGreater(self.within(self.find("#f4f6fb"), (6, -8, 0), (32, -8, 0), (32, -8, 18), (6, -8, 18)), 25)

    def test_shutters_and_brick_line_the_road_side(self):
        shutter = self.find(art.tone(art.SHUTTER, .95), art.tone(art.SHUTTER_ROW, .95))
        brick = self.find(art.tone(art.BRICK[0], .95))
        side = lambda d0, d1, z: ((-2, d1, 0), (1, d0, 0), (1, d0, z), (-2, d1, z))
        for d0, d1 in art.SHUTTERS:
            self.assertGreater(self.within(shutter, *side(d0, d1, 17)), 10)
        self.assertGreater(self.within(brick, *side(*art.SIDE_PANEL, 18)), 10)


if __name__ == "__main__":
    unittest.main()
