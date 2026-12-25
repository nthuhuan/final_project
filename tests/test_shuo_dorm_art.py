"""Regression tests for 碩齋's custom bent boomerang pixel exterior."""
from dataclasses import replace
import os
from pathlib import Path
from random import Random
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.plan_canvas import tone
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.shuo_dorm_art import (
    AC,
    FIRE_RED,
    FRAME,
    GRID_PANEL_LIGHT,
    HEIGHT,
    LAP,
    OUTLINE,
    PAYPHONE,
    PENTHOUSE_H,
    PORTICO_TOP,
    ROOF_CREAM,
    ROOF_CREAM_LIGHT,
    ROOF_DARK,
    SHED_H,
    SHED_OUTLINE,
    SIGN_BROWN,
    STRIPE_BLUE,
    STRIPE_RED,
    TANK_LIGHT,
    TILE,
    WOOD_PLAQUE,
    _canonical,
    _west_wing_front,
    shuo_dorm_props,
)

MARGIN = 36
TOP = HEIGHT + PENTHOUSE_H + 36


class ShuoDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "碩齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft) * ART_SCALE
        cls.footprint = _native_mask(cls.dorm.mask)
        cls.props = building_props(cls.dorm)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=0.25)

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
        return pygame.mask.from_threshold(scene, pygame.Color(color), (3, 3, 3, 255))

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props},
                         {("building", self.dorm.id)})

    def test_outline_and_drying_shed_are_recognised(self):
        matched = _canonical(_rings(self.dorm))
        self.assertIsNotNone(matched)
        main_ring, shed_ring = matched
        self.assertEqual(len(main_ring), len(OUTLINE))
        self.assertEqual(len(shed_ring), len(SHED_OUTLINE))

    def test_roofs_cover_the_exact_footprint_without_holes(self):
        covered = pygame.Mask(self.footprint.get_size())
        seen_heights = set()
        expected = {HEIGHT, SHED_H}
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

    def test_main_wall_columns_never_paint_over_the_main_roof(self):
        main_roof = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                height = round(prop.depth * ART_SCALE) - prop.rect.bottom
                if height == HEIGHT:
                    main_roof.draw(
                        pygame.mask.from_surface(prop.image),
                        (prop.rect.x - round(self.origin.x),
                         prop.rect.y - round(self.origin.y) + HEIGHT),
                    )
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreaterEqual(len(columns), 100)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            # Only walls in front of the 5F main building must stay clear of its roof;
            # the 1F shed behind the West Wing sorts strictly behind the main roof.
            if prop.depth * ART_SCALE > self.origin.y + 110:
                at = round(self.origin.x) - prop.rect.x, round(self.origin.y) - HEIGHT - prop.rect.y
                self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(main_roof, at), 0)

    def test_west_wing_front_matches_photographed_grid_and_portico(self):
        wall, (p0, p1) = _west_wing_front(170, Random(1))
        self.assertEqual(wall.get_size(), (170, HEIGHT + LAP))
        # Open 1F-2F portico below the 2F canopy slab, solid ribbon windows above.
        middle = (p0 + p1) // 2
        self.assertEqual(wall.get_at((middle, HEIGHT - 6 + LAP)).a, 0)
        self.assertEqual(wall.get_at((middle, PORTICO_TOP - 4 + LAP)).a, 255)
        # Red fire standpipe runs west (right) of the entrance portico.
        fire_pixels = [
            x for x in range(170)
            if wall.get_at((x, HEIGHT - 3 + LAP))[:3] == pygame.Color(FIRE_RED)[:3]
        ]
        self.assertTrue(fire_pixels)
        self.assertGreater(min(fire_pixels), p1)

    def test_photographed_features_are_rendered(self):
        for color, least in (
            (TILE, 1400),
            (tone(TILE, 0.92), 2500),
            (FRAME, 800),
            (AC, 100),
            (tone(AC, 0.92), 300),
            (ROOF_DARK, 4500),
            (ROOF_CREAM, 600),
            (ROOF_CREAM_LIGHT, 900),
            (GRID_PANEL_LIGHT, 300),
            (TANK_LIGHT, 8),
            (tone(FIRE_RED, 0.92), 20),
            (STRIPE_RED, 4),
            (STRIPE_BLUE, 4),
            (SIGN_BROWN, 3),
            (WOOD_PLAQUE, 2),
            (PAYPHONE, 2),
        ):
            with self.subTest(color=color):
                self.assertGreater(self.mask(color).count(), least)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Steps, ramp and parked bicycles never reach where a walker stands."""
        reach = pygame.Mask(self.scene.get_size())
        reach.draw(self.footprint, (MARGIN, TOP))
        ink = pygame.mask.from_surface(self.scene)
        w, h = self.footprint.get_size()
        for x in range(MARGIN, MARGIN + w):
            column = [y for y in range(self.scene.get_height()) if ink.get_at((x, y))]
            foot = [y for y in range(TOP, TOP + h) if reach.get_at((x, y))]
            if column and foot:
                self.assertLess(max(column) - max(foot), Player.RADIUS * ART_SCALE)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.dorm.bounds.inflate(80, 80)
        background = self.renderer._region(view)

        v10, v11 = pygame.Vector2(OUTLINE[10]), pygame.Vector2(OUTLINE[11])
        v16, v17 = pygame.Vector2(OUTLINE[16]), pygame.Vector2(OUTLINE[17])
        # No prop of 碩齋 itself may sort in front of a walker along either facade.
        for label, a, b in (("se-wing", v10, v11), ("west-wing", v16, v17)):
            out = (b - a).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 2)
            for along in (0.15, 0.35, 0.55, 0.75, 0.9):
                with self.subTest(depth_check=label, along=along):
                    feet = a.lerp(b, along) + out + self.origin
                    walker_rect = pygame.Rect(round(feet.x) - 10, round(feet.y) - 24, 20, 24)
                    blocking = [p for p in self.props
                                if p.depth > feet.y / ART_SCALE and p.rect.colliderect(walker_rect)]
                    self.assertEqual(blocking, [])

        # On the clear paved plaza before the West Wing (free of foreground trees),
        # the full campus render keeps the walker pixel-for-pixel unoccluded.
        out = (v17 - v16).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 3)
        for along in (0.68, 0.78, 0.88):
            with self.subTest(plaza_along=along):
                feet = v16.lerp(v17, along) + out + self.origin
                pos = feet.x / ART_SCALE, feet.y / ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0] - view.x) * ART_SCALE,
                    (pos[1] - view.y) * ART_SCALE,
                )))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        # Walker standing behind the West Wing triggers building fading.
        v0, v1 = pygame.Vector2(OUTLINE[0]), pygame.Vector2(OUTLINE[1])
        behind_feet = v0.lerp(v1, 0.35) + pygame.Vector2(-10, -16) + self.origin
        behind = behind_feet.x / ART_SCALE, behind_feet.y / ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        faded = self.renderer._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(faded, "RGB"))

    def test_shifted_reversed_and_swapped_paths_render_identically(self):
        r0, r1 = self.dorm.polygons
        reordered = (
            (r1[2:] + r1[:2])[::-1],
            (r0[5:] + r0[:5])[::-1],
        )
        other = replace(self.dorm, polygons=reordered)
        self.assertEqual(
            pygame.image.tobytes(self.scene, "RGBA"),
            pygame.image.tobytes(self.render(building_props(other)), "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        r0, r1 = self.dorm.polygons
        moved = tuple((x + 6, y) if i == 0 else (x, y) for i, (x, y) in enumerate(r0))
        for polygons in ((moved, r1), (r0[:-1], r1), (r0,)):
            other = replace(self.dorm, polygons=polygons)
            self.assertEqual(shuo_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
