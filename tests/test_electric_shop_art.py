"""Regression tests for 電工房's custom single-storey workshop exterior."""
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
from nthu_quest.buildings.electric_shop_art import (
    COPING,
    CURB,
    HEIGHT,
    PURPLE,
    RED_BOX,
    SHED,
    SHED_ROOF,
    SHED_SEAM,
    STUCCO,
    TARP,
    TEAL,
    electric_shop_props,
)
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HEIGHT+40


class ElectricShopArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.building = next(s for s in cls.campus.render_shapes if s.name == "電工房")
        cls.origin = pygame.Vector2(cls.building.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.building.mask)
        cls.props = building_props(cls.building)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite props in depth order with the footprint at (MARGIN, TOP)."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y)))
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255)).count()

    def roof(self, height):
        """Footprint pixels covered by the roof strips of one storey height."""
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof" and prop.rect.bottom+height == round(prop.depth*ART_SCALE):
                covered.draw(pygame.mask.from_surface(prop.image),
                             (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+height))
        return covered

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.building.id)})

    def test_main_and_carport_roofs_together_cover_the_exact_footprint(self):
        main, shed = self.roof(HEIGHT), self.roof(SHED)
        self.assertGreater(main.count(), shed.count()*2)
        self.assertGreater(shed.count(), 2000)
        self.assertEqual(main.overlap_area(shed, (0, 0)), 0)
        main.draw(shed, (0, 0))
        self.assertEqual(main.count(), self.footprint.count())
        self.assertEqual(main.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_wall_columns_never_paint_over_the_raised_main_roof(self):
        roof = self.roof(HEIGHT)
        columns = [p for p in self.props if p.kind == "building-wall" and p.rect.width <= 4]
        self.assertGreaterEqual(len(columns), 50)
        for prop in columns:
            at = round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y
            self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(roof, at), 0)

    def test_photographed_features_are_rendered(self):
        self.assertGreater(self.pixels(STUCCO), 120)
        self.assertGreater(self.pixels(COPING)+self.pixels("#dad7ca"), 300)
        self.assertGreaterEqual(self.pixels(PURPLE), 12)      # Double door on the lane.
        self.assertGreaterEqual(self.pixels(TEAL), 6)
        self.assertGreaterEqual(self.pixels(RED_BOX), 8)      # Corner junction box.
        self.assertGreater(self.pixels(CURB), 60)             # Upstand wall on the roof.
        self.assertGreater(self.pixels(SHED_ROOF), 900)       # Pale green carport.
        self.assertGreater(self.pixels(SHED_SEAM), 250)
        self.assertGreater(self.pixels(TARP), 10)             # Car under its tarpaulin.

    def test_walker_in_the_lane_is_in_front_and_behind_is_revealed(self):
        walker = PlayerArt().image
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        scaled = renderer._scale_actor(walker)
        view = self.building.bounds.inflate(60, 60)
        ring = _rings(self.building)[0]
        corner = min(ring, key=lambda p: p.distance_to((0, 93.8)))
        north = min(ring, key=lambda p: p.distance_to((60.5, 144.5)))
        background = renderer._region(view)
        # Farther south the food court across the narrow lane hides the walker.
        for along in (.7, .95):
            with self.subTest(along=along):
                feet = corner.lerp(north, along)+pygame.Vector2(-5, 6)+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        behind = self.building.bounds.centerx+6, self.building.bounds.top+10
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.building.polygons
        other = replace(self.building, polygons=((ring[4:]+ring[:4])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.building.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.building, polygons=polygons)
            self.assertEqual(electric_shop_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
