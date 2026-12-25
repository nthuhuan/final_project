"""Every species keeps its own silhouette, footpoint and map layer."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import tree_species_art as art
from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.map_manager import MAP_LAYERS, OBSTACLES


def tree(kind, radius=5, name="north-1", at=(300, 300)):
    size = radius*2+1
    return RenderShape(name, kind, name, pygame.Rect(at[0]-radius, at[1]-radius, size, size),
                       pygame.Mask((size, size), fill=True))


class TreeSpeciesTests(unittest.TestCase):
    def test_each_species_is_a_solid_map_layer(self):
        self.assertEqual(art.TREE_LAYERS, {"榕樹", "木棉", "松樹", "木麻黃", "圓球樹", "棕櫚", "南洋杉"})
        self.assertLessEqual(art.TREE_LAYERS, MAP_LAYERS)
        self.assertLessEqual(art.TREE_LAYERS, OBSTACLES)

    def test_a_tree_stands_on_its_circle_within_the_range_of_its_species(self):
        for kind, (_, least, most) in art.SIZES.items():
            for radius in (1, 4, 12):
                with self.subTest(kind=kind, radius=radius):
                    shape = tree(kind, radius)
                    prop = art.species_tree(shape)
                    self.assertEqual(prop.kind, kind)
                    self.assertTrue(shape.bounds.top <= prop.depth <= shape.bounds.bottom)
                    self.assertAlmostEqual(prop.rect.centerx/ART_SCALE, shape.bounds.centerx, delta=1)
                    self.assertAlmostEqual(prop.rect.bottom/ART_SCALE, prop.depth, delta=3)
                    crown = pygame.mask.from_surface(prop.image, 200).get_bounding_rects()
                    width = max(r.right for r in crown)-min(r.left for r in crown)
                    self.assertGreaterEqual(width, least*ART_SCALE*.75)
                    self.assertLessEqual(prop.image.get_width(), most*ART_SCALE+6)

    def test_the_same_tree_is_always_drawn_alike_and_neighbours_differ(self):
        for kind in art.TREE_LAYERS:
            first = art.species_tree(tree(kind)).image
            art._PAINT[kind].cache_clear()
            again = art.species_tree(tree(kind)).image
            self.assertEqual(pygame.image.tobytes(first, "RGBA"), pygame.image.tobytes(again, "RGBA"))
            looks = {pygame.image.tobytes(art.species_tree(tree(kind, name=f"north-{i}")).image, "RGBA") for i in range(12)}
            self.assertGreater(len(looks), 4, kind)

    def test_no_crown_is_cut_off_by_its_canvas(self):
        for kind, (_, least, most) in art.SIZES.items():
            for variant in range(art.VARIANTS):
                for width in (4*round(least/2), 4*round(most/2)):
                    image = art._PAINT[kind](variant, width)
                    solid = pygame.mask.from_surface(image, 100)
                    w, h = image.get_size()
                    for edge in ([(0, y) for y in range(h)], [(w-1, y) for y in range(h)], [(x, 0) for x in range(w)]):
                        self.assertLess(sum(solid.get_at(p) for p in edge), 5, (kind, variant, width))

    def test_banyans_spread_and_pines_and_casuarinas_tower(self):
        shape = {kind: art._PAINT[kind](0, 56).get_size() for kind in art.TREE_LAYERS}
        self.assertGreater(shape["榕樹"][0], shape["榕樹"][1])
        for kind in ("木棉", "松樹", "木麻黃"):
            self.assertGreater(shape[kind][1], shape[kind][0]*1.2, kind)


if __name__ == "__main__":
    unittest.main()
