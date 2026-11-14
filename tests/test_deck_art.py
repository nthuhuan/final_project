import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
import pygame

from nthu_quest.art_types import RenderShape
from nthu_quest.deck_art import deck_image
from nthu_quest.campus_renderer import CampusRenderer

SEAM = (91, 72, 49)


def deck(points):
    xs, ys = zip(*points)
    bounds = pygame.Rect(math.floor(min(xs))-4, math.floor(min(ys))-4,
                         math.ceil(max(xs)-min(xs))+9, math.ceil(max(ys)-min(ys))+9)
    outline = pygame.Surface(bounds.size, pygame.SRCALPHA)
    local = [pygame.Vector2(p)-bounds.topleft for p in points]
    pygame.draw.lines(outline, "white", False, local, 6)
    for point in local:
        pygame.draw.circle(outline, "white", point, 3)
    return RenderShape("deck-fixture", "小徑", "湖畔木棧道", bounds,
                       pygame.mask.from_surface(outline), ((list(points), False),), ())


def color_at(image, shape, point):
    x = math.floor((point[0]-shape.bounds.x)*2)
    y = math.floor((point[1]-shape.bounds.y)*2)
    return image.get_at((x, y))[:3]


class DeckArtTests(unittest.TestCase):
    def test_horizontal_and_vertical_paths_turn_the_plank_joints(self):
        horizontal = deck([(10, 20), (70, 20)])
        vertical = deck([(20, 10), (20, 70)])
        a, b = deck_image(horizontal), deck_image(vertical)
        for coordinate in (18.25, 20.25, 22.25):
            self.assertEqual(color_at(a, horizontal, (25.25, coordinate)), SEAM)
            self.assertEqual(color_at(b, vertical, (coordinate, 25.25)), SEAM)
        self.assertNotEqual(color_at(a, horizontal, (26.25, 20.25)), SEAM)
        self.assertNotEqual(color_at(b, vertical, (20.25, 26.25)), SEAM)

    def test_diagonal_planks_span_the_walkway_instead_of_screen_axes(self):
        shape = deck([(10, 10), (65, 65)])
        image = deck_image(shape)
        along = pygame.Vector2(1, 1).normalize()
        normal = along.rotate(90)
        center = pygame.Vector2(10, 10)+along*15.25
        cross = [color_at(image, shape, center+normal*d) == SEAM for d in (-2, -1, 0, 1, 2)]
        forward = [color_at(image, shape, center+along+normal*d) == SEAM for d in (-2, -1, 0, 1, 2)]
        self.assertGreaterEqual(sum(cross), 3)
        self.assertLessEqual(sum(forward), 1)

    def test_bend_turns_planks_without_restarting_distance(self):
        shape = deck([(10, 20), (57, 20), (57, 65)])
        image = deck_image(shape)
        for y in (18.25, 20.25, 22.25):
            self.assertEqual(color_at(image, shape, (25.25, y)), SEAM)
        # 47 units to the bend + 15.75 units after it: a continuing plank joint.
        for x in (55.25, 57.25, 59.25):
            self.assertEqual(color_at(image, shape, (x, 35.75)), SEAM)
        self.assertNotEqual(color_at(image, shape, (57.25, 36.75)), SEAM)

    def test_round_caps_and_shape_alpha_remain_exact_and_repeatable(self):
        shape = deck([(10, 20), (57, 20), (57, 65)])
        a, b = deck_image(shape), deck_image(shape)
        self.assertEqual(pygame.image.tobytes(a, "RGBA"), pygame.image.tobytes(b, "RGBA"))
        result, expected = pygame.mask.from_surface(a), shape.mask.scale(a.get_size())
        self.assertEqual(result.count(), expected.count())
        self.assertEqual(result.overlap_area(expected, (0, 0)), expected.count())

    def test_deck_pixels_keep_the_same_phase_across_cached_map_chunks(self):
        shape = deck([(200, 70), (310, 100)])
        size = (512, 256)
        terrain = pygame.Mask(size, fill=True)
        ground = RenderShape("land", "terrain", "", pygame.Rect((0, 0), size), terrain)
        walks = pygame.Mask(size); walks.draw(shape.mask, shape.bounds.topleft)
        campus = SimpleNamespace(size=size, render_shapes=[ground, shape], terrain_mask=terrain,
                                 walkway_mask=walks, construction_mask=pygame.Mask(size))
        renderer = CampusRenderer(campus)
        expected = deck_image(shape)
        for cx in (0, 1):
            chunk = renderer._ground_chunk((cx, 0))
            for world_x in range(253, 260):
                if world_x//256 != cx:
                    continue
                for world_y in range(80, 92):
                    ix, iy = (world_x-shape.bounds.x)*2, (world_y-shape.bounds.y)*2
                    if expected.get_at((ix, iy)).a:
                        self.assertEqual(chunk.get_at(((world_x-cx*256)*2, world_y*2))[:3],
                                         expected.get_at((ix, iy))[:3])


if __name__ == "__main__":
    unittest.main()
