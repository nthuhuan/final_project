"""Check the exterior against the real campus footprint and entrance."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props


class FoodCourtArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.hall = next(s for s in campus.render_shapes if s.name == "小吃部")
        cls.stairs = next(p for p in campus.checkpoints.values() if p.name == "小吃部3")

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        for layer in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == layer}), 10)
        bounds = shape.bounds.inflate(20, 60)
        image = pygame.Surface((bounds.w*ART_SCALE, bounds.h*ART_SCALE), pygame.SRCALPHA)
        origin = pygame.Vector2(bounds.topleft)*ART_SCALE
        for prop in sorted(props, key=lambda p: p.depth):
            image.blit(prop.image, prop.rect.move(-origin))
        return image, pygame.Vector2(self.stairs.bounds.center)*ART_SCALE-origin

    def test_steps_and_marquee_line_up_without_changing_collision(self):
        before = self.hall.mask.copy()
        image, center = self.render(self.hall)
        steps = image.subsurface(pygame.Rect(center.x-6, center.y-6, 12, 12))
        sign = image.subsurface(pygame.Rect(center.x-25, center.y-55, 40, 36))
        for crop, color in ((steps, "#776f6a"), (sign, "#202330")):
            pixels = pygame.mask.from_threshold(crop, pygame.Color(color), (1, 1, 1, 255))
            self.assertGreater(pixels.count(), 10)
        self.assertEqual(self.hall.mask.count(), before.count())
        self.assertEqual(self.hall.mask.overlap_area(before, (0, 0)), before.count())

    def test_path_order_and_winding_do_not_move_the_front(self):
        polygons = tuple(ring[::-1] for ring in reversed(self.hall.polygons))
        first, _ = self.render(self.hall)
        second, _ = self.render(replace(self.hall, polygons=polygons))
        self.assertEqual(pygame.image.tobytes(first, "RGBA"), pygame.image.tobytes(second, "RGBA"))
