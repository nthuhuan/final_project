"""Keep 創新育成中心（舊） recognisable and on its traced footprint."""
from random import Random
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import old_incubation_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt


def rgb(color):
    return tuple(pygame.Color(color))[:3]


class OldIncubationArtTests(BlockChecks, unittest.TestCase):
    NAME = "創新育成中心（舊）"
    TOP = art.WHITE_TOP+14
    MAKE = staticmethod(art.old_incubation_props)
    BLOCK = art._OldCentre
    CORNERS = art.OUTLINE
    FRONT = 3, 2

    def spot(self, x, y, z=0):
        return self.at(*self.block.plan((x, y)), z)

    def pixel(self, *place):
        return self.scene.get_at(self.spot(*place))[:3]

    def share(self, colors, x0, y0, x1, y1, z, spread=2):
        """The share of a level rectangle that wears one of ``colors``."""
        plan = lambda x, y: (*self.block.plan((x, y)), z)
        found = self.within(self.find(*colors, spread=spread), plan(x0, y0), plan(x1, y0), plan(x1, y1), plan(x0, y1))
        return found/((x1-x0)*(y1-y0))

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_three_roofs_lie_where_the_orthophoto_shows_them(self):
        self.assertGreater(self.share([art.WHITE_ROOF], 5, 8, 48, 60, art.WHITE_TOP, 20), .75)
        self.assertGreater(self.share([art.DECK], 55, 34, 58, 64, art.STRIP_TOP, 30), .5)
        self.assertGreater(art.WHITE_TOP, art.EAVE+art.RISE-1)
        self.assertLess(art.STRIP_TOP, art.EAVE)

    def test_cream_and_peach_sheets_share_the_metal_roofs(self):
        z = art.EAVE+art.RISE//2
        self.assertGreater(self.share([art.PEACH], 78, 44, 118, 62, z, 16), .8)
        self.assertGreater(self.share([art.tone(art.CREAM, .9)], 180, 60, 200, 185, z, 16), .8)
        for sheets in (art.BACK_PEACH, art.FRONT_PEACH, art.SIDE_PEACH):
            for (_, end), (start, _) in zip(sheets, sheets[1:]):
                self.assertLess(end, start)
        # Both colors take turns down the slope that faces the court.
        kinds = [min((art.CREAM, art.PEACH), key=lambda c: sum(abs(a-b) for a, b in zip(rgb(c), self.pixel(157, y, z))))
                 for y in range(84, 190)]
        turns = sum(a != b for a, b in zip(kinds, kinds[1:]))
        self.assertGreaterEqual(turns, 14)

    def test_the_ridge_rises_over_the_eaves(self):
        cap = self.find(art.RIDGE_CAP)
        x, y = art.RIDGE
        column = [self.spot(x, y+k, art.EAVE+art.RISE) for k in range(10, 150)]
        self.assertGreater(sum(any(cap.get_at((u+i, v)) for i in (-1, 0, 1)) for u, v in column), 130)

    def test_tanks_stand_in_the_sunken_strip(self):
        for places, color in ((art.BIG_TANKS, art.TAN[0]), (art.SMALL_TANKS, art.STEEL[0])):
            found = self.find(color)
            for x, y in places:
                self.assertTrue(art.WHITE < x < art.STRIP)
                u, v = self.spot(x, y, art.STRIP_TOP)
                box = pygame.Mask((12, 14), fill=True)
                self.assertGreater(found.overlap_area(box, (u-6, v-11)), 6)

    def test_paler_panels_with_windows_stand_between_rose_piers(self):
        for bays in (3, 4):
            wall = art._bays(bays)(68, Random(3))
            row = art.EAVE-2*art.STOREY-7
            dark = [wall.get_at((x, row))[:3] == rgb(art.FRAME) for x in range(68)]
            self.assertGreaterEqual(sum(b and not a for a, b in zip([False]+dark, dark))//2, bays)
            for bay in range(1, bays):
                self.assertIn(wall.get_at((round(68*bay/bays), 8))[:3], [rgb(c) for c in art.ROSE])
            ledge = [wall.get_at((x, art.EAVE-art.LEDGE))[:3] for x in range(68)]
            self.assertEqual(set(ledge), {rgb(art.LEDGE_LIGHT)})

    def test_the_white_end_has_screens_and_barred_windows(self):
        wall = art._plaster_front(37, Random(3))
        count = lambda color: pygame.mask.from_threshold(wall, pygame.Color(color), (1, 1, 1, 255)).count()
        self.assertGreater(count(art.BARS), 90)
        self.assertGreater(count(art.SCREEN), 100)

    def test_the_canopy_shows_beside_the_long_wall(self):
        far, near = art.CANOPY
        box = pygame.Rect(0, 0, 12, near-far+art.HOOD+6)
        box.topleft = self.spot(*self.block.side(far, 0), art.HOOD+4)
        found = pygame.Mask(self.scene.get_size())
        found.draw(self.find(art.CONCRETE_TOP, art.POST, art.CONCRETE), (0, 0))
        self.assertGreater(found.overlap_area(pygame.Mask(box.size, fill=True), box.topleft), 70)
        self.assertLessEqual(art.REACH, Player.RADIUS*ART_SCALE)

    def test_a_walker_in_the_court_stays_in_front_of_both_walls(self):
        walker = PlayerArt().image
        body = pygame.mask.from_surface(walker)
        clear = Player.RADIUS*ART_SCALE+2
        a, b = (pygame.Vector2(art.OUTLINE[i]) for i in (5, 4))
        spots = [a.lerp(b, t)+(0, clear) for t in (.1, .3, .5, .7)]
        spots += [(art.OUTLINE[4][0]-clear-4, y) for y in (100, 140, 180)]
        for place in spots:
            feet = pygame.Vector2(place)+self.origin
            rect = walker.get_rect(midbottom=(round(feet.x), round(feet.y)))
            for prop in self.props:
                if prop.depth > feet.y/ART_SCALE:
                    self.assertFalse(body.overlap(pygame.mask.from_surface(prop.image),
                                                  (prop.rect.x-rect.x, prop.rect.y-rect.y)), (place, prop.rect))


if __name__ == "__main__":
    unittest.main()
