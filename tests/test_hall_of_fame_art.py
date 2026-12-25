"""Verify 清華名人堂 and the restaurant against their actual campus footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.hall_of_fame_art import (
    BLIND, CONCRETE_LIGHT, HEIGHTS, LED, LOUVRE, METAL, POST, SLAT, TOP,
    TRIM_BLACK, _canonical,
)
from nthu_quest.player_art import PlayerArt

MARGIN = 16


class HallOfFameArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "清華名人堂、餐廳")
        cls.ring = _canonical(_rings(cls.hall))
        cls.props = building_props(cls.hall)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite props with the footprint's corner at (MARGIN, MARGIN+TOP)."""
        origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        width, height = pygame.Vector2(cls.hall.bounds.size)*ART_SCALE
        scene = pygame.Surface((width+2*MARGIN, height+TOP+2*MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-origin.x, MARGIN+TOP-origin.y))
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def test_all_parts_fade_together_and_leave_the_footprint_alone(self):
        before = self.hall.mask.copy()
        props = building_props(self.hall)
        self.assertEqual({p.occluder_id for p in props}, {("building", self.hall.id)})
        self.assertEqual(before.count(), self.hall.mask.count())
        self.assertEqual(before.overlap_area(self.hall.mask, (0, 0)), before.count())

    def test_every_footprint_pixel_has_exactly_one_roof_pixel(self):
        roofs = sum(pygame.mask.from_surface(p.image).count()
                    for p in self.props if p.kind == "building-roof")
        self.assertEqual(roofs, _native_mask(self.hall.mask).count())

    def test_height_steps_leave_no_gap_between_roofs_and_walls(self):
        footprint = _native_mask(self.hall.mask)
        ink = pygame.mask.from_surface(self.scene)
        # East of the kitchen's far corner every column is one solid run.
        for x in range(4, 116):
            foot = max(y for y in range(footprint.get_size()[1]) if footprint.get_at((x, y)))
            column = [ink.get_at((x+MARGIN, y)) for y in range(foot+MARGIN+TOP)]
            with self.subTest(x=x):
                self.assertTrue(all(column[column.index(1):]))

    def test_photographed_features_are_visible(self):
        for color, count in ((POST, 60), (LOUVRE, 15), (SLAT, 40), (CONCRETE_LIGHT, 500),
                             (BLIND, 80), (LED, 15), (TRIM_BLACK, 80), (METAL, 900)):
            with self.subTest(color=color):
                self.assertGreater(self.pixels(color).count(), count)
        # Louvres and posts rise over the far curve; the restaurant stays low.
        posts = self.pixels(POST).get_bounding_rects()
        self.assertTrue(any(r.bottom < MARGIN+30 for r in posts))
        self.assertLess(HEIGHTS[1], HEIGHTS[2])
        blinds = self.pixels(BLIND).get_bounding_rects()
        self.assertLess(max(r.right for r in blinds), self.ring[-1].x+MARGIN+2)

    def test_walkers_in_front_stay_clear_and_behind_fade_the_building(self):
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        walker = PlayerArt().image
        view = self.hall.bounds.inflate(40, 40)
        background = renderer._region(view)
        scaled = renderer._scale_actor(walker)
        for position in ((2166, 2796), (2238, 2774)):
            with self.subTest(position=position):
                expected = background.copy()
                feet = [(position[i]-view.topleft[i])*ART_SCALE for i in (0, 1)]
                expected.blit(scaled, scaled.get_rect(midbottom=feet))
                self.assertEqual(
                    pygame.image.tobytes(renderer._region(view, position, walker), "RGB"),
                    pygame.image.tobytes(expected, "RGB"))
        behind = (2195, 2735)
        opaque = CampusRenderer(self.campus, occluder_opacity=1)._region(view, behind, walker)
        self.assertNotEqual(
            pygame.image.tobytes(renderer._region(view, behind, walker), "RGB"),
            pygame.image.tobytes(opaque, "RGB"))

    def test_reversed_and_restarted_path_renders_identically(self):
        ring, = self.hall.polygons
        moved = tuple(reversed(ring[9:]+ring[:9]))
        other = building_props(replace(self.hall, polygons=(moved,)))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.hall.polygons
        moved = ((ring[0][0]+6, ring[0][1]),)+tuple(ring[1:])
        other = replace(self.hall, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
