"""Regression tests for 學人宿舍's custom four-wing seven-storey pixel exterior."""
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
from nthu_quest.buildings.faculty_dorm_art import (
    AC,
    BAND_WHITE,
    BASE_BRICK,
    CAGE,
    COLUMN,
    COPING,
    CREAM,
    GAS_YELLOW,
    HEIGHT,
    LAP,
    LOUVER,
    MAROON,
    OUTLINE,
    PENT_CAP,
    PENT_FRONT,
    PENT_SIDE,
    PENTHOUSE_H,
    RAIL,
    ROOF_DECK,
    ROOF_SHADOW,
    SHRUB,
    TERRA,
    VENT,
    WIN_FRAME,
    _canonical,
    _nne_spine_wall,
    _wing_a_west_wall,
    faculty_dorm_props,
)
from nthu_quest.plan_canvas import tone
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 36
TOP = HEIGHT + PENTHOUSE_H + 36


class FacultyDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "學人宿舍")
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

    def test_outline_is_recognised(self):
        matched = _canonical(_rings(self.dorm))
        self.assertIsNotNone(matched)
        self.assertEqual(len(matched), len(OUTLINE))

    def test_roof_covers_the_exact_footprint_without_holes(self):
        covered = pygame.Mask(self.footprint.get_size())
        roof_props = [p for p in self.props if p.kind == "building-roof"]
        self.assertTrue(roof_props)
        for prop in roof_props:
            height = round(prop.depth * ART_SCALE) - prop.rect.bottom
            self.assertEqual(height, HEIGHT)
            covered.draw(
                pygame.mask.from_surface(prop.image),
                (prop.rect.x - round(self.origin.x),
                 prop.rect.y - round(self.origin.y) + HEIGHT),
            )
        self.assertEqual(covered.count(), self.footprint.count())
        self.assertEqual(covered.overlap_area(self.footprint, (0, 0)),
                         self.footprint.count())

    def test_wall_columns_never_paint_over_the_roof(self):
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreaterEqual(len(columns), 80)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            at = round(self.origin.x) - prop.rect.x, round(self.origin.y) - HEIGHT - prop.rect.y
            self.assertEqual(
                pygame.mask.from_surface(prop.image).overlap_area(self.footprint, at),
                0,
            )

    def test_elevations_match_photographed_tiers_and_porch(self):
        spine = _nne_spine_wall(280, Random(1))
        self.assertEqual(spine.get_size(), (280, HEIGHT + LAP))
        # 7F cream crown sits above 2F-6F terracotta/maroon bands and 1F dark-brown base.
        cream_row = [spine.get_at((x, LAP + 7))[:3] for x in range(280)]
        self.assertIn(pygame.Color(CREAM)[:3], cream_row)
        band_row = [spine.get_at((x, LAP + 20))[:3] for x in range(280)]
        self.assertIn(pygame.Color(BAND_WHITE)[:3], band_row)
        base_row = [spine.get_at((x, LAP + HEIGHT - 4))[:3] for x in range(280)]
        self.assertIn(pygame.Color(BASE_BRICK)[:3], base_row)

        west = _wing_a_west_wall(25, Random(1))
        self.assertEqual(west.get_size(), (25, HEIGHT + LAP))
        # Wing A west end includes the round white column in the 1F shaded porch.
        col_pixels = [
            x for x in range(25)
            if west.get_at((x, LAP + HEIGHT - 4))[:3] == pygame.Color(COLUMN)[:3]
        ]
        self.assertTrue(col_pixels)

    def test_photographed_features_are_rendered(self):
        for color, least in (
            (tone(BASE_BRICK, 0.94), 500),
            (tone(TERRA, 0.94), 2000),
            (tone(MAROON, 0.94), 900),
            (tone(BAND_WHITE, 0.94), 600),
            (tone(CREAM, 0.94), 1000),
            (tone(WIN_FRAME, 0.94), 1200),
            (tone(LOUVER, 0.94), 150),
            (tone(AC, 0.94), 40),
            (tone(GAS_YELLOW, 0.94), 80),
            (tone(CAGE, 0.84), 60),
            (tone(COLUMN, 0.84), 8),
            (RAIL, 20),
            (ROOF_DECK, 9000),
            (COPING, 2200),
            (ROOF_SHADOW, 100),
            (PENT_FRONT, 700),
            (PENT_SIDE, 400),
            (PENT_CAP, 700),
            (VENT, 25),
            (SHRUB, 40),
        ):
            with self.subTest(color=color):
                self.assertGreater(self.mask(color).count(), least)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Base shrubs never reach where a walker stands."""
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
        view = self.dorm.bounds.inflate(90, 90)
        background = self.renderer._region(view)

        v31, v32 = pygame.Vector2(OUTLINE[31]), pygame.Vector2(OUTLINE[32])
        v33, v34 = pygame.Vector2(OUTLINE[33]), pygame.Vector2(OUTLINE[34])
        v35 = pygame.Vector2(OUTLINE[35])

        # No prop of 學人宿舍 itself may sort in front of a walker along any visible front edge.
        for label, a, b in (
            ("east-end", v31, v32),
            ("nne-spine", v32, v33),
            ("wing-a-chamfer", v33, v34),
            ("wing-a-west", v34, v35),
        ):
            out = (b - a).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 2)
            for along in (0.15, 0.35, 0.55, 0.75, 0.9):
                with self.subTest(depth_check=label, along=along):
                    feet = a.lerp(b, along) + out + self.origin
                    walker_rect = pygame.Rect(round(feet.x) - 10, round(feet.y) - 24, 20, 24)
                    blocking = [p for p in self.props
                                if p.depth > feet.y / ART_SCALE and p.rect.colliderect(walker_rect)]
                    self.assertEqual(blocking, [])

        # On the clear paved path before the east end & Wing A corner, the full
        # campus render keeps the walker pixel-for-pixel unoccluded.
        out = (v35 - v34).normalize().rotate(90) * (Player.RADIUS * ART_SCALE + 3)
        for along in (0.35, 0.55, 0.75):
            with self.subTest(path_along=along):
                feet = v34.lerp(v35, along) + out + self.origin
                pos = feet.x / ART_SCALE, feet.y / ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0] - view.x) * ART_SCALE,
                    (pos[1] - view.y) * ART_SCALE,
                )))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        # Walker standing behind the building triggers occluder fading.
        v10, v11 = pygame.Vector2(OUTLINE[10]), pygame.Vector2(OUTLINE[11])
        behind_feet = v10.lerp(v11, 0.5) + pygame.Vector2(-8, -14) + self.origin
        behind = behind_feet.x / ART_SCALE, behind_feet.y / ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        faded = self.renderer._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(faded, "RGB"))

    def test_shifted_and_reversed_path_renders_identically(self):
        ring = self.dorm.polygons[0]
        reordered = ((ring[11:] + ring[:11])[::-1],)
        other = replace(self.dorm, polygons=reordered)
        self.assertEqual(
            pygame.image.tobytes(self.scene, "RGBA"),
            pygame.image.tobytes(self.render(building_props(other)), "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.dorm.polygons[0]
        moved = tuple((x + 6, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],), (ring, ring)):
            other = replace(self.dorm, polygons=polygons)
            self.assertEqual(faculty_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
