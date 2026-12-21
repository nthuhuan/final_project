"""Check the lake-facing elevation and open courtyard without parsing the campus."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.building_art import building_props


class DeltaArtTests(unittest.TestCase):
    def setUp(self):
        # Native art pixels relative to the campus shape's bounding box.
        outer = [(221, 1), (198, 19), (194, 13), (2, 174), (176, 376),
                 (193, 361), (198, 366), (372, 224), (368, 218), (390, 199)]
        court = [(212, 115), (280, 198), (195, 270), (122, 187)]
        bounds = pygame.Rect(120, 240, 197, 189)
        mask = pygame.Surface(bounds.size, pygame.SRCALPHA)
        rings = []
        for points, color in ((outer, "white"), (court, (0, 0, 0, 0))):
            local = [pygame.Vector2(p)/ART_SCALE for p in points]
            pygame.draw.polygon(mask, color, local)
            rings.append([p+bounds.topleft for p in local])
        self.shape = RenderShape("path2", "buildings", "台達館", bounds,
                                 pygame.mask.from_surface(mask), polygons=tuple(rings))

    def render(self):
        props = building_props(self.shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", "path2")})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        image = pygame.Surface((394, 488), pygame.SRCALPHA)
        covered = pygame.Mask(image.get_size())
        x, y = pygame.Vector2(self.shape.bounds.topleft)*ART_SCALE
        for p in sorted(props, key=lambda p: p.depth):
            pos = p.rect.move(-x, 110-y).topleft
            mask = pygame.mask.from_surface(p.image)
            self.assertIsNone(covered.overlap(mask, pos))
            covered.draw(mask, pos)
            image.blit(p.image, pos)
        return image

    def test_lake_portal_and_open_court_keep_original_collision(self):
        original = self.shape.mask.copy()
        image = self.render()
        self.assertEqual(image.get_at((42, 110+201)), pygame.Color("#c76e50"))
        self.assertEqual(image.get_at((202, 110+141)).a, 0)
        self.assertEqual(image.get_at((220, 110+74)).a, 255)
        self.assertEqual(self.shape.mask.count(), original.count())
        self.assertEqual(self.shape.mask.overlap_area(original, (0, 0)), original.count())

    def test_path_start_and_winding_do_not_move_the_sign(self):
        first = self.render()
        self.shape.polygons = tuple((r[2:]+r[:2])[::-1] for r in self.shape.polygons[::-1])
        self.assertEqual(pygame.image.tobytes(first, "RGBA"),
                         pygame.image.tobytes(self.render(), "RGBA"))
