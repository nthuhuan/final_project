"""Four parallel, perpendicular-to-source basketball courts and their hoops."""
import math
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.special_art import (
    COURT_GREEN, COURT_LILAC, COURT_RED, POST_PAD, _basketball_courts, _frame, special_ground, special_props,
)


class BasketballTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def venue(self, angle=0):
        width, height = 220, 125
        anchor = pygame.Vector2(240, 220)

        def source(u, v):
            return pygame.Vector2(width*u, height*v).rotate(angle)+anchor

        polygon = [source(u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
        left, top = math.floor(min(p.x for p in polygon)), math.floor(min(p.y for p in polygon))
        bounds = pygame.Rect(left, top, math.ceil(max(p.x for p in polygon))-left+1,
                             math.ceil(max(p.y for p in polygon))-top+1)
        image = pygame.Surface(bounds.size, pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [p-pygame.Vector2(bounds.topleft) for p in polygon])
        shape = RenderShape("basketball-fixture", "特別渲染", "籃球場", bounds,
                            pygame.mask.from_surface(image), (), (tuple(polygon),))
        return shape, source

    def white_near(self, art, point, radius=2):
        x, y = map(round, point)
        return any(art.get_at((px, py)) == pygame.Color("#e1e4cb")
                   for py in range(max(0, y-radius), min(art.get_height(), y+radius+1))
                   for px in range(max(0, x-radius), min(art.get_width(), x+radius+1)))

    def test_four_separate_centerline_segments_and_four_center_circles(self):
        shape, source = self.venue()
        art = special_ground(shape)
        origin = pygame.Vector2(shape.bounds.topleft)
        middle_y = round((source(0, .5).y-origin.y)*ART_SCALE)
        row = [art.get_at((x, middle_y)) == pygame.Color("#e1e4cb")
               for x in range(art.get_width())]
        segments = sum(value and (index == 0 or not row[index-1])
                       for index, value in enumerate(row))
        self.assertEqual(segments, 4)
        width = (1-2*.025-3*.016)/4
        for lane in range(4):
            center = .025+lane*(width+.016)+width/2
            # Both ends of the center circle along the court's long axis.
            # These pixels are away from the midcourt line itself.
            for length in (.43, .57):
                local = (source(center, .04+.92*length)-origin)*ART_SCALE
                self.assertTrue(self.white_near(art, local), (lane, length))

    def test_green_courts_with_lilac_keys_lie_in_brick_red_margins(self):
        shape, source = self.venue()
        art = special_ground(shape)
        origin = pygame.Vector2(shape.bounds.topleft)
        width = (1-2*.025-3*.016)/4

        def near(u, v, color):
            x, y = map(round, (source(u, v)-origin)*ART_SCALE)
            return pygame.mask.from_threshold(art.subsurface((x-4, y-4, 9, 9)), pygame.Color(color),
                                              (1, 1, 1, 255)).count()
        for lane in range(4):
            left = .025+lane*(width+.016)
            self.assertGreater(near(left+width*.5, .13, COURT_LILAC), 20, lane)
            self.assertGreater(near(left+width*.2, .36, COURT_GREEN), 20, lane)
        self.assertGreater(near(.025+width+.008, .3, COURT_RED), 8)

    def test_long_axes_turn_ninety_degrees_and_stay_parallel_after_svg_rotation(self):
        width = (1-2*.025-3*.016)/4
        for angle in (0, 31, -40, 89):
            shape, source = self.venue(angle)
            art = special_ground(shape)
            original = (source(1, 0)-source(0, 0)).normalize()
            short = (source(0, 1)-source(0, 0)).normalize()
            with self.subTest(angle=angle):
                courts = _basketball_courts(_frame(shape))
                self.assertEqual(len(courts), 4)
                for lane, court in enumerate(courts):
                    direction = (court(1, .5)-court(0, .5)).normalize()
                    self.assertAlmostEqual(direction.dot(original), 0, places=6)
                    self.assertAlmostEqual(abs(direction.dot(short)), 1, places=6)
                    across = .025+lane*(width+.016)+width*.05
                    for length in (.30, .70):
                        point = source(across, .04+.92*length)
                        local = (point-pygame.Vector2(shape.bounds.topleft))*ART_SCALE
                        self.assertTrue(self.white_near(art, local), (angle, lane, length))

    def test_eight_hoops_belong_to_the_four_correct_short_ends(self):
        width = (1-2*.025-3*.016)/4
        for angle in (0, 31, -40):
            shape, source = self.venue(angle)
            props = special_props(shape)
            with self.subTest(angle=angle):
                self.assertEqual(len(props), 8)
                self.assertTrue(all(p.kind == "basketball-hoop" for p in props))
                expected = []
                for lane in range(4):
                    center = .025+lane*(width+.016)+width/2
                    for end in (.015, .985):
                        root = source(center, .04+.92*end)
                        expected.append(root.y)
                        candidates = [p for p in props if abs(p.depth-root.y) < 1e-5
                                      and p.rect.collidepoint(root*ART_SCALE)]
                        self.assertEqual(len(candidates), 1, (lane, end))
                        prop = candidates[0]
                        local = root*ART_SCALE-pygame.Vector2(prop.rect.topleft)
                        x, y = map(round, local)
                        colors = [prop.image.get_at((px, py))
                                  for py in range(max(0, y-1), min(prop.image.get_height(), y+2))
                                  for px in range(max(0, x-1), min(prop.image.get_width(), x+2))]
                        self.assertIn(pygame.Color(POST_PAD), colors)
                for actual, wanted in zip(sorted(p.depth for p in props), sorted(expected)):
                    self.assertAlmostEqual(actual, wanted, places=5)

    def test_rotated_ground_keeps_exact_footprint_alpha_and_repeatability(self):
        shape, _ = self.venue(31)
        image = special_ground(shape)
        self.assertEqual(image.get_size(), (shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE))
        scaled_mask = pygame.mask.from_surface(pygame.transform.scale(
            shape.mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
            image.get_size()))
        actual = pygame.mask.from_surface(image)
        self.assertEqual(actual.count(), shape.mask.count()*ART_SCALE**2)
        self.assertEqual(actual.overlap_area(scaled_mask, (0, 0)), actual.count())
        self.assertEqual(pygame.image.tobytes(image, "RGBA"),
                         pygame.image.tobytes(special_ground(shape), "RGBA"))


if __name__ == "__main__":
    unittest.main()
