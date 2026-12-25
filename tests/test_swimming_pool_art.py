"""Check the split-level pool on the authored campus footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props
from nthu_quest.buildings.swimming_pool_art import HALL, WING


class SwimmingPoolArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = next(s for s in campus_map().render_shapes
                        if s.kind == "buildings" and s.name == "游泳池")

    def render(self, shape):
        image = pygame.Surface((shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE+HALL),
                               pygame.SRCALPHA)
        ox, oy = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        heights = set()
        pixels = 0
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", shape.id))
            self.assertLessEqual(shape.bounds.top, prop.depth)
            self.assertLessEqual(prop.depth, shape.bounds.bottom)
            if prop.kind == "building-roof":
                heights.add(prop.depth*ART_SCALE-prop.rect.bottom)
            pixels += pygame.mask.from_surface(prop.image).count()
            image.blit(prop.image, prop.rect.move(-ox, HALL-oy))
        self.assertEqual(heights, {HALL, WING})
        # A shared pixel would turn darker when the player fades the building.
        visible = pygame.mask.from_surface(image)
        self.assertEqual(visible.count(), pixels)
        # Leave a border for exterior pixels to connect around the roof tips.
        outside = pygame.Mask((image.get_width()+2, image.get_height()+2), fill=True)
        outside.erase(visible, (1, 1))
        self.assertEqual(len(outside.connected_components()), 1, "gap under the eaves")
        return image

    def test_wing_and_window_bays_preserve_the_footprint(self):
        mask = self.pool.mask.copy()
        image = self.render(self.pool)
        self.assertEqual(mask.count(), self.pool.mask.count())
        self.assertEqual(mask.overlap_area(self.pool.mask, (0, 0)), mask.count())
        self.assertEqual(image.get_at((175, HALL+317)).a, 0)  # Wing recess
        for color, minimum in (("#3a5373", 10000), ("#98cfce", 60)):  # Panels and water
            pixels = pygame.mask.from_threshold(image, pygame.Color(color), (1, 1, 1, 255))
            self.assertGreater(pixels.count(), minimum)

    def test_path_start_and_direction_do_not_move_the_wing(self):
        ring = self.pool.polygons[0]
        other = replace(self.pool, polygons=((ring[4:]+ring[:4])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.pool), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
