"""Keep 生醫工程與環境科學館 recognisable and on its traced footprint."""
from random import Random
import unittest

import pygame

from block_checks import BlockChecks

from nthu_quest.buildings import bmes_art as art
from nthu_quest.buildings import ess_annex_art as annex


def light(color):
    return sum(color[:3])/3


class BmesArtTests(BlockChecks, unittest.TestCase):
    NAME = "生醫工程與環境科學館"
    TOP = art.CROWN+20
    MAKE = staticmethod(art.bmes_props)
    BLOCK = art._Wing
    CORNERS = art.OUTLINE
    FRONT = 8, 9

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_both_halves_of_the_block_share_roof_and_storeys(self):
        other = next(s for s in self.campus.render_shapes if s.name == "工科新館")
        self.assertEqual(art.HEIGHT, annex.HEIGHT)
        for wall in (art._court_side(32, Random(1)), art._north_side(85, Random(1))):
            bands = [y for y in range(art.HEIGHT) if wall.get_at((0, y)) == pygame.Color(art.BAND)]
            self.assertEqual(bands, [art.PARAPET-1+k*art.STOREY for k in range(art.FLOORS-2)])
        shared = [pygame.Vector2(art.OUTLINE[k])+self.origin for k in (2, 3)]
        theirs = [pygame.Vector2(p)+pygame.Vector2(other.bounds.topleft)*2 for p in annex.OUTLINE]
        for corner in shared:                      # The traced outlines meet here.
            gap = min(abs((corner-a).cross((b-a).normalize())) for a, b in zip(theirs, theirs[1:]+theirs[:1]))
            self.assertLess(gap, 3)

    def test_the_slab_is_blank_beside_one_groove_of_windows(self):
        wall = art._slab_east(17, Random(1))
        for floor in range(art.FLOORS-2):
            y = art.CROWN-art.HEIGHT+art.PARAPET+floor*art.STOREY+4
            dark = [x for x in range(17) if light(wall.get_at((x, y))) < 100]
            self.assertTrue(dark)
            self.assertGreaterEqual(min(dark), 11)
            self.assertLess(max(dark), 16)

    def test_loggias_stack_below_an_opening_to_the_yard(self):
        wall = art._loggias(15, Random(1))
        self.assertEqual(wall.get_at((8, 6)).a, 0)
        louvres = [y for y in range(art.CROWN) if wall.get_at((8, y)) == pygame.Color(art.LOUVRE_DARK)]
        self.assertEqual(len(louvres), art.FLOORS)

    def test_the_frame_has_four_panes_to_the_north(self):
        holes = pygame.mask.from_surface(art._bay(27, Random(1)))
        holes.invert()
        self.assertEqual(len(holes.connected_components()), 4)
        self.assertLess(max(r.bottom for r in holes.get_bounding_rects()), art.CROWN-art.HEIGHT)

    def test_the_yard_shows_inside_the_raised_frame(self):
        self.assertGreater(self.on_roof(art.YARD, 32, 46, 24, 40, art.HEIGHT, spread=24), .8)
        self.assertGreater(self.on_roof(art.DECK, 3, 8, 6, 22, art.CROWN, spread=16), .6)
        self.assertGreater(self.on_roof(art.DECK, 90, 150, 45, 70, art.HEIGHT, spread=16), .6)

    def test_the_porch_has_a_red_lattice_and_red_doors(self):
        red = self.find(art.RED, spread=16)
        near, far = art.PORCH_D
        x = self.block.corner_at(5)[0]
        upper = self.within(red, (x, far, 15), (x, near, 15), (x, near, 29), (x, far, 29))
        side = self.within(red, (x, near, 0), (0, near, 0), (0, near, 13), (x, near, 13))
        self.assertGreater(upper, 25)
        self.assertGreater(side, 10)

    def test_the_roof_runs_on_into_the_other_half(self):
        """Only 工科新館 draws a parapet where the two roofs meet."""
        a, b = (pygame.Vector2(self.block.plan(art.OUTLINE[k])) for k in (3, 2))
        inside = [a.lerp(b, t)-(0, 3) for t in (.65, .75, .85)]           # Beside the coolers.
        for x, d in inside:
            self.assertLess(light(self.scene.get_at(self.at(x, d, art.HEIGHT))), 200)


if __name__ == "__main__":
    unittest.main()
