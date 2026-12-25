"""工程一館 and 科儀中心 must stay joined by a platform that can be walked."""
from collections import deque
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest import platform_art as art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player import Player
from nthu_quest.special_art import special_ground, special_props


def coloured(image, *colors, spread=14):
    return sum(pygame.mask.from_threshold(image, pygame.Color(c), (spread, spread, spread, 255)).count() for c in colors)


class PlatformArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        shapes = cls.campus.render_shapes
        cls.grounds = {s.name: s for s in shapes if s.kind == "特別渲染" and s.name in art.GROUNDS}
        cls.solid = [s for s in shapes if s.kind == "圍欄障壁" and (s.name in art.FIXTURES or s.name == "平台欄杆")]
        cls.buildings = [next(s for s in shapes if s.kind == "buildings" and s.name == name)
                         for name in ("工程一館", "科儀中心")]

    def test_the_floor_touches_both_buildings(self):
        self.assertEqual(set(self.grounds), set(art.GROUNDS))
        deck = self.grounds[art.DECK]
        for building in self.buildings:
            offset = building.bounds.x-deck.bounds.x, building.bounds.y-deck.bounds.y
            near = sum(deck.mask.overlap_area(building.mask, (offset[0]+dx, offset[1]+dy)) > 0
                       for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)))
            self.assertGreater(near, 0, building.name)

    def test_a_walker_crosses_the_platform_from_road_to_lane(self):
        """Down the great stairs, over the deck and out by the back stairs."""
        box = pygame.Rect(1622, 3312, 150, 135)     # Never leaving the platform.
        start, gate, door = (1735, 3314), (1630, 3425), (1738, 3403)
        stand = lambda p: self.campus.can_stand(p, Player.RADIUS)
        self.assertTrue(stand(start))
        seen, queue = {start}, deque([start])
        while queue:
            x, y = queue.popleft()
            for step in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if step not in seen and box.collidepoint(step) and stand(step):
                    seen.add(step)
                    queue.append(step)
        self.assertIn(gate, seen)
        self.assertIn(door, seen)

    def test_planters_and_rails_block_the_way(self):
        self.assertEqual(len(self.solid), 15)
        for shape in self.solid:
            (a, b, *_), _ = shape.lines[0]
            middle = (a[0]+b[0])/2, (a[1]+b[1])/2
            self.assertFalse(self.campus.can_stand(middle, Player.RADIUS), shape.id)

    def test_brick_panels_lie_between_grey_stripes(self):
        image = special_ground(self.grounds[art.DECK])
        area = pygame.mask.from_surface(image).count()
        self.assertGreater(coloured(image, art.BRICK), .5*area)
        self.assertGreater(coloured(image, art.STRIPE), .08*area)
        left, top = (v*ART_SCALE for v in self.grounds[art.DECK].bounds.topleft)
        x, y = art.ORIGIN[0]-left+art.PANEL[0], art.ORIGIN[1]-top
        stripe, brick = image.get_at((x, y)), image.get_at((x+art.PANEL[0]//2, y+art.PANEL[1]//2))
        self.assertGreater(brick.r-brick.b, stripe.r-stripe.b+20)

    def test_stairs_have_pale_nosings_and_the_bay_yellow_lines(self):
        for name, least in ((art.STAIRS, 600), (art.BACK_STAIRS, 120)):
            self.assertGreater(coloured(special_ground(self.grounds[name]), art.NOSING), least, name)
        self.assertGreater(coloured(special_ground(self.grounds[art.BACK_STAIRS]), art.YELLOW), 200)
        self.assertFalse(any(special_props(shape) for shape in self.grounds.values()))

    def test_every_fixture_has_its_own_artwork_at_its_stroke(self):
        looks = {"平台花台": art.WOOD, "平台花壇": art.SOIL, "大階梯花台": art.SOIL, "平台採光窗": art.GLASS[0],
                 "平台坡道": art.TREAD, "大階梯側牆": art.CAP, "平台欄杆": art.STEEL}
        self.assertEqual({s.name for s in self.solid}, set(looks))
        for shape in self.solid:
            props = art.platform_props(shape)
            self.assertGreater(sum(coloured(p.image, looks[shape.name], spread=3) for p in props), 12, shape.id)
            place = pygame.Rect(shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE,
                                shape.bounds.w*ART_SCALE, shape.bounds.h*ART_SCALE)
            for prop in props:
                self.assertTrue(place.inflate(44, 8).collidepoint(prop.rect.midbottom), (shape.id, prop.rect))
                self.assertLessEqual(shape.bounds.top-2, prop.depth)
                self.assertLessEqual(prop.depth, shape.bounds.bottom+2)

    def test_fixtures_do_not_rely_on_stroke_direction(self):
        for shape in self.solid:
            if shape.name == "平台欄杆":
                continue
            (points, closed), = shape.lines
            turned = replace(shape, lines=((points[::-1], closed),))
            a, b = art.platform_props(shape), art.platform_props(turned)
            self.assertEqual([pygame.image.tobytes(p.image, "RGBA") for p in a],
                             [pygame.image.tobytes(p.image, "RGBA") for p in b], shape.id)

    def test_other_fences_stay_wooden(self):
        others = [s for s in self.campus.render_shapes if s.kind == "圍欄障壁" and s not in self.solid]
        self.assertTrue(others)
        self.assertFalse(any(art.platform_props(shape) for shape in others))

    def test_the_renderer_draws_the_platform(self):
        renderer = CampusRenderer(self.campus)
        ids = {p.occluder_id for p in renderer.props}
        for shape in self.solid:
            if shape.name != "平台欄杆":
                self.assertIn(("platform", shape.id), ids)
        view = renderer._region(pygame.Rect(1722, 3316, 18, 34))            # West half of the great stairs.
        self.assertGreater(coloured(view, art.TREAD, art.NOSING, art.RISER), .6*view.get_width()*view.get_height())


if __name__ == "__main__":
    unittest.main()
