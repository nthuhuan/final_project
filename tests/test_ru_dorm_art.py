"""Keep 儒齋's stair towers, name and entrance registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.ru_dorm_art import (AC, ENTRY, FASCIA, HAT, HEIGHT, LETTER, RAIL_RED, ROOMS,
                                              TOWER, _GLYPHS, _canonical, _face_tone, _tone, _towers)

MARGIN = 24
TOP = HEIGHT+TOWER+HAT+MARGIN


class RuDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "儒齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        cls.ring = _canonical(_rings(cls.dorm))
        cls.scene = cls.render(cls.dorm)

    @classmethod
    def render(cls, shape):
        """Composite the props in depth order on a canvas whose (MARGIN, TOP)
        is the footprint's top-left corner at ground level."""
        props = building_props(shape)
        assert {p.occluder_id for p in props} == {("building", shape.id)}
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = expected.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(MARGIN-cls.origin.x, TOP-cls.origin.y)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.move(-MARGIN, HEIGHT-TOP).topleft)
            scene.blit(prop.image, pos)
        # The raised roof covers exactly the authored footprint.
        assert roof.count() == expected.count()
        assert roof.overlap_area(expected, (0, 0)) == expected.count()
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def test_outline_is_recognised_with_five_towers(self):
        self.assertIsNotNone(self.ring)
        plans = _towers(self.ring)
        self.assertEqual(len(plans), 5)
        footprint = _native_mask(self.dorm.mask)
        for plan in plans:
            center = sum(plan, pygame.Vector2())/4
            self.assertTrue(footprint.get_at((round(center.x), round(center.y))))
        a, b = self.ring[ENTRY], self.ring[ENTRY+1]
        normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
        self.assertGreater(normal.y, .5)  # The entrance faces the forecourt.

    def test_every_tower_wears_a_hat_above_the_roofline(self):
        fascia = self.pixels(FASCIA)
        for plan in _towers(self.ring):
            center = sum(plan, pygame.Vector2())/4
            eave = pygame.Rect(0, 0, 44, 24)
            eave.center = (round(center.x)+MARGIN, round(center.y)+TOP-HEIGHT-TOWER)
            area = pygame.Mask(eave.size, fill=True)
            self.assertGreater(fascia.overlap_area(area, eave.topleft), 10)

    def test_name_reads_down_the_entrance_tower(self):
        letters = self.pixels(LETTER)
        # Every stroke of 儒齋 is drawn and no facade strip paints over it.
        self.assertEqual(letters.count(), sum(row.count("#") for glyph in _GLYPHS for row in glyph))
        boxes = letters.get_bounding_rects()
        left, right = min(r.left for r in boxes), max(r.right for r in boxes)
        top, bottom = min(r.top for r in boxes), max(r.bottom for r in boxes)
        self.assertLessEqual(right-left, 10)
        self.assertEqual(bottom-top, 23)
        a, b = self.ring[ENTRY], self.ring[ENTRY+1]
        self.assertTrue(a.x < left-MARGIN < right-MARGIN < b.x+2)
        foot = a.y+(b.y-a.y)*((left+right)/2-MARGIN-a.x)/(b.x-a.x)+TOP
        self.assertTrue(HEIGHT//3 < foot-bottom < HEIGHT)

    def test_room_bays_hang_condensers_over_the_red_terrace_rail(self):
        for edge in ROOMS:
            a, b = self.ring[edge], self.ring[edge+1]
            tone = _face_tone(a, b)
            span = pygame.Mask((round(b.x-a.x), self.scene.get_height()), fill=True)
            at = (round(a.x)+MARGIN, 0)
            units = pygame.mask.from_threshold(self.scene, _tone(AC, tone), (1, 1, 1, 255))
            rail = pygame.mask.from_threshold(self.scene, _tone(RAIL_RED, tone), (1, 1, 1, 255))
            self.assertGreater(units.overlap_area(span, at), 30, edge)
            # The south-west wing's roof hides most of the north-west wing's rail.
            self.assertGreater(rail.overlap_area(span, at), 10, edge)

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[23:]+ring[:23])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.dorm.polygons
        moved = tuple((x+4, y) if i == 38 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
