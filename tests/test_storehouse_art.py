"""Keep 總務處庫房 recognisable and on its traced footprint."""
from dataclasses import replace
import os
from pathlib import Path
from random import Random
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.storehouse_art import (ANNEX, BARS, BOARD, BRICK, CANOPY, CANOPY_SHEET, CHALK, COPING_LIGHT, DECK,
                                                 DOME, FIR, GREEN, GROUND, HEIGHT, IRON, LOFT, LOUVRE, NOTICE, NOTICE_RED,
                                                 PIPE, RED, ROOF, SHEET, STORE, TANK, UPPER, WALL, _brick_front, _sheets,
                                                 _store_front, _store_side, _under_canopy, _yard_front, storehouse_props)

MARGIN = 40
TOP = BRICK+LOFT+MARGIN


def light(color):
    return sum(color[:3])/3


def region(size, points):
    image = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(image, "white", points)
    return pygame.mask.from_surface(image)


class StorehouseArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "總務處庫房")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.props = building_props(cls.shape)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    @classmethod
    def place(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y))

    @classmethod
    def render(cls, props):
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, cls.place(prop))
        return scene

    def find(self, color, spread=2):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255))

    def box(self, color, spread=2):
        rects = self.find(color, spread).get_bounding_rects()
        self.assertTrue(rects, color)
        return rects[0].unionall(rects[1:]).move(-MARGIN, -TOP)

    @staticmethod
    def count(wall, color):
        return pygame.mask.from_threshold(wall, pygame.Color(color), (1, 1, 1, 255)).count()

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shape.id)})
        self.assertGreater(len(self.props), 120)
        self.assertEqual({p.kind for p in self.props}, {"building-wall", "building-roof"})

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece, place = pygame.mask.from_surface(prop.image), self.place(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_roofs_stay_above_the_footprint(self):
        allowed = pygame.Mask(self.scene.get_size())
        for z in (CANOPY, HEIGHT, *range(BRICK, BRICK+LOFT+4)):
            allowed.draw(self.footprint, (MARGIN, TOP-z))
        for prop in self.props:
            if prop.kind == "building-roof":
                piece = pygame.mask.from_surface(prop.image)
                self.assertEqual(allowed.overlap_area(piece, self.place(prop).topleft), piece.count())

    def test_each_part_has_its_roof_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        size = self.footprint.get_size()
        for points, z in ((STORE, HEIGHT), ((ANNEX[6], *ANNEX[3:6]), BRICK), ((*ANNEX[:3], ANNEX[7]), CANOPY)):
            inner = inset(self.footprint.overlap_mask(region(size, points), (0, 0)), 3)
            self.assertGreater(inner.count(), 1300)
            self.assertEqual(gap.overlap_area(inner, (MARGIN, TOP-z)), 0, z)

    def test_the_three_roofs_are_told_apart(self):
        self.assertGreater(self.find(ROOF).count(), 1200)
        self.assertGreater(self.find(DECK).count(), 600)
        self.assertGreater(self.find(CANOPY_SHEET).count(), 400)
        self.assertGreater(self.find(COPING_LIGHT).count(), 200)
        self.assertEqual(self.box(DOME).size, (5, 5))
        # The canopy covers the yard only, and the pale sheets the storehouse only.
        self.assertGreater(self.box(CANOPY_SHEET).top, 60)
        self.assertLess(self.box(CANOPY_SHEET).right, 55)
        self.assertLess(self.box(ROOF).bottom, 50)

    def test_a_grilled_window_shows_on_either_side_of_the_step(self):
        wall = _sheets(107, Random(1), (89,))
        self.assertEqual(wall.get_size(), (107, UPPER))
        self.assertEqual(wall.get_at((89, 5)), pygame.Color(IRON))
        self.assertEqual([wall.get_at((x, 6)) == pygame.Color(BARS) for x in range(90, 96)], [True, False]*3)
        self.assertGreater(self.count(wall, SHEET), 350)
        bars = self.find(BARS)
        for left, right in ((85, 115), (117, 145)):
            part = region(self.scene.get_size(), [(x+MARGIN, y+TOP) for x, y in (
                (left, -30), (right, -30), (right, 40), (left, 40))])
            self.assertGreater(bars.overlap_area(part, (0, 0)), 12)

    def test_the_ground_floor_lies_in_the_shade_of_the_sheets(self):
        for draw, width in ((_store_front, 103), (_store_side, 31)):
            wall = draw(width, Random(1))
            self.assertEqual(wall.get_height(), GROUND)
            upper = [light(wall.get_at((x, 2))) for x in range(width)]
            lower = [light(wall.get_at((x, GROUND-3))) for x in range(width)]
            self.assertLess(sum(upper)/width, sum(lower)/width-40)
        self.assertGreater(self.find(PIPE).count(), 12)

    def test_the_notice_hangs_at_the_west_end(self):
        wall = _store_side(31, Random(1))
        self.assertEqual(self.count(wall, NOTICE), 22)
        self.assertEqual(self.count(wall, NOTICE_RED), 8)
        box = self.box(NOTICE_RED)
        self.assertGreater(box.left, 130)
        self.assertLess(box.bottom, 34)

    def test_the_brick_front_has_three_low_storeys(self):
        wall = _brick_front(64, Random(1))
        self.assertEqual(wall.get_size(), (64, BRICK))
        for floor in (0, 1, 2):
            row = [light(wall.get_at((x, BRICK-(3+floor*12)-3))) for x in range(64)]
            self.assertLess(sorted(row)[8], 110, floor)
        # Louvres shut the top window nearest the footpath.
        self.assertGreater(self.count(wall, LOUVRE), 30)
        self.assertGreater(self.find(pygame.Color(*[round(c*.97) for c in pygame.Color(LOUVRE)[:3]])).count(), 25)

    def test_tanks_rest_behind_the_stained_wall(self):
        self.assertGreater(self.find(TANK).count(), 60)
        tanks = self.box(TANK)
        self.assertGreater(tanks.top, 128-CANOPY-2)
        self.assertLess(tanks.bottom, 134-WALL+2)
        view = _under_canopy(51, Random(1))
        self.assertEqual(view.get_height(), CANOPY-WALL)

    def test_the_yard_wall_carries_controller_sign_and_lamp(self):
        wall = _yard_front(51, Random(1))
        self.assertEqual(wall.get_size(), (51, WALL))
        self.assertEqual(self.count(wall, GREEN), 3)
        self.assertEqual(self.count(wall, RED), 1)
        self.assertGreater(self.count(wall, BOARD), 25)
        self.assertGreaterEqual(self.count(wall, CHALK), 8)
        self.assertEqual(self.find(GREEN).count(), 3)
        self.assertEqual(self.find(RED).count(), 1)

    def test_the_fir_fills_the_gap_behind_the_brick_block(self):
        box = self.box(FIR[1])
        self.assertGreater(box.left, ANNEX[4][0]-3)
        self.assertLess(box.right, 95)
        self.assertGreater(box.h, 24)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        radius = Player.RADIUS*ART_SCALE
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        for ring in _rings(self.shape):
            ring = [p+(MARGIN, TOP) for p in ring]
            pygame.draw.polygon(reach, "white", ring)
            for a, b in zip(ring, ring[1:]+ring[:1]):
                steps = max(1, round(a.distance_to(b)/2))
                for i in range(steps):
                    pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        height = self.scene.get_height()
        for x in range(self.scene.get_width()):
            column = [y for y in range(height) if self.scene.get_at((x, y)).a]
            if column:
                limit = [y for y in range(height) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.shape.bounds.inflate(70, 110)
        background = self.renderer._region(view)
        corners = [pygame.Vector2(p) for p in STORE+ANNEX]
        # The yard's front, the brick by the footpath and both storehouse fronts.
        walls = ((6, 7, (.1, .5, .9)), (8, 9, (.5, .9)), (0, 1, (.9,)), (2, 3, (.5, .9)))
        for i, j, stations in walls:
            a, b = corners[i], corners[j]
            for t in stations:
                with self.subTest(wall=tuple(a), at=t):
                    feet = a.lerp(b, t)+(0, Player.RADIUS*ART_SCALE+2)+self.origin
                    pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"), pygame.image.tobytes(expected, "RGB"))
        far = corners[5].lerp(corners[4], .5)+(0, -12)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[3:]+ring[:3])[::-1] for ring in self.shape.polygons)[::-1]
        other = replace(self.shape, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_drawing_leaves_the_footprint_mask_untouched(self):
        before = self.footprint.count()
        storehouse_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before)

    def test_changed_footprint_falls_back_to_generic_walls(self):
        first, second = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
        for polygons in ((moved, second), (first[:-1], second), (first,)):
            other = replace(self.shape, polygons=polygons)
            self.assertEqual(storehouse_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
