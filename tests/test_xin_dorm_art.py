"""Keep Xin Dorm's three elevations registered to the authored footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.xin_dorm_art import HEIGHT


class XinDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "信齋")

    def render(self, shape):
        origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = roof.get_size()
        scene = pygame.Surface((w+32, h+HEIGHT+16), pygame.SRCALPHA)
        for prop in sorted(building_props(shape), key=lambda p: p.depth):
            self.assertEqual(prop.occluder_id, ("building", shape.id))
            pos = prop.rect.move(-origin.x, HEIGHT-origin.y)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.topleft)
            scene.blit(prop.image, pos.move(16, 0))
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return scene

    def test_glass_doors_at_all_three_recesses(self):
        original = self.dorm.mask.copy()
        scene = self.render(self.dorm)
        glass = pygame.mask.from_threshold(scene, pygame.Color("#314450"), (1, 1, 1, 255))
        self.assertEqual(len(self.dorm.polygons), 3)
        for ring in self.dorm.polygons:
            # The short recessed edge lies just behind the double doors.
            edges = [(pygame.Vector2(a), pygame.Vector2(b)) for a, b in zip(ring, ring[1:]+ring[:1])
                     if (b[0]-a[0])*(b[1]-a[1]) > 0]
            a, b = min(edges, key=lambda edge: edge[0].distance_to(edge[1]))
            door = ((a+b)/2-self.dorm.bounds.topleft)*ART_SCALE
            area = pygame.Rect(0, 0, 16, 20)
            area.center = round(door.x)+16, round(door.y)+HEIGHT-4
            self.assertGreater(glass.overlap_area(pygame.Mask(area.size, fill=True), area.topleft), 10)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_winding_and_block_order_do_not_move_facades(self):
        rings = tuple(list(reversed(r[3:]+r[:3])) for r in reversed(self.dorm.polygons))
        other = replace(self.dorm, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
