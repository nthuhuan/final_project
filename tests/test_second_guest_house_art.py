"""Keep 第二招待所 recognisable and on its traced footprint."""
import unittest

from block_checks import BlockChecks

from nthu_quest.buildings import second_guest_house_art as art


class SecondGuestHouseArtTests(BlockChecks, unittest.TestCase):
    NAME = "第二招待所"
    TOP = art.LEG_TOP+art._GuestHouse.ROOM
    MAKE = staticmethod(art.second_guest_house_props)
    BLOCK = art._GuestHouse
    CORNERS, FRONT = art.OUTLINE, (2, 3)

    def test_the_white_leg_rises_between_low_dining_rooms(self):
        self.assertGreater(self.on_roof(art.WHITE, 44, 84, 4, 44, art.LEG_TOP), .5)
        self.assertGreater(self.on_roof(art.PALE, 4, 36, 4, 20, art.WING), .5)

    def test_red_awnings_hang_over_the_dining_rooms(self):
        red = self.find(art.AWNING, art.AWNING_RIB, art.AWNING_LIT)
        self.assertGreater(red.count(), 80)
        low = (-6, -6, art.WING+1), (self.block.width+4, -6, art.WING+1), (self.block.width+4, 60, 0), (-6, 60, 0)
        self.assertGreater(self.within(red, *low), red.count()*.9)

    def test_every_bedroom_floor_has_a_balcony_on_the_leg(self):
        tray = self.find(art.BALCONY, art.BALCONY_LIT)
        for floor in range(1, art.FLOORS):
            z = art.LEG_TOP-3-(art.FLOORS-1-floor)*art.STOREY
            face = (52, -8.3, z), (76, -8.3, z), (76, -8.3, z-art.STOREY), (52, -8.3, z-art.STOREY)
            self.assertGreater(self.within(tray, *face), 15, floor)


if __name__ == "__main__":
    unittest.main()
