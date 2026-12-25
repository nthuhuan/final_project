"""Regression tests for 雅齋's custom C.Y. Lee courtyard pixel exterior."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.ya_dorm_art import (
    AC,
    AMBER,
    CANOPY_LIT,
    CANOPY_SHADE,
    DOME_BASE,
    DOME_LIGHT,
    EAVE_DARK,
    HALL_H,
    MAIN_H,
    OUTER_H,
    OUTLINE,
    PAVILION_H,
    SHAFT,
    STONE_BASE,
    STONE_GROUT,
    TOWER_H,
    TOWER_ROOF,
    VENT_WHITE,
    WALL,
    _canonical,
    ya_dorm_props,
)

MARGIN = 36
TOP = TOWER_H + 36


class YaDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "雅齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft) * ART_SCALE
        cls.footprint = _native_mask(cls.dorm.mask)
        cls.props = building_props(cls.dorm)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite props in depth order with the footprint at (MARGIN, TOP)."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w + 2 * MARGIN, h + TOP + MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(
                MARGIN - round(cls.origin.x), TOP - round(cls.origin.y)))
        return scene

    def mask(self, color, area=None):
        scene = self.scene if area is None else self.scene.subsurface(area)
        return pygame.mask.from_threshold(scene, pygame.Color(color), (2, 2, 2, 255))

    def at(self, x, d, z=0):
        """Scene position of a plan point measured from vertex 3 (SE corner)."""
        v0, v3, v4 = (pygame.Vector2(OUTLINE[i]) for i in (0, 3, 4))
        ex = (v4 - v3).normalize()
        ed = (v0 - v3).normalize()
        return v3 + ex * x + ed * d + pygame.Vector2(MARGIN, TOP - z)

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props},
                         {("building", self.dorm.id)})

    def test_outline_is_recognised(self):
        ring = _canonical(_rings(self.dorm))
        self.assertIsNotNone(ring)
        self.assertEqual(len(ring), len(OUTLINE))

    def test_roofs_cover_the_exact_footprint_without_holes(self):
        covered = pygame.Mask(self.footprint.get_size())
        seen_heights = set()
        expected = {HALL_H, OUTER_H, PAVILION_H, MAIN_H, TOWER_H}
        for prop in self.props:
            if prop.kind != "building-roof":
                continue
            height = round(prop.depth * ART_SCALE) - prop.rect.bottom
            self.assertIn(height, expected)
            seen_heights.add(height)
            covered.draw(
                pygame.mask.from_surface(prop.image),
                (prop.rect.x - round(self.origin.x),
                 prop.rect.y - round(self.origin.y) + height),
            )
        self.assertEqual(seen_heights, expected)
        self.assertEqual(covered.count(), self.footprint.count())
        self.assertEqual(covered.overlap_area(self.footprint, (0, 0)),
                         self.footprint.count())

    def test_multi_level_heights_follow_real_massing(self):
        self.assertLess(HALL_H, OUTER_H)
        self.assertLess(OUTER_H, PAVILION_H)
        self.assertLess(PAVILION_H, MAIN_H)
        self.assertLess(MAIN_H, TOWER_H)

    def test_photographed_features_are_rendered(self):
        for color, least in (
            (WALL, 1800),
            (EAVE_DARK, 800),
            (STONE_BASE, 200),
            (STONE_GROUT, 80),
            (AC, 120),
            (TOWER_ROOF, 1200),
            (SHAFT, 700),
            (DOME_BASE, 250),
            (DOME_LIGHT, 120),
            (CANOPY_LIT, 200),
            (CANOPY_SHADE, 150),
            (AMBER, 50),
            (VENT_WHITE, 25),
        ):
            with self.subTest(color=color):
                self.assertGreater(self.mask(color).count(), least)

    def test_signature_fixtures_stand_in_their_photographed_zones(self):
        # 3x6 cream-white dome skylight on the recessed 2F central hall roof.
        dome_center = self.at(121, 121, HALL_H + 5)
        dome_box = pygame.Rect(round(dome_center.x) - 24, round(dome_center.y) - 24, 48, 48)
        self.assertGreater(self.mask(DOME_LIGHT, dome_box).count(), 80)

        # Reddish-brown 5F double-pitched drying canopy between SE & SW towers.
        canopy_center = self.at(36, 83, MAIN_H + 6)
        canopy_box = pygame.Rect(round(canopy_center.x) - 24, round(canopy_center.y) - 20, 48, 40)
        self.assertGreater(self.mask(CANOPY_LIT, canopy_box).count(), 150)

        # Prominent white rooftop tank on the East 5F wing.
        tank_center = self.at(146, 34, MAIN_H + 2)
        tank_box = pygame.Rect(round(tank_center.x) - 8, round(tank_center.y) - 8, 16, 16)
        self.assertGreater(self.mask(VENT_WHITE, tank_box).count(), 15)

        # White circular vent inside the SE upturned-eave tower's dark shaft.
        se_vent = self.at(21, 38, TOWER_H)
        se_box = pygame.Rect(round(se_vent.x) - 8, round(se_vent.y) - 8, 16, 16)
        self.assertGreater(self.mask(VENT_WHITE, se_box).count(), 10)

    def test_stepped_north_parapet_has_no_hairline_gaps(self):
        # Sample right along the stepped inner North 5F wall top; every pixel
        # must be opaque (no background bleeding through diagonal staircases).
        for d in range(100, 184, 4):
            p = self.at(215.5, d, MAIN_H)
            alpha = self.scene.get_at((round(p.x), round(p.y))).a
            self.assertEqual(alpha, 255, f"transparent seam at d={d}")

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        renderer = CampusRenderer(self.campus, occluder_opacity=0.25)
        scaled = renderer._scale_actor(walker)
        view = self.dorm.bounds.inflate(80, 80)
        background = renderer._region(view)

        v0, v3, v4 = (pygame.Vector2(OUTLINE[i]) for i in (0, 3, 4))
        v10, v11 = (pygame.Vector2(OUTLINE[i]) for i in (10, 11))
        for label, a, b in (("east-spine", v3, v4), ("north-wing", v10, v11)):
            with self.subTest(side=label):
                outward = (b - a).normalize().rotate(90)
                feet = a.lerp(b, 0.5) + outward * 14 + self.origin
                pos = feet.x / ART_SCALE, feet.y / ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0] - view.x) * ART_SCALE,
                    (pos[1] - view.y) * ART_SCALE,
                )))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        # Walker standing behind the real-south entrance edge (0->3) triggers fading.
        behind_feet = v0.lerp(v3, 0.5) + (v3 - v0).normalize().rotate(90) * 12 + self.origin
        behind = behind_feet.x / ART_SCALE, behind_feet.y / ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        faded = renderer._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(faded, "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[7:] + ring[:7])[::-1],))
        self.assertEqual(
            pygame.image.tobytes(self.scene, "RGBA"),
            pygame.image.tobytes(self.render(building_props(other)), "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.dorm.polygons
        moved = tuple((x + 5, y) if i == 0 else (x, y)
                      for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.dorm, polygons=polygons)
            self.assertEqual(ya_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
