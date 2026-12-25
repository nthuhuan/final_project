"""Keep 王默人周安儀文學館 recognisable and on its traced footprint."""
from dataclasses import replace
import math
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.literature_art import (CREST, EAVE, FRAME, PASSAGE, REED, REED_LIGHT, ROOF_RIDGE, SECOND,
                                                 SLAB_LIGHT, SOLAR, STAKE, THIRD, TIMBER_LIGHT, literature_props)
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

NAME = "王默人周安儀文學館"


def light(color):
    return sum(color[:3])/3


class LiteratureArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == NAME)
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.props = building_props(cls.shape)
        cls.prop = cls.props[0]
        # Where the footprint's own corner lies inside the picture.
        cls.offset = cls.origin-cls.prop.rect.topleft
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    def find(self, color):
        return pygame.mask.from_threshold(self.prop.image, pygame.Color(color), (1, 1, 1, 255))

    def box(self, color):
        """Bounds of one colour, measured from the footprint's corner."""
        rects = self.find(color).get_bounding_rects()
        self.assertTrue(rects, color)
        return rects[0].unionall(rects[1:]).move(-self.offset)

    def around(self, degrees, clearance):
        """A world point that far outside the ellipse; 90 degrees is nearest the camera."""
        a = math.radians(degrees)
        bounds = self.shape.bounds
        center = pygame.Vector2(self.shape.polygons[0][0][0]-39.75, bounds.y+36.75)
        edge = pygame.Vector2(39.75*math.cos(a), 36.75*math.sin(a))
        normal = pygame.Vector2(math.cos(a)/39.75, math.sin(a)/36.75).normalize()
        return tuple(center+edge+normal*clearance)

    def test_one_picture_sorts_at_the_middle_of_the_ellipse(self):
        self.assertEqual(len(self.props), 1)
        self.assertEqual(self.prop.kind, "building-wall")
        self.assertEqual(self.prop.occluder_id, ("building", self.shape.id))
        self.assertEqual(self.prop.depth, self.shape.bounds.centery)

    def test_the_site_fills_the_footprint_and_stays_on_it(self):
        drawn = pygame.mask.from_surface(self.prop.image)
        place = round(self.offset.x), round(self.offset.y)
        self.assertEqual(drawn.overlap_area(self.footprint, place), self.footprint.count())
        # Below the roof's reach nothing may stand where a walker can step.
        radius = Player.RADIUS*ART_SCALE
        allowed = pygame.Surface(self.prop.image.get_size(), pygame.SRCALPHA)
        for p in _rings(self.shape)[0]:
            pygame.draw.circle(allowed, "white", p+self.offset, radius)
        pygame.draw.polygon(allowed, "white", [p+self.offset for p in _rings(self.shape)[0]])
        allowed = pygame.mask.from_surface(allowed)
        w, h = drawn.get_size()
        for x in range(w):
            column = [y for y in range(h) if drawn.get_at((x, y))]
            if column:
                limit = [y for y in range(h) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_storeys_rise_to_a_folded_roof(self):
        self.assertLess(0, PASSAGE)
        self.assertLess(PASSAGE, SECOND)
        self.assertLess(SECOND, THIRD)
        self.assertLess(THIRD, EAVE)
        self.assertLess(EAVE, CREST)
        # The bright ridge runs from the far right corner down to the prow.
        ridge = self.find(ROOF_RIDGE)
        for t in (.1, .3, .5, .7, .9):
            p = pygame.Vector2(139, 34-74).lerp((62, 88-CREST), t)+self.offset
            near = [ridge.get_at((round(p.x)+dx, round(p.y)+dy)) for dx in (-1, 0, 1) for dy in (-2, -1, 0, 1, 2)]
            self.assertTrue(any(near), t)
        # The plane towards the light stays brighter than the lake-side plane.
        sunny, shaded = ([light(self.prop.image.get_at((round(x+i+self.offset.x), round(y+self.offset.y))))
                          for i in range(8)] for x, y in ((100, -35), (100, 15)))
        self.assertGreater(sum(sunny)/8, sum(shaded)/8+25)

    def test_solar_panels_lie_on_the_sunny_side_of_the_crest(self):
        box = self.box(SOLAR)
        self.assertGreater(self.find(SOLAR).count(), 60)
        self.assertLess(box.bottom, 16)
        self.assertGreater(box.left, 45)
        self.assertLess(box.right, 85)

    def test_two_glazed_storeys_wrap_the_prow_and_reach_the_lake_side(self):
        frames = self.find(FRAME)
        box = self.box(FRAME)
        self.assertLess(box.left, 25)
        self.assertGreater(box.right, 115)
        for z0, z1 in ((SECOND, THIRD), (THIRD, EAVE)):
            for x in (40, 110):
                rows = [frames.get_at((round(x+dx+self.offset.x), round(115-z+self.offset.y)))
                        for z in range(z0, z1) for dx in range(-8, 9)]
                self.assertGreater(sum(rows), 12, (z0, x))

    def test_the_passage_opens_below_the_ribbon(self):
        timber = self.box(TIMBER_LIGHT)
        self.assertGreater(timber.top, 115-PASSAGE-4)
        self.assertLess(timber.right, 64)            # Left of the ramp, under the prow.
        dark = [light(self.prop.image.get_at((round(x+self.offset.x), round(112+self.offset.y))))
                for x in range(68, 72)]
        self.assertLess(min(dark), 70)

    def test_the_big_stair_climbs_from_the_car_park(self):
        image = self.prop.image
        bright = 0
        for step in range(12):
            p = pygame.Vector2(33, 133).lerp((12, 103-PASSAGE-1), (step+.5)/12)+self.offset+(7, 0)
            column = [image.get_at((round(p.x), round(p.y)+dy)) for dy in range(-2, 3)]
            bright += any(c[:3] == pygame.Color(SLAB_LIGHT)[:3] for c in column)
        self.assertGreaterEqual(bright, 10)

    def test_bamboo_like_railings_and_staked_saplings_stand_in_front(self):
        self.assertGreater(self.find(REED).count()+self.find(REED_LIGHT).count(), 250)
        stakes = self.box(STAKE)
        self.assertLess(stakes.left, 55)
        self.assertGreater(stakes.right, 150)
        self.assertGreater(stakes.top, 75)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.shape.bounds.inflate(70, 130)
        background = self.renderer._region(view)
        for degrees in range(5, 176, 10):
            with self.subTest(front=degrees):
                pos = self.around(degrees, Player.RADIUS+1)
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    round(pos[0]*ART_SCALE)-view.x*ART_SCALE, round(pos[1]*ART_SCALE)-view.y*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"), pygame.image.tobytes(expected, "RGB"))
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)
        for degrees in range(215, 326, 15):
            with self.subTest(behind=degrees):
                pos = self.around(degrees, Player.RADIUS+1)
                hidden = opaque._region(view, pos, walker)
                self.assertNotEqual(pygame.image.tobytes(hidden, "RGB"),
                                    pygame.image.tobytes(self.renderer._region(view, pos, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[9:]+ring[:9])[::-1] for ring in self.shape.polygons)
        other = building_props(replace(self.shape, polygons=rings))
        self.assertEqual([p.rect for p in other], [p.rect for p in self.props])
        self.assertEqual(pygame.image.tobytes(other[0].image, "RGBA"),
                         pygame.image.tobytes(self.prop.image, "RGBA"))

    def test_drawing_leaves_the_footprint_mask_untouched(self):
        before = self.footprint.count()
        literature_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before)

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.shape.polygons[0]
        dented = tuple((x-6, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for points in (dented, ring[:len(ring)//2], ring[::10]):
            other = replace(self.shape, polygons=(points,))
            self.assertEqual(literature_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
