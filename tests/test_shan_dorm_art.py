"""Keep 善齋's fence, name board and drying shed registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.shan_dorm_art import (AC, DOOR, FENCE_OUT, GLYPH_AT, GROUT, HEIGHT, IRON, LETTER,
                                                MAROON, PLAQUE, SHED, SLAT_GAP, STEEL, TILE, TILE_LIGHT,
                                                _GLYPHS, _axes, _canonical, _face_tone, _split, _tone)

MARGIN = 24
TOP = HEIGHT+PLAQUE+MARGIN


class ShanDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "善齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        cls.ring = _canonical(_rings(cls.dorm))
        cls.mask = _native_mask(cls.dorm.mask)
        cls.props = building_props(cls.dorm)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite the props in depth order on a canvas whose (MARGIN, TOP)
        is the footprint's top-left corner at ground level."""
        w, h = _native_mask(cls.dorm.mask).get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-cls.origin.x, TOP-cls.origin.y))
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def ground(self, u, d=0):
        """Scene position of a point on the ground, in the front's plan axes."""
        along, back, _, _ = _axes(self.ring)
        p = self.ring[0]+along*u-back*d
        return pygame.Vector2(p.x+MARGIN, p.y+TOP)

    def test_outline_is_recognised_with_the_shed_behind(self):
        self.assertIsNotNone(self.ring)
        along, back, length, depth = _axes(self.ring)
        self.assertTrue(126 < length < 132 and 45 < depth < 51)
        self.assertGreater(-back.y, .7)  # The front faces the lawn to the south-east.
        main, shed = _split(self.mask, self.ring)
        self.assertEqual(main.count()+shed.count(), self.mask.count())
        self.assertEqual(main.overlap_area(shed, (0, 0)), 0)
        self.assertGreater(main.count(), length*depth*.95)
        for y in range(shed.get_size()[1]):
            for x in range(shed.get_size()[0]):
                if shed.get_at((x, y)):
                    p = pygame.Vector2(x+.5, y+.5)-self.ring[0]
                    self.assertTrue(p.dot(back) > depth or p.dot(along) > length)

    def test_roofs_cover_the_footprint_once(self):
        main, shed = _split(self.mask, self.ring)
        visible_shed = shed.copy()
        visible_shed.erase(main, (0, SHED-HEIGHT))
        roof = sum(pygame.mask.from_surface(p.image).count() for p in self.props
                   if p.kind == "building-roof")
        self.assertEqual(roof, main.count()+visible_shed.count())
        # Boards of the drying shed's roof show behind the main roof's ridge.
        boards = self.pixels(SLAT_GAP)
        self.assertGreater(boards.count(), 150)

    def test_name_board_stands_over_the_door(self):
        letters = self.pixels(LETTER)
        # Every stroke of 善齋 is drawn and no other prop paints over it.
        self.assertEqual(letters.count(), sum(row.count("#") for glyph in _GLYPHS for row in glyph))
        _, _, length, _ = _axes(self.ring)
        bases = [self.ground(fraction*length, FENCE_OUT) for fraction in GLYPH_AT]
        boxes = sorted(letters.get_bounding_rects(), key=lambda r: r.x)
        glyphs = [[r for r in boxes if abs(r.centerx-base.x) < 7] for base in bases]
        for found, base in zip(glyphs, bases):
            self.assertTrue(found)
            top, bottom = min(r.top for r in found), max(r.bottom for r in found)
            self.assertEqual(bottom-top, 10)
            self.assertTrue(DOOR < base.y-bottom < PLAQUE+DOOR)
        # 善 reads first; 齋 follows up the rising front.
        self.assertLess(min(r.top for r in glyphs[1]), min(r.top for r in glyphs[0]))

    def test_fence_runs_the_length_of_the_front(self):
        # Maroon bars, the black notice panel and wrought gate, the steel door.
        fence = self.pixels(MAROON)
        for color in (IRON, STEEL):
            fence.draw(self.pixels(color), (0, 0))
        _, _, length, _ = _axes(self.ring)
        tone = _face_tone(self.ring[0], self.ring[1])
        tiles = pygame.Mask(self.scene.get_size())
        for color in (TILE, TILE_LIGHT, GROUT):
            tiles.draw(pygame.mask.from_threshold(self.scene, _tone(color, tone), (1, 1, 1, 255)), (0, 0))
        steps = range(4, round(length)-4, 6)
        covered = 0
        for step in steps:
            foot = self.ground(step, FENCE_OUT)
            x, y = round(foot.x), round(foot.y)
            covered += any(fence.get_at((x+dx, row)) for dx in (0, 1, 2) for row in range(y-16, y))
            # The tiled wall rises behind the fence.
            self.assertTrue(any(tiles.get_at((x+dx, row)) for dx in (-1, 0, 1)
                                for row in range(y-40, y-15)), step)
        self.assertEqual(covered, len(steps))

    def test_fence_sorts_in_front_of_the_wall_it_screens(self):
        a, b = self.ring[0], self.ring[1]

        def gap(prop):
            rect = prop.rect.move(-self.origin.x, -self.origin.y)
            foot = prop.depth*ART_SCALE-self.origin.y
            return rect, foot-(a.y+(b.y-a.y)*(rect.centerx-a.x)/(b.x-a.x))

        walls, fence = [], []
        for prop in self.props:
            rect, offset = gap(prop)
            if not a.x+2 <= rect.centerx <= b.x-2:
                continue
            if prop.kind == "building-wall" and abs(offset) <= 2.5 and rect.height >= HEIGHT-2:
                walls.append((rect, prop.depth))
            elif offset > FENCE_OUT/2:
                fence.append((rect, prop.depth))
        self.assertGreater(len(walls), 20)
        self.assertGreater(len(fence), 30)
        for rect, depth in fence:
            for wall, wall_depth in walls:
                if rect.left < wall.right and wall.left < rect.right:
                    self.assertGreater(depth, wall_depth)

    def test_rooms_hang_condensers_under_their_windows(self):
        tone = _face_tone(self.ring[0], self.ring[1])
        units = pygame.mask.from_threshold(self.scene, _tone(AC, tone), (1, 1, 1, 255))
        a, b = self.ring[0], self.ring[1]
        span = pygame.Mask((round(b.x-a.x), self.scene.get_height()), fill=True)
        # Nine units, each a white box around its dark fan.
        self.assertGreater(units.overlap_area(span, (round(a.x)+MARGIN, 0)), 9*4)

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[3:]+ring[:3])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.dorm.polygons
        moved = tuple((x+4, y) if i == 4 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertIn("building-wall", {p.kind for p in props})


if __name__ == "__main__":
    unittest.main()
