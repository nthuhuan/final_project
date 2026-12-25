"""Keep 平齋's stair cage, name and room bays registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.ping_dorm_art import (AC, CAGE, CAGE_LIGHT, FIN_FRONT, HEIGHT, LETTER, PAD,
                                                STEP, STEEL_LIGHT, _GLYPHS, _canonical, _face_tone,
                                                _tone)

MARGIN = 24
TOP = HEIGHT+PAD+MARGIN


class PingDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "平齋")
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
        # The raised roof covers the whole authored footprint; only the
        # railing's posts and tube may stand above its back edge.
        assert roof.overlap_area(expected, (0, 0)) == expected.count()
        assert roof.count()-expected.count() < expected.count()//10
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def area(self, mask, rect):
        return mask.overlap_area(pygame.Mask(rect.size, fill=True), rect.topleft)

    def test_outline_is_recognised_with_the_stair_end_facing_south_west(self):
        self.assertIsNotNone(self.ring)
        w, s = self.ring[0], self.ring[1]
        normal = pygame.Vector2(w.y-s.y, s.x-w.x).normalize()
        self.assertLess(normal.x, -.5)
        self.assertGreater(normal.y, .5)

    def test_name_reads_down_the_end_wall_above_the_cage(self):
        letters = self.pixels(LETTER)
        boxes = letters.get_bounding_rects()
        left, right = min(r.left for r in boxes), max(r.right for r in boxes)
        top, bottom = min(r.top for r in boxes), max(r.bottom for r in boxes)
        # 平 is whole; as in the photograph, only the cage's top rail and
        # the last flight inside it pass over the foot of 齋.
        strokes = [sum(row.count("#") for row in glyph) for glyph in _GLYPHS]
        upper = pygame.Rect(left, top, right-left, 11)
        self.assertEqual(self.area(letters, upper), strokes[0])
        self.assertGreater(letters.count(), .85*sum(strokes))
        self.assertLessEqual(right-left, 10)
        self.assertIn(bottom-top, (22, 23))
        w, s = self.ring[0], self.ring[1]
        self.assertTrue(w.x < left-MARGIN < right-MARGIN < s.x)
        foot = w.y+(s.y-w.y)*((left+right)/2-MARGIN-w.x)/(s.x-w.x)+TOP
        self.assertTrue(HEIGHT//3 < foot-bottom < HEIGHT)

    def test_maroon_cage_and_white_stair_stand_before_the_end_wall(self):
        w, s = self.ring[0], self.ring[1]
        # Out from the wall, west of the south corner, up to the third floor.
        span = pygame.Rect(round(w.x)+MARGIN-12, round(w.y)+TOP-HEIGHT,
                           round(s.x-w.x)+12, round(s.y-w.y)+HEIGHT+20)
        bars = self.pixels(CAGE)
        bars.draw(self.pixels(CAGE_LIGHT), (0, 0))
        self.assertGreater(self.area(bars, span), 250)
        self.assertGreater(self.area(self.pixels(STEP), span), 60)
        self.assertEqual(self.area(bars, span), bars.count())
        self.assertLess(min(r.left for r in bars.get_bounding_rects())-MARGIN, w.x)

    def test_room_bays_carry_piers_and_air_conditioners(self):
        s, e = self.ring[1], self.ring[54]
        tone = _face_tone(s, e)
        span = pygame.Rect(round(s.x)+MARGIN, 0, round(e.x-s.x), self.scene.get_height())
        piers = pygame.mask.from_threshold(self.scene, _tone(FIN_FRONT, tone), (1, 1, 1, 255))
        units = pygame.mask.from_threshold(self.scene, _tone(AC, tone), (1, 1, 1, 255))
        self.assertGreater(self.area(piers, span), 400)
        self.assertGreater(self.area(units, span), 150)
        # The steel railing runs round the roof.
        self.assertGreater(self.pixels(STEEL_LIGHT).count(), 300)

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[17:]+ring[:17])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.dorm.polygons
        moved = tuple((x+4, y) if i == 1 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
