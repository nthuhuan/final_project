"""Exercise the campus-sized HSS trace without loading the whole map."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.building_art import building_props


class HumanitiesArtTests(unittest.TestCase):
    def setUp(self):
        bounds = pygame.Rect(2093, 1231, 224, 287)
        points = [(55.565, .583), (444.135, 49.644), (395.768, 570.932), (1.972, 520.895)]
        local = [pygame.Vector2(p)/ART_SCALE for p in points]
        surface = pygame.Surface(bounds.size, pygame.SRCALPHA)
        pygame.draw.polygon(surface, "white", local)
        ring = [p+bounds.topleft for p in local]
        self.shape = RenderShape("path100", "buildings", "人文社會學院", bounds,
                                 pygame.mask.from_surface(surface), polygons=(ring,))

    def render(self):
        props = building_props(self.shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", "path100")})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 20)
        origin = pygame.Vector2(self.shape.bounds.topleft)*ART_SCALE
        image = pygame.Surface((448, 654), pygame.SRCALPHA)
        count = 0
        for prop in sorted(props, key=lambda p: p.depth):
            count += pygame.mask.from_surface(prop.image).count()
            image.blit(prop.image, prop.rect.move(-origin.x, 80-origin.y))
        # Overlapping panels would double-paint during transparency fades.
        self.assertEqual(pygame.mask.from_surface(image).count(), count)
        return image

    def test_tower_and_inscription_preserve_the_solid_footprint(self):
        original = self.shape.mask.copy()
        image = self.render()
        self.assertEqual(image.get_at((201, 366)), pygame.Color("#dda990"))
        letters = pygame.mask.from_threshold(image, pygame.Color("#38383a"), (1, 1, 1, 255))
        self.assertGreater(letters.count(), 100)
        self.assertEqual(image.get_at((250, 640)).a, 0)
        self.assertEqual(self.shape.mask.count(), original.count())
        self.assertEqual(self.shape.mask.overlap_area(original, (0, 0)), original.count())

    def test_reordered_path_keeps_the_same_campus_view(self):
        image = self.render()
        ring, = self.shape.polygons
        self.shape.polygons = ((ring[2:]+ring[:2])[::-1],)
        self.assertEqual(pygame.image.tobytes(image, "RGBA"),
                         pygame.image.tobytes(self.render(), "RGBA"))
