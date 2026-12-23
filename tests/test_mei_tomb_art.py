"""Keep President Mei's tomb on the avenue, on its lawn and legible."""
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.mei_tomb_art import (AXIS, GOLD, PIT, PLAN, SLAB, SLAB_LIFT, WALL_HALF, WALL_HEIGHT,
                                     WALL_V, WING_FRONT, WING_U, _LETTERS, _Plan, juniper_tree)
from nthu_quest.special_art import _frame, special_ground, special_props
from nthu_quest.vegetation_art import make_texture, shape_trees


class MeiTombArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "梅貽琦校長墓園")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.plan = _Plan(_frame(cls.shape))
        cls.ground = special_ground(cls.shape)
        cls.props = special_props(cls.shape)

    def of(self, kind):
        return [prop for prop in self.props if prop.kind == kind]

    def test_steps_meet_the_avenue(self):
        end = (self.plan(AXIS, PLAN[1])+self.origin)/ART_SCALE
        road = next(s for s in self.campus.render_shapes if s.kind == "road")
        row = round(end.y)+6
        columns = [x for x in range(round(end.x)-30, round(end.x)+30)
                   if road.mask.get_at((x-road.bounds.x, row-road.bounds.y))]
        self.assertTrue(columns)
        # The avenue leans west as it descends from the tomb.
        self.assertAlmostEqual(sum(columns)/len(columns), end.x-1.5, delta=3)

    def test_open_ground_continues_the_surrounding_lawn(self):
        turf = make_texture("lawn")
        for u, v in ((6, 8), (8, 120), (60, 5), (300, 6)):
            x, y = map(round, self.plan(u, v))
            expected = turf.get_at((round(self.origin.x+x) % turf.get_width(),
                                    round(self.origin.y+y) % turf.get_height()))
            self.assertEqual(self.ground.get_at((x, y)), expected)

    def test_ground_stays_inside_the_authored_rectangle(self):
        painted = pygame.mask.from_surface(self.ground)
        outline = self.shape.mask.scale(self.ground.get_size())
        self.assertEqual(painted.overlap_area(outline, (0, 0)), painted.count())

    def test_pit_is_sunken_around_a_lighter_marble_slab(self):
        def luma(u, v):
            color = self.ground.get_at(tuple(map(round, self.plan(u, v))))
            return (color.r+color.g+color.b)/3
        # The raised plate is drawn above its plan position, clear of its edge.
        rows = range((PIT[1]+PIT[3])//2, SLAB[3]-SLAB_LIFT-2)
        pit = [luma(PIT[2]-12, v) for v in rows]
        slab = [luma(AXIS+5, v) for v in rows]
        self.assertGreater(sum(slab)/len(rows), sum(pit)/len(rows)+70)

    def test_inscription_is_legible_on_the_wall(self):
        strips = self.of("memorial-wall")
        area = strips[0].rect.unionall([p.rect for p in strips])
        wall = pygame.Surface(area.size, pygame.SRCALPHA)
        for prop in strips:
            wall.blit(prop.image, prop.rect.move(-area.x, -area.y))
        gold = pygame.mask.from_threshold(wall, pygame.Color(GOLD), (1, 1, 1, 255))
        gold.draw(pygame.mask.from_threshold(wall, pygame.Color("#f4cf6a"), (1, 1, 1, 255)), (0, 0))
        found, left = [], None
        for x in range(wall.get_width()):
            filled = any(gold.get_at((x, y)) for y in range(wall.get_height()))
            if filled and left is None:
                left = x
            if not filled and left is not None and x-left >= 10:
                found.append((left, x))
                left = None
        self.assertEqual(len(found), 4)
        # Read from the right, the plaques say 勳昭作育.
        for (left, right), char in zip(reversed(found), "勳昭作育"):
            top = min(y for y in range(wall.get_height()) for x in range(left, right) if gold.get_at((x, y)))
            rows = tuple(sum(gold.get_at((left+bit, top+y)) << (10-bit) for bit in range(11)) for y in range(12))
            self.assertEqual(rows, _LETTERS[char])

    def test_each_wall_sorts_by_its_own_foot_and_fades_together(self):
        strips = self.of("memorial-wall")
        self.assertEqual(len({p.occluder_id for p in strips}), 1)
        self.assertEqual(len({p.occluder_id for p in self.of("memorial-wing")}), 2)
        first, last = self.plan(AXIS-WALL_HALF, WALL_V), self.plan(AXIS+WALL_HALF, WALL_V)
        for prop in strips:
            t = (prop.rect.centerx-self.origin.x-first.x)/(last.x-first.x)
            foot = self.origin.y+first.lerp(last, max(0, min(1, t))).y
            self.assertAlmostEqual(prop.depth*ART_SCALE, foot, delta=1)
            self.assertGreaterEqual(foot-prop.rect.top, WALL_HEIGHT)
        back = (self.origin.y+self.plan(AXIS-WING_U, WALL_V).y)/ART_SCALE
        front = (self.origin.y+self.plan(AXIS+WING_U, WING_FRONT).y)/ART_SCALE
        for prop in self.of("memorial-wing"):
            self.assertTrue(back-1 <= prop.depth <= front+6)

    def test_every_fixture_is_rooted_in_the_tomb_grounds(self):
        for prop in self.props:
            self.assertTrue(self.shape.bounds.top <= prop.depth <= self.shape.bounds.bottom)
        for prop in self.of("memorial-cypress")+self.of("memorial-shrub")+self.of("memorial-lamp"):
            x, y = round(prop.rect.centerx/ART_SCALE), round(prop.depth)
            self.assertTrue(self.shape.mask.get_at((x-self.shape.bounds.x, y-self.shape.bounds.y)), prop.kind)

    def test_juniper_layer_lines_both_sides_of_the_avenue(self):
        shapes = self.campus.render_shapes
        road = next(s for s in shapes if s.kind == "road")
        foot = self.shape.bounds.bottom
        sides = []
        for shape in shapes:
            x, y = shape.bounds.center
            if shape.kind != "龍柏" or not foot < y < foot+240:
                continue
            near = [dx for dx in range(-45, 46) if road.mask.get_at((x+dx-road.bounds.x, y-road.bounds.y))]
            if near:
                sides.append(sum(near) > 0)
        self.assertGreater(sides.count(True), 5)
        self.assertGreater(sides.count(False), 5)

    def test_avenue_junipers_keep_the_authored_footpoints(self):
        for shape in (s for s in self.campus.render_shapes if s.kind == "龍柏"):
            juniper, broadleaf = juniper_tree(shape), shape_trees(shape)[0]
            self.assertEqual((juniper.kind, juniper.depth), ("龍柏", broadleaf.depth))
            self.assertAlmostEqual(juniper.rect.centerx, broadleaf.rect.centerx, delta=2)
            # No crown may be cut off by the side of its sprite.
            width, height = juniper.image.get_size()
            for x in (0, width-1):
                self.assertFalse(any(juniper.image.get_at((x, y)).a == 255 for y in range(height)), shape.id)

    def test_art_is_repeatable(self):
        self.assertEqual(pygame.image.tobytes(self.ground, "RGBA"),
                         pygame.image.tobytes(special_ground(self.shape), "RGBA"))
        for a, b in zip(self.props, special_props(self.shape), strict=True):
            self.assertEqual((a.rect, a.depth, a.kind), (b.rect, b.depth, b.kind))
            self.assertEqual(pygame.image.tobytes(a.image, "RGBA"), pygame.image.tobytes(b.image, "RGBA"))


if __name__ == "__main__":
    unittest.main()
