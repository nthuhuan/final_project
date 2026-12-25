"""Regression tests for 校友體育館's custom exterior."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.buildings.alumni_gymnasium_art import (
    BLOCK,
    BROWN,
    CORE,
    CORRUGATED,
    FIRST_LIGHT,
    GUTTER,
    HALL,
    JOINT,
    LETTER,
    LIGHTS,
    LOUVRE,
    OUTLINE,
    PITCH,
    RIDGE,
    RIDGE_WALK,
    ROOF,
    SIDING,
    SIGN,
    SKYLIGHT,
    SOLAR,
    SPINE,
    STAIR,
    WHITE_ROOF,
    alumni_gymnasium_props,
)
from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = BLOCK+40


class AlumniGymnasiumArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.building = next(s for s in cls.campus.render_shapes if s.name == "校友體育館")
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

    def mask(self, color, area=None):
        scene = self.scene if area is None else self.scene.subsurface(area)
        return pygame.mask.from_threshold(scene, pygame.Color(color), (2, 2, 2, 255))

    def at(self, x, d, z=0):
        """Scene position of a plan point measured from the south-east corner."""
        se, ne, _, sw = (pygame.Vector2(p) for p in OUTLINE)
        return (se+(ne-se).normalize()*x+(sw-se).normalize()*d
                + pygame.Vector2(MARGIN, TOP-z))

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.building.id)})

    def test_roofs_cover_the_footprint_without_holes(self):
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind != "building-roof":
                continue
            # Each row sorts at its own ground line, so its height follows.
            height = round(prop.depth*ART_SCALE)-prop.rect.bottom
            self.assertIn(height, (36, HALL, STAIR, BLOCK))
            covered.draw(pygame.mask.from_surface(prop.image),
                         (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+height))
        self.assertEqual(covered.count(), self.footprint.count())
        self.assertEqual(covered.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_entrance_block_rises_above_the_hall(self):
        self.assertGreater(BLOCK, STAIR)
        self.assertGreater(STAIR, HALL)
        # Grey boards of the block show over the hall roof beside the joint.
        for d in (20, 40, 60):
            p = self.at(JOINT, d, (BLOCK+HALL)/2)
            color = self.scene.get_at((round(p.x), round(p.y)))
            self.assertGreater(color.b, color.r, f"no grey boards at d={d}")
        p = self.at(JOINT-10, CORE+20, STAIR)
        near = self.mask(WHITE_ROOF, pygame.Rect(round(p.x)-3, round(p.y)-3, 7, 7))
        self.assertGreater(near.count(), 20)

    def test_sign_spells_all_five_letters(self):
        self.assertEqual(len(SIGN), 5)
        self.assertTrue(all(len(glyph) == 10 and {len(row) for row in glyph} == {8} for glyph in SIGN))
        strokes = sum(row.count("#") for glyph in SIGN for row in glyph)
        self.assertEqual(self.mask(LETTER).count(), strokes)

    def test_photographed_features_are_rendered(self):
        for color, least in ((SIDING, 1200), (BROWN, 60), (LOUVRE, 40), (CORRUGATED, 900),
                             (ROOF, 3000), (GUTTER, 700), (RIDGE_WALK, 500), (SOLAR, 1500)):
            with self.subTest(color=color):
                self.assertGreater(self.mask(color).count(), least)

    def test_ten_north_lights_line_the_hall_roof(self):
        self.assertEqual(LIGHTS, 10)
        for index in range(LIGHTS):
            crest = FIRST_LIGHT-PITCH*index
            # Glazed on both sides of the catwalk, with closed sheets between.
            for side in (-8, 8):
                glazing, sheet = (self.at(x, SPINE+side, HALL+RIDGE/2).elementwise()-4
                                  for x in (crest, crest-PITCH*.5))
                with self.subTest(light=index, side=side):
                    self.assertGreater(self.mask(SKYLIGHT, pygame.Rect(glazing, (9, 9))).count(), 12)
                    self.assertEqual(self.mask(SKYLIGHT, pygame.Rect(sheet, (9, 9))).count(), 0)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        scaled = renderer._scale_actor(walker)
        view = self.building.bounds.inflate(80, 80)
        south, north = (pygame.Vector2(p) for p in OUTLINE[:2])
        background = renderer._region(view)
        # On the entrance paving, by the stair, and outside the row of figs.
        for along, out in ((.04, 20), (.15, 8), (.6, 16)):
            with self.subTest(along=along):
                feet = south.lerp(north, along)+(north-south).normalize().rotate(90)*out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        behind = self.building.bounds.x+10, self.building.bounds.y+14
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.building.polygons
        other = replace(self.building, polygons=((ring[2:]+ring[:2])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.building.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.building, polygons=polygons)
            self.assertEqual(alumni_gymnasium_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
