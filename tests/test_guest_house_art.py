"""Keep 清華會館 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import guest_house_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.player import Player


class GuestHouseArtTests(BlockChecks, unittest.TestCase):
    NAME = "清華會館"
    TOP = art.TOWER_TOP+art.RAIL+4
    MAKE = staticmethod(art.guest_house_props)
    BLOCK = art._GuestHouse
    CORNERS = art.OUTLINE
    FRONT = 2, 3

    def test_red_decks_step_up_to_the_white_lift_house(self):
        tops = art.WING_TOP, art.SHOULDER_TOP, art.TERRACE_TOP, art.BAY_TOP, art.TOWER_TOP
        self.assertEqual(sorted(set(tops)), list(tops))
        for color, box, z in ((art.DECK, (4, 14, 46, 62), art.WING_TOP), (art.DECK, (24, 34, 42, 60), art.SHOULDER_TOP),
                              (art.DECK, (5, 22, 10, 24), art.TERRACE_TOP), (art.GREEN, (118, 140, 10, 24), art.TERRACE_TOP),
                              (art.WHITE, (54, 92, 14, 30), art.TOWER_TOP)):
            self.assertGreater(self.on_roof(color, *box, z, spread=18), .6, (color, z))

    def test_glazed_corner_rooms_crown_open_balconies_on_both_bays(self):
        void, frame = pygame.Color(art.VOID), pygame.Color(art.FRAME)
        for draw, left, right in ((art._bay_front, 0, 13), (art._west_bay_front, 13, 23)):
            wall = draw(30, Random(3))
            for storey in range(1, 9):
                row = art._foot(art.BAY_TOP, storey)-9
                cells = [wall.get_at((x, y)) for x in range(left, right) for y in range(row, row+6)]
                self.assertEqual(cells.count(frame) > 20, storey >= 7, (draw.__name__, storey))
                self.assertEqual(cells.count(void) > 8, storey < 7, (draw.__name__, storey))

    def test_a_dark_slot_of_stair_windows_parts_the_bays(self):
        s0, s1 = art.SLOT
        mullions = self.find("#%02x%02x%02x" % tuple(round(c*.82) for c in pygame.Color(art.MULLION)[:3]), spread=4)
        for storey in range(2, 9):
            z = art.PLINTH+storey*art.STOREY
            d = art.SLOT_DEPTH
            corners = lambda a, b: ((a, d, z), (b, d, z), (b, d, z+9), (a, d, z+9))
            self.assertGreater(self.within(mullions, *corners(s0, s1)), 8, storey)
            self.assertEqual(self.within(mullions, *corners(20, 60)), 0, storey)

    def test_a_yellow_pipe_climbs_the_east_end(self):
        pipe = self.find(art.YELLOW)
        rows = pipe.get_bounding_rects()
        box = rows[0].unionall(rows[1:])
        self.assertLessEqual(box.w, 2)
        self.assertGreater(box.h, art.TERRACE_TOP-10)
        self.assertLess(box.right, self.at(2, 0)[0])

    def test_steel_rails_guard_the_lift_house(self):
        steel = self.find(art.STEEL, art.STEEL_SHADE)
        x0, x1, near, _ = art.TOWER
        z = art.TOWER_TOP
        for a, b in ((x0+2, art.SLOT[0]-2), (art.SLOT[1]+2, x1-2)):
            self.assertGreater(self.within(steel, (a, near, z), (b, near, z), (b, near, z+7), (a, near, z+7)), 20)

    def test_the_sign_and_the_doves_show_through_the_faded_building(self):
        """They stand on the street, behind nine storeys."""
        forecourt = [p for p in self.props if p not in self.body]
        self.assertEqual({p.occluder_id for p in forecourt}, {("forecourt", self.shape.id)})
        self.assertEqual(self.props[0].occluder_id, ("building", self.shape.id))
        covered = pygame.mask.from_surface(self.scene)
        drawn = {}
        for prop in forecourt:
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(covered.overlap_area(piece, self.place(prop).topleft), piece.count())
        street = self.render(forecourt)
        for color in (art.LETTER, art.TIMBER, art.DOVE):
            drawn[color] = pygame.mask.from_threshold(street, pygame.Color(color), (2, 2, 2, 255)).count()
            self.assertGreater(drawn[color], 100, color)
        self.assertEqual(drawn[art.LETTER], sum(row.bit_count() for glyph in art.GLYPHS for row in glyph))

    def test_the_sign_stays_out_of_the_street(self):
        """No walker can stand where the sign or the doves are."""
        x0, x1, d = art.SIGN
        wall = self.block.corners[14].y, self.block.corners[13].y
        self.assertLess(d-min(wall), Player.RADIUS*ART_SCALE)
        self.assertLess(art.DOVES[1]-min(wall), Player.RADIUS*ART_SCALE)
        self.assertGreater(x0, self.block.corners[13].x)
        self.assertLess(max(x1, art.DOVES[0]), self.block.corners[12].x)


if __name__ == "__main__":
    unittest.main()
