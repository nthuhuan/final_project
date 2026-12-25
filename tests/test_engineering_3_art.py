"""Verify NTHU Engineering Building III's pixel-art model and occlusion."""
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
from nthu_quest.buildings.engineering_3_art import (
    GALLERY_VOID,
    MAROON_BASE,
    MAX_H,
    MID_H,
    N_WHITE,
    NORTH_BASE,
    NORTH_H,
    PENT_RISE,
    PENT_TOP,
    PORCH_DECK,
    PORCH_H,
    SE_H,
    SE_ROOF,
    SHED_SUN_SLOPE,
    TILE_BASE,
    WEST_DECK,
    _axes,
    _normalize_ring,
)
from shared_maps import campus_map


class Engineering3ArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.building = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "工程三館"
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

    def test_four_stepped_volumes_penthouse_and_complete_footprint_coverage(self):
        self.assertIsNotNone(self.canonical)
        original = self.building.mask.copy()
        scene, coverage, footprint, headroom = self.render(self.building)
        _, h = footprint.get_size()

        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 8, y)))
            return ground_y + headroom - roof_y

        # Distinct architectural elevations across all 4 stepped sub-volumes:
        # 2F SE wing (x=50), 1F chamfered entrance pavilion (x=130),
        # 3F Middle Block (x=235), and 4F North Block (x=355).
        self.assertEqual(column_top_height(50), SE_H)
        self.assertEqual(column_top_height(130), PORCH_H)
        self.assertEqual(column_top_height(235), MID_H)
        self.assertEqual(column_top_height(355), NORTH_H)

        # Dark NE stairwell penthouse rises cleanly above NORTH_H.
        along, inward = _axes(self.canonical)
        pent_pt = self.canonical[0] + along * 18 + inward * 28
        px, py = round(pent_pt.x) + 8, round(pent_pt.y) + headroom - NORTH_H - PENT_RISE
        self.assertGreater(scene.get_at((px, py)).a, 0)
        self.assertEqual(scene.get_at((px, py))[:3], pygame.Color(PENT_TOP)[:3])

        # Complete ground footprint coverage without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (8, headroom)), footprint.count())
        self.assertEqual(self.building.mask.count(), original.count())
        self.assertEqual(self.building.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, _ = self.render(self.building)
        north_wall = pygame.mask.from_threshold(scene, pygame.Color(NORTH_BASE), (28, 28, 28, 255))
        tile_wall = pygame.mask.from_threshold(scene, pygame.Color(TILE_BASE), (24, 24, 24, 255))
        white_roof = pygame.mask.from_threshold(scene, pygame.Color(N_WHITE), (14, 14, 14, 255))
        cream_shed = pygame.mask.from_threshold(scene, pygame.Color(SHED_SUN_SLOPE), (14, 14, 14, 255))
        west_roof = pygame.mask.from_threshold(scene, pygame.Color(WEST_DECK), (14, 14, 14, 255))
        se_roof = pygame.mask.from_threshold(scene, pygame.Color(SE_ROOF), (16, 16, 16, 255))
        porch_roof = pygame.mask.from_threshold(scene, pygame.Color(PORCH_DECK), (12, 12, 12, 255))
        pent = pygame.mask.from_threshold(scene, pygame.Color(PENT_TOP), (12, 12, 12, 255))
        maroon = pygame.mask.from_threshold(scene, pygame.Color(MAROON_BASE), (24, 24, 24, 255))
        gallery = pygame.mask.from_threshold(scene, pygame.Color(GALLERY_VOID), (16, 16, 16, 255))

        self.assertGreater(north_wall.count(), 4500)
        self.assertGreater(tile_wall.count(), 4000)
        self.assertGreater(white_roof.count(), 5000)
        self.assertGreater(cream_shed.count(), 2500)
        self.assertGreater(west_roof.count(), 2500)
        self.assertGreater(se_roof.count(), 5000)
        self.assertGreater(porch_roof.count(), 1200)
        self.assertGreater(pent.count(), 400)
        self.assertGreater(maroon.count(), 250)
        self.assertGreater(gallery.count(), 400)

    def test_walkers_in_front_of_east_and_north_walls_stay_unoccluded(self):
        props = building_props(self.building)
        # Points just outside SE East, Mid East, Mid North step, North East, and North facade.
        for local_pt in ((28, 122), (112, 168), (166, 185), (225, 200), (266, 236), (328, 184)):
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
        reordered = replace(self.building, polygons=(tuple(reversed(ring[7:] + ring[:7])),))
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
            pygame.Color(SE_ROOF)[:3],
            {
                prop.image.get_at((x, y))[:3]
                for prop in props
                for x in range(0, prop.image.get_width(), 3)
                for y in range(0, prop.image.get_height(), 3)
            },
        )


if __name__ == "__main__":
    unittest.main()
