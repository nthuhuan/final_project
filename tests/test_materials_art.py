"""Verify NTHU Materials Science & Technology Building's pixel-art model and occlusion."""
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
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.materials_art import (
    ANNEX_H,
    DUCT_LIGHT,
    FRONT_H,
    MAIN_H,
    MAX_H,
    PENT_RISE,
    PENT_ROOF,
    ROOF_TAN,
    SHED_GREEN,
    STAIR_GLASS,
    WALL_BASE,
    WEST_SHED,
    _axes,
    _normalize_ring,
)
from shared_maps import campus_map


class MaterialsArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.building = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "材料科技館"
        )
        cls.origin = pygame.Vector2(cls.building.bounds.topleft) * ART_SCALE
        cls.canonical = _normalize_ring(_rings(cls.building))

    def render(self, shape):
        props = building_props(shape)
        self.assertTrue(props)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        self.assertEqual({p.kind for p in props}, {"building-wall", "building-roof"})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 20)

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

    def test_multi_level_volumes_penthouse_and_complete_footprint_coverage(self):
        self.assertIsNotNone(self.canonical)
        original = self.building.mask.copy()
        scene, coverage, footprint, headroom = self.render(self.building)
        _, h = footprint.get_size()

        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 8, y)))
            return ground_y + headroom - roof_y

        # Main 5F bar, stepped-down NW service annex, and 5F Front Wing project
        # to their distinct architectural elevations.
        self.assertEqual(column_top_height(245), MAIN_H)
        self.assertEqual(column_top_height(380), ANNEX_H)
        self.assertEqual(column_top_height(55), FRONT_H)

        # Central silver-grey penthouse rises cleanly above MAIN_H.
        along, inward = _axes(self.canonical)
        pent_pt = self.canonical[0] + along * 176 + inward * 54
        px, py = round(pent_pt.x) + 8, round(pent_pt.y) + headroom - MAIN_H - PENT_RISE
        self.assertGreater(scene.get_at((px, py)).a, 0)
        self.assertEqual(scene.get_at((px, py))[:3], pygame.Color(PENT_ROOF)[:3])

        # Complete ground footprint coverage without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (8, headroom)), footprint.count())
        self.assertEqual(self.building.mask.count(), original.count())
        self.assertEqual(self.building.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, _ = self.render(self.building)
        white_wall = pygame.mask.from_threshold(scene, pygame.Color(WALL_BASE), (28, 28, 28, 255))
        tan_roof = pygame.mask.from_threshold(scene, pygame.Color(ROOF_TAN), (14, 14, 14, 255))
        silver_pent = pygame.mask.from_threshold(scene, pygame.Color(PENT_ROOF), (12, 12, 12, 255))
        ducts = pygame.mask.from_threshold(scene, pygame.Color(DUCT_LIGHT), (10, 10, 10, 255))
        west_shed = pygame.mask.from_threshold(scene, pygame.Color(WEST_SHED), (14, 14, 14, 255))
        east_shed = pygame.mask.from_threshold(scene, pygame.Color(SHED_GREEN), (10, 10, 10, 255))
        stair_glass = pygame.mask.from_threshold(scene, pygame.Color(STAIR_GLASS), (14, 14, 14, 255))

        self.assertGreater(white_wall.count(), 6000)
        self.assertGreater(tan_roof.count(), 12000)
        self.assertGreater(silver_pent.count(), 1800)
        self.assertGreater(ducts.count(), 900)
        self.assertGreater(west_shed.count(), 500)
        self.assertGreater(east_shed.count(), 40)
        self.assertGreater(stair_glass.count(), 150)

    def test_walkers_in_front_of_east_north_and_annex_walls_stay_unoccluded(self):
        props = building_props(self.building)
        # Points just outside the sunlit East end, long North facade, and NW annex.
        for local_pt in ((24, 278), (68, 314), (160, 238), (255, 158), (332, 92), (382, 96)):
            world_pt = pygame.Vector2(self.building.bounds.topleft) + pygame.Vector2(local_pt) / ART_SCALE
            actor = pygame.Rect(0, 0, 12, 22)
            actor.midbottom = (round(world_pt.x * ART_SCALE), round(world_pt.y * ART_SCALE))
            for prop in props:
                if prop.depth > world_pt.y:
                    clipped = prop.rect.clip(actor)
                    if clipped:
                        sub = clipped.move(-prop.rect.x, -prop.rect.y)
                        self.assertFalse(prop.image.subsurface(sub).get_bounding_rect())

    def test_shifted_and_reversed_rings_render_identically(self):
        (ring,) = self.building.polygons
        reordered = replace(self.building, polygons=(tuple(reversed(ring[9:] + ring[:9])),))
        scene_a, _, _, _ = self.render(self.building)
        scene_b, _, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(scene_a, "RGBA"),
            pygame.image.tobytes(scene_b, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.building.polygons
        moved = tuple(
            (x + 12, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring)
        )
        altered = replace(self.building, polygons=(moved,))
        self.assertIsNone(_normalize_ring(_rings(altered)))
        props = building_props(altered)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
        self.assertIn("building-roof", {p.kind for p in props})
        self.assertNotIn(
            pygame.Color(PENT_ROOF)[:3],
            {
                prop.image.get_at((x, y))[:3]
                for prop in props
                for x in range(0, prop.image.get_width(), 3)
                for y in range(0, prop.image.get_height(), 3)
            },
        )


if __name__ == "__main__":
    unittest.main()
