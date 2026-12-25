"""寄梅亭 is an islet with an open pavilion that can be walked into."""
from collections import deque
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.buildings import jimei_pavilion_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.player import Player

MARGIN = 40
TOP = art.HEADROOM


class JimeiPavilionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.kind == "buildings" and s.name == "寄梅亭")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.props = building_props(cls.shape)
        cls.floor = next(p for p in cls.props if p.kind == "ground")
        cls.center = pygame.Vector2(cls.footprint.get_size())/2

    def scene(self, props):
        w, h = self.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-round(self.origin.x), TOP-round(self.origin.y)))
        return scene

    def count(self, color, props=None):
        return pygame.mask.from_threshold(self.scene(props or self.props), pygame.Color(color), (2, 2, 2, 255)).count()

    def test_the_paving_fills_the_traced_circle(self):
        ground = pygame.Mask(self.footprint.get_size())
        ground.draw(pygame.mask.from_surface(self.floor.image),
                    (self.floor.rect.x-round(self.origin.x), self.floor.rect.y-round(self.origin.y)))
        self.assertGreater(ground.overlap_area(self.footprint, (0, 0)), .99*self.footprint.count())

    def test_the_paving_never_covers_or_fades_with_the_pavilion(self):
        self.assertIsNone(self.floor.occluder_id)
        others = [p for p in self.props if p is not self.floor]
        self.assertEqual({p.occluder_id for p in others}, {("building", self.shape.id)})
        self.assertLess(self.floor.depth, min(p.depth for p in others))
        self.assertLess(self.floor.depth, self.shape.bounds.top)
        # The renderer takes the building's identity from the first prop.
        self.assertIsNotNone(self.props[0].occluder_id)

    def test_landmark_details_stay_visible(self):
        for color, least in ((art.COLUMN, 80), (art.COLUMN_CRACK, 30), (art.EAVE_LIGHT, 80), (art.SOFFIT, 5),
                             (art.MARBLE, 60), (art.PLANK, 60), (art.BOARD, 40), (art.GOLD, 20), (art.SIGN, 25),
                             (art.RAIL, 60), (art.TRUNK, 40), (art.FLOWER[0], 15), (art.BOUGAINVILLEA[1], 150)):
            self.assertGreaterEqual(self.count(color), least, color)

    def test_a_visitor_stands_between_the_columns(self):
        """The authored path ends under the roof, so depth has to work in there."""
        inside = [y for x in range(1714, 1765) for y in range(2990, 3023)
                  if self.campus.can_stand((x, y), Player.RADIUS)]
        self.assertTrue(inside)
        self.assertGreater(min(p.depth for p in self.props if p.kind == "building-roof"), max(inside))
        columns = sorted(p.depth for p in self.props
                         if p.kind == "building-wall" and p.rect.w == 5 and p.rect.h > 30)
        self.assertEqual(len(columns), 6)
        self.assertLess(columns[1], min(inside))      # The bridge-side pair is behind,
        self.assertGreater(columns[4], max(inside))   # the lake-side pair in front.

    def test_the_bridge_is_wide_enough_to_reach_the_pavilion(self):
        box = pygame.Rect(1700, 2900, 100, 130)
        start, goal = (1764, 2925), (1739, 3000)
        seen, queue = {start}, deque([start])
        self.assertTrue(self.campus.can_stand(start, Player.RADIUS))
        while queue:
            x, y = queue.popleft()
            for step in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if step not in seen and box.collidepoint(step) and self.campus.can_move((x, y), step, Player.RADIUS):
                    seen.add(step)
                    queue.append(step)
        self.assertIn(goal, seen)
        # The rails and the water still hold: nobody leaves the path sideways.
        for y in range(2945, 2970):
            across = [x for x, row in seen if row == y]
            self.assertLessEqual(len(across), 6)
            self.assertEqual(max(across)-min(across)+1, len(across))

    def test_the_artwork_is_repeatable(self):
        again = building_props(self.shape)
        self.assertEqual([(tuple(p.rect), p.depth, p.kind) for p in again],
                         [(tuple(p.rect), p.depth, p.kind) for p in self.props])
        self.assertEqual([pygame.image.tobytes(p.image, "RGBA") for p in again],
                         [pygame.image.tobytes(p.image, "RGBA") for p in self.props])

    def test_other_outlines_keep_the_general_artwork(self):
        square = ((1714, 2972), (1765, 2972), (1765, 3023), (1714, 3023))
        other = replace(self.shape, polygons=(square,))
        self.assertEqual(art.jimei_pavilion_props(other, _rings(other), self.footprint), [])
        self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
