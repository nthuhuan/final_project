"""Verify NTHU TSMC Building's pixel-art model, features and occlusion."""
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
from nthu_quest.buildings.tsmc_art import (
    BALCONY_FACE,
    BAND_LIGHT,
    BRICK,
    MAIN_H,
    MAX_H,
    PLAZA_MID,
    PLAZA_SHADE,
    RAIL_RISE,
    ROOF_WHITE,
    SCULP_BLUE,
    SCULP_RED,
    SIGN_BG,
    SIGN_TEXT,
    SKYLIGHT_GLASS,
    WING_H,
    WING_INNER,
    WING_TERRA,
)
from shared_maps import campus_map


class TsmcArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.tsmc = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "台積館：科技管理學院"
        )
        cls.origin = pygame.Vector2(cls.tsmc.bounds.topleft) * ART_SCALE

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

    def test_two_level_massing_and_complete_footprint_coverage(self):
        original = self.tsmc.mask.copy()
        _, coverage, footprint, headroom = self.render(self.tsmc)
        _, h = footprint.get_size()

        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 8, y)))
            return ground_y + headroom - roof_y

        # 9-storey main portal block rises clearly above the 7-storey right wing.
        main_top = column_top_height(100)
        wing_top = column_top_height(350)
        self.assertTrue(MAIN_H - 3 <= main_top <= MAIN_H + 3)
        self.assertTrue(WING_H - 3 <= wing_top <= WING_H + RAIL_RISE + 3)
        self.assertGreater(main_top - wing_top, 14)

        # Complete ground footprint coverage without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (8, headroom)), footprint.count())
        self.assertEqual(self.tsmc.mask.count(), original.count())
        self.assertEqual(self.tsmc.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, headroom = self.render(self.tsmc)
        facade_band = scene.subsurface(pygame.Rect(0, headroom + 145, scene.get_width(), scene.get_height() - (headroom + 145)))

        brick = pygame.mask.from_threshold(facade_band, pygame.Color(BRICK), (18, 18, 18, 255))
        bands = pygame.mask.from_threshold(facade_band, pygame.Color(BAND_LIGHT), (10, 10, 10, 255))
        balconies = pygame.mask.from_threshold(facade_band, pygame.Color(BALCONY_FACE), (8, 8, 8, 255))
        white_roof = pygame.mask.from_threshold(scene, pygame.Color(ROOF_WHITE), (12, 12, 12, 255))
        skylight = pygame.mask.from_threshold(scene, pygame.Color(SKYLIGHT_GLASS), (20, 20, 20, 255))
        wing_inner = pygame.mask.from_threshold(scene, pygame.Color(WING_INNER), (14, 14, 14, 255))
        wing_terra = pygame.mask.from_threshold(scene, pygame.Color(WING_TERRA), (16, 16, 16, 255))
        portal_band = facade_band.subsurface(pygame.Rect(48, 0, 50, facade_band.get_height()))
        plaza_floor = pygame.mask.from_threshold(portal_band, pygame.Color(PLAZA_MID), (26, 26, 26, 255))
        plaza_shade = pygame.mask.from_threshold(portal_band, pygame.Color(PLAZA_SHADE), (20, 20, 20, 255))
        sculp_blue = pygame.mask.from_threshold(facade_band, pygame.Color(SCULP_BLUE), (24, 24, 24, 255))
        sculp_red = pygame.mask.from_threshold(facade_band, pygame.Color(SCULP_RED), (24, 24, 24, 255))
        sign_bg = pygame.mask.from_threshold(facade_band, pygame.Color(SIGN_BG), (6, 6, 6, 255))
        sign_text = pygame.mask.from_threshold(facade_band, pygame.Color(SIGN_TEXT), (8, 8, 8, 255))

        self.assertGreater(brick.count(), 7000)
        self.assertGreater(bands.count(), 1200)
        self.assertGreater(balconies.count(), 350)
        self.assertGreater(white_roof.count(), 25000)
        self.assertLess(white_roof.centroid()[0], 200)
        self.assertGreater(skylight.count(), 4000)
        self.assertGreater(wing_inner.count(), 2000)
        self.assertGreater(wing_terra.count(), 3000)
        self.assertGreater(wing_terra.centroid()[0], 330)
        self.assertGreater(plaza_floor.count(), 450)
        self.assertGreater(plaza_shade.count(), 250)
        self.assertGreater(sculp_blue.count(), 20)
        self.assertGreater(sculp_red.count(), 10)
        self.assertTrue(50 < sculp_blue.centroid()[0] < 110)
        self.assertTrue(50 < sculp_red.centroid()[0] < 110)
        self.assertGreater(sign_bg.count(), 200)
        self.assertGreater(sign_text.count(), 60)
        self.assertTrue(65 < sign_text.centroid()[0] < 120)

    def test_walkers_in_front_of_portal_wing_and_road_stay_unoccluded(self):
        props = building_props(self.tsmc)
        # Local ground positions right outside the SE side wall, 9F portal front & 7F colonnade.
        for local_pt in ((38, 260), (92, 256), (175, 250), (242, 246), (310, 214), (415, 206)):
            world_pt = pygame.Vector2(self.tsmc.bounds.topleft) + pygame.Vector2(local_pt) / ART_SCALE
            actor = pygame.Rect(0, 0, 12, 22)
            actor.midbottom = (round(world_pt.x * ART_SCALE), round(world_pt.y * ART_SCALE))
            for prop in props:
                if prop.depth > world_pt.y:
                    clipped = prop.rect.clip(actor)
                    if clipped:
                        sub = clipped.move(-prop.rect.x, -prop.rect.y)
                        self.assertFalse(prop.image.subsurface(sub).get_bounding_rect())

    def test_shifted_and_reversed_ring_renders_identically(self):
        ring = self.tsmc.polygons[0]
        shifted = tuple(reversed(ring[3:] + ring[:3]))
        reordered = replace(self.tsmc, polygons=(shifted,))
        scene_a, _, _, _ = self.render(self.tsmc)
        scene_b, _, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(scene_a, "RGBA"),
            pygame.image.tobytes(scene_b, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.tsmc.polygons[0]
        moved = tuple(
            (x + 14, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring)
        )
        altered = replace(self.tsmc, polygons=(moved,))
        props = building_props(altered)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
        self.assertIn("building-roof", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
