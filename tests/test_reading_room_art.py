"""Regression tests for 學生閱讀活動室's custom glass-pavilion exterior."""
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
from nthu_quest.buildings.reading_room_art import (
    CONCRETE,
    EDGE,
    FASCIA,
    HEIGHT,
    MULLION,
    OUTLINE,
    PANE,
    ROOF,
    STEEL,
    WHITE,
    reading_room_props,
)

MARGIN = 40
TOP = HEIGHT+40


class ReadingRoomArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.building = next(s for s in cls.campus.render_shapes if s.name == "學生閱讀活動室")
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

    def roof(self):
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                self.assertEqual(prop.rect.bottom+HEIGHT, round(prop.depth*ART_SCALE))
                covered.draw(pygame.mask.from_surface(prop.image),
                             (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+HEIGHT))
        return covered

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.building.id)})

    def test_flat_slab_covers_the_exact_footprint(self):
        roof = self.roof()
        self.assertEqual(roof.count(), self.footprint.count())
        self.assertEqual(roof.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_wall_columns_never_paint_over_the_raised_roof(self):
        roof = self.roof()
        columns = [p for p in self.props if p.kind == "building-wall" and p.rect.width <= 4]
        self.assertGreaterEqual(len(columns), 25)
        for prop in columns:
            at = round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y
            self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(roof, at), 0)

    def test_photographed_features_are_rendered(self):
        self.assertGreater(self.pixels(ROOF), 1500)
        self.assertGreater(self.pixels(EDGE), 150)            # Pale metal slab trim.
        self.assertGreater(self.pixels(FASCIA), 30)
        self.assertGreater(self.pixels(PANE), 40)             # Gridded dark glazing.
        self.assertGreater(self.pixels(MULLION), 40)
        self.assertGreaterEqual(self.pixels(STEEL), 20)       # Columns outside the glass.
        self.assertGreaterEqual(self.pixels(WHITE), 20)       # Low concrete upstand.
        self.assertGreater(self.pixels(CONCRETE), 40)         # Fair-faced end wall.

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        scaled = renderer._scale_actor(walker)
        view = self.building.bounds.inflate(60, 60)
        south, north = (pygame.Vector2(p) for p in OUTLINE[:2])
        background = renderer._region(view)
        # On the paving beside the racks, and in front of the planting bed.
        for along, out in ((.1, 13), (.8, 11)):
            with self.subTest(along=along):
                feet = south.lerp(north, along)+(north-south).normalize().rotate(90)*out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        behind = self.building.bounds.right-18, self.building.bounds.top+2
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
            self.assertEqual(reading_room_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
