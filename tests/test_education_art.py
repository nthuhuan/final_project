"""Verify NTHU College of Education Building's pixel-art model, features and occlusion."""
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
from nthu_quest.buildings.education_art import (
    AUD_ROOF,
    BRICK_MAIN,
    CONC_MAIN,
    GATE_TOP,
    H_8F,
    H_AUD,
    H_GATE,
    H_NORTH_LOW,
    H_SOUTH,
    H_TOWER,
    LAWN_MID,
    MAX_H,
    MINT_GLASS,
    PEACH_GLASS,
    SIGN_BG,
    SIGN_TEXT,
    SOLAR_CELL,
    TAN_ROOF,
    WOOD_DECK,
)
from shared_maps import campus_map


class EducationArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.edu = next(
            s for s in campus_map().render_shapes
            if s.kind == "buildings" and s.name == "竹師教育學院大樓"
        )
        cls.origin = pygame.Vector2(cls.edu.bounds.topleft) * ART_SCALE

    def render(self, shape):
        props = building_props(shape)
        self.assertTrue(props)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        self.assertEqual({p.kind for p in props}, {"building-wall", "building-roof"})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 15)

        footprint = _native_mask(shape.mask)
        w, h = footprint.get_size()
        headroom = MAX_H + 24
        scene = pygame.Surface((w + 24, h + headroom + 24), pygame.SRCALPHA)
        coverage = pygame.Mask(scene.get_size())
        for p in sorted(props, key=lambda item: item.depth):
            self.assertLessEqual(shape.bounds.top, p.depth)
            self.assertLessEqual(p.depth, shape.bounds.bottom)
            pos = (
                p.rect.x - round(self.origin.x) + 12,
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

    def test_multi_level_massing_and_complete_footprint_coverage(self):
        original = self.edu.mask.copy()
        scene, coverage, footprint, headroom = self.render(self.edu)
        _, h = footprint.get_size()

        def column_top_height(x):
            ground_y = next(y for y in range(h) if footprint.get_at((x, y)))
            roof_y = next(y for y in range(h + headroom) if coverage.get_at((x + 12, y)))
            return ground_y + headroom - roof_y

        # Distinct architectural elevations: 8F East/SE penthouse, South terrace,
        # SW 7F terracotta tower, and 2.5F auditorium pavilion.
        self.assertGreaterEqual(column_top_height(45), H_8F)
        self.assertGreaterEqual(column_top_height(145), H_SOUTH)
        self.assertGreaterEqual(column_top_height(285), H_TOWER)
        self.assertEqual(column_top_height(396), H_AUD)

        # Hongdao Gate crimson sky-beam at x = 330 rises to H_GATE above the entry span.
        gate_top_y = next(
            y for y in range(headroom)
            if scene.get_at((330 + 12, y)).a > 0
        )
        self.assertLess(gate_top_y, headroom + 160 - H_GATE + 10)

        # Complete ground footprint coverage without mutating shape.mask.
        self.assertEqual(coverage.overlap_area(footprint, (12, headroom)), footprint.count())
        self.assertEqual(self.edu.mask.count(), original.count())
        self.assertEqual(self.edu.mask.overlap_area(original, (0, 0)), original.count())

    def test_signature_architectural_features_survive_depth_sorting(self):
        scene, _, _, headroom = self.render(self.edu)
        crimson_gate = pygame.mask.from_threshold(scene, pygame.Color(GATE_TOP), (16, 16, 16, 255))
        brick = pygame.mask.from_threshold(scene, pygame.Color(BRICK_MAIN), (18, 18, 18, 255))
        solar = pygame.mask.from_threshold(scene, pygame.Color(SOLAR_CELL), (14, 14, 14, 255))
        mint = pygame.mask.from_threshold(scene, pygame.Color(MINT_GLASS), (18, 18, 18, 255))
        peach = pygame.mask.from_threshold(scene, pygame.Color(PEACH_GLASS), (16, 16, 16, 255))
        tan_roof = pygame.mask.from_threshold(scene, pygame.Color(TAN_ROOF), (12, 12, 12, 255))
        aud_roof = pygame.mask.from_threshold(scene, pygame.Color(AUD_ROOF), (12, 12, 12, 255))
        conc = pygame.mask.from_threshold(scene, pygame.Color(CONC_MAIN), (14, 14, 14, 255))
        lawn = pygame.mask.from_threshold(scene, pygame.Color(LAWN_MID), (16, 16, 16, 255))
        timber = pygame.mask.from_threshold(scene, pygame.Color(WOOD_DECK), (14, 14, 14, 255))

        # SE corner vertical charcoal signboard「國立清華大學 竹師教育學院」+ white glyphs.
        se_corner = scene.subsurface((12, headroom + 145, 24, 100))
        sign_panel = pygame.mask.from_threshold(se_corner, pygame.Color(SIGN_BG), (10, 10, 10, 255))
        sign_text = pygame.mask.from_threshold(se_corner, pygame.Color(SIGN_TEXT), (4, 4, 4, 255))

        self.assertGreater(crimson_gate.count(), 4500)
        self.assertGreater(brick.count(), 2500)
        self.assertGreater(solar.count(), 7000)
        self.assertGreater(sign_panel.count(), 200)
        self.assertGreater(sign_text.count(), 40)
        self.assertGreater(mint.count(), 350)
        self.assertGreater(peach.count(), 80)
        self.assertGreater(tan_roof.count(), 3000)
        self.assertGreater(aud_roof.count(), 1500)
        self.assertGreater(conc.count(), 6000)
        self.assertGreater(lawn.count(), 900)
        self.assertGreater(timber.count(), 350)

    def test_walkers_in_front_of_east_north_and_west_facades_stay_unoccluded(self):
        props = building_props(self.edu)
        for local_pt in (
            (50, 320),    # In front of SE/East facade
            (150, 440),   # In front of lower East wing
            (225, 505),   # In front of NE corner
            (315, 455),   # In front of North stair vestibule
            (375, 385),   # In front of NW crimson pillar
            (395, 250),   # In front of 2.5F terracotta auditorium
        ):
            world_pt = pygame.Vector2(self.edu.bounds.topleft) + pygame.Vector2(local_pt) / ART_SCALE
            actor = pygame.Rect(0, 0, 12, 22)
            actor.midbottom = (round(world_pt.x * ART_SCALE), round(world_pt.y * ART_SCALE))
            for prop in props:
                if prop.depth > world_pt.y:
                    clipped = prop.rect.clip(actor)
                    if clipped:
                        sub = clipped.move(-prop.rect.x, -prop.rect.y)
                        self.assertFalse(prop.image.subsurface(sub).get_bounding_rect())

    def test_shifted_and_reversed_rings_render_identically(self):
        first, second = self.edu.polygons
        shifted_a = tuple(reversed(first[7:] + first[:7]))
        shifted_b = tuple(reversed(second[3:] + second[:3]))
        reordered = replace(self.edu, polygons=(shifted_b, shifted_a))
        scene_a, _, _, _ = self.render(self.edu)
        scene_b, _, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(scene_a, "RGBA"),
            pygame.image.tobytes(scene_b, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        outer, hole = sorted(self.edu.polygons, key=len, reverse=True)
        moved = tuple(
            (x + 14, y) if i == 0 else (x, y) for i, (x, y) in enumerate(outer)
        )
        altered = replace(self.edu, polygons=(moved, hole))
        props = building_props(altered)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
        self.assertIn("building-roof", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
