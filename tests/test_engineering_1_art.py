"""Keep 工程一館 recognisable and on its traced footprint."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame

from nthu_quest.buildings import engineering_1_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.block_art import AC, AC_FAN
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player_art import PlayerArt


def light(color):
    return sum(color[:3])/3


class Engineering1ArtTests(BlockChecks, unittest.TestCase):
    NAME = "工程一館"
    TOP = art.SHAFT_TOP+16
    MAKE = staticmethod(art.engineering_1_props)
    BLOCK = art._Engineering
    CORNERS = art.OUTLINE
    FRONT = 2, 1

    def test_the_lift_shaft_stands_out_above_the_block_and_the_wings(self):
        self.assertGreater(art.SHAFT_TOP, art.BLOCK_TOP)
        self.assertGreater(art.BLOCK_TOP, art.STAIR_TOP)
        self.assertGreater(art.STAIR_TOP, art.WING)
        for box, z in (((258, 270, 24, 38), art.SHAFT_TOP), ((318, 336, 48, 78), art.BLOCK_TOP),
                       ((60, 120, 55, 70), art.WING), ((300, 328, 205, 240), art.WING)):
            self.assertGreater(self.on_roof(art.ROOF, *box, z, spread=12), .6, (box, z))

    def test_nine_floors_of_split_windows(self):
        """Each storey is a dark slot, a pale shelf and teal panes, in that order."""
        for texture, height, column in ((art._wing_front, art.WING, 12), (art._block_front, art.BLOCK_TOP, 8)):
            wall = texture(224 if height == art.WING else 79, Random(3))
            shelves = [y for y in range(height) if wall.get_at((column, y)) == pygame.Color(art.SHELF)]
            self.assertEqual(len(shelves), 9, texture)
            self.assertEqual({b-a for a, b in zip(shelves, shelves[1:])}, {art.STOREY})
        row = art._wing_front(224, Random(3))
        y = art._floors(art.WING)[4]+3
        slots = [row.get_at((x, y)) == pygame.Color(art.SLOT) for x in range(224)]
        self.assertGreater(sum(slots), 100)
        self.assertGreater(sum(b and not a for a, b in zip([False]+slots, slots)), 6)

    def test_the_stair_end_and_shaft_are_paler_than_the_rose_wing(self):
        def brightness(wall, x):
            return sum(light(wall.get_at((x, y))) for y in range(5, wall.get_height()-9))
        wing, shaft = art._wing_front(224, Random(2)), art._shaft_front(38, Random(2))
        self.assertGreater(brightness(shaft, 4)/art.SHAFT_TOP, 1.15*brightness(wing, 1)/art.WING)

    def test_the_north_corner_overhangs_an_open_portico(self):
        wall = art._block_front(79, Random(1))
        open_rows = [y for y in range(art.BLOCK_TOP) if wall.get_at((60, y)).a == 0]
        self.assertEqual((open_rows[0], open_rows[-1]+1), (art.BLOCK_TOP-art.PORTICO_TOP, art.BLOCK_TOP))
        self.assertTrue(wall.get_at((77, art.BLOCK_TOP-4)).a)                # Its corner column stands.
        left, deep = art.PORTICO
        frames = self.find(art.RED_FRAME, spread=40)
        self.assertGreater(self.within(frames, (left, deep, 0), (370, deep, 0), (370, deep, 16), (left, deep, 16)), 15)

    def test_teal_pipes_cooling_towers_and_the_sunken_terrace_show_on_the_roofs(self):
        z = art.WING
        pipes = self.find(art.PIPE, art.PIPE_LIGHT)
        self.assertGreater(self.within(pipes, (30, 18, z), (252, 18, z), (252, 58, z+3), (30, 58, z+3)), 700)
        fans = self.find(AC_FAN)
        for x in (224, 195, 168, 141, 84):
            self.assertGreater(self.within(fans, (x-7, 16, z+7), (x+7, 16, z+7), (x+7, 28, z+7), (x-7, 28, z+7)), 15, x)
        self.assertGreater(self.find(AC).count(), 900)
        w0, w1, d0, d1 = art.WELL
        self.assertGreater(self.on_roof(art.TERRACOTTA, w0+2, w1-2, d0+12, d1-2, art.TERRACE, spread=14), .6)
        self.assertGreater(self.find(art.PATCH).count(), 100)

    def test_the_pavilion_shows_through_the_faded_building(self):
        """It is the door to the platform, behind nine storeys."""
        pavilion = [p for p in self.props if p not in self.body]
        self.assertEqual({p.occluder_id for p in pavilion}, {("pavilion", self.shape.id)})
        covered = pygame.mask.from_surface(self.scene)
        drawn = sum(covered.overlap_area(pygame.mask.from_surface(p.image), self.place(p).topleft) for p in pavilion)
        self.assertGreater(drawn, 1500)
        walker = PlayerArt().image
        view = pygame.Rect(1690, 3340, 110, 90)
        renderer, frames = CampusRenderer(self.campus), []
        for renderer.occluder_opacity in (1, 0):
            frames.append(renderer._region(view, (1727, 3420), walker))
        x, d = art.COURT-(art.RADIUS-6)*.7, art.BLOCK+(art.RADIUS-6)*.7
        p = self.block.corner+self.block.along*x+self.block.inward*d+self.origin-pygame.Vector2(0, art.PAVILION)
        spot = round(p.x)-view.x*ART_SCALE, round(p.y)-view.y*ART_SCALE
        self.assertLess(light(frames[0].get_at(spot)), 125)                 # Roof,
        glass = frames[1].get_at(spot)
        self.assertGreater(glass.b, glass.r+10)                             # ... then blue glass.


if __name__ == "__main__":
    unittest.main()
