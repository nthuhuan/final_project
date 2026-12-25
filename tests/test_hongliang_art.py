"""Regression tests for 宏亮美術館's custom stepped three-box pixel exterior."""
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
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.hongliang_art import (
    BRICK_BASE,
    BRICK_H,
    CENTER_H,
    CONC_BASE,
    DRUM_BASE,
    GALLERY_WARM,
    MAX_H,
    MULLION,
    NORTH_H,
    OUTLINE,
    PENT_RISE,
    PENT_TOP,
    ROOF_WHITE,
    SAW_GLASS,
    SKYLIGHT_DOME,
    SOUTH_H,
    TURF_BASE,
    WELL_FLOOR,
    WEST_H,
    ZINC_BASE,
    _axes,
    _canonical,
    _partition_masks,
    hongliang_props,
)
from nthu_quest.plan_canvas import tone
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt


class HongliangArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.museum = next(
            s for s in cls.campus.render_shapes
            if s.kind == "buildings" and s.name == "宏亮美術館"
        )
        cls.origin = pygame.Vector2(cls.museum.bounds.topleft) * ART_SCALE
        cls.footprint = _native_mask(cls.museum.mask)
        cls.canonical = _canonical(_rings(cls.museum))
        cls.props = building_props(cls.museum)
        cls.scene, cls.coverage, cls.headroom = cls.render(cls.museum, cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=0.25)

    @classmethod
    def render(cls, shape, props=None):
        """Composite props in depth order, asserting zero pixel overlap."""
        if props is None:
            props = building_props(shape)
        footprint = _native_mask(shape.mask)
        w, h = footprint.get_size()
        headroom = MAX_H + 20
        scene = pygame.Surface((w + 16, h + headroom + 16), pygame.SRCALPHA)
        coverage = pygame.Mask(scene.get_size())
        origin = pygame.Vector2(shape.bounds.topleft) * ART_SCALE
        for p in sorted(props, key=lambda item: item.depth):
            pos = (
                p.rect.x - round(origin.x) + 8,
                p.rect.y - round(origin.y) + headroom,
            )
            ink = pygame.mask.from_surface(p.image)
            if coverage.overlap(ink, pos) is not None:
                raise AssertionError("Overlapping museum props would double-darken under fade")
            coverage.draw(ink, pos)
            scene.blit(p.image, pos)
        return scene, coverage, headroom

    def mask(self, color, tol=4):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (tol, tol, tol, 255))

    def test_every_piece_belongs_to_the_building_within_depth_bounds(self):
        self.assertTrue(self.props)
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.museum.id)})
        self.assertEqual({p.kind for p in self.props}, {"building-wall", "building-roof"})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in self.props if p.kind == kind}), 20)
        for prop in self.props:
            self.assertLessEqual(self.museum.bounds.top, prop.depth)
            self.assertLessEqual(prop.depth, self.museum.bounds.bottom)

    def test_outline_and_seven_zone_partition_cover_exact_footprint(self):
        self.assertIsNotNone(self.canonical)
        self.assertEqual(len(self.canonical), len(OUTLINE))
        parts = _partition_masks(self.footprint, self.canonical)
        self.assertEqual(len(parts), 7)
        union = pygame.Mask(self.footprint.get_size())
        for part in parts:
            self.assertGreater(part.count(), 0)
            self.assertEqual(union.overlap_area(part, (0, 0)), 0)
            union.draw(part, (0, 0))
        self.assertEqual(union.count(), self.footprint.count())
        self.assertEqual(union.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_stepped_heights_penthouse_and_complete_coverage(self):
        original = self.museum.mask.copy()
        self.assertEqual(
            self.coverage.overlap_area(self.footprint, (8, self.headroom)),
            self.footprint.count(),
        )
        self.assertEqual(self.museum.mask.count(), original.count())

        origin_uv, axis_w, axis_n = _axes(self.canonical)
        # Verify South Box top edge sits at SOUTH_H and West Pavilion at WEST_H.
        def check_roof_z(u, v, expected_z):
            p = origin_uv + axis_w * u + axis_n * v
            px, py = round(p.x) + 8, round(p.y) + self.headroom - expected_z
            self.assertGreater(self.scene.get_at((px, py)).a, 0)

        check_roof_z(66, 28, SOUTH_H)
        check_roof_z(72, 130, CENTER_H)
        check_roof_z(136, 114, WEST_H)
        check_roof_z(75, 255, NORTH_H)
        check_roof_z(14, 310, BRICK_H)

        # Raised white stair/elevator core penthouse rises PENT_RISE above CENTER_H.
        pent_pt = origin_uv + axis_w * 17 + axis_n * 90
        px, py = round(pent_pt.x) + 8, round(pent_pt.y) + self.headroom - CENTER_H - PENT_RISE
        self.assertGreater(self.scene.get_at((px, py)).a, 0)
        self.assertEqual(self.scene.get_at((px, py))[:3], pygame.Color(PENT_TOP)[:3])

    def test_signature_architectural_features_survive_depth_sorting(self):
        for color, tol, least in (
            (tone(ZINC_BASE, 0.93), 10, 900),    # North & South titanium-zinc standing-seam walls.
            (tone(CONC_BASE, 0.93), 10, 600),    # Center & West fair-faced concrete formwork walls.
            (tone(DRUM_BASE, 0.93), 12, 20),     # Cylindrical exposed concrete core drum.
            (tone(BRICK_BASE, 0.93), 12, 60),    # NE 1-story terracotta red-brick wing.
            (tone(MULLION, 0.93), 10, 250),      # Dark charcoal mullions & V-columns.
            (tone(GALLERY_WARM, 0.93), 14, 40),  # Warm interior museum lobby & café light.
            (ROOF_WHITE, 10, 8000),              # Bright white flat roofs & parapets.
            (TURF_BASE, 14, 4500),               # Center Box & NE wing planted green sedum roofs.
            (SAW_GLASS, 12, 400),                # South Box 5 parallel sawtooth skylight troughs.
            (SKYLIGHT_DOME, 16, 12),             # Center Box circular white skylight dome.
            (WELL_FLOOR, 12, 450),               # North Box recessed East mechanical louver well.
            (PENT_TOP, 10, 200),                 # Center Box raised white core penthouse.
        ):
            with self.subTest(color=color):
                self.assertGreater(self.mask(color, tol=tol).count(), least)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.museum.bounds.inflate(80, 80)
        background = self.renderer._region(view)

        # Unobstructed front edges facing the camera stay completely behind a walker.
        for label, i0, i1, alongs in (
            ("brick-north", 7, 8, (0.25, 0.55, 0.8)),
            ("north-front", 9, 10, (0.25, 0.55, 0.8)),
            ("west-pavilion", 15, 16, (0.55, 0.8)),
        ):
            a, b = self.canonical[i0], self.canonical[i1]
            out = (b - a).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 2)
            for along in alongs:
                with self.subTest(edge=label, along=along):
                    feet = a.lerp(b, along) + out + self.origin
                    walker_rect = pygame.Rect(round(feet.x) - 10, round(feet.y) - 24, 20, 24)
                    blocking = [
                        p for p in self.props
                        if p.depth > feet.y / ART_SCALE and p.rect.colliderect(walker_rect)
                    ]
                    self.assertEqual(blocking, [])

        # Clear lawn in front of North hero facade renders walker pixel-for-pixel unoccluded.
        a, b = self.canonical[9], self.canonical[10]
        out = (b - a).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 4)
        for along in (0.25, 0.5, 0.75):
            with self.subTest(campus_front=along):
                feet = a.lerp(b, along) + out + self.origin
                pos = feet.x / ART_SCALE, feet.y / ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0] - view.x) * ART_SCALE,
                    (pos[1] - view.y) * ART_SCALE,
                )))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(
                    pygame.image.tobytes(frame, "RGB"),
                    pygame.image.tobytes(expected, "RGB"),
                )

        # Walker standing behind the South end triggers occluder fading.
        far = self.canonical[0].lerp(self.canonical[21], 0.5) + pygame.Vector2(0, -10) + self.origin
        behind = far.x / ART_SCALE, far.y / ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        faded = self.renderer._region(view, behind, walker)
        self.assertNotEqual(
            pygame.image.tobytes(opaque, "RGB"),
            pygame.image.tobytes(faded, "RGB"),
        )

    def test_shifted_and_reversed_rings_render_identically(self):
        (ring,) = self.museum.polygons
        reordered = replace(self.museum, polygons=(tuple(reversed(ring[5:] + ring[:5])),))
        other_scene, _, _ = self.render(reordered)
        self.assertEqual(
            pygame.image.tobytes(self.scene, "RGBA"),
            pygame.image.tobytes(other_scene, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.museum.polygons
        moved = tuple((x + 8, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],), (ring, ring)):
            altered = replace(self.museum, polygons=polygons)
            self.assertEqual(hongliang_props(altered, _rings(altered), self.footprint), [])
            fallback = building_props(altered)
            self.assertTrue(fallback)
            self.assertIn("building-wall", {p.kind for p in fallback})
            self.assertIn("building-roof", {p.kind for p in fallback})


if __name__ == "__main__":
    unittest.main()
