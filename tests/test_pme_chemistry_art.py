"""Keep 動機化學實驗館 recognisable and on its traced footprint."""
from random import Random
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import pme_chemistry_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt


def light(color):
    return sum(color[:3])/3


class PmeChemistryArtTests(BlockChecks, unittest.TestCase):
    NAME = "動機化學實驗館"
    TOP = art.CREST+24
    MAKE = staticmethod(art.pme_chemistry_props)
    BLOCK = art._Lab
    CORNERS = art.OUTLINE
    FRONT = 8, 7          # The annex; the wall beside it has its own check below.

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_a_walker_stays_in_front_of_the_wall_beside_the_annex(self):
        walker = PlayerArt().image
        body, clear = pygame.mask.from_surface(walker), Player.RADIUS*ART_SCALE+2
        a, b = (pygame.Vector2(self.CORNERS[k]) for k in (10, 9))
        along = (b-a).normalize()
        for x in (4, 30, 55, 74, 100, a.distance_to(b)-clear):     # As close as the annex lets one stand.
            feet = a+along*x+along.rotate(90)*clear+self.origin
            rect = walker.get_rect(midbottom=(round(feet.x), round(feet.y)))
            for prop in self.props:
                if prop.depth > feet.y/ART_SCALE:
                    offset = prop.rect.x-rect.x, prop.rect.y-rect.y
                    self.assertFalse(body.overlap(pygame.mask.from_surface(prop.image), offset), (x, prop.rect))

    def test_three_gables_are_split_by_a_gap(self):
        for middle in art.GAPS:
            self.assertEqual(art.skyline(middle), art.HEIGHT)
            for side in (-1, 1):
                self.assertEqual(art.skyline(middle+side*(art.GAP+2)), art.CREST)
        for between in (78, 172):
            self.assertEqual(art.skyline(between), art.HEIGHT)
        for end in (0, art.WING):                    # The roof slopes down at both ends.
            self.assertLess(art.skyline(end), art.HEIGHT)

    def test_the_front_wall_is_cut_along_the_skyline(self):
        wall = art.front(Random(1))
        for x in (2, 12, 31, 53, 78, 102, 125, 147, 172, 197, 219, 238):
            top = art.CREST-art.skyline(x)
            self.assertEqual(wall.get_at((x, top)).a, 255, x)
            if top:
                self.assertEqual(wall.get_at((x, top-1)).a, 0, x)

    def test_every_gap_has_dark_windows_on_both_upper_floors(self):
        wall = art.front(Random(1))
        for middle in art.GAPS:
            for floor in (1, 2):
                rows = range(art.CREST-(floor+1)*art.STOREY, art.CREST-floor*art.STOREY)
                dark = sum(light(wall.get_at((x, y))) < 60 for x in range(middle-5, middle+6) for y in rows)
                self.assertGreater(dark, 8, (middle, floor))

    def test_rusty_doors_and_the_latticed_gate_face_the_viewer(self):
        rust = self.find(art.RUST, art.RUST_LIGHT, art.RUST_DARK)
        for x in (8, 54):
            self.assertGreater(self.within(rust, (x-6, 0, 0), (x+7, 0, 0), (x+7, 0, 10), (x-6, 0, 10)), 35)
        gate = self.find(art.GATE, art.GATE_LIGHT)
        self.assertGreater(self.within(gate, (155, -17, 0), (172, -17, 0), (172, -17, 11), (155, -17, 11)), 70)

    def test_the_name_board_stands_before_the_front(self):
        chalk = self.find(art.CHALK)
        self.assertGreaterEqual(self.within(chalk, (60, -7, 0), (87, -7, 0), (87, -7, 12), (60, -7, 12)), 20)

    def test_a_pale_roof_lies_behind_the_dark_one(self):
        self.assertGreater(self.on_roof(art.PALE, 95, 130, 105, 165, art.REAR, spread=22), .7)
        self.assertGreater(self.on_roof(art.DECK, 60, 90, 18, 40, art.HEIGHT, spread=22), .7)
        self.assertGreater(self.on_roof(art.WHITE, 134, 136, 120, 160, art.REAR), .7)

    def test_the_stair_tower_rises_above_both_wings(self):
        self.assertGreater(art.LANDING, art.HEIGHT)
        self.assertGreater(art.CORE, art.LANDING)
        self.assertGreater(self.on_roof(art.DECK, 134, 146, 62, 74, art.CORE, spread=22), .7)
        for name in ("core", "landing"):
            x = [self.block.plan(p)[0] for p in self.block.roofs[name].outline()]
            self.assertGreater(min(x), 110)
            self.assertLess(max(x), 162)


if __name__ == "__main__":
    unittest.main()
