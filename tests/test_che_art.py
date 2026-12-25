"""Verify NTHU Chemical Engineering Building's pixel model and occlusion."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.che_art import (
    BAND,
    GLASS_A,
    MAIN_H,
    MAX_H,
    PORTICO_EAVE,
    PORTICO_RISE,
    ROSE,
)
from shared_maps import campus_map


class CheArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.che = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "化工館"
        )
        cls.origin = pygame.Vector2(cls.che.bounds.topleft) * ART_SCALE

    def render(self, shape):
        props = building_props(shape)
        self.assertTrue(props)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        self.assertEqual({p.kind for p in props}, {"building-wall", "building-roof"})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)

        footprint = _native_mask(shape.mask)
        w, h = footprint.get_size()
        headroom = MAX_H + 16
        scene = pygame.Surface((w + 8, h + headroom + 8), pygame.SRCALPHA)
        coverage = pygame.Mask(scene.get_size())
        for p in sorted(props, key=lambda item: item.depth):
            self.assertLessEqual(shape.bounds.top, p.depth)
            self.assertLessEqual(p.depth, shape.bounds.bottom)
            pos = (
                p.rect.x - round(self.origin.x) + 4,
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

    def test_multi_level_portico_crown_and_footprint_coverage(self):
        original = self.che.mask.copy()
        scene, coverage, footprint, headroom = self.render(self.che)
        w, h = footprint.get_size()

        # 1F West porte-cochere roof stays low, while 7F main deck and split-gable
        # crown rise to their respective heights.
        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 4, y)))
            return ground_y + headroom - roof_y

        portico_h = column_top_height(24)
        self.assertTrue(PORTICO_EAVE <= portico_h <= PORTICO_EAVE + PORTICO_RISE)

        north_deck_h = column_top_height(180)
        self.assertEqual(north_deck_h, MAIN_H)

        # Split-gable ridge at y ~ 127 rises above the flat 7F main deck.
        crown_y = next(
            y for y in range(127 + headroom - MAX_H - 4, 127 + headroom)
            if scene.get_at((70 + 4, y))[:3] == pygame.Color("#ebe5dc")[:3]
        )
        self.assertGreater(127 + headroom - crown_y, MAIN_H + 4)

        # Ground footprint is completely covered without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (4, headroom)), footprint.count())
        self.assertEqual(self.che.mask.count(), original.count())
        self.assertEqual(self.che.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, _ = self.render(self.che)
        rose = pygame.mask.from_threshold(scene, pygame.Color(ROSE), (12, 12, 12, 255))
        bands = pygame.mask.from_threshold(scene, pygame.Color(BAND), (8, 8, 8, 255))
        lab_glass = pygame.mask.from_threshold(scene, pygame.Color(GLASS_A), (24, 24, 24, 255))
        nw_skylight = pygame.mask.from_threshold(scene, pygame.Color("#588e8b"), (2, 2, 2, 255))
        portico_cols = pygame.mask.from_threshold(scene, pygame.Color("#f5efe5"), (2, 2, 2, 255))
        ducts = pygame.mask.from_threshold(scene, pygame.Color("#cfd3cf"), (2, 2, 2, 255))

        self.assertGreater(rose.count(), 2500)
        self.assertGreater(bands.count(), 1200)
        self.assertGreater(lab_glass.count(), 400)
        self.assertGreater(nw_skylight.count(), 180)
        self.assertLess(nw_skylight.centroid()[0], 120)
        self.assertGreater(portico_cols.count(), 40)
        self.assertLess(portico_cols.centroid()[0], 60)
        self.assertGreater(ducts.count(), 140)

    def test_walkers_in_front_of_portico_and_south_wall_stay_unoccluded(self):
        props = building_props(self.che)
        # Walkable plaza immediately south of West porte-cochere & south road.
        for local_pt in ((26, 162), (160, 208)):
            world_pt = pygame.Vector2(self.che.bounds.topleft) + pygame.Vector2(local_pt) / ART_SCALE
            actor = pygame.Rect(0, 0, 12, 22)
            actor.midbottom = (round(world_pt.x * ART_SCALE), round(world_pt.y * ART_SCALE))
            for prop in props:
                if prop.depth > world_pt.y:
                    clipped = prop.rect.clip(actor)
                    if clipped:
                        sub = clipped.move(-prop.rect.x, -prop.rect.y)
                        self.assertFalse(prop.image.subsurface(sub).get_bounding_rect())

    def test_shifted_and_reversed_rings_render_identically(self):
        outer, court = self.che.polygons
        shifted_outer = tuple(reversed(outer[7:] + outer[:7]))
        shifted_court = tuple(reversed(court[3:] + court[:3]))
        reordered = replace(self.che, polygons=(shifted_court, shifted_outer))
        scene_a, _, _, _ = self.render(self.che)
        scene_b, _, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(scene_a, "RGBA"),
            pygame.image.tobytes(scene_b, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        outer, court = self.che.polygons
        moved_outer = tuple(
            (x + 12, y) if i == 0 else (x, y) for i, (x, y) in enumerate(outer)
        )
        altered = replace(self.che, polygons=(moved_outer, court))
        props = building_props(altered)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
        self.assertIn("building-roof", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
