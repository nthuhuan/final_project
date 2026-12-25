"""Regression tests for 醫輔大樓's custom 2-storey pixel-art exterior renderer."""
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
from nthu_quest.buildings.health_center_art import (
    BRICK,
    BRICK_GROUT,
    CHEEK_STONE,
    CONC,
    CONE_ORANGE,
    CROSS_RED,
    HEIGHT,
    PARKING_BLUE,
    PAVER,
    PEDIMENT_SHADE,
    PEDIMENT_SUN,
    PENT_ROOF,
    PIER_STONE,
    PIPE_RAIL,
    RAIL_BLACK,
    SHRUB_RED,
    SIGN_BG,
    STEEL,
    _canonical,
    _tone,
)
from nthu_quest.player_art import PlayerArt

MARGIN_L = 40
MARGIN_R = 24
TOP = HEIGHT + 24
MARGIN_B = 20


class HealthCenterArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.building = next(s for s in cls.campus.render_shapes if s.name == "醫輔大樓")
        cls.origin = pygame.Vector2(cls.building.bounds.topleft) * ART_SCALE
        cls.ring = _canonical(_rings(cls.building))
        cls.props = building_props(cls.building)
        cls.scene, cls.roof = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite props in depth order on a canvas whose (MARGIN_L, TOP) is
        the footprint's top-left corner at ground level; also return the mask
        of footprint pixels covered by raised roof strips."""
        assert {p.occluder_id for p in props} == {("building", cls.building.id)}
        footprint = _native_mask(cls.building.mask)
        roof = pygame.Mask(footprint.get_size())
        w, h = footprint.get_size()
        scene = pygame.Surface((w + MARGIN_L + MARGIN_R, h + TOP + MARGIN_B), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(MARGIN_L - round(cls.origin.x), TOP - round(cls.origin.y))
            if prop.kind == "building-roof":
                assert prop.rect.bottom + HEIGHT == round(prop.depth * ART_SCALE)
                roof.draw(
                    pygame.mask.from_surface(prop.image),
                    pos.move(-MARGIN_L, HEIGHT - TOP).topleft,
                )
            scene.blit(prop.image, pos)
        return scene, roof

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))

    def test_outline_is_recognised_with_west_front_and_south_end(self):
        self.assertIsNotNone(self.ring)
        nw, sw, se, ne = self.ring
        # West (ESE) front face runs nearly North-South facing West-Southwest.
        west_edge = sw - nw
        west_normal = pygame.Vector2(-west_edge.y, west_edge.x)
        self.assertLess(west_normal.x, 0)
        self.assertGreater(west_normal.y, 0)
        # South (NNE) short end runs left to right facing South.
        south_edge = se - sw
        south_normal = pygame.Vector2(-south_edge.y, south_edge.x)
        self.assertGreater(south_normal.y, 0)
        self.assertGreater(west_edge.length(), south_edge.length() * 2.5)

    def test_roof_covers_exact_svg_footprint_at_two_storey_height(self):
        footprint = _native_mask(self.building.mask)
        self.assertEqual(self.roof.count(), footprint.count())
        self.assertEqual(self.roof.overlap_area(footprint, (0, 0)), footprint.count())

    def test_south_wall_strips_never_paint_over_the_raised_roof(self):
        nw, sw, se, _ = self.ring
        south_strips = [
            p
            for p in self.props
            if p.kind == "building-wall"
            and p.rect.width <= 4
            and p.rect.left >= round(self.origin.x + sw.x) - 1
            and p.rect.bottom >= round(self.origin.y + sw.y) - 6
        ]
        self.assertGreaterEqual(len(south_strips), 12)
        for prop in south_strips:
            wall = pygame.mask.from_surface(prop.image)
            at = (
                round(self.origin.x) - prop.rect.x,
                round(self.origin.y) - HEIGHT - prop.rect.y,
            )
            self.assertEqual(wall.overlap_area(self.roof, at), 0)

    def test_signature_architectural_features_are_rendered(self):
        # South facade dusty salmon-terracotta vertical finger-bricks & off-white concrete bays.
        brick_px = self.pixels(_tone(BRICK, 0.98)).count() + self.pixels(_tone(BRICK_GROUT, 0.98)).count()
        self.assertGreater(brick_px, 450)
        self.assertGreater(self.pixels(_tone(CONC, 0.98)).count(), 300)
        # Bay 7 orange-red medical cross emblem on the West parapet.
        self.assertGreaterEqual(self.pixels(CROSS_RED).count(), 6)
        # Bay 5 classical gabled portico (pitched skylight slopes & stone piers).
        self.assertGreater(self.pixels(PEDIMENT_SUN).count(), 12)
        self.assertGreater(self.pixels(PEDIMENT_SHADE).count(), 40)
        self.assertGreaterEqual(self.pixels(PIER_STONE).count(), 6)
        # Bay 7 dark steel-and-glass clinic canopy & washed-stone cheek walls.
        self.assertGreater(self.pixels(STEEL).count(), 35)
        self.assertGreater(self.pixels(CHEEK_STONE).count(), 15)
        # 2025 wheelchair ramp black handrails, orange cone, blue parking stall & red brick forecourt.
        self.assertGreater(self.pixels(RAIL_BLACK).count(), 15)
        self.assertGreaterEqual(self.pixels(CONE_ORANGE).count(), 4)
        self.assertGreater(self.pixels(PARKING_BLUE).count(), 80)
        self.assertGreater(self.pixels(PAVER).count(), 800)
        # SSW corner charcoal signboard & Bays 8-9 croton/photinia hedge.
        self.assertGreater(self.pixels(SIGN_BG).count(), 30)
        self.assertGreaterEqual(self.pixels(SHRUB_RED).count(), 6)
        # Rooftop white sloped stairwell shelter & continuous parapet pipe railing.
        self.assertGreater(self.pixels(PENT_ROOF).count(), 300)
        self.assertGreater(self.pixels(PIPE_RAIL).count(), 350)

    def test_forecourt_stays_clear_of_adjacent_asphalt_road(self):
        road = next(s for s in self.campus.render_shapes if s.kind == "road")
        road_native = _native_mask(road.mask)
        rx0, ry0 = road.bounds.x * ART_SCALE, road.bounds.y * ART_SCALE
        for prop in self.props:
            pmask = pygame.mask.from_surface(prop.image)
            overlap = pmask.overlap_area(road_native, (rx0 - prop.rect.x, ry0 - prop.rect.y))
            self.assertEqual(overlap, 0, f"Prop {prop.rect} spilled onto adjacent road")

    def test_walker_on_forecourt_or_south_edge_never_fades_building_or_clips(self):
        renderer = CampusRenderer(self.campus, occluder_opacity=0.25)
        walker = PlayerArt().image
        scaled = renderer._scale_actor(walker)
        view = self.building.bounds.inflate(30, 30)
        background = renderer._region(view)

        for pos in ((2276, 3403), (2300, 3466)):
            with self.subTest(pos=pos):
                expected = background.copy()
                feet = ((pos[0] - view.x) * ART_SCALE, (pos[1] - view.y) * ART_SCALE)
                expected.blit(scaled, scaled.get_rect(midbottom=feet))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(
                    pygame.image.tobytes(frame, "RGB"),
                    pygame.image.tobytes(expected, "RGB"),
                )

        # Standing behind (North of) the building fades it cleanly to reveal the walker.
        behind_pos = (2296, 3368)
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind_pos, walker)
        faded = renderer._region(view, behind_pos, walker)
        self.assertNotEqual(
            pygame.image.tobytes(opaque, "RGB"),
            pygame.image.tobytes(faded, "RGB"),
        )

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.building.polygons
        other = replace(self.building, polygons=((ring[2:] + ring[:2])[::-1],))
        scene, _ = self.render(building_props(other))
        self.assertEqual(
            pygame.image.tobytes(self.scene, "RGBA"),
            pygame.image.tobytes(scene, "RGBA"),
        )

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.building.polygons
        moved = tuple((x + 5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.building, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        colors = {
            prop.image.get_at((x, y))[:3]
            for prop in props
            for x in range(0, prop.image.get_width(), 2)
            for y in range(0, prop.image.get_height(), 2)
        }
        self.assertNotIn(pygame.Color(PARKING_BLUE)[:3], colors)
        self.assertNotIn(pygame.Color(CROSS_RED)[:3], colors)


if __name__ == "__main__":
    unittest.main()
