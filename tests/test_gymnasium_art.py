"""Check the main gym on its real footprint, independently of the other gyms."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props


class GymnasiumArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gym = next(s for s in campus_map().render_shapes
                       if s.kind == "buildings" and s.name == "體育館")

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        for kind in ("building-wall", "building-roof"):
            depths = {p.depth for p in props if p.kind == kind}
            self.assertGreater(len(depths), 10)
            self.assertGreaterEqual(min(depths), shape.bounds.top)
            self.assertLessEqual(max(depths), shape.bounds.bottom)
        image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE+80),
                               pygame.SRCALPHA)
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        for prop in sorted(props, key=lambda p: p.depth):
            image.blit(prop.image, prop.rect.move(-origin.x, 80-origin.y))
        return image

    def test_solar_roof_and_lobby_leave_the_footprint_intact(self):
        mask = self.gym.mask.copy()
        image = self.render(self.gym)
        self.assertEqual(mask.count(), self.gym.mask.count())
        self.assertEqual(mask.overlap_area(self.gym.mask, (0, 0)), mask.count())
        self.assertEqual(image.get_at((12, 80)).a, 0)
        self.assertEqual(image.get_at((87, 260)).a, 255)  # Round stairwell
        for color, area, minimum in (("#38536c", (60, 90, 220, 200), 1000),
                                     ("#ff88a8", (245, 340, 50, 45), 12)):
            pixels = pygame.mask.from_threshold(image.subsurface(area), pygame.Color(color),
                                                (1, 1, 1, 255))
            self.assertGreater(pixels.count(), minimum)

    def test_path_direction_and_start_do_not_move_the_entrance(self):
        ring = self.gym.polygons[0]
        other = replace(self.gym, polygons=((ring[7:]+ring[:7])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.gym), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_lobby_does_not_sort_at_the_far_stairwell_depth(self):
        # The handrails project slightly past the door's supporting wall.
        for prop in building_props(self.gym):
            if prop.kind == "building-wall":
                self.assertLessEqual(prop.rect.bottom, prop.depth*ART_SCALE+14)
