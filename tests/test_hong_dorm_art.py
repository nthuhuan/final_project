"""Keep 鴻齋's lettered west wing, entrance bay and roof registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.hong_dorm_art import (FRAME, HEIGHT, LETTER, _FRONT, _GLYPHS,
                                                _normalized, _tone)


class HongDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "鴻齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = expected.get_size()
        scene = pygame.Surface((w, h+HEIGHT+8), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(-self.origin.x, HEIGHT+8-self.origin.y)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.move(0, -8).topleft)
            scene.blit(prop.image, pos)
        # The raised roof covers exactly the authored footprint.
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return scene

    def test_four_wings_are_recognised(self):
        wings = _normalized(_rings(self.dorm))
        self.assertIsNotNone(wings)
        self.assertEqual([len(w) for w in wings], [24, 24, 24, len(_FRONT)])
        # The front wing's entrance bay faces the southern road.
        a, b = wings[-1][25], wings[-1][26]
        self.assertAlmostEqual(a.distance_to(b), _FRONT[25], delta=1.5)
        self.assertGreater(pygame.Vector2(a.y-b.y, b.x-a.x).normalize().y, .8)

    def test_letters_run_down_the_west_wing_end(self):
        scene = self.render(self.dorm)
        letters = pygame.mask.from_threshold(scene, pygame.Color(LETTER), (1, 1, 1, 255))
        # Every stroke stays in view beside the balcony block.
        self.assertEqual(letters.count(), sum(row.count("#") for glyph in _GLYPHS for row in glyph))
        x, y = letters.centroid()
        west = _normalized(_rings(self.dorm))[0]
        end = (west[0]+west[1])/2
        self.assertLess(abs(x-end.x), 8)
        # On the wall below the roof edge, above the ground floor.
        self.assertTrue(HEIGHT//3 < end.y+HEIGHT+8-y < HEIGHT)
        bounds = letters.get_bounding_rects()
        self.assertLessEqual(max(r.right for r in bounds)-min(r.left for r in bounds), 13)

    def test_stair_window_frames_stack_over_the_entrance(self):
        scene = self.render(self.dorm)
        a, b = _normalized(_rings(self.dorm))[-1][25:27]
        normal = pygame.Vector2(a.y-b.y, b.x-a.x).normalize()
        tone = 1-.08*max(0, normal.x)-.16*max(0, -normal.x)
        frames = pygame.mask.from_threshold(scene, _tone(FRAME, tone), (1, 1, 1, 255))
        self.assertGreater(frames.count(), 60)
        x, _ = frames.centroid()
        self.assertLess(abs(x-(a.x+b.x)/2), 3)

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = self.dorm.polygons
        shuffled = tuple((ring[7:]+ring[:7])[::-1] for ring in rings[::-1])
        other = replace(self.dorm, polygons=shuffled)
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.dorm.polygons[0]
        moved = tuple((x+4, y) if i == 5 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,)+tuple(self.dorm.polygons[1:]))
        self.assertIsNone(_normalized(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
