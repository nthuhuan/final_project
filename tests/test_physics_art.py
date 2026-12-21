"""Exterior rendering only. Keep the Physics Building's courtyard open."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.building_art import building_props


class PhysicsArtTests(unittest.TestCase):
    def setUp(self):
        # Rounded native-pixel trace, avoiding a full campus load for this test.
        outer = [(249, 1), (199, 40), (185, 20), (137, 56), (142, 64), (108, 91),
                 (103, 85), (55, 123), (72, 142), (41, 171), (79, 216), (1, 278),
                 (54, 339), (126, 277), (163, 320), (373, 146), (338, 101),
                 (321, 108), (279, 60), (286, 43)]
        court = [(149, 160), (195, 215), (147, 254), (101, 198)]
        bounds = pygame.Rect(110, 215, 188, 171)
        mask = pygame.Surface(bounds.size, pygame.SRCALPHA)
        rings = []
        for points, color in ((outer, "white"), (court, (0, 0, 0, 0))):
            local = [pygame.Vector2(p)/ART_SCALE for p in points]
            pygame.draw.polygon(mask, color, local)
            rings.append(tuple(p+bounds.topleft for p in local))
        self.shape = RenderShape("hall", "buildings", "物理館", bounds,
                                 pygame.mask.from_surface(mask), polygons=tuple(rings))

    def render(self):
        props = building_props(self.shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", "hall")})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        image = pygame.Surface((376, 442), pygame.SRCALPHA)
        x, y = pygame.Vector2(self.shape.bounds.topleft)*ART_SCALE
        for prop in sorted(props, key=lambda p: p.depth):
            image.blit(prop.image, prop.rect.move(-x, 100-y))
        return image

    def test_raised_pavilions_and_open_courtyard_preserve_collision(self):
        original = self.shape.mask.copy()
        image = self.render()
        self.assertLess(image.get_bounding_rect().top, 30)
        self.assertEqual(image.get_at((147, 100+195)).a, 0)
        self.assertEqual(image.get_at((48, 100+270)).a, 255)
        self.assertEqual(self.shape.mask.count(), original.count())
        self.assertEqual(self.shape.mask.overlap_area(original, (0, 0)), original.count())

    def test_reversing_the_svg_path_keeps_the_entrance_in_place(self):
        first = self.render()
        self.shape.polygons = tuple(ring[::-1] for ring in self.shape.polygons)
        self.assertEqual(pygame.image.tobytes(first, "RGBA"),
                         pygame.image.tobytes(self.render(), "RGBA"))
