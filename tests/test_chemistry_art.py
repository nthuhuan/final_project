"""Verify NTHU Chemistry Building's pixel-art model, features and occlusion."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.chemistry_art import (
    ANNEX_H,
    BAND,
    CHARCOAL_ROOF,
    CORE_H,
    DUCT,
    FRAME_H,
    MAX_H,
    NW_H,
    PORTICO_TILE,
    ROSE,
    SE_H,
    TERRACOTTA,
)
from shared_maps import campus_map


class ChemistryArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.chem = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "化學館"
        )
        cls.origin = pygame.Vector2(cls.chem.bounds.topleft) * ART_SCALE

    def render(self, shape):
        props = building_props(shape)
        self.assertTrue(props)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        self.assertEqual({p.kind for p in props}, {"building-wall", "building-roof"})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)

        footprint = _native_mask(shape.mask)
        w, h = footprint.get_size()
        headroom = MAX_H + 24
        scene = pygame.Surface((w + 16, h + headroom + 16), pygame.SRCALPHA)
        coverage = pygame.Mask(scene.get_size())
        for p in sorted(props, key=lambda item: item.depth):
            self.assertLessEqual(shape.bounds.top, p.depth)
            self.assertLessEqual(p.depth, shape.bounds.bottom)
            pos = (
                p.rect.x - round(self.origin.x) + 8,
                p.rect.y - round(self.origin.y) + headroom,
            )
            ink = pygame.mask.from_surface(p.image)
            self.assertIsNone(
                coverage.overlap(ink, pos),
                "Overlapping building props would double-darken under translucent fade",
            )
            coverage.draw(ink, pos)
            scene.blit(p.image, pos)
        return scene, coverage, footprint, headroom

    def test_multi_level_wings_hinge_spiral_and_footprint_coverage(self):
        original = self.chem.mask.copy()
        scene, coverage, footprint, headroom = self.render(self.chem)
        _, h = footprint.get_size()

        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 8, y)))
            return ground_y + headroom - roof_y

        # 7F SE wing flat deck, taller central hinge core, 3F terracotta annex,
        # and detached concrete stair frame each project to their distinct heights.
        self.assertEqual(column_top_height(45), SE_H)
        self.assertGreaterEqual(column_top_height(190), CORE_H)
        self.assertTrue(ANNEX_H <= column_top_height(275) <= ANNEX_H + 4)
        self.assertEqual(column_top_height(382), FRAME_H)

        # Spiral staircase circular umbrella cap at x ~ 386, y ~ 131 rises above 6F NW_H.
        spiral_ground_y = 131
        spiral_top_y = next(
            y for y in range(spiral_ground_y + headroom - NW_H - 20, spiral_ground_y + headroom)
            if scene.get_at((386 + 8, y)).a > 0
        )
        self.assertGreater(spiral_ground_y + headroom - spiral_top_y, NW_H + 5)

        # Complete ground footprint coverage without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (8, headroom)), footprint.count())
        self.assertEqual(self.chem.mask.count(), original.count())
        self.assertEqual(self.chem.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, _ = self.render(self.chem)
        rose = pygame.mask.from_threshold(scene, pygame.Color(ROSE), (14, 14, 14, 255))
        bands = pygame.mask.from_threshold(scene, pygame.Color(BAND), (10, 10, 10, 255))
        curved_teal = pygame.mask.from_threshold(scene, pygame.Color("#6bb5b6"), (26, 26, 26, 255))
        portico = pygame.mask.from_threshold(scene, pygame.Color(PORTICO_TILE), (10, 10, 10, 255))
        terracotta = pygame.mask.from_threshold(scene, pygame.Color(TERRACOTTA), (18, 18, 18, 255))
        charcoal = pygame.mask.from_threshold(scene, pygame.Color(CHARCOAL_ROOF), (12, 12, 12, 255))
        ducts = pygame.mask.from_threshold(scene, pygame.Color(DUCT), (6, 6, 6, 255))
        plaque_seal = pygame.mask.from_threshold(scene, pygame.Color("#8d529c"), (2, 2, 2, 255))

        self.assertGreater(rose.count(), 3500)
        self.assertGreater(bands.count(), 1200)
        self.assertGreater(curved_teal.count(), 300)
        self.assertGreater(portico.count(), 350)
        self.assertGreater(terracotta.count(), 3500)
        self.assertGreater(terracotta.centroid()[0], 220)
        self.assertGreater(charcoal.count(), 6000)
        self.assertGreater(ducts.count(), 400)
        self.assertGreaterEqual(plaque_seal.count(), 1)

    def test_walkers_in_front_of_roundabout_hinge_and_nw_wing_stay_unoccluded(self):
        props = building_props(self.chem)
        for local_pt in ((26, 158), (118, 148), (192, 174), (275, 222), (345, 200), (386, 158)):
            world_pt = pygame.Vector2(self.chem.bounds.topleft) + pygame.Vector2(local_pt) / ART_SCALE
            actor = pygame.Rect(0, 0, 12, 22)
            actor.midbottom = (round(world_pt.x * ART_SCALE), round(world_pt.y * ART_SCALE))
            for prop in props:
                if prop.depth > world_pt.y:
                    clipped = prop.rect.clip(actor)
                    if clipped:
                        sub = clipped.move(-prop.rect.x, -prop.rect.y)
                        self.assertFalse(prop.image.subsurface(sub).get_bounding_rect())

    def test_shifted_and_reversed_rings_render_identically(self):
        first, second = self.chem.polygons
        shifted_a = tuple(reversed(first[13:] + first[:13]))
        shifted_b = tuple(reversed(second[2:] + second[:2]))
        reordered = replace(self.chem, polygons=(shifted_b, shifted_a))
        scene_a, _, _, _ = self.render(self.chem)
        scene_b, _, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(scene_a, "RGBA"),
            pygame.image.tobytes(scene_b, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        outer, island = sorted(self.chem.polygons, key=len, reverse=True)
        moved = tuple(
            (x + 12, y) if i == 0 else (x, y) for i, (x, y) in enumerate(outer)
        )
        altered = replace(self.chem, polygons=(moved, island))
        props = building_props(altered)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
        self.assertIn("building-roof", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
