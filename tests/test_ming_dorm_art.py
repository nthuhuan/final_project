"""Keep 明齋's barred road-end stair, its name and its room bays on the footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.ming_dorm_art import (AC, CAGE, CAGE_DEPTH, CAGE_WIDTH, HEIGHT, HOOD, HOOD_TOP,
                                                LETTER, _GLYPHS, _cage_plan, _canonical, _face_tone, _tone)

MARGIN = 24
TOP = HEIGHT+HOOD+MARGIN


class MingDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "明齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        cls.found = _canonical(_rings(cls.dorm))
        cls.props = building_props(cls.dorm)
        cls.scene, cls.roof = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite the props in depth order on a canvas whose (MARGIN, TOP)
        is the footprint's top-left corner at ground level. Also return the
        footprint pixels the raised roof covers."""
        assert {p.occluder_id for p in props} == {("building", cls.dorm.id)}
        footprint = _native_mask(cls.dorm.mask)
        roof = pygame.Mask(footprint.get_size())
        w, h = footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(MARGIN-cls.origin.x, TOP-cls.origin.y)
            if prop.kind == "building-roof":
                # A roof strip sorts by the footprint row it is raised from.
                assert prop.rect.bottom+HEIGHT == round(prop.depth*ART_SCALE)
                roof.draw(pygame.mask.from_surface(prop.image), pos.move(-MARGIN, HEIGHT-TOP).topleft)
            scene.blit(prop.image, pos)
        return scene, roof

    def corners(self):
        ring, named = self.found
        return {name: ring[i] for name, i in named.items()}

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def test_outline_is_recognised_with_the_stair_inside_it(self):
        self.assertIsNotNone(self.found)
        corner = self.corners()
        west, south = corner["west"], corner["south"]
        normal = pygame.Vector2(west.y-south.y, south.x-west.x)
        self.assertLess(normal.x, 0)    # The road end faces south-west.
        self.assertGreater(normal.y, 0)
        footprint = _native_mask(self.dorm.mask)
        plan = _cage_plan(west, south)
        center = sum(plan, pygame.Vector2())/4
        for p in plan:
            inner = p.lerp(center, .1)
            self.assertTrue(footprint.get_at((round(inner.x), round(inner.y))))

    def test_roof_is_open_only_over_the_stair(self):
        footprint = _native_mask(self.dorm.mask)
        self.assertEqual(self.roof.overlap_area(footprint, (0, 0)), self.roof.count())
        opening = footprint.copy()
        opening.erase(self.roof, (0, 0))
        self.assertGreater(opening.count(), CAGE_WIDTH*CAGE_DEPTH*.8)
        corner = self.corners()
        stencil = pygame.Surface(footprint.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(stencil, "white", _cage_plan(corner["west"], corner["south"]))
        pygame.draw.lines(stencil, "white", True, _cage_plan(corner["west"], corner["south"]), 3)
        stair = pygame.mask.from_surface(stencil)
        self.assertEqual(opening.overlap_area(stair, (0, 0)), opening.count())

    def test_facades_never_paint_over_the_raised_roof(self):
        strips = [p for p in self.props if p.kind == "building-wall" and p.rect.width <= 4]
        self.assertGreater(len({p.depth for p in strips}), 40)
        for prop in strips:
            wall = pygame.mask.from_surface(prop.image)
            at = (round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y)
            self.assertEqual(wall.overlap_area(self.roof, at), 0)

    def test_maroon_cage_and_concrete_hood_stand_at_the_road_end(self):
        corner = self.corners()
        west, south = corner["west"], corner["south"]
        bars = self.pixels(CAGE)
        boxes = bars.get_bounding_rects()
        self.assertGreater(bars.count(), 150)
        left = min(box.left for box in boxes)-MARGIN
        right = max(box.right for box in boxes)-MARGIN
        top = min(box.top for box in boxes)-TOP
        self.assertLessEqual(abs(left-west.x), 2)
        self.assertLess(right, south.x)
        # The bars rise the full height of the wall, to the parapet.
        self.assertLessEqual(top, west.y-HEIGHT)
        hood = self.pixels(HOOD_TOP)
        self.assertGreater(hood.count(), 20)
        box = hood.get_bounding_rects()[0]
        self.assertLess(box.top-TOP, west.y-HEIGHT)

    def test_name_reads_down_the_blank_half_of_the_road_end(self):
        letters = self.pixels(LETTER)
        # Every stroke of 明齋 is drawn and nothing paints over it.
        self.assertEqual(letters.count(), sum(row.count("#") for glyph in _GLYPHS for row in glyph))
        boxes = letters.get_bounding_rects()
        left, right = min(r.left for r in boxes)-MARGIN, max(r.right for r in boxes)-MARGIN
        top, bottom = min(r.top for r in boxes)-TOP, max(r.bottom for r in boxes)-TOP
        self.assertLessEqual(right-left, 10)
        self.assertEqual(bottom-top, 23)
        corner = self.corners()
        west, south = corner["west"], corner["south"]
        cage_edge = west.x+(south.x-west.x)*CAGE_WIDTH/west.distance_to(south)
        self.assertTrue(cage_edge < left < right < south.x)
        foot = west.y+(south.y-west.y)*((left+right)/2-west.x)/(south.x-west.x)
        self.assertTrue(HEIGHT//3 < foot-bottom < HEIGHT)

    def test_room_bays_hang_condensers_on_the_long_face(self):
        corner = self.corners()
        south, east = corner["south"], corner["east"]
        units = pygame.mask.from_threshold(self.scene, _tone(AC, _face_tone(south, east)),
                                           (1, 1, 1, 255))
        span = pygame.Mask((round(east.x-south.x), self.scene.get_height()), fill=True)
        self.assertGreater(units.overlap_area(span, (round(south.x)+MARGIN, 0)), 150)

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[11:]+ring[:11])[::-1],))
        scene, _ = self.render(building_props(other))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(scene, "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.dorm.polygons
        moved = tuple((x+4, y) if i == len(ring)-1 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertNotIn(pygame.Color(CAGE)[:3], {prop.image.get_at((x, y))[:3]
                         for prop in props for x in range(0, prop.image.get_width(), 2)
                         for y in range(0, prop.image.get_height(), 2)})


if __name__ == "__main__":
    unittest.main()
