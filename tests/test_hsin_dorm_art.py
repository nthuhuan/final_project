"""Keep 新齋's towers, white core and back door registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.hsin_dorm_art import CROWN, HEIGHT, LETTER


class HsinDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "新齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        # The back door sits midway along the long southeast front.
        ring = [pygame.Vector2(p) for p in cls.dorm.polygons[0]]
        a, b = max(zip(ring, ring[1:]+ring[:1]), key=lambda e: e[0].distance_to(e[1]))
        normal = (b-a).rotate(90).normalize()
        if normal.y < 0:
            normal = -normal
        cls.back_door = (a+b)/2+normal*5

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        top = HEIGHT+CROWN
        w, h = expected.get_size()
        scene = pygame.Surface((w, h+top), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(-self.origin.x, top-self.origin.y)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.move(0, HEIGHT-top).topleft)
            scene.blit(prop.image, pos)
        # The raised roof covers exactly the authored footprint.
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return scene

    def test_lettered_core_faces_the_back_door(self):
        original = self.dorm.mask.copy()
        scene = self.render(self.dorm)
        letters = pygame.mask.from_threshold(scene, pygame.Color(LETTER), (1, 1, 1, 255))
        self.assertGreater(letters.count(), 80)
        x, y = letters.centroid()
        door = self.back_door*ART_SCALE-self.origin
        self.assertLess(abs(x-door.x), 12)
        # Above the porch on the same facade, not on the courtyard side.
        self.assertTrue(0 < door.y+HEIGHT+CROWN-y < HEIGHT)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_back_door_spawn_stays_in_front_of_the_facade(self):
        actor = pygame.Rect(0, 0, 12, 22)
        actor.midbottom = self.back_door*ART_SCALE
        for prop in building_props(self.dorm):
            if prop.depth > self.back_door.y:
                visible = prop.rect.clip(actor)
                if visible:
                    area = visible.move(-prop.rect.x, -prop.rect.y)
                    self.assertFalse(prop.image.subsurface(area).get_bounding_rect())

    def test_shifted_and_reversed_path_renders_identically(self):
        ring = self.dorm.polygons[0]
        other = replace(self.dorm, polygons=((ring[11:]+ring[:11])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.dorm.polygons[0]
        moved = tuple((x+4, y) if i == 16 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        props = building_props(other)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})
