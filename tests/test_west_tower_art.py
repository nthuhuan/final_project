"""Keep the three towers of the west yard on their traced footprints."""
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import west_tower_art as art


class _Tower(BlockChecks):
    MAKE = staticmethod(art.west_tower_props)
    PIECES = 100

    def wall(self, left, right, top):
        """The corners of the elevation between two outline corners."""
        a, b = (self.block.plan(self.CORNERS[i]) for i in (left, right))
        return (*a, top), (*b, top), (*b, 0), (*a, 0)

    def share(self, mask, corners):
        return self.within(mask, *corners)/self.within(pygame.Mask(self.scene.get_size(), fill=True), *corners)


class Tower17Tests(_Tower, unittest.TestCase):
    NAME, BLOCK, TOP = "西院宿舍17-20", art._Tower17, art.TOP_17+art._Tower17.ROOM
    CORNERS, FRONT = art.TOWER_17, (16, 17)

    def test_a_white_frame_of_balconies_faces_the_turning_circle(self):
        fresh = tuple(tuple(round(c*art._Tower17.STEEP) for c in pygame.Color(color)[:3]) for color in art.FRESH)
        self.assertGreater(self.share(self.find(*fresh, spread=3), self.wall(12, 13, art.TOP_17)), .15)

    def test_glazing_lights_the_hall_from_the_roof(self):
        middle = self.block.width/2
        self.assertGreater(self.on_roof(art.GLAZING, middle-16, middle+14, 45, 60, art.TOP_17+5), .5)

    def test_both_balcony_stacks_have_eight_floors(self):
        dark = self.find(art.VOID, spread=16)
        for left, right in ((18, 19), (22, 23)):
            a, b = (pygame.Vector2(self.CORNERS[i]) for i in (left, right))
            x, y = (a+b)/2
            place = self.block.plan((x, y))
            column = [dark.get_at(self.at(*place, z)) for z in range(1, art.TOP_17)]
            floors = sum(1 for low, high in zip([0, *column], column) if high and not low)
            self.assertGreaterEqual(floors, 8)


class Tower59Tests(_Tower, unittest.TestCase):
    NAME, BLOCK, TOP = "西院宿舍59-62", art._Tower59, art.TOP_59+art._Tower59.ROOM
    CORNERS, FRONT = art.TOWER_59, (16, 15)

    def test_garages_with_shutters_open_on_the_road(self):
        shutter = self.find(art.SHUTTER, art.SHUTTER_SLAT)
        for left, right in ((16, 15), (14, 13)):
            self.assertGreater(self.within(shutter, *self.wall(left, right, art.STOREY+2)), 40)

    def test_the_lift_shaft_stands_dark_on_the_roof(self):
        self.assertGreater(self.find(art.SHAFT).count(), 400)


class Tower63Tests(_Tower, unittest.TestCase):
    NAME, BLOCK, TOP = "西院宿舍63-66", art._Tower63, art.TOP_63+art._Tower63.ROOM
    CORNERS, FRONT = art.TOWER_63, (5, 6)

    def test_grey_panels_stand_beside_the_windows(self):
        panel = self.find(art.PANEL)
        for left, right in ((5, 6), (17, 18)):
            self.assertGreater(self.share(panel, self.wall(left, right, art.TOP_63)), .1)

    def test_the_curved_carport_is_low_and_open(self):
        x, y = 262, 30
        self.assertGreater(self.scene.get_at(self.at(*self.block.plan((x, y)), art.CARPORT)).a, 0)
        self.assertEqual(self.scene.get_at(self.at(*self.block.plan((x, 13)), art.CARPORT+6)).a, 0)
        low = self.wall(29, 30, art.CARPORT)
        self.assertGreater(self.share(self.find(art.VOID), low), .2)


if __name__ == "__main__":
    unittest.main()
